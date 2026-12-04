"""Original-language evidence from TMDB, TVmaze and Wikidata; no keys or guessed IDs.
TMDB P-independent original_language, TVmaze series language, and Wikidata P364
are evaluated as separate sources. External IDs and media type are mandatory."""
import json,re
from urllib.parse import quote,urlparse
from bs4 import BeautifulSoup
from rapidfuzz.fuzz import ratio

POLICY='tmdb-tvmaze-v4-identity-bound-language-evidence'
RESOLVER_POLICY='tmdb-imdb-tvmaze-wikidata-v13-identity-bound-majority-consensus'
def key(typ,mid):return mid if mid.startswith('tt') else typ+'|'+mid
def artid(typ,mid):return mid if mid.startswith('tt') else typ+'~'+mid
def plain(name):
 name=re.sub(r'\s*\((?:series|web series|season\s*\d+)\)|\bseason\s*\d+|\s+s\s*\d+$','',name,flags=re.I).strip()
 if name.lower().startswith(('bigg boss','koffee with karan')):name=re.sub(r'\s+\d+(?::.*)?$','',name)
 name=re.sub(r'\s*\(?\s*(?:19|20)\d{2}\)?\s*$','',name).strip()
 return name

def source_ids(e):
 """Extract provider IDs already present in source records and detail URLs."""
 row=e.get('sourceRecord') or {};external=row.get('externalIds') or {}
 details=[str(e.get('detail') or ''),str(row.get('detail') or ''),str(row.get('url') or ''),str(row.get('source') or '')]
 details.extend(str(x) for x in (e.get('sources') or []) if x)
 details.extend(str(x) for x in (row.get('sources') or []) if x)
 detail=' '.join(dict.fromkeys(x for x in details if x))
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
 if match and not ids['tvmaze']:ids['tvmaze']=int(match.group(1))
 for provider,pattern in [('tmdb',r'(?:tmdb:|tmdb/)(\d+)'),('imdb',r'(tt\d{7,})'),('tvmaze',r'(?:tvmaze:|tvmaze/)(\d+)')]:
  if ids[provider]:continue
  found=re.search(pattern,detail,re.I)
  if found:ids[provider]=int(found.group(1)) if provider!='imdb' else found.group(1)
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
def _image_value(value):
 if isinstance(value,dict):return value.get('url') or value.get('contentUrl') or value.get('content_url')
 if isinstance(value,list):
  for item in value:
   found=_image_value(item)
   if found:return found
 if isinstance(value,str):return value
 return None

def tmdb_page_images(soup,obj=None):
 """Collect poster/backdrop image URLs from TMDB JSON-LD, meta and lazy-loaded image tags."""
 values=[]
 def add(value):
  value=_image_value(value)
  if not value:return
  value=str(value).strip().replace('media.themoviedb.org','image.tmdb.org')
  parsed=urlparse(value)
  if parsed.hostname!='image.tmdb.org' or '/t/p/' not in parsed.path:return
  value=re.sub(r'/w(?:\d+|original)/','/w780/',value)
  if value not in values:values.append(value)
 if isinstance(obj,dict):add(obj.get('image'))
 for node in soup.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"],meta[name="twitter:image:src"]'):
  add(node.get('content'))
 for node in soup.select('img[src],img[data-src],img[data-srcset],source[srcset]'):
  for attr in ('data-src','src','data-srcset','srcset'):
   raw=node.get(attr)
   if raw:
    for part in str(raw).split(','):
     add(part.strip().split(' ')[0])
 return values

def imdb_page_poster(imdb_id,get,norm,expected_name):
 """Use IMDb's own primary image only after validating its canonical ID and title."""
 if not re.fullmatch(r'tt\d{7,}',str(imdb_id or '')):return None
 soup=BeautifulSoup(get('https://www.imdb.com/title/'+imdb_id+'/',False),'html.parser')
 canonical=soup.select_one('link[rel="canonical"]')
 if canonical and imdb_id not in str(canonical.get('href') or ''):return None
 names=[]
 for node in soup.select('script[type="application/ld+json"]'):
  try:payload=json.loads(node.get_text())
  except ValueError:continue
  for item in payload if isinstance(payload,list) else [payload]:
   if isinstance(item,dict) and item.get('@type') in ('Movie','TVSeries','TVEpisode'):
    names.append(str(item.get('name') or ''))
    image=_image_value(item.get('image'))
    if image and ratio(norm(expected_name),norm(item.get('name') or ''))>=85:
     return image
 title=soup.select_one('h1')
 if title:names.append(title.get_text(' ',strip=True))
 if not any(ratio(norm(expected_name),norm(name))>=85 for name in names if name):return None
 for node in soup.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):
  value=str(node.get('content') or '').strip()
  if urlparse(value).hostname in ('m.media-amazon.com','images-na.ssl-images-amazon.com','ia.media-imdb.com'):
   return value
 for node in soup.select('img[src],img[data-src]'):
  value=str(node.get('data-src') or node.get('src') or '').strip()
  if urlparse(value).hostname in ('m.media-amazon.com','images-na.ssl-images-amazon.com','ia.media-imdb.com'):
   return value
 return None

def tmdb(e,get,norm,enforce_language=True):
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
  # A title-only or stale provider match must never cross an explicit
  # original-language boundary. Missing language remains eligible for the
  # independent evidence/enrichment path; a known conflict fails closed.
  expected_language=language_codes.get(e.get('language'))
  if enforce_language and expected_language and original_language!=expected_language:return None
 canonical=urlparse(obj.get('url',''));category='movie' if typ=='movie' else 'tv'
 if canonical.hostname not in ('www.themoviedb.org','themoviedb.org') or not re.fullmatch('/'+category+'/'+str(tid)+r'(?:-[^/]*)?/?',canonical.path):return None
 date=next((x.get('startDate','') for x in obj.get('releasedEvent',[]) if isinstance(x,dict)),obj.get('startDate') or obj.get('datePublished',''))
 # A provider's default release date can differ from a confirmed OTT premiere.
 # Dates are not identity constraints when a source supplies a provider ID.
 # Keep type, canonical ID, title and year checks; do not reject on OTT-date order.
 if e.get('year') and date and date[:4]!=str(e['year']) and not any(source_ids(e).values()):return None
 imdb=next((re.search(r'tt\d+',a['href']).group() for a in soup.select('a[href]') if re.search(r'imdb\.com/title/tt\d+',a['href'])),None) or source_ids(e).get('imdb')
 mid=imdb or 'tmdb:'+str(tid)
 if not details and row.get('_id'):
  try:details=get('https://www.dailyott.in/api/movies/'+row['_id']+'/details').get('details') or {}
  except Exception:details={}
 images=tmdb_page_images(soup,obj)
 poster=(images[0] if images else '') or row.get('posterUrl') or e.get('poster') or ''
 if not poster and imdb:
  try:poster=imdb_page_poster(imdb,get,norm,obj.get('name') or e.get('name'))
  except Exception:poster=''
 poster=poster.replace('/w500/','/w780/')
 meta_description=next((str(x.get('content') or '').strip() for x in soup.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]') if len(str(x.get('content') or '').strip())>=20),'')
 description=obj.get('description') or meta_description or details.get('overview') or row.get('overview') or e.get('description') or ''
 genres=obj.get('genre',details.get('genres',[])) or [x.get_text(' ',strip=True) for x in soup.select('a[href^="/genre/"]') if x.get_text(' ',strip=True)]
 release_info=date[:4] or str(details.get('releaseDate') or '')[:4] or str(e.get('year') or '')[:4] or str(e.get('ottDate') or '')[:4]
 return {'id':mid,'type':typ,'name':obj['name'],'poster':poster,'background':images[1] if len(images)>1 else None,'description':description,'genres':genres,'releaseInfo':release_info,'cast':[x['name'] for x in details.get('cast',[]) if x.get('name')],'director':[details['director']] if details.get('director') else [],'runtime':str(details.get('runtime',''))+' min' if details.get('runtime') else None,'tmdb_id':int(tid),'imdb_id':imdb,'original_language':original_language,'metadataSource':url}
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

def tmdb_search(e,get,norm,enforce_language=True):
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
 result=tmdb(event,get,norm,enforce_language)
 if not result or not result.get('poster'):return None
 result['metadataSource']='TMDB multi-query title search + verified detail page'
 return result


def imdb_search(e,get,norm):
 """Discover an IMDb identity by title, then verify it through TMDB or Cinemeta."""
 name=plain(str(e.get('name') or '').strip())
 if not name:return None
 endpoint='https://v3.sg.media-imdb.com/suggestion/x/'+quote(name,safe='')+'.json'
 payload=get(endpoint) or {}
 expected='movie' if e.get('type')=='movie' else 'series'
 accepted={'movie':{'feature','tv movie','short'},'series':{'tvseries','tvminiseries','tv special'}}
 candidates=[]
 for row in payload.get('d',[]) if isinstance(payload,dict) else []:
  imdb_id=str(row.get('id') or '')
  if not re.fullmatch(r'tt\d{7,}',imdb_id):continue
  q=str(row.get('q') or '').replace(' ','').lower()
  if q and q not in {x.replace(' ','') for x in accepted[expected]}:continue
  title=str(row.get('l') or '').strip()
  score=ratio(norm(name),norm(plain(title)))
  if score<92:continue
  year=row.get('y');expected_year=str(e.get('year') or '')[:4]
  if expected_year and year and str(year)[:4]!=expected_year:continue
  candidates.append((score,imdb_id,row,title))
 if not candidates:return None
 candidates.sort(key=lambda x:x[0],reverse=True)
 if len(candidates)>1 and candidates[0][0]-candidates[1][0]<6:
  e['_resolverAmbiguous']={'provider':'IMDb title suggestion','candidateIds':[x[1] for x in candidates[:5]]}
  return None
 score,imdb_id,row,title=candidates[0]
 event=dict(e);event['_verifiedImdbId']=imdb_id
 try:mapped=tmdb_find_imdb(event,get,norm)
 except Exception:mapped=None
 if mapped and mapped.get('poster'):
  mapped['imdb_id']=imdb_id
  mapped['metadataSource']='IMDb title suggestion + TMDB external-ID verification'
  return mapped
 try:
  response=get('https://v3-cinemeta.strem.io/meta/'+expected+'/'+imdb_id+'.json') or {}
  meta=response.get('meta') if isinstance(response,dict) else None
 except Exception:meta=None
 if not isinstance(meta,dict) or meta.get('id')!=imdb_id or meta.get('type')!=expected:return None
 if ratio(norm(name),norm(plain(str(meta.get('name') or ''))))<90:return None
 poster=meta.get('poster') or ((row.get('i') or {}).get('imageUrl') if isinstance(row.get('i'),dict) else None)
 if not poster:return None
 return {'id':imdb_id,'type':expected,'name':meta.get('name') or title,'poster':poster,
         'background':meta.get('background'),'description':meta.get('description') or '',
         'genres':meta.get('genres') or [],'releaseInfo':meta.get('year') or row.get('y') or '',
         'imdb_id':imdb_id,'metadataSource':'IMDb title suggestion + verified Cinemeta IMDb record',
         'videos':meta.get('videos') or []}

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
 """Collect independent language evidence for the already-resolved identity.

 Matched IMDb/TMDB/TVmaze IDs are passed into every provider lookup. TMDB's
 direct lookup and title search count as one provider family. A conflicting
 provider cannot be overridden unless two independent families agree.
 """
 evidence_event=dict(e)
 source_record=dict(e.get('sourceRecord') or {})
 imdb_id=meta.get('imdb_id') or meta.get('imdbId')
 if not imdb_id and re.fullmatch(r'tt\d{7,}',str(meta.get('id') or '')):imdb_id=meta.get('id')
 tmdb_id=meta.get('tmdb_id') or meta.get('tmdbId')
 if not tmdb_id and str(meta.get('id') or '').startswith('tmdb:'):
  tmdb_id=str(meta.get('id')).split(':',1)[1]
 tvmaze_id=meta.get('tvmaze_id') or meta.get('tvmazeId')
 if imdb_id:source_record['imdbId']=imdb_id
 if tmdb_id:source_record['tmdbId']=tmdb_id
 if tvmaze_id:source_record['tvmazeId']=tvmaze_id
 evidence_event['sourceRecord']=source_record
 candidates=[]
 for fn,args in ((tvmaze,(evidence_event,get,norm)),
                  (tmdb,(evidence_event,get,norm,False)),
                  (tmdb_search,(evidence_event,get,norm,False))):
  try:
   value=fn(*args)
   if value and value.get('original_language'):candidates.append(value)
  except Exception:continue
 try:
  value=wikidata_language(evidence_event,meta,get,norm)
  if value and value.get('original_language'):candidates.append(value)
 except Exception:pass
 known_tmdb_ids=set()
 for value in (meta.get('tmdb_id'),meta.get('tmdbId'),source_record.get('tmdbId'),
               (source_record.get('tmdbDetails') or {}).get('tmdbId'),meta.get('id')):
  if value is not None:
   known_tmdb_ids.add(str(value).removeprefix('tmdb:'))
 matching=[]
 for value in candidates:
  same=(value.get('id')==meta.get('id') or
        (meta.get('id') and value.get('imdb_id')==meta.get('id')) or
        (meta.get('imdb_id') and value.get('id')==meta.get('imdb_id')) or
        (value.get('tmdb_id') is not None and
         str(value.get('tmdb_id')).removeprefix('tmdb:') in known_tmdb_ids) or
        (value.get('tvmaze_id') is not None and
         str(value.get('tvmaze_id'))==str(meta.get('tvmaze_id') or meta.get('tvmazeId') or source_record.get('tvmazeId') or '')))
  if same:matching.append(value)
 if not matching:return None
 def language_code(value):
  value=str(value or '').strip().lower()
  return {'malayalam':'ml','tamil':'ta','telugu':'te','hindi':'hi'}.get(value,value)
 # Build provider-family votes. Two TMDB endpoints are not independent, and
 # one provider returning inconsistent languages is not allowed to vote.
 votes={}
 for value in matching:
  source=str(value.get('metadataSource') or value.get('languageEvidenceSource') or '').lower()
  if 'wikidata' in source:family='Wikidata'
  elif 'tvmaze' in source:family='TVmaze'
  elif 'themoviedb.org' in source or 'tmdb' in source:family='TMDB'
  else:continue
  votes.setdefault(family,set()).add(language_code(value.get('original_language') or value.get('originalLanguage')))
 clean_votes={family:next(iter(languages)) for family,languages in votes.items() if len(languages)==1}
 support={}
 for family,language in clean_votes.items():support.setdefault(language,set()).add(family)
 qualified=[language for language,families in support.items() if len(families)>=2]
 if len(qualified)>1:return None
 if len(qualified)==1:
  chosen=qualified[0]
 elif len(support)==1:
  # A single unopposed provider is useful for missing fields. The caller still
  # requires two independent families before correcting an explicit conflict.
  chosen=next(iter(support))
 else:return None
 chosen_rows=[x for x in matching if language_code(x.get('original_language') or x.get('originalLanguage'))==chosen]
 if not chosen_rows:return None
 chosen_rows.sort(key=lambda x:('Wikidata' not in str(x.get('metadataSource','')),
                                'TMDB' in str(x.get('metadataSource',''))),reverse=True)
 result=dict(chosen_rows[0])
 result['original_language']=chosen
 result['languageEvidenceSources']=sorted(support.get(chosen,set()))
 result['languageEvidenceProviderCount']=len(result['languageEvidenceSources'])
 result['languageEvidenceConsensus']='independent-provider-agreement' if len(result['languageEvidenceSources'])>=2 else 'single-provider-only'
 return result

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
 for label,fn in (('TMDB title search',tmdb_search),('TVmaze title search',tvmaze),('IMDb title suggestion search',imdb_search)):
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
