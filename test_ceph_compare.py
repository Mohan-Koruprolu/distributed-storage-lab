import unittest
from ceph.compare import compare

def evidence(health):
    return {"observations":{"status":{"data":{"health":{"status":health},"pgmap":{"num_pgs":32}}}}}

class EvidenceTests(unittest.TestCase):
    def test_health_restored_without_integrity_claim(self):
        r=compare(evidence("HEALTH_OK"),evidence("HEALTH_WARN"),evidence("HEALTH_OK"))
        self.assertTrue(r["health_restored"])
        self.assertFalse(r["data_integrity_verified"])
    def test_missing_evidence(self):
        self.assertIsNone(compare({}, {}, {})["health_restored"])
