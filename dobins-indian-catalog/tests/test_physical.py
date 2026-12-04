import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import physical,update
class LanguageConflictQuarantineTests(unittest.TestCase):
 def test_explicit_language_conflicts_are_quarantined_but_missing_language_is_retained(self):
  catalogs={
   'dobins_ml_movie':[
    {'id':'tmdb:101','name':'Wrong English Match'},
    {'id':'tmdb:102','name':'Language Not Supplied'},
    {'id':'tmdb:103','name':'Malayalam Original'}
   ],
   'dobins_ta_series':[{'id':'tt1234567','name':'Wrong Hindi Match'}]
  }
  metadata={
   update.alternate.key('movie','tmdb:101'):{'original_language':'en'},
   update.alternate.key('movie','tmdb:103'):{'original_language':'ml'},
   update.alternate.key('series','tt1234567'):{'originalLanguage':'hi'}
  }
  removed=update.exclude_explicit_language_conflicts(catalogs,metadata)
  self.assertEqual({row['id'] for row in removed},{'tmdb:101','tt1234567'})
  self.assertEqual([row['id'] for row in catalogs['dobins_ml_movie']],['tmdb:102','tmdb:103'])
  self.assertEqual(catalogs['dobins_ta_series'],[])
  self.assertEqual(removed[0]['expectedLanguage'],'malayalam')
  self.assertEqual(removed[1]['expectedLanguage'],'tamil')

 def test_matching_original_language_is_not_quarantined(self):
  catalogs={'dobins_hi_movie':[{'id':'tmdb:201','name':'Hindi Original'}]}
  metadata={update.alternate.key('movie','tmdb:201'):{'original_language':'hi'}}
  self.assertEqual(update.exclude_explicit_language_conflicts(catalogs,metadata),[])
  self.assertEqual(len(catalogs['dobins_hi_movie']),1)


class CatalogRegressionTests(unittest.TestCase):
 def test_shared_newest_first_sorting_matches_publisher_policy(self):
  upcoming={'type':'movie','name':'Upcoming','ottDate':'2026-12-11','availability':[{'kind':'digital','date':'2026-12-11'}]}
  theatrical={'type':'movie','name':'Theatrical','releaseKind':'theatrical','theatricalReleases':[{'date':'2026-12-03'}]}
  released={'type':'movie','name':'Released','ottDate':'2026-12-04','availability':[{'kind':'digital','date':'2026-12-04'}]}
  self.assertEqual(update.catalog_sort_date(upcoming),'2026-12-11')
  self.assertEqual(update.catalog_sort_date(theatrical),'2026-12-03')
  self.assertEqual(update.catalog_sort_date(released),'2026-12-04')
  self.assertGreater(update.catalog_sort_key(upcoming),update.catalog_sort_key(released))
  self.assertGreater(update.catalog_sort_key(released),update.catalog_sort_key(theatrical))

 def test_law_imdb_and_tmdb_overrides_use_the_correct_title(self):
  self.assertEqual(update.DISPLAY_NAME_OVERRIDES['tt43625955'],'Law')
  self.assertEqual(update.VERIFIED_IMDB_OVERRIDES['malayalam|movie|lawandorder']['name'],'Law')
  self.assertEqual(update.VERIFIED_TMDB_OVERRIDES['malayalam|movie|lawandorder']['name'],'Law')


class UpcomingIndexTests(unittest.TestCase):
 def test_upcoming_index_includes_movie_series_and_imdb_aliases(self):
  catalogs={'dobins_ml_movie':[
   {'id':'tmdb:123','imdbId':'tt1234567','name':'Future Movie','language':'malayalam','type':'movie','ottDate':'2026-11-26','releaseDate':'2026-11-20','releaseStatus':'upcoming','platforms':['Netflix'],'sources':['source-movie']},
   {'id':'tt7654321','name':'Old Movie','language':'malayalam','type':'movie','ottDate':'2026-11-19','releaseDate':'2026-11-19','releaseStatus':'available','platforms':[],'sources':[]}
  ],'dobins_ta_series':[
   {'id':'tvmaze:42','imdbId':'tt7654322','name':'Future Series','language':'tamil','type':'series','nextEpisodeReleaseAt':'2026-11-25T00:00:00+00:00','releaseDate':'2026-11-19','releaseStatus':'available','platforms':['SonyLIV'],'sources':['source-series']}
  ]}
  rows=update.catalog_upcoming_index(catalogs,'2026-11-20')
  self.assertEqual(len(rows),2)
  movie=next(row for row in rows if row['name']=='Future Movie')
  series=next(row for row in rows if row['name']=='Future Series')
  self.assertEqual(movie['releaseDate'],'2026-11-26')
  self.assertIn('tt1234567',movie['aliases'])
  self.assertEqual(movie['kind'],'premiere')
  self.assertEqual(series['releaseDate'],'2026-11-25')
  self.assertIn('tt7654322',series['aliases'])
  self.assertEqual(series['kind'],'episode')

class PhysicalTests(unittest.TestCase):
 def test_theatrical_release_description_uses_theatrical_label(self):
  upcoming={'releaseKind':'theatrical','ottDate':'2026-12-10'}
  released={'releaseKind':'theatrical','ottDate':'2026-12-03'}
  self.assertEqual(update.release_description_label(upcoming,None,'2026-12-04'),'Upcoming theatrical release')
  self.assertEqual(update.release_description_label(released,None,'2026-12-04'),'Theatrical release')

 def test_indian_theatrical_date_takes_precedence_over_earlier_foreign_release(self):
  rows=[
   {'date':'2026-03-12','country':'Germany','region':'DE'},
   {'date':'2026-12-03','country':'India','region':'IN'},
   {'date':'2026-12-05','country':'United States','region':'US'},
  ]
  self.assertEqual(physical.preferred_theatrical_releases(rows),[rows[1]])

 def test_all_indian_theatrical_dates_are_retained_for_a_title(self):
  rows=[{'date':'2026-12-03','country':'India','region':'IN'},
        {'date':'2026-12-04','country':'India','region':'IN'}]
  self.assertEqual(physical.preferred_theatrical_releases(rows),rows)

 def test_worldwide_theatrical_date_is_fallback_when_india_is_missing(self):
  rows=[{'date':'2026-03-12','country':'Germany','region':'DE'},
        {'date':'2026-04-02','country':'United States','region':'US'}]
  self.assertEqual(physical.preferred_theatrical_releases(rows),[rows[0]])

 def test_only_released_physical_rows_qualify(self):
  html='<table class="releases"><h2 class="release" id="GB">United Kingdom</h2><tbody>'
  for day,kind,note in [('01/10/2026','Theatrical',''),('20/10/2026','Physical','Blu-ray'),('01/11/2026','Physical','DVD'),('02/10/2026','Physical',''),('03/10/2026','Physical','VHS')]:html+='<tr>'+''.join('<td>'+x+'</td>' for x in [day,'',kind,'',note])+'</tr>'
  editions=physical.releases(html+'</tbody></table>','2026-10-30');self.assertEqual(len(editions),1);self.assertEqual(editions[0]['format'],'Blu-ray');self.assertEqual(editions[0]['region'],'GB')
 def test_disc_without_ott_qualifies_and_does_not_invent_digital_release(self):
  e={'name':'Example','type':'movie','language':'tamil','ottDate':'2026-10-20','releaseKind':'physical','sources':['https://www.themoviedb.org/movie/1/releases'],'platforms':['Blu-ray']}
  out=physical.merge_events([e],update.norm)[0];self.assertEqual(out['releaseKind'],'physical');self.assertEqual([x['kind'] for x in out['availability']],['physical'])
 def test_physical_premiere_can_precede_ott_without_duplicate(self):
  e={'name':'Example','type':'movie','language':'tamil','ottDate':'2026-10-20','releaseKind':'physical','sources':['disc'],'platforms':['Blu-ray']};d=dict(e,ottDate='2026-10-29',releaseKind='digital',sources=['ott'],platforms=['Netflix'])
  out=physical.merge_events([d,e],update.norm);self.assertEqual(len(out),1);self.assertEqual(out[0]['ottDate'],'2026-10-29');self.assertEqual({x['kind'] for x in out[0]['availability']},{'physical','digital'})

 def test_first_digital_arrival_wins_over_later_platform_addition(self):
  old={'name':'Bandra','type':'movie','language':'malayalam','ottDate':'2023-11-10','releaseKind':'digital','sources':['old'],'platforms':['Old platform']}
  later={'name':'Bandra','type':'movie','language':'malayalam','ottDate':'2026-11-13','releaseKind':'digital','sources':['upcoming'],'platforms':['ZEE5']}
  out=physical.merge_events([old,later],update.norm,'2026-11-12')[0]
  self.assertEqual(out['ottDate'],'2026-11-13')
  self.assertEqual({x['date'] for x in out['availability']},{'2023-11-10','2026-11-13'})
  self.assertEqual(update.event_digital_date(out,'2026-11-12'),'2023-11-10')
  from datetime import datetime,timezone
  self.assertFalse(update.is_just_added_title(out,None,datetime(2026,11,20,tzinfo=timezone.utc)))

 def test_digital_arrival_is_labeled_even_when_the_theatrical_release_is_old(self):
  e={'type':'movie','releaseKind':'digital','ottDate':'2026-11-13','availability':[{'kind':'digital','date':'2026-11-13'}]}
  m={'releaseInfo':'2023','releaseDate':'2023-11-10'}
  label,original,digital=update.release_classification(e,m)
  self.assertEqual(label,'New OTT arrival')
  self.assertEqual(original,'2023-11-10')
  self.assertEqual(digital,'2026-11-13')
 def test_physical_only_movie_is_not_mislabeled_as_ott_arrival(self):
  e={'type':'movie','releaseKind':'physical','ottDate':'2023-12-01','availability':[{'kind':'physical','date':'2023-12-01'}]}
  label,original,digital=update.release_classification(e,{'releaseInfo':'2023'})
  self.assertEqual(label,'New physical release')
  self.assertIsNone(digital)
 def test_movie_sorting_prefers_digital_date_over_older_theatrical_date(self):
  item={'type':'movie','releaseKind':'digital','releaseDate':'2023-11-10','ottDate':'2026-11-13',
        'availability':[{'kind':'theatrical','date':'2023-11-10'},{'kind':'digital','date':'2026-11-13'}]}
  self.assertEqual(update.catalog_sort_date(item),'2026-11-13')

 def test_movie_sorting_falls_back_to_ott_date_when_no_original_release_exists(self):
  item={'type':'movie','ottDate':'2026-11-13'}
  self.assertEqual(update.catalog_sort_date(item),'2026-11-13')


 def test_recent_ott_release_gets_just_added_even_if_title_was_already_known(self):
  from datetime import datetime,timezone
  event={'type':'movie','releaseKind':'digital','ottDate':'2026-11-10','availability':[{'kind':'digital','date':'2026-11-10'}]}
  now=datetime(2026,11,20,tzinfo=timezone.utc)
  self.assertTrue(update.is_just_added_movie(event,None,now))

 def test_old_ott_release_does_not_get_just_added_without_recent_catalog_addition(self):
  from datetime import datetime,timezone
  event={'type':'movie','releaseKind':'digital','ottDate':'2026-10-01','availability':[{'kind':'digital','date':'2026-10-01'}]}
  now=datetime(2026,11,20,tzinfo=timezone.utc)
  self.assertFalse(update.is_just_added_movie(event,None,now))

 def test_physical_only_movie_does_not_get_just_added_badge(self):
  from datetime import datetime,timezone,timedelta
  event={'type':'movie','releaseKind':'physical','ottDate':'2026-11-19','availability':[{'kind':'physical','date':'2026-11-19'}]}
  now=datetime(2026,11,20,tzinfo=timezone.utc)
  self.assertFalse(update.is_just_added_movie(event,now-timedelta(days=1),now))

 def test_digital_arrival_badge_survives_theatrical_first_classification(self):
  from datetime import datetime,timezone
  event={'type':'movie','releaseKind':'theatrical','ottDate':'2020-01-01','availability':[{'kind':'theatrical','date':'2020-01-01'},{'kind':'digital','date':'2026-11-10'}]}
  now=datetime(2026,11,20,tzinfo=timezone.utc)
  self.assertTrue(update.is_just_added_movie(event,None,now))

 def test_new_series_gets_just_added_for_14_days_but_old_series_does_not(self):
  from datetime import datetime,timezone,timedelta
  event={'type':'series','releaseKind':'digital','ottDate':'2026-11-19','availability':[{'kind':'digital','date':'2026-11-19'}]}
  now=datetime(2026,11,20,tzinfo=timezone.utc)
  self.assertTrue(update.is_just_added_title(event,now-timedelta(days=1),now))
  self.assertTrue(update.is_just_added_title(event,now-timedelta(days=14),now))
  self.assertFalse(update.is_just_added_title(event,now-timedelta(days=15),now))
  self.assertFalse(update.is_just_added_movie(event,now-timedelta(days=1),now))

 def test_legacy_series_with_complete_metadata_is_retained_regardless_of_original_language(self):
  old={'id':'tt0098844','type':'series','name':'Law & Order','releaseDate':'1990-09-13'}
  meta={'id':'tt0098844','type':'series','name':'Law & Order','poster':'poster',
        'description':'A complete series synopsis with enough detail for metadata integrity.',
        'releaseInfo':'1990','genres':['Crime'],'original_language':'en'}
  kept=update.append_legacy_series([], [old], '2026-11-20', {'tt0098844':meta},
                                  require_metadata=True,expected_language='malayalam')
  self.assertEqual([x['id'] for x in kept],['tt0098844'])

 def test_incomplete_legacy_series_metadata_is_not_retained(self):
  old={'id':'tt1234567','type':'series','name':'Example Series','releaseDate':'2020-01-01'}
  meta={'id':'tt1234567','type':'series','name':'Example Series','original_language':'en'}
  self.assertEqual(update.append_legacy_series([], [old], '2026-11-20', {'tt1234567':meta}, require_metadata=True), [])


 def test_recent_release_audit_skips_movie_without_verified_digital_date(self):
  event={'type':'movie','releaseKind':'physical','ottDate':'2026-11-23','availability':[{'kind':'physical','date':'2026-11-23'}]}
  self.assertEqual(update.recent_release_audit_date(event),'')

 def test_merge_events_prefers_digital_over_theatrical_regardless_of_input_order(self):
  theatrical={'name':'Pantham','type':'movie','language':'malayalam','ottDate':'2025-06-01',
              'releaseKind':'theatrical','theatricalReleases':[{'date':'2025-06-01'}]}
  digital={'name':'Pantham','type':'movie','language':'malayalam','ottDate':'2026-11-27',
           'releaseKind':'digital','availability':[{'kind':'digital','date':'2026-11-27'}]}
  for events in ([theatrical,digital],[digital,theatrical]):
   merged=physical.merge_events(events,update.norm,'2026-12-02')[0]
   self.assertEqual(merged['releaseKind'],'digital')
   self.assertEqual(merged['ottDate'],'2026-11-27')
   self.assertEqual({x['kind'] for x in merged['availability']},{'digital','theatrical'})

 def test_theatrical_only_movie_sorting_uses_first_theatrical_date(self):
  item={'type':'movie','releaseKind':'theatrical','releaseDate':'2026-10-10',
        'theatricalReleases':[{'date':'2026-10-10'},{'date':'2026-10-12'}]}
  self.assertEqual(update.catalog_sort_date(item),'2026-10-10')

 def test_digital_date_wins_when_availability_array_has_both_release_types(self):
  item={'type':'movie','releaseKind':'theatrical','releaseDate':'2025-01-01',
        'availability':[{'kind':'theatrical','date':'2025-01-01'},{'kind':'digital','date':'2026-02-01'}]}
  self.assertEqual(update.catalog_sort_date(item),'2026-02-01')

 def test_catalog_phase_prioritizes_upcoming_and_theatrical_movies_before_digital_releases(self):
  theatrical={'type':'movie','name':'Currently Theatrical','releaseDate':'2026-12-03',
              'theatricalReleases':[{'date':'2026-12-03'}]}
  digital={'type':'movie','name':'Already on OTT','ottDate':'2026-12-03',
           'availability':[{'kind':'digital','date':'2026-12-03'}]}
  self.assertEqual(update.catalog_sort_phase(theatrical,'2026-12-04'),1)
  self.assertEqual(update.catalog_sort_phase(digital,'2026-12-04'),0)
  self.assertGreater(update.catalog_sort_key(theatrical,'2026-12-04'),
                     update.catalog_sort_key(digital,'2026-12-04'))

 def test_future_ott_date_stays_in_pre_digital_priority_group(self):
  upcoming={'type':'movie','name':'Upcoming OTT','ottDate':'2026-12-10',
            'availability':[{'kind':'digital','date':'2026-12-10'}]}
  released={'type':'movie','name':'Already released','ottDate':'2026-12-03',
            'availability':[{'kind':'digital','date':'2026-12-03'}]}
  self.assertEqual(update.catalog_sort_phase(upcoming,'2026-12-04'),1)
  self.assertEqual(update.catalog_sort_phase(released,'2026-12-04'),0)
  self.assertGreater(update.catalog_sort_key(upcoming,'2026-12-04'),
                     update.catalog_sort_key(released,'2026-12-04'))

 def test_series_keep_the_existing_episode_date_sort_group(self):
  series={'type':'series','name':'Series','latestEpisodeReleasedAt':'2026-12-03'}
  self.assertEqual(update.catalog_sort_phase(series,'2026-12-04'),1)
  self.assertEqual(update.catalog_sort_date(series),'2026-12-03')

if __name__=='__main__':unittest.main()  def test_movies_are_sorted_by_latest_of_first_theatrical_and_digital_dates(self):
   theatrical={'type':'movie','name':'Theatrical','releaseDate':'2026-12-03',
               'theatricalReleases':[{'date':'2026-12-03'}]}
   digital={'type':'movie','name':'Digital','ottDate':'2026-12-04',
            'availability':[{'kind':'digital','date':'2026-12-04'}]}
   later_ott={'type':'movie','name':'Later OTT','theatricalReleases':[{'date':'2026-11-20'}],
              'availability':[{'kind':'digital','date':'2026-12-10'}]}
   self.assertEqual(update.catalog_sort_date(theatrical),'2026-12-03')
   self.assertEqual(update.catalog_sort_date(digital),'2026-12-04')
   self.assertEqual(update.catalog_sort_date(later_ott),'2026-12-10')
   self.assertGreater(update.catalog_sort_key(digital),update.catalog_sort_key(theatrical))
   self.assertGreater(update.catalog_sort_key(later_ott),update.catalog_sort_key(digital))

  def test_future_ott_date_sorts_after_older_releases_by_date_not_phase(self):
   upcoming={'type':'movie','name':'Upcoming OTT','ottDate':'2026-12-10',
             'availability':[{'kind':'digital','date':'2026-12-10'}]}
   released={'type':'movie','name':'Already released','ottDate':'2026-12-03',
             'availability':[{'kind':'digital','date':'2026-12-03'}]}
   self.assertGreater(update.catalog_sort_key(upcoming),update.catalog_sort_key(released))

  def test_series_use_latest_available_digital_date(self):
   series={'type':'series','name':'Series','latestEpisodeReleasedAt':'2026-12-03'}
   self.assertEqual(update.catalog_sort_date(series),'2026-12-03')

