import unittest
from datetime import datetime,timedelta
from refresh_watchdog import addon_health_issue,due,fresh,media_public_verification_issue,may_dispatch,ZONE

class WatchdogTests(unittest.TestCase):
    def test_late_start_catches_up_todays_missed_cycle(self):
        now=datetime(2026,11,2,11,30,tzinfo=ZONE)
        self.assertEqual(due(now,'media').hour,10)
        self.assertEqual(due(now,'epg').hour,10)
        self.assertFalse(fresh({'checked_utc':'2026-11-01T13:00:00+00:00','matched_ids':642},'epg',due(now,'epg')))
        self.assertTrue(fresh({'checked_utc':'2026-11-02T06:10:00+00:00','matched_ids':642},'epg',due(now,'epg')))
    def test_2pm_is_a_new_cycle_for_every_component(self):
        before=datetime(2026,11,2,13,54,59,tzinfo=ZONE)
        near_boundary=datetime(2026,11,2,13,59,57,tzinfo=ZONE)
        at=datetime(2026,11,2,14,0,tzinfo=ZONE)
        after=datetime(2026,11,2,14,30,tzinfo=ZONE)
        for kind,morning in [('media',12),('addon',12),('epg',12)]:
            self.assertEqual(due(before,kind).hour,morning)
            self.assertEqual(due(near_boundary,kind).hour,12)
            self.assertEqual(due(at,kind).hour,14)
            self.assertEqual(due(after,kind).hour,14)
        state={'cycle':'2026-11-02','refresh_cycle':'2026-11-02T12:00:00+04:00','featuredVersion':2,
            'featured_cycle':'2026-11-02T12:00:00+04:00',
            'featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_checked_at':'2026-11-02T12:00:00+04:00',
            'backdrops':{'ok':True},'heroes':{'opening_version':1,'selection_policy':'catalog-order-v3'}}
        self.assertTrue(fresh(state,'media',due(before,'media')))
        self.assertTrue(fresh(state,'media',due(near_boundary,'media')))
        self.assertFalse(fresh(state,'media',due(at,'media')))
        state['refresh_cycle']=due(at,'media').isoformat()
        state['featured_cycle']=due(at,'media').isoformat()
        state['current_featured_checked_at']=due(at,'media').isoformat()
        self.assertTrue(fresh(state,'media',due(at,'media')))
        self.assertFalse(fresh({'checked_utc':'2026-11-02T04:10:00+00:00','matched_ids':642},'epg',due(at,'epg')))
        self.assertTrue(fresh({'checked_utc':'2026-11-02T10:10:00+00:00','matched_ids':642},'epg',due(at,'epg')))
        healthy_catalog_health={'checkedAt':due(at,'addon').isoformat(),'state':'ok','catalogs':[
            {'catalogId':f'dobins_{i}','state':'ok','check':'ok','sortedNewestToOldest':True} for i in range(8)]}
        self.assertFalse(fresh({'lastSuccessCycle':'2026-11-02T06:00:00+04:00','errors':[],'catalog_health':healthy_catalog_health},'addon',due(at,'addon')))
        self.assertTrue(fresh({'lastSuccessCycle':'2026-11-02T14:00:00+04:00','errors':[],'catalog_health':healthy_catalog_health},'addon',due(at,'addon')))
    def test_every_two_hour_boundary_for_all_components(self):
        for kind in ('media','addon','epg'):
            for hour in range(24):
                now=datetime(2026,11,2,hour,54,59,tzinfo=ZONE)
                self.assertEqual(due(now,kind),now.replace(hour=hour//2*2,minute=0,second=0))
            midnight=datetime(2026,11,3,0,0,tzinfo=ZONE)
            self.assertEqual(due(midnight,kind),midnight)
    def test_cycle_changes_only_at_the_actual_two_hour_boundary(self):
        self.assertEqual(due(datetime(2026,11,2,13,59,59,tzinfo=ZONE),'media').isoformat(),'2026-11-02T12:00:00+04:00')
        self.assertEqual(due(datetime(2026,11,2,14,0,tzinfo=ZONE),'media').isoformat(),'2026-11-02T14:00:00+04:00')
        self.assertEqual(due(datetime(2026,11,2,23,59,59,tzinfo=ZONE),'media').isoformat(),'2026-11-02T22:00:00+04:00')
        self.assertEqual(due(datetime(2026,11,3,0,0,tzinfo=ZONE),'media').isoformat(),'2026-11-03T00:00:00+04:00')

    def test_utc_input_has_same_local_cycle(self):
        now=datetime.fromisoformat('2026-11-02T10:01:00+00:00')
        self.assertEqual(due(now,'media').isoformat(),'2026-11-02T14:00:00+04:00')
    def test_media_requires_current_catalog_head_ids_for_cycle(self):
        target=datetime(2026,11,2,14,tzinfo=ZONE)
        state={'refresh_cycle':target.isoformat(),'featured_cycle':target.isoformat(),'featuredVersion':2,
            'featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_checked_at':target.isoformat(),
            'backdrops':{'ok':True},'heroes':{'opening_version':1,'selection_policy':'catalog-order-v3'}}
        self.assertTrue(fresh(state,'media',target))
        stale=dict(state);stale.pop('featured_cycle')
        self.assertFalse(fresh(stale,'media',target))
        incomplete=dict(state,featured_ids={'hindi':'tt100'})
        self.assertFalse(fresh(incomplete,'media',target))
        tmdb_ids={**state['featured_ids'],'tamil':'tmdb:1822586'}
        tmdb=dict(state,featured_ids=tmdb_ids,current_featured_ids=tmdb_ids)
        self.assertTrue(fresh(tmdb,'media',target))
        mismatch=dict(state,current_featured_ids={**state['current_featured_ids'],'tamil':'tmdb:1822586'})
        self.assertFalse(fresh(mismatch,'media',target))
        invalid_ids={**state['featured_ids'],'telugu':'tmdb:not-a-number'}
        invalid=dict(state,featured_ids=invalid_ids,current_featured_ids=invalid_ids)
        self.assertFalse(fresh(invalid,'media',target))

    def test_media_requires_public_backdrop_and_reel_verification(self):
        target=datetime(2026,11,2,14,tzinfo=ZONE)
        state={'refresh_cycle':target.isoformat(),'featured_cycle':target.isoformat(),'featuredVersion':2,
            'featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_ids':{'hindi':'tt100','tamil':'tt101','malayalam':'tt102','telugu':'tt103'},
            'current_featured_checked_at':target.isoformat(),
            'backdrops':{'ok':True},'heroes':{'opening_version':1,'selection_policy':'catalog-order-v3'},
            'public_verification':{
                'backdrops':{'status':'pass','checked_at':target.isoformat()},
                'reels':{'status':'pass','checked_at':target.isoformat()}}}
        self.assertTrue(fresh(state,'media',target))
        failed={**state,'public_verification':{**state['public_verification'],
            'backdrops':{'status':'fail','checked_at':target.isoformat(),'error':'Tamil centre mismatch'}}}
        self.assertFalse(fresh(failed,'media',target))
        stale={**state,'public_verification':{**state['public_verification'],
            'backdrops':{'status':'pass','checked_at':(target-timedelta(minutes=1)).isoformat()}}}
        self.assertFalse(fresh(stale,'media',target))

    def test_media_partial_success_is_not_fresh(self):
        self.assertFalse(fresh({'cycle':'2026-11-02','backdrops':{'ok':True}},'media',datetime(2026,11,2,6,tzinfo=ZONE)))
    def test_successful_previous_cycle_run_allows_immediate_catchup(self):
        target=datetime(2026,11,14,18,0,tzinfo=ZONE)
        now=datetime(2026,11,14,18,3,tzinfo=ZONE)
        previous={'status':'completed','conclusion':'success','created_at':'2026-11-14T17:55:43+04:00'}
        self.assertTrue(may_dispatch([previous],now,target))
        current={'status':'completed','conclusion':'success','created_at':'2026-11-14T18:01:00+04:00'}
        self.assertFalse(may_dispatch([current],now,target))
        active={'status':'in_progress','created_at':'2026-11-14T17:40:00+04:00'}
        self.assertFalse(may_dispatch([active],now,target))

    def test_addon_requires_a_current_healthy_eight_catalog_audit(self):
        target=datetime(2026,11,2,14,tzinfo=ZONE)
        health={'checkedAt':target.isoformat(),'state':'ok','catalogs':[
            {'catalogId':f'dobins_{i}','state':'ok','check':'ok','sortedNewestToOldest':True} for i in range(8)]}
        state={'lastSuccessCycle':target.isoformat(),'errors':[],'catalog_health':health}
        self.assertIsNone(addon_health_issue(state,target))
        self.assertTrue(fresh(state,'addon',target))
        degraded={'lastSuccessCycle':target.isoformat(),'errors':[],'catalog_health':{
            **health,'state':'degraded','catalogs':[dict(health['catalogs'][0]),
                {'catalogId':'dobins_ta_series','state':'catalog_release_order_mismatch','check':'ok','sortedNewestToOldest':False},
                *health['catalogs'][2:]]}}
        self.assertIn('dobins_ta_series',addon_health_issue(degraded,target))
        self.assertFalse(fresh(degraded,'addon',target))
        stale={'lastSuccessCycle':target.isoformat(),'errors':[],'catalog_health':{
            **health,'checkedAt':(target-timedelta(minutes=1)).isoformat()}}
        self.assertIn('stale',addon_health_issue(stale,target))
        self.assertFalse(fresh(stale,'addon',target))

    def test_failed_public_media_verification_still_allows_catchup_dispatch(self):
        target=datetime(2026,11,2,14,tzinfo=ZONE)
        now=datetime(2026,11,2,14,31,tzinfo=ZONE)
        state={'public_verification':{
            'backdrops':{'status':'fail','error':'Tamil centre mismatch'},
            'reels':{'status':'pass','checked_at':target.isoformat()}}}
        self.assertIn('backdrops',media_public_verification_issue(state))
        self.assertFalse(fresh(state,'media',target))
        last={'status':'completed','conclusion':'failure',
              'created_at':(now-timedelta(minutes=31)).isoformat()}
        self.assertTrue(may_dispatch([last],now,target))

    def test_stale_addon_health_still_allows_catchup_dispatch(self):
        target=datetime(2026,11,2,14,tzinfo=ZONE)
        now=datetime(2026,11,2,14,31,tzinfo=ZONE)
        health={'checkedAt':(target-timedelta(minutes=1)).isoformat(),'state':'ok','catalogs':[
            {'catalogId':f'dobins_{i}','state':'ok','check':'ok','sortedNewestToOldest':True} for i in range(8)]}
        state={'lastSuccessCycle':target.isoformat(),'errors':[],'catalog_health':health}
        self.assertIn('stale',addon_health_issue(state,target))
        self.assertFalse(fresh(state,'addon',target))
        last={'status':'completed','conclusion':'failure',
              'created_at':(now-timedelta(minutes=31)).isoformat()}
        self.assertTrue(may_dispatch([last],now,target))

    def test_no_duplicate_or_runaway_dispatch(self):
        now=datetime(2026,11,2,11,30,tzinfo=ZONE)
        self.assertFalse(may_dispatch([{'status':'in_progress','created_at':(now-timedelta(hours=2)).isoformat()}],now))
        self.assertFalse(may_dispatch([{'status':'completed','created_at':(now-timedelta(minutes=5)).isoformat()}],now))
        self.assertFalse(may_dispatch([{'status':'completed','created_at':(now-timedelta(minutes=29)).isoformat()}],now))
        self.assertTrue(may_dispatch([{'status':'completed','created_at':(now-timedelta(minutes=30)).isoformat()}],now))
        self.assertTrue(may_dispatch([{'status':'completed','created_at':(now-timedelta(minutes=50)).isoformat()}],now))

if __name__=='__main__':unittest.main()
