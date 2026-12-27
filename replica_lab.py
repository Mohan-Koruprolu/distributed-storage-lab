"""Bounded file-backed replica experiment, separate from Ceph.
Models fail-stop nodes; not a distributed consensus protocol.
"""
import hashlib
import json
import os
import tempfile
from pathlib import Path

class ReplicaLab:
    def __init__(self, root, nodes=("a","b","c"), min_size=2):
        self.root=Path(root)
        self.nodes=tuple(nodes)
        if not 1<=min_size<=len(set(nodes)) or len(set(nodes))!=len(nodes):
            raise ValueError("invalid topology")
        self.min_size=min_size
        self.failed=set()
        for node in nodes:
            (self.root/node).mkdir()
    def write(self,data):
        live=[n for n in self.nodes if n not in self.failed]
        if len(live)<self.min_size:
            return False
        for node in live:
            target=self.root/node/"object"
            temp=target.with_suffix(".tmp")
            with temp.open("wb") as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            os.replace(temp,target)
        return True
    def checksums(self):
        return {n:hashlib.sha256((self.root/n/"object").read_bytes()).hexdigest()
                for n in self.nodes if n not in self.failed and (self.root/n/"object").exists()}
    def repair(self, expected):
        source=next((n for n,d in self.checksums().items() if d==expected),None)
        if source is None:
            raise RuntimeError("no replica with expected checksum")
        data=(self.root/source/"object").read_bytes()
        if not self.write(data):
            raise RuntimeError("insufficient replicas for repair")
        return self.checksums()

def run():
    with tempfile.TemporaryDirectory() as tmp:
        lab=ReplicaLab(tmp)
        assert lab.write(b"version one")
        lab.failed.add("a")
        assert lab.write(b"version two")
        expected=hashlib.sha256(b"version two").hexdigest()
        degraded=lab.checksums()
        lab.failed.add("b")
        blocked=not lab.write(b"must not commit")
        lab.failed.clear()
        stale=lab.checksums()
        recovered=lab.repair(expected)
        return {"degraded":degraded,"below_threshold_write_blocked":blocked,"before_repair":stale,
                "after_repair":recovered,"verified":blocked and len(recovered)==3 and set(recovered.values())=={expected},
                "scope":"local file-backed fail-stop model; not Ceph"}

if __name__=="__main__":
    r=run()
    print(json.dumps(r,indent=2))
    raise SystemExit(0 if r["verified"] else 1)
