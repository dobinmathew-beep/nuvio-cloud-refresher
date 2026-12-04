import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import alternate
import update


def norm(value):
    import re
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


class MultiSourceLanguageTests(unittest.TestCase):
    def test_tvmaze_language_field_is_exposed_as_original_language(self):
        show = {
            "id": 77, "name": "Example Malayalam Series", "language": "Malayalam",
            "premiered": "2024-01-01", "externals": {"imdb": "tt1234567"},
            "image": {"original": "https://example.test/poster.jpg"},
            "summary": "<p>Example</p>", "genres": [], "url": "https://tvmaze.test/77"
        }
        def fake_get(url):
            if "search/shows" in url:
                return [{"show": show}]
            if "shows/77/episodes" in url:
                return []
            raise AssertionError(url)
        result = alternate.tvmaze({
            "name": "Example Malayalam Series", "language": "malayalam",
            "type": "series", "ottDate": "2026-01-01"
        }, fake_get, norm)
        self.assertEqual(result["original_language"], "malayalam")
        self.assertEqual(result["imdb_id"], "tt1234567")
        self.assertTrue(update.original_language_matches(
            {"language": "malayalam"}, result))

    def test_wikidata_original_language_requires_matching_external_id_and_type(self):
        entity = {
            "claims": {
                "P345": [{"mainsnak": {"datavalue": {"value": "tt1234567"}}}],
                "P31": [{"mainsnak": {"datavalue": {"value": {"id": "Q11424"}}}}],
                "P364": [{"mainsnak": {"datavalue": {"value": {"id": "Q36236"}}}}],
                "P577": [{"mainsnak": {"datavalue": {"value": {"time": "+2024-01-01T00:00:00Z"}}}}]
            }
        }
        def fake_get(url):
            if "wbsearchentities" in url:
                return {"search": [{"id": "Q100", "label": "Example Film"}]}
            if "EntityData/Q100" in url:
                return {"entities": {"Q100": entity}}
            raise AssertionError(url)
        result = alternate.wikidata_language(
            {"name": "Example Film", "language": "malayalam", "type": "movie", "year": "2024"},
            {"id": "tt1234567", "type": "movie"}, fake_get, norm)
        self.assertEqual(result["original_language"], "ml")
        self.assertEqual(result["wikidata_id"], "Q100")

    def test_wikidata_does_not_accept_a_different_external_identity(self):
        entity = {"claims": {
            "P345": [{"mainsnak": {"datavalue": {"value": "tt9999999"}}}],
            "P31": [{"mainsnak": {"datavalue": {"value": {"id": "Q11424"}}}}],
            "P364": [{"mainsnak": {"datavalue": {"value": {"id": "Q36236"}}}}]
        }}
        def fake_get(url):
            if "wbsearchentities" in url:
                return {"search": [{"id": "Q100", "label": "Example Film"}]}
            return {"entities": {"Q100": entity}}
        result = alternate.wikidata_language(
            {"name": "Example Film", "language": "malayalam", "type": "movie"},
            {"id": "tt1234567", "type": "movie"}, fake_get, norm)
        self.assertIsNone(result)

    def test_wikidata_maps_all_four_original_languages(self):
        expected = {"Q36236": "ml", "Q5885": "ta", "Q8097": "te", "Q1568": "hi"}
        for qid, code in expected.items():
            entity = {"claims": {
                "P345": [{"mainsnak": {"datavalue": {"value": "tt1234567"}}}],
                "P31": [{"mainsnak": {"datavalue": {"value": {"id": "Q11424"}}}}],
                "P364": [{"mainsnak": {"datavalue": {"value": {"id": qid}}}}]
            }}
            def fake_get(url):
                if "wbsearchentities" in url:
                    return {"search": [{"id": "Q100", "label": "Example Film"}]}
                return {"entities": {"Q100": entity}}
            result = alternate.wikidata_language(
                {"name": "Example Film", "language": "malayalam", "type": "movie"},
                {"id": "tt1234567", "type": "movie"}, fake_get, norm)
            self.assertEqual(result["original_language"], code)

    def test_resolver_uses_verified_tmdb_title_match_before_tvmaze_title_match(self):
        old_tvmaze, old_search = alternate.tvmaze, alternate.tmdb_search
        alternate.tvmaze = lambda *args: {"id": "tvmaze:12", "type":"series", "poster": "poster-a"}
        alternate.tmdb_search = lambda *args: {"id": "tmdb:12", "type":"movie",
                                               "poster": "poster-b",
                                               "description":"A complete TMDB description."}
        try:
            result = alternate.resolve(
                {"name": "Example", "language": "tamil", "type": "movie"},
                lambda *args: {}, norm)
        finally:
            alternate.tvmaze, alternate.tmdb_search = old_tvmaze, old_search
        self.assertEqual(result["id"], "tmdb:12")
        self.assertEqual(result["poster"], "poster-b")

    def test_explicit_wrong_language_is_not_overwritten_by_fallback(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda *args: {
            "id": "tt1234567", "original_language": "ml"
        }
        existing = {"id": "tt1234567", "type": "movie",
                    "original_language": "hi", "name": "Example"}
        try:
            result = update.enrich_original_language(
                {"language": "malayalam"}, existing)
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "hi")

    def test_expanded_source_policy_invalidates_old_match_cache(self):
        self.assertEqual(alternate.POLICY, "tmdb-tvmaze-v4-identity-bound-language-evidence")
        self.assertEqual(alternate.RESOLVER_POLICY, "tmdb-imdb-tvmaze-wikidata-v13-identity-bound-majority-consensus")

    def test_enrichment_accepts_verified_tmdb_cross_reference(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda event, meta, get, norm: {
            "id": "tmdb:123", "tmdb_id": 123, "original_language": "ta",
            "languageEvidenceSource": "TMDB original language"
        }
        try:
            result = update.enrich_original_language(
                {"language": "tamil", "sourceRecord": {"tmdbId": 123}},
                {"id": "tt1234567", "tmdb_id": 123, "type": "movie", "name": "Example"})
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "ta")
        self.assertEqual(result["languageVerificationSource"], "TMDB original language")

    def test_enrichment_rejects_wrong_tmdb_identity(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda event, meta, get, norm: {
            "id": "tmdb:999", "tmdb_id": 999, "original_language": "ta"
        }
        try:
            result = update.enrich_original_language(
                {"language": "tamil", "sourceRecord": {"tmdbId": 123}},
                {"id": "tt1234567", "tmdb_id": 123, "type": "movie", "name": "Example"})
        finally:
            update.alternate.language_evidence = original
        self.assertNotIn("original_language", result)


    def test_exclusion_ledger_lists_unpublished_titles_and_reasons_for_all_languages(self):
        languages = {
            "malayalam": ("ml", "Malayalam Example", "tt1000001"),
            "tamil": ("ta", "Tamil Example", "tt1000002"),
            "telugu": ("te", "Telugu Example", "tt1000003"),
            "hindi": ("hi", "Hindi Example", "tt1000004"),
        }
        events = []
        matches = {}
        unmatched = []
        metadata = {}
        catalogs = {}
        for language, (code, title, imdb_id) in languages.items():
            events.append({"name": title, "language": language, "type": "movie",
                           "ottDate": "2026-12-01", "platforms": ["OTT"],
                           "sources": ["source.example"]})
            matches[language + "|movie|" + update.norm(title)] = {
                "id": imdb_id, "reason": "Provider identity found but metadata is incomplete",
                "diagnostics": {"stage": "metadata_incomplete"}}
            metadata[imdb_id] = {"id": imdb_id, "type": "movie", "name": title,
                                 "_metadataMissingFields": ["poster"]}
            unmatched.append({"name": title, "language": language, "type": "movie",
                              "reason": "Provider ID resolved, but required metadata is incomplete.",
                              "metadataMissingFields": ["poster"],
                              "resolverDiagnostics": {"stage": "metadata_incomplete"}})
            catalogs["dobins_" + code + "_movie"] = []
        conflicts = [{
            "catalog": "dobins_ml_movie", "name": "Malayalam Example",
            "id": "tt1000001", "expectedLanguage": "malayalam",
            "providerOriginalLanguage": "hi",
            "reason": "Provider metadata explicitly identifies a different original language"
        }]
        ledger = update.build_exclusion_ledger(
            events, catalogs, matches, metadata, unmatched, conflicts,
            "2026-12-04T00:00:00+04:00")
        self.assertEqual(ledger["count"], 4)
        self.assertEqual(ledger["byLanguage"],
                         {"malayalam": 1, "tamil": 1, "telugu": 1, "hindi": 1})
        self.assertEqual(sum(row["reasonCategory"] == "explicit_language_conflict" for row in ledger["items"]), 1)
        self.assertTrue(all(row["reason"] and row["title"] for row in ledger["items"]))

    def test_exclusion_ledger_omits_titles_already_published(self):
        event = {"name": "Published Example", "language": "tamil", "type": "movie",
                 "ottDate": "2026-12-01"}
        match_key = "tamil|movie|" + update.norm("Published Example")
        ledger = update.build_exclusion_ledger(
            [event], {"dobins_ta_movie": [{"id": "tt1000005"}]},
            {match_key: {"id": "tt1000005"}}, {}, [], [], "now")
        self.assertEqual(ledger["count"], 0)


    def test_exclusion_ledger_reports_previous_catalog_entries_not_rediscovered(self):
        old = {"id": "tt1000006", "type": "movie", "name": "Former Catalog Title",
               "releaseDate": "2025-01-01", "sources": ["old-source.example"]}
        ledger = update.build_exclusion_ledger(
            [], {"dobins_te_movie": []}, {}, {}, [], [], "now",
            {"dobins_te_movie": [old]})
        self.assertEqual(ledger["count"], 1)
        row = ledger["items"][0]
        self.assertEqual(row["title"], "Former Catalog Title")
        self.assertEqual(row["reasonCategory"], "metadata_missing")
        self.assertEqual(row["origin"], "previous_catalog_snapshot")


    def test_explicit_language_conflict_requires_two_independent_provider_families(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda *args: {
            "id": "tt1234567", "original_language": "ml",
            "languageEvidenceSources": ["TMDB"]
        }
        existing = {"id": "tt1234567", "type": "movie", "name": "Example",
                    "original_language": "hi"}
        try:
            result = update.enrich_original_language(
                {"language": "malayalam"}, existing)
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "hi")

    def test_explicit_language_conflict_is_corrected_by_two_independent_sources(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "ml",
            "languageEvidenceSources": ["TMDB", "Wikidata"],
            "languageEvidenceSource": "TMDB and Wikidata consensus"
        }
        existing = {"id": "tt1234567", "type": "movie", "name": "Example",
                    "original_language": "en"}
        try:
            result = update.enrich_original_language(
                {"language": "malayalam"}, existing)
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "ml")
        self.assertEqual(result["languageConflictResolution"]["corroboratingProviders"],
                         ["TMDB", "Wikidata"])


    def test_language_evidence_passes_resolved_ids_to_all_provider_lookups(self):
        originals = (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
                     alternate.wikidata_language)
        seen = {}
        def tvmaze(event, get, normalize):
            seen["tvmaze"] = dict(event["sourceRecord"])
            return {"id": "tt1234567", "imdb_id": "tt1234567",
                    "original_language": "ml", "metadataSource": "TVmaze exact ID"}
        def tmdb(event, get, normalize, enforce_language=True):
            seen["tmdb"] = dict(event["sourceRecord"])
            seen["tmdb_enforce_language"] = enforce_language
            return {"id": "tmdb:123", "tmdb_id": 123, "imdb_id": "tt1234567",
                    "original_language": "ml", "metadataSource": "TMDB detail"}
        def search(event, get, normalize, enforce_language=True):
            seen["search"] = dict(event["sourceRecord"])
            return None
        alternate.tvmaze, alternate.tmdb, alternate.tmdb_search = tvmaze, tmdb, search
        alternate.wikidata_language = lambda *args: None
        try:
            result = alternate.language_evidence(
                {"name": "Example", "language": "malayalam", "type": "series",
                 "ottDate": "2026-12-04", "sourceRecord": {}},
                {"id": "tt1234567", "imdb_id": "tt1234567",
                 "tmdb_id": 123, "tvmaze_id": 77}, lambda *args: {}, norm)
        finally:
            (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
             alternate.wikidata_language) = originals
        for provider in ("tvmaze", "tmdb", "search"):
            self.assertEqual(seen[provider]["imdbId"], "tt1234567")
            self.assertEqual(seen[provider]["tmdbId"], 123)
            self.assertEqual(seen[provider]["tvmazeId"], 77)
        self.assertEqual(result["languageEvidenceSources"], ["TMDB", "TVmaze"])
        self.assertFalse(seen["tmdb_enforce_language"])

    def test_two_provider_consensus_overrides_one_conflicting_provider(self):
        originals = (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
                     alternate.wikidata_language)
        alternate.tvmaze = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "en", "metadataSource": "TVmaze exact ID"}
        alternate.tmdb = lambda *args: {
            "id": "tmdb:123", "tmdb_id": 123, "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "TMDB detail"}
        alternate.tmdb_search = lambda *args: {
            "id": "tmdb:123", "tmdb_id": 123, "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "TMDB title search"}
        alternate.wikidata_language = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "Wikidata P364"}
        try:
            result = alternate.language_evidence(
                {"name": "Example", "language": "hindi", "type": "series",
                 "ottDate": "2026-12-04", "sourceRecord": {}},
                {"id": "tt1234567", "imdb_id": "tt1234567", "tmdb_id": 123},
                lambda *args: {}, norm)
        finally:
            (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
             alternate.wikidata_language) = originals
        self.assertEqual(result["original_language"], "hi")
        self.assertEqual(result["languageEvidenceSources"], ["TMDB", "Wikidata"])
        self.assertEqual(result["languageEvidenceProviderCount"], 2)

    def test_two_conflicting_single_provider_votes_do_not_create_consensus(self):
        originals = (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
                     alternate.wikidata_language)
        alternate.tvmaze = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "en", "metadataSource": "TVmaze exact ID"}
        alternate.tmdb = lambda *args: {
            "id": "tmdb:123", "tmdb_id": 123, "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "TMDB detail"}
        alternate.tmdb_search = lambda *args: None
        alternate.wikidata_language = lambda *args: None
        try:
            result = alternate.language_evidence(
                {"name": "Example", "language": "hindi", "type": "series",
                 "ottDate": "2026-12-04", "sourceRecord": {}},
                {"id": "tt1234567", "imdb_id": "tt1234567", "tmdb_id": 123},
                lambda *args: {}, norm)
        finally:
            (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
             alternate.wikidata_language) = originals
        self.assertIsNone(result)


    def test_two_provider_consensus_can_override_a_conflicting_tmdb_value(self):
        originals = (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
                     alternate.wikidata_language)
        alternate.tvmaze = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "TVmaze exact ID"}
        alternate.tmdb = lambda *args: {
            "id": "tmdb:123", "tmdb_id": 123, "imdb_id": "tt1234567",
            "original_language": "en", "metadataSource": "TMDB detail"}
        alternate.tmdb_search = lambda *args: None
        alternate.wikidata_language = lambda *args: {
            "id": "tt1234567", "imdb_id": "tt1234567",
            "original_language": "hi", "metadataSource": "Wikidata P364"}
        try:
            result = alternate.language_evidence(
                {"name": "Example", "language": "hindi", "type": "series",
                 "ottDate": "2026-12-04", "sourceRecord": {}},
                {"id": "tt1234567", "imdb_id": "tt1234567", "tmdb_id": 123},
                lambda *args: {}, norm)
        finally:
            (alternate.tvmaze, alternate.tmdb, alternate.tmdb_search,
             alternate.wikidata_language) = originals
        self.assertEqual(result["original_language"], "hi")
        self.assertEqual(result["languageEvidenceSources"], ["TVmaze", "Wikidata"])


    def test_language_enrichment_accepts_exact_tvmaze_identity_without_imdb_alias(self):
        original = update.alternate.language_evidence
        update.alternate.language_evidence = lambda *args: {
            "id": "tvmaze:77", "tvmaze_id": 77,
            "original_language": "ml",
            "languageEvidenceSources": ["TMDB", "Wikidata"]
        }
        existing = {"id": "tt1234567", "type": "series", "name": "Example",
                    "tvmaze_id": 77, "original_language": "en"}
        try:
            result = update.enrich_original_language(
                {"language": "malayalam", "type": "series"}, existing)
        finally:
            update.alternate.language_evidence = original
        self.assertEqual(result["original_language"], "ml")


if __name__ == "__main__":
    unittest.main()
