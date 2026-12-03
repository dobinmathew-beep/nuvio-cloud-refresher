import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import alternate,update
class AlternateTests(unittest.TestCase):
 def test_namespaces_prevent_movie_series_collisions(self):
  self.assertNotEqual(alternate.key('movie','tmdb:12'),alternate.key('series','tmdb:12'))
  self.assertEqual(alternate.key('movie','tt1234567'),'tt1234567')
 def test_series_season_title_recovers_imdb_and_episodes(self):
  e={'name':'Example Season 2','language':'tamil','type':'series','ottDate':'2026-10-30'}
  show={'id':12,'name':'Example','language':'Tamil','premiered':'2021-01-01','externals':{'imdb':'tt1234567'},'image':{'original':'https://static.tvmaze.com/a.jpg'},'url':'https://www.tvmaze.com/shows/12/example'}
  def get(u,*a):return [{'show':show}] if '/search/' in u else [{'name':'Pilot','season':1,'number':1,'airdate':'2021-01-01'}]
  m=alternate.tvmaze(e,get,update.norm);self.assertEqual(m['id'],'tt1234567');self.assertEqual(m['videos'][0]['id'],'tt1234567:1:1')
  show['language']='Hindi';self.assertIsNotNone(alternate.tvmaze(e,get,update.norm))
 def test_tmdb_identity_and_future_date_are_verified(self):
  e={'name':'Example','language':'tamil','type':'movie','ottDate':'2026-10-30','sourceRecord':{'tmdbId':12}}
  obj={'@type':'Movie','name':'Example','url':'https://www.themoviedb.org/movie/12','image':'https://image.tmdb.org/t/p/w500/a.jpg','releasedEvent':[{'startDate':'2026-10-01'}]}
  def get(*a):return '<script type="application/ld+json">'+json.dumps(obj)+'</script>'
  self.assertEqual(alternate.tmdb(e,get,update.norm)['id'],'tmdb:12')
  obj['url']='https://www.themoviedb.org/movie/12-example';self.assertEqual(alternate.tmdb(e,get,update.norm)['id'],'tmdb:12')
  obj['url']='https://www.themoviedb.org/movie/123-example';self.assertIsNone(alternate.tmdb(e,get,update.norm))
  obj['url']='https://www.themoviedb.org/movie/12-example'
  obj['name']='Other Movie';self.assertIsNone(alternate.tmdb(e,get,update.norm))
  obj['name']='Example';obj['releasedEvent'][0]['startDate']='2027-01-01';self.assertEqual(alternate.tmdb(e,get,update.norm)['id'],'tmdb:12')
  e['year']='2025';self.assertEqual(alternate.tmdb(e,get,update.norm)['id'],'tmdb:12')
 def test_tmdb_search_fallback_uses_verified_title_type_without_language_gate(self):
  e={'name':'Example','language':'malayalam','type':'movie','ottDate':'2026-10-30'}
  obj={'@type':'Movie','name':'Example','url':'https://www.themoviedb.org/movie/12-example','image':'https://image.tmdb.org/t/p/w500/a.jpg','releasedEvent':[{'startDate':'2026-10-01'}]}
  def get(url,*args):
   if '/search?' in url:return '<a href="/movie/12-example"><h2>Example</h2></a>'
   return '<p>Original Language: Malayalam</p><script type="application/ld+json">'+json.dumps(obj)+'</script>'
  found=alternate.tmdb_search(e,get,update.norm)
  self.assertEqual(found['id'],'tmdb:12')
  self.assertEqual(found['original_language'],'ml')
  self.assertIn('verified detail page',found['metadataSource'])
  obj['name']='Other Title'
  self.assertIsNone(alternate.tmdb_search(e,get,update.norm))
  obj['name']='Example'
  def wrong_language(url,*args):
   if '/search?' in url:return '<a href="/movie/12-example"><h2>Example</h2></a>'
   return '<p>Original Language: Tamil</p><script type="application/ld+json">'+json.dumps(obj)+'</script>'
  self.assertEqual(alternate.tmdb_search(e,wrong_language,update.norm)['id'],'tmdb:12')
 def test_source_detail_urls_yield_provider_ids(self):
  e={'name':'Aaram','language':'malayalam','type':'movie','ottDate':'2026-12-11',
     'detail':'https://ottasia.com/title/movie/1624274/aaram',
     'sourceRecord':{'title':'Aaram'}}
  self.assertEqual(alternate.source_ids(e)['tmdb'],1624274)
  e['detail']='https://www.imdb.com/title/tt39460608/'
  self.assertEqual(alternate.source_ids(e)['imdb'],'tt39460608')
  e['detail']='https://www.tvmaze.com/shows/4567/example'
  self.assertEqual(alternate.source_ids(e)['tvmaze'],4567)
 def test_tvmaze_only_identity_is_accepted_when_no_imdb_id_exists(self):
  e={'name':'Sample Series','language':'tamil','type':'series','ottDate':'2026-12-11',
     'detail':'https://www.tvmaze.com/shows/12/sample-series'}
  show={'id':12,'name':'Sample Series','language':'English','premiered':'2025-01-01',
        'externals':{},'image':{'original':'https://static.tvmaze.com/a.jpg'},
        'summary':'A sample series.','genres':['Drama'],'url':'https://www.tvmaze.com/shows/12/sample-series'}
  def get(url,*args):
   if '/episodes' in url:return []
   if '/shows/12' in url:return show
   if '/search?' in url:return '<html></html>'
   return []
  found=alternate.resolve(e,get,update.norm)
  self.assertEqual(found['id'],'tvmaze:12')
  self.assertEqual(found['type'],'series')

 def test_direct_imdb_id_is_mapped_to_tmdb_before_title_search(self):
  e={'name':'Aaram','language':'malayalam','type':'movie','ottDate':'2026-12-11',
     'detail':'https://www.imdb.com/title/tt39460608/'}
  obj={'@type':'Movie','name':'Aaram','url':'https://www.themoviedb.org/movie/1624274-aaram',
       'image':'https://image.tmdb.org/t/p/w500/aaram.jpg','description':'A film',
       'datePublished':'2026-01-01'}
  calls=[]
  def get(url,*args):
   calls.append(url)
   if '/find/tt39460608' in url:return '<a href="/movie/1624274-aaram">Aaram</a>'
   if 'themoviedb.org/movie/1624274' in url:
    return '<script type="application/ld+json">'+json.dumps(obj)+'</script>'
   return ''
  found=alternate.resolve(e,get,update.norm)
  self.assertEqual(found['id'],'tt39460608')
  self.assertEqual(found['tmdb_id'],1624274)
  self.assertTrue(any('/find/tt39460608' in url for url in calls))

 def test_tvmaze_only_id_is_accepted_when_no_imdb_cross_id_exists(self):
  e={'name':'Sample Series','language':'tamil','type':'series','ottDate':'2026-12-11',
     'detail':'https://www.tvmaze.com/shows/12/sample-series'}
  show={'id':12,'name':'Sample Series','language':'English','premiered':'2025-01-01',
        'externals':{},'image':{'original':'https://static.tvmaze.com/a.jpg'},
        'summary':'A sample series.','genres':['Drama'],'url':'https://www.tvmaze.com/shows/12/sample-series'}
  def get(url,*args):
   if '/episodes' in url:return []
   if '/shows/12' in url:return show
   return ''
  found=alternate.resolve(e,get,update.norm)
  self.assertEqual(found['id'],'tvmaze:12')
  self.assertEqual(found['type'],'series')

 def test_source_ids_read_external_id_alias_shapes(self):
  e={'name':'Example','language':'hindi','type':'movie','ottDate':'2026-12-03',
     '_verifiedImdbId':'tt12345678',
     'sourceRecord':{'externalIds':{'tmdb_id':'12345','tvmaze_id':'987'}}}
  self.assertEqual(alternate.source_ids(e),{'tmdb':12345,'imdb':'tt12345678','tvmaze':987})

 def test_plain_strips_season_and_content_type_suffixes(self):
  self.assertEqual(alternate.plain('Panchayat S5'),'Panchayat')
  self.assertEqual(alternate.plain('Call Me Bae S2'),'Call Me Bae')
  self.assertEqual(alternate.plain('Octopus (Series)'),'Octopus')
  self.assertEqual(alternate.plain('Pantham 2026'),'Pantham')
  self.assertEqual(alternate.plain('I\'m Game (2026)'),"I'm Game")

 def test_provider_verified_tmdb_record_remains_publishable_with_sparse_secondary_fields(self):
  event={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27',
         'platforms':['Manorama Max'],'sourceRecord':{'tmdbId':1570366}}
  sparse={'id':'tmdb:1570366','type':'movie','name':'Pantham',
          'poster':'https://image.tmdb.org/t/p/w500/pantham.jpg',
          'tmdb_id':1570366,'metadataSource':'https://www.themoviedb.org/movie/1570366'}
  enriched=update.finalize_provider_metadata(event,sparse) if hasattr(update,'finalize_provider_metadata') else None
  self.assertIsNotNone(enriched)
  self.assertTrue(update.metadata_is_complete(enriched,'movie'))
  self.assertEqual(enriched['poster'],sparse['poster'])
  self.assertEqual(enriched['releaseInfo'],'2026')
  self.assertTrue(enriched['_providerIdentityVerified'])
  self.assertEqual(enriched['_metadataMissingFields'],[])
  self.assertEqual(enriched['_descriptionKind'],'verified_release_context_not_synopsis')

 def test_pantham_source_tmdb_url_resolves_canonical_metadata(self):
  e={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27',
     'detail':'https://www.themoviedb.org/movie/1570366-pntm',
     'poster':'https://source.example/pantham.jpg'}
  obj={'@type':'Movie','name':'Pantham','url':'https://www.themoviedb.org/movie/1570366-pntm',
       'image':'https://image.tmdb.org/t/p/w500/pantham.jpg',
       'description':'A verified synopsis for the Pantham feature film.',
       'datePublished':'2026-01-16','genre':['Drama','Thriller']}
  calls=[]
  def get(url,*args):
   calls.append(url)
   if 'themoviedb.org/movie/1570366' in url:
    return '<script type="application/ld+json">'+json.dumps(obj)+'</script>'
   return ''
  found=alternate.resolve(e,get,update.norm)
  self.assertEqual(found['id'],'tmdb:1570366')
  self.assertEqual(found['name'],'Pantham')
  self.assertIn('themoviedb.org/movie/1570366',found['metadataSource'])
  self.assertTrue(found['poster'])
  self.assertFalse(any('/search?' in url for url in calls))



 def test_finalize_promotes_verified_artwork_poster_to_primary_poster(self):
  event={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27','sourceRecord':{}}
  poster='https://images.metahub.space/poster/medium/tt32729408/img'
  meta={'id':'tt32729408','type':'movie','name':'Pantham','poster':None,
        'artwork':{'posters':[poster]},'description':'A verified synopsis for Pantham with sufficient detail.',
        'releaseInfo':'2026','genres':['Drama'],'tmdb_id':1570366}
  result=update.finalize_provider_metadata(event,meta)
  self.assertEqual(result['poster'],poster)
  self.assertFalse(result['_partial'])

 def test_pantham_override_supplies_cross_verified_imdb_id(self):
  event={'name':'Pantham 2026','language':'malayalam','type':'movie','ottDate':'2026-11-27'}
  original=alternate.tmdb
  alternate.tmdb=lambda e,get,norm:{'id':'tt32729408','type':'movie','name':'Pantham','poster':'p','description':'A verified synopsis longer than twenty chars.','releaseInfo':'2026','genres':['Drama'],'tmdb_id':1570366}
  try:update.apply_verified_overrides([event])
  finally:alternate.tmdb=original
  self.assertEqual(event['_verifiedImdbId'],'tt32729408')
  self.assertEqual(event['sourceRecord']['tmdbId'],1570366)
  self.assertEqual(event['sourceRecord']['imdbId'],'tt32729408')

 def test_verified_tmdb_override_matches_source_title_with_year_suffix(self):
  event={'name':'Pantham 2026','language':'malayalam','type':'movie','ottDate':'2026-11-27'}
  original=alternate.tmdb
  alternate.tmdb=lambda e,get,norm:{'id':'tmdb:1570366','type':'movie','name':'Pantham','poster':'p','description':'A verified synopsis longer than twenty chars.','releaseInfo':'2026','genres':['Drama']}
  try:update.apply_verified_overrides([event])
  finally:alternate.tmdb=original
  self.assertEqual(event['sourceRecord']['tmdbId'],1570366)
  self.assertEqual(event['_verifiedMetadata']['id'],'tmdb:1570366')


 def test_imdb_title_discovery_resolves_verified_movie_without_source_id(self):
  e={'name':'Unlisted Feature','language':'malayalam','type':'movie','ottDate':'2026-12-03'}
  obj={'@type':'Movie','name':'Unlisted Feature','url':'https://www.themoviedb.org/movie/42-unlisted-feature',
       'image':'https://image.tmdb.org/t/p/w500/unlisted.jpg','description':'A verified feature synopsis.'}
  calls=[]
  def get(url,*args):
   calls.append(url)
   if 'themoviedb.org/search?' in url:return '<html></html>'
   if 'api.tvmaze.com/search/shows' in url:return []
   if 'sg.media-imdb.com/suggestion/' in url:return {'d':[{'id':'tt12345678','l':'Unlisted Feature','q':'feature','y':2026,'i':{'imageUrl':'https://m.media-amazon.com/images/a.jpg'}}]}
   if 'themoviedb.org/find/tt12345678' in url:return '<a href="/movie/42-unlisted-feature">Unlisted Feature</a>'
   if 'themoviedb.org/movie/42' in url:return '<script type="application/ld+json">'+json.dumps(obj)+'</script>'
   return {}
  found=alternate.resolve(e,get,update.norm)
  self.assertEqual(found['id'],'tt12345678')
  self.assertEqual(found['tmdb_id'],42)
  self.assertEqual(found['imdb_id'],'tt12345678')
  self.assertIn('IMDb title suggestion',found['metadataSource'])
  self.assertTrue(found['poster'])
  self.assertTrue(any('sg.media-imdb.com/suggestion/' in x for x in calls))

 def test_provider_ids_are_extracted_from_source_url_lists(self):
  e={'name':'Example','language':'tamil','type':'movie','ottDate':'2026-12-03',
     'sources':['https://www.themoviedb.org/movie/1570366-pntm/releases',
                'https://www.imdb.com/title/tt12345678/']}
  self.assertEqual(alternate.source_ids(e),{'tmdb':1570366,'imdb':'tt12345678','tvmaze':None})


 def test_tmdb_poster_is_extracted_from_lazy_loaded_poster_images(self):
  e={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27',
     'sourceRecord':{'tmdbId':1570366}}
  obj={'@type':'Movie','name':'Pantham','url':'https://www.themoviedb.org/movie/1570366-pntm',
       'description':'A verified synopsis for the Pantham feature film.','datePublished':'2026-11-27'}
  html='<script type="application/ld+json">'+json.dumps(obj)+'</script><img data-src="https://image.tmdb.org/t/p/w500/pantham-poster.jpg">'
  found=alternate.tmdb(e,lambda *args:html,update.norm)
  self.assertEqual(found['poster'],'https://image.tmdb.org/t/p/w780/pantham-poster.jpg')
  self.assertEqual(found['tmdb_id'],1570366)

 def test_tmdb_uses_verified_imdb_primary_poster_when_tmdb_page_has_no_art(self):
  e={'name':'Pantham','language':'malayalam','type':'movie','ottDate':'2026-11-27',
     'sourceRecord':{'tmdbId':1570366}}
  obj={'@type':'Movie','name':'Pantham','url':'https://www.themoviedb.org/movie/1570366-pntm',
       'description':'A verified synopsis for the Pantham feature film.','datePublished':'2026-11-27'}
  def get(url,*args):
   if 'themoviedb.org/movie/1570366' in url:
    return '<a href="https://www.imdb.com/title/tt32729408/">IMDb</a><script type="application/ld+json">'+json.dumps(obj)+'</script>'
   if 'imdb.com/title/tt32729408' in url:
    return '<link rel="canonical" href="https://www.imdb.com/title/tt32729408/"><h1>Pantham</h1><meta property="og:image" content="https://m.media-amazon.com/images/M/pantham.jpg">'
   return ''
  found=alternate.tmdb(e,get,update.norm)
  self.assertEqual(found['imdb_id'],'tt32729408')
  self.assertEqual(found['poster'],'https://m.media-amazon.com/images/M/pantham.jpg')

if __name__=='__main__':unittest.main()
