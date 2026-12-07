import test from 'node:test';import assert from 'node:assert/strict';import worker from '../lib/core.mjs';import {buildManifest,replaceOrigin,buildConfiguredPosterUrl,buildSharedRendererUrl} from '../api/service.mjs';import {enrichCatalogItem,mergeEpisodeMetadata,sortCatalogMetas,effectiveCatalogDate,moviePhase} from '../lib/core.mjs';import {buildCatalogPosterUrl,buildJustAddedRendererUrl} from '../lib/core.mjs';

test('only Just Added-eligible catalog entries receive a badge poster request',()=>{
 assert.equal(buildCatalogPosterUrl('https://addon.example','movie','tt1234567',true),'https://addon.example/art/poster/tt1234567?badge=just-added&v=8');
 assert.equal(buildCatalogPosterUrl('https://addon.example','movie','tt1234567',false),'https://addon.example/art/poster/tt1234567?v=8');
 assert.equal(buildCatalogPosterUrl('https://addon.example','movie','tmdb:1819380',true),'https://addon.example/art/poster/movie~tmdb:1819380?badge=just-added&v=8');
});
test('Just Added renderer URL supports IMDb and TMDB movie/series IDs',()=>{
 assert.equal(buildJustAddedRendererUrl('movie','tt1234567'),'https://great-indian-upcoming-posters.onrender.com/poster/tt1234567.jpg?badge=just-added&v=8');
 assert.equal(buildJustAddedRendererUrl('movie','tmdb:1819380'),'https://great-indian-upcoming-posters.onrender.com/poster/tmdb/1819380.jpg?badge=just-added&type=movie&v=8');
 assert.equal(buildJustAddedRendererUrl('series','tmdb:1819380'),'https://great-indian-upcoming-posters.onrender.com/poster/tmdb/1819380.jpg?badge=just-added&type=tv&v=8');
 assert.equal(buildJustAddedRendererUrl('movie','tvmaze:123'),null);
});
test('shared renderer URL supports IMDb and TMDB movies and series',()=>{
 assert.equal(buildSharedRendererUrl('movie','tt1234567'),'https://great-indian-upcoming-posters.onrender.com/poster/tt1234567.jpg?v=8');
 assert.equal(buildSharedRendererUrl('movie','tt1234567',true),'https://great-indian-upcoming-posters.onrender.com/poster/tt1234567.jpg?badge=just-added&v=8');
 assert.equal(buildSharedRendererUrl('movie','tmdb:1819380'),'https://great-indian-upcoming-posters.onrender.com/poster/tmdb/1819380.jpg?type=movie&v=8');
 assert.equal(buildSharedRendererUrl('series','tmdb:1819380',true),'https://great-indian-upcoming-posters.onrender.com/poster/tmdb/1819380.jpg?badge=just-added&type=tv&v=8');
 assert.equal(buildSharedRendererUrl('series','tvmaze:123'),'https://great-indian-upcoming-posters.onrender.com/poster/tvmaze/123.jpg?type=tv&v=8');
});

test('configured poster templates preserve Just Added eligibility instead of overriding it',()=>{
 const template='https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM';
 const base='/install/01/bttr/token';
 assert.equal(buildConfiguredPosterUrl({id:'tt1234567',type:'movie',justAdded:true},'https://addon.example',base,template),'https://addon.example/install/01/bttr/token/poster/movie/tt1234567.jpg?badge=just-added&v=8');
 assert.equal(buildConfiguredPosterUrl({id:'tt1234567',type:'movie',justAdded:false},'https://addon.example',base,template),'https://addon.example/install/01/bttr/token/poster/movie/tt1234567.jpg?v=8');
 assert.equal(buildConfiguredPosterUrl({id:'tmdb:1819380',type:'movie',justAdded:true},'https://addon.example',base,template),'https://addon.example/install/01/bttr/token/poster/movie/tmdb:1819380.jpg?badge=just-added&v=8');
});
test('configured poster route forwards Just Added requests through the shared core renderer',async()=>{
 const oldWorkerFetch=worker.fetch,oldOrigin=process.env.PUBLIC_ORIGIN;
 process.env.PUBLIC_ORIGIN='https://addon.example';
 let requested='';
 worker.fetch=async request=>{
  requested=String(request.url);
  return new Response(new Uint8Array(512).fill(7),{status:200,headers:{'content-type':'image/jpeg','x-poster-date-status':'just-added-overlay','x-poster-just-added':'true','x-poster-badge':'Just Added','x-poster-source':'BetterPosters','cache-control':'public,max-age=300'}});
 };
 try{
  const token=encodePosterConfig('https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM');
  const route='/install/01/bttr/'+token+'/poster/movie/tt1234567.jpg?badge=just-added&v=5';
  const req={url:route,method:'GET',headers:{host:'addon.example'},query:{path:route.split('?')[0]}};
  const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=body}};
  await handler(req,res);
  assert.equal(res.statusCode,200);
  assert.equal(requested,'https://addon.example/art/poster/tt1234567?badge=just-added&v=8');
  assert.equal(res.headers['X-Poster-Badge'],'Just Added');
 }finally{
  worker.fetch=oldWorkerFetch;
  if(oldOrigin===undefined)delete process.env.PUBLIC_ORIGIN;else process.env.PUBLIC_ORIGIN=oldOrigin;
 }
});

test('TVmaze-only configured poster IDs use the shared renderer without a separate IMDb lookup',async()=>{
 const oldWorkerFetch=worker.fetch,oldOrigin=process.env.PUBLIC_ORIGIN;
 process.env.PUBLIC_ORIGIN='https://addon.example';
 let requested='';
 worker.fetch=async request=>{
  requested=String(request.url);
  return new Response(new Uint8Array(512).fill(7),{status:200,headers:{'content-type':'image/jpeg','x-poster-date-status':'upcoming-date-overlay','x-poster-date':'2026-12-20','x-poster-date-type':'episode','x-poster-source':'BetterPosters','x-poster-just-added':'false','cache-control':'public,max-age=300'}});
 };
 try{
  const token=encodePosterConfig('https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM');
  const route='/install/01/bttr/'+token+'/poster/series/tvmaze:123.jpg?v=8';
  const req={url:route,method:'GET',headers:{host:'addon.example'}};
  const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=body}};
  await handler(req,res);
  assert.equal(res.statusCode,200);
  assert.equal(requested,'https://addon.example/art/poster/series~tvmaze:123?v=8');
  assert.equal(res.headers['X-Poster-Date-Status'],'upcoming-date-overlay');
 }finally{
  worker.fetch=oldWorkerFetch;
  if(oldOrigin===undefined)delete process.env.PUBLIC_ORIGIN;else process.env.PUBLIC_ORIGIN=oldOrigin;
 }
});

test('configured poster proxy delegates once to the shared core renderer and preserves badge flags',async()=>{
 const oldWorkerFetch=worker.fetch,oldOrigin=process.env.PUBLIC_ORIGIN;
 process.env.PUBLIC_ORIGIN='https://addon.example';
 let requested='';
 worker.fetch=async request=>{
  requested=String(request.url);
  return new Response(new Uint8Array(512).fill(7),{status:200,headers:{'content-type':'image/jpeg','x-poster-date-status':'just-added-overlay','x-poster-just-added':'true','x-poster-badge':'Just Added','x-poster-source':'BetterPosters','cache-control':'public,max-age=300'}});
 };
 try{
  const token=encodePosterConfig('https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM');
  const route='/install/ff/bttr/'+token+'/poster/movie/tt45692999.jpg?badge=just-added&v=5';
  const req={url:'/api/service?path='+encodeURIComponent(route),method:'GET',headers:{host:'addon.example'},query:{path:route}};
  const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=body}};
  await handler(req,res);
  assert.equal(res.statusCode,200);
  assert.equal(requested,'https://addon.example/art/poster/tt45692999?badge=just-added&v=8');
  assert.equal(res.headers['X-Poster-Badge'],'Just Added');
  assert.equal(res.headers['Cache-Control'],'public,max-age=300');
 }finally{
  worker.fetch=oldWorkerFetch;
  if(oldOrigin===undefined)delete process.env.PUBLIC_ORIGIN;else process.env.PUBLIC_ORIGIN=oldOrigin;
 }
});

test('all 255 catalog selections contain exactly the requested language/type bits',()=>{for(let mask=1;mask<256;mask++){const m=buildManifest('https://greta.example',mask);assert.equal(m.catalogs.length,mask.toString(2).replace(/0/g,'').length);for(const c of m.catalogs){assert.equal(c.pageSize,50);assert(c.extra.some(x=>x.name==='skip'));const i=['ml','ta','te','hi'].indexOf(c.id.split('_')[1])*2+(c.type==='series'?1:0);assert(mask&(1<<i))}assert(m.resources.every(r=>r.name==='catalog'));assert.equal(m.name,'The Great Indian Addon');assert.equal(m.version,'2.3.3');assert(!JSON.stringify(m).includes('chatgpt'))}assert.equal(buildManifest('https://greta.example',0),null)});


test('catalog endpoints expose 50-item pages and continue with skip pagination',async()=>{
 const originalFetch=globalThis.fetch;globalThis.fetch=async()=>{throw Error('offline fixture')};
 try{
  async function request(route){const req={url:route,method:'GET',headers:{host:'addon.example'},query:{path:route}};const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=JSON.parse(body)}};await handler(req,res);return res}
  const first=await request('/catalog/movie/dobins_ml_movie.json');
  const second=await request('/catalog/movie/dobins_ml_movie/skip=50.json');
  assert.equal(first.body.metas.length,50);
  assert(second.body.metas.length>0);
  const firstIds=new Set(first.body.metas.map(x=>x.id));
  assert(second.body.metas.every(x=>!firstIds.has(x.id)));
 }finally{globalThis.fetch=originalFetch}
});

test('origins are rewritten throughout nested artwork and metadata',()=>{const x=replaceOrigin({a:['https://dobins-indian-catalog.quickfield138.chatgpt.site/art/poster/tt1']},'https://greta.example');assert.equal(x.a[0],'https://greta.example/art/poster/tt1')});
import handler from '../api/service.mjs';import {readFileSync} from 'node:fs';

test('catalog enrichment preserves authoritative source release dates and availability',()=>{
 const source={id:'tt32729408',type:'movie',name:'Pantham',releaseDate:'2026-11-27',ottDate:'2026-11-27',releaseKind:'digital',availability:[{kind:'digital',date:'2026-11-27'}],videos:[]};
 const metadata={releaseDate:'2018-07-05',ottDate:'2018-07-05',releaseKind:'theatrical',availability:[{kind:'theatrical',date:'2018-07-05'}],videos:[{id:'trailer'}],imdb_id:'tt32729408'};
 const enriched=enrichCatalogItem(source,metadata);
 assert.equal(enriched.releaseDate,'2026-11-27');
 assert.equal(enriched.ottDate,'2026-11-27');
 assert.equal(enriched.releaseKind,'digital');
 assert.deepEqual(enriched.availability,source.availability);
 assert.deepEqual(enriched.videos,[{id:'trailer'}]);
 assert.equal(enriched.imdb_id,'tt32729408');
 const missing=enrichCatalogItem({id:'tt2',type:'series',releaseDate:null,videos:[]},{releaseDate:'2025-10-10',videos:[{id:'episode'}]});
 assert.equal(missing.releaseDate,'2025-10-10');
 assert.deepEqual(missing.videos,[{id:'episode'}]);
});

test('episode enrichment cannot overwrite verified series identity or title metadata',()=>{
 const verified={id:'tt28036189',type:'series',name:'Kurukshetra: The Great War of Mahabharata',poster:'https://image.tmdb.org/p/verified.jpg',description:'Verified series synopsis',releaseInfo:'2025',genres:['Drama']};
 const wrongProvider={id:'tt28036189',type:'series',name:'Unrelated provider title',poster:'https://image.tmdb.org/p/wrong.jpg',description:'Wrong synopsis',releaseInfo:'2010',genres:['Comedy'],videos:[{id:'tt28036189:1:1'}],seasons:[{number:1}]};
 const merged=mergeEpisodeMetadata(verified,wrongProvider);
 assert.equal(merged.name,verified.name);
 assert.equal(merged.poster,verified.poster);
 assert.equal(merged.description,verified.description);
 assert.equal(merged.releaseInfo,verified.releaseInfo);
 assert.deepEqual(merged.genres,verified.genres);
 assert.deepEqual(merged.videos,wrongProvider.videos);
 assert.deepEqual(merged.seasons,wrongProvider.seasons);
 assert.equal(mergeEpisodeMetadata(verified,{...wrongProvider,id:'tt0000000'}),verified);
});

test('public series catalogs preserve canonical release-date order across all pages',async()=>{
 const originalFetch=globalThis.fetch;
 globalThis.fetch=async()=>{throw Error('offline fixture')};
 try{
  const source=JSON.parse(readFileSync(new URL('../seed/catalogs.json',import.meta.url),'utf8'));
  for(const code of ['ml','ta','te','hi']){
   const rows=source['dobins_'+code+'_series'];
   assert(Array.isArray(rows)&&rows.length>0,code+' series seed is missing');
   const metadata=JSON.parse(readFileSync(new URL('../seed/metadata.json',import.meta.url),'utf8'));
   const sortedRows=sortCatalogMetas(rows.map(item=>enrichCatalogItem(item,metadata[item.id.startsWith('tt')?item.id:'series|'+item.id]||{})));
   const expected=sortedRows.map(x=>x.id);
   const dates=sortedRows.map(x=>effectiveCatalogDate(x));
   assert.deepEqual(dates,[...dates].sort().reverse(),code+' served series are not newest-to-oldest');
   const actual=[];
   for(let skip=0;skip<expected.length;skip+=50){
    const route='/catalog/series/dobins_'+code+'_series'+(skip?'/skip='+skip:'')+'.json';
    const response=await worker.fetch(new Request('https://addon.example'+route));
    assert.equal(response.status,200);
    const payload=await response.json();
    assert(Array.isArray(payload.metas),code+' returned no metas array');
    actual.push(...payload.metas.map(x=>x.id));
    if(payload.metas.length<50)break;
   }
   assert.deepEqual(actual,expected,code+' public series order differs from canonical snapshot');
  }
 }finally{globalThis.fetch=originalFetch}
});

test('personalised and standalone install bases serve catalogs, extras and selected languages',async()=>{const originalFetch=globalThis.fetch;globalThis.fetch=async()=>{throw Error('offline fixture')};try{async function request(route){const req={url:route,method:'GET',headers:{host:'addon.example'},query:{path:route.split('?')[0]}};const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=JSON.parse(body)}};await handler(req,res);return res}const root=await request('/catalog/movie/dobins_ml_movie.json');assert(root.body.metas.length>1);const selected=await request('/install/01/catalog/movie/dobins_ml_movie.json');assert.equal(selected.statusCode,200);assert.deepEqual(selected.body,root.body);const paged=await request('/install/01/catalog/movie/dobins_ml_movie/skip=1.json');assert.equal(paged.body.metas[0].id,root.body.metas[1].id);const query=await request('/install/01/catalog/movie/dobins_ml_movie.json?skip=1');assert.equal(query.body.metas[0].id,root.body.metas[1].id);const searched=await request('/install/01/catalog/movie/dobins_ml_movie/search='+encodeURIComponent(root.body.metas[0].name)+'.json');assert.equal(searched.body.metas[0].id,root.body.metas[0].id);assert.deepEqual((await request('/install/01/catalog/series/dobins_ml_series.json')).body,{metas:[]});assert.equal((await request('/install/00/catalog/movie/dobins_ml_movie.json')).statusCode,400);assert.deepEqual((await request('/standalone/catalog/movie/dobins_ml_movie.json')).body,root.body);const config=JSON.parse(readFileSync(new URL('../vercel.json',import.meta.url)));for(const source of ['/install/:mask/:rest*','/standalone/:rest*'])assert(config.rewrites.some(r=>r.source===source));}finally{globalThis.fetch=originalFetch}});
import {normalizePosterTemplate,encodePosterConfig,decodePosterConfig,ratedPoster} from '../public/poster-config.js';
test('poster URL settings preserve provider options and substitute only matching IMDb titles',()=>{const t=normalizePosterTemplate('https://posters.example/key/poster/tt0133093.jpg?ratings=imdb,rt');assert.equal(t,'https://posters.example/key/poster/{imdbId}.jpg?ratings=imdb,rt');assert.equal(decodePosterConfig(encodePosterConfig(t)),t);assert.equal(ratedPoster(t,'tt34792531','fallback'), 'https://posters.example/key/poster/tt34792531.jpg?ratings=imdb,rt');assert.equal(ratedPoster(t,'tmdb:123','fallback'),'fallback');assert.equal(encodePosterConfig(''),'');for(const invalid of ['http://posters.example/{id}','https://localhost/{id}','https://user:pass@posters.example/{id}','https://posters.example/no-id','https://posters.example/{unknown}'])assert.throws(()=>normalizePosterTemplate(invalid));});
test('configured installation serves rated posters through catalog pagination and keeps selection',async()=>{const oldFetch=globalThis.fetch,oldOrigin=process.env.PUBLIC_ORIGIN;process.env.PUBLIC_ORIGIN='https://addon.example';globalThis.fetch=async()=>{throw Error('offline fixture')};try{const token=encodePosterConfig('https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM');async function request(tail){const req={url:'/install/01/bttr/'+token+tail,method:'GET',headers:{host:'addon.example'}};const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=JSON.parse(body)}};await handler(req,res);return res}const manifest=await request('/manifest.json');assert.equal(manifest.statusCode,200);assert.equal(manifest.body.catalogs.length,1);assert(manifest.body.configurationURL.includes('#bttr='+token));const page=await request('/catalog/movie/dobins_ml_movie/skip=1.json');assert.equal(page.statusCode,200);assert(page.body.metas.length>0);for(const m of page.body.metas){
 const imdb=[m.id,m.imdb_id,m.imdbId,m.imdb,m.externals?.imdb,m.externalIds?.imdb,m.ids?.imdb].find(v=>typeof v==='string'&&v.startsWith('tt')&&v.slice(2).length>0&&[...v.slice(2)].every(ch=>ch>='0'&&ch<='9'));
 const local='https://addon.example/install/01/bttr/'+token+'/poster/'+m.type+'/'+(imdb||m.id)+'.jpg';
 if(m.justAdded===true)assert.equal(m.poster,local+'?badge=just-added&v=8');
 else assert.equal(m.poster,local+'?v=8');
}assert.equal(page.headers['Cache-Control'],'private,no-store');assert.deepEqual((await request('/catalog/series/dobins_ml_series.json')).body,{metas:[]});}finally{globalThis.fetch=oldFetch;if(oldOrigin===undefined)delete process.env.PUBLIC_ORIGIN;else process.env.PUBLIC_ORIGIN=oldOrigin}});

test('accepts exact BetterPosters IMDb underscore placeholder and encoded copies',()=>{const exact='https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM';assert.equal(normalizePosterTemplate(exact),exact);assert.equal(normalizePosterTemplate(exact.replace('{imdb_id}','%7Bimdb_id%7D')),exact);assert.equal(decodePosterConfig(encodePosterConfig(exact)),exact);assert.equal(ratedPoster(exact,'tt0133093','fallback'),'https://btttr.cc/poster/imdb/poster-default/tt0133093.jpg?rs=IM');});


test('configured poster route sends normal titles through the shared core renderer and preserves date headers',async()=>{
 const oldWorkerFetch=worker.fetch,oldOrigin=process.env.PUBLIC_ORIGIN;
 process.env.PUBLIC_ORIGIN='https://addon.example';
 let requested='';
 worker.fetch=async request=>{
  requested=String(request.url);
  return new Response(new Uint8Array(512).fill(7),{status:200,headers:{'content-type':'image/webp','content-length':'512','x-poster-date-status':'upcoming-date-overlay','x-poster-date':'2026-12-20','x-poster-date-type':'premiere','x-poster-source':'BetterPosters','x-poster-just-added':'false','cache-control':'public,max-age=300'}});
 };
 try{
  const token=encodePosterConfig('https://btttr.cc/poster/imdb/poster-default/{imdb_id}.jpg?rs=IM');
  const route='/install/01/bttr/'+token+'/poster/movie/tt1234567.jpg?v=8';
  const req={url:route,method:'GET',headers:{host:'addon.example'}};
  const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=body}};
  await handler(req,res);
  assert.equal(res.statusCode,200);
  assert.equal(requested,'https://addon.example/art/poster/tt1234567?v=8');
  assert.equal(res.headers['Content-Type'],'image/webp');
  assert.equal(res.headers['X-Poster-Source'],'BetterPosters');
  assert.equal(res.headers['X-Poster-Date-Status'],'upcoming-date-overlay');
  assert.equal(res.headers['X-Poster-Date'],'2026-12-20');
  assert.equal(res.body.length,512);
 }finally{
  worker.fetch=oldWorkerFetch;
  if(oldOrigin===undefined)delete process.env.PUBLIC_ORIGIN;else process.env.PUBLIC_ORIGIN=oldOrigin;
 }
});

test('public data-health route exposes GitHub snapshot provenance and catalog counts',async()=>{
 const oldFetch=globalThis.fetch;globalThis.fetch=async()=>{throw Error('offline fixture')};
 try{const req={url:'/data-health.json',method:'GET',headers:{host:'addon.example'},query:{path:'/data-health.json'}};const res={headers:{},setHeader(k,v){this.headers[k]=v;this.headers[k.replace(/(^|-)([a-z])/g,(_,p,ch)=>p+ch.toUpperCase())]=v},end(body){this.body=JSON.parse(body)}};await handler(req,res);assert.equal(res.statusCode,200);assert(res.body.snapshots['catalogs.json']);assert(res.body.snapshots['status.json']);assert(res.body.snapshots['metadata.json']);assert.equal(typeof res.body.catalogCounts.dobins_ml_movie,'number');assert(Array.isArray(res.body.catalogIdSets.dobins_ml_movie));assert.equal(typeof res.body.metadataRecords,'number');}
 finally{globalThis.fetch=oldFetch}
});



test('a later theatrical event or a later OTT event moves a movie to the front',()=>{
 const now=new Date('2026-12-04T12:00:00+04:00');
 const rows=[
  {type:'movie',name:'Older theatrical',theatricalReleaseDate:'2026-11-20'},
  {type:'movie',name:'New theatrical',theatricalReleases:[{date:'2026-12-05'}]},
  {type:'movie',name:'Later OTT',theatricalReleaseDate:'2026-11-01',ottDate:'2026-12-10'},
  {type:'movie',name:'OTT after new theatrical',theatricalReleaseDate:'2026-12-05',ottDate:'2026-12-15'}
 ];
 assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),[
  'OTT after new theatrical','Later OTT','New theatrical','Older theatrical'
 ]);
});
test('live sorter merges metadata release dates before ordering all catalog entries',()=>{
 const rows=[
  enrichCatalogItem({id:'tt1000001',type:'movie',name:'Old theatre',theatricalReleaseDate:'2026-11-20'},
   {ottDate:'2026-11-20'}),
  enrichCatalogItem({id:'tt1000002',type:'movie',name:'New OTT',theatricalReleaseDate:'2026-11-01',
   availability:[{kind:'theatrical',date:'2026-11-01'}]},
   {availability:[{kind:'digital',date:'2026-12-10'}]})
 ];
 assert.deepEqual(sortCatalogMetas(rows,new Date('2026-12-04T12:00:00+04:00')).map(x=>x.name),['New OTT','Old theatre']);
});
test('series sorting uses the latest released episode date from merged episode metadata',()=>{
 const older={...enrichCatalogItem({id:'tt2000001',type:'series',name:'Older series',ottDate:'2026-12-01'},
  {videos:[{id:'s1e1',released:'2026-12-01T00:00:00Z'}]})};
 const fresh={...enrichCatalogItem({id:'tt2000002',type:'series',name:'New episode series',ottDate:'2026-09-01',
  videos:[{id:'s1e1',released:'2026-09-01T00:00:00Z'}]},
  {videos:[{id:'s2e1',released:'2026-12-03T20:00:00Z'}]})};
 assert.deepEqual(sortCatalogMetas([older,fresh],new Date('2026-12-04T12:00:00+04:00')).map(x=>x.name),
  ['New episode series','Older series']);
});

test('series sort by the latest released episode, not a future episode schedule',()=>{
 const now=new Date('2026-12-07T12:00:00+04:00');
 const scheduled={type:'series',name:'Future schedule',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
  nextEpisodeReleaseAt:'2026-12-12T21:30:00+00:00',availability:[{kind:'digital',date:'2026-12-12'}]};
 const fresh={type:'series',name:'Newly released episode',latestEpisodeReleasedAt:'2026-12-06T21:30:00+00:00',
  nextEpisodeReleaseAt:'2026-12-13T21:30:00+00:00',availability:[{kind:'digital',date:'2026-12-13'}]};
 assert.deepEqual(sortCatalogMetas([scheduled,fresh],now).map(x=>x.name),
  ['Newly released episode','Future schedule']);
});

test('a later already-released digital date can move a series ahead of its last episode date',()=>{
 const now=new Date('2026-12-07T12:00:00+04:00');
 const older={type:'series',name:'Last episode older',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
  availability:[{kind:'digital',date:'2026-12-06'}]};
 const newer={type:'series',name:'Older episode',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
  availability:[{kind:'digital',date:'2026-09-06'}]};
 assert.deepEqual(sortCatalogMetas([older,newer],now).map(x=>x.name),
  ['Last episode older','Older episode']);
});

test('production API movie sorting follows the newest theatrical or digital release event',()=>{
 const now=new Date('2026-12-04T12:00:00+04:00');
 const rows=[
  {type:'movie',name:'Released OTT',availability:[{kind:'digital',date:'2026-12-03'}]},
  {type:'movie',name:'Upcoming OTT',availability:[{kind:'digital',date:'2026-12-10'}]},
  {type:'movie',name:'Theatrical',availability:[{kind:'theatrical',date:'2026-11-20'}]},
  {type:'movie',name:'Theatrical with later OTT',availability:[{kind:'theatrical',date:'2026-11-25'},{kind:'digital',date:'2026-12-15'}]},
 ];
 assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),[
  'Theatrical with later OTT','Upcoming OTT','Released OTT','Theatrical'
 ]);
});
test('production API movie sorting compares theatrical and digital dates without phase priority',()=>{
 const now=new Date('2026-12-04T12:00:00+04:00');
 const rows=[
  {type:'movie',name:'Digital later',availability:[{kind:'theatrical',date:'2026-11-20'},{kind:'digital',date:'2026-12-10'}]},
  {type:'movie',name:'Theatrical later',availability:[{kind:'theatrical',date:'2026-12-12'},{kind:'digital',date:'2026-11-20'}]},
 ];
 assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['Theatrical later','Digital later']);
});
test('production API series sorting uses the latest verified digital or episode date',()=>{
 const now=new Date('2026-12-04T12:00:00+04:00');
 const rows=[
  {type:'series',name:'Older',releaseDate:'2026-12-01',availability:[{kind:'digital',date:'2026-12-01'}]},
  {type:'series',name:'New episode',releaseDate:'2026-09-01',latestEpisodeReleasedAt:'2026-12-03T20:00:00Z',availability:[{kind:'digital',date:'2026-09-01'}]},
 ];
 assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['New episode','Older']);
});
test('production API sorts the complete catalog before pagination',()=>{
 const now=new Date('2026-12-04T12:00:00+04:00');
 const rows=Array.from({length:60},(_,i)=>({type:'series',name:'Series '+i,availability:[{kind:'digital',date:'2026-01-01'}]}));
 rows[59].availability=[{kind:'digital',date:'2026-12-01'}];
 const ordered=sortCatalogMetas(rows,now);
 assert.equal(ordered.slice(0,50)[0].name,'Series 59');
 assert.equal(ordered.slice(50).length,10);
});


test('public movie catalogs serve newest release events first across all pages',async()=>{
 const originalFetch=globalThis.fetch;
 globalThis.fetch=async()=>{throw Error('offline fixture')};
 try{
  const source=JSON.parse(readFileSync(new URL('../seed/catalogs.json',import.meta.url),'utf8'));
  for(const code of ['ml','ta','te','hi']){
   const rows=source['dobins_'+code+'_movie'];
   assert(Array.isArray(rows)&&rows.length>0,code+' movie seed is missing');
   const metadata=JSON.parse(readFileSync(new URL('../seed/metadata.json',import.meta.url),'utf8'));
   const enriched=rows.map(item=>enrichCatalogItem(item,metadata[item.id.startsWith('tt')?item.id:'movie|'+item.id]||{}));
   const sortedRows=sortCatalogMetas(enriched,new Date('2026-12-04T12:00:00+04:00'));
   const expected=sortedRows.map(x=>x.id);
   const dates=sortedRows.map(x=>effectiveCatalogDate(x,new Date('2026-12-04T12:00:00+04:00')));
   assert.deepEqual(dates,[...dates].sort().reverse(),code+' movie release events are not newest-to-oldest');
   const actual=[];
   for(let skip=0;skip<expected.length;skip+=50){
    const route='/catalog/movie/dobins_'+code+'_movie'+(skip?'/skip='+skip:'')+'.json';
    const response=await worker.fetch(new Request('https://addon.example'+route));
    assert.equal(response.status,200);
    const payload=await response.json();
    assert(Array.isArray(payload.metas),code+' returned no movie metas array');
    actual.push(...payload.metas.map(x=>x.id));
    if(payload.metas.length<50)break;
   }
   assert.deepEqual(actual,expected,code+' public movie order differs from sorted fallback snapshot');
  }
 }finally{globalThis.fetch=originalFetch}
});
