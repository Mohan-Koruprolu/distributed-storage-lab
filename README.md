# Distributed Storage Lab

**[Engineering handbook: beginner to expert, architecture diagrams, runbooks and interview guide](docs/engineering-handbook.md)**

AI-assisted storage availability, evidence collection and integrity experiments. Local models are explicitly distinct from real Ceph.

```sh
python3 quorum.py 3 1 3 2
python3 replica_lab.py
python3 -m unittest discover -v
```

The file-backed experiment writes three replicas, simulates fail-stop nodes, checks writes below the minimum threshold are blocked, detects stale data, and repairs from a known-good checksum. It models local files, not distributed consensus or crash-consistent multi-node transactions.

## Real Ceph experiment

The [MicroCeph CI workflow](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions/workflows/microceph.yml) provisions a disposable hosted runner with three loop-backed OSDs, tests object integrity around logical OSD removal and restoration, and reports time to clean placement. [Run 52087621862](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions/runs/52087621862) failed: the script expected degraded/undersized PGs, but observed active+clean+remapped PGs after marking an OSD out. Full during/after integrity validation is incomplete; see the handbook for the investigation. One machine with three OSDs is not a three-host cluster.

For a separate authorized lab cluster, use the read-only `ceph/collect.py` and `ceph/compare.py` tools to capture health and placement-group observations; health alone does not prove object integrity. Review and redact any identifiers before publishing.

Setup reference: [Canonical MicroCeph single-node guide](https://canonical.com/ceph/docs/stable/snap/how-to/single-node/).

[CI](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions) · [Experiment notes](docs/ceph-experiment.md)
