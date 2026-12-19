import test from 'node:test';
import assert from 'node:assert/strict';
import {sortCatalogMetas,enrichCatalogItem} from '../site/worker/server.mjs';

const now=new Date('2026-12-04T12:00:00+04:00');

test('movies sort by newest verified release event without theatrical priority buckets',()=>{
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

test('a new theatrical date moves a movie forward, and a later OTT date moves it forward again',()=>{
  const rows=[
    {type:'movie',name:'Old theatre',theatricalReleaseDate:'2026-11-20'},
    {type:'movie',name:'New theatre',theatricalReleases:[{date:'2026-12-05'}]},
    {type:'movie',name:'Later OTT',theatricalReleaseDate:'2026-11-01',ottDate:'2026-12-10'},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['Later OTT','New theatre','Old theatre']);
  rows[0].ottDate='2026-12-16';
  rows[0].availability=[{kind:'theatrical',date:'2026-11-20'},{kind:'digital',date:'2026-12-16'}];
  assert.equal(sortCatalogMetas(rows,now)[0].name,'Old theatre');
});

test('the latest theatrical event, not the earliest one, determines movie order',()=>{
  const rows=[
    {type:'movie',name:'Re-release',theatricalReleases:[{date:'2020-01-01'},{date:'2026-12-12'}]},
    {type:'movie',name:'Older OTT',ottDate:'2026-12-10'},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['Re-release','Older OTT']);
});

test('series use latest released digital or episode date, newest first',()=>{
  const rows=[
    {type:'series',name:'Older',releaseDate:'2026-12-01',availability:[{kind:'digital',date:'2026-12-01'}]},
    {type:'series',name:'New episode',releaseDate:'2026-09-01',latestEpisodeReleasedAt:'2026-12-03T20:00:00Z',availability:[{kind:'digital',date:'2026-09-01'}]},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['New episode','Older']);
});

test('Worker merges fresh OTT and episode metadata before sorting',()=>{
  const movie=enrichCatalogItem(
    {type:'movie',name:'Movie',availability:[{kind:'theatrical',date:'2026-11-20'}]},
    {availability:[{kind:'digital',date:'2026-12-10'}],ottDate:'2026-12-10'}
  );
  const series=enrichCatalogItem(
    {type:'series',name:'Series',latestEpisodeReleasedAt:'2026-11-27'},
    {videos:[{id:'s2e1',season:2,episode:1,released:'2026-12-03T20:00:00Z'}]}
  );
  assert.equal(sortCatalogMetas([movie,{type:'movie',name:'Other',availability:[{kind:'digital',date:'2026-12-05'}]}],now)[0].name,'Movie');
  assert.equal(sortCatalogMetas([series,{type:'series',name:'Other series',latestEpisodeReleasedAt:'2026-12-01'}],now)[0].name,'Series');
});

test('series order follows the latest released episode rather than future schedules',()=>{
  const scheduled={type:'series',name:'Future schedule',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
    nextEpisodeReleaseAt:'2026-12-12T21:30:00+00:00',availability:[{kind:'digital',date:'2026-12-12'}]};
  const fresh={type:'series',name:'New episode',latestEpisodeReleasedAt:'2026-12-06T21:30:00+00:00',
    nextEpisodeReleaseAt:'2026-12-13T21:30:00+00:00',availability:[{kind:'digital',date:'2026-12-13'}]};
  assert.deepEqual(sortCatalogMetas([scheduled,fresh],now).map(x=>x.name),['New episode','Future schedule']);
});

test('a later already-released digital event can move a series forward',()=>{
  const older={type:'series',name:'Later digital',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
    availability:[{kind:'digital',date:'2026-12-06'}]};
  const newer={type:'series',name:'Episode date',latestEpisodeReleasedAt:'2026-12-05T21:30:00+00:00',
    availability:[{kind:'digital',date:'2026-09-06'}]};
  assert.deepEqual(sortCatalogMetas([newer,older],now).map(x=>x.name),['Later digital','Episode date']);
});

test('normalization is applied before pagination by returning the entire sorted list',()=>{
  const rows=Array.from({length:60},(_,i)=>({type:'series',name:'Series '+i,availability:[{kind:'digital',date:'2026-01-01'}]}));
  rows[59].availability=[{kind:'digital',date:'2026-12-01'}];
  assert.equal(sortCatalogMetas(rows,now)[0].name,'Series 59');
});

test('equal release-date ties may follow the public endpoint order',()=>{
  const rows=[
    {type:'series',name:'The Court',releaseDate:'2026-12-18',latestEpisodeReleasedAt:'2026-12-18'},
    {type:'series',name:'Bigg Boss Tamil',releaseDate:'2026-12-18',latestEpisodeReleasedAt:'2026-12-18'},
    {type:'series',name:'Older',releaseDate:'2026-12-17',latestEpisodeReleasedAt:'2026-12-17'},
  ];
  const ordered=sortCatalogMetas(rows,now);
  assert.deepEqual(ordered.map(x=>x.name).sort(),rows.map(x=>x.name).sort());
  const dates=ordered.map(x=>x.latestEpisodeReleasedAt.slice(0,10));
  assert.deepEqual(dates,[...dates].sort().reverse());
});
