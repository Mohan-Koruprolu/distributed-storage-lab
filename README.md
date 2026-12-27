# Distributed Storage Lab

AI-assisted distributed storage investigations: illustrative replica/quorum models and read-only Ceph evidence tooling. The models are not Ceph emulators.

```sh
python3 quorum.py 3 1 3 2
python3 placement.py topology.json
python3 -m unittest discover -v
```

For placement.py, supply JSON with monitors (list), placement (mapping of group names to lists of nodes), failed (list), and min_size (integer). The results report replica thresholds, not actual Ceph I/O availability.

## Existing disposable Ceph cluster

```sh
python3 ceph/collect.py --output baseline.json
python3 ceph/compare.py baseline.json during.json after.json
```

Capture the other two files during and after an operator-controlled experiment. Compare health and placement-group information; equal health status does not prove data integrity. Review and redact cluster identifiers before sharing.

[CI](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions) verifies models and mocked collector behavior. No live Ceph cluster, recovery measurements or data-integrity results have been verified.
