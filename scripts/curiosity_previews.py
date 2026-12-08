#!/usr/bin/env python3
"""Capture preview images for the pages in content/curiosities/.

For each <name>.html without a <name>.preview.jpg beside it, render the page in headless Chrome
and save a 640x400 screenshot (a 1280x800 window at half scale). Existing previews are left alone,
so any of them can be replaced by a hand-picked image; pass --force to recapture them all.

Requires Playwright: pip install playwright (it uses the installed Google Chrome).
"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGES = Path(__file__).resolve().parent.parent / "content" / "curiosities"
SETTLE_MS = 2500  # time for fonts, animations and WebGL to settle after the network goes quiet


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="recapture previews that already exist")
    args = parser.parse_args()

    pages = [p for p in sorted(PAGES.glob("*.html"))
             if args.force or not p.with_suffix(".preview.jpg").exists()]
    if not pages:
        print("All previews exist; use --force to recapture.")
        return

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for page_file in pages:
            out = page_file.with_suffix(".preview.jpg")
            page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=0.5)
            page.goto(page_file.as_uri(), wait_until="networkidle")
            page.wait_for_timeout(SETTLE_MS)
            page.screenshot(path=str(out), type="jpeg", quality=82)
            page.close()
            print(f"wrote {out.relative_to(PAGES.parent.parent)}")
        browser.close()


if __name__ == "__main__":
    main()
