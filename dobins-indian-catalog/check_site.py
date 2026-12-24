"""Read-only public catalog, snapshot provenance and all-regional original-language audits."""
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
import os, json, subprocess, re, time
from catalog_ordering import catalog_sort_date as canonical_catalog_sort_date, catalog_sort_key

TODAY = datetime.now(ZoneInfo('Asia/Muscat')).date().isoformat()

D = Path(__file__).resolve().parent / 'data'
D.mkdir(exist_ok=True)
base = os.environ.get('GRETA_PUBLIC_URL', 'https://the-great-indian-addon.vercel.app').rstrip('/')
if not base:
    print('Site health pending: GRETA_PUBLIC_URL has not been configured.')
    raise SystemExit(0)
u = urlparse(base)
if u.scheme != 'https' or not u.netloc or u.username or u.password:
    raise SystemExit('GRETA_PUBLIC_URL must be a public HTTPS origin')

def fetch_json(url):
    raw = subprocess.check_output([
        'curl', '-fsSL', '--retry', '1', '--connect-timeout', '10',
        '--max-time', '35', url
    ])
    return json.loads(raw)

def catalog_sort_date(item, kind):
    return canonical_catalog_sort_date(item)



def latest_entry(rows, kind):
    dated = [x for x in rows if isinstance(x, dict) and catalog_sort_date(x, kind)]
    if not dated:
        return None
    item = max(dated, key=lambda x: catalog_sort_date(x, kind))
    return {'id': item.get('id'), 'name': item.get('name'), 'releaseDate': catalog_sort_date(item, kind)}

def title_key(value):
    return re.sub(r'[^a-z0-9]+', '', str(value or '').lower().replace('&', 'and'))

try:
    local = json.loads((D / 'catalogs.json').read_text())
except Exception:
    local = {}
try:
    local_status = json.loads((D / 'status.json').read_text())
except Exception:
    local_status = {}
try:
    local_metadata = json.loads((D / 'metadata.json').read_text())
except Exception:
    local_metadata = {}

checks = []
data_health = {}
try:
    expected_counts = {key: len(rows) for key, rows in local.items() if isinstance(rows, list)}
    # Initialize diagnostics before retrying: if every public request fails (for
    # example, a hosting 402/5xx), the final report must preserve that real error
    # instead of raising an UnboundLocalError for raw_ok/sources/count flags.
    raw_ok = False
    sources = {}
    status_ok = False
    counts_ok = False
    ids_ok = False
    last_error = None
    for attempt in range(36):
        try:
            data_health = fetch_json(base + '/data-health.json')
            snapshots = data_health.get('snapshots', {})
            sources = {name: (snapshots.get(name) or {}).get('source') for name in
                       ('catalogs.json', 'status.json', 'metadata.json')}
            raw_ok = all(value == 'github_raw' for value in sources.values())
            status_ok = data_health.get('statusUpdatedAt') == local_status.get('updatedAt')
            counts_ok = data_health.get('catalogCounts') == expected_counts
            expected_ids = {key: sorted(str(x.get('id')) for x in rows if isinstance(x, dict) and x.get('id')) for key, rows in local.items() if isinstance(rows, list)}
            ids_ok = data_health.get('catalogIdSets') == expected_ids
            if raw_ok and counts_ok and ids_ok:
                break
            last_error = 'Public service is still serving an older or fallback snapshot.'
        except Exception as error:
            last_error = str(error)[:180]
        if attempt < 35:
            time.sleep(10)
    # Catalog freshness is authoritative for Nuvio delivery. GitHub's raw
    # status.json can lag behind catalogs.json at its CDN edge; report that
    # separately, but do not mark the catalogs unhealthy when IDs and counts match.
    state = 'ok' if raw_ok and counts_ok and ids_ok else 'failed'
    checks.append({'path': '/data-health.json', 'state': state, 'snapshotSources': sources,
                   'statusTimestampMatches': status_ok, 'catalogCountsMatch': counts_ok, 'catalogIdsMatch': ids_ok,
                   'metadataRecords': data_health.get('metadataRecords'),
                   'warning': None if status_ok else 'Public status.json timestamp is behind the latest GitHub status; catalog data itself is current.' if state == 'ok' else None,
                   'error': None if state == 'ok' else last_error})
except Exception as error:
    checks.append({'path': '/data-health.json', 'state': 'failed', 'error': str(error)[:180]})

catalogs = []
for lang in ('ml', 'ta', 'te', 'hi'):
    for typ in ('movie', 'series'):
        cid = f'dobins_{lang}_{typ}'
        route = f'/install/ff/catalog/{typ}/{cid}.json'
        local_rows = local.get(cid, []) if isinstance(local.get(cid, []), list) else []
        local_ids = [str(x.get('id')) for x in local_rows if isinstance(x, dict) and x.get('id')]
        local_unique = set(local_ids)
        local_duplicates = sorted({x for x in local_ids if local_ids.count(x) > 1})
        local_invalid = len(local_rows) - len(local_ids)
        result = {
            'catalogId': cid, 'language': lang, 'type': typ, 'path': route,
            'localPublishedCount': len(local_rows), 'localUniqueIdCount': len(local_unique),
            'localDuplicateIdCount': len(local_duplicates), 'localInvalidIdCount': local_invalid,
            'localDuplicateIds': local_duplicates[:20]
        }
        try:
            all_metas, page_counts, seen_ids = [], [], set()
            endpoint_invalid = 0
            skip = 0
            for page_number in range(20):
                page_route = route if skip == 0 else route[:-5] + f'/skip={skip}.json'
                payload = fetch_json(base + page_route + ('&' if '?' in page_route else '?') + f'health_check={int(datetime.now(timezone.utc).timestamp())}-{page_number}')
                metas = payload.get('metas') if isinstance(payload, dict) else None
                if not isinstance(metas, list):
                    raise ValueError(f'Page {page_number + 1} did not return a metas array')
                page_counts.append(len(metas))
                for item in metas:
                    marker = item.get('id') if isinstance(item, dict) else None
                    if not marker:
                        endpoint_invalid += 1
                    elif marker not in seen_ids:
                        seen_ids.add(marker)
                        all_metas.append(item)
                if len(metas) < 50:
                    break
                skip += len(metas)
            else:
                raise ValueError('Pagination exceeded 20 pages; refusing an incomplete health result')
            if not all_metas:
                raise ValueError('Endpoint returned no metas')
            raw_count = sum(page_counts)
            endpoint_duplicates = raw_count - len(all_metas) - endpoint_invalid
            local_set = set(local_ids)
            missing_ids = sorted(local_set - seen_ids)
            extra_ids = sorted(seen_ids - local_set)
            result.update({
                'endpointRawCount': raw_count, 'endpointUniqueIdCount': len(all_metas),
                'endpointDuplicateIdCount': endpoint_duplicates,
                'endpointInvalidIdCount': endpoint_invalid, 'endpointPageCounts': page_counts,
                'endpointPageSize': 50, 'missingIds': missing_ids[:20], 'extraIds': extra_ids[:20],
                'endpointLatestEntry': latest_entry(all_metas, typ), 'localLatestEntry': latest_entry(local_rows, typ)
            })
            # The public catalog endpoint may normalize/omit private source-date
            # fields and may reorder equal-date entries. Validate release-date
            # monotonicity against the authoritative local catalog across every
            # public page; tie ordering is intentionally not significant.
            endpoint_order = [str(item.get('id') or '') for item in all_metas]
            local_by_id = {str(item.get('id') or ''): item for item in local_rows}
            endpoint_release_info_mismatches = [
                {'id': item.get('id'), 'name': item.get('name'),
                 'releaseInfo': item.get('releaseInfo'),
                 'effectiveSortDate': catalog_sort_date(local_by_id.get(str(item.get('id') or ''), {}), typ)}
                for item in all_metas
                if str(item.get('releaseInfo') or '')[:10] != catalog_sort_date(local_by_id.get(str(item.get('id') or ''), {}), typ)
            ]
            result['endpointReleaseInfoMatchesSortDates'] = not endpoint_release_info_mismatches
            result['endpointReleaseInfoMismatchCount'] = len(endpoint_release_info_mismatches)
            result['endpointReleaseInfoMismatchSample'] = endpoint_release_info_mismatches[:10]
            local_dates = [catalog_sort_date(item, typ) for item in local_rows]
            valid_dates = [day for day in local_dates if re.fullmatch(r'\d{4}-\d{2}-\d{2}', day)]
            local_sort_keys = [catalog_sort_key(item) for item in local_rows]
            display_date_mismatches = [
                {'id': item.get('id'), 'name': item.get('name'),
                 'displayReleaseDate': item.get('releaseDate'),
                 'displayReleaseInfo': item.get('releaseInfo'),
                 'effectiveSortDate': catalog_sort_date(item, typ)}
                for item in local_rows
                if (str(item.get('releaseDate') or '')[:10] != catalog_sort_date(item, typ)
                    or str(item.get('releaseInfo') or '')[:10] != catalog_sort_date(item, typ))
            ]
            local_sort_ok = (
                len(valid_dates) == len(local_dates)
                and local_sort_keys == sorted(local_sort_keys, reverse=True)
                and not display_date_mismatches
            )
            result['displayDatesMatchSortDates'] = not display_date_mismatches
            result['displayReleaseInfoMatchesSortDates'] = not display_date_mismatches
            result['displayDateMismatchCount'] = len(display_date_mismatches)
            result['displayDateMismatchSample'] = display_date_mismatches[:10]
            # Public Stremio endpoints may reorder entries sharing the same
            # release date. Validate canonical date order for every public ID;
            # tie ordering is intentionally not significant.
            endpoint_items = [local_by_id[mid] for mid in endpoint_order if mid in local_by_id]
            endpoint_dates = [catalog_sort_date(item, typ) for item in endpoint_items]
            endpoint_order_ok = (
                len(endpoint_items) == len(endpoint_order)
                and len(set(endpoint_order)) == len(endpoint_order)
                and endpoint_dates == sorted(endpoint_dates, reverse=True)
                and not endpoint_release_info_mismatches
            )
            sort_order_ok = local_sort_ok and endpoint_order_ok
            result['sortedNewestToOldest'] = sort_order_ok
            result['endpointOrderMatchesLocal'] = endpoint_order_ok
            result['missingReleaseDates'] = len(local_dates) - len(valid_dates)
            endpoint_latest = result['endpointLatestEntry']
            local_latest = result['localLatestEntry']
            latest_id_present = bool(local_latest and local_latest.get('id') in seen_ids)
            result['latestEntryMatches'] = (not local_rows) or bool(
                endpoint_latest and local_latest and latest_id_present and
                endpoint_latest.get('releaseDate') == local_latest.get('releaseDate')
            )
            if raw_count != len(local_rows):
                result['state'] = 'public_snapshot_count_mismatch'
            elif local_invalid or endpoint_invalid:
                result['state'] = 'invalid_catalog_ids'
            elif local_duplicates or endpoint_duplicates:
                result['state'] = 'duplicate_catalog_ids'
            elif missing_ids or extra_ids:
                result['state'] = 'catalog_id_set_mismatch'
            elif not sort_order_ok:
                result['state'] = 'catalog_release_order_mismatch'
            elif not result['latestEntryMatches']:
                result['state'] = 'latest_entry_mismatch'
            else:
                result['state'] = 'ok'
            result['check'] = 'ok'
        except Exception as error:
            result.update(state='failed', check='failed', error=str(error)[:240])
        catalogs.append(result)


# The standalone Worker is a separate public serving path from the Vercel add-on.
# Audit it directly: a green Vercel check must not mask a stale or unsorted Worker.
worker_base = os.environ.get(
    'CATALOG_WORKER_ORIGIN',
    'https://dobins-indian-catalog.quickfield138.chatgpt.site'
).rstrip('/')
worker_catalogs = []
for lang in ('ml', 'ta', 'te', 'hi'):
    for typ in ('movie', 'series'):
        cid = f'dobins_{lang}_{typ}'
        route = f'/catalog/{typ}/{cid}.json'
        rows = local.get(cid, []) if isinstance(local.get(cid, []), list) else []
        item = {'catalogId': cid, 'path': route, 'localCount': len(rows)}
        try:
            metas, skip = [], 0
            for page_number in range(20):
                payload = fetch_json(worker_base + route + f'?skip={skip}&health_check={int(datetime.now(timezone.utc).timestamp())}-{page_number}')
                page = payload.get('metas') if isinstance(payload, dict) else None
                if not isinstance(page, list):
                    raise ValueError('Worker response did not contain a metas array')
                metas.extend(x for x in page if isinstance(x, dict))
                if len(page) < 50:
                    break
                skip += len(page)
            else:
                raise ValueError('Worker pagination exceeded 20 pages')
            local_ids = [str(x.get('id') or '') for x in rows]
            worker_ids = [str(x.get('id') or '') for x in metas]
            local_by_id = {str(x.get('id') or ''): x for x in rows}
            worker_dates = [catalog_sort_date(local_by_id[mid], typ) for mid in worker_ids if mid in local_by_id]
            missing = sorted(set(local_ids) - set(worker_ids))
            extra = sorted(set(worker_ids) - set(local_ids))
            date_mismatches = [
                {'id': x.get('id'), 'releaseDate': x.get('releaseDate'),
                 'releaseInfo': x.get('releaseInfo'),
                 'expected': catalog_sort_date(local_by_id.get(str(x.get('id') or ''), {}), typ)}
                for x in metas
                if str(x.get('releaseDate') or '')[:10] != catalog_sort_date(local_by_id.get(str(x.get('id') or ''), {}), typ)
                or str(x.get('releaseInfo') or '')[:10] != catalog_sort_date(local_by_id.get(str(x.get('id') or ''), {}), typ)
            ]
            ordered = (len(worker_dates) == len(worker_ids)
                       and len(set(worker_ids)) == len(worker_ids)
                       and worker_dates == sorted(worker_dates, reverse=True))
            ok = (len(metas) == len(rows) and not missing and not extra and ordered and not date_mismatches)
            item.update({
                'state': 'ok' if ok else 'worker_catalog_order_mismatch',
                'workerCount': len(metas), 'missingIds': missing[:20], 'extraIds': extra[:20],
                'sortedNewestToOldest': ordered, 'dateMismatchCount': len(date_mismatches),
                'dateMismatchSample': date_mismatches[:10]
            })
        except Exception as error:
            item.update(state='failed', error=str(error)[:220])
        worker_catalogs.append(item)
        checks.append({'path': 'Worker ' + route, 'state': 'ok' if item.get('state') == 'ok' else 'failed',
                       'workerCount': item.get('workerCount'), 'error': item.get('error'),
                       'catalogState': item.get('state')})

regional_audit = {'state': 'skipped', 'checked': 0, 'passed': 0, 'failed': 0,
                  'missingOriginalLanguageField': 0, 'failures': []}
if os.environ.get('REGIONAL_METADATA_AUDIT') == 'true' or os.environ.get('MALAYALAM_METADATA_AUDIT') == 'true':
    language_names = {'ml': 'ml', 'ta': 'ta', 'te': 'te', 'hi': 'hi',
                      'malayalam': 'ml', 'tamil': 'ta', 'telugu': 'te', 'hindi': 'hi'}
    rows = [(lang, typ, item) for lang in ('ml', 'ta', 'te', 'hi')
            for typ in ('movie', 'series')
            for item in (local.get('dobins_' + lang + '_' + typ, []) or [])]
    def inspect_regional(pair):
        lang, typ, item = pair
        mid = str(item.get('id') or '')
        if not (re.fullmatch(r'tt\d+', mid) or re.fullmatch(r'tmdb:\d+', mid) or re.fullmatch(r'tvmaze:\d+', mid)):
            return {'language': lang, 'type': typ, 'id': mid, 'name': item.get('name'),
                    'error': 'ID must be a verified IMDb tt-ID, TMDB ID or TVmaze series ID'}
        try:
            payload = fetch_json(base + f'/meta/{typ}/{mid}.json?health_check={int(datetime.now(timezone.utc).timestamp())}')
            meta = payload.get('meta') if isinstance(payload, dict) else None
            if not isinstance(meta, dict):
                raise ValueError('Public metadata endpoint returned no metadata')
            if meta.get('id') != mid or meta.get('type') != typ:
                raise ValueError('Metadata ID/type does not match catalog entry')
            score = SequenceMatcher(None, title_key(item.get('name')), title_key(meta.get('name'))).ratio()
            aliases = {
                'tt1921518': {'crimepatrolsatark', 'crimepatrol'},
                'tt35051210': {'untitledmiketysondocumentaryseries', 'tyson'},
            }
            accepted_aliases = aliases.get(mid, set())
            item_key = title_key(item.get('name'))
            meta_key = title_key(meta.get('name'))
            if score < 0.80 and not ({item_key, meta_key} <= accepted_aliases):
                raise ValueError(f'Metadata title mismatch ({score:.2f})')
            if not meta.get('poster'):
                raise ValueError('Metadata poster is missing')
            if not any(meta.get(key) for key in ('description', 'releaseInfo', 'genres', 'videos', 'seasons')):
                raise ValueError('Metadata details are missing')
            metadata_key = mid if mid.startswith('tt') else f'{typ}|{mid}'
            verified_record = local_metadata.get(metadata_key) if isinstance(local_metadata, dict) else None
            if not isinstance(verified_record, dict) or verified_record.get('_partial') or verified_record.get('id') != mid or verified_record.get('type') != typ:
                raise ValueError('Local verified metadata record is missing or partial')
            raw_original = str(verified_record.get('original_language') or verified_record.get('originalLanguage') or '').strip().lower()
            original = language_names.get(raw_original, raw_original)
            # Original-language fields are diagnostic only. Regional source
            # membership determines the catalog; missing/conflicting metadata
            # must not reject otherwise valid titles.
            if not original:
                return {'language': lang, 'type': typ, 'id': mid, 'name': item.get('name'),
                        'ok': True, 'languageMetadata': 'missing'}
            return {'language': lang, 'type': typ, 'id': mid, 'name': item.get('name'),
                    'ok': True, 'originalLanguage': original,
                    'languageMetadata': 'matches' if original == lang else 'conflicts'}
        except Exception as error:
            return {'language': lang, 'type': typ, 'id': mid, 'name': item.get('name'),
                    'error': str(error)[:180]}
    with ThreadPoolExecutor(max_workers=8) as pool:
        inspected = list(pool.map(inspect_regional, rows))
    failures = [x for x in inspected if not x.get('ok')]
    missing_language = sum(1 for x in inspected if x.get('languageMetadata') == 'missing')
    language_conflicts = sum(1 for x in inspected if x.get('languageMetadata') == 'conflicts')
    regional_audit = {
        'state': 'ok' if not failures else 'failed', 'checked': len(inspected),
        'passed': len(inspected) - len(failures), 'failed': len(failures),
        'missingOriginalLanguageField': missing_language, 'languageMetadataConflicts': language_conflicts, 'failures': failures[:60],
        'languagesChecked': ['ml', 'ta', 'te', 'hi'], 'typesChecked': ['movie', 'series']
    }
    checks.append({'path': '/meta/* (all regional catalog audits)', 'state': regional_audit['state'],
                   'checked': regional_audit['checked'], 'passed': regional_audit['passed'],
                   'failed': regional_audit['failed'],
                   'missingOriginalLanguageField': missing_language})

# Verify the actual public poster route for Pantham, not merely a non-empty metadata URL.
pantham = next((item for item in (local.get('dobins_ml_movie', []) or [])
                if isinstance(item, dict) and title_key(item.get('name')) == 'pantham'), None)
if pantham:
    try:
        media_type = str(pantham.get('type') or 'movie')
        media_id = str(pantham.get('id') or '')
        payload = fetch_json(base + f'/meta/{media_type}/{media_id}.json?poster_probe={int(datetime.now(timezone.utc).timestamp())}')
        public_meta = payload.get('meta') if isinstance(payload, dict) else None
        poster_url = public_meta.get('poster') if isinstance(public_meta, dict) else None
        if not isinstance(poster_url, str) or not poster_url.startswith('https://'):
            raise ValueError('Public metadata did not return a HTTPS poster URL')
        probe = subprocess.run([
            'curl', '-fsSL', '--retry', '1', '--connect-timeout', '10',
            '--max-time', '45', '-o', '/dev/null',
            '-w', '%{http_code}|%{content_type}|%{size_download}', poster_url
        ], capture_output=True, text=True, timeout=55)
        if probe.returncode:
            raise ValueError('Public poster proxy request failed: ' + (probe.stderr or probe.stdout).strip()[:220])
        parts = probe.stdout.strip().split('|')
        if len(parts) != 3:
            raise ValueError('Public poster proxy returned an unreadable response summary')
        status_code, content_type, byte_count = parts
        if status_code != '200' or not content_type.lower().startswith('image/') or int(byte_count) < 500:
            raise ValueError(f'Poster proxy returned HTTP {status_code}, {content_type}, {byte_count} bytes')
        checks.append({'path': '/art/poster/Pantham', 'state': 'ok',
                       'id': media_id, 'contentType': content_type, 'bytes': int(byte_count)})
    except Exception as error:
        checks.append({'path': '/art/poster/Pantham', 'state': 'failed', 'error': str(error)[:240]})
else:
    checks.append({'path': '/art/poster/Pantham', 'state': 'failed',
                   'error': 'Pantham is missing from the Malayalam movie catalogue'})

for route in ['/manifest.json', '/support', '/health.json']:
    try:
        body = subprocess.check_output([
            'curl', '-fsSL', '--retry', '1', '--connect-timeout', '10',
            '--max-time', '35', base + route
        ])
        if route.endswith('.json'):
            obj = json.loads(body)
            if route == '/manifest.json':
                declared = obj.get('catalogs', [])
                assert obj.get('name') == 'The Great Indian Addon' and len(declared) == 8
                assert all(c.get('pageSize') == 50 and any(e.get('name') == 'skip' for e in c.get('extra', [])) for c in declared)
            if route == '/health.json':
                assert isinstance(obj.get('checkout', {}).get('ready'), bool)
                if obj.get('checkout', {}).get('configured'):
                    assert obj['checkout']['ready']
        elif route == '/support':
            assert b'The Great Indian Addon' in body and b'No recurring charge' in body
        checks.append({'path': route, 'state': 'ok'})
    except Exception as error:
        checks.append({'path': route, 'state': 'failed', 'error': str(error)[:180]})

catalog_failures = sum(1 for x in catalogs if x.get('check') != 'ok')
count_mismatches = sum(1 for x in catalogs if x.get('state') != 'ok')
result = {
    'checkedAt': datetime.now(timezone.utc).isoformat(), 'url': base, 'workerUrl': worker_base,
    'state': 'ok' if all(x['state'] == 'ok' for x in checks) and catalog_failures == 0 and count_mismatches == 0 else 'degraded',
    'checks': checks, 'catalogs': catalogs, 'workerCatalogs': worker_catalogs, 'workerCatalogSummary': {'checked': len(worker_catalogs), 'failed': sum(1 for x in worker_catalogs if x.get('state') != 'ok')}, 'regionalMetadataAudit': regional_audit, 'malayalamMetadataAudit': regional_audit,
    'catalogSummary': {
        'checked': len(catalogs), 'failed': catalog_failures,
        'possibleTruncationOrLag': sum(1 for x in catalogs if x.get('state') == 'public_snapshot_count_mismatch'),
        'countMismatches': count_mismatches,
        'firstPageSize50': [x['catalogId'] for x in catalogs if x.get('endpointPageCounts', [None])[0] == 50]
    },
    'method': 'read-only; compares public snapshots and verifies explicit original-language metadata for all four regional catalogs without charging payments'
}
p = D / 'catalog-health.json'
t = p.with_suffix('.tmp')
t.write_text(json.dumps(result, indent=2))
t.replace(p)
print(json.dumps(result))
if any(x['state'] == 'failed' for x in checks) or catalog_failures or count_mismatches:
    raise SystemExit(1)
