#!/usr/bin/env python3
"""Bounded read-only prerequisites; no installs, secret values or arbitrary probes."""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
from pathlib import Path
import shutil
import socket
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def contained(root, relative):
    require(isinstance(relative, str) and relative and not Path(relative).is_absolute(),
            "relative path required")
    require(".." not in Path(relative).parts, "parent traversal forbidden")
    p = (root / relative).resolve()
    require(p.is_relative_to(root), "path escapes project")
    return p


def probe(root, spec, deadline_ms, *, environ=None):
    """Return observations only. An absent/unknown required probe cannot pass."""
    root = Path(root).resolve(strict=True)
    require(root.is_dir(), "project directory required")
    require(isinstance(spec, dict) and set(spec) <= {"tools", "files", "env", "tcp", "minFreeBytes"},
            "unknown prerequisite fields")
    env = os.environ if environ is None else environ
    results = []
    def add(kind, label, check):
        if time.monotonic_ns() // 1_000_000 >= deadline_ms:
            status = "UNKNOWN"
        else:
            try:
                status = "READY" if check() else "BLOCKED"
            except OSError:
                status = "BLOCKED"
        results.append({"kind": kind, "id": label, "status": status})
    for key in ("tools", "files", "env", "tcp"):
        require(isinstance(spec.get(key, []), list) and len(spec.get(key, [])) <= 128,
                "invalid prerequisite inventory")
    for i, tool in enumerate(spec.get("tools", [])):
        require(isinstance(tool, str) and tool and not any(c in tool for c in "/\\\x00"),
                "tool must be a PATH name")
        add("tool", i, lambda: shutil.which(tool, path=env.get("PATH", "")) is not None)
    for i, item in enumerate(spec.get("files", [])):
        require(isinstance(item, dict) and set(item) == {"path", "kind"}
                and item["kind"] in {"file", "directory", "executable"}, "invalid file prerequisite")
        p = contained(root, item["path"])
        add("file", i, lambda: (p.is_dir() if item["kind"] == "directory" else
                               p.is_file() and os.access(p, os.X_OK if item["kind"] == "executable" else os.R_OK)))
    for i, name in enumerate(spec.get("env", [])):
        require(isinstance(name, str) and name.isidentifier(), "invalid environment name")
        add("env", i, lambda: bool(env.get(name)))
    if "minFreeBytes" in spec:
        need = spec["minFreeBytes"]
        require(type(need) is int and need >= 0, "invalid disk requirement")
        add("disk", 0, lambda: shutil.disk_usage(root).free >= need)
    for i, endpoint in enumerate(spec.get("tcp", [])):
        require(isinstance(endpoint, dict) and set(endpoint) == {"ip", "port"}, "invalid TCP prerequisite")
        ip = ipaddress.ip_address(endpoint["ip"])
        port = endpoint["port"]
        require(type(port) is int and 1 <= port <= 65535, "invalid TCP port")
        def connect():
            remaining = (deadline_ms - time.monotonic_ns() // 1_000_000) / 1000
            if remaining <= 0:
                return False
            with socket.socket(socket.AF_INET6 if ip.version == 6 else socket.AF_INET) as sock:
                sock.settimeout(min(0.5, remaining))
                return sock.connect_ex((str(ip), port)) == 0
        add("tcp", i, connect)
    statuses = {r["status"] for r in results}
    return {"status": "BLOCKED" if "BLOCKED" in statuses else "UNKNOWN" if "UNKNOWN" in statuses else "READY",
            "probes": results, "coverage": "DECLARED_PREREQUISITES_ONLY"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("spec", type=Path)
    parser.add_argument("--budget-ms", type=int, required=True)
    args = parser.parse_args()
    require(0 < args.budget_ms <= 60000, "bounded preflight budget required")
    require(args.spec.stat().st_size <= 262144, "spec too large")
    deadline = time.monotonic_ns() // 1_000_000 + args.budget_ms
    print(json.dumps(probe(args.root, json.loads(args.spec.read_text()), deadline)))


if __name__ == "__main__":
    main()
