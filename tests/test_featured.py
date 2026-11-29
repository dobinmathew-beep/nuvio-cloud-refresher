import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from featured import first_valid, valid, valid_id, valid_center_id, valid_backdrop_center_id

class FeaturedSelectionTests(unittest.TestCase):
    def test_backdrop_and_reel_opening_share_tmdb_eligibility(self):
        self.assertTrue(valid_id('tt1234567')); self.assertTrue(valid_id('tmdb:1822586'))
        self.assertTrue(valid_center_id('tt18933846')); self.assertTrue(valid_center_id('tmdb:1822586'))
        self.assertTrue(valid_backdrop_center_id('tmdb:1822586'))
        self.assertTrue(valid_center_id('tmdb:1822586||Mazhalai||2026||movie'))
        self.assertFalse(valid_center_id('ir:promo-unlock'))
        self.assertFalse(valid_backdrop_center_id('ir:promo-unlock'))
    def test_first_eligible_catalogue_movie_preserves_source_order(self):
        metas=[
            {'id':'tt900','type':'series','poster':'series.jpg','name':'Series'},
            {'id':'tt901','type':'movie','poster':None,'name':'No poster'},
            {'id':'tt902','type':'movie','poster':'promo.jpg','name':'OTT Releases promo'},
            {'id':'tmdb:1822586||Mazhalai||2026||movie','type':'movie','poster':'first.jpg','name':'Mazhalai'},
            {'id':'tt18933846','type':'movie','poster':'later.jpg','name':'Nooru Kodi Vaanavil'}]
        self.assertEqual(first_valid(metas,'tamil')['id'].split('||',1)[0],'tmdb:1822586')
    def test_tmdb_only_catalog_can_supply_backdrop_centre(self):
        self.assertEqual(first_valid([{'id':'tmdb:1822586','type':'movie','poster':'p.jpg','name':'Mazhalai'}])['id'],'tmdb:1822586')
    def test_tmdb_composite_movie_is_eligible(self):
        self.assertTrue(valid({'id':'tmdb:1822586||Mazhalai||2026||movie','type':'movie','poster':'p.jpg','name':'Mazhalai'},'tamil'))
    def test_promotional_non_movie_and_missing_poster_entries_are_skipped(self):
        self.assertIsNone(first_valid([
            {'id':'ir:promo-unlock','type':'movie','poster':'p.jpg','name':'Hindi Dubbed Catalog'},
            {'id':'tmdb:123','type':'series','poster':'p.jpg','name':'Series'},
            {'id':'tt124','type':'movie','poster':None,'name':'No poster'},
            {'id':'tt125','type':'movie','poster':'p.jpg','name':'OTT Releases promo'}]))
    def test_invalid_or_missing_identity_is_not_guessed(self):
        self.assertIsNone(first_valid([
            {'id':'ir:promo-unlock','type':'movie','poster':'p.jpg','name':'Promotional unlock'},
            {'id':'tt999','type':'series','poster':'x.jpg','name':'Series'},
            {'id':'tt998','type':'movie','poster':'x.jpg','name':'Hindi Dubbed promo'}]))
if __name__=='__main__':unittest.main()
