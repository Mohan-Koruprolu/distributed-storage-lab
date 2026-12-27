"""Illustrative quorum availability model, not a Ceph emulator."""
import argparse, json

def assess(nodes, failed, replicas, min_size):
    if not (1 <= min_size <= replicas <= nodes and 0 <= failed <= nodes):
        raise ValueError("invalid topology")
    live = nodes-failed
    return {"monitor_majority":live >= nodes//2+1,
            "replicas_remaining_lower_bound":max(0, replicas-failed),
            "replicas_remaining_upper_bound":min(replicas,live),
            "write_replica_threshold":min_size,
            "placement_needed_for_exact_result":True}

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for name in ("nodes","failed","replicas","min_size"):
        p.add_argument(name,type=int)
    a=p.parse_args()
    print(json.dumps(assess(a.nodes,a.failed,a.replicas,a.min_size),indent=2))
