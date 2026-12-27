# Distributed Storage Lab | Engineering handbook

[Repository](../README.md) · [Experiment notes](ceph-experiment.md) · [CI](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions)

**Purpose:** understand availability, replica placement, integrity and recovery using an executable local model and separate real Ceph experiment. AI-assisted engineering lab. The local model is not Ceph and a single-host MicroCeph cluster is not a distributed failure-domain test.

## 1. Beginner: core storage concepts

A file is a name and metadata associated with data blocks; an object is addressed by an object identifier. Block storage presents a virtual disk, file storage a directory hierarchy and object storage an object API. Replication stores multiple copies of data. Availability means operations can be served; durability is the probability data survives faults; consistency describes which versions readers observe. These properties are distinct.

A checksum detects changed content; it is not encryption or proof that a version is the latest. A quorum is a threshold of participants required for a decision. A majority of three is two; losing two prevents a majority. Replica count and monitor quorum are distinct: healthy monitors do not guarantee every data object is accessible.

In Ceph, monitors (MON) maintain authoritative cluster maps and quorum; the manager (MGR) provides management and metrics; object storage daemons (OSDs) store objects, replicate and recover data. Pools define replication rules, size and min_size. Objects map to placement groups (PGs), then CRUSH maps PGs onto OSDs according to topology and rules. Size is desired replicas; min_size is the minimum replica condition for I/O, subject to peering and cluster state. It is not a promise that every write will succeed whenever that many disks are reachable.

## 2. Learning path and architecture

| Level | Goal |
|---|---|
| Beginner | Define objects, replicas, quorum, PG and checksum |
| Intermediate | Predict failures and run local replica repair |
| Advanced | Capture and compare Ceph status, understand PG states and recovery |
| Expert | Distinguish models from actual evidence; reason about failure domains, consistency and validation |

```mermaid
flowchart TB
    O["Operator"] --> Q["quorum.py: replica bounds"]
    O --> P["placement.py: explicit replica sets"]
    O --> L["replica_lab.py: file-backed model"]
    L --> A["Node a directory"]
    L --> B["Node b directory"]
    L --> C["Node c directory"]
    O --> E["ceph/collect.py: read-only CLI commands"]
    E --> CL["Existing authorized Ceph cluster"]
    E --> J["Evidence JSON: before/during/after"]
    J --> R["ceph/compare.py"]
    R --> H["Health and PG comparisons"]
    CI["Hosted CI"] --> MC["scripts/microceph-lab.sh"]
    MC --> S["Separate disposable single-host cluster"]
```

| Module | Inputs | Output / boundary |
|---|---|---|
| quorum.py | nodes, failed, replicas, min_size | Monitor majority and lower/upper replica bounds |
| placement.py | monitors, placement mapping, failed list, min_size | Remaining replicas, degraded flag and threshold per group |
| replica_lab.py | Fixed bounded temporary-file experiment | Checksums, rejected write, repair verification |
| ceph/collect.py | Authorized CLI, unique output filename | Timestamped command observations, errors and JSON |
| ceph/compare.py | Three captured bundles | Health and PG summary; data_integrity_verified remains false |
| scripts/microceph-lab.sh | Fresh GitHub-hosted VM | Real cluster experiment, log and checksum assertions |

### Model mathematics

For N nodes, F failed nodes, R replicas and M minimum size, monitor majority in the simplified one-MON-per-node model requires N-F >= floor(N/2)+1. Replica count lies between max(0,R-F) and min(R,N-F); exact count depends on placement. Example N=5, F=2, R=3: surviving replicas can range from one to three. With min_size=2, the global count cannot determine whether a particular PG can serve I/O.

```mermaid
flowchart LR
    PG1["PG 1: a,b"] --> A["a: failed"]
    PG1 --> B["b: live"]
    PG2["PG 2: b,c"] --> B
    PG2 --> C["c: live"]
    B --> P["PG 1: 1 replica, PG 2: 2 replicas"]
```

The same failure affects groups differently. With min_size 2 the first group fails the replica threshold and the second meets it. The explicit placement model assumes one replica per listed node and ignores peering/CRUSH dynamics.

## 3. Intermediate: run the model and integrity experiment

Python 3.10+; no elevated privileges, no real cluster required.

```bash
python3 quorum.py 3 1 3 2
python3 replica_lab.py
python3 -m unittest discover -v
```

For an explicit model, save this as topology.json:

```json
{"monitors":["a","b","c"],"placement":{"p1":["a","b"],"p2":["b","c"]},"failed":["a"],"min_size":2}
```

Then run python3 placement.py topology.json.

### File-backed recovery sequence

```mermaid
sequenceDiagram
    participant L as ReplicaLab
    participant A as Directory a
    participant B as Directory b
    participant C as Directory c
    L->>A: Write version one
    L->>B: Write version one
    L->>C: Write version one
    Note over A: Mark failed in model
    L->>B: Write version two
    L->>C: Write version two
    Note over B: Mark second node failed
    L->>L: Reject write below min_size=2
    Note over A,C: Clear failed set
    L->>L: Inspect stale and current SHA-256
    L->>A: Repair from expected checksum
    L->>B: Repair
    L->>C: Repair
    L->>L: Verify all three hashes match
```

The write uses a temporary file, flush/fsync and os.replace per node. This models atomic replacement of one file on a local filesystem, not atomic distributed commit; directory fsync and multi-node crash semantics are not modeled. Failure is a set membership flag, not a real stopped server. The expected hash is supplied by the experiment oracle. A real system must derive authoritative versions through its protocol. The unit test verifies two distinct hashes before repair, one afterward and rejection of writes below threshold. [Passed Python CI](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions/runs/52087621872).

## 4. Advanced: real Ceph architecture and data path

```mermaid
flowchart TB
    C["RADOS client"] --> M["MON: maps and authentication"]
    M --> C
    C --> CR["Object to PG to CRUSH placement"]
    CR --> P["Primary OSD"]
    P --> S["Replica OSD"]
    P --> T["Replica OSD"]
    P --> ACK["Protocol acknowledgement"]
    ACK --> C
    G["MGR: metrics and management"] -.-> M
    G -.-> P
```

This is a conceptual replicated Ceph path, not a diagram of the local Python model. Actual acknowledgement and peering rules depend on configuration, release and state.

```mermaid
flowchart TB
    subgraph Runner["One hosted runner; shared host failure domain"]
      MON["MON + MGR"]
      O0["OSD 0 / loop-backed disk"]
      O1["OSD 1 / loop-backed disk"]
      O2["OSD 2 / loop-backed disk"]
      R["RADOS test client"]
      R --> MON
      R --> O0
      R --> O1
      R --> O2
    end
```

The real MicroCeph script provisions three loop-backed 2G OSDs, creates a lab pool with size 3/min_size 2 using an OSD-level CRUSH rule, writes a synthetic object, reads it and logically marks one OSD out. It then intends to observe a degraded state, verify the object, mark the OSD in, wait for clean placement and compare hashes. The script is guarded for fresh GitHub-hosted VMs; do not execute it on a production host or valuable data. One host and one monitor cannot demonstrate monitor quorum or host-level resilience. An OSD marked out can still be up.

### Real result: a failed assumption in the experiment

The [MicroCeph run 52087621862](https://github.com/Mohan-Koruprolu/distributed-storage-lab/actions/runs/52087621862) failed. The job log showed three OSDs up, two in, PGs active+clean+remapped, and objects misplaced; the script was waiting only for degraded or undersized states. It timed out before completing the during/after object checks. The cluster also warned about a pool without an application enabled. This is an observed incomplete experiment, not evidence of lost data or successful full recovery.

```mermaid
stateDiagram-v2
    [*] --> Baseline
    Baseline --> MarkedOut: OSD out
    MarkedOut --> Remapped: Observed active+clean+remapped
    Remapped --> Timeout: Predicate expected degraded or undersized
    Timeout --> [*]: Workflow failure and cleanup
```

A stronger test must explicitly distinguish up/in, acting/up sets, remapped/misplaced and degraded/undersized. It should record target-pool PGs, verify reads with a timeout during a confirmed state, restore membership and verify final placement and checksums. If actual daemon failure is the goal, design a separate safe test in a disposable environment rather than treating logical out as daemon down. This handbook documents the failure; it does not change the script or claim a repaired run.

## 5. Observability and troubleshooting

For an existing authorized disposable cluster (with ceph CLI already configured):

```bash
python3 ceph/collect.py --output baseline.json
# Obtain during.json and after.json during a controlled lab experiment.
python3 ceph/compare.py baseline.json during.json after.json
```

Collector executes status, health detail, osd tree and pg stat with JSON output and a 30-second command timeout. It preserves exit code, decoded data or error; creates a new output file rather than overwriting. No remote credentials are requested. Comparator extracts status.health.status and PG summary fields; matching health strings do not establish repair or data integrity.

| Signal | Meaning / next check |
|---|---|
| HEALTH_WARN | Read health detail; warning may be configuration, not data loss |
| OSD down vs out | Process/reachability vs membership in placement |
| active+clean | PG active and replicas considered clean |
| remapped | Current mapping differs from desired mapping |
| degraded | Objects lack desired replicas |
| undersized | PG has fewer acting replicas than configured size |
| peering | OSDs reconcile authoritative PG history before serving |
| slow ops | Examine OSD latency, disk/network, recovery load |
| no quorum | Inspect MON membership and reachability; do not infer data loss |

Collect timestamps, release, pool/CRUSH rule, PG state, observed client I/O, object hashes and cleanup. Redact hostnames, addresses and identifiers where appropriate. A production failure investigation would also measure latency and throughput distributions under recovery; those benchmarks are not implemented.

## 6. Expert: defend the design

- Why not equate majority with data availability? Monitor quorum concerns cluster-map consensus; PG availability concerns data placement and authoritative history.
- Why use OSD failure domain for this one-host lab? Three OSDs on one host cannot satisfy three distinct hosts. OSD-level replication permits a lab experiment but sacrifices host-failure protection.
- How does a checksum help? Compare expected bytes across copies and before/after; it cannot independently decide the newest valid version.
- What is the difference between rebalance and recovery? Movement to desired placement versus reconstructing missing/unhealthy copies; both may overlap.
- What would improve rigor? Multi-host failure domains, explicit target PGs, controlled fault/restoration, independent checksums, latency and recovery timing with repeats, and tests that distinguish tool failures from cluster failures.
- What is not proven? Real Ceph integrity under the complete removal/restoration scenario, distributed crash consistency, monitor quorum loss, or production durability.

### Interview demo

Predict two different PG outcomes, execute replica_lab.py and explain the stale hash, then open the failed real Ceph run. Describe the incorrect assertion and a safer experiment design. An honest failed experiment with good causal analysis is more valuable than a fabricated success.

### References

- [Ceph architecture](https://docs.ceph.com/en/latest/architecture/)
- [Placement group states](https://docs.ceph.com/en/latest/rados/operations/pg-states/)
- [Pool configuration](https://docs.ceph.com/en/latest/rados/operations/pools/)
- [MicroCeph single-node setup](https://canonical.com/ceph/docs/stable/snap/how-to/single-node/)
