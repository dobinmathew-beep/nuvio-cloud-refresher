import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import update


class MetadataCacheMergeTests(unittest.TestCase):
    def test_partial_same_identity_provider_result_preserves_complete_cached_fields(self):
        cached = {
            "id": "tt50986623",
            "type": "series",
            "name": "Octopus",
            "poster": "https://img.example/cached.jpg",
            "description": "A previously verified synopsis for the exact same series identity.",
            "releaseInfo": "2026",
            "genres": ["Thriller", "Mystery"],
            "videos": [{"id": "tt50986623:1:1", "season": 1, "episode": 1}],
            "_partial": False,
            "_metadataMissingFields": ["description"],
        }
        fresh = {
            "id": "tt50986623",
            "type": "series",
            "name": "Octopus",
            "poster": "https://img.example/fresh.jpg",
            "description": "",
            "releaseInfo": "2026",
            "genres": [],
            "videos": [],
            "metadataSource": "https://www.tvmaze.com/shows/96118/octopus",
            "_partial": True,
            "_metadataMissingFields": ["description"],
        }

        merged = update.merge_same_identity_metadata(cached, fresh)

        self.assertEqual(merged["id"], "tt50986623")
        self.assertEqual(merged["type"], "series")
        self.assertEqual(merged["poster"], "https://img.example/fresh.jpg")
        self.assertEqual(merged["description"], cached["description"])
        self.assertEqual(merged["genres"], cached["genres"])
        self.assertEqual(merged["videos"], cached["videos"])
        self.assertTrue(update.metadata_is_complete(merged, "series"))
        self.assertFalse(merged["_partial"])
        self.assertNotIn("_metadataMissingFields", merged)

    def test_different_identity_never_inherits_cached_metadata(self):
        cached = {
            "id": "tt50986623",
            "type": "series",
            "name": "Octopus",
            "poster": "https://img.example/cached.jpg",
            "description": "A previously verified synopsis for another identity.",
            "releaseInfo": "2026",
            "genres": ["Thriller"],
            "videos": [{"id": "tt50986623:1:1"}],
        }
        fresh = {
            "id": "tt60000001",
            "type": "series",
            "name": "Different series",
            "poster": "https://img.example/fresh.jpg",
            "description": "",
            "_partial": True,
        }

        merged = update.merge_same_identity_metadata(cached, fresh)

        self.assertEqual(merged, fresh)
        self.assertEqual(merged["id"], "tt60000001")
        self.assertEqual(merged["description"], "")

    def test_different_media_type_never_inherits_cached_metadata(self):
        cached = {
            "id": "tt50986623",
            "type": "series",
            "name": "Octopus",
            "description": "A series synopsis that must not be reused for a movie.",
        }
        fresh = {
            "id": "tt50986623",
            "type": "movie",
            "name": "Octopus",
            "description": "",
        }

        merged = update.merge_same_identity_metadata(cached, fresh)

        self.assertEqual(merged, fresh)
        self.assertEqual(merged["type"], "movie")
        self.assertEqual(merged["description"], "")


if __name__ == "__main__":
    unittest.main()
