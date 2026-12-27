import json, subprocess, sys, tempfile, unittest
from pathlib import Path

class PlacementCLI(unittest.TestCase):
    def test_asymmetric_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"topology.json"
            path.write_text(json.dumps({"monitors":["a","b","c"],"placement":{"p1":["a","b"],"p2":["b","c"]},"failed":["a"],"min_size":2}))
            data=json.loads(subprocess.check_output([sys.executable,"placement.py",str(path)],text=True,timeout=10))
        self.assertTrue(data["monitor_majority"])
        self.assertFalse(data["placement_groups"]["p1"]["meets_replica_threshold"])
        self.assertTrue(data["placement_groups"]["p2"]["meets_replica_threshold"])
