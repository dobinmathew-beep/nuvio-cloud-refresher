import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog_ordering import (
    catalog_sort_date,
    catalog_sort_key,
    movie_catalog_sort_phase,
    series_catalog_sort_date,
)


TODAY = "2026-12-04"


class CatalogOrderingTests(unittest.TestCase):
    def test_later_digital_date_takes_precedence_over_theatrical(self):
        item = {
            "type": "movie",
            "availability": [
                {"kind": "theatrical", "date": "2026-11-20"},
                {"kind": "digital", "date": "2026-12-04"},
            ],
        }
        self.assertEqual(catalog_sort_date(item), "2026-12-04")

    def test_first_theatrical_date_is_used_when_no_digital_date_exists(self):
        item = {
            "type": "movie",
            "availability": [
                {"kind": "theatrical", "date": "2026-12-03"},
                {"kind": "theatrical", "date": "2026-12-10"},
            ],
        }
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_theatrical_date_wins_when_digital_date_was_earlier(self):
        item = {
            "type": "movie",
            "availability": [
                {"kind": "theatrical", "date": "2026-12-03"},
                {"kind": "digital", "date": "2026-11-28"},
            ],
        }
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_movie_uses_ott_date_when_release_kind_is_digital(self):
        self.assertEqual(
            catalog_sort_date({"type": "movie", "releaseKind": "digital", "ottDate": "2026-12-04"}),
            "2026-12-04",
        )

    def test_theatrical_only_movie_is_pre_digital(self):
        item = {
            "type": "movie",
            "releaseKind": "theatrical",
            "theatricalReleases": [{"date": "2026-12-03"}],
        }
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_future_ott_movie_is_pre_digital(self):
        item = {
            "type": "movie",
            "availability": [{"kind": "digital", "date": "2026-12-10"}],
        }
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_already_available_ott_movie_is_after_pre_digital_movies(self):
        item = {
            "type": "movie",
            "availability": [{"kind": "digital", "date": "2026-12-03"}],
        }
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 0)

    def test_any_past_verified_digital_date_means_already_released(self):
        item = {
            "type": "movie",
            "availability": [
                {"kind": "digital", "date": "2026-11-30"},
                {"kind": "digital", "date": "2026-12-10"},
            ],
        }
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 0)

    def test_series_uses_latest_verified_episode_or_digital_date(self):
        item = {
            "type": "series",
            "latestEpisodeReleasedAt": "2026-12-01T21:30:00+00:00",
            "availability": [{"kind": "digital", "date": "2026-12-03"}],
            "releaseDate": "2026-12-17",
            "ottDate": "2024-09-06",
        }
        self.assertEqual(series_catalog_sort_date(item), "2026-12-17")
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_series_digital_date_uses_newest_available_episode(self):
        item = {
            "type": "series",
            "latestEpisodeReleasedAt": "2026-12-01",
            "availability": [{"kind": "digital", "date": "2026-12-03"}],
        }
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_movie_phase_precedes_date_across_all_movie_entries(self):
        rows = [
            {"type": "movie", "name": "Released OTT", "availability": [{"kind": "digital", "date": "2026-12-03"}]},
            {"type": "movie", "name": "Currently Theatrical", "availability": [{"kind": "theatrical", "date": "2026-11-20"}]},
            {"type": "movie", "name": "Upcoming OTT", "availability": [{"kind": "digital", "date": "2026-12-10"}]},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual(
            [row["name"] for row in ordered],
            ["Upcoming OTT", "Currently Theatrical", "Released OTT"],
        )

    def test_newest_first_inside_each_movie_phase(self):
        rows = [
            {"type": "movie", "name": "Older theatrical", "availability": [{"kind": "theatrical", "date": "2026-11-20"}]},
            {"type": "movie", "name": "Newer theatrical", "availability": [{"kind": "theatrical", "date": "2026-12-03"}]},
            {"type": "movie", "name": "Released OTT", "availability": [{"kind": "digital", "date": "2026-12-02"}]},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual(
            [row["name"] for row in ordered],
            ["Newer theatrical", "Older theatrical", "Released OTT"],
        )

    def test_missing_dates_sort_after_dated_titles(self):
        rows = [
            {"type": "movie", "name": "Missing"},
            {"type": "movie", "name": "Dated", "originalReleaseDate": "2026-01-01"},
        ]
        self.assertEqual(
            [row["name"] for row in sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)],
            ["Dated", "Missing"],
        )


if __name__ == "__main__":
    unittest.main()
