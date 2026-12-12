import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog_ordering import (
    catalog_sort_date,
    catalog_sort_key,
    normalize_catalog_sort_date,
    movie_catalog_sort_phase,
    series_catalog_sort_date,
)

TODAY = "2026-12-04"


class CatalogOrderingTests(unittest.TestCase):
    def test_later_digital_date_takes_precedence_over_theatrical(self):
        item = {"type": "movie", "availability": [
            {"kind": "theatrical", "date": "2026-11-20"},
            {"kind": "digital", "date": "2026-12-10"},
        ]}
        self.assertEqual(catalog_sort_date(item), "2026-12-10")

    def test_latest_theatrical_release_event_is_used_when_no_digital_date_exists(self):
        item = {"type": "movie", "availability": [
            {"kind": "theatrical", "date": "2026-12-03"},
            {"kind": "theatrical", "date": "2026-12-10"},
        ]}
        self.assertEqual(catalog_sort_date(item), "2026-12-10")

    def test_theatrical_date_wins_when_digital_date_was_earlier(self):
        item = {"type": "movie", "availability": [
            {"kind": "theatrical", "date": "2026-12-03"},
            {"kind": "digital", "date": "2026-11-28"},
        ]}
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_theatrical_movies_are_first_even_when_their_ott_date_is_future(self):
        item = {"type": "movie", "availability": [
            {"kind": "theatrical", "date": "2026-11-20"},
            {"kind": "digital", "date": "2026-12-10"},
        ]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)

    def test_theatrical_only_movie_is_first_phase(self):
        item = {"type": "movie", "releaseKind": "theatrical",
                "theatricalReleases": [{"date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)

    def test_upcoming_ott_only_movie_is_after_theatrical_and_before_released(self):
        item = {"type": "movie", "availability": [
            {"kind": "digital", "date": "2026-12-10"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 2)

    def test_already_streaming_movie_is_after_theatrical_and_upcoming(self):
        item = {"type": "movie", "availability": [
            {"kind": "digital", "date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_later_ott_event_moves_a_previously_theatrical_movie_by_its_ott_date(self):
        item = {"type": "movie", "availability": [
            {"kind": "theatrical", "date": "2026-11-20"},
            {"kind": "digital", "date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_a_newer_theatrical_event_can_move_a_title_ahead_of_an_older_ott_event(self):
        rows = [
            {"type": "movie", "name": "Later theatrical",
             "theatricalReleases": [{"date": "2026-12-12"}]},
            {"type": "movie", "name": "Earlier OTT",
             "theatricalReleaseDate": "2026-11-01", "ottDate": "2026-12-10"},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual([row["name"] for row in ordered], ["Later theatrical", "Earlier OTT"])

    def test_a_subsequent_ott_event_moves_the_same_movie_back_to_the_front(self):
        movie = {"type": "movie", "name": "Same title",
                 "theatricalReleaseDate": "2026-11-01", "ottDate": "2026-12-10"}
        other = {"type": "movie", "name": "Other", "theatricalReleaseDate": "2026-12-12"}
        self.assertEqual(catalog_sort_date(movie), "2026-12-10")
        movie["ottDate"] = "2026-12-15"
        movie["availability"] = [{"kind": "digital", "date": "2026-12-15"}]
        ordered = sorted([other, movie], key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual([row["name"] for row in ordered], ["Same title", "Other"])

    def test_first_digital_arrival_not_later_platform_addition_drives_phase_and_date(self):
        item = {"type": "movie", "availability": [
            {"kind": "digital", "date": "2026-11-20"},
            {"kind": "digital", "date": "2026-12-10"},
            {"kind": "theatrical", "date": "2026-11-01"},
        ]}
        self.assertEqual(catalog_sort_date(item), "2026-12-10")
        # A verified theatrical release keeps the title in the theatrical
        # group even after its first digital arrival.
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)

    def test_movie_order_uses_latest_release_event_across_theatrical_and_ott(self):
        rows = [
            {"type": "movie", "name": "Released OTT",
             "availability": [{"kind": "digital", "date": "2026-12-03"}]},
            {"type": "movie", "name": "Currently Theatrical",
             "availability": [{"kind": "theatrical", "date": "2026-11-20"}]},
            {"type": "movie", "name": "Upcoming OTT",
             "availability": [{"kind": "digital", "date": "2026-12-10"}]},
            {"type": "movie", "name": "Theatrical with future OTT",
             "availability": [{"kind": "theatrical", "date": "2026-11-25"},
                              {"kind": "digital", "date": "2026-12-15"}]},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual([row["name"] for row in ordered], [
            "Theatrical with future OTT", "Upcoming OTT",
            "Released OTT", "Currently Theatrical",
        ])

    def test_newest_theatrical_event_ranks_ahead_of_older_digital_event(self):
        rows = [
            {"type": "movie", "name": "Older theatrical",
             "availability": [{"kind": "theatrical", "date": "2026-11-20"}]},
            {"type": "movie", "name": "Newer theatrical",
             "availability": [{"kind": "theatrical", "date": "2026-12-03"}]},
            {"type": "movie", "name": "Released OTT",
             "availability": [{"kind": "digital", "date": "2026-12-02"}]},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual([row["name"] for row in ordered],
                         ["Newer theatrical", "Released OTT", "Older theatrical"])

    def test_latest_digital_arrival_supersedes_earlier_digital_and_theatrical_dates(self):
        item = {"type": "movie", "releaseKind": "theatrical",
                "ottDate": "2026-12-10", "availability": [
                    {"kind": "theatrical", "date": "2026-11-01"},
                    {"kind": "digital", "date": "2026-11-20"},
                    {"kind": "digital", "date": "2026-12-10"},
                ]}
        self.assertEqual(catalog_sort_date(item), "2026-12-10")
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)

    def test_normalized_movie_display_date_matches_later_theatrical_or_digital_sort_date(self):
        item = {"type": "movie", "releaseKind": "theatrical",
                "releaseDate": "2026-11-20", "releaseInfo": "2026", "ottDate": "2026-12-10",
                "availability": [
                    {"kind": "theatrical", "date": "2026-11-20"},
                    {"kind": "digital", "date": "2026-12-10"},
                ]}
        self.assertEqual(normalize_catalog_sort_date(item), "2026-12-10")
        self.assertEqual(item["releaseDate"], "2026-12-10")
        self.assertEqual(item["sourceReleaseDate"], "2026-11-20")
        self.assertEqual(item["releaseInfo"], "2026-12-10")
        self.assertEqual(item["sourceReleaseInfo"], "2026")

    def test_normalized_series_display_date_matches_latest_episode_date(self):
        item = {"type": "series", "releaseDate": "2026-09-06", "releaseInfo": "2026",
                "availability": [{"kind": "digital", "date": "2026-09-06"}],
                "latestEpisodeReleasedAt": "2026-12-03T21:30:00+00:00"}
        self.assertEqual(normalize_catalog_sort_date(item), "2026-12-03")
        self.assertEqual(item["releaseDate"], "2026-12-03")
        self.assertEqual(item["sourceReleaseDate"], "2026-09-06")
        self.assertEqual(item["releaseInfo"], "2026-12-03")
        self.assertEqual(item["sourceReleaseInfo"], "2026")

    def test_series_uses_latest_verified_episode_date_over_original_premiere(self):
        item = {
            "type": "series",
            "latestEpisodeReleasedAt": "2026-12-03T21:30:00+00:00",
            "releaseDate": "2026-12-03",
            "availability": [{"kind": "digital", "date": "2026-09-06"}],
            "ottDate": "2026-09-06",
        }
        self.assertEqual(series_catalog_sort_date(item), "2026-12-03")
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_released_episode_date_beats_a_future_episode_or_digital_schedule(self):
        item = {
            "type": "series",
            "latestEpisodeReleasedAt": "2026-12-05T21:30:00+00:00",
            "nextEpisodeReleaseAt": "2026-12-12T21:30:00+00:00",
            "availability": [{"kind": "digital", "date": "2026-12-12"}],
            "ottDate": "2026-09-06",
        }
        self.assertEqual(series_catalog_sort_date(item, TODAY), "2026-12-05")
        self.assertEqual(normalize_catalog_sort_date(item, TODAY), "2026-12-05")

    def test_later_already_released_digital_event_can_move_series_forward(self):
        item = {
            "type": "series",
            "latestEpisodeReleasedAt": "2026-12-05T21:30:00+00:00",
            "availability": [{"kind": "digital", "date": "2026-12-06"}],
        }
        self.assertEqual(series_catalog_sort_date(item, "2026-12-07"), "2026-12-06")

    def test_series_uses_latest_verified_digital_date_when_multiple_platform_dates_exist(self):
        item = {"type": "series", "availability": [
            {"kind": "digital", "date": "2026-12-03"},
            {"kind": "digital", "date": "2026-09-06"},
        ]}
        self.assertEqual(series_catalog_sort_date(item), "2026-12-03")

    def test_upcoming_series_uses_future_digital_premiere(self):
        item = {"type": "series", "releaseKind": "digital",
                "ottDate": "2026-12-18"}
        self.assertEqual(series_catalog_sort_date(item), "2026-12-18")

    def test_digital_movie_is_not_misclassified_as_theatrical_by_generic_release_date(self):
        item = {"type": "movie", "releaseKind": "digital",
                "availability": [{"kind": "digital", "date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_explicit_original_theatrical_date_keeps_movie_in_theatrical_phase(self):
        item = {"type": "movie", "releaseKind": "digital",
                "originalReleaseDate": "2026-11-20", "hasTheatricalRelease": True,
                "availability": [{"kind": "digital", "date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 3)
        self.assertEqual(catalog_sort_date(item), "2026-12-03")

    def test_unverified_original_release_date_does_not_create_theatrical_phase(self):
        item = {"type": "movie", "releaseKind": "digital",
                "originalReleaseDate": "2026-11-20",
                "availability": [{"kind": "digital", "date": "2026-12-03"}]}
        self.assertEqual(movie_catalog_sort_phase(item, TODAY), 1)

    def test_missing_dates_sort_after_dated_titles(self):
        rows = [
            {"type": "movie", "name": "Missing"},
            {"type": "movie", "name": "Dated", "releaseDate": "2026-01-01"},
        ]
        ordered = sorted(rows, key=lambda row: catalog_sort_key(row, TODAY), reverse=True)
        self.assertEqual([row["name"] for row in ordered], ["Dated", "Missing"])


if __name__ == "__main__":
    unittest.main()
