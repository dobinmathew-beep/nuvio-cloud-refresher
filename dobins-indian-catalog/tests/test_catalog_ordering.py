import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog_ordering import series_catalog_sort_date


class SeriesCatalogOrderingTests(unittest.TestCase):
    def test_latest_verified_episode_takes_precedence(self):
        item = {
            "latestEpisodeReleasedAt": "2026-12-01T21:30:00+00:00",
            "releaseDate": "2026-12-17",
            "ottDate": "2024-09-06",
        }
        self.assertEqual(series_catalog_sort_date(item), "2026-12-01")

    def test_source_release_date_precedes_original_ott_date_when_no_episode_date(self):
        item = {
            "latestEpisodeReleasedAt": None,
            "releaseDate": "2026-12-17",
            "ottDate": "2024-09-06",
        }
        self.assertEqual(series_catalog_sort_date(item), "2026-12-17")

    def test_ott_date_is_the_final_fallback(self):
        self.assertEqual(
            series_catalog_sort_date({"releaseDate": None, "ottDate": "2026-11-28"}),
            "2026-11-28",
        )

    def test_missing_dates_remain_missing(self):
        self.assertEqual(series_catalog_sort_date({}), "")


if __name__ == "__main__":
    unittest.main()
