import io, json, tempfile, unittest, urllib.error
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo
import cloud

class MediaScheduleTests(unittest.TestCase):
    def test_refresh_rechecks_catalog_head_without_rerendering_unchanged_media(self):
        now=datetime(2026,11,2,14,0,tzinfo=ZoneInfo('Asia/Muscat'))
        ids={'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'}
        heroes={'opening_version':1,'selection_policy':'catalog-order-v3','language_fingerprints':{
            lang:{'movie_ids':[movie_id,'tt999'],'film_count':20} for lang,movie_id in ids.items()}}
        with tempfile.TemporaryDirectory() as folder:
            state=Path(folder)
            (state/'success.json').write_text(json.dumps({'cycle':'2026-11-02','featuredVersion':2,'backdrops':{'catalogHeads':ids},'heroes':heroes}))
            with patch.object(cloud,'STATE',state), patch.object(cloud,'datetime') as clock, patch.object(cloud,'bootstrap'), patch.object(cloud,'featured_movies',return_value={'languages':{
                    'hindi':{'id':'tt100'},'tamil':{'id':'tt101'},
                    'malayalam':{'id':'tt102'},'telugu':{'id':'tt103'}}}) as featured, patch.object(cloud,'backdrop',return_value={'catalogHeads':ids}) as backdrop, patch.object(cloud,'heroes',return_value=heroes) as hero:
                clock.now.return_value=now
                self.assertEqual(cloud.main(),0)
                featured.assert_called_once();backdrop.assert_called_once();hero.assert_called_once()
                saved=json.loads((state/'success.json').read_text())
                self.assertEqual(saved['refresh_cycle'],'2026-11-02T14:00:00+04:00')
                self.assertEqual(saved['featured_cycle'],'2026-11-02T14:00:00+04:00')
                self.assertEqual(saved['featured_ids'],ids)
                self.assertEqual(cloud.main(),0)
                self.assertEqual(featured.call_count,2);backdrop.assert_called_once();hero.assert_called_once()



    def test_stale_tmdb_reel_head_forces_rebuild_even_when_policy_version_matches(self):
        now=datetime(2026,11,2,14,0,tzinfo=ZoneInfo('Asia/Muscat'))
        ids={'hindi':'tt100','tamil':'tmdb:1822586','malayalam':'tt102','telugu':'tt103'}
        stale={'opening_version':1,'selection_policy':'catalog-order-v3','language_fingerprints':{
            lang:{'movie_ids':[('tt101' if lang=='tamil' else movie_id)],'film_count':20}
            for lang,movie_id in ids.items()}}
        current={'opening_version':1,'selection_policy':'catalog-order-v3','language_fingerprints':{
            lang:{'movie_ids':[movie_id],'film_count':20} for lang,movie_id in ids.items()}}
        with tempfile.TemporaryDirectory() as folder:
            state=Path(folder)
            (state/'success.json').write_text(json.dumps({
                'cycle':'2026-11-02','refresh_cycle':'2026-11-02T14:00:00+04:00',
                'featuredVersion':2,'featured_cycle':'2026-11-02T14:00:00+04:00',
                'featured_ids':ids,'backdrops':{'catalogHeads':ids},'heroes':stale}))
            with patch.object(cloud,'STATE',state), patch.object(cloud,'datetime') as clock, patch.object(cloud,'bootstrap'), patch.object(
                cloud,'featured_movies',return_value={'languages':{k:{'id':v} for k,v in ids.items()}}
            ), patch.object(cloud,'heroes',return_value=current) as hero, patch.object(cloud,'backdrop') as backdrop:
                clock.now.return_value=now
                self.assertEqual(cloud.main(),0)
                hero.assert_called_once()
                backdrop.assert_not_called()
                saved=json.loads((state/'success.json').read_text())
                self.assertEqual(saved['heroes']['language_fingerprints']['tamil']['movie_ids'][0],'tmdb:1822586')

    def test_selection_match_helpers_compare_real_first_movie_ids(self):
        ids={'hindi':'tt100','tamil':'tmdb:1822586','malayalam':'tt102','telugu':'tt103'}
        heroes={'language_fingerprints':{
            lang:{'movie_ids':[movie_id+'||Title||2026||movie'],'film_count':20}
            for lang,movie_id in ids.items()}}
        self.assertTrue(cloud.hero_heads_match(heroes,ids))
        changed={**heroes,'language_fingerprints':{**heroes['language_fingerprints'],'tamil':{'movie_ids':['tt101'],'film_count':20}}}
        self.assertFalse(cloud.hero_heads_match(changed,ids))
        self.assertTrue(cloud.backdrop_heads_match({'catalogHeads':ids},ids))
        self.assertFalse(cloud.backdrop_heads_match({'catalogHeads':{**ids,'tamil':'tt101'}},ids))

    def test_backdrop_failure_does_not_prevent_reel_refresh(self):
        now=datetime(2026,11,2,14,0,tzinfo=ZoneInfo('Asia/Muscat'))
        with tempfile.TemporaryDirectory() as folder:
            state=Path(folder)
            (state/'success.json').write_text(json.dumps({'cycle':'2026-11-02'}))
            with patch.object(cloud,'STATE',state), patch.object(cloud,'datetime') as clock, patch.object(cloud,'bootstrap'), patch.object(cloud,'featured_movies',return_value={'languages':{
                    'hindi':{'id':'tt100'},'tamil':{'id':'tmdb:1822586'},
                    'malayalam':{'id':'tt102'},'telugu':{'id':'tt103'}}}), patch.object(cloud,'heroes',return_value={'opening_version':1,'selection_policy':'catalog-order-v3'}) as hero, patch.object(cloud,'backdrop',side_effect=RuntimeError('external backdrop service is stale')):
                clock.now.return_value=now
                self.assertEqual(cloud.main(),1)
                hero.assert_called_once()
                saved=json.loads((state/'success.json').read_text())
                self.assertIn('heroes',saved)
                self.assertNotIn('backdrops',saved)
                last=json.loads((state/'last-run.json').read_text())
                self.assertTrue(any('backdrops:' in item for item in last['errors']))


    def test_release_upload_retries_transient_github_500(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'index.html'
            path.write_bytes(b'new reel index')
            transient=urllib.error.HTTPError('https://api.github.com/upload',500,'Internal Server Error',{},io.BytesIO(b'temporary'))
            response={'browser_download_url':'https://github.com/example/release/download/index.html'}
            with patch.object(cloud,'api',side_effect=[transient,response]) as api, patch.object(cloud.time,'sleep') as sleep:
                url=cloud.upload({'upload_url':'https://uploads.github.com/assets{?name,label}'},'abc-index.html',path,{})
            self.assertEqual(url,response['browser_download_url'])
            self.assertEqual(api.call_count,2)
            sleep.assert_called_once_with(1)

    def test_uploaded_asset_readback_retries_transient_404(self):
        payload=b'hero asset'
        failures=[
            RuntimeError('Download failed: curl: (22) HTTP 404'),
            RuntimeError('Download failed: curl: (22) HTTP 404')
        ]
        def fake_get(url):
            if failures:
                raise failures.pop(0)
            return payload
        with patch.object(cloud,'get',side_effect=fake_get), patch.object(cloud.time,'sleep') as sleep:
            result=cloud.verify_uploaded_asset('https://example.invalid/hero.mp4',cloud.sha(payload),attempts=3)
        self.assertEqual(result,payload)
        self.assertEqual(sleep.call_count,2)
        self.assertEqual([x.args[0] for x in sleep.call_args_list],[5,10])

    def test_uploaded_asset_readback_fails_closed_after_repeated_404(self):
        with patch.object(cloud,'get',side_effect=RuntimeError('Download failed: curl: (22) HTTP 404')), patch.object(cloud.time,'sleep') as sleep:
            with self.assertRaisesRegex(RuntimeError,'remained unavailable'):
                cloud.verify_uploaded_asset('https://example.invalid/hero.mp4','0'*64,attempts=3)
        self.assertEqual(sleep.call_count,2)

    def test_uploaded_asset_readback_rejects_wrong_hash_without_retry(self):
        with patch.object(cloud,'get',return_value=b'wrong') as get, patch.object(cloud.time,'sleep') as sleep:
            with self.assertRaisesRegex(RuntimeError,'Published asset hash mismatch'):
                cloud.verify_uploaded_asset('https://example.invalid/hero.mp4',cloud.sha(b'right'),attempts=3)
        get.assert_called_once()
        sleep.assert_not_called()

    def test_hero_release_rotates_before_github_asset_limit(self):
        with tempfile.TemporaryDirectory() as folder:
            dist=Path(folder)
            needed=['/hero/index.html','/hero/hindi.mp4']
            for path in needed:
                target=dist/path.lstrip('/')
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(path.encode())
            def fake_release(tag):
                return {'tag_name':tag}
            def fake_entries(rel):
                if rel['tag_name']=='live-heroes-2026-11-24':
                    return {f'old-{i}':{} for i in range(999)}
                return {}
            with patch.object(cloud,'release',side_effect=fake_release), patch.object(cloud,'entries',side_effect=fake_entries):
                rel,known=cloud.hero_release(dist,needed,'2026-11-24')
            self.assertEqual(rel['tag_name'],'live-heroes-2026-11-24-2')
            self.assertEqual(known,{})

    def test_hero_release_reuses_content_addressed_assets_at_cap(self):
        with tempfile.TemporaryDirectory() as folder:
            dist=Path(folder)
            needed=['/hero/index.html','/hero/hindi.mp4']
            for path in needed:
                target=dist/path.lstrip('/')
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(path.encode())
            names={cloud.sha((dist/path.lstrip('/')).read_bytes())[:24]+'-'+Path(path).name for path in needed}
            def fake_release(tag):
                return {'tag_name':tag}
            def fake_entries(rel):
                return {**{name:{'name':name} for name in names},**{f'old-{i}':{} for i in range(1000-len(names))}}
            with patch.object(cloud,'release',side_effect=fake_release), patch.object(cloud,'entries',side_effect=fake_entries):
                rel,known=cloud.hero_release(dist,needed,'2026-11-24')
            self.assertEqual(rel['tag_name'],'live-heroes-2026-11-24')
            self.assertEqual(len(known),1000)


    def test_refresh_workflow_publishes_media_manifest_before_public_verification(self):
        workflow=Path(__file__).resolve().parents[1]/'.github'/'workflows'/'refresh.yml'
        source=workflow.read_text()
        persist=source.index('name: Persist verified media pointers and partial progress')
        verify=source.index('name: Verify exact published reel fingerprints on the public URL')
        invalidate=source.index('name: Invalidate reel progress if public freshness verification failed')
        persist_invalidated=source.index('name: Persist invalidated hero state after failed public verification')
        incomplete=source.index('name: Mark incomplete refresh for the ten-minute watchdog')
        self.assertLess(persist,verify)
        self.assertLess(invalidate,persist_invalidated)
        self.assertLess(persist_invalidated,incomplete)
        self.assertIn('time.sleep(delay)',source)
        self.assertIn('for attempt in range(14):',source)
        self.assertIn('if attempt<13:',source)
        self.assertIn('delay=min(10+5*attempt,60)',source)
        self.assertIn('fetch(origin+path+\'?freshness=\'+expected[:16],expected)',source)

if __name__=='__main__':unittest.main()
