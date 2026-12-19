import unittest

from verify_independent import catalog_order_date, validate_catalog_order, validate_reel_metadata, verification_summary


class ReelOpeningVerificationTests(unittest.TestCase):
    def metadata(self, first_id):
        movies = [{"id": first_id, "name": "Mazhalai"}]
        movies.extend(
            {"id": f"tt{10000000 + index}", "name": f"Film {index}"}
            for index in range(1, 20)
        )
        return {
            "movies": movies,
            "opening_movie_id": first_id,
            "opening_selection": "catalog-order",
            "selection_policy": "catalog-order-v3",
            "opening_version": 1,
        }

    def test_tmdb_catalogue_head_is_accepted_as_reel_opening(self):
        result = validate_reel_metadata(
            self.metadata("tmdb:1822586"),
            {"id": "tmdb:1822586", "name": "Mazhalai"},
        )
        self.assertEqual(result["opening_movie_id"], "tmdb:1822586")
        self.assertEqual(result["film_count"], 20)

    def test_stale_imdb_opening_is_rejected_when_catalogue_head_is_tmdb(self):
        with self.assertRaisesRegex(AssertionError, "stale reel opening"):
            validate_reel_metadata(
                self.metadata("tt18933846"),
                {"id": "tmdb:1822586", "name": "Mazhalai"},
            )

    def test_opening_pointer_must_match_first_rendered_movie(self):
        metadata = self.metadata("tmdb:1822586")
        metadata["opening_movie_id"] = "tt18933846"
        with self.assertRaisesRegex(AssertionError, "opening_movie_id"):
            validate_reel_metadata(
                metadata,
                {"id": "tmdb:1822586", "name": "Mazhalai"},
            )

    def test_reel_must_contain_exactly_twenty_movies(self):
        metadata = self.metadata("tmdb:1822586")
        metadata["movies"].pop()
        with self.assertRaisesRegex(AssertionError, "expected 20"):
            validate_reel_metadata(
                metadata,
                {"id": "tmdb:1822586", "name": "Mazhalai"},
            )


class CatalogOrderVerificationTests(unittest.TestCase):
    def test_movie_verification_uses_canonical_later_theatrical_date(self):
        item = {
            "type": "movie",
            "releaseDate": "2026-11-09",
            "ottDate": "2026-10-09",
            "catalogSortDate": "2026-11-09",
        }
        self.assertEqual(catalog_order_date(item, "movie"), "2026-11-09")

    def test_series_verification_uses_canonical_latest_digital_date(self):
        item = {
            "type": "series",
            "releaseDate": "2026-05-10",
            "ottDate": "2026-05-10",
            "latestEpisodeReleasedAt": "2016-08-14T12:30:00+00:00",
            "catalogSortDate": "2026-05-10",
        }
        self.assertEqual(catalog_order_date(item, "series"), "2026-05-10")


class CanonicalCatalogOrderTests(unittest.TestCase):
    def test_newer_digital_release_moves_movie_ahead_on_one_timeline(self):
        source = [
            {"id": "tmdb:20261218", "type": "movie", "releaseDate": "2026-12-18",
             "catalogSortDate": "2026-12-18", "releaseKind": "digital"},
            {"id": "tt19590001", "type": "movie", "releaseDate": "1959-11-09",
             "catalogSortDate": "1959-11-09", "releaseKind": "theatrical"},
        ]
        result = validate_catalog_order(source, source, "movie", "dobins_ml_movie")
        self.assertEqual(result["order"], "canonical-newest-to-oldest-order-match")

    def test_later_ott_date_is_the_effective_movie_sort_date(self):
        theatrical_then_ott = {
            "id": "tt10000001", "type": "movie",
            "releaseDate": "2026-11-09", "catalogSortDate": "2026-12-09",
            "releaseKind": "theatrical", "ottDate": "2026-12-09",
        }
        older_theatrical = {
            "id": "tt10000002", "type": "movie",
            "releaseDate": "2026-11-30", "catalogSortDate": "2026-11-30",
            "releaseKind": "theatrical",
        }
        source = [theatrical_then_ott, older_theatrical]
        result = validate_catalog_order(source, source, "movie", "dobins_ml_movie")
        self.assertEqual(result["newest"], "2026-12-09")

    def test_public_endpoint_may_reorder_equal_date_ties(self):
        source = [
            {"id": "tt44914967", "type": "series", "name": "The Court",
             "releaseDate": "2026-12-18", "catalogSortDate": "2026-12-18"},
            {"id": "tt7084920", "type": "series", "name": "Bigg Boss Tamil",
             "releaseDate": "2026-12-18", "catalogSortDate": "2026-12-18"},
            {"id": "tt10000003", "type": "series", "name": "Older",
             "releaseDate": "2026-12-17", "catalogSortDate": "2026-12-17"},
        ]
        public = [source[1], source[0], source[2]]
        result = validate_catalog_order(public, source, "series", "dobins_ta_series")
        self.assertEqual(result["entries"], 3)

    def test_public_endpoint_still_rejects_a_newer_date_after_an_older_date(self):
        source = [
            {"id": "tt10000001", "type": "series", "name": "Newest",
             "releaseDate": "2026-12-18", "catalogSortDate": "2026-12-18"},
            {"id": "tt10000002", "type": "series", "name": "Older",
             "releaseDate": "2026-12-17", "catalogSortDate": "2026-12-17"},
        ]
        public = list(reversed(source))
        with self.assertRaisesRegex(AssertionError, "release dates are not newest-to-oldest"):
            validate_catalog_order(public, source, "series", "dobins_ta_series")


class VerificationScopeTests(unittest.TestCase):
    def test_addon_only_scope_passes_without_hiding_stale_backdrop_failure(self):
        outputs = {
            "addon": {"status": "pass"},
            "epg": {"status": "pass"},
            "backdrops": {"status": "fail"},
            "reels": {"status": "pass"},
        }
        result = verification_summary(outputs, ["addon"])
        self.assertEqual(result["summary"], {"passed": 3, "total": 4, "status": "fail"})
        self.assertEqual(
            result["scope"],
            {"outputs": ["addon"], "passed": 1, "total": 1, "status": "pass"},
        )

    def test_full_scope_still_fails_when_any_output_fails(self):
        outputs = {
            "addon": {"status": "pass"},
            "epg": {"status": "pass"},
            "backdrops": {"status": "fail"},
            "reels": {"status": "pass"},
        }
        result = verification_summary(outputs, ["addon", "epg", "backdrops", "reels"])
        self.assertEqual(result["summary"]["status"], "fail")
        self.assertEqual(result["scope"]["status"], "fail")
        self.assertEqual(result["scope"]["passed"], 3)
        self.assertEqual(result["scope"]["total"], 4)


if __name__ == "__main__":
    unittest.main()
