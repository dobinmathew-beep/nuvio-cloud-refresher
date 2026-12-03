import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from verify_independent import backdrops, first_catalog_movie, validate_catalog_order, validate_catalog_order


class IndependentAddonOrderingTests(unittest.TestCase):
    def test_canonical_series_order_is_accepted(self):
        rows = [
            {"id": "new-episode", "latestEpisodeReleasedAt": "2026-12-02T00:00:00Z", "releaseDate": "2026-11-01"},
            {"id": "ott-release", "releaseDate": "2026-12-01"},
            {"id": "older", "ottDate": "2026-11-30"},
        ]
        result = validate_catalog_order(rows, rows, "series", "dobins_ta_series")
        self.assertEqual(result["entries"], 3)
        self.assertEqual(result["order"], "release-dates-match")

    def test_same_day_public_reordering_is_allowed_but_dates_must_descend(self):
        source = [
            {"id": "madam", "releaseDate": "2026-12-03"},
            {"id": "heart", "releaseDate": "2026-12-03"},
            {"id": "older", "releaseDate": "2026-11-30"},
        ]
        public = [source[1], source[0], source[2]]
        result = validate_catalog_order(public, source, "series", "dobins_ta_series")
        self.assertEqual(result["order"], "release-dates-match")

    def test_unsorted_canonical_snapshot_fails_closed(self):
        rows = [
            {"id": "older", "releaseDate": "2026-11-30"},
            {"id": "newer", "releaseDate": "2026-12-03"},
        ]
        with self.assertRaisesRegex(AssertionError, "not newest-to-oldest"):
            validate_catalog_order(rows, rows, "series", "dobins_hi_series")

    def test_movie_order_uses_ott_date_before_original_release_date(self):
        rows = [
            {"id": "digital", "ottDate": "2026-12-03", "releaseDate": "2020-01-01"},
            {"id": "older", "releaseDate": "2026-11-30"},
        ]
        result = validate_catalog_order(rows, rows, "movie", "dobins_hi_movie")
        self.assertEqual(result["newest"], "2026-12-03")


class IndependentAddonOrderingTests(unittest.TestCase):
    def test_canonical_series_order_is_accepted(self):
        rows = [
            {"id": "new-episode", "latestEpisodeReleasedAt": "2026-12-02T00:00:00Z", "releaseDate": "2026-11-01"},
            {"id": "ott-release", "releaseDate": "2026-12-01"},
            {"id": "older", "ottDate": "2026-11-30"},
        ]
        result = validate_catalog_order(rows, rows, "series", "dobins_ta_series")
        self.assertEqual(result["entries"], 3)
        self.assertEqual(result["order"], "release-dates-match")

    def test_same_day_public_reordering_is_allowed_but_dates_must_descend(self):
        source = [
            {"id": "madam", "releaseDate": "2026-12-03"},
            {"id": "heart", "releaseDate": "2026-12-03"},
            {"id": "older", "releaseDate": "2026-11-30"},
        ]
        public = [source[1], source[0], source[2]]
        result = validate_catalog_order(public, source, "series", "dobins_ta_series")
        self.assertEqual(result["order"], "release-dates-match")

    def test_unsorted_canonical_snapshot_fails_closed(self):
        rows = [
            {"id": "older", "releaseDate": "2026-11-30"},
            {"id": "newer", "releaseDate": "2026-12-03"},
        ]
        with self.assertRaisesRegex(AssertionError, "not newest-to-oldest"):
            validate_catalog_order(rows, rows, "series", "dobins_hi_series")

    def test_movie_order_uses_ott_date_before_original_release_date(self):
        rows = [
            {"id": "digital", "ottDate": "2026-12-03", "releaseDate": "2020-01-01"},
            {"id": "older", "releaseDate": "2026-11-30"},
        ]
        result = validate_catalog_order(rows, rows, "movie", "dobins_hi_movie")
        self.assertEqual(result["newest"], "2026-12-03")


class IndependentBackdropPolicyTests(unittest.TestCase):
    def test_first_tmdb_movie_precedes_later_imdb_movie_in_raw_catalog_order(self):
        metas = [
            {"id": "ir:promo-unlock", "type": "movie", "poster": "promo.jpg", "name": "Hindi Dubbed Catalog"},
            {
                "id": "tmdb:1822586||Mazhalai||2026||movie",
                "type": "movie",
                "poster": "mazhalai.jpg",
                "name": "Mazhalai",
            },
            {"id": "tt18933846", "type": "movie", "poster": "nooru.jpg", "name": "Nooru Kodi Vaanavil"},
            {"id": "tt39239818", "type": "movie", "poster": "haiku.jpg", "name": "Haiku"},
        ]
        self.assertEqual(
            first_catalog_movie(metas),
            {"id": "tmdb:1822586", "name": "Mazhalai"},
        )

    def test_catalog_order_is_preserved_for_imdb_entries(self):
        metas = [
            {"id": "tt9000001", "type": "movie", "poster": "first.jpg", "name": "First"},
            {"id": "tt9000002", "type": "movie", "poster": "second.jpg", "name": "Second"},
        ]
        self.assertEqual(first_catalog_movie(metas)["id"], "tt9000001")

    def test_tmdb_only_catalog_can_supply_backdrop_centre(self):
        metas = [
            {"id": "tmdb:1822586", "type": "movie", "poster": "mazhalai.jpg", "name": "Mazhalai"},
            {"id": "tmdb:1806311", "type": "movie", "poster": "thedal.jpg", "name": "THEDAL"},
        ]
        self.assertEqual(
            first_catalog_movie(metas),
            {"id": "tmdb:1822586", "name": "Mazhalai"},
        )

    def test_promotional_non_movie_and_missing_poster_entries_are_skipped(self):
        metas = [
            {"id": "ir:promo-unlock", "type": "movie", "poster": "promo.jpg", "name": "Hindi Dubbed Catalog"},
            {"id": "tmdb:123", "type": "series", "poster": "series.jpg", "name": "Series"},
            {"id": "tt1234567", "type": "movie", "poster": None, "name": "No poster"},
            {"id": "tt7654321", "type": "movie", "poster": "promo.jpg", "name": "OTT Releases promo"},
            {"id": "tt9000001", "type": "movie", "poster": "valid.jpg", "name": "Valid Movie"},
        ]
        self.assertEqual(
            first_catalog_movie(metas),
            {"id": "tt9000001", "name": "Valid Movie"},
        )

    def test_no_poster_backed_real_movie_fails_closed(self):
        metas = [
            {"id": "ir:promo-unlock", "type": "movie", "poster": "promo.jpg", "name": "Promotional unlock"},
            {"id": "tmdb:123", "type": "series", "poster": "series.jpg", "name": "Series"},
            {"id": "tt1234567", "type": "movie", "poster": None, "name": "No poster"},
        ]
        with self.assertRaises(AssertionError):
            first_catalog_movie(metas)


    def test_raw_catalog_comparison_runs_even_when_legacy_backdrop_check_fails(self):
        summary = {
            "statuses": 160,
            "images": 16,
            "errors": [{"status": "tamil/movies/wall", "error": "stale centre"}],
        }
        completed = SimpleNamespace(
            returncode=1,
            stdout="SUMMARY " + json.dumps(summary) + "\n",
            stderr="legacy backdrop check failed",
        )
        heads = {
            "hi": {"id": "tt37200939", "name": "Parivarik ManuRanjan", "type": "movie", "poster": "hi.jpg"},
            "ta": {"id": "tmdb:1822586||Mazhalai||2026||movie", "name": "Mazhalai", "type": "movie", "poster": "ta.jpg"},
            "ml": {"id": "tt41944351", "name": "Madhurame Jeevitham", "type": "movie", "poster": "ml.jpg"},
            "te": {"id": "tt33044571", "name": "Aakasamlo Oka Tara", "type": "movie", "poster": "te.jpg"},
        }

        def fake_json(url):
            if "/catalog/movie/" in url:
                code = url.rsplit("/", 1)[1].split(".", 1)[0]
                return {"metas": [heads[code]]}
            if "/status/" in url:
                route = url.split("/status/", 1)[1].split("?", 1)[0].split("/")
                lang = route[0]
                head = first_catalog_movie([heads[{"hindi": "hi", "tamil": "ta", "malayalam": "ml", "telugu": "te"}[lang]]])
                actual_id = "tt18933846" if lang == "tamil" else head["id"]
                return {
                    "centerMovie": {
                        "id": actual_id,
                        "selection": "catalog-order",
                        "catalogRank": 0,
                    },
                    "renderVersion": "catalog-head-v2",
                }
            raise AssertionError("Unexpected URL: " + url)

        with patch("verify_independent.subprocess.run", return_value=completed), patch(
            "verify_independent.js", side_effect=fake_json
        ):
            result = backdrops()

        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["raw_catalog_heads"]["tamil"]["id"], "tmdb:1822586")
        self.assertEqual(result["centre_layouts_checked"], 120)
        self.assertEqual(len(result["centre_failures"]), 30)
        self.assertIn("tmdb:1822586", result["centre_failures"][0]["error"])
        self.assertIn("tt18933846", result["centre_failures"][0]["error"])
        self.assertEqual(result["base_errors"], summary["errors"])

if __name__ == "__main__":
    unittest.main()
