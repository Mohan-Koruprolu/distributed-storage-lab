import unittest
from unittest.mock import patch
from subprocess import CompletedProcess, TimeoutExpired
from ceph.collect import collect

class CollectTests(unittest.TestCase):
    @patch("ceph.collect.subprocess.run")
    def test_success_and_missing_command(self,run):
        run.side_effect=[CompletedProcess([],0,'{"health":{"status":"HEALTH_OK"}}',''),
                         CompletedProcess([],1,'','not authorized'),
                         FileNotFoundError("ceph"),
                         TimeoutExpired("ceph",30)]
        r=collect()["observations"]
        self.assertEqual(r["status"]["data"]["health"]["status"],"HEALTH_OK")
        self.assertEqual(r["health detail"]["exit_code"],1)
        self.assertIn("error",r["osd tree"])
        self.assertIn("error",r["pg stat"])
