#!/usr/bin/env bash
set -euo pipefail
# Only run on the fresh GitHub-hosted VM, never on an existing cluster.
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
if snap list microceph >/dev/null 2>&1; then
  echo "Refusing to use pre-existing MicroCeph installation" >&2; exit 1
fi
work=$(mktemp -d)
cleanup() { sudo snap remove microceph --purge >/dev/null 2>&1 || true; rm -rf "$work"; }
trap cleanup EXIT
sudo apt-get update
sudo apt-get install -y ceph-common
sudo snap install microceph
sudo microceph cluster bootstrap
sudo microceph disk add loop,2G,3
c() { sudo microceph.ceph "$@"; }
r() { sudo rados -c /var/snap/microceph/current/conf/ceph.conf -k /var/snap/microceph/current/conf/ceph.client.admin.keyring -p linuxrx-lab "$@"; }
c osd crush rule create-replicated lab-osd default osd
c osd pool create linuxrx-lab 8 8 replicated lab-osd
c osd pool set linuxrx-lab size 3
c osd pool set linuxrx-lab min_size 2
wait_state() {
  for i in $(seq 1 60); do
    if c pg ls-by-pool linuxrx-lab -f json | python3 -c 'import json,sys; d=json.load(sys.stdin); p=d if isinstance(d,list) else d.get("pg_stats",[]); target=sys.argv[1]; states=[x["state"] for x in p]; print(states); sys.exit(0 if states and (all(s=="active+clean" for s in states) if target=="clean" else any("degraded" in s or "undersized" in s for s in states)) else 1)' "$1"; then return 0; fi
    sleep 3
  done
  c status
  return 1
}
wait_state clean
printf 'Ceph integrity probe\n' > "$work/original"
r put object "$work/original"
r get object "$work/before"
cmp "$work/original" "$work/before"
c status
osd=$(c osd ls -f json | python3 -c 'import sys,json; print(json.load(sys.stdin)[0])')
# Logical removal from placement, not a physical host failure.
c osd out "$osd"
wait_state degraded
c status
r get object "$work/during"
cmp "$work/original" "$work/during"
start=$(date +%s)
c osd in "$osd"
wait_state clean
echo "Time to clean placement: $(($(date +%s)-start)) seconds"
r get object "$work/after"
cmp "$work/original" "$work/after"
sha256sum "$work/original" "$work/before" "$work/during" "$work/after"
c status
