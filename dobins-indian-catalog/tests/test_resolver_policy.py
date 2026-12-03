import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import alternate


class ResolverPolicyTests(unittest.TestCase):
    def test_provider_matching_change_invalidates_legacy_match_cache(self):
        self.assertEqual(alternate.POLICY, "tmdb-tvmaze-v3")
        self.assertEqual(alternate.RESOLVER_POLICY, "tmdb-imdb-tvmaze-wikidata-v9-multi-provider-title-and-source-url")


if __name__ == "__main__":
    unittest.main()
