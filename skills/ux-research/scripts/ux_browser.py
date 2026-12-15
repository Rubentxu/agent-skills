"""A fresh Chromium surface for trusted local test apps. No stored profiles."""
from contextlib import contextmanager
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1280, 800
KEYS = ("Tab", "Shift+Tab", "Enter", "Space", "Escape", "Backspace", "Delete",
        "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Home", "End",
        "Control+a", "Control+z", "Control+Shift+z")
FIELDS = {
    "click": ("x", "y"), "double": ("x", "y"), "right": ("x", "y"),
    "move": ("x", "y"), "drag": ("x", "y", "to_x", "to_y"),
    "scroll": ("x", "y", "dy"), "key": ("key",), "type": ("text",),
    "wait": ("ms",), "stop": (),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def port_number(port):
    check(type(port) is int and 1 <= port <= 65535, "invalid port")
    return port


def local_origin(url):
    # A narrowly scoped target, not a general desktop or internet client.
    check(re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}(/[^\s\\]*)?", url),
          "use http://127.0.0.1:PORT/path")
    return f"http://127.0.0.1:{port_number(urlsplit(url).port)}"


def validate(action, normalized=False):
    check(isinstance(action, dict) and isinstance(action.get("action"), str),
          "expected action object")
    name = action["action"]
    check(name in FIELDS and set(action) == {"action", *FIELDS[name]}, "invalid action fields")
    for field in FIELDS[name]:
        value = action[field]
        if field == "text":
            check(isinstance(value, str) and 1 <= len(value) <= 300 and value.isprintable(),
                  "invalid text")
        elif field == "key":
            check(value in KEYS, "unsupported key")
        else:
            check(type(value) is int, "expected integer")
            if field == "ms":
                check(0 < value <= 3000, "invalid wait")
            elif field == "dy":
                check(0 < abs(value) <= 1600, "invalid scroll")
            else:
                size = WIDTH if field.endswith("x") else HEIGHT
                check(0 <= value < (1001 if normalized else size), "out of bounds")
    return action


def pixels(action):
    converted = validate(action, normalized=True).copy()
    for field in ("x", "y", "to_x", "to_y"):
        if field in converted:
            size = WIDTH if field.endswith("x") else HEIGHT
            converted[field] = min(size - 1, round(converted[field] * size / 1000))
    return validate(converted)


def perform(page, action):
    name = validate(action)["action"]
    mouse = page.mouse
    if "x" in action:
        point = action["x"], action["y"]
        mouse.move(*point)
    if name in ("click", "double", "right"):
        mouse.click(*point, button="right" if name == "right" else "left",
                    click_count=2 if name == "double" else 1)
    elif name == "drag":
        mouse.down()
        try:
            mouse.move(action["to_x"], action["to_y"], steps=12)
        finally:
            mouse.up()
    elif name == "scroll":
        mouse.wheel(0, action["dy"])
    elif name == "type":
        page.keyboard.insert_text(action["text"])
    elif name == "key":
        page.keyboard.press(action["key"])
    elif name == "wait":
        page.wait_for_timeout(action["ms"])
    return name


@contextmanager
def chromium(executable=None):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=executable, timeout=15000)
        try:
            yield browser
        finally:
            browser.close()


@contextmanager
def surface(browser, url):
    origin = local_origin(url) if url else None
    ctx = browser.new_context(viewport=dict(width=WIDTH, height=HEIGHT), device_scale_factor=1,
                              accept_downloads=False, service_workers="block", locale="es-ES")
    try:
        page = ctx.new_page()
        page.set_default_timeout(5000)
        ctx.on("page", lambda popup: popup.close())
        ctx.route_web_socket("**/*", lambda ws: ws.close())

        def route(r):
            if origin and r.request.url.startswith(origin + "/"):
                r.continue_()
            else:
                r.abort()
        ctx.route("**/*", route)
        if url:
            response = page.goto(url, wait_until="domcontentloaded", timeout=15000)
            check(response and response.ok and local_origin(page.url) == origin, "target failed")
        else:
            demo = ROOT / "examples" / "demo.html"
            page.set_content(demo.read_text(encoding="utf-8"))
        page.mouse.move(WIDTH // 2, HEIGHT // 2)
        yield page
    finally:
        ctx.close()
