import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import update

class ImdbMatchingTests(unittest.TestCase):
    def setUp(self):
        self.original_get = update.get

    def tearDown(self):
        update.get = self.original_get

    def test_episode_suffix_is_removed_before_imdb_lookup(self):
        seen = []
        def fake_get(url):
            seen.append(url)
            return {"d": [{
                "id": "tt1234567", "l": "Nindu Noorella Saavasam",
                "qid": "tvSeries", "y": 2020,
                "i": {"imageUrl": "https://example.test/poster.jpg"}
            }]}
        update.get = fake_get
        result = update.suggestion({
            "name": "Nindu Noorella Saavasam (Episode 885)",
            "language": "telugu", "type": "series", "ottDate": "2026-05-12"
        })
        self.assertEqual(result["id"], "tt1234567")
        self.assertTrue(any("Nindu%20Noorella%20Saavasam" in url for url in seen))

    def test_season_suffix_variant_finds_parent_series(self):
        def fake_get(url):
            if "Koffee%20with%20Karan%209" in url:
                return {"d": []}
            return {"d": [{"id": "tt0445883", "l": "Koffee with Karan",
                           "qid": "tvSeries", "y": 2004}]}
        update.get = fake_get
        result = update.suggestion({
            "name": "Koffee with Karan 9", "language": "hindi",
            "type": "series", "ottDate": "2026-10-28"
        })
        self.assertEqual(result["id"], "tt0445883")

    def test_wrong_imdb_type_is_never_accepted(self):
        update.get = lambda url: {"d": [{"id": "tt1234567", "l": "Example",
                                        "qid": "movie", "y": 2025}]}
        self.assertIsNone(update.suggestion({
            "name": "Example", "language": "tamil", "type": "series",
            "ottDate": "2026-01-01"
        }))

    def test_ambiguous_same_name_imdb_results_are_held_back(self):
        update.get = lambda url: {"d": [
            {"id": "tt1234567", "l": "Pyaar", "qid": "movie", "y": 2024},
            {"id": "tt7654321", "l": "Pyaar", "qid": "movie", "y": 2025}
        ]}
        self.assertIsNone(update.suggestion({
            "name": "Pyaar", "language": "hindi", "type": "movie",
            "ottDate": "2026-11-13"
        }))

    def test_missing_year_strings_do_not_crash_imdb_matching(self):
        update.get = lambda url: {"d": [{
            "id": "tt1234567", "l": "Example Film", "qid": "movie",
            "y": "None"
        }]}
        result = update.suggestion({
            "name": "Example Film", "language": "hindi", "type": "movie",
            "year": "None", "ottDate": "2026-11-20"
        })
        self.assertEqual(result["id"], "tt1234567")
        self.assertEqual(update._year_int("None"), 0)
        self.assertEqual(update._year_int("2024-05-12"), 2024)

    def test_year_suffixed_source_title_uses_verified_provider_override(self):
        event = {"name": "I'm Game (2026)", "language": "malayalam",
                 "type": "movie", "ottDate": "2026-11-06"}
        original = update.alternate.tmdb
        update.alternate.tmdb = lambda e, get, norm: {
            "id": "tmdb:1250502", "type": "movie", "name": "I'm Game",
            "poster": "poster.jpg", "description": "A complete verified synopsis for this feature film.",
            "releaseInfo": "2026", "genres": ["Drama"]}
        try:
            update.apply_verified_overrides([event])
        finally:
            update.alternate.tmdb = original
        self.assertEqual(event["_verifiedImdbId"], "tt34284946")
        self.assertEqual(event["sourceRecord"]["tmdbId"], 1250502)
        self.assertEqual(event["_verifiedMetadata"]["id"], "tmdb:1250502")

    def test_imdb_id_filter_accepts_real_title_ids(self):
        self.assertTrue(update.is_imdb_id("tt1234567"))
        self.assertFalse(update.is_imdb_id("tmdb:123"))
        self.assertFalse(update.is_imdb_id("tt-not-an-id"))

    def test_missing_cinemeta_language_is_enriched_from_exact_verified_record(self):
        event = {"language": "malayalam", "type": "movie", "name": "Example"}
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda e, meta, get, norm: {
            "id": "tt1234567", "type": "movie", "original_language": "ml",
            "metadataSource": "TMDB verified detail page"
        }
        try:
            result = update.enrich_original_language(event, {
                "id": "tt1234567", "type": "movie", "name": "Example",
                "description": "A film", "poster": "https://example.test/poster.jpg"
            })
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "ml")
        self.assertEqual(result["languageVerificationSource"], "TMDB verified detail page")

    def test_language_enrichment_rejects_a_different_identity(self):
        event = {"language": "malayalam", "type": "movie", "name": "Example"}
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda e, meta, get, norm: {
            "id": "tt7654321", "type": "movie", "original_language": "ml"
        }
        try:
            result = update.enrich_original_language(event, {
                "id": "tt1234567", "type": "movie", "name": "Example"
            })
        finally:
            update.alternate.language_evidence = original
        self.assertNotIn("original_language", result)

    def test_candidate_index_cache_expires_after_two_hours(self):
        from datetime import datetime, timezone, timedelta
        now = datetime.now(timezone.utc)
        self.assertTrue(update.candidate_cache_fresh(
            {"_updatedAt": (now - timedelta(minutes=90)).isoformat()}, now))
        self.assertFalse(update.candidate_cache_fresh(
            {"_updatedAt": (now - timedelta(hours=3)).isoformat()}, now))
        self.assertFalse(update.candidate_cache_fresh({}, now))

    def test_original_language_is_checked_before_catalog_assignment(self):
        event = {"language": "telugu"}
        self.assertTrue(update.original_language_matches(event, {"original_language": "te"}))
        self.assertTrue(update.original_language_matches(event, {"original_language": "telugu"}))
        self.assertFalse(update.original_language_matches(event, {"original_language": "en"}))
        self.assertFalse(update.original_language_matches(event, {}))

    def test_missing_original_language_is_diagnostic_not_catalog_rejection(self):
        key = update.alternate.key("movie", "tt1234567")
        catalogs = {"dobins_ml_movie": [{"id": "tt1234567", "name": "Example"}]}
        metadata = {key: {"id": "tt1234567", "type": "movie", "name": "Example",
                          "poster": "poster.jpg", "description": "A complete verified synopsis with enough metadata detail.", "releaseInfo":"2026", "genres":["Drama"], "_partial": False}}
        summary, errors = update.validate_malayalam_catalogs(catalogs, metadata)
        self.assertEqual(errors, [])
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["missingOriginalLanguageField"], 1)

    def test_conflicting_original_language_is_diagnostic_not_catalog_rejection(self):
        key = update.alternate.key("movie", "tt1234567")
        catalogs = {"dobins_ml_movie": [{"id": "tt1234567", "name": "Example"}]}
        metadata = {key: {"id": "tt1234567", "type": "movie", "name": "Example",
                          "poster": "poster.jpg", "description": "A complete verified synopsis with enough metadata detail.",
                          "releaseInfo":"2026", "genres":["Drama"], "original_language": "hi", "_partial": False}}
        summary, errors = update.validate_malayalam_catalogs(catalogs, metadata)
        self.assertEqual(len(errors), 1)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["languageConflicts"], 1)
        self.assertIn("Explicit original-language conflict", errors[0]["reason"])

    def test_explicit_language_conflicts_are_rejected_in_all_eight_catalogs(self):
        catalogs = {}
        metadata = {}
        for language, code in update.LANGS.items():
            for typ in ("movie", "series"):
                mid = f"tt{len(metadata) + 1234567}"
                cid = f"dobins_{code}_{typ}"
                catalogs[cid] = [{"id": mid, "name": "Wrong-language collision"}]
                metadata[mid] = {
                    "id": mid, "type": typ, "name": "Wrong-language collision",
                    "poster": "poster.jpg",
                    "description": "A complete verified synopsis for the regression case.",
                    "releaseInfo": "2026", "genres": ["Drama"],
                    "original_language": "en", "_partial": False
                }
        summary, errors = update.validate_malayalam_catalogs(catalogs, metadata)
        self.assertEqual(summary["checked"], 8)
        self.assertEqual(summary["languageConflicts"], 8)
        self.assertEqual(summary["failed"], 8)
        self.assertEqual(len(errors), 8)

    def test_law_and_order_uses_the_verified_malayalam_ids_not_the_1953_western(self):
        event = {"name": "Law and Order", "language": "malayalam",
                 "type": "movie", "ottDate": "2026-12-11"}
        update.apply_verified_overrides([event])
        self.assertEqual(event["name"], "L&O: Law and Order")
        self.assertEqual(event["_verifiedImdbId"], "tt43625955")
        self.assertEqual(event["sourceRecord"]["tmdbId"], 1588472)

if __name__ == "__main__":
    unittest.main()
