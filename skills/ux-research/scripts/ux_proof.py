"""Assisted NextDraw control, run only after exploratory sessions."""
from io import BytesIO
from pathlib import Path
import sys

import ux_browser as web
from ux_compare import capture
from ux_lab import SITE, observe, write_json


def changed(before, after):
    from PIL import Image, ImageChops
    def region(png):
        with Image.open(BytesIO(png)) as image:
            return image.crop((480, 300, 800, 500)).convert("RGB")
    delta = ImageChops.difference(region(before), region(after))
    red, green, blue = delta.split()
    return sum(ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()[32:])


def check(page, folder):
    page.locator("canvas#canvas").wait_for(state="visible", timeout=15000)
    frames = []

    def frame():
        page.mouse.move(900, 600)
        page.wait_for_timeout(650)
        png, info = capture(page, folder, len(frames))
        frames.append(info)
        return png

    page.keyboard.press("Escape")
    before = frame()
    page.keyboard.press("r")
    web.perform(page, dict(action="drag", x=510, y=330, to_x=770, to_y=470))
    page.keyboard.press("Escape")
    drawn = frame()
    page.keyboard.press("Control+z")
    undone = frame()
    page.keyboard.press("Control+Shift+z")
    redone = frame()
    page.reload(wait_until="domcontentloaded")
    page.locator("canvas#canvas").wait_for(state="visible", timeout=15000)
    reloaded = frame()
    stroke = changed(before, drawn)
    undo = changed(before, undone)
    redo = changed(drawn, redone)
    matched = stroke >= 300 and max(undo, redo) < stroke * .1
    return dict(status="MATCHED" if matched else "INCONCLUSIVE", frames=frames,
                changed_pixels=stroke, undo_delta=undo, redo_delta=redo,
                reload_delta=changed(drawn, reloaded))


def main():
    out = Path("/results/run")
    out.mkdir()
    report = dict(source="agent", assisted=True, mode="proof")
    try:
        with web.chromium() as browser, web.surface(browser, SITE) as page:
            report.update(browser=browser.version, during_interaction=observe(page))
            report.update(check(page, out))
    except Exception as exc:
        report.update(status="ERROR", reason=type(exc).__name__)
    write_json(out / "report.json", report)
    return int(report["status"] != "MATCHED")


if __name__ == "__main__":
    sys.exit(main())
