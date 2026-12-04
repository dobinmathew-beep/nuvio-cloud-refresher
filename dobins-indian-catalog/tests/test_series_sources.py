import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import series_sources as s
class SeriesTests(unittest.TestCase):
 def test_release_order_uses_latest_released_episode_not_future_or_modified_date(self):
  m={'released':'2024-01-01','updated':'2026-10-31','videos':[{'released':'2025-12-19'},{'released':'2026-10-15'},{'released':'2027-01-01'}]}
  self.assertEqual(s.latest_release(m,'2026-10-31'),('2026-10-15','episode'))
  self.assertEqual(s.latest_release({'premiered':'2025-08-29'},'2026-10-31'),('2025-08-29','premiere'))
  self.assertEqual(s.latest_release({'released':'2027-01-01'},'2026-10-31'),(None,'premiere'))
 def test_discovery_filters_promotional_and_future_series(self):
  def card(tid,name,date):return f'<div data-object-id="{tid}"><a href="/tv/{tid}"><h2>{name}</h2></a><span class="release_date">{date}</span></div>'
  html=card(1,'Pharma','19 December 2025')+card(2,'Patriot Legends Hangout','23 April 2026')+card(3,'Unreleased','1 January 2027')
  self.assertEqual(set(s.tmdb_rows(html,'2026-10-31')),{'1'})
  legacy='<div class="card style_1"><div class="content"><h2><a href="/tv/243826-pharma">Pharma</a></h2><p>Dec 19, 2025</p></div></div>'
  self.assertEqual(s.tmdb_rows(legacy,'2026-10-31')['243826']['date'],'2025-12-19')
 def test_verified_cached_series_events_keep_eyes_and_prince_of_mollywood(self):
  def event(name,mid):
   meta={'id':mid,'type':'series','name':name,'poster':'poster',
         'description':'A complete synopsis with enough detail for the metadata integrity audit.',
         'releaseInfo':'2026','genres':['Drama']}
   return {'name':name,'language':'malayalam','type':'series','ottDate':'2026-11-27',
           '_verifiedMetadata':meta}
  cache={'eyes':{'event':event('Eyes','tt48461761')},
         'prince':{'event':event('Prince of Mollywood','tt44686897')},
         'incomplete':{'event':{**event('Incomplete','tt12345678'),
                                '_verifiedMetadata':{'id':'tt12345678','type':'series','name':'Incomplete'}}}}
  rows=s.verified_cached_events(cache,'2026-12-02')
  self.assertEqual({x['name'] for x in rows},{'Eyes','Prince of Mollywood'})
  self.assertTrue(all(x['language']=='malayalam' and x['type']=='series' for x in rows))

 def test_upcoming_tmdb_first_air_dates_are_retained_as_future_premieres(self):
  html = '''<div data-object-id="321"><a href="/tv/321"><h2>Future Malayalam Series</h2></a><span class="release_date">10 December 2026</span></div>'''
  rows=s.tmdb_rows(html,'2026-12-31')
  self.assertEqual(rows['321']['date'],'2026-12-10')
  meta={'id':'tmdb:321','type':'series','name':'Future Malayalam Series','poster':'poster',
        'description':'A sufficiently detailed series synopsis for metadata validation.',
        'releaseInfo':'2026','genres':['Drama']}
  event={'ottDate':'2026-12-10','_futurePremiere':True,'_verifiedMetadata':meta}
  cached=s.verified_cached_events({'future':{'event':event}},'2026-12-04')
  self.assertEqual(len(cached),1)
  self.assertEqual(cached[0]['ottDate'],'2026-12-10')

 def test_tvmaze_uses_published_imdb_id_and_episode_identifiers(self):
  m=s.tvmaze_meta({'id':89299,'name':'Pharma','externals':{'imdb':'tt29540636'},'url':'https://tvmaze.com/shows/89299','premiered':'2025-12-19','image':{'original':'poster'}},[{'season':1,'number':1,'name':'Start','airdate':'2025-12-19'}])
  self.assertEqual(m['id'],'tt29540636');self.assertEqual(m['videos'][0]['id'],'tt29540636:1:1')
