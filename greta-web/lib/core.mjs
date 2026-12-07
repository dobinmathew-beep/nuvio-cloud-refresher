// Preserve the verified BTTR poster host and IMDb alias resolver in production.
import {readFileSync} from 'node:fs';
const SEED=Object.fromEntries(['catalogs.json','metadata.json','status.json'].map(n=>{try{return [n,JSON.parse(readFileSync(new URL('../seed/'+n,import.meta.url),'utf8'))]}catch{return [n,{}]}}));
const PAGE='';const ICON='';
// Keep response payloads bounded; Stremio/Nuvio clients fetch later pages with skip=50.
const CATALOG_PAGE_SIZE=50;
const ORIGIN='https://dobins-indian-catalog.quickfield138.chatgpt.site';
const RAW='https://raw.githubusercontent.com/dobinmathew-beep/nuvio-cloud-refresher/';
const REF_API='https://api.github.com/repos/dobinmathew-beep/nuvio-cloud-refresher/commits/dobins-catalog';
const LANGS={ml:'Malayalam',ta:'Tamil',te:'Telugu',hi:'Hindi'};
function artId(type,id){return id.startsWith('tt')?id:type+'~'+id;}
const JUST_ADDED_RENDERER_ORIGIN='https://great-indian-upcoming-posters.onrender.com';
export function buildJustAddedRendererUrl(type,id){
 const value=String(id||'');
 if(/^tt\d{7,10}$/.test(value))return JUST_ADDED_RENDERER_ORIGIN+'/poster/'+value+'.jpg?badge=just-added&v=8';
 const tmdb=value.match(/^tmdb:(\d{1,12})$/);
 if(tmdb)return JUST_ADDED_RENDERER_ORIGIN+'/poster/tmdb/'+tmdb[1]+'.jpg?badge=just-added&type='+(type==='movie'?'movie':'tv')+'&v=8';
 return null;
}
export function buildCatalogPosterUrl(origin,type,id,justAdded=false){
 return origin+'/art/poster/'+artId(type,id)+(justAdded?'?badge=just-added&v=8':'?v=8');
}
function metaKey(type,id){return id.startsWith('tt')?id:type+'|'+id;}
const CATALOG_METADATA_FIELDS=['released','releaseDate','release_date','ottDate','ott','releaseKind','availability','digitalReleaseDate','ottReleaseDate','theatricalReleaseDate','theatricalReleases','originalReleaseDate','hasTheatricalRelease','physicalReleases','latestEpisodeReleasedAt','latestEpisodeReleaseDate','latestDigitalReleaseDate','firstAired','premiereDate','nextReleaseDate','nextEpisodeReleaseAt','nextSeasonReleaseAt','videos','seasons','imdb_id','imdbId','imdb','externals','externalIds','ids'];
function hasMetadataValue(value){return value!==undefined&&value!==null&&value!==''&&!(Array.isArray(value)&&value.length===0);}
const EVENT_DATE_FIELDS=new Set(['ottDate','digitalReleaseDate','ottReleaseDate','theatricalReleaseDate','originalReleaseDate','latestEpisodeReleasedAt','latestEpisodeReleaseDate','latestDigitalReleaseDate','firstAired','premiereDate']);
function mergeCatalogRecords(existing,incoming,keyOf,onlyNewer=false){
 const prior=Array.isArray(existing)?existing:[],next=Array.isArray(incoming)?incoming:[];
 const latestPrior=prior.map(x=>String(x?.released||x?.airdate||x?.date||'').slice(0,10)).filter(x=>validDays([x]).length).sort().at(-1)||'';
 const additions=onlyNewer?next.filter(x=>String(x?.released||x?.airdate||x?.date||'').slice(0,10)>latestPrior):next;
 const values=[...prior,...additions],map=new Map();
 for(const value of values){
  if(!value||typeof value!=='object')continue;
  const key=keyOf(value);
  if(!map.has(key)){map.set(key,value);continue;}
  const old=map.get(key),oldDay=String(old.released||old.airdate||old.date||'').slice(0,10),newDay=String(value.released||value.airdate||value.date||'').slice(0,10);
  map.set(key,newDay>oldDay?{...old,...value}:{...value,...old});
 }
 return [...map.values()];
}
export function enrichCatalogItem(item,details={}){
 const enriched={...item};
 for(const key of CATALOG_METADATA_FIELDS){
  if(!hasMetadataValue(details?.[key]))continue;
  const value=details[key];
  if(['availability','theatricalReleases','physicalReleases','videos'].includes(key)){
   const keyOf=key==='availability'?x=>String(x.kind||'')+'|'+String(x.date||'')+'|'+String((x.platforms||[]).join(',')):
    key==='videos'?x=>String(x.id||[x.season,x.episode,x.name].join('|')):
    x=>String(x.date||'')+'|'+String(x.country||x.region||x.territory||'');
   enriched[key]=mergeCatalogRecords(enriched[key],value,keyOf,key!=='videos');
  }else if(key==='ott'&&typeof value==='object'){
   const old=enriched.ott&&typeof enriched.ott==='object'?enriched.ott:{};
   enriched.ott={...old,...value,date:[old.date,value.date].filter(Boolean).map(x=>String(x).slice(0,10)).sort().at(-1)};
  }else if(EVENT_DATE_FIELDS.has(key)){
   const dates=[enriched[key],value].filter(Boolean).map(x=>String(x).slice(0,10)).filter(x=>validDays([x]).length).sort();
   if(dates.length)enriched[key]=dates.at(-1);
  }else if(!hasMetadataValue(enriched[key]))enriched[key]=value;
 }
 return enriched;
}
export function mergeEpisodeMetadata(base,fresh){
 if(!base||!fresh||fresh.id!==base.id||fresh.type!==base.type)return base;
 const merged={...base};
 for(const key of ['videos','seasons']){
  if(Array.isArray(fresh[key])&&fresh[key].length)merged[key]=fresh[key];
 }
 return merged;
}
const ID_ALIASES={"tt34221824":"series|tmdb:273771","tt37541677":"movie|tmdb:1576369","tt8537520":"series|tvmaze:37295","tt43695670":"series|tmdb:332989","tt7084920":"series|tvmaze:31247","tt7805494":"series|tvmaze:78507","tt32086077":"movie|tmdb:927547","tt2257284":"movie|tmdb:431582","tt2016894":"movie|tmdb:85985","tt1188996":"movie|tmdb:26022","tt1187043":"movie|tmdb:20453","tt0986264":"movie|tmdb:7508","tt28259207":"movie|tmdb:1160018","tt16997004":"series|tmdb:249765","tt14420552":"series|tvmaze:55676","tt50286925":"series|tmdb:340197","tt37971394":"movie|tmdb:1515729","tt37458112":"movie|tmdb:1433117","tt30460421":"movie|tmdb:1209511","tt22797990":"movie|tmdb:1036081","tt10908160":"movie|tmdb:1503567","tt14682792":"series|tmdb:224729","tt18313998":"series|tmdb:277329","tt14803240":"series|tmdb:338501","tt31398701":"series|tmdb:236891","tt27327486":"series|tmdb:275991","tt30632873":"series|tmdb:236425","tt33702419":"series|tmdb:294178","tt32176709":"series|tmdb:254896","tt38509392":"series|tmdb:276584","tt34799015":"series|tmdb:278802","tt30831829":"series|tmdb:278795","tt32512778":"series|tmdb:337265","tt32062538":"series|tmdb:276607","tt32589618":"series|tmdb:278797","tt31643804":"series|tmdb:276615","tt32335206":"series|tmdb:276612","tt41100531":"series|tmdb:317896","tt40494646":"series|tmdb:315927","tt39989131":"series|tmdb:315194","tt35666025":"series|tmdb:281733","tt35376041":"series|tmdb:263299","tt27519661":"series|tmdb:209334","tt31914057":"series|tmdb:282467","tt37678386":"series|tmdb:297839","tt49702110":"series|tmdb:339474","tt50063835":"series|tmdb:338390","tt44101690":"series|tmdb:331932","tt43708665":"series|tmdb:328818","tt44112767":"series|tmdb:332299","tt40859434":"series|tmdb:316958","tt42755616":"series|tmdb:217167","tt31863147":"series|tmdb:249771","tt5162390":"movie|tmdb:1166688"};
const IMDB_BY_META=Object.fromEntries(Object.entries(ID_ALIASES).map(([imdb,key])=>[key,imdb]));
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Methods':'GET, HEAD, OPTIONS','Access-Control-Allow-Headers':'Content-Type'};
const catalogDefs=Object.entries(LANGS).flatMap(([code,label])=>['movie','series'].map(type=>({id:'dobins_'+code+'_'+type,type,name:label+' · Latest Home '+(type==='movie'?'Movies':'Series'),pageSize:CATALOG_PAGE_SIZE,extra:[{name:'skip',isRequired:false},{name:'search',isRequired:false}]})));
const manifest={id:'com.dobin.indian.digital.catalog',version:'1.3.0',name:'Dobins Indian Catalog',description:'Eight verified Malayalam, Tamil, Telugu and Hindi movie and series catalogs. IMDb, TMDB and TVmaze metadata. Confirmed OTT and released DVD/Blu-ray movies, newest home releases first. Full source refresh every two hours in Asia/Muscat; all eight published catalog endpoints are checked every 30 minutes, with failed-source retries on the next check. Catalog companion for AIOMetadata. AIOMetadata supplies detail pages, trailers, recommendations and episodes; playback uses existing stream add-ons.',logo:ORIGIN+'/icon.png',resources:[{name:'catalog',types:['movie','series']}],types:['movie','series'],idPrefixes:['tt','tmdb:','tvmaze:'],catalogs:catalogDefs,behaviorHints:{configurable:false,configurationRequired:false}};
const snapshots=new Map(),jobs=new Map(),snapshotHealth=new Map();
const DATE_RE=/^[0-9]{4}-[0-9]{2}-[0-9]{2}$/;
const validDays=values=>values.map(v=>String(v||'').slice(0,10)).filter(v=>DATE_RE.test(v));
const availabilityDays=(item,kind)=>(Array.isArray(item.availability)?item.availability:[])
  .filter(x=>x&&x.kind===kind&&x.date).map(x=>x.date);
function theatricalDays(item){
  const values=[...availabilityDays(item,'theatrical'),
    ...(Array.isArray(item.theatricalReleases)?item.theatricalReleases.filter(x=>x&&x.date).map(x=>x.date):[]),
    item.theatricalReleaseDate];
  if(item.hasTheatricalRelease)values.push(item.originalReleaseDate);
  if(item.releaseKind==='theatrical')values.push(item.releaseDate);
  return validDays(values);
}
function digitalDays(item){
  let values=validDays([...availabilityDays(item,'digital'),item.ottDate,item.digitalReleaseDate,item.ottReleaseDate,item.latestDigitalReleaseDate,item.ott?.date]);
  if(!values.length&&item.releaseKind==='digital')values=validDays([item.releaseDate]);
  return values;
}
function physicalDays(item){
  return validDays([...availabilityDays(item,'physical'),
    ...(Array.isArray(item.physicalReleases)?item.physicalReleases.filter(x=>x&&x.date).map(x=>x.date):[])]);
}
function latestReleasedEpisodeDays(item,today){
  return validDays((Array.isArray(item.videos)?item.videos:[])
    .map(video=>video?.released||video?.airdate))
    .filter(day=>day<=today);
}
export function effectiveCatalogDate(item,now=new Date()){
  const parts=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Muscat',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).reduce((o,p)=>(o[p.type]=p.value,o),{});
  const today=parts.year+'-'+parts.month+'-'+parts.day;
  if(item.type==='series'){
    const episodes=[...validDays([item.latestEpisodeReleasedAt,item.latestEpisodeReleaseDate]),...latestReleasedEpisodeDays(item,today)];
    const digital=digitalDays(item);
    const releasedDigital=digital.filter(day=>day<=today);
    if(episodes.length||releasedDigital.length)return [...episodes,...releasedDigital].sort().at(-1)||'';
    if(digital.length)return digital.sort().at(-1)||'';
    return validDays([item.releaseKind==='digital'?item.releaseDate:null,item.firstAired,item.premiereDate]).sort().at(-1)||'';
  }
  const theatrical=theatricalDays(item),digital=digitalDays(item);
  // Catalog position follows the newest verified release event. A later
  // theatrical date moves a title forward; a later OTT date moves it forward
  // again. Do not keep theatrical movies in a permanent priority bucket.
  if(theatrical.length||digital.length)return [...theatrical,...digital].sort().at(-1)||'';
  const physical=physicalDays(item);
  if(physical.length)return physical.sort().at(-1);
  return item.releaseKind!=='theatrical'&&item.releaseKind!=='physical'?(validDays([item.releaseDate])[0]||''):'';
}
export function moviePhase(item,today){
  if(item.type!=='movie')return 1;
  const theatrical=theatricalDays(item),digital=digitalDays(item);
  if(theatrical.length)return 3;
  const firstDigital=digital.sort()[0]||'';
  if(firstDigital&&firstDigital>today)return 2;
  if(firstDigital)return 1;
  return physicalDays(item).length||effectiveCatalogDate(item)?0:-1;
}
export function sortCatalogMetas(items,now=new Date()){
  return [...(Array.isArray(items)?items:[])].sort((a,b)=>{
    const ad=effectiveCatalogDate(a,now),bd=effectiveCatalogDate(b,now);
    if(Boolean(ad)!==Boolean(bd))return ad?-1:1;
    if(ad!==bd)return bd.localeCompare(ad);
    return String(b.name||'').localeCompare(String(a.name||''),'en',{sensitivity:'base'});
  });
}


let latestDataRef='',latestDataRefAt=0,latestDataRefJob=null;
async function upstream(url,timeout=12000){
 const headers=url.startsWith(REF_API)?{'Accept':'application/vnd.github+json','User-Agent':'the-great-indian-addon','Cache-Control':'no-cache','Pragma':'no-cache'}:url.startsWith(RAW)?{'Cache-Control':'no-cache','Pragma':'no-cache'}:{};
 const r=await fetch(url,{headers,cache:'no-store',signal:AbortSignal.timeout(timeout)});
 if(!r.ok)throw Error('Upstream '+r.status);
 return r;
}
async function currentDataRef(){
 if(latestDataRef&&Date.now()-latestDataRefAt<60000)return latestDataRef;
 if(latestDataRefJob)return latestDataRefJob;
 latestDataRefJob=(async()=>{
  try{
   const r=await upstream(REF_API,10000);
   const value=await r.json();
   if(!/^[a-f0-9]{40}$/i.test(value.sha||''))throw Error('GitHub returned an invalid catalog commit');
   latestDataRef=value.sha;latestDataRefAt=Date.now();return latestDataRef;
  }catch(error){
   if(latestDataRef)return latestDataRef;
   throw error;
  }
 })();
 try{return await latestDataRefJob;}finally{latestDataRefJob=null;}
}
async function data(name){
 const old=snapshots.get(name);
 if(old&&Date.now()-old.at<60000)return old.value;
 if(jobs.has(name))return jobs.get(name);
 const task=(async()=>{
  try{
   const ref=await currentDataRef();
   const r=await upstream(RAW+ref+'/dobins-indian-catalog/data/'+name+'?v='+ref);
   const value=await r.json();
   if(!value||typeof value!=='object')throw Error('Invalid catalog snapshot');
   snapshots.set(name,{value,at:Date.now()});
   snapshotHealth.set(name,{source:'github_raw',fetchedAt:new Date().toISOString(),commit:ref});
   return value;
  }catch(error){
   const detail=String(error?.message||error).slice(0,180);
   if(old){snapshotHealth.set(name,{source:'memory_cache',fetchedAt:new Date(old.at).toISOString(),error:detail});return old.value;}
   const seed=SEED[name]||{};
   snapshotHealth.set(name,{source:Object.keys(seed).length?'build_seed':'unavailable',fetchedAt:null,error:detail});
   return seed;
  }
 })();
 jobs.set(name,task);
 try{return await task;}finally{jobs.delete(name);}
}
async function dataHealth(){const [catalogs,status,metadata,discovery]=await Promise.all([data('catalogs.json'),data('status.json'),data('metadata.json'),data('upcoming-discovery.json')]);return {checkedAt:new Date().toISOString(),sourceCommit:latestDataRef||null,snapshots:Object.fromEntries(['catalogs.json','status.json','metadata.json','upcoming-discovery.json'].map(name=>[name,snapshotHealth.get(name)||{source:'memory_cache',fetchedAt:null}])),statusUpdatedAt:status.updatedAt||null,catalogCounts:Object.fromEntries(Object.entries(catalogs).map(([id,rows])=>[id,Array.isArray(rows)?rows.length:0])),catalogIdSets:Object.fromEntries(Object.entries(catalogs).map(([id,rows])=>[id,Array.isArray(rows)?rows.map(x=>String(x?.id||'')).filter(Boolean).sort():[]])),metadataRecords:Object.keys(metadata).length,upcomingDiscovery:discovery.counts||{total:0}};}
function json(value,status=200){return Response.json(value,{status,headers:{...CORS,'Cache-Control':'public, max-age=300','X-Content-Type-Options':'nosniff'}});}
async function meta(type,id){const all=await data('metadata.json');let m=all[metaKey(type,id)]||(ID_ALIASES[id]?all[ID_ALIASES[id]]:null);if(!m||m.type!==type)return null;m={...m};
 if(type==='series'&&id.startsWith('tt')&&(!m.videos||!m.videos.length)){try{const fresh=(await(await upstream('https://v3-cinemeta.strem.io/meta/'+type+'/'+id+'.json')).json()).meta;if(fresh?.id===id&&fresh.type===type)m=mergeEpisodeMetadata(m,fresh);}catch{}
  if(!m.videos?.length)try{const show=await(await upstream('https://api.tvmaze.com/lookup/shows?imdb='+id)).json();if(show.externals?.imdb===id){const episodes=await(await upstream('https://api.tvmaze.com/shows/'+show.id+'/episodes')).json();m.videos=episodes.filter(e=>Number.isInteger(e.season)&&Number.isInteger(e.number)).map(e=>({id:id+':'+e.season+':'+e.number,title:e.name,season:e.season,episode:e.number,...(e.airdate?{released:e.airdate+'T00:00:00.000Z'}:{}),...(e.image?.original?{thumbnail:e.image.original}:{})}));}}catch{}
 }
 const ott=m.ott;const description=(ott?(ott.kind==='physical'?'Physical release: ':'Digital release: ')+ott.date+' · '+(ott.platforms||[]).join(' · ')+'\n\n':'')+(m.description||'');
 const clean=Object.fromEntries(Object.entries(m).filter(([k])=>!k.startsWith('_')&&!['artwork','ott'].includes(k)));return {...clean,id,type,poster:ORIGIN+'/art/poster/'+artId(type,id)+'?v=8',background:ORIGIN+'/art/background/'+artId(type,id),logo:ORIGIN+'/art/logo/'+artId(type,id),description};}
const artHosts=['image.tmdb.org','images.metahub.space','live.metahub.space','m.media-amazon.com','assets.fanart.tv','api.ratingposterdb.com','cinebuds.com','www.cinebuds.com','static.tvmaze.com'];
async function art(kind,id,request){
 const requestUrl=new URL(request.url);
 const badgeRequested=kind==='poster'&&requestUrl.searchParams.get('badge')==='just-added';
 const bits=id.split('~');
 const type=bits.length===2?bits[0]:'';
 const rawId=bits.length===2?bits[1]:id;
 let cache;
 try{if(globalThis.caches)cache=await caches.open('dobins-indian-art-v3');}catch{}
 const key=new Request(ORIGIN+'/art/'+kind+'/'+id+(badgeRequested?'?badge=just-added&v=8':'?v=8'));
 const saved=await cache?.match(key);
 if(saved)return saved;

 const all=await data('metadata.json');
 const m=all[bits.length===2?metaKey(type,rawId):rawId]||(ID_ALIASES[rawId]?all[ID_ALIASES[rawId]]:null)||{};
 const catalogs=await data('catalogs.json');
 const catalogEntry=Object.values(catalogs).flatMap(items=>Array.isArray(items)?items:[]).find(item=>item?.id===rawId&&(!type||item.type===type))||{};
 if(kind==='poster'){
  // Resolve every supported catalog ID to the shared Render poster pipeline.
  // IMDb is preferred; TMDB and TVmaze aliases are handled by Render as well.
  const imdbId=rawId.startsWith('tt')?rawId:
   (IMDB_BY_META[metaKey(type,rawId)]||m.imdb_id||m.imdbId||m.imdb||m.externals?.imdb||'');
  let rendererUrl=null;
  if(/^tt\d{7,10}$/.test(String(imdbId))){
   rendererUrl=new URL('/poster/'+imdbId+'.jpg',JUST_ADDED_RENDERER_ORIGIN);
  }else{
   const tmdb=rawId.match(/^tmdb:(\d{1,12})$/);
   const tvmaze=rawId.match(/^tvmaze:(\d{1,12})$/);
   if(tmdb){
    rendererUrl=new URL('/poster/tmdb/'+tmdb[1]+'.jpg',JUST_ADDED_RENDERER_ORIGIN);
    rendererUrl.searchParams.set('type',type==='movie'?'movie':'tv');
   }else if(tvmaze){
    rendererUrl=new URL('/poster/tvmaze/'+tvmaze[1]+'.jpg',JUST_ADDED_RENDERER_ORIGIN);
    rendererUrl.searchParams.set('type','tv');
   }
  }

  const artworkCandidates=[
   ...(Array.isArray(m.artwork?.posters)?m.artwork.posters:[]),m.poster,
   ...(Array.isArray(catalogEntry.artwork?.posters)?catalogEntry.artwork.posters:[]),catalogEntry.poster
  ].filter((value,index,array)=>typeof value==='string'&&value.trim()&&array.indexOf(value)===index);
  const fallback=artworkCandidates.find(value=>{
   try{
    const u=new URL(value);
    return u.protocol==='https:'&&!u.username&&!u.password&&!u.port&&
     artHosts.includes(u.hostname)&&!['btttr.cc','api.ratingposterdb.com','live.metahub.space'].includes(u.hostname)&&
     /\.(?:jpe?g|png|webp|avif)$/i.test(u.pathname);
   }catch{return false;}
  });

  if(rendererUrl){
   if(badgeRequested)rendererUrl.searchParams.set('badge','just-added');
   rendererUrl.searchParams.set('v','8');
   if(fallback)rendererUrl.searchParams.set('fallback',fallback);
   try{
    const r=await upstream(rendererUrl.href,45000);
    const mime=(r.headers.get('Content-Type')||'').split(';')[0].trim().toLowerCase();
    const status=r.headers.get('X-Poster-Date-Status')||'';
    if(!r.ok||!mime.startsWith('image/')||!status)throw Error('Shared renderer unavailable or returned an unprocessed image (HTTP '+r.status+', '+(status||'no badge status')+')');
    const bytes=await r.arrayBuffer();
    if(bytes.byteLength<500||bytes.byteLength>15000000)throw Error('Renderer image size outside limits');
    const justAdded=r.headers.get('X-Poster-Just-Added')==='true';
    const releaseDate=r.headers.get('X-Poster-Date')||'none';
    const releaseKind=r.headers.get('X-Poster-Date-Type')||'none';
    const headers={...CORS,'Content-Type':mime,'Cache-Control':'public, max-age=300, stale-while-revalidate=300','X-Content-Type-Options':'nosniff','X-Poster-Date-Status':status,'X-Poster-Just-Added':justAdded?'true':'false','X-Poster-Date':releaseDate,'X-Poster-Date-Type':releaseKind,'X-Poster-Source':r.headers.get('X-Poster-Source')||'BetterPosters'};
    if(justAdded)headers['X-Poster-Badge']='Just Added';
    else if(status.includes('upcoming-date'))headers['X-Poster-Badge']=releaseKind==='episode'?'New Episode':'Coming';
    const image=new Response(bytes,{headers});
    if(cache)await cache.put(key,image.clone());
    return image;
   }catch(error){
    console.warn('[shared-poster-renderer-failed]',JSON.stringify({id:rawId,type,imdbId:imdbId||null,badgeRequested,error:String(error?.message||error).slice(0,200)}));
   }
  }
 }

 const artwork=m.artwork?.[kind==='poster'?'posters':kind==='logo'?'logos':'backgrounds'];
 const catalogArtwork=catalogEntry.artwork?.[kind==='poster'?'posters':kind==='logo'?'logos':'backgrounds'];
 const candidates=[...(Array.isArray(artwork)?artwork:[]),m[kind],...(Array.isArray(catalogArtwork)?catalogArtwork:[]),catalogEntry[kind]].filter((value,index,array)=>typeof value==='string'&&value.trim()&&array.indexOf(value)===index);
 if(!candidates.length&&kind!=='logo')return new Response('Artwork unavailable',{status:503,headers:{...CORS,'Retry-After':'60'}});
 for(const candidate of candidates){
  try{
   const u=new URL(candidate);
   if(!artHosts.includes(u.hostname))continue;
   const r=await upstream(u.href,10000);
   const mime=r.headers.get('Content-Type')||'';
   if(!mime.startsWith('image/'))continue;
   const bytes=await r.arrayBuffer();
   if(bytes.byteLength<500||bytes.byteLength>15000000)continue;
   const headers={...CORS,'Content-Type':mime,'Cache-Control':badgeRequested?'public, max-age=60':'public, max-age=86400','X-Content-Type-Options':'nosniff'};
   if(badgeRequested)headers['X-Poster-Badge']='missing';
   const image=new Response(bytes,{headers});
   if(cache&&!badgeRequested&&kind!=='poster')await cache.put(key,image.clone());
   return image;
  }catch{}
 }
 if(kind==='logo'&&m._logoFallback)return new Response(Uint8Array.from(atob(m._logoFallback),c=>c.charCodeAt(0)),{headers:{...CORS,'Content-Type':'image/png','Cache-Control':'public, max-age=3600'}});
 return new Response('Artwork temporarily unavailable',{status:503,headers:{...CORS,'Retry-After':'60'}});
}
export {manifest,data,meta,dataHealth};
export default {async fetch(request){const url=new URL(request.url);try{url.pathname=decodeURIComponent(url.pathname);}catch{}if(request.method==='OPTIONS')return new Response(null,{status:204,headers:CORS});if(!['GET','HEAD'].includes(request.method))return json({error:'Method not allowed'},405);let response;
 if(url.pathname==='/')response=new Response(PAGE,{headers:{...CORS,'Content-Type':'text/html; charset=utf-8','Cache-Control':'public, max-age=300'}});
 else if(url.pathname==='/icon.png')response=new Response(Uint8Array.from(atob(ICON),c=>c.charCodeAt(0)),{headers:{...CORS,'Content-Type':'image/png','Cache-Control':'public, max-age=86400'}});
 else if(url.pathname==='/manifest.json')response=json(manifest);
 else if(url.pathname==='/standalone/manifest.json')response=json({...manifest,id:manifest.id+'.standalone',name:manifest.name+' (Standalone)',resources:[...manifest.resources,{name:'meta',types:['movie','series'],idPrefixes:manifest.idPrefixes}]});
 else if(url.pathname.startsWith('/bootstrap/')){const name=url.pathname.slice(11);response=Object.hasOwn(SEED,name)?json(SEED[name]):json({error:'Not found'},404);}
 else if(url.pathname==='/status.json')response=json(await data('status.json'));
 else if(url.pathname==='/upcoming-discovery.json')response=json(await data('upcoming-discovery.json'));
 else {const a=url.pathname.match(/^\/art\/(poster|background|logo)\/((?:tt\d+)|(?:(?:movie|series)~(?:tmdb|tvmaze):\d+))$/),m=url.pathname.match(/^\/meta\/(movie|series)\/((?:tt\d+)|(?:(?:tmdb|tvmaze):\d+))\.json$/),c=url.pathname.match(/^\/catalog\/(movie|series)\/(dobins_(?:ml|ta|te|hi)_(?:movie|series))(?:\/(.*))?\.json$/);
  if(a)response=await art(a[1],a[2],request);else if(m)response=json({meta:await meta(m[1],m[2])});else if(c){const def=catalogDefs.find(d=>d.id===c[2]&&d.type===c[1]);if(!def)response=json({metas:[]});else {let p;try{p=new URLSearchParams(c[3]?decodeURIComponent(c[3]):url.search);}catch{p=new URLSearchParams();}const skip=Math.max(0,parseInt(p.get('skip')||'0',10)||0),search=(p.get('search')||'').toLowerCase();const details=await data('metadata.json');let all=((await data('catalogs.json'))[c[2]]||[]).map(item=>enrichCatalogItem(item,details[metaKey(c[1],item.id)]||{}));all=sortCatalogMetas(all);response=json({metas:all.filter(x=>!search||x.name.toLowerCase().includes(search)).slice(skip,skip+CATALOG_PAGE_SIZE).map(m=>{const d=details[metaKey(c[1],m.id)]||{};const enriched=enrichCatalogItem(m,d);const aliasImdb=IMDB_BY_META[metaKey(c[1],m.id)];if(!enriched.imdb_id&&aliasImdb)enriched.imdb_id=aliasImdb;return {...enriched,poster:buildCatalogPosterUrl(ORIGIN,m.type,m.id,m.justAdded===true),background:ORIGIN+'/art/background/'+artId(m.type,m.id),logo:ORIGIN+'/art/logo/'+artId(m.type,m.id)}})});}}else response=json({error:'Not found'},404);
 }
 return request.method==='HEAD'?new Response(null,{status:response.status,headers:response.headers}):response;
}};
