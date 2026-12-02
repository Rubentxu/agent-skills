#!/usr/bin/env python3
"""Optional Linux resource snapshot, read only. No monitoring daemon or allocation."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import time


def read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None


def integer(raw):
    try:
        value = int(raw)
        return value if value >= 0 else None
    except (ValueError, TypeError):
        return None


def pressure(path):
    raw = read(path)
    if raw is None:
        return None
    result = {}
    for line in raw.splitlines():
        parts = line.split()
        if not parts or parts[0] not in {"some", "full"}:
            continue
        try:
            values = dict(item.split("=", 1) for item in parts[1:])
            avg = float(values["avg10"])
            total = integer(values["total"])
            if math.isfinite(avg) and 0 <= avg <= 100 and total is not None:
                result[parts[0]] = {"avg10": avg, "totalUs": total}
        except (ValueError, KeyError):
            continue
    return result or None


def counters(path):
    raw = read(path)
    if raw is None:
        return None
    result = {}
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) == 2:
            value = integer(parts[1])
            if value is not None:
                result[parts[0]] = value
    return result or None


def mem_available(proc):
    raw = read(proc / "meminfo") or ""
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] == "MemAvailable:" and parts[2] == "kB":
            value = integer(parts[1])
            return None if value is None else value * 1024
    return None


def cgroup_path(proc, root, explicit):
    if not root.is_dir() or not (root / "cgroup.controllers").is_file():
        return None
    if explicit is None:
        raw = read(proc / "self/cgroup") or ""
        relative = next((line[3:] for line in raw.splitlines() if line.startswith("0::")), None)
        if relative is None or ".." in Path(relative).parts:
            return None
        candidate = root / relative.lstrip("/")
    else:
        candidate = Path(explicit)
    candidate = candidate.resolve()
    return candidate if candidate.is_relative_to(root) and candidate.is_dir() else None


def snapshot(proc=Path("/proc"), root=Path("/sys/fs/cgroup"), explicit=None):
    """Observe host and exact visible cgroup, not unrelated process RSS."""
    root = root.resolve()
    target = cgroup_path(proc, root, explicit)
    host_mem = mem_available(proc)
    host_psi = {k: pressure(proc / "pressure" / k) for k in ("cpu", "memory", "io")}
    result = {"schemaVersion": 1, "observedMonotonicMs": time.monotonic_ns() // 1_000_000,
              "hostMemAvailableBytes": host_mem, "hostPressure": host_psi,
              "hostCpuCount": os.cpu_count(), "cgroup": None,
              "effectiveMemAvailableBytes": None, "visibleCpuQuota": None,
              "scope": "unknown", "pressure": "UNKNOWN"}
    if target is None:
        return result
    cgroup = {"path": str(target), "pressure": {k: pressure(target / (k + ".pressure"))
                                                for k in ("cpu", "memory", "io")},
              "memoryCurrentBytes": integer(read(target / "memory.current")),
              "memoryEvents": counters(target / "memory.events"),
              "cpuStat": counters(target / "cpu.stat"),
              "cpuSetEffective": read(target / "cpuset.cpus.effective")}
    headroom, quotas = [], []
    mem_known, quota_known = host_mem is not None, True
    # Ancestors can cap capacity even if the leaf says max.
    for path in (target, *target.parents):
        if not path.is_relative_to(root):
            break
        limit = read(path / "memory.max")
        current = integer(read(path / "memory.current"))
        if limit != "max":
            maximum = integer(limit)
            if maximum is None or current is None:
                # The root cgroup may not expose controller files. Only
                # non-root missing limits are unknown, not unlimited.
                if path != root:
                    mem_known = False
            else:
                headroom.append(max(0, maximum - current))
        raw_quota = read(path / "cpu.max")
        if raw_quota is None:
            if path != root:
                quota_known = False
        else:
            parts = raw_quota.split()
            if len(parts) != 2:
                quota_known = False
            elif parts[0] != "max":
                q, period = map(integer, parts)
                if q is None or not period:
                    quota_known = False
                else:
                    quotas.append(q / period)
        if path == root:
            break
    result.update(cgroup=cgroup, scope="explicit-cgroup" if explicit else "observer-cgroup",
                  effectiveMemAvailableBytes=min([host_mem, *headroom]) if mem_known else None,
                  visibleCpuQuota=min(quotas) if quotas and quota_known else None)
    if explicit is None and hasattr(os, "sched_getaffinity"):
        try:
            result["observerAffinityCpuCount"] = len(os.sched_getaffinity(0))
        except OSError:
            result["observerAffinityCpuCount"] = None
    return result


def classify(sample, busy, saturated, critical_mib):
    """Apply operator-chosen thresholds, not universal hardware assumptions."""
    if not (math.isfinite(busy) and math.isfinite(saturated)
            and 0 <= busy < saturated <= 100 and critical_mib >= 0):
        raise ValueError("invalid resource thresholds")
    memory = sample["effectiveMemAvailableBytes"]
    if memory is not None and memory <= critical_mib * 1024 * 1024:
        return "CRITICAL"
    observed = []
    groups = [sample["hostPressure"]]
    if sample["cgroup"] is not None:
        groups.append(sample["cgroup"]["pressure"])
    for group in groups:
        for metric in ("cpu", "memory", "io"):
            if group.get(metric) and "some" in group[metric]:
                observed.append(group[metric]["some"]["avg10"])
    if observed and max(observed) >= saturated:
        return "SATURATED"
    if observed and max(observed) >= busy:
        return "BUSY"
    if memory is None or len(groups) != 2 or len(observed) != 6:
        return "UNKNOWN"
    return "HEALTHY"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cgroup", help="observed absolute path under the visible cgroup v2 mount")
    parser.add_argument("--busy-psi", type=float)
    parser.add_argument("--saturated-psi", type=float)
    parser.add_argument("--critical-headroom-mib", type=int)
    args = parser.parse_args()
    thresholds = (args.busy_psi, args.saturated_psi, args.critical_headroom_mib)
    if any(v is not None for v in thresholds) and not all(v is not None for v in thresholds):
        parser.error("supply all three operator-chosen thresholds or none")
    result = snapshot(explicit=args.cgroup)
    if all(v is not None for v in thresholds):
        try:
            result["pressure"] = classify(result, *thresholds)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
