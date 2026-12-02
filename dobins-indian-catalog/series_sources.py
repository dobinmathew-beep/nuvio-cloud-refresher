"""Independent, paginated streaming-series discovery with durable verified backfill."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta
from urllib.parse import urlencode
from bs4 import BeautifulSoup
import json,re,subprocess,os
import alternate
POLICY='multi-source-series-v2-provider-metadata'
REGIONAL='https://83e20802dcf1-indian-streams.baby-beamup.club'
PROMO=re.compile(r'\b(trailer|teaser|hangout|press meet|grand launch|promotional|behind the scenes|making of)\b',re.I)
def day(value,today):
 s=str(value or '')[:10]
 try:datetime.strptime(s,'%Y-%m-%d')
 except ValueError:return None
 return s if s<=today else None
def latest_release(m,today,fallback=None):
 # Episode dates are release evidence; modification dates never affect ordering.
 dates=[d for d in [day(v.get('released') or v.get('airdate'),today) for v in m.get('videos',[])] if d]
 first=day(m.get('released') or m.get('premiered'),today)
 if dates:return max(dates),'episode'
 if first:return first,'premiere'
 return day(fallback,today),'premiere'
def tmdb_rows(html,today):
 soup=BeautifulSoup(html,'html.parser');out={}
 for card in soup.select('[data-object-id], div.card, div.item.poster, .media-card'):
  anchor=card.select_one('a[href^="/tv/"]')
  date_node=card.select_one('.release_date, .content p, time')
  img=card.select_one('img.poster, img')
  if not anchor or not date_node:continue
  title_node=anchor.select_one('h2, h3, .title') or card.select_one('h2, h3, .title')
  name=(title_node.get_text(' ',strip=True) if title_node else '') or str((anchor.select_one('img[alt]') or {}).get('alt') or '').strip() or anchor.get_text(' ',strip=True)
  link=anchor.get('href','');mid=re.match(r'/tv/(\d+)',link)
  if not name:continue
  text=date_node.get('datetime') or date_node.get_text(' ',strip=True);d=None
  for fmt in ['%d %B %Y','%b %d, %Y','%B %d, %Y','%Y-%m-%d']:
   try:d=datetime.strptime(text,fmt).date().isoformat();break
   except ValueError:continue
  if not d:continue
  if not mid or d>today or PROMO.search(name):continue
  out[mid[1]]={'name':name,'date':d,'poster':img.get('src','').replace('media.themoviedb.org','image.tmdb.org') if img else None}
 return out

def tvmaze_meta(show,episodes):
 imdb=(show.get('externals') or {}).get('imdb');mid=imdb if re.fullmatch(r'tt\d+',str(imdb)) else 'tvmaze:'+str(show['id'])
 videos=[{'id':mid+':'+str(e['season'])+':'+str(e['number']),'title':e.get('name',''),'season':e['season'],'episode':e['number'],**({'released':e['airdate']+'T00:00:00.000Z'} if e.get('airdate') else {}),**({'thumbnail':e['image']['original']} if e.get('image') else {})} for e in episodes if isinstance(e.get('season'),int) and isinstance(e.get('number'),int)]
 return {'id':mid,'type':'series','name':show['name'],'poster':(show.get('image') or {}).get('original'),'description':BeautifulSoup(show.get('summary') or '','html.parser').get_text(' ',strip=True),'genres':show.get('genres',[]),'released':show.get('premiered'),'releaseInfo':str(show.get('premiered') or '')[:4],'videos':videos,'tvmaze_id':show['id'],'imdb_id':imdb,'metadataSource':show['url']}

def metadata_complete(meta):
 if not isinstance(meta,dict) or meta.get('_partial'):return False
 if meta.get('type')!='series' or not meta.get('id') or not meta.get('name'):return False
 if str(meta.get('metadataSource') or '').lower() in ('verified imdb title/year match','imdb suggestion index'):return False
 poster=bool(meta.get('poster') or (meta.get('artwork') or {}).get('posters'))
 details=bool(str(meta.get('description') or meta.get('overview') or '').strip() or meta.get('releaseInfo') or
              meta.get('released') or meta.get('premiered') or meta.get('genres') or meta.get('videos') or
              meta.get('seasons') or meta.get('cast') or meta.get('director'))
 return poster and details

def resolve_imdb_series(mid,item,get,norm,today):
 """Use Cinemeta first, then IMDb/TMDB/TVmaze for a real metadata payload."""
 event={'name':item['name'],'language':item['language'],'type':'series',
        'ottDate':item.get('releaseDate') or today,
        'poster':item.get('poster'),'sourceRecord':{'imdbId':mid}}
 try:meta=get('https://v3-cinemeta.strem.io/meta/series/'+mid+'.json').get('meta',{})
 except Exception:meta={}
 if meta.get('id')!=mid or meta.get('type')!='series' or not meta.get('name'):meta={}
 if not metadata_complete(meta):
  provider=alternate.resolve(event,get,norm)
  if provider:
   merged={**meta,**{k:v for k,v in provider.items() if v not in (None,'',[],{})}}
   merged['id']=provider.get('id') or mid
   merged['type']='series'
   merged['_partial']=False
   meta=merged
 if not meta.get('poster'):meta['poster']=item.get('poster')
 if not metadata_complete(meta):
  raise ValueError('IMDb identity found but complete IMDb/TMDB/TVmaze series metadata is unavailable')
 return meta

def collect(get,load,save,langs,today,now,norm):
 cache=load('series-sources.json',{'discovery':{},'titles':{}});discovery=cache.setdefault('discovery',{});titles=cache.setdefault('titles',{});health=[];candidates={}
 def listing(lang):
  code=langs[lang];items={};states=[]
  # Read multiple pages; a short first page must not silently cap the catalog.
  seen=set();regional=[];regional_error=None
  for page in range(int(os.environ.get('SERIES_REGIONAL_PAGES','15'))):
   url=f'{REGIONAL}/catalog/series/{code}_series'+(f'/skip={page*20}' if page else '')+'.json'
   try:rows=get(url).get('metas',[])
   except Exception as e:regional_error=str(e);break
   fresh=[x for x in rows if x.get('id') not in seen];seen.update(x.get('id') for x in rows);regional.extend(fresh)
   if not fresh or len(rows)<20:break
  key='regional-'+lang
  if regional:discovery[key]=regional
  else:regional=discovery.get(key,[])
  states.append({'source':'IndianRegional series discovery','language':lang,'url':REGIONAL,'state':'cached' if regional_error and regional else 'failed' if regional_error else 'live','records':len(regional)})
  for m in regional:
   mid=str(m.get('id','')).split('||')[0]
   if not (re.fullmatch(r'tt\d+',mid) or re.fullmatch(r'tmdb:\d+',mid)) or not m.get('name') or PROMO.search(m['name']):continue
   items[lang+'|'+mid]={'language':lang,'name':m['name'],'id':mid,'poster':m.get('poster'),'source':f'{REGIONAL}/catalog/series/{code}_series.json','discoveryKind':'regional'}
  tmdb={};error=None
  for page in range(1,int(os.environ.get('SERIES_TMDB_PAGES','5'))+1):
   form=urlencode({'with_original_language':code,'sort_by':'first_air_date.desc','first_air_date.lte':today,'with_watch_monetization_types':'flatrate|free|ads','watch_region':'IN','page':page,'include_adult':'false','language':'en-US'})
   try:
    html=subprocess.check_output(['curl','-fsSL','--retry','1','--connect-timeout','10','--max-time','40','--data',form,'https://www.themoviedb.org/discover/tv/items']).decode('utf-8','replace');rows=tmdb_rows(html,today)
    if page==1 and not rows and not re.search(r'no (?:results|tv shows|items).*found|there are no',BeautifulSoup(html,'html.parser').get_text(' ',strip=True),re.I):raise ValueError('TMDB discovery markup was not recognised')
    tmdb.update(rows)
    if not rows:break
   except Exception as e:error=str(e);break
  key='tmdb-'+lang
  if tmdb:discovery[key]=tmdb
  else:tmdb=discovery.get(key,{})
  states.append({'source':'TMDB streaming-series discovery','language':lang,'url':'https://www.themoviedb.org/discover/tv','state':'cached' if error and tmdb else 'failed' if error else 'live','records':len(tmdb)})
  for tid,row in tmdb.items():items[lang+'|tmdb:'+tid]={'language':lang,'name':row['name'],'id':'tmdb:'+tid,'poster':row.get('poster'),'releaseDate':row['date'],'source':'https://www.themoviedb.org/tv/'+tid,'discoveryKind':'tmdb'}
  return items,states
 with ThreadPoolExecutor(max_workers=4) as pool:
  for rows,states in pool.map(listing,langs):candidates.update(rows);health.extend(states)
 # Independent continuing discovery from TVmaze's actual streaming episode schedule.
 schedules=[];schedule_error=False
 def schedule(offset):
  date=(datetime.fromisoformat(today)-timedelta(days=offset)).date().isoformat()
  try:return get('https://api.tvmaze.com/schedule/web?date='+date),False
  except Exception:return [],True
 with ThreadPoolExecutor(max_workers=4) as pool:
  for rows,error in pool.map(schedule,range(7)):schedules.extend(rows);schedule_error=schedule_error or error
 tv_count=0
 for ep in schedules:
  show=ep.get('_embedded',{}).get('show') or ep.get('show') or {};lang=str(show.get('language','')).lower()
  if lang not in langs or not show.get('webChannel') or not day(ep.get('airdate'),today) or PROMO.search(show.get('name','')):continue
  if show.get('type') not in ('Scripted','Animation','Documentary','Reality'):continue
  key=lang+'|tvmaze:'+str(show['id']);tv_count+=1
  candidates[key]={'language':lang,'id':'tvmaze:'+str(show['id']),'name':show['name'],'show':show,'releaseDate':ep['airdate'],'source':show['url'],'discoveryKind':'tvmaze'}
 health.append({'source':'TVmaze streaming episode schedule','url':'https://api.tvmaze.com/schedule/web','state':'partial' if schedule_error else 'live','records':tv_count})
 # Merge independently discovered aliases before expensive verification. Prefer
 # an explicit IMDb identity and keep both source links and dated evidence.
 grouped={}
 for key,item in candidates.items():
  group=(item['language'],norm(item['name']));old=grouped.get(group)
  if not old:grouped[group]=(key,dict(item));continue
  oldkey,olditem=old;prefer=item['id'].startswith('tt') and not olditem['id'].startswith('tt')
  chosen=dict(item if prefer else olditem);other=olditem if prefer else item
  chosen['additionalSources']=list(dict.fromkeys(chosen.get('additionalSources',[])+other.get('additionalSources',[])+[other['source']]))
  if other.get('releaseDate') and (not chosen.get('releaseDate') or other['releaseDate']>chosen['releaseDate']):chosen['releaseDate']=other['releaseDate']
  grouped[group]=(key if prefer else oldkey,chosen)
 candidates=dict(grouped.values())
 save('series-sources.json',cache)
 work=[]
 for key,item in candidates.items():
  old=titles.get(key,{});checked=old.get('checkedAt')
  if checked and old.get('policy')==POLICY and (now-datetime.fromisoformat(checked)).total_seconds()<10800 and old.get('event'):continue
  work.append((key,item))
 # Guarantee a turn for every language, with newest discovery entries first.
 buckets={l:sorted([x for x in work if x[1]['language']==l],key=lambda x:x[1].get('releaseDate') or '',reverse=True) for l in langs}
 work=[rows[i] for i in range(max(map(len,buckets.values()),default=0)) for rows in buckets.values() if i<len(rows)]
 def inspect(pair):
  key,item=pair;lang=item['language'];mid=item['id'];typ=item['discoveryKind'];e={'name':item['name'],'language':lang,'type':'series','ottDate':item.get('releaseDate') or today,'platforms':[],'sourceRecord':({'tmdbId':mid.split(':')[1]} if mid.startswith('tmdb:') else {'imdbId':mid} if mid.startswith('tt') else {'tvmazeId':mid.split(':')[1]})}
  try:
   if typ=='tvmaze':
    show=item['show'];episodes=get('https://api.tvmaze.com/shows/'+str(show['id'])+'/episodes');m=tvmaze_meta(show,episodes);released,basis=latest_release(m,today,item.get('releaseDate'));platforms=[show['webChannel']['name']]
   elif mid.startswith('tt'):
    m=resolve_imdb_series(mid,item,get,norm,today)
    released,basis=latest_release(m,today,item.get('releaseDate'));platforms=[]
    if item.get('releaseDate') and (not released or item['releaseDate']>released):released,basis=item['releaseDate'],'premiere'
    # TVmaze contributes episode dates and platform details only. The
    # regional source page already assigned this title to its language catalog.
    try:
     rows=get('https://api.tvmaze.com/lookup/shows?imdb='+mid)
     if rows.get('webChannel'):
      eps=get('https://api.tvmaze.com/shows/'+str(rows['id'])+'/episodes');vm=tvmaze_meta(rows,eps);r,b=latest_release(vm,today)
      if r:released,basis=r,b
      if vm.get('videos'):m['videos']=vm['videos']
      platforms=[rows['webChannel']['name']]
    except Exception:pass
   else:
    detail_url='https://www.themoviedb.org/tv/'+mid.split(':')[1];html=get(detail_url,False)
    m=alternate.tmdb(e,lambda url,json_data=True: html if url==detail_url and not json_data else get(url,json_data),norm)
    if not m:raise ValueError('TMDB series identity mismatch')
    soup=BeautifulSoup(html,'html.parser')
    if any(x.get_text(' ',strip=True) in ('Type Talk Show','Type News') for x in soup.select('p')):raise ValueError('Not an episodic streaming series')
    released,basis=latest_release(m,today,item.get('releaseDate'));platforms=[]
    # Resolve TMDB titles to the independently published IMDb mapping when possible.
    try:
     vm=alternate.tvmaze(e,get,norm)
     if vm and vm.get('imdb_id') and vm.get('poster'):
      m={**m,**vm};r,b=latest_release(vm,today)
      if r and (not released or r>released):released,basis=r,b
    except Exception:pass
   m['poster']=m.get('poster') or item.get('poster')
   if not released or not metadata_complete(m) or PROMO.search(m.get('name','')):raise ValueError('No confirmed released series with complete provider metadata')
   m['_partial']=False;m['_metadataCheckedAt']=now.isoformat();m['metadataSource']=m.get('metadataSource') or 'https://v3-cinemeta.strem.io/'
   e.update(name=m['name'],ottDate=released,year=None,poster=m['poster'],platforms=platforms,source=item['source'],sources=list(dict.fromkeys([item['source'],m['metadataSource']]+item.get('additionalSources',[]))),confirmed=True,releaseKind='digital',releaseDateBasis=basis,_verifiedMetadata=m)
   return key,{'checkedAt':now.isoformat(),'policy':POLICY,'event':e}
  except Exception as error:
   old=dict(titles.get(key,{}))
   if old.get('event') and not metadata_complete(old['event'].get('_verifiedMetadata')):
    old.pop('event',None)
   return key,{**old,'lastAttemptAt':now.isoformat(),'lastError':str(error)}
 max_checks=int(os.environ.get('MAX_SERIES_CHECKS','500'))
 pending=work[max_checks:]
 pending_counts={lang:sum(1 for _,item in pending if item['language']==lang) for lang in langs}
 with ThreadPoolExecutor(max_workers=4) as pool:
  for i,(key,value) in enumerate(pool.map(inspect,work[:max_checks]),1):
   titles[key]=value
   if i%20==0:save('series-sources.json',cache);print('SERIES VERIFIED',i,'/',min(len(work),max_checks),flush=True)
 save('series-sources.json',cache)
 events=[v['event'] for v in titles.values() if v.get('event') and metadata_complete(v['event'].get('_verifiedMetadata')) and day(v['event'].get('ottDate'),today)]
 health.append({'source':'Verified multi-source series backfill','policy':POLICY,'records':len(events),'counts':{l:sum(e['language']==l for e in events) for l in langs},'state':'live' if events else 'failed'})
 retry_rows=[(key,value) for key,value in titles.items() if value.get('lastError') and not metadata_complete((value.get('event') or {}).get('_verifiedMetadata'))]
 retry_counts={lang:sum(1 for key,_ in retry_rows if key.startswith(lang+'|')) for lang in langs}
 queued_by_language={lang:pending_counts.get(lang,0)+retry_counts.get(lang,0) for lang in langs}
 health.append({'source':'Series metadata retry queue','state':'queued' if pending or retry_rows else 'clear',
                'queuedRecords':len(pending)+len(retry_rows),'queuedByLanguage':queued_by_language,
                'overCycleLimit':len(pending),'failedProviderAttempts':len(retry_rows),
                'retrySample':[{'key':key,'error':value.get('lastError')} for key,value in retry_rows[:20]],
                'maxChecksPerCycle':max_checks,'policy':POLICY})
 return events,health
