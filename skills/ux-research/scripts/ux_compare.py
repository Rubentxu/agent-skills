"""Assisted checks. Never expose the reference route or the oracle to a model."""
from hashlib import sha256
from io import BytesIO
import json
from time import monotonic

from ux_browser import HEIGHT, WIDTH, check, validate, perform, surface
import ux_dexter
import ux_holo


def checked_goal(value):
    check(isinstance(value, str) and value.isprintable() and 0 < len(value.strip()) <= 500,
          "invalid goal")
    return value


def scenario(data):
    check(isinstance(data, dict) and set(data) == {"schema_version", "steps"}
          and type(data["schema_version"]) is int and data["schema_version"] == 1
          and isinstance(data["steps"], list) and 1 <= len(data["steps"]) <= 12, "invalid scenario")
    for step in data["steps"]:
        check(isinstance(step, dict) and set(step) == {"goal", "reference", "expect"}, "invalid step")
        checked_goal(step["goal"])
        check(isinstance(step["reference"], list) and 1 <= len(step["reference"]) <= 20,
              "expected reference actions")
        for action in step["reference"]:
            check(validate(action)["action"] != "stop", "stop is not a reference")
        validate_expect(step["expect"])
    return data["steps"]


def validate_expect(expect):
    check(isinstance(expect, dict), "invalid check")
    if set(expect) == {"text"}:
        checked_goal(expect["text"])
    else:
        check(set(expect) == {"pixel", "rgb"} and isinstance(expect["pixel"], list)
              and len(expect["pixel"]) == 2 and isinstance(expect["rgb"], list)
              and len(expect["rgb"]) == 3
              and all(type(n) is int and 0 <= n < 256 for n in expect["rgb"]), "invalid pixel")
        validate(dict(action="move", x=expect["pixel"][0], y=expect["pixel"][1]))


def matches(page, expect, png):
    if "text" in expect:
        for node in page.get_by_text(expect["text"], exact=True).all():
            box = node.bounding_box()
            if (box and node.is_visible() and box["x"] < WIDTH and box["y"] < HEIGHT
                    and box["x"] + box["width"] > 0 and box["y"] + box["height"] > 0):
                return True
        return False
    from PIL import Image
    with Image.open(BytesIO(png)) as image:
        return image.convert("RGB").getpixel(tuple(expect["pixel"])) == tuple(expect["rgb"])


def capture(page, folder, index):
    png = page.screenshot(type="png")
    name = f"frame-{index:03d}.png"
    if folder:
        (folder / name).write_bytes(png)
    return png, dict(sha256=sha256(png).hexdigest(), file=name if folder else None)


def run_action(page, args, provider, model, command, png, history):
    if provider == "playwright":
        return {"action": perform(page, command)}
    check(isinstance(command, dict) and set(command) == {"goal"}, "expected one goal")
    goal = checked_goal(command["goal"])
    if provider == "dexter":
        return ux_dexter.gesture(page, args.dexter_port, goal, args.rounds)
    action = ux_holo.propose(args.holo_port, model, goal, png, history)
    return {"action": perform(page, action)}


def run_steps(page, args, provider, model, steps, result, folder):
    png, initial = capture(page, folder, 0)
    result["initial"] = initial
    result.update(status="UNMET", checks_met=0, events=[])
    for number, step in enumerate(steps, start=1):
        if matches(page, step["expect"], png):
            result.update(status="INCONCLUSIVE", reason="already_matched")
            return
        history = []
        commands = step["reference"] if provider == "playwright" else [
            {"goal": step["goal"]}] * (args.rounds if provider == "holo" else 1)
        for command in commands:
            event = run_action(page, args, provider, model, command, png, history)
            history.append(event["action"])
            page.wait_for_timeout(args.settle_ms)
            png, evidence = capture(page, folder, len(result["events"]) + 1)
            met = matches(page, step["expect"], png)
            result["events"].append(dict(step=number, observed=met, **event, **evidence))
            if met:
                result["checks_met"] += 1
                break
            if event["action"] == "stop":
                return
        else:
            return
    result["status"] = "MATCHED"


def compare(browser, args, providers, data, probe, reason):
    steps = scenario(data)
    digest = sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    results = []
    for index, (provider, model) in enumerate(providers):
        item = dict(provider=provider, model=model, status="NOT_RUN")
        results.append(item)
        try:
            probe(provider, model, args)
            folder = args.out / f"{index + 1}-{provider}" if args.out else None
            if folder:
                folder.mkdir(mode=0o700)
            with surface(browser, args.url) as page:
                start = monotonic()
                try:
                    run_steps(page, args, provider, model, steps, item, folder)
                finally:
                    item["elapsed_ms"] = round((monotonic() - start) * 1000)
        except Exception as exc:
            item.update(status="ERROR" if "initial" in item else "NOT_RUN", reason=reason(exc))
    return dict(schema_version=1, source="fixture" if not args.url else "agent", assisted=True,
                scenario_sha256=digest, checks=len(steps), rounds=args.rounds, settle_ms=args.settle_ms,
                viewport=[WIDTH, HEIGHT], browser=browser.version, results=results)
