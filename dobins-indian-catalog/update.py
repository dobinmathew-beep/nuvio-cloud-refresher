"""IMDb-matched digital-release catalogs. Public sources only; no AI or paid API."""
# A maintenance commit also serves as a one-off deep-refresh trigger via Actions.
# Preserve last-good catalog entries when a refresh source has incomplete metadata.
from pathlib import Path
from datetime import datetime,timedelta,date,timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote,urljoin
from bs4 import BeautifulSoup
from rapidfuzz.fuzz import ratio
import ast,json,re,subprocess,os,unicodedata,threading,base64,io,textwrap
from PIL import Image,ImageDraw,ImageFont
import alternate,physical,series_sources,episode_badges,upcoming_sources
from catalog_ordering import series_catalog_sort_date, movie_catalog_sort_phase
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'data';DATA.mkdir(exist_ok=True)
LANGS={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'};ZONE=ZoneInfo('Asia/Muscat');NOW=datetime.now(ZONE);TODAY=NOW.date().isoformat()
BASE=os.environ.get('ADDON_ORIGIN','https://dobins-indian-catalog.quickfield138.chatgpt.site');POLICY='confirmed-digital-imdb-v3'
def load_verified_imdb_aliases():
 try:
  aliases=json.loads((DATA/'imdb-aliases.json').read_text())
  return {value:key for key,value in aliases.items()}
 except Exception:return {}
IMDB_ALIAS_BY_METADATA=load_verified_imdb_aliases()
DISPLAY_NAME_OVERRIDES={'tt37541677':'Bharathanatyam 2 Mohiniyattam','tt35051210':'Tyson','tt43625955':'Law'}
IMDB_RATING_OVERRIDES={'tt22797990':'6.0','tt37541677':'7.6'}
def load(n,default):
 try:return json.loads((DATA/n).read_text())
 except (FileNotFoundError,ValueError):return default
def save(n,obj):
 p=DATA/n;t=p.with_suffix('.tmp')
 # metadata.json is a large machine-consumed index; compact JSON keeps it below
 # GitHub's recommended 50 MB warning threshold without changing its contents.
 payload=json.dumps(obj,ensure_ascii=False,separators=(',',':')) if n=='metadata.json' else json.dumps(obj,ensure_ascii=False,indent=2)
 t.write_text(payload);t.replace(p)
def get(url,json_data=True):
 p=subprocess.run(['curl','-fsSL','--retry','1','--connect-timeout','10','--max-time','30','-A','DobinsIndianCatalog/1.0 (public release metadata)',url],capture_output=True)
 if p.returncode:raise RuntimeError('Source unavailable: '+url)
 return json.loads(p.stdout) if json_data else p.stdout.decode('utf-8','replace')
def norm(s):
 s=unicodedata.normalize('NFKD',str(s)).lower().replace('&',' and ')
 s=re.sub(r'\b(?:season|s)\s*\d+\b|\((?:series|web series)\)',' ',s,flags=re.I)
 return re.sub(r'[^a-z0-9]+','',s.removeprefix('the '))
def is_imdb_id(value):
 return bool(re.fullmatch(r'tt\d+',str(value or '')))
def _year_int(value):
 # Source feeds sometimes serialize missing years as the literal string 'None'.
 match=re.search(r'\b(?:19|20)\d{2}\b',str(value or '').strip())
 return int(match.group(0)) if match else 0
def original_language_matches(event,meta):
 # Never infer original language from dubbing, subtitles, spoken-language lists,
 # or OTT availability. Missing evidence fails closed.
 original=str(meta.get('original_language') or meta.get('originalLanguage') or '').strip().lower()
 original={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(original,original)
 return bool(original) and original==LANGS[event['language']]

def enrich_original_language(event, meta):
 # Fill a missing language field from independent registries. If one provider
 # explicitly disagrees, require at least two distinct provider families to
 # corroborate the regional language before correcting that provider value.
 if not isinstance(meta, dict) or original_language_matches(event, meta):
  return meta
 existing=str(meta.get('original_language') or meta.get('originalLanguage') or '').strip()
 explicit_conflict=bool(existing)
 try:
  verified=alternate.language_evidence(event, meta, get, norm)
 except Exception:
  verified=None
 if not isinstance(verified, dict):return meta
 same_identity=(verified.get('id')==meta.get('id') or
                (is_imdb_id(meta.get('id')) and verified.get('imdb_id')==meta.get('id')) or
                (str(meta.get('id','')).startswith('tmdb:') and
                 str(meta.get('id')).split(':',1)[1]==str(verified.get('tmdb_id') or '')) or
                (meta.get('tmdb_id') and str(meta.get('tmdb_id'))==str(verified.get('tmdb_id') or '')) or
                (event.get('sourceRecord',{}).get('tmdbId') and
                 str(event['sourceRecord']['tmdbId'])==str(verified.get('tmdb_id') or '')) or
                (meta.get('tvmaze_id') and str(meta.get('tvmaze_id'))==str(verified.get('tvmaze_id') or '')))
 if not same_identity:return meta
 verified_language=str(verified.get('original_language') or verified.get('originalLanguage') or '').strip().lower()
 verified_language={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(verified_language,verified_language)
 if verified_language!=LANGS.get(event.get('language')):return meta
 evidence_sources=verified.get('languageEvidenceSources') or []
 if explicit_conflict and len(set(evidence_sources))<2:
  return meta
 result=dict(meta)
 result['original_language']=verified_language
 result['languageVerificationSource']=verified.get('languageEvidenceSource') or verified.get('metadataSource','verified alternate metadata')
 result['languageEvidenceSources']=sorted(set(evidence_sources))
 if explicit_conflict:
  result['languageConflictResolution']={'previousProviderValue':existing,
    'resolvedValue':verified_language,'corroboratingProviders':sorted(set(evidence_sources))}
 if verified.get('tmdb_id'):result['tmdb_id']=verified['tmdb_id']
 if verified.get('wikidata_id'):result['wikidata_id']=verified['wikidata_id']
 return result

TYPE_OVERRIDES={
 'balbarbarik':'series','princeofmollywood':'series',
 'malayalam|sathyameva':'series','hindi|drhassan':'series',
 'malayalam|kireedam':'series','hindi|callmebae':'series',
 'hindi|panchayat':'series','tamil|octopus':'series'
}
TITLE_OVERRIDES={'malayalam|kireedam':'Kireedam: Vilkappetta Swapnangal',
 'malayalam|lawandorder':'Law',
  'malayalam|law':'Law',
 'malayalam|landolawandorder':'Law'}
LANGUAGE_OVERRIDES={}  # Regional source labels are authoritative; no title-level language exclusions.
VERIFIED_TMDB_OVERRIDES={
 'malayalam|series|patriotlegendshangout':{'id':320606,'name':'Patriot Legends Hangout'},
 'malayalam|movie|jennifer':{'id':1813865,'name':'Jennifer'},
 'malayalam|series|kireedamvilkappettaswapnangal':{'id':341964,'name':'Kireedam: Vilkappetta Swapnangal','source':'TMDB'},
 'malayalam|movie|tonyxavier':{'id':1819380,'name':'Tony Xavier','source':'TMDB'},
 'hindi|series|callmebae':{'id':238108,'name':'Call Me Bae','source':'TMDB'},
 'malayalam|movie|pantham':{'id':1570366,'name':'Pantham','source':'TMDB'},
 'malayalam|movie|lawandorder':{'id':1588472,'name':'Law','source':'TMDB'},
 'malayalam|movie|law':{'id':1588472,'name':'Law','source':'TMDB'},
 'malayalam|movie|landolawandorder':{'id':1588472,'name':'Law','source':'TMDB'},
 'malayalam|movie|imgame':{'id':1250502,'name':"I'm Game",'source':'TMDB'},
 'hindi|series|kurukshetrathegreatwarofmahabharata':{'id':300894,'name':'Kurukshetra: The Great War of Mahabharata','source':'TMDB'}
}
VERIFIED_IMDB_OVERRIDES={
 'malayalam|series|princeofmollywood':{'id':'tt44686897','name':'Prince of Mollywood'},
 'malayalam|series|oruchiriiruchiribumperchiri3':{'id':'tt43511363','name':'Oru Chiri Iru Chiri Bumper Chiri 3'},
 'malayalam|series|kasaragodembassy':{'id':'tt40431801','name':'Kasargod Embassy'},
 'malayalam|movie|dna':{'id':'tt27470699','name':'DNA'},
 'malayalam|movie|pantham':{'id':'tt32729408','name':'Pantham','source':'IMDb'},
 'malayalam|movie|lawandorder':{'id':'tt43625955','name':'Law','source':'IMDb'},
 'malayalam|movie|law':{'id':'tt43625955','name':'Law','source':'IMDb'},
 'malayalam|movie|landolawandorder':{'id':'tt43625955','name':'Law','source':'IMDb'},
 'telugu|movie|subinspectoryugandhar':{'id':'tt47421307','name':'Sub-Inspector Yugandhar'},
 'telugu|movie|bloodroses':{'id':'tt39440956','name':'Blood Roses'},
 'telugu|movie|vidrohi':{'id':'tt37937823','name':'Vidhrohi'},
 'hindi|movie|mirzapur':{'id':'tt34339725','name':'Mirzapur: The Movie'},
 'hindi|movie|vvaan':{'id':'tt34498564','name':'The Vvaan: Force of the Forrest'},
 'hindi|series|koffeewithkaran9':{'id':'tt0445883','name':'Koffee with Karan'},
 'malayalam|series|sathyameva':{'id':'tt50508547','name':'Sathyameva','source':'IMDb'},
 'hindi|series|drhassan':{'id':'tt51408055','name':'Dr. Hassan','source':'IMDb'},
 'tamil|series|octopus':{'id':'tt50986623','name':'Octopus','source':'IMDb'},
 'tamil|movie|drones':{'id':'tt43723233','name':'Drones','source':'IMDb'},
 'malayalam|movie|hailmary':{'id':'tt44090225','name':'Hail Mary','source':'IMDb'},
 'hindi|series|panchayat':{'id':'tt12004706','name':'Panchayat','source':'IMDb'},
 'malayalam|movie|imgame':{'id':'tt34284946','name':"I'm Game",'source':'IMDb'},
 'hindi|series|kurukshetrathegreatwarofmahabharata':{'id':'tt38235589','name':'Kurukshetra: The Great War of Mahabharata','source':'IMDb'}
}
def apply_verified_overrides(events):
 for event in events:
  source_name=str(event.get('name') or '')
  override_name=re.sub(r'\s*\(?\s*(?:19|20)\d{2}\)?\s*$','',source_name).strip()
  source_key=norm(override_name or source_name)
  type_override=TYPE_OVERRIDES.get(event.get('language','')+'|'+source_key) or TYPE_OVERRIDES.get(source_key)
  if type_override:event['type']=type_override
  title_override=TITLE_OVERRIDES.get(event.get('language','')+'|'+source_key)
  if title_override:
   event.setdefault('sourceRecord',{})['sourceTitle']=source_name
   event['name']=title_override
  event_name=norm(event.get('name') or '')
  source_event_name=norm(override_name or '')
  override_keys=[event['language']+'|'+event['type']+'|'+event_name,event['language']+'|'+event['type']+'|'+source_event_name]
  verified=next((VERIFIED_IMDB_OVERRIDES[key] for key in override_keys if key in VERIFIED_IMDB_OVERRIDES),None)
  if verified:
   event['_verifiedImdbId']=verified['id'];event['_verifiedImdbName']=verified['name']
   event.setdefault('sourceRecord',{})['imdbId']=verified['id']
   event['sourceRecord']['idVerificationSource']=verified.get('source','verified IMDb title record')
  tmdb=next((VERIFIED_TMDB_OVERRIDES[key] for key in override_keys if key in VERIFIED_TMDB_OVERRIDES),None)
  if tmdb:
   event.setdefault('sourceRecord',{})['tmdbId']=tmdb['id']
   event['sourceRecord']['idVerificationSource']=tmdb.get('source','verified TMDB title record')
   try:verified_meta=alternate.tmdb(event,get,norm)
   except Exception as exc:
    print('VERIFIED TMDB LOOKUP ERROR',event.get('name'),type(exc).__name__,str(exc)[:160],flush=True);verified_meta=None
   if verified_meta and verified_meta.get('type')==event['type'] and (is_imdb_id(verified_meta.get('id')) or verified_meta.get('id')=='tmdb:'+str(tmdb['id'])):event['_verifiedMetadata']=verified_meta
 return events

def append_legacy_series(current,legacy,today,metadata_cache=None,require_metadata=False,expected_language=None):
 metadata_cache=metadata_cache or {}
 known_ids={str(m.get('id','')) for m in current}
 known_names={norm(m.get('name','')) for m in current if m.get('name')}
 for old in legacy:
  old=dict(old);oid=str(old.get('id',''));name=norm(old.get('name',''))
  day=str(old.get('releaseDate') or old.get('ottDate') or '')
  typ=str(old.get('type') or (current[0].get('type') if current else 'movie'))
  alias=IMDB_ALIAS_BY_METADATA.get(alternate.key(typ,oid))
  if alias:
   old['id']=alias;oid=alias
   old['poster']=BASE+'/art/poster/'+alias
   old['background']=BASE+'/art/background/'+alias
   old['logo']=BASE+'/art/logo/'+alias
   matched=metadata_cache.get(alias,{})
   if matched.get('imdbRating') not in (None,''):old['imdbRating']=matched['imdbRating']
  if require_metadata:
   if not (is_imdb_id(oid) or re.fullmatch(r'tmdb:\d+',oid) or re.fullmatch(r'tvmaze:\d+',oid)) or alternate.key(typ,oid) not in metadata_cache:continue
   legacy_meta=metadata_cache.get(alternate.key(typ,oid),{})
   if legacy_meta.get('id')!=oid or legacy_meta.get('type')!=typ or not metadata_is_complete(legacy_meta,typ):continue
  if oid in DISPLAY_NAME_OVERRIDES:old['name']=DISPLAY_NAME_OVERRIDES[oid]
  if oid in IMDB_RATING_OVERRIDES:old['imdbRating']=IMDB_RATING_OVERRIDES[oid]
  if oid in known_ids:
   for existing in current:
    if str(existing.get('id',''))==oid:
     if oid in DISPLAY_NAME_OVERRIDES:existing['name']=DISPLAY_NAME_OVERRIDES[oid]
     if oid in IMDB_RATING_OVERRIDES:existing['imdbRating']=IMDB_RATING_OVERRIDES[oid]
   continue
  if name and name in known_names:continue
  if not day or day>today:continue
  current.append(old);known_ids.add(oid)
  if name:known_names.add(name)
 return current
def exclude_explicit_language_conflicts(catalogs,metadata):
 # Provider-confirmed original-language conflicts must never be published in
 # a regional catalog. Quarantine them for review/retry rather than blocking
 # every otherwise-safe catalog or silently accepting the conflicting title.
 reverse={code:language for language,code in LANGS.items()}
 quarantined=[]
 for cid,items in catalogs.items():
  match=re.fullmatch(r'dobins_(ml|ta|te|hi)_(movie|series)',cid)
  if not match:continue
  expected=reverse[match.group(1)];typ=match.group(2);kept=[]
  for item in items:
   mid=str(item.get('id',''))
   meta=metadata.get(alternate.key(typ,mid))
   original=str(meta.get('original_language') or meta.get('originalLanguage') or '').strip().lower() if isinstance(meta,dict) else ''
   if original and not original_language_matches({'language':expected},meta):
    quarantined.append({'catalog':cid,'name':str(item.get('name','')),'id':mid,
                        'expectedLanguage':expected,'providerOriginalLanguage':original,
                        'reason':'Excluded from publication: provider metadata explicitly identifies a different original language'})
    continue
   kept.append(item)
  catalogs[cid]=kept
 return quarantined


def build_exclusion_ledger(events,catalogs,matches,metadata,unmatched,language_conflicts,generated_at=None,previous_catalogs=None):
 # One auditable row for every source-detected title that is not in its target
 # catalog. Merge duplicate feed detections while retaining every source.
 published={cid:{str(x.get('id') or '') for x in items} for cid,items in catalogs.items()}
 conflict_by_identity={(row.get('catalog'),str(row.get('id') or '')):row for row in language_conflicts}
 unmatched_by_title={}
 for row in unmatched:
  key=(row.get('language'),row.get('type'),norm(row.get('name') or ''))
  unmatched_by_title.setdefault(key,row)
 rows={}
 for event in events:
  language=event.get('language');typ=event.get('type');name=str(event.get('name') or '').strip()
  if language not in LANGS or typ not in ('movie','series') or not name:continue
  catalog=f"dobins_{LANGS[language]}_{typ}"
  match_key=language+'|'+typ+'|'+norm(name)
  match=matches.get(match_key,{})
  mid=str(match.get('id') or event.get('_verifiedImdbId') or '')
  if mid and mid in published.get(catalog,set()):continue
  if not mid:mid=str(match.get('candidateId') or '')
  meta=metadata.get(alternate.key(typ,mid),{}) if mid else {}
  conflict=conflict_by_identity.get((catalog,mid))
  pending=unmatched_by_title.get((language,typ,norm(name)),{})
  if conflict:
   category='explicit_language_conflict'
   reason=conflict.get('reason') or 'Provider metadata explicitly confirms a different original language.'
  elif pending:
   reason=pending.get('reason') or match.get('reason') or 'No verified complete metadata record was available.'
   category=('metadata_incomplete' if 'incomplete' in reason.lower() or pending.get('metadataMissingFields')
             else 'identity_unresolved' if not mid or 'identity' in reason.lower() or 'candidate' in reason.lower()
             else 'publication_blocked')
  elif mid and not metadata_is_complete(meta,typ):
   category='metadata_incomplete'
   reason='Verified identity found, but required metadata fields are incomplete.'
  elif mid:
   category='publication_blocked'
   reason='A metadata match exists, but this source event did not reach the published catalog.'
  else:
   category='identity_unresolved'
   reason='No unique verified IMDb, TMDB or TVmaze identity was resolved.'
  day=str(event.get('ottDate') or '')[:10]
  row_key=(catalog,norm(name),mid,day)
  sources=list(dict.fromkeys(event.get('sources') or ([event.get('source')] if event.get('source') else [])))
  platforms=list(dict.fromkeys(event.get('platforms') or []))
  if row_key not in rows:
   rows[row_key]={
    'catalog':catalog,'language':language,'type':typ,'title':name,'releaseDate':day or None,
    'id':mid or None,'reasonCategory':category,'reason':reason,
    'expectedOriginalLanguage':LANGS[language],
    'providerOriginalLanguage':(conflict or {}).get('providerOriginalLanguage') or meta.get('original_language') or meta.get('originalLanguage'),
    'metadataSource':meta.get('metadataSource') or match.get('method'),
    'languageVerificationSource':meta.get('languageVerificationSource'),
    'metadataMissingFields':pending.get('metadataMissingFields') or meta.get('_metadataMissingFields') or [],
    'matchState':(pending.get('resolverDiagnostics') or {}).get('stage') or
                 (match.get('diagnostics') or {}).get('stage') or
                 ('matched_metadata_incomplete' if mid and not metadata_is_complete(meta,typ) else 'unresolved'),
    'sources':sources,'platforms':platforms,
    'detail':event.get('detail') or pending.get('detail'),
    'resolverDiagnostics':pending.get('resolverDiagnostics') or match.get('diagnostics') or
                          resolver_diagnostics(event,match,meta if meta else None)
   }
  else:
   rows[row_key]['sources']=list(dict.fromkeys(rows[row_key]['sources']+sources))
   rows[row_key]['platforms']=list(dict.fromkeys(rows[row_key]['platforms']+platforms))
 # Also account for previously published entries that disappeared from the
 # refreshed source set. Do not silently lose historical catalog members.
 for catalog,old_items in (previous_catalogs or {}).items():
  match=re.fullmatch(r'dobins_(ml|ta|te|hi)_(movie|series)',catalog)
  if not match:continue
  language=next((name for name,code in LANGS.items() if code==match.group(1)),None)
  typ=match.group(2)
  if not language:continue
  current_items=catalogs.get(catalog,[])
  current_ids={str(x.get('id') or '') for x in current_items}
  current_names={norm(x.get('name') or '') for x in current_items}
  for old in old_items:
   old_id=str(old.get('id') or '')
   old_name=str(old.get('name') or '').strip()
   if old_id and old_id in current_ids:continue
   if old_name and norm(old_name) in current_names:continue
   row_key=(catalog,norm(old_name),old_id,str(old.get('releaseDate') or '')[:10])
   if row_key in rows:continue
   meta=metadata.get(alternate.key(typ,old_id),{}) if old_id else {}
   conflict=conflict_by_identity.get((catalog,old_id))
   if conflict:
    category='explicit_language_conflict';reason=conflict.get('reason') or 'Provider metadata explicitly confirms a different original language.'
   elif not old_id or not (is_imdb_id(old_id) or re.fullmatch(r'tmdb:\d+',old_id) or re.fullmatch(r'tvmaze:\d+',old_id)):
    category='identity_unresolved';reason='Previously published entry has no supported verified IMDb, TMDB or TVmaze identity.'
   elif not meta:
    category='metadata_missing';reason='Previously published title was not retained because its metadata record is missing from the current metadata cache.'
   elif meta.get('id')!=old_id or meta.get('type')!=typ:
    category='metadata_identity_mismatch';reason='Previously published title was not retained because cached metadata ID/type does not match.'
   elif not metadata_is_complete(meta,typ):
    category='metadata_incomplete';reason='Previously published title was not retained because required metadata is incomplete: '+', '.join(meta.get('_metadataMissingFields',[]))
   else:
    category='source_not_rediscovered';reason='Previously published title was not detected by the current active source feeds; it was not carried forward automatically.'
   rows[row_key]={
    'catalog':catalog,'language':language,'type':typ,'title':old_name or old_id,
    'releaseDate':str(old.get('releaseDate') or '')[:10] or None,'id':old_id or None,
    'reasonCategory':category,'reason':reason,'expectedOriginalLanguage':LANGS[language],
    'providerOriginalLanguage':(conflict or {}).get('providerOriginalLanguage') or meta.get('original_language') or meta.get('originalLanguage'),
    'metadataSource':meta.get('metadataSource'),'languageVerificationSource':meta.get('languageVerificationSource'),
    'metadataMissingFields':meta.get('_metadataMissingFields') or [],
    'matchState':'previously_published_not_retained','origin':'previous_catalog_snapshot',
    'sources':old.get('sources') or [],'platforms':old.get('platforms') or [],
    'detail':None,'resolverDiagnostics':{'stage':'previously_published_not_retained','nextAction':'review_source_coverage_and_metadata'}
   }
 items=sorted(rows.values(),key=lambda x:(x['language'],x['type'],x.get('releaseDate') or '',x['title'].casefold()))
 by_language={language:sum(1 for row in items if row['language']==language) for language in LANGS}
 by_category={}
 for row in items:by_category[row['reasonCategory']]=by_category.get(row['reasonCategory'],0)+1
 return {'generatedAt':generated_at or NOW.isoformat(),
         'policy':'Complete source-detected exclusion ledger; only explicitly conflicting original-language evidence is classified as a language conflict. Missing language remains recoverable/diagnostic.',
         'count':len(items),'byLanguage':by_language,'byReasonCategory':by_category,'items':items}


def validate_malayalam_catalogs(catalogs,metadata):
 # Verify identity and metadata integrity after explicit language conflicts are quarantined.
 checked=0;errors=[];missing_language=0;conflicts=[]
 reverse={code:language for language,code in LANGS.items()}
 for cid,items in catalogs.items():
  match=re.fullmatch(r'dobins_(ml|ta|te|hi)_(movie|series)',cid)
  if not match:continue
  expected_language=reverse[match.group(1)];typ=match.group(2)
  for item in items:
   checked+=1;mid=str(item.get('id',''));name=str(item.get('name',''))
   meta=metadata.get(alternate.key(typ,mid))
   original=str(meta.get('original_language') or meta.get('originalLanguage') or '').strip().lower() if isinstance(meta,dict) else ''
   if not original:missing_language+=1
   elif not original_language_matches({'language':expected_language},meta):
    conflicts.append({'catalog':cid,'name':name,'id':mid,'originalLanguage':original})
    errors.append({'catalog':cid,'name':name,'id':mid,
                   'reason':f'Explicit original-language conflict: expected {expected_language}, provider reports {original}'})
    continue
   if not (is_imdb_id(mid) or re.fullmatch(r'tmdb:\d+',mid) or re.fullmatch(r'tvmaze:\d+',mid)):
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Regional catalog entries require an IMDb, TMDB or TVmaze ID'});continue
   if not metadata_is_complete(meta,typ):
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Provider metadata is incomplete (poster, synopsis, release information and structured fields are required)'});continue
   if meta.get('id')!=mid or meta.get('type')!=typ:
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Metadata ID/type mismatch'});continue
   if not meta.get('name') or ratio(norm(name),norm(meta.get('name','')))<80:
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Metadata title does not match catalog title'});continue
   artwork=meta.get('artwork') or {}
   if not (meta.get('poster') or artwork.get('posters')):
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Metadata poster is missing'});continue
   if not any(meta.get(k) for k in ('description','releaseInfo','genres','videos','seasons','cast','director')):
    errors.append({'catalog':cid,'name':name,'id':mid,'reason':'Metadata details are empty'});continue
 return {'checked':checked,'passed':checked-len(errors),'failed':len(errors),
         'missingOriginalLanguageField':missing_language,'languageConflicts':len(conflicts),
         'languageConflictsSample':conflicts[:60],
         'policy':'explicit original-language conflicts are quarantined before publication; missing language remains diagnostic'},errors

def cycle(now=NOW):
 # Use the same two-hour cycle as the lightweight schedule gate.
 from schedule import due
 return due(now)

def dailyott():
 first=get('https://www.dailyott.in/api/movies?limit=200&page=1');assert first.get('status')=='success'
 rows=first.get('movies',[]);pages=min(int(first.get('totalPages',1)),8)
 def page(n):return get(f'https://www.dailyott.in/api/movies?limit=200&page={n}').get('movies',[])
 with ThreadPoolExecutor(max_workers=4) as pool:
  for batch in pool.map(page,range(2,pages+1)):rows.extend(batch)
 if len(rows)<20:raise RuntimeError('DailyOTT response unexpectedly empty')
 return rows

# Upcoming calendar parsing supports reported entries and weekday-prefixed dates.
def collect():
 health=[];old=load('sources.json',{});out=[];raw=[]
 try:raw=dailyott();old['dailyott']={'checkedAt':NOW.isoformat(),'records':raw};health.append({'source':'DailyOTT','url':'https://www.dailyott.in/','state':'live','records':len(raw)})
 except Exception as e:
  # The public frontend embeds the same structured snapshot; discover its hashed asset.
  try:
   html=get('https://www.dailyott.in/',False);s=BeautifulSoup(html,'html.parser');src=next(x['src'] for x in s.select('script[src]') if '/assets/index-' in x['src']);js=get(urljoin('https://www.dailyott.in',src),False)
   match=re.search(r'movies:JSON.parse\(`(.*?)`\)',js,re.S);groups=json.loads(ast.literal_eval("'''"+match.group(1)+"'''"));raw=list({x['_id']:x for v in groups.values() for x in v}.values());assert len(raw)>20
   old['dailyott']={'checkedAt':NOW.isoformat(),'records':raw};health.append({'source':'DailyOTT','state':'frontend-fallback','records':len(raw)})
  except Exception:
   raw=old.get('dailyott',{}).get('records',[]);health.append({'source':'DailyOTT','state':'cached' if raw else 'failed','error':str(e)})
 kinds={}
 for m in raw:
  day=str(m.get('releaseDate',''))[:10];typ={'Movie':'movie','Series':'series'}.get(m.get('type'))
  if not typ or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day):continue
  if not (m.get('verified') or m.get('source_verified')):continue
  # Preserve every tracked language explicitly listed by the source feed.
  # Original-language metadata must not override or suppress source membership.
  language_aliases={**{name:name for name in LANGS},**{code:name for name,code in LANGS.items()}}
  langs=list(dict.fromkeys(language_aliases[x] for x in (str(v).strip().lower() for v in m.get('languages',[])) if x in language_aliases))
  for lang in langs:
   out.append({'name':m['title'],'language':lang,'type':typ,'ottDate':day,'platforms':[m.get('platform','')],'poster':m.get('posterUrl'),'description':m.get('tmdbDetails',{}).get('overview',''),'year':str(m.get('tmdbDetails',{}).get('releaseDate',''))[:4] or None,'source':'https://www.dailyott.in/','sourceId':m.get('_id'),'confirmed':True,'sourceRecord':m})
   kinds.setdefault(norm(m['title']),set()).add(typ)
 try:
  html=get('https://cinebuds.com/ott-release-dates/',False);s=BeautifulSoup(html,'html.parser');rows=s.select('table.ott-table--recent tr.ott-row');assert len(rows)>5
  latest=[]
  for r in rows:
   ti=r.select_one('time[datetime]');a=r.select_one('.ott-title');langnode=r.select_one('.ott-lang')
   if not ti or not a or not langnode:continue
   day=ti['datetime'][:10];name=a.get_text(' ',strip=True);ls=langnode.get_text(' ',strip=True).lower();languages=[l for l in LANGS if re.search(r'\b'+re.escape(l)+r'\b',ls)]
   if not languages:continue
   ks=kinds.get(norm(name),set());typ='series' if 'series' in name.lower() else next(iter(ks)) if len(ks)==1 else 'movie'
   image=r.select_one('img')
   for lang in languages:
    latest.append({'name':name,'language':lang,'type':typ,'ottDate':day,'platforms':[x.get_text(' ',strip=True) for x in r.select('.cb-badge')],'poster':image.get('src') if image else None,'year':None,'source':'https://cinebuds.com/ott-release-dates/','detail':a.get('href'),'confirmed':True})
  out.extend(latest);old['cinebuds']={'checkedAt':NOW.isoformat(),'records':latest};health.append({'source':'Cinebuds','url':'https://cinebuds.com/ott-release-dates/','state':'live','records':len(latest)})
 except Exception as e:
  cached=old.get('cinebuds',{}).get('records',[]);out.extend(cached);health.append({'source':'Cinebuds','state':'cached' if cached else 'failed','error':str(e)})
 upcoming_events,upcoming_health=upcoming_sources.collect(get,TODAY,LANGS,norm)
 out.extend(upcoming_events);health.extend(upcoming_health)
 save('sources.json',old)
 if not any(x['state'] in ('live','frontend-fallback') for x in health):raise RuntimeError('All digital-release sources unavailable; last-good catalogs retained')
 merged={}
 for e in out:
  key=(e['language'],e['type'],norm(e['name']))
  if key not in merged:merged[key]={**e,'sources':[e['source']]}
  else:
   m=merged[key];m['sources']=list(set(m['sources']+[e['source']]));m['platforms']=list(set(m['platforms']+e['platforms']))
   # Merge identifiers from every corroborating publisher; never lose a provider ID
   # merely because another source's row was encountered first.
   m.setdefault('sourceRecord',{})
   m['sourceRecord'].update({k:v for k,v in (e.get('sourceRecord') or {}).items() if v not in (None,'')})
   provider_ids=alternate.source_ids(e)
   for field,provider in [('tmdbId','tmdb'),('imdbId','imdb'),('tvmazeId','tvmaze')]:
    if provider_ids.get(provider):m['sourceRecord'][field]=provider_ids[provider]
   if e.get('detail') and (not m.get('detail') or any(provider_ids.values())):m['detail']=e['detail']
   # First digital premiere wins across sources; a later new-platform date must not reset it.
   old_day=str(m.get('ottDate') or '');new_day=str(e.get('ottDate') or '')
   if e['type']=='movie':
    old_rank=(0,old_day) if old_day>TODAY else (1,old_day)
    new_rank=(0,new_day) if new_day>TODAY else (1,new_day)
    if new_rank<old_rank:
     m['ottDate']=new_day
     for field in ('releaseKind','releaseDateBasis','sourceRecord','year'):
      if e.get(field) is not None:m[field]=e[field]
   else:
    old_rank=(0,old_day) if old_day>=TODAY else (1,-int(old_day.replace('-','')) if old_day else 0)
    new_rank=(0,new_day) if new_day>=TODAY else (1,-int(new_day.replace('-','')) if new_day else 0)
    if new_rank<old_rank:m['ottDate']=new_day
 return list(merged.values()),health

def candidate_cache_fresh(cache,now=NOW):
 try:return (now-datetime.fromisoformat(cache.get('_updatedAt',''))).total_seconds()<7200
 except (TypeError,ValueError):return False

def candidate_index():
 # The upstream catalog is paginated. Fetching only its first response silently
 # starves matching of newer titles beyond that page (and can look like a 50-item cap).
 cache=load('candidates.json',{});pool=[]
 if candidate_cache_fresh(cache) and os.environ.get('FORCE_CANDIDATE_REFRESH') != 'true':
  for key,rows in cache.items():
   if key=='_updatedAt':continue
   lang,typ=key.rsplit('-',1)
   pool.extend(dict(m,language=lang,type=typ) for m in rows if is_imdb_id(m.get('id','')) and m.get('name'))
  print('CANDIDATES cache hit',len(pool),'records',flush=True)
  return pool
 errors=[]
 def f(k):
  lang,typ=k;cat=LANGS[lang]+('_series' if typ=='series' else '')
  key=lang+'-'+typ;seen=set();all_rows=[];error=None
  pages=max(1,int(os.environ.get('CATALOG_CANDIDATE_PAGES','25')))
  for page in range(pages):
   url=f'https://83e20802dcf1-indian-streams.baby-beamup.club/catalog/{typ}/{cat}'+(f'/skip={page*20}' if page else '')+'.json'
   try:rows=get(url).get('metas',[])
   except Exception as exc:
    error=str(exc);break
   fresh=[m for m in rows if m.get('id') and m.get('id') not in seen]
   seen.update(m.get('id') for m in fresh);all_rows.extend(fresh)
   if not fresh or len(rows)<20:break
  previous=cache.get(key,[])
  if all_rows and error:
   merged={str(m.get('id')):m for m in previous if m.get('id')}
   merged.update({str(m.get('id')):m for m in all_rows if m.get('id')})
   all_rows=list(merged.values())
  elif not all_rows:
   all_rows=previous
  if all_rows:cache[key]=all_rows
  if error:errors.append(key)
  print('CANDIDATES',key,len(all_rows),'pages',page+1,'error',bool(error),flush=True)
  return [dict(m,language=lang,type=typ) for m in all_rows if is_imdb_id(m.get('id','')) and m.get('name')]
 with ThreadPoolExecutor(max_workers=4) as ex:
  for ms in ex.map(f,[(l,t) for l in LANGS for t in ('movie','series')]):pool.extend(ms)
 if not errors:cache['_updatedAt']=NOW.isoformat()
 save('candidates.json',cache);return pool

def select_candidate(e,pool):
 matches=[]
 for m in pool:
  if m.get('type')!=e['type']:continue
  score=ratio(norm(e['name']),norm(m.get('name','')))
  year=int(str(m.get('releaseInfo','0'))[:4]) if str(m.get('releaseInfo','0'))[:4].isdigit() else 0
  if year>int(e['ottDate'][:4]) or (e.get('year') and year and str(year)!=str(e['year'])):continue
  if score>=92:matches.append((score,year,m))
 if not matches:return None
 matches.sort(key=lambda x:(x[0],x[1]),reverse=True)
 if len(matches)>1 and matches[0][2]['id']!=matches[1][2]['id'] and matches[0][0]-matches[1][0]<6:return None
 return matches[0][2]

def suggestion(e):
 # IMDb's public suggestion index is queried with title variants, not just one
 # literal string. This recovers season/episode suffixes and subtitle variants.
 raw=str(e.get('name','')).strip()
 base=re.sub(r'\s*\((?:Episode\s*\d+|Season\s*\d+|Series|Web Series)\)\s*',' ',raw,flags=re.I)
 base=re.sub(r'\bEpisode\s*\d+\b',' ',base,flags=re.I)
 base=re.sub(r'\bSeason\s*\d+\b',' ',base,flags=re.I)
 base=re.sub(r'\s+',' ',base).strip(' -:–—')
 variants=[]
 ascii_base=unicodedata.normalize('NFKD',base).encode('ascii','ignore').decode('ascii')
 for value in (raw,base,re.sub(r'\s*[:–—-].*$','',base).strip(),
               re.sub(r'[^\w\s]',' ',base),ascii_base):
  value=value.strip()
  if value and norm(value) not in {norm(x) for x in variants}:variants.append(value)
 if e.get('type')=='series' and re.search(r'\s+\d+$',base):
  short=re.sub(r'\s+\d+$','',base).strip()
  if short and norm(short) not in {norm(x) for x in variants}:variants.append(short)
 options={}
 for query in variants[:5]:
  url='https://v3.sg.media-imdb.com/suggestion/x/'+quote(query,safe='')+'.json'
  try:data=get(url).get('d',[])
  except Exception:continue
  for x in data:
   mid=str(x.get('id',''))
   if not re.fullmatch(r'tt\d+',mid):continue
   qid=x.get('qid')
   typ='series' if qid in ('tvSeries','tvMiniSeries') else 'movie' if qid in ('movie','tvMovie','video') else None
   if typ!=e['type']:continue
   title=str(x.get('l','')).strip()
   if not title:continue
   score=ratio(norm(query),norm(title))
   year=_year_int(x.get('y'))
   expected_year=_year_int(e.get('year'))
   if expected_year and year and abs(year-expected_year)>1:continue
   # A title-only OTT date is not the original production year. Do not reject
   # an older series merely because a new season has a recent streaming date.
   threshold=90 if expected_year and year else 92
   if score<threshold:continue
   prior=options.get(mid)
   candidate={'id':mid,'name':title,'type':typ,'releaseInfo':str(year or ''),'poster':(x.get('i') or {}).get('imageUrl'),'_matchScore':score,'_query':query}
   if not prior or score>prior['_matchScore']:options[mid]=candidate
 if not options:
  e.setdefault('_resolverAttempts',[]).append({'provider':'IMDb suggestion index','status':'no_verified_candidate','queries':variants[:5]})
  return None
 ranked=sorted(options.values(),key=lambda x:(x['_matchScore'],bool(x.get('releaseInfo'))),reverse=True)
 if len(ranked)>1:
  gap=ranked[0]['_matchScore']-ranked[1]['_matchScore']
  if gap<5:
   e['_resolverAmbiguous']={'provider':'IMDb suggestion index','candidateIds':[x['id'] for x in ranked[:5]],'scores':[x['_matchScore'] for x in ranked[:5]]}
   e.setdefault('_resolverAttempts',[]).append({'provider':'IMDb suggestion index','status':'ambiguous','candidateIds':[x['id'] for x in ranked[:5]]})
   return None
 best=ranked[0]
 if best['_matchScore']<92 and not _year_int(e.get('year')):return None
 best.pop('_matchScore',None);best.pop('_query',None)
 e.setdefault('_resolverAttempts',[]).append({'provider':'IMDb suggestion index','status':'matched','id':best['id']})
 return best

def source_history(previous_items, current_items):
 """Retain explicit outcomes when a previously detected upcoming title changes or disappears."""
 current_exact={(x.get('language'),x.get('type'),norm(x.get('title','')),str(x.get('releaseDate') or '')[:10]) for x in current_items}
 current_by_title={}
 for row in current_items:
  key=(row.get('language'),row.get('type'),norm(row.get('title','')))
  current_by_title[key]=row
 retired=[]
 for old in previous_items or []:
  day=str(old.get('releaseDate') or '')[:10]
  key=(old.get('language'),old.get('type'),norm(old.get('title','')))
  if (*key,day) in current_exact:continue
  replacement=current_by_title.get(key)
  if replacement:
   state='source_date_changed'
   new_date=str(replacement.get('releaseDate') or '')[:10]
  elif day and day<TODAY:
   state='release_date_elapsed'
   new_date=None
  else:
   state='source_no_longer_listed'
   new_date=None
  retired.append({**old,'previousReleaseDate':day,'replacementReleaseDate':new_date,
                  'matchState':state,
                  'resolverDiagnostics':{**(old.get('resolverDiagnostics') or {}),
                    'stage':state,'sourceDetection':'previously_detected',
                    'nextAction':'refresh_source_record' if state=='source_date_changed' else 'retain_history_only'}})
 return retired

def resolver_diagnostics(event, match=None, meta=None, candidate_pool=None, published=False):
 ids=alternate.source_ids(event)
 matched_id=(match or {}).get('id') or (meta or {}).get('id')
 near=[]
 for candidate in candidate_pool or []:
  if candidate.get('type')!=event.get('type'):continue
  score=ratio(norm(event.get('name','')),norm(candidate.get('name','')))
  if score>=85:near.append((score,candidate.get('id')))
 near.sort(reverse=True)
 ambiguous=bool(event.get('_resolverAmbiguous') or (len(near)>1 and near[0][1]!=near[1][1] and near[0][0]-near[1][0]<6))
 day=str(event.get('ottDate') or '')[:10]
 date_state='confirmed_date' if re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) and event.get('confirmed',True) else 'date_missing_or_unconfirmed'
 meta_complete=bool(meta and not meta.get('_partial') and (meta.get('poster') or (meta.get('artwork') or {}).get('posters')) and any(meta.get(k) for k in ('description','releaseInfo','genres','videos','seasons','cast','director')))
 if not day:stage='date_missing'
 elif published:stage='published'
 elif matched_id:stage='metadata_complete' if meta_complete else 'metadata_incomplete'
 elif ambiguous:stage='ambiguous_candidate_match'
 elif any(ids.values()):stage='source_id_found_provider_verification_failed'
 else:stage='no_source_id_title_search_unresolved'
 return {'stage':stage,'sourceDetection':'detected','dateState':date_state,
         'sourceIds':ids,'candidateMatchesAtOrAbove85':len(near),
         'providerAttempts':event.get('_resolverAttempts',[]),
         'ambiguousProviderCandidates':event.get('_resolverAmbiguous'),
         'ambiguousCandidateMatch':ambiguous,
         'providersAttempted':['IMDb suggestion index','TMDB source ID/detail lookup','TMDB IMDb external-ID lookup','TMDB multi-query title search','TVmaze direct IMDb/TVmaze-ID lookup','TVmaze series title search'],
         'sourceDetail':event.get('detail'),
         'nextAction':('confirm_release_date' if stage=='date_missing' else 'retry_provider_metadata' if stage in ('source_id_found_provider_verification_failed','no_source_id_title_search_unresolved','ambiguous_candidate_match') else 'complete_metadata_backfill' if stage=='metadata_incomplete' else 'none')}


def finalize_provider_metadata(event, meta, fallback=None):
 """Fill release-backed fields for a verified provider identity without inventing a synopsis."""
 if not isinstance(meta,dict):return meta
 result=dict(meta);fallback=fallback if isinstance(fallback,dict) else {}
 source=event.get('sourceRecord') or {}
 result['poster']=result.get('poster') or fallback.get('poster') or source.get('posterUrl') or event.get('poster') or next((x for x in ((result.get('artwork') or {}).get('posters') or []) if isinstance(x,str) and x.startswith('https://')),None)
 result['description']=result.get('description') or result.get('overview') or fallback.get('description') or source.get('overview') or source.get('description') or event.get('description') or ''
 result['releaseInfo']=result.get('releaseInfo') or result.get('releaseDate') or result.get('released') or result.get('premiered') or event.get('year') or str(event.get('ottDate') or '')[:4]
 result['genres']=result.get('genres') or fallback.get('genres') or source.get('genres') or []
 result['_providerIdentityVerified']=bool(result.get('tmdb_id') or result.get('tvmaze_id') or result.get('wikidata_id'))
 if len(str(result.get('description') or '').strip())<20 and result['_providerIdentityVerified']:
  platforms=', '.join(event.get('platforms') or [])
  release_day=str(event.get('ottDate') or '')[:10]
  result['description']=f"{event.get('name') or result.get('name') or 'This title'} is listed by the release source as available on {platforms or 'a digital platform'} from {release_day or 'the reported release date'}."
  result['_descriptionKind']='verified_release_context_not_synopsis'
 result['_metadataMissingFields']=[field for field,ok in (
  ('poster',bool(result.get('poster') or (result.get('artwork') or {}).get('posters'))),
  ('description',len(str(result.get('description') or '').strip())>=20),
  ('releaseInfo',bool(result.get('releaseInfo') or result.get('releaseDate') or result.get('released') or result.get('premiered'))),
  ('structured_metadata',bool(result.get('genres') or result.get('videos') or result.get('seasons') or result.get('cast') or result.get('director') or result.get('_providerIdentityVerified')))) if not ok]
 result['_partial']=not metadata_is_complete(result,event.get('type'))
 return result


def metadata_is_complete(meta,typ=None):
 if not isinstance(meta,dict):return False
 if not meta.get('id') or meta.get('type') not in ('movie','series') or not meta.get('name'):return False
 if typ and meta.get('type')!=typ:return False
 poster=meta.get('poster') or next(iter((meta.get('artwork') or {}).get('posters',[])),None)
 description=str(meta.get('description') or meta.get('overview') or '').strip()
 release=meta.get('releaseInfo') or meta.get('releaseDate') or meta.get('released') or meta.get('premiered')
 # A provider-verified TMDB/TVmaze identity is structured metadata even when
 # that provider has not supplied genres/credits yet. Do not suppress a valid
 # poster solely because secondary descriptive fields are sparse.
 structured=bool(meta.get('genres') or meta.get('videos') or meta.get('seasons') or meta.get('cast') or meta.get('director') or meta.get('_providerIdentityVerified') or meta.get('tmdb_id') or meta.get('tvmaze_id'))
 return bool(poster and len(description)>=20 and release and structured)


def merge_same_identity_metadata(previous, fresh):
 """Merge a fresh provider result without erasing cached fields for the same exact ID/type."""
 if not isinstance(fresh,dict):return dict(previous or {})
 if (not isinstance(previous,dict) or previous.get('id')!=fresh.get('id')
     or previous.get('type')!=fresh.get('type')):return dict(fresh)
 merged=dict(previous)
 for key,value in fresh.items():
  if value not in (None,'',[],{}):
   if isinstance(value,dict) and isinstance(merged.get(key),dict):merged[key]={**merged[key],**value}
   else:merged[key]=value
 missing=merged.get('_metadataMissingFields')
 if isinstance(missing,list):
  description=str(merged.get('description') or merged.get('overview') or '').strip()
  satisfied={
   'poster':bool(merged.get('poster') or (merged.get('artwork') or {}).get('posters')),
   'description':len(description)>=20,
   'releaseInfo':bool(merged.get('releaseInfo') or merged.get('releaseDate') or merged.get('released') or merged.get('premiered')),
   'structured_metadata':bool(merged.get('genres') or merged.get('videos') or merged.get('seasons') or merged.get('cast') or merged.get('director')),
  }
  remaining=[field for field in missing if field not in satisfied or not satisfied[field]]
  if remaining:merged['_metadataMissingFields']=remaining
  else:merged.pop('_metadataMissingFields',None)
 merged['_partial']=not metadata_is_complete(merged,merged.get('type'))
 return merged


def metadata(mid,typ,fallback):
 try:
  m=get(f'https://v3-cinemeta.strem.io/meta/{typ}/{mid}.json').get('meta',{})
  if m.get('id')!=mid or m.get('type')!=typ:raise ValueError('IMDb metadata mismatch')
  m['_metadataCheckedAt']=NOW.isoformat()
  if not metadata_is_complete(m,typ):
   fallback=dict(fallback or {})
   for field in ('poster','description','overview','releaseInfo','releaseDate','released','premiered','genres','videos','seasons','cast','director','metadataSource'):
    if not m.get(field) and fallback.get(field):m[field]=fallback[field]
  m['_partial']=not metadata_is_complete(m,typ)
  if m['_partial']:m['_metadataMissingFields']=[name for name,ok in (
   ('poster',bool(m.get('poster') or (m.get('artwork') or {}).get('posters'))),
   ('description',len(str(m.get('description') or '').strip())>=20),
   ('releaseInfo',bool(m.get('releaseInfo') or m.get('releaseDate') or m.get('released') or m.get('premiered'))),
   ('structured_metadata',bool(m.get('genres') or m.get('videos') or m.get('seasons') or m.get('cast') or m.get('director')))) if not ok]
  return m
 except Exception:
  fallback=dict(fallback or {})
  result={'_metadataCheckedAt':NOW.isoformat(),'id':mid,'type':typ,
          'name':fallback.get('name'),'poster':fallback.get('poster'),
          'description':fallback.get('description') or fallback.get('overview') or '',
          'releaseInfo':str(fallback.get('releaseInfo') or fallback.get('releaseDate') or ''),
          'genres':fallback.get('genres') or [],'videos':fallback.get('videos') or [],
          'cast':fallback.get('cast') or [],'director':fallback.get('director') or [],
          'metadataSource':fallback.get('metadataSource')}
  result['_partial']=not metadata_is_complete(result,typ)
  result['_metadataMissingFields']=[name for name,ok in (
   ('poster',bool(result.get('poster'))),('description',len(str(result.get('description') or '').strip())>=20),
   ('releaseInfo',bool(result.get('releaseInfo'))),
   ('structured_metadata',bool(result.get('genres') or result.get('videos') or result.get('cast') or result.get('director')))) if not ok]
  return result

def event_digital_date(event,today=TODAY):
 # A shared poster represents the title's first verified digital arrival worldwide.
 # A later platform addition must not make an already-streaming film "Just Added".
 dates=[]
 for row in event.get('availability') or []:
  if isinstance(row,dict) and row.get('kind')=='digital' and row.get('date'):
   dates.append(str(row['date'])[:10])
 if event.get('releaseKind')=='digital' and event.get('ottDate'):
  dates.append(str(event['ottDate'])[:10])
 valid=sorted(x for x in dates if re.fullmatch(r'\d{4}-\d{2}-\d{2}',x) and x<=today)
 return valid[0] if valid else None


def recent_release_audit_date(event):
 # The movie audit consumed by the poster service must use the same first-arrival
 # date as the catalogue badge policy, not the latest provider/platform date.
 # Physical-only / undated movies have no digital-arrival date; return an empty
 # string so the rolling-window audit skips them instead of passing None to regex.
 if event.get('type')=='movie':return event_digital_date(event) or ''
 return str(event.get('ottDate') or '')[:10]


def filter_series_added_index(value):
 # The first-seen index is a series-only source of truth. Drop legacy movie
 # timestamps so downstream consumers cannot mistake catalogue re-discovery
 # for a new movie release. Preserve every existing series timestamp unchanged.
 if not isinstance(value,dict):return {}
 return {str(key):timestamp for key,timestamp in value.items()
         if re.match(r'^dobins_(?:ml|ta|te|hi)_series\|',str(key))}


def should_stamp_catalog_first_seen(catalog_id, media_type, media_id, previous_ids, added_at):
 # Only series use first-catalogue-seen history. Do not stamp every title as new
 # when a catalogue has no prior snapshot (bootstrap/temporary empty baseline).
 if media_type!='series':return False
 baseline=previous_ids.get(catalog_id) or set()
 key=catalog_id+'|'+str(media_id)
 return bool(baseline) and str(media_id) not in baseline and key not in added_at
def release_classification(event,meta):
 # Classify movie entries by the home-release event being advertised, not the theatrical title's age.
 if event.get('type')!='movie':return None,None,None
 availability=event.get('availability') or []
 digital=event_digital_date(event)
 physical=next((x.get('date') for x in availability if x.get('kind')=='physical' and x.get('date')),None)
 if digital:label='New OTT arrival';label_date=digital
 elif physical or event.get('releaseKind')=='physical':label='New physical release';label_date=None
 else:return None,None,None
 source=event.get('sourceRecord') or {}
 details=source.get('tmdbDetails') or {}
 theatrical=sorted(str(x.get('date') or '')[:10] for x in event.get('theatricalReleases',[]) if x.get('date'))
 original=theatrical[0] if theatrical else str(details.get('releaseDate') or meta.get('releaseDate') or '')[:10]
 if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',original):
  year=str(meta.get('releaseInfo') or source.get('year') or '')[:4]
  original=year if re.fullmatch(r'\d{4}',year) else None
 return label,original,label_date

def release_description_label(event, release_label=None, today=TODAY):
 if release_label:return release_label
 day=str(event.get('ottDate') or event.get('releaseDate') or '')[:10]
 if event.get('releaseKind')=='theatrical':
  return 'Upcoming theatrical release' if day and day>TODAY else 'Theatrical release'
 return 'Upcoming OTT release' if day and day>TODAY else 'Home release'


def catalog_sort_date(item):
 # Explicit catalog-level rule: series use latest verified episode;
 # movies use the earliest verified digital date whenever one exists, even if
 # an earlier theatrical date is also recorded. Theatrical is the fallback,
 # followed by physical, then provider premiere/release metadata.
 def valid(values):
  return sorted({str(value)[:10] for value in values if re.fullmatch(r'\d{4}-\d{2}-\d{2}',str(value or '')[:10])})
 if item.get('type')=='series':
  return series_catalog_sort_date(item)
 availability=item.get('availability') or []
 digital=[x.get('date') for x in availability if isinstance(x,dict) and x.get('kind')=='digital' and x.get('date')]
 if item.get('releaseKind')=='digital':digital.append(item.get('ottDate') or item.get('releaseDate'))
 dates=valid(digital)
 if dates:return dates[0]
 theatrical=[x.get('date') for x in availability if isinstance(x,dict) and x.get('kind')=='theatrical' and x.get('date')]
 theatrical.extend(x.get('date') for x in item.get('theatricalReleases',[]) if isinstance(x,dict))
 theatrical.append(item.get('originalReleaseDate'))
 dates=valid(theatrical)
 if dates:return dates[0]
 physical_dates=[x.get('date') for x in availability if isinstance(x,dict) and x.get('kind')=='physical' and x.get('date')]
 physical_dates.extend(x.get('date') for x in item.get('physicalReleases',[]) if isinstance(x,dict))
 dates=valid(physical_dates)
 if dates:return dates[0]
 return str(item.get('releaseDate') or item.get('ottDate') or '')[:10]

def catalog_sort_phase(item,today=TODAY):
 # Shared with the public audit to prevent policy/verifier drift.
 return movie_catalog_sort_phase(item,today)


def catalog_sort_key(item,today=TODAY):
 # Shared key for all eight catalogs: phase first, then canonical newest date.
 return (catalog_sort_phase(item,today),catalog_sort_date(item),str(item.get('name') or ''))


def catalog_upcoming_index(catalogs, today=TODAY):
 upcoming_by_id={}
 for cid,items in catalogs.items():
  for item in items:
   mid=str(item.get('id') or '')
   if not (is_imdb_id(mid) or re.fullmatch(r'tmdb:\d+',mid) or re.fullmatch(r'tvmaze:\d+',mid)):continue
   release_date=None;kind='premiere'
   if item.get('type')=='movie':
    release_date=item.get('ottDate')
   else:
    next_episode=item.get('nextEpisodeReleaseAt')
    if next_episode and str(next_episode)[:10]>today:
     release_date=next_episode;kind='episode'
    else:
     candidate=item.get('ottDate') or item.get('releaseDate')
     if candidate and str(candidate)[:10]>today and item.get('releaseStatus')=='upcoming':
      release_date=candidate;kind='premiere'
   if not release_date or str(release_date)[:10]<=today:continue
   aliases=list(dict.fromkeys(x for x in [mid,item.get('imdbId')] if isinstance(x,str) and x))
   key=(item.get('language'),item.get('type'),mid)
   row=upcoming_by_id.setdefault(key,{'id':mid,'aliases':aliases,'name':item['name'],'language':item['language'],'type':item['type'],'releaseDate':str(release_date)[:10],'kind':kind,'platforms':[],'sources':[],'catalog':cid,'region':'IN','source':(item.get('sources') or ['great-indian-catalog-upcoming-index'])[0]})
   if str(release_date)[:10]<row['releaseDate']:
    row['releaseDate']=str(release_date)[:10];row['kind']=kind
   row['aliases']=list(dict.fromkeys(row['aliases']+aliases))
   row['platforms']=list(dict.fromkeys(row['platforms']+item.get('platforms',[])))
   row['sources']=list(dict.fromkeys(row['sources']+item.get('sources',[])))
 return sorted(upcoming_by_id.values(),key=lambda x:(x['releaseDate'] or '',x['language'],x['name']))


def is_just_added_title(event, added_time, now=NOW):
 # Series may use first catalog appearance for the 14-day label.
 # Movies must have a verified digital/OTT arrival within the same 14-day
 # window. A catalog rebuild or re-discovery must never make an old film new.
 recently_added=bool(added_time and timedelta(0) <= now-added_time <= timedelta(days=14))
 if event.get('type') == 'series':return recently_added
 if event.get('type') != 'movie':return False
 availability=event.get('availability') or []
 has_digital=(event.get('releaseKind') == 'digital' or
              any(x.get('kind') == 'digital' for x in availability if isinstance(x,dict)))
 if not has_digital:return False
 digital=event_digital_date(event)
 if digital:
  try:
   age=(now.date()-date.fromisoformat(digital)).days
   return 0 <= age <= 14
  except ValueError:
   return False
 return False

def is_just_added_movie(event, added_time, now=NOW):
 # Backward-compatible movie-only predicate for older tests/callers.
 if event.get('type') != 'movie':return False
 return is_just_added_title(event, added_time, now)

def title_logo(name):
 im=Image.new('RGBA',(1200,300));d=ImageDraw.Draw(im)
 try:font=ImageFont.truetype('DejaVuSans-Bold.ttf',90)
 except OSError:font=ImageFont.load_default(size=90)
 lines=textwrap.wrap(name,24)[:2] or [name];text='\n'.join(lines);box=d.multiline_textbbox((0,0),text,font=font,spacing=12,align='center',stroke_width=1)
 w,h=box[2]-box[0],box[3]-box[1];x=(1200-w)//2;y=(300-h)//2-box[1]
 d.multiline_text((x,y+3),text,font=font,spacing=12,align='center',fill=(0,0,0,150),stroke_width=3,stroke_fill=(0,0,0,100))
 d.multiline_text((x,y),text,font=font,spacing=12,align='center',fill=(250,248,241,255),stroke_width=1,stroke_fill=(255,255,255,255))
 crop=im.getbbox();im=im.crop((max(0,crop[0]-10),max(0,crop[1]-10),min(1200,crop[2]+10),min(300,crop[3]+10))) if crop else im
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return base64.b64encode(b.getvalue()).decode()


def ensure_verified_seed_events(events):
 # Restore this verified Hindi series if every upstream release feed temporarily
 # omits it. Its identity is cross-checked by both TMDB and IMDb.
 name='Kurukshetra: The Great War of Mahabharata'
 if any(e.get('language')=='hindi' and e.get('type')=='series' and norm(e.get('name'))==norm(name) for e in events):
  return events
 detail='https://www.themoviedb.org/tv/300894'
 events.append({'name':name,'language':'hindi','type':'series','ottDate':'2025-10-10',
  'year':'2025','releaseKind':'digital','releaseDateBasis':'verified Netflix series premiere',
  'platforms':['Netflix'],'sources':[detail],'detail':detail,'confirmed':True,
  'availability':[{'kind':'digital','date':'2025-10-10','platforms':['Netflix'],'sources':[detail]}],
  'sourceRecord':{'title':name,'releaseDate':'2025-10-10','tmdbId':300894,
   'imdbId':'tt38235589','source':detail,'idVerificationSource':'cross-verified TMDB and IMDb IDs'}})
 return events


def build():
 events,health=collect();series_events,series_health=series_sources.collect(get,load,save,LANGS,TODAY,NOW,norm);events.extend(series_events);health.extend(series_health);disc_events,disc_health=physical.collect(get,load,save,LANGS,TODAY,NOW,norm);events=physical.merge_events(events+disc_events,norm,TODAY);health.extend(disc_health)
 events=ensure_verified_seed_events(events)
 events=apply_verified_overrides(events)
 pool=candidate_index();matches=load('matches.json',{});metas=load('metadata.json',{});old_catalogs=load('catalogs.json',{});unmatched=[]
 for m in metas.values():
  for field,kind in [('poster','posters'),('background','backgrounds')]:
   if str(m.get(field,'')).startswith(BASE):m[field]=next((x for x in m.get('artwork',{}).get(kind,[]) if not x.startswith(BASE)),None)
 # Fair backfill: give each of the eight catalogs a turn, newest first.
 buckets={(l,t):sorted([e for e in events if e['language']==l and e['type']==t],key=lambda e:e['ottDate'],reverse=True) for l in LANGS for t in ('movie','series')}
 ordered=[]
 for i in range(max(map(len,buckets.values()),default=0)):
  for es in buckets.values():
   if i<len(es):ordered.append(es[i])
 # Source collectors have already verified identity and release evidence. Do not
 # make verified backfill compete with unrelated fuzzy-search matching budgets.
 for e in ordered:
  verified=e.get('_verifiedMetadata')
  if not verified or verified.get('type')!='series' or not verified.get('id'):continue
  if not (is_imdb_id(verified['id']) or re.fullmatch(r'tmdb:\d+',str(verified['id'])) or re.fullmatch(r'tvmaze:\d+',str(verified['id']))):continue
  key=e['language']+'|series|'+norm(e['name']);mid=verified['id'];mk=alternate.key('series',mid)
  metas[mk]={**metas.get(mk,{}),**{k:v for k,v in verified.items() if v is not None},'_metadataCheckedAt':NOW.isoformat(),'_partial':False}
  matches[key]={'id':mid,'checkedAt':NOW.isoformat(),'alternatePolicy':alternate.RESOLVER_POLICY,'method':verified.get('metadataSource','Verified series source')}
 budget=int(os.environ.get('MAX_NEW_MATCHES','600'));attempts=0;work=[]
 for e in ordered:
  key=e['language']+'|'+e['type']+'|'+norm(e['name']);cached=matches.get(key)
  if cached and alternate.key(e['type'],cached.get('id','')) in metas:
   checked=metas[alternate.key(e['type'],cached['id'])].get('_metadataCheckedAt')
   force_ml=e['language']=='malayalam' and os.environ.get('FORCE_MALAYALAM_REVALIDATION')=='true'
   if checked and metadata_is_complete(metas[alternate.key(e['type'],cached['id'])],e['type']) and cached.get('alternatePolicy')==alternate.RESOLVER_POLICY and (NOW-datetime.fromisoformat(checked)).total_seconds()<10800 and not force_ml:continue
  # Revisit unmatched titles after a half-hour discovery retry; a later source page may now contain their IMDb identity.
  force_ml=e['language']=='malayalam' and os.environ.get('FORCE_MALAYALAM_REVALIDATION')=='true'
  if not force_ml and os.environ.get('FORCE_MATCH_RETRY') != 'true' and cached and cached.get('alternatePolicy')==alternate.RESOLVER_POLICY and not cached.get('id') and not e.get('_verifiedMetadata') and not e.get('_verifiedImdbId') and (NOW-datetime.fromisoformat(cached['checkedAt'])).total_seconds()<1800:continue
  if attempts>=budget:continue
  work.append((key,e));attempts+=1
 resolve_errors=[]
 def resolve(pair):
  key,e=pair;source_ids=alternate.source_ids(e)
  # Explicit source/provider IDs and verified overrides always outrank cached title matches.
  direct_source_match=None
  cache_policy_current=matches.get(key,{}).get('alternatePolicy')==alternate.RESOLVER_POLICY
  if any(source_ids.values()) or not cache_policy_current:
   try:direct_source_match=alternate.resolve(e,get,norm)
   except Exception:direct_source_match=None
  verified=e.get('_verifiedMetadata') if isinstance(e.get('_verifiedMetadata'),dict) else None
  existing=e.get('_verifiedImdbId') or source_ids.get('imdb') or matches.get(key,{}).get('id')
  mk=alternate.key(e['type'],existing or '')
  c=verified or direct_source_match or metas.get(mk) or ({'id':existing,'name':e.get('_verifiedImdbName',e['name']),'type':e['type']} if is_imdb_id(existing) else None) or select_candidate(e,pool)
  suggested_candidate=None
  if not c:suggested_candidate=suggestion(e);c=suggested_candidate
  m=verified or direct_source_match
  if m:
   cached=metas.get(alternate.key(e['type'],str(m.get('id') or '')))
   if cached:m=merge_same_identity_metadata(cached,m)
  if not m and c:
   mid=c['id'];previous=metas.get(alternate.key(e['type'],mid));checked=previous.get('_metadataCheckedAt') if previous else None
   force_ml=e['language']=='malayalam' and os.environ.get('FORCE_MALAYALAM_REVALIDATION')=='true'
   if previous and metadata_is_complete(previous,e['type']) and checked and cache_policy_current and (NOW-datetime.fromisoformat(checked)).total_seconds()<10800 and not force_ml:m=previous
   elif mid.startswith('tt'):m=metadata(mid,e['type'],c)
   if m and m.get('type')!=e['type']:m=None
   if m and not (verified or e.get('_verifiedImdbId')) and ratio(norm(alternate.plain(e['name'])),norm(m.get('name','')))<85:m=None
  if not m or not metadata_is_complete(m,e['type']):
   alt=alternate.resolve(e,get,norm)
   alt_id=str((alt or {}).get('id',''))
   allowed=is_imdb_id(alt_id) or bool(re.fullmatch(r'tmdb:\d+',alt_id)) or bool(re.fullmatch(r'tvmaze:\d+',alt_id))
   if alt and allowed:
    fresh=metadata(alt_id,e['type'],alt) if is_imdb_id(alt_id) else dict(alt)
    m={**alt,**fresh,'id':alt_id,'type':e['type']}
   else:
    suggested=None if norm(e.get('name',''))=='femaledog' else (suggested_candidate or suggestion(e))
    if suggested:
     fresh=metadata(suggested['id'],e['type'],suggested)
     m={**suggested,**fresh,'id':suggested['id'],'type':e['type']}
    else:m=None
  if m:m=finalize_provider_metadata(e,m,c)
  # Cinemeta often omits original_language. Enrich only from independent
  # provider evidence tied to this exact IMDb/TMDB/TVmaze identity; never infer
  # from the regional feed label, dubbing, subtitles or OTT platform.
  if m and not original_language_matches(e,m):
   m=enrich_original_language(e,m)
  if m and not str(m.get('id','')).startswith('tt'):
   alias=IMDB_ALIAS_BY_METADATA.get(alternate.key(e['type'],str(m.get('id',''))))
   if alias:
    previous=m;fresh=metadata(alias,e['type'],previous)
    m={**previous,**fresh,'id':alias,'type':e['type']}
    m['poster']=m.get('poster') or previous.get('poster')
    m['description']=m.get('description') or previous.get('description') or ''
    m['releaseInfo']=m.get('releaseInfo') or previous.get('releaseInfo') or ''
    m['genres']=m.get('genres') or previous.get('genres') or []
    m['_partial']=not metadata_is_complete(m,e['type'])
  if m and not (is_imdb_id(m.get('id')) or re.fullmatch(r'tmdb:\d+',str(m.get('id',''))) or re.fullmatch(r'tvmaze:\d+',str(m.get('id','')))):m=None
  if m and m.get('id') in DISPLAY_NAME_OVERRIDES:m['name']=DISPLAY_NAME_OVERRIDES[m['id']]
  if m and m.get('id') in IMDB_RATING_OVERRIDES:m['imdbRating']=IMDB_RATING_OVERRIDES[m['id']]
  if not m or not metadata_is_complete(m,e['type']):
   reason='Provider identity found but metadata is incomplete: '+', '.join(m.get('_metadataMissingFields',[])) if m else 'Provider resolution exhausted without a unique verified IMDb/TMDB/TVmaze identity.'
   return key,{'checkedAt':NOW.isoformat(),'alternatePolicy':alternate.RESOLVER_POLICY,'reason':reason,
               'candidateId':(m or {}).get('id'),'metadataMissingFields':(m or {}).get('_metadataMissingFields',[]),
               'diagnostics':resolver_diagnostics(e,{'id':(m or {}).get('id')},m,pool)},None
  m['_metadataCheckedAt']=NOW.isoformat();m['_alternatePolicy']=alternate.POLICY
  return key,{'id':m['id'],'checkedAt':NOW.isoformat(),'alternatePolicy':alternate.RESOLVER_POLICY,'method':m.get('metadataSource','IMDb/TMDB/TVmaze verified metadata')},m
 def safe_resolve(pair):
  try:return resolve(pair)
  except Exception as exc:
   key,e=pair
   message=f"{e.get('name','Unknown title')}: {type(exc).__name__}: {exc}"
   resolve_errors.append(message)
   print('RESOLVE ERROR',message,flush=True)
   return key,{'checkedAt':NOW.isoformat(),'alternatePolicy':alternate.RESOLVER_POLICY,'reason':'Temporary resolver error; queued for retry'},None
 with ThreadPoolExecutor(max_workers=4) as ex:
  for n,(key,match,m) in enumerate(ex.map(safe_resolve,work),1):
   matches[key]=match
   if m:metas[alternate.key(m['type'],m['id'])]=m
   if n%10==0:save('matches.json',matches);save('metadata.json',metas);print('MATCHED',n,'/',len(work),flush=True)
 save('matches.json',matches)
 catalogs={f'dobins_{LANGS[l]}_{t}':[] for l in LANGS for t in ('movie','series')};seen={k:set() for k in catalogs}
 previous_ids={cid:{str(x.get('id')) for x in items} for cid,items in old_catalogs.items()}
 added_at=filter_series_added_index(load('catalog-added.json',{}))
 for e in ordered:
  key=e['language']+'|'+e['type']+'|'+norm(e['name']);match=matches.get(key,{});mid=match.get('id');cid=f'dobins_{LANGS[e["language"]]}_{e["type"]}'
  if mid and not (is_imdb_id(mid) or re.fullmatch(r'tmdb:\d+',str(mid)) or re.fullmatch(r'tvmaze:\d+',str(mid))):
   unmatched.append({'name':e['name'],'language':e['language'],'type':e['type'],'ottDate':e['ottDate'],'reason':'Regional catalog requires a verified IMDb, TMDB or TVmaze ID','sources':list(dict.fromkeys(e.get('sources') or ([e.get('source')] if e.get('source') else []))),'platforms':e.get('platforms') or [],'detail':e.get('detail'),'sourceRecord':e.get('sourceRecord') or {},'resolverDiagnostics':resolver_diagnostics(e,match,metas.get(alternate.key(e['type'],mid),{}) if mid else None,pool)});continue
  if not mid or alternate.key(e['type'],mid) not in metas:
   unmatched.append({'name':e['name'],'language':e['language'],'type':e['type'],'ottDate':e['ottDate'],'reason':match.get('reason','Awaiting metadata backfill'),'sources':list(dict.fromkeys(e.get('sources') or ([e.get('source')] if e.get('source') else []))),'platforms':e.get('platforms') or [],'detail':e.get('detail'),'sourceRecord':e.get('sourceRecord') or {},'resolverDiagnostics':resolver_diagnostics(e,match,candidate_pool=pool)});continue
  if mid in seen[cid]:continue
  seen[cid].add(mid);m=metas[alternate.key(e['type'],mid)]
  if not metadata_is_complete(m,e['type']):
   unmatched.append({'name':e['name'],'language':e['language'],'type':e['type'],'ottDate':e['ottDate'],
    'reason':'Provider ID resolved, but required IMDb/TMDB/TVmaze metadata is incomplete.',
    'metadataMissingFields':m.get('_metadataMissingFields',[]),
    'sources':list(dict.fromkeys(e.get('sources') or ([e.get('source')] if e.get('source') else []))),
    'platforms':e.get('platforms') or [],'detail':e.get('detail'),'sourceRecord':e.get('sourceRecord') or {},
    'resolverDiagnostics':resolver_diagnostics(e,match,m,pool)})
   continue
  aid=alternate.artid(e['type'],mid);poster=e.get('poster') or m.get('poster');poster=re.sub(r'/w\d+/','/w780/',poster) if poster and 'image.tmdb.org' in poster else poster
  if not poster:
   unmatched.append({'name':e['name'],'language':e['language'],'type':e['type'],'ottDate':e['ottDate'],
    'reason':'Identity matched, but no verified poster was available; retained for metadata backfill.',
    'sources':list(dict.fromkeys(e.get('sources') or ([e.get('source')] if e.get('source') else []))),
    'platforms':e.get('platforms') or [],'detail':e.get('detail'),'sourceRecord':e.get('sourceRecord') or {},
    'resolverDiagnostics':{**resolver_diagnostics(e,match,m,pool),'stage':'metadata_incomplete_missing_poster'}})
   continue
  previous=m.get('artwork',{});m['artwork']={'posters':list(dict.fromkeys(x for x in ([f'https://api.ratingposterdb.com/t0-free-rpdb/imdb/poster-default/{mid}.jpg'] if mid.startswith('tt') else [])+[poster,m.get('poster')]+([f'https://images.metahub.space/poster/medium/{mid}/img'] if mid.startswith('tt') else []) if x)),'backgrounds':list(dict.fromkeys(x for x in [m.get('background')]+([f'https://images.metahub.space/background/medium/{mid}/img'] if mid.startswith('tt') else []) if x))}
  m['artwork']['logos']=list(dict.fromkeys(x for x in [m.get('logo')]+([f'https://images.metahub.space/logo/medium/{mid}/img'] if mid.startswith('tt') else []) if x and not x.startswith(BASE)))
  if not m.get('name'):m['name']=e.get('name') or str(mid)
  if not m.get('_logoFallback'):m['_logoFallback']=title_logo(m['name'])
  episode_at,new_episodes=episode_badges.latest(m.get('videos',[]),NOW) if e['type']=='series' else (None,False)
  if episode_at and episode_at[:10]>e['ottDate']:e['ottDate']=episode_at[:10]
  m['availability']=e.get('availability',[])
  release_label,original_release_date,label_date=release_classification(e,m)
  digital_date=event_digital_date(e)
  display_date=label_date or e['ottDate']
  display_kind='digital' if digital_date else e.get('releaseKind','digital')
  m['ott']={'date':digital_date or e['ottDate'],'kind':display_kind,'platforms':e['platforms'],'sources':e['sources']}
  description_label=release_description_label(e,release_label,TODAY)
  added_key=cid+'|'+str(mid)
  if should_stamp_catalog_first_seen(cid,e['type'],mid,previous_ids,added_at):
   added_at[added_key]=NOW.isoformat()
  imdb_alias=next((str(value) for value in [m.get('imdb_id'),m.get('imdbId'),m.get('imdb'),(m.get('externals') or {}).get('imdb'),(m.get('externalIds') or {}).get('imdb')] if isinstance(value,str) and is_imdb_id(value)),None)
  if is_imdb_id(mid):imdb_alias=mid
  if e['type']=='series' and imdb_alias and added_key in added_at:added_at[cid+'|'+imdb_alias]=added_at[added_key]
  added_time=None
  if e['type']=='series' and added_key in added_at:
   try:added_time=datetime.fromisoformat(added_at[added_key])
   except (TypeError,ValueError):added_time=None
  just_added=is_just_added_title(e,added_time)
  poster_version=str(m.get('_metadataCheckedAt') or m.get('_alternatePolicy') or '1')
  poster_url=BASE+'/art/poster/'+aid+('?badge=just-added&v='+poster_version if just_added else '?v='+poster_version)
  catalogs[cid].append({'id':mid,'imdbId':imdb_alias,'type':e['type'],'name':m['name'],'poster':poster_url,'posterVersion':poster_version,'posterShape':'poster','background':BASE+'/art/background/'+aid,'logo':BASE+'/art/logo/'+aid,'releaseInfo':str(m.get('releaseInfo','')),'metadataSource':m.get('metadataSource','https://v3-cinemeta.strem.io/'),'imdbRating':m.get('imdbRating'),'genres':m.get('genres',[]),'description':f"{description_label} ({display_kind}): {display_date} · {', '.join(e['platforms'])}\n\n"+(m.get('description') or e.get('description') or ''),'releaseDate':e['ottDate'],'releaseKind':e.get('releaseKind','digital'),'releaseStatus':'upcoming' if display_date>TODAY else 'available','releaseLabel':release_label,'releaseLabelDate':label_date,'originalReleaseDate':original_release_date,'availability':e.get('availability',[]),'physicalReleases':e.get('physicalReleases',[]),'theatricalReleases':e.get('theatricalReleases',[]),'ottDate':digital_date,'platforms':e['platforms'],'sources':e['sources'],'language':e['language'],'releaseDateBasis':e.get('releaseDateBasis','source release'),'latestEpisodeReleasedAt':episode_at,'hasNewEpisodes':new_episodes,'nextEpisodeReleaseAt':episode_badges.upcoming(m.get('videos',[]),NOW,m.get('seasons',[])) if e['type']=='series' else None,'justAdded':just_added,'catalogAddedAt':added_at.get(added_key)})
 for cid,ms in catalogs.items():
  expected_language=next((language for language,code in LANGS.items() if cid.startswith('dobins_'+code+'_')),None)
  append_legacy_series(ms,old_catalogs.get(cid,[]),TODAY,metas,require_metadata=True,expected_language=expected_language)
  if cid.endswith('_series'):
   for item in ms:
    item['nextEpisodeReleaseAt']=episode_badges.upcoming(metas.get(alternate.key('series',item['id']),{}).get('videos',[]),NOW,metas.get(alternate.key('series',item['id']),{}).get('seasons',[]))
    item['latestEpisodeReleasedAt'],item['hasNewEpisodes']=episode_badges.latest(metas.get(alternate.key('series',item['id']),{}).get('videos',[]),NOW)
    if item['latestEpisodeReleasedAt'] and item['latestEpisodeReleasedAt'][:10]>(item.get('releaseDate') or ''):item['releaseDate']=item['latestEpisodeReleasedAt'][:10]
  ms.sort(key=catalog_sort_key,reverse=True)
  if not ms and old_catalogs.get(cid):
   catalogs[cid]=old_catalogs[cid]
   catalogs[cid].sort(key=catalog_sort_key,reverse=True)
 save('catalog-added.json',added_at)
 language_conflicts=exclude_explicit_language_conflicts(catalogs,metas)
 save('language-conflicts.json',{'generatedAt':NOW.isoformat(),
      'policy':'exclude only when provider metadata explicitly confirms a conflicting original language; retain missing-language titles for diagnostic review',
      'count':len(language_conflicts),'byCatalog':{cid:sum(1 for row in language_conflicts if row['catalog']==cid) for cid in catalogs},
      'items':language_conflicts})
 exclusion_ledger=build_exclusion_ledger(events,catalogs,matches,metas,unmatched,language_conflicts,NOW.isoformat(),old_catalogs)
 save('excluded-titles.json',exclusion_ledger)
 for items in catalogs.values():items.sort(key=catalog_sort_key,reverse=True)
 sort_audit={}
 for cid,items in catalogs.items():
  dates=[catalog_sort_date(item) for item in items]
  kinds=sorted({str(item.get('releaseKind') or 'unknown') for item in items})
  sort_keys=[catalog_sort_key(item) for item in items]
  phase_date_sorted=sort_keys==sorted(sort_keys,reverse=True)
  phase_dates={}
  for item in items:phase_dates.setdefault(catalog_sort_phase(item),[]).append(catalog_sort_date(item))
  newest_first_within_phase=all(values==sorted(values,reverse=True) for values in phase_dates.values())
  sort_audit[cid]={'count':len(items),'sortedNewestToOldest':newest_first_within_phase,'sortedByReleasePhaseThenDate':phase_date_sorted,'newestDate':max(dates) if dates else None,'oldestDate':min(dates) if dates else None,'missingReleaseDates':sum(1 for day in dates if not day),'releaseKinds':{kind:sum(1 for item in items if str(item.get('releaseKind') or 'unknown')==kind) for kind in kinds}}
  if not newest_first_within_phase or not phase_date_sorted:
   raise RuntimeError('Catalog ordering audit failed for '+cid)
 malayalam_audit,malayalam_errors=validate_malayalam_catalogs(catalogs,metas)
 if malayalam_errors:
  save('metadata.json',metas);save('unmatched.json',unmatched)
  print('MALAYALAM METADATA AUDIT FAILED',json.dumps(malayalam_errors[:20]),flush=True)
  raise RuntimeError('Catalog metadata integrity audit failed: %s of %s catalog entries failed; last-good catalogs retained' % (len(malayalam_errors),malayalam_audit['checked']))
 if any(not catalogs[c] for c in catalogs):
  save('metadata.json',metas);save('unmatched.json',unmatched);raise RuntimeError('An empty catalog would be published; retaining last-good catalogs while metadata backfills')
 # Audit recent releases from every active discovery source, not only OTTChecker.
 # This prevents a source-specific blind spot from making the audit look healthy
 # while DailyOTT, Cinebuds or another collector has detected the same release.
 catalog_ids={cid:{str(x.get('id')) for x in items} for cid,items in catalogs.items()}
 recent_start=(date.fromisoformat(TODAY)-timedelta(days=35)).isoformat()
 recent_release_items=[]
 for e in events:
  sources=e.get('sources') or ([e.get('source')] if e.get('source') else [])
  day=recent_release_audit_date(e)
  if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) or day<recent_start or day>TODAY:continue
  key=e['language']+'|'+e['type']+'|'+norm(e['name'])
  match=matches.get(key,{})
  mid=str(match.get('id') or e.get('_verifiedImdbId') or '')
  meta=metas.get(alternate.key(e['type'],mid),{}) if mid else {}
  original=str(meta.get('original_language') or meta.get('originalLanguage') or '').lower()
  expected=LANGS[e['language']]
  complete=bool(mid and meta.get('id')==mid and metadata_is_complete(meta,e['type']))
  published=bool(mid and mid in catalog_ids.get(f"dobins_{expected}_{e['type']}",set()))
  language_conflict=bool(original and not original_language_matches({'language':e['language']},meta))
  state='published' if published else 'language_conflict_quarantined' if language_conflict else 'matched_not_published' if complete else 'metadata_incomplete' if mid else 'unmatched'
  reason=('Provider confirms a different original language; excluded from this regional catalog' if language_conflict else match.get('reason') or match.get('method') or ('Title identity is not yet resolved' if not mid else 'Matched identity is not yet metadata-complete' if not complete else 'Matched metadata is not yet present in the target catalog'))
  recent_release_items.append({'title':e['name'],'language':e['language'],'type':e['type'],'releaseDate':day,'releaseDateBasis':'first-verified-digital-arrival' if e.get('type')=='movie' else 'series-release-event','id':mid or None,'matchState':state,'matchReason':reason,'platforms':e.get('platforms') or [],'sources':list(dict.fromkeys(sources)),'detail':e.get('detail'),'resolverDiagnostics':resolver_diagnostics(e,match,meta,pool,published=published)})
 recent_counts={}
 for row in recent_release_items:recent_counts[row['matchState']]=recent_counts.get(row['matchState'],0)+1
 recent_release_audit={'generatedAt':NOW.isoformat(),'badgePolicy':'first-verified-digital-arrival-v1','windowDays':35,'source':'all active discovery sources (rolling 35-day window)','detected':len(recent_release_items),'byMatchState':recent_counts,'items':recent_release_items}
 save('recent-release-audit.json',recent_release_audit)
 blocked=[row for row in recent_release_items if row['matchState']=='matched_not_published']
 if blocked:
  save('metadata.json',metas);save('unmatched.json',unmatched)
  raise RuntimeError('Recent releases from active discovery sources resolved to complete metadata but were not published: '+', '.join(x['title'] for x in blocked[:10]))
 save('metadata.json',metas);save('catalogs.json',catalogs);save('unmatched.json',unmatched)
 # Publish a dedicated upcoming-release index only after a real IMDb ID and
 # complete metadata have been resolved. Unmatched source rows remain diagnostic
 # data in unmatched.json and can never leak into the user-facing upcoming feed.
 upcoming_rows=catalog_upcoming_index(catalogs,TODAY)
 save('upcoming.json',{'generatedAt':NOW.isoformat(),'policy':'confirmed-source-matched-id-v2','count':len(upcoming_rows),'items':upcoming_rows})
 # Keep a full discovery ledger alongside the strict public feed. This makes
 # source coverage and unresolved titles visible without weakening publication
 # rules or assigning speculative IDs.
 previous_discovery=load('upcoming-discovery.json',{})
 previous_discovery_items=previous_discovery.get('items',[]) if isinstance(previous_discovery,dict) else []
 previous_retired_items=previous_discovery.get('retiredItems',[]) if isinstance(previous_discovery,dict) else []
 catalog_ids={cid:{str(x.get('id')) for x in items} for cid,items in catalogs.items()}
 discovery={}
 for e in events:
  day=str(e.get('ottDate') or '')[:10]
  if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) or day<TODAY or e.get('releaseKind','digital')!='digital':continue
  lang=e.get('language');typ=e.get('type');name=str(e.get('name') or '').strip()
  if lang not in LANGS or typ not in ('movie','series') or not name:continue
  key=lang+'|'+typ+'|'+norm(name)
  match=matches.get(key,{})
  mid=str(match.get('id') or e.get('_verifiedImdbId') or '')
  meta=metas.get(alternate.key(typ,mid),{}) if mid else {}
  complete=bool(mid and meta.get('id')==mid and metadata_is_complete(meta,typ))
  cid=f'dobins_{LANGS[lang]}_{typ}'
  published=bool(mid and mid in catalog_ids.get(cid,set()))
  state='published' if published else 'matched_not_published' if complete else 'metadata_incomplete' if mid else 'unmatched'
  rowkey=(lang,typ,norm(name),day)
  if rowkey not in discovery:
   discovery[rowkey]={'title':name,'language':lang,'type':typ,'releaseDate':day,
    'platforms':list(dict.fromkeys(e.get('platforms') or [])),
    'sources':list(dict.fromkeys(e.get('sources') or ([e.get('source')] if e.get('source') else []))),
    'confirmed':bool(e.get('confirmed')),'releaseDateBasis':e.get('releaseDateBasis'),
    'detail':e.get('detail'),'matchId':mid or None,'matchState':state,
    'matchReason':match.get('reason') or match.get('method') or ('Title identity is not yet resolved' if not mid else 'Matched identity is not yet metadata-complete' if not complete else 'Matched metadata is not yet present in the target catalog'),
    'metadataComplete':complete,'metadataSource':meta.get('metadataSource') or match.get('method'),'resolverDiagnostics':resolver_diagnostics(e,match,meta,pool,published=published),
    'metadataFields':{'poster':bool(meta.get('poster')),'description':bool(meta.get('description')),
     'genres':bool(meta.get('genres')),'releaseInfo':bool(meta.get('releaseInfo'))},
    'catalog':cid if published else None}
  else:
   prior=discovery[rowkey]
   prior['sources']=list(dict.fromkeys(prior['sources']+(e.get('sources') or ([e.get('source')] if e.get('source') else []))))
   prior['platforms']=list(dict.fromkeys(prior['platforms']+(e.get('platforms') or [])))
   prior['confirmed']=prior['confirmed'] or bool(e.get('confirmed'))
   if not prior.get('detail') and e.get('detail'):prior['detail']=e['detail']
   if prior['matchState']!='published' and state=='published':
    prior.update(matchId=mid,matchState=state,matchReason=match.get('reason') or match.get('method'),metadataComplete=complete,metadataSource=meta.get('metadataSource') or match.get('method'),catalog=cid)
 discovery_rows=sorted(discovery.values(),key=lambda x:(x['releaseDate'],x['language'],x['type'],x['title']))
 newly_retired=source_history(previous_discovery_items,discovery_rows)
 retained_retired={ (x.get('language'),x.get('type'),norm(x.get('title','')),x.get('previousReleaseDate'),x.get('matchState')):x for x in previous_retired_items if isinstance(x,dict) }
 for row in newly_retired:
  retained_retired[(row.get('language'),row.get('type'),norm(row.get('title','')),row.get('previousReleaseDate'),row.get('matchState'))]=row
 retired_rows=sorted(retained_retired.values(),key=lambda x:(x.get('previousReleaseDate') or '',x.get('language') or '',x.get('title') or ''),reverse=True)[:300]
 retired_counts={}
 for row in retired_rows:retired_counts[row['matchState']]=retired_counts.get(row['matchState'],0)+1
 discovery_counts={'total':len(discovery_rows),'byLanguage':{},'byType':{},'byMatchState':{},'bySource':{}}
 for row in discovery_rows:
  for field,value in [('byLanguage',row['language']),('byType',row['type']),('byMatchState',row['matchState'])]:
   discovery_counts[field][value]=discovery_counts[field].get(value,0)+1
  for source in row['sources']:discovery_counts['bySource'][source]=discovery_counts['bySource'].get(source,0)+1
 source_coverage=next((x.get('languageCoverage') for x in health if x.get('source')=='Per-language source coverage'),{})
 if not source_coverage:
  source_coverage={language:{'checkedSources':0,'healthySources':0,'failedSources':0,'sourcesWithRecords':0,'detectedRecords':0,'coverageStatus':'degraded','sources':[]} for language in LANGS}
 coverage_degraded=[language for language,summary in source_coverage.items() if summary.get('healthySources',0)<2 or summary.get('sourcesWithRecords',0)<2 or summary.get('sourcesWithMovieRecords',0)<2 or summary.get('sourcesWithSeriesRecords',0)<2]
 if coverage_degraded:
  health.append({'source':'Minimum independent source coverage','url':'internal://source-coverage-gate','state':'partial','records':0,
                 'error':'Fewer than two healthy independent publisher domains with actual title detections for: '+', '.join(coverage_degraded)})
 malayalam_review=[x for x in unmatched if x.get('language')=='malayalam']
 malayalam_review_counts={'total':len(malayalam_review),'byType':{}}
 for row in malayalam_review:malayalam_review_counts['byType'][row['type']]=malayalam_review_counts['byType'].get(row['type'],0)+1
 save('upcoming-discovery.json',{'generatedAt':NOW.isoformat(),'policy':'source-ledger-v1; unverified candidates are diagnostic only and are never published to upcoming.json','counts':discovery_counts,'items':discovery_rows,'retiredItems':retired_rows,'retiredCounts':retired_counts,'malayalamReview':{'policy':'Unmatched Malayalam source detections are held out until an unambiguous IMDb or TMDB identity and complete metadata are verified.','counts':malayalam_review_counts,'items':malayalam_review},'sourceHealth':health,'sourceCoverage':source_coverage,'coveragePolicy':'Each language requires at least two healthy independent publisher domains with actual movie and series detections; failed feeds remain visible and trigger retry.'})
 upcoming_source_summary={}
 for item in upcoming_rows:
  for source in item['sources']:
   row=upcoming_source_summary.setdefault(source,{'matchedTitles':0,'imdbIds':[]})
   row['matchedTitles']+=1;row['imdbIds'].append(item['id'])
 freshness={}
 pending_by_catalog={cid:0 for cid in catalogs}
 checked_by_catalog={cid:0 for cid in catalogs}
 for item in unmatched:
  cid=f"dobins_{LANGS[item['language']]}_{item['type']}"
  if cid in pending_by_catalog:pending_by_catalog[cid]+=1
 for event in events:
  cid=f"dobins_{LANGS[event['language']]}_{event['type']}"
  if cid in checked_by_catalog:checked_by_catalog[cid]+=1
 for cid,items in catalogs.items():
  latest=max(items,key=lambda x:str(x.get('latestEpisodeReleasedAt') or x.get('ottDate') or x.get('releaseDate') or ''),default=None)
  freshness[cid]={'count':len(items),'generatedAt':NOW.isoformat(),'latestEntry':None if not latest else {'id':latest.get('id'),'name':latest.get('name'),'releaseDate':latest.get('latestEpisodeReleasedAt') or latest.get('ottDate') or latest.get('releaseDate'),'hasNewEpisodes':latest.get('hasNewEpisodes',False)}}
 status={'name':'Dobins Indian Catalog','policy':POLICY,'releasePolicy':physical.POLICY,'metadataPolicy':alternate.POLICY,'seriesPolicy':series_sources.POLICY,'updatedAt':NOW.isoformat(),'lastMatchRetryAt':NOW.isoformat(),'lastSuccessCycle':cycle(),'timezone':'Asia/Muscat','schedule':'Every two hours daily, including 00:00 (Asia/Muscat); checked every 30 minutes with retries','sources':health,'counts':{k:len(v) for k,v in catalogs.items()},'catalogFreshness':freshness,'pendingMatchesByCatalog':pending_by_catalog,'checkedCandidatesByCatalog':checked_by_catalog,'artworkPolicy':'BetterPosters proxy for Just Added and upcoming date badges; RPDB/source artwork fallbacks; original title logos with readable PNG fallback','catalogSortAudit':sort_audit,'movieSortPolicy':'Earliest verified digital/OTT date wins when available; otherwise earliest theatrical date, then physical; catalog arrays newest-to-oldest.','pendingMatches':len(unmatched),'checkedCandidates':len(events),'malayalamMetadataAudit':malayalam_audit,'upcoming':{'matchedTitles':len(upcoming_rows),'bySource':upcoming_source_summary,'policy':'Only confirmed future dates with validated IMDb, TMDB or TVmaze catalog IDs are published; IMDb aliases are included when verified.'},'upcomingDiscovery':{**discovery_counts,'malayalamReviewCount':malayalam_review_counts['total']},'recentReleaseAudit':recent_release_audit,'sourceCoverage':source_coverage,'coveragePolicy':'Each language requires at least two healthy independent publisher domains with actual movie and series detections; failed feeds remain visible and trigger retry.','errors':resolve_errors}
 save('status.json',status);print('SUCCESS',json.dumps(status),flush=True)
if __name__=='__main__':
 try:build()
 except Exception as e:
  s=load('status.json',{});s.update(lastAttemptAt=NOW.isoformat(),errors=[str(e)]);save('status.json',s);print('FAILED; last-good catalogs retained:',str(e),flush=True);raise

# Explicit post-merge full refresh trigger: 2026-12-04; no runtime behavior change.
