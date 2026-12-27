import unittest
from replica_lab import run

class ReplicaLabTests(unittest.TestCase):
    def test_failure_and_repair(self):
        r=run()
        self.assertTrue(r["verified"])
        self.assertTrue(r["below_threshold_write_blocked"])
        self.assertEqual(len(set(r["before_repair"].values())),2)
        self.assertEqual(len(set(r["after_repair"].values())),1)
