"""Read-only evidence bundle from an existing authorized Ceph test cluster."""
import argparse, json, subprocess, time

def collect():
    result={}
    for command in (["ceph","status","-f","json"],["ceph","health","detail","-f","json"],["ceph","osd","tree","-f","json"],["ceph","pg","stat","-f","json"]):
        key=" ".join(command[1:-2])
        try:
            p=subprocess.run(command,capture_output=True,text=True,timeout=30)
            result[key]={"exit_code":p.returncode,"data":json.loads(p.stdout) if p.returncode==0 else None,"error":p.stderr}
        except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
            result[key]={"error":str(exc)}
    return {"timestamp":time.time(),"observations":result}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    with open(args.output,"x") as f:
        json.dump(collect(),f,indent=2)
