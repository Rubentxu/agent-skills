"""One disposable browser session. Keep the planner separate from verification."""
import argparse
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import monotonic

import ux_browser as web
from ux_compare import capture, checked_goal, matches, validate_expect
import ux_dexter
import ux_ollama

SITE = "http://127.0.0.1:8080/"


def task_config(task):
    web.check(isinstance(task, dict) and set(task) in ({"task", "expect"}, {"task", "expect", "assisted"})
              and type(task.get("assisted", False)) is bool, "bad job")
    checked_goal(task["task"])
    if task["expect"] is not None:
        validate_expect(task["expect"])
    return task


def perform(page, mode, cmd, port):
    if cmd["action"] == "gesture":
        web.check(mode == "dexter" and set(cmd) == {"action", "goal"}, "unexpected gesture")
        return ux_dexter.gesture(page, port, checked_goal(cmd["goal"]), 10)
    web.check(mode == "vision" or cmd["action"] in ("key", "type", "wait"), "unexpected pointer")
    action = web.perform(page, cmd)
    # Retain exact pointer input for reproduction, never the typed value.
    return dict(cmd) if "x" in cmd else {"action": action}


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def trace_event(index, before, event, ms):
    action = event["action"]
    target = f'p-{event["x"]}-{event["y"]}' if "x" in event else f"unknown-{index}"
    return dict(id=f"E{index}", target=target, before=before[:24], after=event["sha256"][:24],
                action=action if action in ("click", "type", "key", "drag", "scroll") else "other", ms=ms)


def journey(page, job, mode, out, *, planner, report, steps=8, dexter_port=8765, settle=400):
    goal, expected = job["task"], job["expect"]
    events, history = [], []
    report.update(mode=mode, viewport=[web.WIDTH, web.HEIGHT], events=events,
                  job_sha256=sha256(json.dumps(job, sort_keys=True).encode()).hexdigest())
    trace = dict(schema_version=1, source=report["source"], assisted=report["assisted"], events=[])
    start = monotonic()
    unfinished = "UNVERIFIED" if expected is None else "UNMET"

    def save(status, reason):
        report.update(status=status, reason=reason, elapsed_ms=round((monotonic() - start) * 1000))
        write_json(out / "report.json", report)
        return report

    def snapshot(index):
        valid = page.url == "about:blank" if report["source"] == "fixture" else page.url.startswith(SITE)
        web.check(valid, "unexpected location")
        return capture(page, out, index)

    try:
        png, info = snapshot(0)
        report["initial"] = info
        if expected and matches(page, expected, png):
            return save("INCONCLUSIVE", "already_matched")
        save("RUNNING", "initial")
        stalled = 0
        for index in range(1, steps + 1):
            t = monotonic()
            cmd = planner(mode, goal, png, history)
            planned = monotonic()
            if cmd == {"action": "stop"}:
                return save(unfinished, "planner_stop")
            result = perform(page, mode, cmd, dexter_port)
            acted = monotonic()
            page.wait_for_timeout(settle)
            prev = info["sha256"]
            png, info = snapshot(index)
            changed = info["sha256"] != prev
            event = dict(result, **info, changed=changed, plan_ms=round((planned - t) * 1000),
                         act_ms=round((acted - planned) * 1000))
            if "goal" in cmd:
                event["goal"] = cmd["goal"]
            events.append(event)
            history.append({"action": cmd["action"], "target": cmd.get("goal", ""), "changed": changed})
            trace["events"].append(trace_event(index, prev, event, round((monotonic() - start) * 1000)))
            write_json(out / "trace.json", trace)
            if expected and matches(page, expected, png):
                return save("MATCHED", "independent_check")
            stalled = 0 if changed else stalled + 1
            if stalled >= 3:
                return save(unfinished, "unchanged_3")
            save("RUNNING", "observed")
        return save(unfinished, "step_limit")
    except Exception as exc:
        return save("ERROR", type(exc).__name__)


def observe(page):
    counts = dict(pageerror=0, console_error=0, http_4xx_5xx=0, requestfailed=0)

    def count(name):
        counts[name] += 1

    page.on("pageerror", lambda _: count("pageerror"))
    page.on("console", lambda m: count("console_error") if m.type == "error" else None)
    page.on("response", lambda r: count("http_4xx_5xx") if r.status >= 400 else None)
    page.on("requestfailed", lambda _: count("requestfailed"))
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("vision", "dexter"))
    parser.add_argument("--model", required=True)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--demo", action="store_true")
    target.add_argument("--site", action="store_true", help="private static app on port 8080")
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--steps", type=int, default=8, choices=range(1, 21))
    args = parser.parse_args()
    report = dict(schema_version=1, source="agent" if args.site else "fixture",
                  assisted=args.demo, planner=args.model, mode=args.mode, steps=args.steps)
    try:
        args.out.mkdir(mode=0o700)
    except OSError as exc:
        print(json.dumps(dict(status="ERROR", reason=type(exc).__name__)))
        return 2
    try:
        job = task_config(json.loads(args.job.read_text(encoding="utf-8")))
        report["assisted"] = args.demo or job.get("assisted", False)
        if args.mode == "dexter":
            report["dexter"] = ux_dexter.probe(8765)
        with web.chromium() as browser, web.surface(browser, SITE if args.site else None) as page:
            page.wait_for_timeout(500)
            report.update(browser=browser.version, during_interaction=observe(page))
            journey(page, job, args.mode, args.out, steps=args.steps, report=report,
                    planner=partial(ux_ollama.plan, model=args.model))
    except Exception as exc:
        report.update(status="ERROR", reason=type(exc).__name__)
        write_json(args.out / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "reason")}), flush=True)
    return 0 if report["status"] == "MATCHED" else 2 if report["status"] == "ERROR" else 1


if __name__ == "__main__":
    sys.exit(main())
