import unittest
from quorum import assess

class QuorumTests(unittest.TestCase):
    def test_one_failure(self):
        r=assess(3,1,3,2)
        self.assertTrue(r["monitor_majority"])
        self.assertEqual(r["replicas_remaining_lower_bound"],2)
    def test_two_failures(self):
        self.assertFalse(assess(3,2,3,2)["monitor_majority"])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            assess(3,4,3,2)
