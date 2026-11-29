import unittest

from verify_independent import validate_reel_metadata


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


if __name__ == "__main__":
    unittest.main()
