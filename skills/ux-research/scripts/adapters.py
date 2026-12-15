#!/usr/bin/env python3
"""Opt-in local checks, live JSONL control and comparable assisted journeys."""
import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import re
from shutil import which
import sys

from ux_browser import WIDTH, HEIGHT, check, chromium, local_origin, port_number, surface
from ux_compare import capture, compare, run_action, scenario
import ux_dexter
import ux_holo

PROVIDERS = ("playwright", "holo", "dexter")


def reason(exc):
    # Do not log model output, page content, URLs or submitted text.
    if isinstance(exc, ModuleNotFoundError):
        return "missing:" + str(exc.name)
    if type(exc) is ValueError and re.fullmatch(r"[a-zA-Z0-9 .:-]{1,60}", str(exc)):
        return str(exc)
    return type(exc).__name__


def probe(provider, model, args):
    if provider == "dexter":
        return ux_dexter.probe(args.dexter_port)
    if provider == "holo":
        return ux_holo.probe(args.holo_port, model)
    return {"status": "READY"}


def providers(args):
    targets = []
    for provider in args.providers:
        if provider == "holo":
            for model in args.holo_model or [ux_holo.MODEL]:
                check(re.fullmatch(r"[a-zA-Z0-9._/-]{1,96}", model), "invalid model id")
                targets.append((provider, model))
        else:
            targets.append((provider, ux_dexter.MODEL if provider == "dexter" else None))
    check(len(set(targets)) == len(targets) <= 8, "duplicate or too many providers")
    return targets


def inspect_installation(args, targets):
    packages = {name: find_spec(name) is not None
                for name in ("playwright", "PIL", "vla_protocol", "vla_client", "websockets")}
    try:
        with chromium(args.chromium) as browser:
            with surface(browser, None) as page:
                check(page.screenshot()[:4] == b"\x89PNG", "screenshot failed")
                transport = dict(status="READY", version=browser.version)
    except Exception as exc:
        transport = dict(status="NOT_RUN", reason=reason(exc))
    results = []
    for provider, model in targets:
        try:
            info = transport if provider == "playwright" else probe(provider, model, args)
        except Exception as exc:
            info = dict(status="NOT_RUN", reason=reason(exc))
        results.append(dict(provider=provider, **info))
    tools = {name: which(name) is not None for name in ("uv", "vllm", "dexter-server", "chromium")}
    return dict(schema_version=1, packages=packages, on_path=tools, browser=transport, results=results)


def emit(data):
    print(json.dumps(data, ensure_ascii=False), flush=True)


def live(browser, args, provider, model):
    probe(provider, model, args)
    with surface(browser, args.url) as page:
        png, info = capture(page, args.out, 0)
        emit(dict(status="OPEN", provider=provider, model=model, viewport=[WIDTH, HEIGHT], **info))
        history = []
        previous_goal = None
        for index in range(1, args.rounds + 1):
            line = sys.stdin.readline(4097)
            if not line:
                break
            check(len(line) <= 4096, "oversize input")
            command = json.loads(line)
            if command == {"action": "stop"}:
                break
            if isinstance(command, dict) and previous_goal != command.get("goal"):
                previous_goal = command.get("goal")
                history.clear()
            event = run_action(page, args, provider, model, command, png, history)
            history.append(event["action"])
            page.wait_for_timeout(args.settle_ms)
            png, info = capture(page, args.out, index)
            emit(dict(status="OBSERVED", **event, **info))
            if event["action"] == "stop":
                break
    emit(dict(status="CLOSED", verdict="UNVERIFIED"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("probe", "live", "compare"):
        sub = subs.add_parser(name)
        sub.add_argument("--providers", nargs="+", choices=PROVIDERS, default=["playwright"])
        sub.add_argument("--chromium", help="explicit local Chromium executable")
        sub.add_argument("--holo-port", type=int, default=8000)
        sub.add_argument("--holo-model", action="append", help="exact served ID, repeat to compare")
        sub.add_argument("--dexter-port", type=int, default=8765)
        if name != "probe":
            target = sub.add_mutually_exclusive_group(required=True)
            target.add_argument("--demo", action="store_true")
            target.add_argument("--url", help="trusted test server http://127.0.0.1:PORT/path")
            sub.add_argument("--rounds", default=8, type=int)
            sub.add_argument("--settle-ms", default=250, type=int)
            sub.add_argument("--out", type=Path, required=name == "live",
                             help="new private directory for raw screenshots")
        if name == "compare":
            sub.add_argument("--scenario", type=Path, required=True)
    args = parser.parse_args()
    launching = False
    try:
        targets = providers(args)
        port_number(args.holo_port)
        port_number(args.dexter_port)
        if args.command == "probe":
            data = inspect_installation(args, targets)
            emit(data)
            return int(any(r["status"] == "NOT_RUN" for r in [data["browser"], *data["results"]]))
        check(1 <= args.rounds <= 40 and 0 <= args.settle_ms <= 3000, "invalid budget")
        if args.url:
            local_origin(args.url)
        if args.command == "live":
            check(len(targets) == 1, "live expects one provider")
        else:
            data = json.loads(args.scenario.read_text(encoding="utf-8"))
            scenario(data)
        if args.out:
            args.out.mkdir(mode=0o700)
        launching = True
        with chromium(args.chromium) as browser:
            launching = False
            if args.command == "live":
                live(browser, args, *targets[0])
                return 0
            report = compare(browser, args, targets, data, probe, reason)
            emit(report)
            return int(any(r["status"] != "MATCHED" for r in report["results"]))
    except Exception as exc:
        if launching:
            emit(dict(status="NOT_RUN", reason=reason(exc), component="browser",
                      results=[dict(provider=p, model=m, status="NOT_RUN") for p, m in targets]))
            return 1
        emit(dict(status="ERROR", reason=reason(exc)))
        return 2


if __name__ == "__main__":
    sys.exit(main())
