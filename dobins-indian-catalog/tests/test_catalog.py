import unittest,sys,tempfile
from unittest.mock import patch
from pathlib import Path
from datetime import datetime,timedelta,date
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import update,schedule
class CatalogTests(unittest.TestCase):
 def test_muscat_boundaries(self):
  zone=ZoneInfo('Asia/Muscat')
  cases=[('2026-10-29T00:00:00','2026-10-29T00:00:00+04:00'),('2026-10-29T00:29:59','2026-10-29T00:00:00+04:00'),('2026-10-29T00:30:00','2026-10-29T00:00:00+04:00'),('2026-10-29T01:59:59','2026-10-29T00:00:00+04:00'),('2026-10-29T02:00:00','2026-10-29T02:00:00+04:00'),('2026-10-29T03:59:59','2026-10-29T02:00:00+04:00'),('2026-10-29T04:00:00','2026-10-29T04:00:00+04:00'),('2026-10-30T06:07:00','2026-10-30T06:00:00+04:00'),('2026-10-31T02:44:00','2026-10-31T02:00:00+04:00'),('2026-11-01T23:59:00','2026-11-01T22:00:00+04:00'),('2026-11-02T00:00:00','2026-11-02T00:00:00+04:00')]
  for now,expected in cases:
   instant=datetime.fromisoformat(now).replace(tzinfo=zone)
   self.assertEqual(schedule.due(instant),expected)
   self.assertEqual(update.cycle(instant),expected)
 def test_failed_or_stale_sources_are_retried_on_the_next_half_hour_check(self):
  self.assertTrue(schedule.needs_retry({'sources':[{'state':'failed'}]}))
  self.assertTrue(schedule.needs_retry({'sources':[{'state':'cached'}]}))
  self.assertTrue(schedule.needs_retry({'sources':[{'state':'partial'}]}))
  self.assertTrue(schedule.needs_retry({'errors':['updater failed']}))
  self.assertTrue(schedule.needs_retry({'sources':[]},{'state':'degraded','catalogSummary':{'countMismatches':1}}))
  self.assertFalse(schedule.needs_retry({'sources':[{'state':'live'},{'state':'no_confirmed_upcoming'},{'state':'covered_by_primary_collector'}]}, {'state':'ok','catalogSummary':{'failed':0,'countMismatches':0}}))
 def test_candidate_index_paginates_each_language_and_content_type(self):
  original_get,original_data=update.get,update.DATA
  old_pages=update.os.environ.get('CATALOG_CANDIDATE_PAGES')
  try:
   with tempfile.TemporaryDirectory() as d:
    update.DATA=Path(d)
    update.os.environ['CATALOG_CANDIDATE_PAGES']='3'
    calls=[]
    def fake_get(url):
     calls.append(url)
     cat=url.split('/catalog/')[1].split('/')[1].split('.')[0]
     page=0 if '/skip=' not in url else int(url.split('/skip=')[1].split('.')[0])//20
     base=sum(ord(ch) for ch in cat)%100000
     if page>1:return {'metas':[]}
     start=page*20
     return {'metas':[{'id':f'tt{base+i+1:07d}','name':f'{cat} title {i+1}'} for i in range(start,start+20)]}
    update.get=fake_get
    pool=update.candidate_index()
    self.assertEqual(len(pool),8*40)
    self.assertEqual(len([url for url in calls if '/skip=20' in url]),8)
    self.assertEqual(len([url for url in calls if '/skip=40' in url]),8)
  finally:
   update.get,update.DATA=original_get,original_data
   if old_pages is None:update.os.environ.pop('CATALOG_CANDIDATE_PAGES',None)
   else:update.os.environ['CATALOG_CANDIDATE_PAGES']=old_pages
 def test_source_language_assignment_is_not_overridden_by_original_language(self):
  event={'name':'Hanuman Ansh','language':'malayalam','type':'movie'}
  update.apply_verified_overrides([event])
  self.assertEqual(event['language'],'malayalam')
  self.assertNotIn('_languageMismatch',event)
  catalogs={'dobins_ml_movie':[{'id':'tt1111111','type':'movie','name':'Hanuman Ansh'}]}
  metadata={'tt1111111':{'id':'tt1111111','type':'movie','name':'Hanuman Ansh',
                         'poster':'p','description':'A complete verified metadata synopsis for this title.','releaseInfo':'2026','genres':['Drama'],'original_language':'hi'}}
  summary,errors=update.validate_malayalam_catalogs(catalogs,metadata)
  self.assertEqual(len(errors),1)
  self.assertEqual(summary['passed'],0)
  self.assertEqual(summary['failed'],1)
  self.assertEqual(summary['languageConflicts'],1)

 def test_original_language_gate_rejects_dubs_and_missing_evidence_for_all_catalogs(self):
  cases=[
   ({'language':'malayalam'},{'original_language':'ml'},True),
   ({'language':'malayalam'},{'original_language':'hi'},False),
   ({'language':'malayalam'},{'originalLanguage':'Hindi'},False),
   ({'language':'malayalam'},{},False),
   ({'language':'tamil'},{'original_language':'ta'},True),
   ({'language':'telugu'},{'original_language':'te'},True),
   ({'language':'hindi'},{'original_language':'hi'},True),
  ]
  for event,meta,expected in cases:
   self.assertEqual(update.original_language_matches(event,meta),expected,(event,meta))

 def test_original_language_conflicts_are_rejected_before_catalog_publication(self):
  catalogs={
   'dobins_ml_movie':[{'id':'tt1111111','type':'movie','name':'Hindi Original Dubbed in Malayalam'},
                      {'id':'tt2222222','type':'movie','name':'Unknown Language'}],
   'dobins_hi_movie':[{'id':'tt3333333','type':'movie','name':'Hindi Original'}]
  }
  metadata={
   'tt1111111':{'id':'tt1111111','type':'movie','name':'Hindi Original Dubbed in Malayalam','poster':'p','description':'A complete verified metadata synopsis for this title.','releaseInfo':'2026','genres':['Drama'],'original_language':'hi'},
   'tt2222222':{'id':'tt2222222','type':'movie','name':'Unknown Language','poster':'p','description':'A complete verified metadata synopsis for this title.','releaseInfo':'2026','genres':['Drama']},
   'tt3333333':{'id':'tt3333333','type':'movie','name':'Hindi Original','poster':'p','description':'A complete verified metadata synopsis for this title.','releaseInfo':'2026','genres':['Drama'],'original_language':'hi'}
  }
  summary,errors=update.validate_malayalam_catalogs(catalogs,metadata)
  self.assertEqual(summary['checked'],3)
  self.assertEqual(summary['passed'],2)
  self.assertEqual(summary['failed'],1)
  self.assertEqual(summary['missingOriginalLanguageField'],1)
  self.assertEqual(summary['languageConflicts'],1)
  self.assertEqual(len(errors),1)

 def test_verified_title_overrides_correct_type_and_imdb_identity(self):
  events=[
   {'name':'Bal Barbarik','language':'hindi','type':'movie'},
   {'name':'Mirzapur','language':'hindi','type':'movie'},
   {'name':'The Vvaan','language':'hindi','type':'movie'},
   {'name':'Koffee with Karan 9','language':'hindi','type':'series'}
  ]
  update.apply_verified_overrides(events)
  self.assertEqual(events[0]['type'],'series')
  self.assertEqual(events[1]['_verifiedImdbId'],'tt34339725')
  self.assertEqual(events[2]['_verifiedImdbId'],'tt34498564')
  self.assertEqual(events[3]['_verifiedImdbId'],'tt0445883')
 def test_match_rejects_wrong_kind_language_and_future_year(self):
  event={'name':'Example','language':'tamil','type':'movie','ottDate':'2026-10-30','year':'2026'}
  base={'name':'Example','language':'tamil','type':'movie','id':'tt1234567','releaseInfo':'2026'}
  self.assertIsNone(update.select_candidate(event,[dict(base,type='series')]))
  self.assertEqual(update.select_candidate(event,[dict(base,language='hindi')])['id'],'tt1234567')
  self.assertIsNone(update.select_candidate(event,[dict(base,releaseInfo='2027')]))
  self.assertEqual(update.select_candidate(event,[base])['id'],'tt1234567')
 def test_ambiguous_imdb_matches_are_held(self):
  e={'name':'Example','language':'tamil','type':'movie','ottDate':'2026-10-30'}
  a={'name':'Example','language':'tamil','type':'movie','releaseInfo':'2026','id':'tt1234567'}
  self.assertIsNone(update.select_candidate(e,[a,dict(a,id='tt7654321')]))
 def test_verified_future_dates_are_included_and_unverified_dates_are_excluded(self):
  original_data,original_get,original_source=update.DATA,update.get,update.dailyott
  try:
   with tempfile.TemporaryDirectory() as d:
    update.DATA=Path(d);today=update.TODAY;future=(date.fromisoformat(today)+timedelta(days=1)).isoformat()
    base={'platform':'Netflix','languages':['Tamil'],'type':'Movie','verified':True,'releaseDate':today}
    update.dailyott=lambda:[dict(base,title='Digital'),dict(base,title='Digital',releaseDate=future),dict(base,title='Future',releaseDate=future),dict(base,title='Unverified',verified=False)]
    html='<table class="ott-table--recent">'+''.join('<tr class="ott-row"><td><time datetime="'+today+'"></time></td><td><a class="ott-title">Crosscheck '+str(i)+'</a></td><td class="ott-lang">Tamil</td></tr>' for i in range(6))+'</table>'
    update.get=lambda *a,**k:html
    events,_=update.collect();names={e['name'] for e in events};self.assertIn('Digital',names);self.assertIn('Future',names);self.assertNotIn('Unverified',names);self.assertEqual(next(e for e in events if e['name']=='Digital')['ottDate'],future)
  finally:update.DATA,update.get,update.dailyott=original_data,original_get,original_source
 def test_seasons_share_a_series_identity(self):
  self.assertEqual(update.norm('Example (Season 2)'),update.norm('Example'))
 def test_legacy_series_fallback_deduplicates_corrected_imdb_ids(self):
  current=[{'id':'tt41100531','name':'Kaakee Circus','releaseDate':'2026-04-10'}]
  old=[
   {'id':'tmdb:317896','name':'Kaakee Circus','releaseDate':'2026-04-10'},
   {'id':'tmdb:999999','name':'Older Series','releaseDate':'2020-01-01'},
   {'id':'tmdb:888888','name':'Future Series','releaseDate':'2026-12-01'}
  ]
  result=update.append_legacy_series(current,old,'2026-11-10')
  self.assertEqual([x['name'] for x in result],['Kaakee Circus','Older Series'])
  self.assertEqual(result[0]['id'],'tt41100531')
 def test_source_history_marks_changed_dates_and_removed_titles(self):
  previous=[
   {'title':'Aaram','language':'malayalam','type':'movie','releaseDate':'2026-12-11','matchState':'unmatched'},
   {'title':'Scene','language':'tamil','type':'movie','releaseDate':'2026-12-04','matchState':'unmatched'}
  ]
  current=[
   {'title':'Aaram','language':'malayalam','type':'movie','releaseDate':'2026-12-12'}
  ]
  history=update.source_history(previous,current)
  by_title={row['title']:row for row in history}
  self.assertEqual(by_title['Aaram']['matchState'],'source_date_changed')
  self.assertEqual(by_title['Aaram']['replacementReleaseDate'],'2026-12-12')
  self.assertEqual(by_title['Scene']['matchState'],'source_no_longer_listed')
  self.assertEqual(by_title['Scene']['resolverDiagnostics']['stage'],'source_no_longer_listed')

 def test_resolver_diagnostics_identifies_publication_and_metadata_gaps(self):
  event={'name':'Example','language':'tamil','type':'movie','ottDate':'2026-12-02'}
  meta={'id':'tmdb:12','type':'movie','name':'Example','poster':'p','description':'d','_partial':False}
  self.assertEqual(update.resolver_diagnostics(event,{'id':'tmdb:12'},meta)['stage'],'metadata_complete')
  self.assertEqual(update.resolver_diagnostics(event,{'id':'tmdb:12'},{'id':'tmdb:12','_partial':True})['stage'],'metadata_incomplete')
  self.assertEqual(update.resolver_diagnostics(event,{'id':'tmdb:12'},meta,published=True)['stage'],'published')
  event['_resolverAttempts']=[{'provider':'TMDB direct source ID','status':'matched_missing_poster'}]
  self.assertEqual(update.resolver_diagnostics(event,{'id':'tmdb:12'},meta)['providerAttempts'][0]['status'],'matched_missing_poster')
  self.assertEqual(update.resolver_diagnostics({'name':'Example','language':'tamil','type':'movie'},{},None)['stage'],'date_missing')

 def test_catalog_integrity_audit_requires_verified_id_and_complete_metadata(self):
  catalogs={
   'dobins_ml_movie':[{'id':'tt1234567','type':'movie','name':'Sample Movie'},
                      {'id':'tmdb:123','type':'movie','name':'Sample Film'},
                      {'id':'tvmaze:99','type':'movie','name':'Unverified ID'}],
   'dobins_ml_series':[]
  }
  metadata={
   'tt1234567':{'id':'tt1234567','type':'movie','name':'Sample Movie','poster':'https://img.example/a.jpg','description':'A complete metadata synopsis with enough detail.','releaseInfo':'2026','genres':['Drama'],'original_language':'ml','_partial':False},
   'movie|tmdb:123':{'id':'tmdb:123','type':'movie','name':'Sample Film','poster':'https://img.example/b.jpg','description':'A complete metadata synopsis with enough detail.','releaseInfo':'2026','genres':['Drama'],'original_language':'ml','_partial':False}
  }
  summary,errors=update.validate_malayalam_catalogs(catalogs,metadata)
  self.assertEqual(summary['checked'],3)
  self.assertEqual(summary['passed'],2)
  self.assertEqual(summary['failed'],1)
  self.assertIn('Provider metadata is incomplete',errors[0]['reason'])

 def test_verified_malayalam_series_overrides_and_wrong_language_exclusion(self):
  events=[
   {'name':'Prince of Mollywood','language':'malayalam','type':'movie'},
   {'name':'Oru Chiri Iru Chiri Bumper Chiri 3','language':'malayalam','type':'series'},
   {'name':'Taarini','language':'malayalam','type':'series'}
  ]
  update.apply_verified_overrides(events)
  self.assertEqual(events[0]['type'],'series')
  self.assertEqual(events[0]['_verifiedImdbId'],'tt44686897')
  self.assertEqual(events[1]['_verifiedImdbId'],'tt43511363')
  self.assertIsNone(events[2].get('_languageMismatch'))

 def test_patriot_legends_hangout_tmdb_override_requires_verified_metadata(self):
  events=[{'name':'Patriot Legends Hangout','language':'malayalam','type':'series'}]
  verified={'id':'tmdb:320606','type':'series','name':'Patriot Legends Hangout','poster':'https://img.example/p.jpg'}
  with patch.object(update.alternate,'tmdb',return_value=verified) as lookup:
   update.apply_verified_overrides(events)
  self.assertEqual(events[0]['_verifiedMetadata'],verified)
  lookup.assert_called_once_with(events[0],update.get,update.norm)
  self.assertEqual(events[0]['sourceRecord']['tmdbId'],320606)

 def test_vi_parser_discovers_future_malayalam_release_but_not_weekly_window(self):
  from bs4 import BeautifulSoup
  html='''<h2>What's New on OTT Platforms This Week</h2><table>
  <tr><th>Movie/Show/Sports</th><th>Platform</th><th>Release Date</th><th>Language</th><th>Genre</th></tr>
  <tr><td>Bigg Boss Season 8</td><td>JioHotstar</td><td>Nov 14-Nov 20, 2026</td><td>Malayalam</td><td>Reality TV</td></tr>
  <tr><td>Premier League</td><td>JioHotstar</td><td>Nov 20, 2026</td><td>Malayalam Commentary</td><td>Sports</td></tr>
  <tr><td>Sample Malayalam Film</td><td>Netflix</td><td>Nov 20, 2026</td><td>Malayalam</td><td>Drama</td></tr>
  <tr><td>Sample Tamil Series Season 2</td><td>Prime Video</td><td>Nov 21, 2026</td><td>Tamil</td><td>Drama</td></tr>
  </table>'''
  rows=update.upcoming_sources._myvi(BeautifulSoup(html,'html.parser'),'Vi','https://www.myvi.in/blog/ott-releases-this-week','2026-11-17',['malayalam','tamil'],update.norm)
  self.assertEqual([(x['name'],x['language'],x['type'],x['ottDate']) for x in rows],[
   ('Sample Malayalam Film','malayalam','movie','2026-11-20'),
   ('Sample Tamil Series Season 2','tamil','series','2026-11-21')
  ])

 def test_simply_mollywood_parser_handles_multilingual_upcoming_entries_and_ignores_tba(self):
  from bs4 import BeautifulSoup
  html='''<h2>Release Calendar</h2>
  <a href="/movie/example">Example Film Netflix 20 Nov 2026 · Malayalam, Tamil</a>
  <a href="/movie/tba">Unannounced Film Netflix Date TBA · Malayalam</a>
  <a href="/movie/past">Already Released Netflix 10 Nov 2026 · Malayalam</a>'''
  rows=update.upcoming_sources._simply_mollywood(BeautifulSoup(html,'html.parser'),'Simply Mollywood','https://simplymollywood.com/ott','2026-11-17',['malayalam','tamil'],update.norm)
  self.assertEqual({(x['name'],x['language'],x['ottDate']) for x in rows},{
   ('Example Film','malayalam','2026-11-20'),('Example Film','tamil','2026-11-20')
  })

 def test_ottasia_sibling_layout_extracts_confirmed_malayalam_title(self):
  from bs4 import BeautifulSoup
  html='''<h2>Upcoming OTT releases in India: confirmed dates</h2>
  <div><p>Sample Malayalam Series</p><p>Series · Malayalam</p><p>from Nov 22, 2026</p></div>
  <h2>Predicted next on OTT</h2>'''
  rows=update.upcoming_sources._ottasia(BeautifulSoup(html,'html.parser'),'OTTASIA','https://ottasia.com/ott-releases-this-week?country=IN','2026-11-17',['malayalam'],update.norm)
  self.assertTrue(any(x['name']=='Sample Malayalam Series' and x['language']=='malayalam' and x['type']=='series' and x['ottDate']=='2026-11-22' for x in rows))

 def test_dna_malayalam_ott_release_uses_verified_imdb_id(self):
  events=[{'name':'DNA','language':'malayalam','type':'movie'}]
  update.apply_verified_overrides(events)
  self.assertEqual(events[0]['_verifiedImdbId'],'tt27470699')
  self.assertEqual(events[0]['_verifiedImdbName'],'DNA')

 def test_recent_ottchecker_backlog_titles_have_verified_imdb_ids(self):
  events=[
   {'name':'Sub-Inspector Yugandhar','language':'telugu','type':'movie'},
   {'name':'Blood Roses','language':'telugu','type':'movie'},
   {'name':'Vidrohi','language':'telugu','type':'movie'},
  ]
  update.apply_verified_overrides(events)
  self.assertEqual([x['_verifiedImdbId'] for x in events],['tt47421307','tt39440956','tt37937823'])

 def test_kasaragod_embassy_spelling_variant_uses_verified_imdb_id(self):
  events=[{'name':'Kasaragod Embassy','language':'malayalam','type':'series'}]
  update.apply_verified_overrides(events)
  self.assertEqual(events[0]['_verifiedImdbId'],'tt40431801')
  self.assertEqual(events[0]['_verifiedImdbName'],'Kasargod Embassy')

 def test_bootstrap_policy_matches_current_catalog_metadata_policy(self):
  root=Path(__file__).resolve().parents[1]
  bootstrap_source=(root/'bootstrap.py').read_text()
  alternate_source=(root/'alternate.py').read_text()
  self.assertIn("POLICY='tmdb-tvmaze-v3'",bootstrap_source)
  self.assertIn("BOOTSTRAP_POLICY='tmdb-tvmaze-v2'",bootstrap_source)
  self.assertIn("POLICY='tmdb-tvmaze-v4-identity-bound-language-evidence'",alternate_source)
  # A newer release policy must not trigger restoration from the older bootstrap seed.
  self.assertIn("if not (D/'catalogs.json').exists() or not status.get('releasePolicy'):",bootstrap_source)
  self.assertIn("get('metadataPolicy') in (BOOTSTRAP_POLICY,POLICY)",bootstrap_source)
  self.assertNotIn("status.get('releasePolicy')!='ott-or-confirmed-physical-v1'",bootstrap_source)

 def test_legacy_movies_do_not_get_just_added_from_recent_catalog_reappearance(self):
  now=datetime(2026,11,23,12,0,tzinfo=ZoneInfo('Asia/Muscat'))
  cases=[
   ('Race 2','tt1375789','hindi','2013-01-25'),
   ('Sholay','tt0073707','hindi','1975-08-15'),
   ('Vada Chennai','tt5959980','tamil','2018-10-17')
  ]
  for name,mid,language,release_day in cases:
   event={'name':name,'id':mid,'language':language,'type':'movie',
          'releaseKind':'digital','ottDate':release_day,
          'availability':[{'kind':'digital','date':release_day}]}
   recently_reinserted=now-timedelta(hours=1)
   self.assertFalse(update.is_just_added_title(event,recently_reinserted,now),name)
  recent={'type':'movie','releaseKind':'digital','ottDate':'2026-11-20',
          'availability':[{'kind':'digital','date':'2026-11-20'}]}
  self.assertTrue(update.is_just_added_title(recent,now-timedelta(days=30),now))
  self.assertFalse(update.is_just_added_title(
   {'type':'movie','releaseKind':'digital','ottDate':'2026-11-01',
    'availability':[{'kind':'digital','date':'2026-11-01'}]},now-timedelta(hours=1),now))
  self.assertTrue(update.is_just_added_title({'type':'series'},now-timedelta(days=2),now))

 def test_dailyott_keeps_all_source_languages_even_when_original_language_differs(self):
  rows=[{'releaseDate':'2026-12-02','type':'Movie','verified':True,
         'languages':['Tamil','Telugu'],'original_language':'hi',
         'platform':'Netflix','title':'Source Labelled Film'}]
  found=update.upcoming_sources._dailyott(rows,'https://dailyott.test','2026-12-01',update.LANGS)
  self.assertEqual({x['language'] for x in found},{'tamil','telugu'})
  self.assertEqual(len(found),2)

 def test_source_card_keeps_multiple_language_labels(self):
  from bs4 import BeautifulSoup
  html='<tr><time datetime="2026-12-02"></time><a class="ott-title">Shared Release</a><span class="ott-lang">Malayalam, Tamil</span><span>Confirmed Netflix</span></tr>'
  rows=update.upcoming_sources._record(BeautifulSoup(html,'html.parser').select_one('tr'),
      'test','https://example.test','2026-12-01',update.LANGS,update.norm)
  self.assertEqual({x['language'] for x in rows},{'malayalam','tamil'})

 def test_verified_title_overrides_assign_provider_ids_and_correct_types(self):
  events=[
   {'name':'Sathyameva','language':'malayalam','type':'movie','sourceRecord':{}},
   {'name':'Dr. Hassan','language':'hindi','type':'movie','sourceRecord':{}},
   {'name':'Kireedam','language':'malayalam','type':'movie','sourceRecord':{}},
   {'name':'Call Me Bae S2','language':'hindi','type':'movie','sourceRecord':{}},
   {'name':'Panchayat S5','language':'hindi','type':'movie','sourceRecord':{}},
   {'name':'Octopus (Series)','language':'tamil','type':'series','sourceRecord':{}},
   {'name':'Drones','language':'tamil','type':'movie','sourceRecord':{}},
   {'name':'Hail Mary','language':'malayalam','type':'movie','sourceRecord':{}},
   {'name':'Tony Xavier','language':'malayalam','type':'movie','sourceRecord':{}}
  ]
  with patch.object(update.alternate,'tmdb',return_value=None):
   out=update.apply_verified_overrides(events)
  by_source={x['sourceRecord'].get('sourceTitle',x['name']):x for x in out}
  self.assertEqual(by_source['Sathyameva']['type'],'series')
  self.assertEqual(by_source['Sathyameva']['_verifiedImdbId'],'tt50508547')
  self.assertEqual(by_source['Dr. Hassan']['type'],'series')
  self.assertEqual(by_source['Dr. Hassan']['_verifiedImdbId'],'tt51408055')
  self.assertEqual(by_source['Kireedam']['type'],'series')
  self.assertEqual(by_source['Kireedam']['name'],'Kireedam: Vilkappetta Swapnangal')
  self.assertEqual(by_source['Kireedam']['sourceRecord']['tmdbId'],341964)
  self.assertEqual(by_source['Call Me Bae S2']['type'],'series')
  self.assertEqual(by_source['Call Me Bae S2']['sourceRecord']['tmdbId'],238108)
  self.assertEqual(by_source['Panchayat S5']['type'],'series')
  self.assertEqual(by_source['Panchayat S5']['_verifiedImdbId'],'tt12004706')
  self.assertEqual(by_source['Octopus (Series)']['_verifiedImdbId'],'tt50986623')
  self.assertEqual(by_source['Drones']['_verifiedImdbId'],'tt43723233')
  self.assertEqual(by_source['Hail Mary']['_verifiedImdbId'],'tt44090225')
  self.assertEqual(by_source['Tony Xavier']['sourceRecord']['tmdbId'],1819380)

 def test_incomplete_cinemeta_metadata_is_not_accepted_as_complete(self):
  incomplete={'id':'tt32729408','type':'movie','name':'Pantham'}
  with patch.object(update,'get',return_value={'meta':incomplete}):
   result=update.metadata('tt32729408','movie',{'name':'Pantham','poster':'source-poster'})
  self.assertTrue(result['_partial'])
  self.assertNotIn('poster',result['_metadataMissingFields'])
  self.assertIn('description',result['_metadataMissingFields'])
  complete={'id':'tt32729408','type':'movie','name':'Pantham','poster':'poster',
            'description':'A complete verified movie synopsis.','releaseInfo':'2026',
            'genres':['Drama']}
  with patch.object(update,'get',return_value={'meta':complete}):
   result=update.metadata('tt32729408','movie',{'name':'Pantham'})
  self.assertFalse(result['_partial'])
  self.assertTrue(update.metadata_is_complete(result,'movie'))

 def test_pantham_tmdb_override_wins_over_stale_cached_imdb_identity(self):
  events=[{'name':'Pantham','language':'malayalam','type':'movie','sourceRecord':{}}]
  verified={'id':'tmdb:1570366','type':'movie','name':'Pantham',
            'poster':'https://image.tmdb.org/p/w780/pantham.jpg',
            'description':'A verified Pantham feature-film synopsis longer than twenty characters.',
            'releaseInfo':'2026','genres':['Drama']}
  with patch.object(update.alternate,'tmdb',return_value=verified):
   update.apply_verified_overrides(events)
  self.assertEqual(events[0]['sourceRecord']['tmdbId'],1570366)
  self.assertEqual(events[0]['_verifiedMetadata']['id'],'tmdb:1570366')
  self.assertEqual(events[0]['sourceRecord']['idVerificationSource'],'TMDB')

 def test_catalog_integrity_rejects_poster_only_or_empty_metadata_records(self):
  item={'id':'tt12871314','type':'movie','name':'BAKI-DOU: The Invincible Samurai',
        'poster':'https://img.example/poster.jpg','artwork':{'posters':['https://img.example/poster.jpg']}}
  self.assertFalse(update.metadata_is_complete(item,'movie'))
  catalogs={'dobins_hi_movie':[{'id':'tt12871314','type':'movie','name':item['name']}]}
  summary,errors=update.validate_malayalam_catalogs(catalogs,{'tt12871314':item})
  self.assertEqual(summary['failed'],1)
  self.assertIn('incomplete',errors[0]['reason'].lower())

 def test_complete_source_labelled_series_survives_legacy_retain_even_if_original_language_differs(self):
  old={'id':'tt12345678','type':'series','name':'Example Malayalam Source Series','releaseDate':'2026-11-01'}
  meta={'id':'tt12345678','type':'series','name':old['name'],'poster':'poster',
        'description':'A complete series synopsis with enough detail to pass metadata integrity.',
        'releaseInfo':'2026','genres':['Drama'],'original_language':'en'}
  kept=update.append_legacy_series([], [old], '2026-12-02',
                                  {'tt12345678':meta},require_metadata=True,
                                  expected_language='malayalam')
  self.assertEqual([x['id'] for x in kept],['tt12345678'])

 def test_candidate_matching_uses_source_language_not_metadata_catalog_language(self):
  event={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27','year':'2026'}
  candidate={'id':'tt32729408','name':'Pantham','language':'telugu','type':'movie','releaseInfo':'2026'}
  self.assertEqual(update.select_candidate(event,[candidate])['id'],'tt32729408')


 def test_verified_kurukshetra_uses_correct_imdb_identity(self):
  event={'name':'Kurukshetra: The Great War of Mahabharata','language':'hindi','type':'series','ottDate':'2025-10-10'}
  original=update.alternate.tmdb
  update.alternate.tmdb=lambda e,get,norm:{'id':'tt38235589','type':'series','name':'Kurukshetra','poster':'p','description':'An epic Hindi animated series with verified details.','releaseInfo':'2025','genres':['Animation'],'tmdb_id':300894}
  try:update.apply_verified_overrides([event])
  finally:update.alternate.tmdb=original
  self.assertEqual(event['_verifiedImdbId'],'tt38235589')
  self.assertEqual(event['sourceRecord']['tmdbId'],300894)
  self.assertEqual(event['sourceRecord']['imdbId'],'tt38235589')
 def test_verified_kurukshetra_seed_restores_missing_hindi_series_once(self):
  rows=update.ensure_verified_seed_events([])
  self.assertEqual(len(rows),1)
  self.assertEqual(rows[0]['name'],'Kurukshetra: The Great War of Mahabharata')
  self.assertEqual(rows[0]['sourceRecord']['tmdbId'],300894)
  self.assertEqual(rows[0]['sourceRecord']['imdbId'],'tt38235589')
  self.assertEqual(rows[0]['language'],'hindi')
  self.assertEqual(rows[0]['type'],'series')
  self.assertEqual(rows[0]['ottDate'],'2025-10-10')
  update.ensure_verified_seed_events(rows)
  self.assertEqual(len(rows),1)


 def test_expired_title_missing_from_source_is_classified_as_removed(self):
  previous=[{'title':'Old Film','language':'tamil','type':'movie',
             'releaseDate':'2020-01-01','matchState':'unmatched'}]
  history=update.source_history(previous,[])
  self.assertEqual(len(history),1)
  self.assertEqual(history[0]['matchState'],'source_no_longer_listed')
  self.assertEqual(history[0]['resolverDiagnostics']['stage'],'source_no_longer_listed')

if __name__=='__main__':unittest.main()
