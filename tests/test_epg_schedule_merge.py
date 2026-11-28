import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epg'))
from schedule_merge import merge_choices

class ScheduleMergeTests(unittest.TestCase):
    def setUp(self):
        self.t = datetime(2026, 11, 29, tzinfo=timezone.utc)
    def programme(self, title):
        return ET.Element('programme', title=title)
    def test_primary_provider_wins_overlaps_and_secondary_fills_gaps(self):
        primary = [
            (self.t, self.t + timedelta(hours=1), self.programme('primary-1')),
            (self.t + timedelta(hours=2), self.t + timedelta(hours=3), self.programme('primary-2')),
        ]
        secondary = [
            (self.t + timedelta(minutes=30), self.t + timedelta(minutes=90), self.programme('overlap')),
            (self.t + timedelta(hours=1), self.t + timedelta(hours=2), self.programme('gap-fill')),
            (self.t + timedelta(hours=3), self.t + timedelta(hours=4), self.programme('tail-fill')),
        ]
        choices = [
            ((True, 120, self.t + timedelta(hours=3), 0, 2), 'primary.xml', 'p1', 'exact', primary, 0),
            ((False, 90, self.t + timedelta(hours=4), 0, 3), 'secondary.xml', 's1', 'alias', secondary, 0),
        ]
        winner, merged, used, skipped = merge_choices(choices)
        self.assertEqual(winner[1], 'primary.xml')
        self.assertEqual([x[2].get('title') for x in merged], ['primary-1', 'gap-fill', 'primary-2', 'tail-fill'])
        self.assertEqual(used, {'primary.xml': 2, 'secondary.xml': 2})
        self.assertEqual(skipped, {'secondary.xml': 1})
    def test_no_secondary_overlap_is_added(self):
        one = [(self.t, self.t + timedelta(hours=1), self.programme('same'))]
        choices = [
            ((True, 1, self.t + timedelta(hours=1), 0, 1), 'a', '1', 'exact', one, 0),
            ((False, 1, self.t + timedelta(hours=1), 0, 1), 'b', '2', 'exact', one, 0),
        ]
        _, merged, used, skipped = merge_choices(choices)
        self.assertEqual(len(merged), 1)
        self.assertEqual(used, {'a': 1})
        self.assertEqual(skipped, {'b': 1})

if __name__ == '__main__':
    unittest.main()
