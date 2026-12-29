#!/usr/bin/env python3
"""Capture preview images for the pages and PDFs in content/curiosities/.

For each <name>.html without a <name>.preview.jpg beside it, render the page in headless Chrome
and save a 640x400 screenshot (a 1280x800 window at half scale). For each <name>.pdf without one,
save its first page 640 pixels wide. Existing previews are left alone, so any of them can be
replaced by a hand-picked image; pass --force to recapture them all.

Requires Playwright for the pages: pip install playwright (it uses the installed Google Chrome).
The PDFs are rendered with sips, which ships with macOS.
"""
import argparse
import subprocess
from pathlib import Path

PAGES = Path(__file__).resolve().parent.parent / "content" / "curiosities"
SETTLE_MS = 2500  # time for fonts, animations and WebGL to settle after the network goes quiet
JPEG_QUALITY = 82


def preview_of(source):
    return source.with_suffix(".preview.jpg")


def report(out):
    print(f"wrote {out.relative_to(PAGES.parent.parent)}")


def capture_pages(pages):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for page_file in pages:
            out = preview_of(page_file)
            page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=0.5)
            page.goto(page_file.as_uri(), wait_until="networkidle")
            page.wait_for_timeout(SETTLE_MS)
            page.screenshot(path=str(out), type="jpeg", quality=JPEG_QUALITY)
            page.close()
            report(out)
        browser.close()


def capture_pdfs(pdfs):
    for pdf in pdfs:
        out = preview_of(pdf)
        subprocess.run(
            ["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(JPEG_QUALITY),
             "--resampleWidth", "640", str(pdf), "--out", str(out)],
            check=True, stdout=subprocess.DEVNULL)
        report(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="recapture previews that already exist")
    args = parser.parse_args()

    def wanted(pattern):
        return [p for p in sorted(PAGES.glob(pattern)) if args.force or not preview_of(p).exists()]

    pages, pdfs = wanted("*.html"), wanted("*.pdf")
    if not pages and not pdfs:
        print("All previews exist; use --force to recapture.")
        return
    if pages:
        capture_pages(pages)
    capture_pdfs(pdfs)


if __name__ == "__main__":
    main()
