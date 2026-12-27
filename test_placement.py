import unittest
from placement import assess_placement

class PlacementTests(unittest.TestCase):
    def test_different_placement(self):
        r=assess_placement(["a","b","c"],{"one":["a","b"],"two":["b","c"]},["a"],2)
        self.assertTrue(r["monitor_majority"])
        self.assertFalse(r["placement_groups"]["one"]["meets_replica_threshold"])
        self.assertTrue(r["placement_groups"]["two"]["meets_replica_threshold"])
