"""Compare captured Ceph health evidence without asserting recovery from missing data."""
import argparse
import json

def summarize(bundle):
    observation=bundle.get("observations",{}).get("status",{})
    status=observation.get("data") or {}
    pgmap=status.get("pgmap",{})
    return {"health":status.get("health",{}).get("status"),
            "pg_count":pgmap.get("num_pgs"),
            "pg_states":pgmap.get("pgs_by_state"),
            "degraded_objects":pgmap.get("degraded_objects")}

def compare(before,during,after):
    baseline,incident,recovery=map(summarize,(before,during,after))
    return {"baseline":baseline,"incident":incident,"recovery":recovery,
            "health_restored":None if not baseline["health"] or not recovery["health"]
            else baseline["health"]==recovery["health"],
            "data_integrity_verified":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("captures",nargs=3)
    args=p.parse_args()
    data=[]
    for path in args.captures:
        with open(path) as f:
            data.append(json.load(f))
    print(json.dumps(compare(*data),indent=2))
