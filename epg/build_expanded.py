import collections,copy,csv,gzip,hashlib,json,re,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
import xml.etree.ElementTree as E
import analyse as a
from schedule_merge import merge_choices
BASE=a.BASE
OUT=Path(__file__).resolve().parent/'output'
OUT.mkdir(exist_ok=True)
URLS=json.loads((BASE/'source_urls.json').read_text())
URLS.update({'free-epg.xml':'https://www.free-epg.de/api/epg/in.xml.gz',
 'open-india.xml':'https://www.open-epg.com/files/india.xml.gz',
 'tvepg-jio.xml':'https://raw.githubusercontent.com/mitthu786/tvepg/main/jiotv/epg.xml.gz',
 'us-filtered.xml':'https://iptv-epg.org/files/epg-us.xml.gz'})
NOW=a.NOW
MUSCAT=timezone(timedelta(hours=4))
D=a.analyse()

def clean(ps):
 seen=set();out=[]; overlaps=0
 for st,en,p in sorted(ps,key=lambda x:(x[0],x[1])):
  key=(st,en,p.findtext('title',''))
  if key in seen:continue
  seen.add(key)
  if out and st<out[-1][1]:
   overlaps+=1;continue
  out.append((st,en,p))
 return out,overlaps

def coverage(ps):
 start=NOW;end=NOW+timedelta(hours=24)
 return sum(max(0,(min(en,end)-max(st,start)).total_seconds()) for st,en,p in ps)

epg=E.Element('tv',{'generator-info-name':'IPTV-org India mapped EPG; audited source schedules','date':NOW.strftime('%Y%m%d%H%M%S +0000')})
rows=[]; evidence=[];chosenstats=collections.Counter();programme_source_counts=collections.Counter();dates=[];removed=0
for entry in a.ENTRIES:
 cid=entry['id']; choices=[];candidate_count=0
 candidate_evidence=[]
 for source,d in D.items():
  match=d['candidates'].get(cid)
  if not match:continue
  candidate_count+=1;sid,method=match
  ps,overlaps=clean(d['programmes'].get(sid,[]))
  current=[p.findtext('title','') for st,en,p in ps if st<=NOW<en]
  candidate_evidence.append({'playlist_id':cid,'source':URLS.get(source,source),'source_id':sid,
      'method':method,'has_future_schedule':bool(ps),'future_programmes':len(ps),
      'title_at_check_time':' | '.join(current),
      'coverage_next24h_minutes':round(coverage(ps)/60,1) if ps else 0,
      'last_stop':max(en for st,en,p in ps).astimezone(MUSCAT).isoformat() if ps else '',
      'overlapping_entries_excluded':overlaps,'programme_entries_used':0,
      'overlapping_entries_not_used':0,'selected_as_primary':False,'used_in_published_schedule':False})
  if not ps:continue
  # Require useful near-term coverage, favour coverage and horizon over an inflated row count.
  score=(bool(current),coverage(ps),max(en for st,en,p in ps),-overlaps,len(ps))
  choices.append((score,source,sid,method,ps,overlaps))
 row={'playlist_id':cid,'name':entry['canonical'],'feed':entry['feed'],
      'status':'NO_CONFIDENT_IDENTITY_MATCH_IN_CHECKED_SOURCES' if not candidate_count else 'IDENTITY_FOUND_BUT_NO_USABLE_FUTURE_SCHEDULE',
      'identity_candidate_sources':candidate_count,'candidate_sources':';'.join(x['source'] for x in candidate_evidence),
      'candidate_source_ids':';'.join(x['source_id'] for x in candidate_evidence),
      'candidate_matching_methods':';'.join(x['method'] for x in candidate_evidence),
      'sources_checked':len(D),'sources_with_future_schedules':len(choices),
      'selected_source':'','source_channel_id':'','matching_method':'','programmes':0,
      'programme_sources_used':'','supplemental_sources':'',
      'current_programme':'','next24h_coverage_minutes':0,'schedule_start_muscat':'','schedule_end_muscat':'',
      'gaps_over15min':0,'overlaps_excluded':0}
 if choices:
  primary,merged,used_counts,skipped_counts=merge_choices(choices)
  score,source,sid,method,ps,primary_overlaps=primary
  removed+=sum(x[5] for x in choices)+sum(skipped_counts.values())
  ch=E.SubElement(epg,'channel',id=cid);E.SubElement(ch,'display-name').text=entry['label']
  for st,en,p,used_source,used_sid,used_method in merged:
   q=copy.deepcopy(p);q.set('channel',cid)
   q.set('start',st.astimezone(MUSCAT).strftime('%Y%m%d%H%M%S %z'))
   q.set('stop',en.astimezone(MUSCAT).strftime('%Y%m%d%H%M%S %z'))
   epg.append(q);dates.append((st,en));programme_source_counts[used_source]+=1
  current=[p.findtext('title','') for st,en,p,src,srcid,srcmethod in merged if st<=NOW<en]
  used_urls=[URLS.get(src,src) for src,count in used_counts.items() if count]
  supplemental=[URLS.get(src,src) for src,count in used_counts.items() if count and src!=source]
  row.update(status='MATCHED_FUTURE_SOURCE_SCHEDULE',selected_source=URLS.get(source,source),source_channel_id=sid,
             matching_method=method,programmes=len(merged),programme_sources_used=';'.join(used_urls),
             supplemental_sources=';'.join(supplemental),current_programme=' | '.join(current),
             next24h_coverage_minutes=round(coverage([(st,en,p) for st,en,p,_,_,_ in merged])/60,1),
             schedule_start_muscat=min(st for st,en,p,_,_,_ in merged).astimezone(MUSCAT).isoformat(),
             schedule_end_muscat=max(en for st,en,p,_,_,_ in merged).astimezone(MUSCAT).isoformat(),
             gaps_over15min=sum((merged[i][0]-merged[i-1][1]).total_seconds()>900 for i in range(1,len(merged))),
             overlaps_excluded=sum(x[5] for x in choices)+sum(skipped_counts.values()))
  chosenstats[source]+=1
 for item in candidate_evidence:
  src=next((name for name,url in URLS.items() if url==item['source']),item['source'])
  item['programme_entries_used']=used_counts.get(src,0) if choices else 0
  item['overlapping_entries_not_used']=skipped_counts.get(src,0) if choices else 0
  item['selected_as_primary']=bool(choices and src==source)
  item['used_in_published_schedule']=item['programme_entries_used']>0
 evidence.extend(candidate_evidence)
 rows.append(row)
ids={c.get('id') for c in epg.findall('channel')};expected={e['id'] for e in a.ENTRIES}
assert len(rows)==len(expected) and len(rows)>0
assert len(ids)==sum(bool(r['programmes']) for r in rows)
assert ids<=expected
assert all(p.get('channel') in ids for p in epg.findall('programme'))
assert all(a.parse_date(p.get('stop'))>a.parse_date(p.get('start')) for p in epg.findall('programme'))
assert all(a.parse_date(p.get('stop'))>NOW for p in epg.findall('programme'))
payload=E.tostring(epg,encoding='utf-8',xml_declaration=True)
E.fromstring(payload);gz=gzip.compress(payload);assert gzip.decompress(gz)==payload
(BASE/'India_EPG.xml').write_bytes(payload)
(OUT/'India_EPG.xml.gz').write_bytes(gz)
def csvwrite(name,data):
 with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
csvwrite('Channel_Matching_Report.csv',rows)
csvwrite('Source_Crosscheck_Report.csv',evidence)
csvwrite('Unresolved_Channels.csv',[r for r in rows if not r['programmes']])
summary={'checked_utc':NOW.isoformat(),'playlist_url':'https://iptv-org.github.io/iptv/countries/in.m3u',
 'playlist_sha256':hashlib.sha256((BASE/'playlist.m3u').read_bytes()).hexdigest(),
 'playlist_channel_ids':len(rows),'matched_ids':len(ids),'unresolved_ids':len(rows)-len(ids),
 'programmes':len(epg.findall('programme')),'sources_with_parsed_guides':len(D),
 'selected_source_counts':dict(chosenstats),'programme_source_counts':dict(programme_source_counts),
 'unresolved_reason_counts':dict(collections.Counter(r['status'] for r in rows if not r['programmes'])),
 'channels_without_identity_candidates':sum(r['identity_candidate_sources']==0 for r in rows),
 'channels_with_identity_but_no_future_schedule':sum(r['identity_candidate_sources']>0 and not r['programmes'] for r in rows),
 'channels_with_current_programme':sum(bool(r['current_programme']) for r in rows),
 'channels_with_full_next24h':sum(r['next24h_coverage_minutes']>=1439 for r in rows),
 'earliest_programme_start':min(st for st,en in dates).isoformat(),'last_programme_stop':max(en for st,en in dates).isoformat(),
 'source_overlaps_removed':removed,'channels_with_source_gaps':sum(r['gaps_over15min']>0 for r in rows),
 'source_rejected_entries':{s:d['rejected'] for s,d in D.items()},
 'source_punctuation_reference_repairs':{s:d.get('repaired_references',[]) for s,d in D.items()},
 'blocked_or_missing_feeds':{'https://epgshare01.online/epgshare01/epg_ripper_IN1.xml.gz':'HTTP 403',
  'https://raw.githubusercontent.com/epgshare01/share01/master/epg_ripper_IN1.xml.gz':'HTTP 404',
  'https://jtbsclassic.dpdns.org/epg/':'HTTP 403'},
 'limitations':['Programme titles/times are supplier-derived, not verified against live broadcasts.',
 'Only confident identities with usable future programmes count as covered.',
 'Blank/No Data placeholders and expired programmes excluded.',
 'Schedules are merged from independently matched providers only where programme intervals do not overlap; the highest-ranked source wins conflicts.',
 'HD/regional/digital feeds remain separate unless registry or station-ID evidence supports a match.',
 'The hosted feed is refreshed daily by GitHub Actions; upstream coverage can vary.']}
(OUT/'Validation_Summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print('FINAL_SUMMARY',json.dumps({k:v for k,v in summary.items() if k not in ['source_punctuation_reference_repairs','source_rejected_entries']},indent=2),flush=True)
(BASE/'final_rows.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')

(OUT/'Source_Health_Report.json').write_text((BASE/'source_analysis.json').read_text(),encoding='utf-8')
