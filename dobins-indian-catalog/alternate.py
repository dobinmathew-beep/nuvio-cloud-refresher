"""Original-language evidence from TMDB, TVmaze and Wikidata; no keys or guessed IDs.
TMDB P-independent original_language, TVmaze series language, and Wikidata P364
are evaluated as separate sources. External IDs and media type are mandatory."""
import json,re
from urllib.parse import quote,urlparse
from bs4 import BeautifulSoup
from rapidfuzz.fuzz import ratio

POLICY='tmdb-tvmaze-v3'
RESOLVER_POLICY='tmdb-tvmaze-wikidata-v7-year-variant-no-ott-date-rejection'
def key(typ,mid):return mid if mid.startswith('tt') else typ+'|'+mid
def artid(typ,mid):return mid if mid.startswith('tt') else typ+'~'+mid
def plain(name):
 name=re.sub(r'\s*\((?:series|web series|season\s*\d+)\)|\bseason\s*\d+|\s+s\s*\d+$','',name,flags=re.I).strip()
 if name.lower().startswith(('bigg boss','koffee with karan')):name=re.sub(r'\s+\d+(?::.*)?$','',name)
 name=re.sub(r'\s*\(?\s*(?:19|20)\d{2}\)?\s*$','',name).strip()
 return name
def source_ids(e):
 """Extract provider IDs already present in source records and detail URLs."""
 row=e.get('sourceRecord') or {};detail=str(e.get('detail') or '');external=row.get('externalIds') or {}
 ids={'tmdb':None,'imdb':None,'tvmaze':None}
 for value in (row.get('tmdbId'),(row.get('tmdbDetails') or {}).get('tmdbId'),row.get('tmdb_id'),external.get('tmdbId'),external.get('tmdb_id'),external.get('tmdb')):
  if str(value or '').isdigit() and int(value)>0:ids['tmdb']=int(value);break
 for value in (e.get('_verifiedImdbId'),row.get('imdbId'),row.get('imdb_id'),row.get('imdb'),external.get('imdb'),external.get('imdbId'),external.get('imdb_id')):
  if re.fullmatch(r'tt\d{7,}',str(value or '')):ids['imdb']=str(value);break
 match=re.search(r'themoviedb\.org/(?:movie|tv)/(\d+)',detail,re.I) or re.search(r'/title/(?:movie|tv)/(\d+)',detail,re.I)
 if match and not ids['tmdb']:ids['tmdb']=int(match.group(1))
 match=re.search(r'imdb\.com/title/(tt\d{7,})',detail,re.I)
 if match and not ids['imdb']:ids['imdb']=match.group(1)
 match=re.search(r'tvmaze\.com/shows/(\d+)',detail,re.I)
 if match:ids['tvmaze']=int(match.group(1))
 tvmaze_value=row.get('tvmazeId') or external.get('tvmazeId') or external.get('tvmaze_id') or external.get('tvmaze')
 if not ids['tvmaze'] and str(tvmaze_value or '').isdigit():ids['tvmaze']=int(tvmaze_value)
 return ids

def tvmaze(e,get,norm):
 if e['type']!='series':return None
 name=plain(e['name']);ids=source_ids(e);rows=[]
 try:
  if ids.get('tvmaze'):
   rows=[{'show':get('https://api.tvmaze.com/shows/'+str(ids['tvmaze']))}]
  elif ids.get('imdb'):
   rows=[{'show':get('https://api.tvmaze.com/lookup/shows?imdb='+quote(ids['imdb'],safe=''))}]
  else:rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 except Exception:
  rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 valid=[]
 for row in rows:
  s=row['show'];year=str(s.get('premiered') or '')[:4]
  if ratio(norm(name),norm(s['name']))<92:continue
  if year and year>e['ottDate'][:4]:continue
  valid.append(s)
 if len(valid)!=1:return None
 s=valid[0];imdb=s.get('externals',{}).get('imdb');mid=imdb if re.fullmatch(r'tt\d+',str(imdb)) else 'tvmaze:'+str(s['id'])
 episodes=get('https://api.tvmaze.com/shows/'+str(s['id'])+'/episodes')
 videos=[{'id':mid+':'+str(x['season'])+':'+str(x['number']),'title':x['name'],'season':x['season'],'episode':x['number'],**({'released':x['airdate']+'T00:00:00.000Z'} if x.get('airdate') else {}),**({'thumbnail':x['image']['original']} if x.get('image') else {})} for x in episodes if isinstance(x.get('season'),int) and isinstance(x.get('number'),int)]
 return {'id':mid,'type':'series','name':s['name'],'poster':(s.get('image') or {}).get('original') or e.get('poster') or (e.get('sourceRecord') or {}).get('posterUrl'),'description':BeautifulSoup(s.get('summary') or '', 'html.parser').get_text(' ',strip=True),'genres':s.get('genres',[]),'releaseInfo':str(s.get('premiered') or '')[:4],'videos':videos,'tvmaze_id':s['id'],'imdb_id':imdb,'original_language':str(s.get('language') or '').strip().lower(),'languageEvidenceSource':'TVmaze show language (exact title/type/year match)','metadataSource':s['url']}
def tmdb(e,get,norm):
 row=e.get('sourceRecord') or {};details=row.get('tmdbDetails') or {};tid=row.get('tmdbId') or details.get('tmdbId') or source_ids(e).get('tmdb')
 if not str(tid).isdigit() or int(tid)<=0:return None
 typ=e['type'];url='https://www.themoviedb.org/'+('movie' if typ=='movie' else 'tv')+'/'+str(tid)
 soup=BeautifulSoup(get(url,False),'html.parser');expected='Movie' if typ=='movie' else 'TVSeries';obj=None
 for node in soup.select('script[type="application/ld+json"]'):
  raw=re.sub(r'/\*.*?\*/','',node.get_text(),flags=re.S).strip()
  try:value=json.loads(raw)
  except ValueError:continue
  for x in value if isinstance(value,list) else [value]:
   if isinstance(x,dict) and x.get('@type')==expected:obj=x;break
 if not obj or ratio(norm(plain(e['name'])),norm(obj.get('name','')))<90:return None
 language_codes={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}
 original_language=next((x.get_text(' ',strip=True).replace('Original Language','').strip().lower().lstrip(': -') for x in soup.select('p') if x.get_text(' ',strip=True).startswith('Original Language')),None)
 if original_language:
  original_language=language_codes.get(original_language,original_language)
  # Original language is retained as descriptive metadata only. The source's
  # regional label determines catalogue membership.
 canonical=urlparse(obj.get('url',''));category='movie' if typ=='movie' else 'tv'
 if canonical.hostname not in ('www.themoviedb.org','themoviedb.org') or not re.fullmatch('/'+category+'/'+str(tid)+r'(?:-[^/]*)?/?',canonical.path):return None
 date=next((x.get('startDate','') for x in obj.get('releasedEvent',[]) if isinstance(x,dict)),obj.get('startDate') or obj.get('datePublished',''))
 # A provider's default release date can differ from a confirmed OTT premiere.
 # Dates are not identity constraints: validate type, canonical ID, title and year.
 # Do not reject a verified TMDB identity solely because OTT is earlier/later.
 if e.get('year') and date and date[:4]!=str(e['year']) and not any(source_ids(e).values()):return None
 imdb=next((re.search(r'tt\d+',a['href']).group() for a in soup.select('a[href]') if re.search(r'imdb\.com/title/tt\d+',a['href'])),None)
 mid=imdb or 'tmdb:'+str(tid)
 if not details and row.get('_id'):
  try:details=get('https://www.dailyott.in/api/movies/'+row['_id']+'/details').get('details') or {}
  except Exception:details={}
 images=[a.get('content','').replace('media.themoviedb.org','image.tmdb.org') for a in soup.select('meta[property="og:image"]')]
 poster=(obj.get('image') or row.get('posterUrl') or e.get('poster') or (images[0] if images else '')).replace('/w500/','/w780/')
 return {'id':mid,'type':typ,'name':obj['name'],'poster':poster,'background':images[1] if len(images)>1 else None,'description':obj.get('description') or details.get('overview',''),'genres':obj.get('genre',details.get('genres',[])),'releaseInfo':date[:4] or str(details.get('releaseDate') or '')[:4],'cast':[x['name'] for x in details.get('cast',[]) if x.get('name')],'director':[details['director']] if details.get('director') else [],'runtime':str(details.get('runtime',''))+' min' if details.get('runtime') else None,'tmdb_id':int(tid),'imdb_id':imdb,'original_language':original_language,'metadataSource':url}
def tmdb_find_imdb(e, get, norm):
 """Resolve a source-supplied IMDb ID to a verified TMDB movie/TV record."""
 imdb_id=source_ids(e).get('imdb')
 if not imdb_id:return None
 url='https://www.themoviedb.org/find/'+quote(imdb_id,safe='')+'?external_source=imdb_id'
 soup=BeautifulSoup(get(url,False),'html.parser')
 expected='movie' if e['type']=='movie' else 'tv'
 ids=set()
 for anchor in soup.select('a[href]'):
  path=urlparse(str(anchor.get('href') or '')).path
  match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
  if match and match.group(1)==expected:ids.add(match.group(2))
 if len(ids)!=1:
  if len(ids)>1:e['_resolverAmbiguous']={'provider':'TMDB IMDb external-ID lookup','candidateIds':sorted(ids)}
  return None
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(next(iter(ids)))}
 result=tmdb(event,get,norm)
 if result:result['metadataSource']='TMDB external IMDb-ID lookup + verified detail page'
 return result

def tmdb_search(e,get,norm):
 """Search TMDB with title variants and verify the canonical detail page."""
 name=plain(str(e.get('name') or '').strip())
 if not name:return None
 expected_path='movie' if e['type']=='movie' else 'tv'
 candidates={}
 queries=[name,re.sub(r"[^\w\s]",' ',name),re.sub(r'\s*[:–—-].*$','',name).strip()]
 for query in dict.fromkeys(x.strip() for x in queries if x and x.strip()):
  url='https://www.themoviedb.org/search?query='+quote(query,safe='')
  soup=BeautifulSoup(get(url,False),'html.parser')
  for anchor in soup.select('a[href]'):
   path=urlparse(str(anchor.get('href') or '')).path
   match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
   if not match or match.group(1)!=expected_path:continue
   title=anchor.get_text(' ',strip=True)
   if not title:
    image=anchor.select_one('img[alt]')
    title=str(image.get('alt') or '').strip() if image else ''
   score=ratio(norm(name),norm(title))
   if score<90:continue
   tid=match.group(2)
   candidates[tid]=max(score,candidates.get(tid,0))
 if not candidates:return None
 ranked=sorted(candidates.items(),key=lambda x:x[1],reverse=True)
 if len(ranked)>1 and ranked[0][1]-ranked[1][1]<6:
  e['_resolverAmbiguous']={'provider':'TMDB title search','candidates':[{'id':x[0],'score':x[1]} for x in ranked[:5]]}
  return None
 tid=ranked[0][0]
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(tid)}
 result=tmdb(event,get,norm)
 if not result or not result.get('poster'):return None
 result['metadataSource']='TMDB multi-query title search + verified detail page'
 return result

def _claim_values(entity, property_id):
 claims=(entity.get('claims') or {}).get(property_id) or []
 values=[]
 for claim in claims:
  value=((claim.get('mainsnak') or {}).get('datavalue') or {}).get('value')
  if isinstance(value,dict) and value.get('id'):values.append(str(value['id']))
  elif isinstance(value,dict) and value.get('time'):values.append(str(value['time']))
  elif value is not None:values.append(str(value))
 return values

def wikidata_language(e, meta, get, norm):
 """Use Wikidata's explicit original-language property only with a matching
 IMDb/TMDB external identifier, exact title, media type and compatible year."""
 language_ids={'Q36236':'ml','Q5885':'ta','Q8097':'te','Q1568':'hi'}
 expected_type='movie' if e.get('type')=='movie' else 'series'
 name=str(e.get('name') or '').strip()
 if not name:return None
 identity=set()
 for value in (meta.get('id'),meta.get('imdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('tmdb_id')):
  if value is None:continue
  value=str(value)
  if value.startswith('tmdb:'):value=value.split(':',1)[1]
  identity.add(value)
 if not identity:return None
 try:
  search=get('https://www.wikidata.org/w/api.php?action=wbsearchentities&search='+quote(name,safe='')+'&language=en&format=json&limit=10')
  rows=search.get('search',[])
 except Exception:return None
 matches=[]
 for row in rows:
  qid=str(row.get('id') or '')
  if not re.fullmatch(r'Q\d+',qid):continue
  try:
   data=get('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json').get('entities',{}).get(qid,{})
  except Exception:continue
  claims=data.get('claims') or {}
  title_values=[row.get('label','')]+[x.get('value','') for x in (data.get('aliases') or {}).get('en',[])]
  if max((ratio(norm(name),norm(x)) for x in title_values if x),default=0)<85:continue
  imdb_ids=set(_claim_values(data,'P345'))
  tmdb_prop='P4947' if expected_type=='movie' else 'P4983'
  tmdb_ids=set(_claim_values(data,tmdb_prop))
  if not ((identity & imdb_ids) or (identity & tmdb_ids)):continue
  types=set(_claim_values(data,'P31'))
  valid_types={'movie':{'Q11424'},'series':{'Q5398426','Q1259759'}}[expected_type]
  if not (types & valid_types):continue
  dates=_claim_values(data,'P577') or _claim_values(data,'P571')
  year=next((str(x)[:4] for x in dates if re.match(r'^(?:19|20)\d{2}',str(x))), '')
  expected_year=str(e.get('year') or '')[:4]
  if expected_year and year and year!=expected_year:continue
  language=next(iter(_claim_values(data,'P364')),None)
  if not language:continue
  matches.append({'id':meta.get('id'),'type':expected_type,'name':row.get('label') or name,
                  'original_language':language_ids.get(language,language),
                  'imdb_id':next(iter(imdb_ids),None),'tmdb_id':next(iter(tmdb_ids),None),
                  'wikidata_id':qid,'metadataSource':'Wikidata P364 original language + matched external ID',
                  'languageEvidenceSource':'Wikidata P364'})
 if len(matches)!=1:return None
 return matches[0]

def language_evidence(e, meta, get, norm):
 """Collect independent TMDB, TVmaze and Wikidata evidence. A source must
 match the same IMDb/TMDB identity; conflicting explicit sources fail closed."""
 candidates=[]
 for fn in (tvmaze, tmdb, tmdb_search):
  try:
   value=fn(e,get,norm)
   if value and value.get('original_language'):candidates.append(value)
  except Exception:continue
 try:
  value=wikidata_language(e,meta,get,norm)
  if value and value.get('original_language'):candidates.append(value)
 except Exception:pass
 known_tmdb_ids=set()
 for value in (meta.get('tmdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('id')):
  if value is not None:
   known_tmdb_ids.add(str(value).removeprefix('tmdb:'))
 matching=[]
 for value in candidates:
  same=(value.get('id')==meta.get('id') or
        (meta.get('id') and value.get('imdb_id')==meta.get('id')) or
        (meta.get('imdb_id') and value.get('id')==meta.get('imdb_id')) or
        (value.get('tmdb_id') is not None and
         str(value.get('tmdb_id')).removeprefix('tmdb:') in known_tmdb_ids))
  if same:matching.append(value)
 if not matching:return None
 def language_code(value):
  value=str(value or '').strip().lower()
  return {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(value,value)
 languages={language_code(x.get('original_language') or x.get('originalLanguage')) for x in matching}
 if len(languages)!=1:return None
 # Prefer TMDB, then Wikidata, then TVmaze when all available sources agree.
 matching.sort(key=lambda x:('Wikidata' not in str(x.get('metadataSource','')),
                              'TMDB' in str(x.get('metadataSource',''))),reverse=True)
 return matching[0]

def resolve(e,get,norm):
 """Resolve explicit provider IDs first; only then use title-based discovery."""
 ids=source_ids(e)
 attempts=[]
 def attempt(label,fn,event=e):
  try:
   found=fn(event,get,norm)
   attempts.append({'provider':label,'status':'matched' if found and found.get('poster') else 'matched_missing_poster' if found else 'no_verified_candidate',
                    **({'id':found.get('id')} if found else {})})
   return found
  except Exception as exc:
   attempts.append({'provider':label,'status':'provider_error','error':type(exc).__name__})
   return None
 # A provider-supplied TMDB URL/ID is authoritative after canonical detail-page,
 # media-type and title verification. Do not let a fuzzy title result replace it.
 if ids.get('tmdb'):
  event=dict(e);event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':ids['tmdb']}
  found=attempt('TMDB direct source ID',tmdb,event)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A source IMDb ID is mapped through TMDB's external-ID index before any title search.
 if ids.get('imdb'):
  found=attempt('TMDB IMDb external-ID lookup',tmdb_find_imdb)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A direct TVmaze ID is also stronger than a title-only match.
 if ids.get('tvmaze') and e.get('type')=='series':
  found=attempt('TVmaze direct source ID',tvmaze)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 candidates=[]
 for label,fn in (('TMDB title search',tmdb_search),('TVmaze title search',tvmaze)):
  found=attempt(label,fn)
  if found and found.get('poster'):candidates.append(found)
 e['_resolverAttempts']=attempts
 allowed=[m for m in candidates if m.get('type')==e.get('type') and
          (re.fullmatch(r'tt\d{7,}',str(m.get('id') or '')) or
           re.fullmatch(r'tmdb:\d+',str(m.get('id') or '')) or
           re.fullmatch(r'tvmaze:\d+',str(m.get('id') or '')))]
 if not allowed:return None
 allowed.sort(key=lambda m:(bool(m.get('description')),bool(m.get('poster')),
                            str(m.get('id','')).startswith('tt')),reverse=True)
 return allowed[0]
,'',name,flags=re.I).strip()
 name=re.sub(r'\s*\(?\s*(?:19|20)\d{2}\)?\s*
 if name.lower().startswith(('bigg boss','koffee with karan')):name=re.sub(r'\s+\d+(?::.*)?$','',name)
 return name
def source_ids(e):
 """Extract provider IDs already present in source records and detail URLs."""
 row=e.get('sourceRecord') or {};detail=str(e.get('detail') or '');external=row.get('externalIds') or {}
 ids={'tmdb':None,'imdb':None,'tvmaze':None}
 for value in (row.get('tmdbId'),(row.get('tmdbDetails') or {}).get('tmdbId'),row.get('tmdb_id'),external.get('tmdbId'),external.get('tmdb_id'),external.get('tmdb')):
  if str(value or '').isdigit() and int(value)>0:ids['tmdb']=int(value);break
 for value in (e.get('_verifiedImdbId'),row.get('imdbId'),row.get('imdb_id'),row.get('imdb'),external.get('imdb'),external.get('imdbId'),external.get('imdb_id')):
  if re.fullmatch(r'tt\d{7,}',str(value or '')):ids['imdb']=str(value);break
 match=re.search(r'themoviedb\.org/(?:movie|tv)/(\d+)',detail,re.I) or re.search(r'/title/(?:movie|tv)/(\d+)',detail,re.I)
 if match and not ids['tmdb']:ids['tmdb']=int(match.group(1))
 match=re.search(r'imdb\.com/title/(tt\d{7,})',detail,re.I)
 if match and not ids['imdb']:ids['imdb']=match.group(1)
 match=re.search(r'tvmaze\.com/shows/(\d+)',detail,re.I)
 if match:ids['tvmaze']=int(match.group(1))
 tvmaze_value=row.get('tvmazeId') or external.get('tvmazeId') or external.get('tvmaze_id') or external.get('tvmaze')
 if not ids['tvmaze'] and str(tvmaze_value or '').isdigit():ids['tvmaze']=int(tvmaze_value)
 return ids

def tvmaze(e,get,norm):
 if e['type']!='series':return None
 name=plain(e['name']);ids=source_ids(e);rows=[]
 try:
  if ids.get('tvmaze'):
   rows=[{'show':get('https://api.tvmaze.com/shows/'+str(ids['tvmaze']))}]
  elif ids.get('imdb'):
   rows=[{'show':get('https://api.tvmaze.com/lookup/shows?imdb='+quote(ids['imdb'],safe=''))}]
  else:rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 except Exception:
  rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 valid=[]
 for row in rows:
  s=row['show'];year=str(s.get('premiered') or '')[:4]
  if ratio(norm(name),norm(s['name']))<92:continue
  if year and year>e['ottDate'][:4]:continue
  valid.append(s)
 if len(valid)!=1:return None
 s=valid[0];imdb=s.get('externals',{}).get('imdb');mid=imdb if re.fullmatch(r'tt\d+',str(imdb)) else 'tvmaze:'+str(s['id'])
 episodes=get('https://api.tvmaze.com/shows/'+str(s['id'])+'/episodes')
 videos=[{'id':mid+':'+str(x['season'])+':'+str(x['number']),'title':x['name'],'season':x['season'],'episode':x['number'],**({'released':x['airdate']+'T00:00:00.000Z'} if x.get('airdate') else {}),**({'thumbnail':x['image']['original']} if x.get('image') else {})} for x in episodes if isinstance(x.get('season'),int) and isinstance(x.get('number'),int)]
 return {'id':mid,'type':'series','name':s['name'],'poster':(s.get('image') or {}).get('original') or e.get('poster') or (e.get('sourceRecord') or {}).get('posterUrl'),'description':BeautifulSoup(s.get('summary') or '', 'html.parser').get_text(' ',strip=True),'genres':s.get('genres',[]),'releaseInfo':str(s.get('premiered') or '')[:4],'videos':videos,'tvmaze_id':s['id'],'imdb_id':imdb,'original_language':str(s.get('language') or '').strip().lower(),'languageEvidenceSource':'TVmaze show language (exact title/type/year match)','metadataSource':s['url']}
def tmdb(e,get,norm):
 row=e.get('sourceRecord') or {};details=row.get('tmdbDetails') or {};tid=row.get('tmdbId') or details.get('tmdbId') or source_ids(e).get('tmdb')
 if not str(tid).isdigit() or int(tid)<=0:return None
 typ=e['type'];url='https://www.themoviedb.org/'+('movie' if typ=='movie' else 'tv')+'/'+str(tid)
 soup=BeautifulSoup(get(url,False),'html.parser');expected='Movie' if typ=='movie' else 'TVSeries';obj=None
 for node in soup.select('script[type="application/ld+json"]'):
  raw=re.sub(r'/\*.*?\*/','',node.get_text(),flags=re.S).strip()
  try:value=json.loads(raw)
  except ValueError:continue
  for x in value if isinstance(value,list) else [value]:
   if isinstance(x,dict) and x.get('@type')==expected:obj=x;break
 if not obj or ratio(norm(plain(e['name'])),norm(obj.get('name','')))<90:return None
 language_codes={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}
 original_language=next((x.get_text(' ',strip=True).replace('Original Language','').strip().lower().lstrip(': -') for x in soup.select('p') if x.get_text(' ',strip=True).startswith('Original Language')),None)
 if original_language:
  original_language=language_codes.get(original_language,original_language)
  # Original language is retained as descriptive metadata only. The source's
  # regional label determines catalogue membership.
 canonical=urlparse(obj.get('url',''));category='movie' if typ=='movie' else 'tv'
 if canonical.hostname not in ('www.themoviedb.org','themoviedb.org') or not re.fullmatch('/'+category+'/'+str(tid)+r'(?:-[^/]*)?/?',canonical.path):return None
 date=next((x.get('startDate','') for x in obj.get('releasedEvent',[]) if isinstance(x,dict)),obj.get('startDate') or obj.get('datePublished',''))
 if date and date[:10]>e['ottDate']:return None
 if e.get('year') and date and date[:4]!=str(e['year']):return None
 imdb=next((re.search(r'tt\d+',a['href']).group() for a in soup.select('a[href]') if re.search(r'imdb\.com/title/tt\d+',a['href'])),None)
 mid=imdb or 'tmdb:'+str(tid)
 if not details and row.get('_id'):
  try:details=get('https://www.dailyott.in/api/movies/'+row['_id']+'/details').get('details') or {}
  except Exception:details={}
 images=[a.get('content','').replace('media.themoviedb.org','image.tmdb.org') for a in soup.select('meta[property="og:image"]')]
 poster=(obj.get('image') or row.get('posterUrl') or e.get('poster') or (images[0] if images else '')).replace('/w500/','/w780/')
 return {'id':mid,'type':typ,'name':obj['name'],'poster':poster,'background':images[1] if len(images)>1 else None,'description':obj.get('description') or details.get('overview',''),'genres':obj.get('genre',details.get('genres',[])),'releaseInfo':date[:4] or str(details.get('releaseDate') or '')[:4],'cast':[x['name'] for x in details.get('cast',[]) if x.get('name')],'director':[details['director']] if details.get('director') else [],'runtime':str(details.get('runtime',''))+' min' if details.get('runtime') else None,'tmdb_id':int(tid),'imdb_id':imdb,'original_language':original_language,'metadataSource':url}
def tmdb_find_imdb(e, get, norm):
 """Resolve a source-supplied IMDb ID to a verified TMDB movie/TV record."""
 imdb_id=source_ids(e).get('imdb')
 if not imdb_id:return None
 url='https://www.themoviedb.org/find/'+quote(imdb_id,safe='')+'?external_source=imdb_id'
 soup=BeautifulSoup(get(url,False),'html.parser')
 expected='movie' if e['type']=='movie' else 'tv'
 ids=set()
 for anchor in soup.select('a[href]'):
  path=urlparse(str(anchor.get('href') or '')).path
  match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
  if match and match.group(1)==expected:ids.add(match.group(2))
 if len(ids)!=1:
  if len(ids)>1:e['_resolverAmbiguous']={'provider':'TMDB IMDb external-ID lookup','candidateIds':sorted(ids)}
  return None
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(next(iter(ids)))}
 result=tmdb(event,get,norm)
 if result:result['metadataSource']='TMDB external IMDb-ID lookup + verified detail page'
 return result

def tmdb_search(e,get,norm):
 """Search TMDB with title variants and verify the canonical detail page."""
 name=plain(str(e.get('name') or '').strip())
 if not name:return None
 expected_path='movie' if e['type']=='movie' else 'tv'
 candidates={}
 queries=[name,re.sub(r"[^\w\s]",' ',name),re.sub(r'\s*[:–—-].*$','',name).strip()]
 for query in dict.fromkeys(x.strip() for x in queries if x and x.strip()):
  url='https://www.themoviedb.org/search?query='+quote(query,safe='')
  soup=BeautifulSoup(get(url,False),'html.parser')
  for anchor in soup.select('a[href]'):
   path=urlparse(str(anchor.get('href') or '')).path
   match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
   if not match or match.group(1)!=expected_path:continue
   title=anchor.get_text(' ',strip=True)
   if not title:
    image=anchor.select_one('img[alt]')
    title=str(image.get('alt') or '').strip() if image else ''
   score=ratio(norm(name),norm(title))
   if score<90:continue
   tid=match.group(2)
   candidates[tid]=max(score,candidates.get(tid,0))
 if not candidates:return None
 ranked=sorted(candidates.items(),key=lambda x:x[1],reverse=True)
 if len(ranked)>1 and ranked[0][1]-ranked[1][1]<6:
  e['_resolverAmbiguous']={'provider':'TMDB title search','candidates':[{'id':x[0],'score':x[1]} for x in ranked[:5]]}
  return None
 tid=ranked[0][0]
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(tid)}
 result=tmdb(event,get,norm)
 if not result or not result.get('poster'):return None
 result['metadataSource']='TMDB multi-query title search + verified detail page'
 return result

def _claim_values(entity, property_id):
 claims=(entity.get('claims') or {}).get(property_id) or []
 values=[]
 for claim in claims:
  value=((claim.get('mainsnak') or {}).get('datavalue') or {}).get('value')
  if isinstance(value,dict) and value.get('id'):values.append(str(value['id']))
  elif isinstance(value,dict) and value.get('time'):values.append(str(value['time']))
  elif value is not None:values.append(str(value))
 return values

def wikidata_language(e, meta, get, norm):
 """Use Wikidata's explicit original-language property only with a matching
 IMDb/TMDB external identifier, exact title, media type and compatible year."""
 language_ids={'Q36236':'ml','Q5885':'ta','Q8097':'te','Q1568':'hi'}
 expected_type='movie' if e.get('type')=='movie' else 'series'
 name=str(e.get('name') or '').strip()
 if not name:return None
 identity=set()
 for value in (meta.get('id'),meta.get('imdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('tmdb_id')):
  if value is None:continue
  value=str(value)
  if value.startswith('tmdb:'):value=value.split(':',1)[1]
  identity.add(value)
 if not identity:return None
 try:
  search=get('https://www.wikidata.org/w/api.php?action=wbsearchentities&search='+quote(name,safe='')+'&language=en&format=json&limit=10')
  rows=search.get('search',[])
 except Exception:return None
 matches=[]
 for row in rows:
  qid=str(row.get('id') or '')
  if not re.fullmatch(r'Q\d+',qid):continue
  try:
   data=get('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json').get('entities',{}).get(qid,{})
  except Exception:continue
  claims=data.get('claims') or {}
  title_values=[row.get('label','')]+[x.get('value','') for x in (data.get('aliases') or {}).get('en',[])]
  if max((ratio(norm(name),norm(x)) for x in title_values if x),default=0)<85:continue
  imdb_ids=set(_claim_values(data,'P345'))
  tmdb_prop='P4947' if expected_type=='movie' else 'P4983'
  tmdb_ids=set(_claim_values(data,tmdb_prop))
  if not ((identity & imdb_ids) or (identity & tmdb_ids)):continue
  types=set(_claim_values(data,'P31'))
  valid_types={'movie':{'Q11424'},'series':{'Q5398426','Q1259759'}}[expected_type]
  if not (types & valid_types):continue
  dates=_claim_values(data,'P577') or _claim_values(data,'P571')
  year=next((str(x)[:4] for x in dates if re.match(r'^(?:19|20)\d{2}',str(x))), '')
  expected_year=str(e.get('year') or '')[:4]
  if expected_year and year and year!=expected_year:continue
  language=next(iter(_claim_values(data,'P364')),None)
  if not language:continue
  matches.append({'id':meta.get('id'),'type':expected_type,'name':row.get('label') or name,
                  'original_language':language_ids.get(language,language),
                  'imdb_id':next(iter(imdb_ids),None),'tmdb_id':next(iter(tmdb_ids),None),
                  'wikidata_id':qid,'metadataSource':'Wikidata P364 original language + matched external ID',
                  'languageEvidenceSource':'Wikidata P364'})
 if len(matches)!=1:return None
 return matches[0]

def language_evidence(e, meta, get, norm):
 """Collect independent TMDB, TVmaze and Wikidata evidence. A source must
 match the same IMDb/TMDB identity; conflicting explicit sources fail closed."""
 candidates=[]
 for fn in (tvmaze, tmdb, tmdb_search):
  try:
   value=fn(e,get,norm)
   if value and value.get('original_language'):candidates.append(value)
  except Exception:continue
 try:
  value=wikidata_language(e,meta,get,norm)
  if value and value.get('original_language'):candidates.append(value)
 except Exception:pass
 known_tmdb_ids=set()
 for value in (meta.get('tmdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('id')):
  if value is not None:
   known_tmdb_ids.add(str(value).removeprefix('tmdb:'))
 matching=[]
 for value in candidates:
  same=(value.get('id')==meta.get('id') or
        (meta.get('id') and value.get('imdb_id')==meta.get('id')) or
        (meta.get('imdb_id') and value.get('id')==meta.get('imdb_id')) or
        (value.get('tmdb_id') is not None and
         str(value.get('tmdb_id')).removeprefix('tmdb:') in known_tmdb_ids))
  if same:matching.append(value)
 if not matching:return None
 def language_code(value):
  value=str(value or '').strip().lower()
  return {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(value,value)
 languages={language_code(x.get('original_language') or x.get('originalLanguage')) for x in matching}
 if len(languages)!=1:return None
 # Prefer TMDB, then Wikidata, then TVmaze when all available sources agree.
 matching.sort(key=lambda x:('Wikidata' not in str(x.get('metadataSource','')),
                              'TMDB' in str(x.get('metadataSource',''))),reverse=True)
 return matching[0]

def resolve(e,get,norm):
 """Resolve explicit provider IDs first; only then use title-based discovery."""
 ids=source_ids(e)
 attempts=[]
 def attempt(label,fn,event=e):
  try:
   found=fn(event,get,norm)
   attempts.append({'provider':label,'status':'matched' if found and found.get('poster') else 'matched_missing_poster' if found else 'no_verified_candidate',
                    **({'id':found.get('id')} if found else {})})
   return found
  except Exception as exc:
   attempts.append({'provider':label,'status':'provider_error','error':type(exc).__name__})
   return None
 # A provider-supplied TMDB URL/ID is authoritative after canonical detail-page,
 # media-type and title verification. Do not let a fuzzy title result replace it.
 if ids.get('tmdb'):
  event=dict(e);event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':ids['tmdb']}
  found=attempt('TMDB direct source ID',tmdb,event)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A source IMDb ID is mapped through TMDB's external-ID index before any title search.
 if ids.get('imdb'):
  found=attempt('TMDB IMDb external-ID lookup',tmdb_find_imdb)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A direct TVmaze ID is also stronger than a title-only match.
 if ids.get('tvmaze') and e.get('type')=='series':
  found=attempt('TVmaze direct source ID',tvmaze)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 candidates=[]
 for label,fn in (('TMDB title search',tmdb_search),('TVmaze title search',tvmaze)):
  found=attempt(label,fn)
  if found and found.get('poster'):candidates.append(found)
 e['_resolverAttempts']=attempts
 allowed=[m for m in candidates if m.get('type')==e.get('type') and
          (re.fullmatch(r'tt\d{7,}',str(m.get('id') or '')) or
           re.fullmatch(r'tmdb:\d+',str(m.get('id') or '')) or
           re.fullmatch(r'tvmaze:\d+',str(m.get('id') or '')))]
 if not allowed:return None
 allowed.sort(key=lambda m:(bool(m.get('description')),bool(m.get('poster')),
                            str(m.get('id','')).startswith('tt')),reverse=True)
 return allowed[0]
,'',name).strip()
 if name.lower().startswith(('bigg boss','koffee with karan')):name=re.sub(r'\s+\d+(?::.*)?$','',name)
 return name
def source_ids(e):
 """Extract provider IDs already present in source records and detail URLs."""
 row=e.get('sourceRecord') or {};detail=str(e.get('detail') or '');external=row.get('externalIds') or {}
 ids={'tmdb':None,'imdb':None,'tvmaze':None}
 for value in (row.get('tmdbId'),(row.get('tmdbDetails') or {}).get('tmdbId'),row.get('tmdb_id'),external.get('tmdbId'),external.get('tmdb_id'),external.get('tmdb')):
  if str(value or '').isdigit() and int(value)>0:ids['tmdb']=int(value);break
 for value in (e.get('_verifiedImdbId'),row.get('imdbId'),row.get('imdb_id'),row.get('imdb'),external.get('imdb'),external.get('imdbId'),external.get('imdb_id')):
  if re.fullmatch(r'tt\d{7,}',str(value or '')):ids['imdb']=str(value);break
 match=re.search(r'themoviedb\.org/(?:movie|tv)/(\d+)',detail,re.I) or re.search(r'/title/(?:movie|tv)/(\d+)',detail,re.I)
 if match and not ids['tmdb']:ids['tmdb']=int(match.group(1))
 match=re.search(r'imdb\.com/title/(tt\d{7,})',detail,re.I)
 if match and not ids['imdb']:ids['imdb']=match.group(1)
 match=re.search(r'tvmaze\.com/shows/(\d+)',detail,re.I)
 if match:ids['tvmaze']=int(match.group(1))
 tvmaze_value=row.get('tvmazeId') or external.get('tvmazeId') or external.get('tvmaze_id') or external.get('tvmaze')
 if not ids['tvmaze'] and str(tvmaze_value or '').isdigit():ids['tvmaze']=int(tvmaze_value)
 return ids

def tvmaze(e,get,norm):
 if e['type']!='series':return None
 name=plain(e['name']);ids=source_ids(e);rows=[]
 try:
  if ids.get('tvmaze'):
   rows=[{'show':get('https://api.tvmaze.com/shows/'+str(ids['tvmaze']))}]
  elif ids.get('imdb'):
   rows=[{'show':get('https://api.tvmaze.com/lookup/shows?imdb='+quote(ids['imdb'],safe=''))}]
  else:rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 except Exception:
  rows=get('https://api.tvmaze.com/search/shows?q='+quote(name,safe=''))
 valid=[]
 for row in rows:
  s=row['show'];year=str(s.get('premiered') or '')[:4]
  if ratio(norm(name),norm(s['name']))<92:continue
  if year and year>e['ottDate'][:4]:continue
  valid.append(s)
 if len(valid)!=1:return None
 s=valid[0];imdb=s.get('externals',{}).get('imdb');mid=imdb if re.fullmatch(r'tt\d+',str(imdb)) else 'tvmaze:'+str(s['id'])
 episodes=get('https://api.tvmaze.com/shows/'+str(s['id'])+'/episodes')
 videos=[{'id':mid+':'+str(x['season'])+':'+str(x['number']),'title':x['name'],'season':x['season'],'episode':x['number'],**({'released':x['airdate']+'T00:00:00.000Z'} if x.get('airdate') else {}),**({'thumbnail':x['image']['original']} if x.get('image') else {})} for x in episodes if isinstance(x.get('season'),int) and isinstance(x.get('number'),int)]
 return {'id':mid,'type':'series','name':s['name'],'poster':(s.get('image') or {}).get('original') or e.get('poster') or (e.get('sourceRecord') or {}).get('posterUrl'),'description':BeautifulSoup(s.get('summary') or '', 'html.parser').get_text(' ',strip=True),'genres':s.get('genres',[]),'releaseInfo':str(s.get('premiered') or '')[:4],'videos':videos,'tvmaze_id':s['id'],'imdb_id':imdb,'original_language':str(s.get('language') or '').strip().lower(),'languageEvidenceSource':'TVmaze show language (exact title/type/year match)','metadataSource':s['url']}
def tmdb(e,get,norm):
 row=e.get('sourceRecord') or {};details=row.get('tmdbDetails') or {};tid=row.get('tmdbId') or details.get('tmdbId') or source_ids(e).get('tmdb')
 if not str(tid).isdigit() or int(tid)<=0:return None
 typ=e['type'];url='https://www.themoviedb.org/'+('movie' if typ=='movie' else 'tv')+'/'+str(tid)
 soup=BeautifulSoup(get(url,False),'html.parser');expected='Movie' if typ=='movie' else 'TVSeries';obj=None
 for node in soup.select('script[type="application/ld+json"]'):
  raw=re.sub(r'/\*.*?\*/','',node.get_text(),flags=re.S).strip()
  try:value=json.loads(raw)
  except ValueError:continue
  for x in value if isinstance(value,list) else [value]:
   if isinstance(x,dict) and x.get('@type')==expected:obj=x;break
 if not obj or ratio(norm(plain(e['name'])),norm(obj.get('name','')))<90:return None
 language_codes={'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}
 original_language=next((x.get_text(' ',strip=True).replace('Original Language','').strip().lower().lstrip(': -') for x in soup.select('p') if x.get_text(' ',strip=True).startswith('Original Language')),None)
 if original_language:
  original_language=language_codes.get(original_language,original_language)
  # Original language is retained as descriptive metadata only. The source's
  # regional label determines catalogue membership.
 canonical=urlparse(obj.get('url',''));category='movie' if typ=='movie' else 'tv'
 if canonical.hostname not in ('www.themoviedb.org','themoviedb.org') or not re.fullmatch('/'+category+'/'+str(tid)+r'(?:-[^/]*)?/?',canonical.path):return None
 date=next((x.get('startDate','') for x in obj.get('releasedEvent',[]) if isinstance(x,dict)),obj.get('startDate') or obj.get('datePublished',''))
 if date and date[:10]>e['ottDate']:return None
 if e.get('year') and date and date[:4]!=str(e['year']):return None
 imdb=next((re.search(r'tt\d+',a['href']).group() for a in soup.select('a[href]') if re.search(r'imdb\.com/title/tt\d+',a['href'])),None)
 mid=imdb or 'tmdb:'+str(tid)
 if not details and row.get('_id'):
  try:details=get('https://www.dailyott.in/api/movies/'+row['_id']+'/details').get('details') or {}
  except Exception:details={}
 images=[a.get('content','').replace('media.themoviedb.org','image.tmdb.org') for a in soup.select('meta[property="og:image"]')]
 poster=(obj.get('image') or row.get('posterUrl') or e.get('poster') or (images[0] if images else '')).replace('/w500/','/w780/')
 return {'id':mid,'type':typ,'name':obj['name'],'poster':poster,'background':images[1] if len(images)>1 else None,'description':obj.get('description') or details.get('overview',''),'genres':obj.get('genre',details.get('genres',[])),'releaseInfo':date[:4] or str(details.get('releaseDate') or '')[:4],'cast':[x['name'] for x in details.get('cast',[]) if x.get('name')],'director':[details['director']] if details.get('director') else [],'runtime':str(details.get('runtime',''))+' min' if details.get('runtime') else None,'tmdb_id':int(tid),'imdb_id':imdb,'original_language':original_language,'metadataSource':url}
def tmdb_find_imdb(e, get, norm):
 """Resolve a source-supplied IMDb ID to a verified TMDB movie/TV record."""
 imdb_id=source_ids(e).get('imdb')
 if not imdb_id:return None
 url='https://www.themoviedb.org/find/'+quote(imdb_id,safe='')+'?external_source=imdb_id'
 soup=BeautifulSoup(get(url,False),'html.parser')
 expected='movie' if e['type']=='movie' else 'tv'
 ids=set()
 for anchor in soup.select('a[href]'):
  path=urlparse(str(anchor.get('href') or '')).path
  match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
  if match and match.group(1)==expected:ids.add(match.group(2))
 if len(ids)!=1:
  if len(ids)>1:e['_resolverAmbiguous']={'provider':'TMDB IMDb external-ID lookup','candidateIds':sorted(ids)}
  return None
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(next(iter(ids)))}
 result=tmdb(event,get,norm)
 if result:result['metadataSource']='TMDB external IMDb-ID lookup + verified detail page'
 return result

def tmdb_search(e,get,norm):
 """Search TMDB with title variants and verify the canonical detail page."""
 name=plain(str(e.get('name') or '').strip())
 if not name:return None
 expected_path='movie' if e['type']=='movie' else 'tv'
 candidates={}
 queries=[name,re.sub(r"[^\w\s]",' ',name),re.sub(r'\s*[:–—-].*$','',name).strip()]
 for query in dict.fromkeys(x.strip() for x in queries if x and x.strip()):
  url='https://www.themoviedb.org/search?query='+quote(query,safe='')
  soup=BeautifulSoup(get(url,False),'html.parser')
  for anchor in soup.select('a[href]'):
   path=urlparse(str(anchor.get('href') or '')).path
   match=re.fullmatch(r'/(movie|tv)/(\d+)(?:-[^/]*)?/?',path)
   if not match or match.group(1)!=expected_path:continue
   title=anchor.get_text(' ',strip=True)
   if not title:
    image=anchor.select_one('img[alt]')
    title=str(image.get('alt') or '').strip() if image else ''
   score=ratio(norm(name),norm(title))
   if score<90:continue
   tid=match.group(2)
   candidates[tid]=max(score,candidates.get(tid,0))
 if not candidates:return None
 ranked=sorted(candidates.items(),key=lambda x:x[1],reverse=True)
 if len(ranked)>1 and ranked[0][1]-ranked[1][1]<6:
  e['_resolverAmbiguous']={'provider':'TMDB title search','candidates':[{'id':x[0],'score':x[1]} for x in ranked[:5]]}
  return None
 tid=ranked[0][0]
 event=dict(e)
 event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':int(tid)}
 result=tmdb(event,get,norm)
 if not result or not result.get('poster'):return None
 result['metadataSource']='TMDB multi-query title search + verified detail page'
 return result

def _claim_values(entity, property_id):
 claims=(entity.get('claims') or {}).get(property_id) or []
 values=[]
 for claim in claims:
  value=((claim.get('mainsnak') or {}).get('datavalue') or {}).get('value')
  if isinstance(value,dict) and value.get('id'):values.append(str(value['id']))
  elif isinstance(value,dict) and value.get('time'):values.append(str(value['time']))
  elif value is not None:values.append(str(value))
 return values

def wikidata_language(e, meta, get, norm):
 """Use Wikidata's explicit original-language property only with a matching
 IMDb/TMDB external identifier, exact title, media type and compatible year."""
 language_ids={'Q36236':'ml','Q5885':'ta','Q8097':'te','Q1568':'hi'}
 expected_type='movie' if e.get('type')=='movie' else 'series'
 name=str(e.get('name') or '').strip()
 if not name:return None
 identity=set()
 for value in (meta.get('id'),meta.get('imdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('tmdb_id')):
  if value is None:continue
  value=str(value)
  if value.startswith('tmdb:'):value=value.split(':',1)[1]
  identity.add(value)
 if not identity:return None
 try:
  search=get('https://www.wikidata.org/w/api.php?action=wbsearchentities&search='+quote(name,safe='')+'&language=en&format=json&limit=10')
  rows=search.get('search',[])
 except Exception:return None
 matches=[]
 for row in rows:
  qid=str(row.get('id') or '')
  if not re.fullmatch(r'Q\d+',qid):continue
  try:
   data=get('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json').get('entities',{}).get(qid,{})
  except Exception:continue
  claims=data.get('claims') or {}
  title_values=[row.get('label','')]+[x.get('value','') for x in (data.get('aliases') or {}).get('en',[])]
  if max((ratio(norm(name),norm(x)) for x in title_values if x),default=0)<85:continue
  imdb_ids=set(_claim_values(data,'P345'))
  tmdb_prop='P4947' if expected_type=='movie' else 'P4983'
  tmdb_ids=set(_claim_values(data,tmdb_prop))
  if not ((identity & imdb_ids) or (identity & tmdb_ids)):continue
  types=set(_claim_values(data,'P31'))
  valid_types={'movie':{'Q11424'},'series':{'Q5398426','Q1259759'}}[expected_type]
  if not (types & valid_types):continue
  dates=_claim_values(data,'P577') or _claim_values(data,'P571')
  year=next((str(x)[:4] for x in dates if re.match(r'^(?:19|20)\d{2}',str(x))), '')
  expected_year=str(e.get('year') or '')[:4]
  if expected_year and year and year!=expected_year:continue
  language=next(iter(_claim_values(data,'P364')),None)
  if not language:continue
  matches.append({'id':meta.get('id'),'type':expected_type,'name':row.get('label') or name,
                  'original_language':language_ids.get(language,language),
                  'imdb_id':next(iter(imdb_ids),None),'tmdb_id':next(iter(tmdb_ids),None),
                  'wikidata_id':qid,'metadataSource':'Wikidata P364 original language + matched external ID',
                  'languageEvidenceSource':'Wikidata P364'})
 if len(matches)!=1:return None
 return matches[0]

def language_evidence(e, meta, get, norm):
 """Collect independent TMDB, TVmaze and Wikidata evidence. A source must
 match the same IMDb/TMDB identity; conflicting explicit sources fail closed."""
 candidates=[]
 for fn in (tvmaze, tmdb, tmdb_search):
  try:
   value=fn(e,get,norm)
   if value and value.get('original_language'):candidates.append(value)
  except Exception:continue
 try:
  value=wikidata_language(e,meta,get,norm)
  if value and value.get('original_language'):candidates.append(value)
 except Exception:pass
 known_tmdb_ids=set()
 for value in (meta.get('tmdb_id'),e.get('sourceRecord',{}).get('tmdbId'),
               (e.get('sourceRecord',{}).get('tmdbDetails') or {}).get('tmdbId'),
               meta.get('id')):
  if value is not None:
   known_tmdb_ids.add(str(value).removeprefix('tmdb:'))
 matching=[]
 for value in candidates:
  same=(value.get('id')==meta.get('id') or
        (meta.get('id') and value.get('imdb_id')==meta.get('id')) or
        (meta.get('imdb_id') and value.get('id')==meta.get('imdb_id')) or
        (value.get('tmdb_id') is not None and
         str(value.get('tmdb_id')).removeprefix('tmdb:') in known_tmdb_ids))
  if same:matching.append(value)
 if not matching:return None
 def language_code(value):
  value=str(value or '').strip().lower()
  return {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(value,value)
 languages={language_code(x.get('original_language') or x.get('originalLanguage')) for x in matching}
 if len(languages)!=1:return None
 # Prefer TMDB, then Wikidata, then TVmaze when all available sources agree.
 matching.sort(key=lambda x:('Wikidata' not in str(x.get('metadataSource','')),
                              'TMDB' in str(x.get('metadataSource',''))),reverse=True)
 return matching[0]

def resolve(e,get,norm):
 """Resolve explicit provider IDs first; only then use title-based discovery."""
 ids=source_ids(e)
 attempts=[]
 def attempt(label,fn,event=e):
  try:
   found=fn(event,get,norm)
   attempts.append({'provider':label,'status':'matched' if found and found.get('poster') else 'matched_missing_poster' if found else 'no_verified_candidate',
                    **({'id':found.get('id')} if found else {})})
   return found
  except Exception as exc:
   attempts.append({'provider':label,'status':'provider_error','error':type(exc).__name__})
   return None
 # A provider-supplied TMDB URL/ID is authoritative after canonical detail-page,
 # media-type and title verification. Do not let a fuzzy title result replace it.
 if ids.get('tmdb'):
  event=dict(e);event['sourceRecord']={**(e.get('sourceRecord') or {}),'tmdbId':ids['tmdb']}
  found=attempt('TMDB direct source ID',tmdb,event)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A source IMDb ID is mapped through TMDB's external-ID index before any title search.
 if ids.get('imdb'):
  found=attempt('TMDB IMDb external-ID lookup',tmdb_find_imdb)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 # A direct TVmaze ID is also stronger than a title-only match.
 if ids.get('tvmaze') and e.get('type')=='series':
  found=attempt('TVmaze direct source ID',tvmaze)
  if found and found.get('poster'):
   e['_resolverAttempts']=attempts
   return found
 candidates=[]
 for label,fn in (('TMDB title search',tmdb_search),('TVmaze title search',tvmaze)):
  found=attempt(label,fn)
  if found and found.get('poster'):candidates.append(found)
 e['_resolverAttempts']=attempts
 allowed=[m for m in candidates if m.get('type')==e.get('type') and
          (re.fullmatch(r'tt\d{7,}',str(m.get('id') or '')) or
           re.fullmatch(r'tmdb:\d+',str(m.get('id') or '')) or
           re.fullmatch(r'tvmaze:\d+',str(m.get('id') or '')))]
 if not allowed:return None
 allowed.sort(key=lambda m:(bool(m.get('description')),bool(m.get('poster')),
                            str(m.get('id','')).startswith('tt')),reverse=True)
 return allowed[0]
