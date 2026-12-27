"""Explicit replica-placement model, not a Ceph simulator."""
import json
import argparse

def assess_placement(monitors, placement, failed, min_size):
    monitors=set(monitors)
    failed=set(failed)
    if not monitors or min_size < 1:
        raise ValueError("invalid topology")
    quorum=len(monitors-failed)>len(monitors)//2
    groups={}
    for pg,nodes in placement.items():
        nodes=set(nodes)
        if not nodes:
            raise ValueError("empty replica set")
        remaining=len(nodes-failed)
        groups[pg]={"remaining":remaining,"degraded":remaining<len(nodes),
                    "meets_replica_threshold":remaining>=min_size}
    return {"monitor_majority":quorum,"placement_groups":groups}

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("topology")
    a=p.parse_args()
    with open(a.topology) as f:
        print(json.dumps(assess_placement(**json.load(f)),indent=2))
