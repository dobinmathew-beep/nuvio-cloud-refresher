import {freeStreams} from './streaming.mjs';
const ORIGIN='https://dobins-indian-catalog.quickfield138.chatgpt.site';
const RAW='https://raw.githubusercontent.com/dobinmathew-beep/nuvio-cloud-refresher/dobins-catalog/dobins-indian-catalog/data/';
const LANGS={ml:'Malayalam',ta:'Tamil',te:'Telugu',hi:'Hindi'};
function artId(type,id){return id.startsWith('tt')?id:type+'~'+id;}
function metaKey(type,id){return id.startsWith('tt')?id:type+'|'+id;}
const CORS={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Methods':'GET, HEAD, OPTIONS','Access-Control-Allow-Headers':'Content-Type'};
const catalogDefs=Object.entries(LANGS).flatMap(([code,label])=>['movie','series'].map(type=>({id:'dobins_'+code+'_'+type,type,name:label+' · Latest Home '+(type==='movie'?'Movies':'Series'),extra:[{name:'skip',isRequired:false},{name:'search',isRequired:false}]})));
const manifest={id:'com.dobin.indian.digital.catalog',version:'1.4.0',name:'Dobins Indian Catalog',description:'Eight Malayalam, Tamil, Telugu and Hindi movie and series catalogs, plus a stream endpoint for explicitly licensed public-domain and Creative Commons films. AIOMetadata companion.',logo:ORIGIN+'/icon.png',resources:[{name:'catalog',types:['movie','series']},{name:'stream',types:['movie','series'],idPrefixes:['tt','tmdb:','tvmaze:']}],types:['movie','series'],idPrefixes:['tt','tmdb:','tvmaze:'],catalogs:catalogDefs,behaviorHints:{configurable:false,configurationRequired:false}};
const snapshots=new Map(),jobs=new Map();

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
function effectiveCatalogDate(item,now=new Date()){
  const parts=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Muscat',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).reduce((o,p)=>(o[p.type]=p.value,o),{});
  const today=parts.year+'-'+parts.month+'-'+parts.day;
  if(item.type==='series'){
    const episodes=[...validDays([item.latestEpisodeReleasedAt,item.latestEpisodeReleaseDate]),
      ...latestReleasedEpisodeDays(item,today)];
    const digital=digitalDays(item);
    const releasedDigital=digital.filter(day=>day<=today);
    if(episodes.length||releasedDigital.length)return [...episodes,...releasedDigital].sort().at(-1)||'';
    if(digital.length)return digital.sort().at(-1)||'';
    return validDays([item.releaseKind==='digital'?item.releaseDate:null,item.firstAired,item.premiereDate]).sort().at(-1)||'';
  }
  const theatrical=theatricalDays(item),digital=digitalDays(item);
  if(theatrical.length||digital.length)return [...theatrical,...digital].sort().at(-1)||'';
  const physical=physicalDays(item);
  if(physical.length)return physical.sort().at(-1);
  return item.releaseKind!=='theatrical'&&item.releaseKind!=='physical'?(validDays([item.releaseDate])[0]||''):'';
}
const CATALOG_METADATA_FIELDS=['released','releaseDate','release_date','ottDate','ott','releaseKind','availability','digitalReleaseDate','ottReleaseDate','theatricalReleaseDate','theatricalReleases','originalReleaseDate','hasTheatricalRelease','physicalReleases','latestEpisodeReleasedAt','latestEpisodeReleaseDate','latestDigitalReleaseDate','firstAired','premiereDate','videos','seasons','imdb_id','imdbId','imdb','externals','externalIds','ids'];
const EVENT_DATE_FIELDS=new Set(['ottDate','digitalReleaseDate','ottReleaseDate','theatricalReleaseDate','originalReleaseDate','latestEpisodeReleasedAt','latestEpisodeReleaseDate','latestDigitalReleaseDate','firstAired','premiereDate']);
function mergeRecords(existing,incoming,keyOf,onlyNewer=false){
  const prior=Array.isArray(existing)?existing:[],next=Array.isArray(incoming)?incoming:[];
  const latestPrior=prior.map(x=>String(x?.released||x?.airdate||x?.date||'').slice(0,10)).filter(x=>DATE_RE.test(x)).sort().at(-1)||'';
  const additions=onlyNewer?next.filter(x=>String(x?.released||x?.airdate||x?.date||'').slice(0,10)>latestPrior):next;
  const values=[...prior,...additions],map=new Map();
  for(const value of values){if(!value||typeof value!=='object')continue;const key=keyOf(value);if(!map.has(key)){map.set(key,value);continue;}
    const old=map.get(key),oldDay=String(old.released||old.airdate||old.date||'').slice(0,10),newDay=String(value.released||value.airdate||value.date||'').slice(0,10);
    map.set(key,newDay>oldDay?{...old,...value}:{...value,...old});
  }
  return [...map.values()];
}
export function enrichCatalogItem(item,metadata={}){
  const out={...item};
  for(const field of CATALOG_METADATA_FIELDS){
    if(metadata[field]===undefined||metadata[field]===null)continue;
    const value=metadata[field];
    if(['availability','theatricalReleases','physicalReleases','videos'].includes(field)){
      const keyOf=field==='availability'?x=>String(x.kind||'')+'|'+String(x.date||'')+'|'+String((x.platforms||[]).join(',')):
        field==='videos'?x=>String(x.id||[x.season,x.episode,x.name].join('|')):
        x=>String(x.date||'')+'|'+String(x.country||x.region||x.territory||'');
      out[field]=mergeRecords(out[field],value,keyOf,field!=='videos');
    }else if(field==='ott'&&typeof value==='object'){
      const old=out.ott&&typeof out.ott==='object'?out.ott:{};
      out.ott={...old,...value,date:[old.date,value.date].filter(Boolean).map(x=>String(x).slice(0,10)).sort().at(-1)};
    }else if(EVENT_DATE_FIELDS.has(field)){
      const dates=[out[field],value].filter(Boolean).map(x=>String(x).slice(0,10)).filter(x=>DATE_RE.test(x)).sort();
      if(dates.length)out[field]=dates.at(-1);
    }else if(out[field]===undefined||out[field]===null||out[field]===''){
      out[field]=value;
    }
  }
  return out;
}
export function sortCatalogMetas(items,now=new Date()){
  return [...(Array.isArray(items)?items:[])].sort((a,b)=>{
    const ad=effectiveCatalogDate(a,now),bd=effectiveCatalogDate(b,now);
    if(Boolean(ad)!==Boolean(bd))return ad?-1:1;
    if(ad!==bd)return bd.localeCompare(ad);
    return String(b.name||'').localeCompare(String(a.name||''),'en',{sensitivity:'base'});
  });
}

async function upstream(url,timeout=12000){const r=await fetch(url,{signal:AbortSignal.timeout(timeout)});if(!r.ok)throw Error('Upstream '+r.status);return r;}
async function data(name){const old=snapshots.get(name);if(old&&Date.now()-old.at<60000)return old.value;if(jobs.has(name))return jobs.get(name);const task=(async()=>{try{const r=await upstream(RAW+name+'?minute='+Math.floor(Date.now()/60000));const value=await r.json();if(!value||typeof value!=='object')throw Error('Invalid catalog snapshot');snapshots.set(name,{value,at:Date.now()});return value;}catch{if(old)return old.value;return SEED[name]||{};}})();jobs.set(name,task);try{return await task;}finally{jobs.delete(name);}}
function json(value,status=200){return Response.json(value,{status,headers:{...CORS,'Cache-Control':'public, max-age=300','X-Content-Type-Options':'nosniff'}});}
async function meta(type,id){const all=await data('metadata.json');let m=all[metaKey(type,id)];if(!m||m.type!==type)return null;m={...m};
 if(type==='series'&&id.startsWith('tt')&&(!m.videos||!m.videos.length)){try{const fresh=(await(await upstream('https://v3-cinemeta.strem.io/meta/'+type+'/'+id+'.json')).json()).meta;if(fresh?.id===id&&fresh.type===type)m={...m,...fresh};}catch{}
  if(!m.videos?.length)try{const show=await(await upstream('https://api.tvmaze.com/lookup/shows?imdb='+id)).json();if(show.externals?.imdb===id){const episodes=await(await upstream('https://api.tvmaze.com/shows/'+show.id+'/episodes')).json();m.videos=episodes.filter(e=>Number.isInteger(e.season)&&Number.isInteger(e.number)).map(e=>({id:id+':'+e.season+':'+e.number,title:e.name,season:e.season,episode:e.number,...(e.airdate?{released:e.airdate+'T00:00:00.000Z'}:{}),...(e.image?.original?{thumbnail:e.image.original}:{})}));}}catch{}
 }
 const ott=m.ott;const description=(ott?(ott.kind==='physical'?'Physical release: ':'Digital release: ')+ott.date+' · '+(ott.platforms||[]).join(' · ')+'\n\n':'')+(m.description||'');
 const clean=Object.fromEntries(Object.entries(m).filter(([k])=>!k.startsWith('_')&&!['artwork','ott'].includes(k)));const posterVersion=encodeURIComponent(String(m._metadataCheckedAt||m._alternatePolicy||'1'));return {...clean,id,type,poster:ORIGIN+'/art/poster/'+artId(type,id)+'?v='+posterVersion,background:ORIGIN+'/art/background/'+artId(type,id),logo:ORIGIN+'/art/logo/'+artId(type,id),description};}
const artHosts=['image.tmdb.org','images.metahub.space','live.metahub.space','m.media-amazon.com','assets.fanart.tv','api.ratingposterdb.com','cinebuds.com','www.cinebuds.com','static.tvmaze.com'];
async function art(kind,id,request){const all=await data('metadata.json');const bits=id.split('~');const m=all[bits.length===2?metaKey(bits[0],bits[1]):id];if(!m)return new Response('Not found',{status:404,headers:CORS});const candidates=[...(m.artwork?.[kind==='poster'?'posters':kind==='logo'?'logos':'backgrounds']||[]),m[kind]].filter(Boolean);let cache;try{if(globalThis.caches)cache=await caches.open('dobins-indian-art-v1');}catch{}const version=new URL(request.url).searchParams.get('v')||'1';const key=new Request(ORIGIN+'/art/'+kind+'/'+id+'?v='+encodeURIComponent(version));const saved=await cache?.match(key);if(saved)return saved;
 let redirectFallback=null;
 for(const candidate of candidates){try{const u=new URL(candidate);if(!artHosts.includes(u.hostname))continue;if(kind==='poster'&&(!redirectFallback||u.hostname==='image.tmdb.org'))redirectFallback=u.href;const r=await upstream(u.href,10000);const mime=r.headers.get('Content-Type')||'';if(!mime.startsWith('image/'))continue;const bytes=await r.arrayBuffer();if(bytes.byteLength<500||bytes.byteLength>15000000)continue;const image=new Response(bytes,{headers:{...CORS,'Content-Type':mime,'Cache-Control':'public, max-age=86400','X-Content-Type-Options':'nosniff'}});if(cache)await cache.put(key,image.clone());return image;}catch{}}
 if(kind==='poster'&&redirectFallback)return Response.redirect(redirectFallback,302);
 if(kind==='logo'&&m._logoFallback)return new Response(Uint8Array.from(atob(m._logoFallback),c=>c.charCodeAt(0)),{headers:{...CORS,'Content-Type':'image/png','Cache-Control':'public, max-age=3600'}});
 return new Response('Artwork temporarily unavailable',{status:503,headers:{...CORS,'Retry-After':'60'}});}
export {manifest,data,meta};
export default {async fetch(request){const url=new URL(request.url);try{url.pathname=decodeURIComponent(url.pathname);}catch{}if(request.method==='OPTIONS')return new Response(null,{status:204,headers:CORS});if(!['GET','HEAD'].includes(request.method))return json({error:'Method not allowed'},405);let response;
 if(url.pathname==='/')response=new Response(PAGE,{headers:{...CORS,'Content-Type':'text/html; charset=utf-8','Cache-Control':'public, max-age=300'}});
 else if(url.pathname==='/icon.png')response=new Response(Uint8Array.from(atob(ICON),c=>c.charCodeAt(0)),{headers:{...CORS,'Content-Type':'image/png','Cache-Control':'public, max-age=86400'}});
 else if(url.pathname==='/manifest.json')response=json(manifest);
 else if(url.pathname==='/standalone/manifest.json')response=json({...manifest,id:manifest.id+'.standalone',name:manifest.name+' (Standalone)',resources:[...manifest.resources,{name:'meta',types:['movie','series'],idPrefixes:manifest.idPrefixes}]});
 else if(url.pathname.startsWith('/bootstrap/')){const name=url.pathname.slice(11);response=Object.hasOwn(SEED,name)?json(SEED[name]):json({error:'Not found'},404);}
 else if(url.pathname==='/status.json')response=json(await data('status.json'));
 else if((()=>{const x=url.pathname.match(/^\/stream\/(movie|series)\/((?:tt\d+)|(?:(?:tmdb|tvmaze):\d+))\.json$/);return !!x;})()){const x=url.pathname.match(/^\/stream\/(movie|series)\/((?:tt\d+)|(?:(?:tmdb|tvmaze):\d+))\.json$/);const item=await meta(x[1],x[2]);const streams=item?await freeStreams({type:x[1],id:x[2],metadata:item}):[];response=json({streams});}
 else {const a=url.pathname.match(/^\/art\/(poster|background|logo)\/((?:tt\d+)|(?:(?:movie|series)~(?:tmdb|tvmaze):\d+))$/),m=url.pathname.match(/^\/meta\/(movie|series)\/((?:tt\d+)|(?:(?:tmdb|tvmaze):\d+))\.json$/),c=url.pathname.match(/^\/catalog\/(movie|series)\/(dobins_(?:ml|ta|te|hi)_(?:movie|series))(?:\/(.*))?\.json$/);
  if(a)response=await art(a[1],a[2],request);else if(m)response=json({meta:await meta(m[1],m[2])});else if(c){const def=catalogDefs.find(d=>d.id===c[2]&&d.type===c[1]);if(!def)response=json({metas:[]});else {let p;try{p=new URLSearchParams(c[3]?decodeURIComponent(c[3]):url.search);}catch{p=new URLSearchParams();}const skip=Math.max(0,parseInt(p.get('skip')||'0',10)||0),search=(p.get('search')||'').toLowerCase();const details=await data('metadata.json');const source=(await data('catalogs.json'))[c[2]]||[];const all=sortCatalogMetas(source.map(item=>enrichCatalogItem(item,details[metaKey(c[1],item.id)]||{})));response=json({metas:all.filter(x=>!search||String(x.name||'').toLowerCase().includes(search)).slice(skip,skip+50).map(m=>({...m,poster:ORIGIN+'/art/poster/'+artId(m.type,m.id)+'?v='+encodeURIComponent(String(m.posterVersion||'1')),background:ORIGIN+'/art/background/'+artId(m.type,m.id),logo:ORIGIN+'/art/logo/'+artId(m.type,m.id)}))});}}else response=json({error:'Not found'},404);
 }
 return request.method==='HEAD'?new Response(null,{status:response.status,headers:response.headers}):response;
}};
