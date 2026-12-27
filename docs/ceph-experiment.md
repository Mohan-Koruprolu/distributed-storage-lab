# Ceph evidence and recovery experiment

Requires an existing disposable Ceph cluster and authorized CLI credentials. Never perform failure injection on production or valuable data.

Collect a baseline with python3 ceph/collect.py --output baseline.json. Verify the cluster is healthy before any fault. With the lab operator, select a single redundant OSD and use the deployment-specific controlled stop procedure. Collect during and after recovery into separate files. Restore the OSD immediately if unexpected degradation occurs.

Record Ceph version, topology, pool replica size and min_size, placement group states, client latency, recovery time and checksum verification of synthetic test data. Inspect and redact cluster identifiers and host details before publishing evidence.

The Python placement model is illustrative only. Real Ceph cluster results have not been obtained.
