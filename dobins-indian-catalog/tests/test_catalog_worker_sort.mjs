import test from 'node:test';
import assert from 'node:assert/strict';
import {sortCatalogMetas} from '../site/worker/server.mjs';

const now=new Date('2026-12-04T12:00:00+04:00');

test('movies are grouped theatrical, upcoming OTT-only, then released OTT-only',()=>{
  const rows=[
    {type:'movie',name:'Released OTT',availability:[{kind:'digital',date:'2026-12-03'}]},
    {type:'movie',name:'Upcoming OTT',availability:[{kind:'digital',date:'2026-12-10'}]},
    {type:'movie',name:'Theatrical',availability:[{kind:'theatrical',date:'2026-11-20'}]},
    {type:'movie',name:'Theatrical with later OTT',availability:[{kind:'theatrical',date:'2026-11-25'},{kind:'digital',date:'2026-12-15'}]},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),[
    'Theatrical with later OTT','Theatrical','Upcoming OTT','Released OTT'
  ]);
});

test('the later of theatrical and digital dates controls a theatrical movie position',()=>{
  const rows=[
    {type:'movie',name:'Digital later',availability:[{kind:'theatrical',date:'2026-11-20'},{kind:'digital',date:'2026-12-10'}]},
    {type:'movie',name:'Theatrical later',availability:[{kind:'theatrical',date:'2026-12-12'},{kind:'digital',date:'2026-11-20'}]},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['Theatrical later','Digital later']);
});

test('series use latest released digital or episode date, newest first',()=>{
  const rows=[
    {type:'series',name:'Older',releaseDate:'2026-12-01',availability:[{kind:'digital',date:'2026-12-01'}]},
    {type:'series',name:'New episode',releaseDate:'2026-09-01',latestEpisodeReleasedAt:'2026-12-03T20:00:00Z',availability:[{kind:'digital',date:'2026-09-01'}]},
  ];
  assert.deepEqual(sortCatalogMetas(rows,now).map(x=>x.name),['New episode','Older']);
});

test('normalization is applied before pagination by returning the entire sorted list',()=>{
  const rows=Array.from({length:60},(_,i)=>({type:'series',name:'Series '+i,availability:[{kind:'digital',date:'2026-01-01'}]}));
  rows[59].availability=[{kind:'digital',date:'2026-12-01'}];
  assert.equal(sortCatalogMetas(rows,now)[0].name,'Series 59');
});

// Serving-layer regressions run on pull requests as well as catalog refreshes.
