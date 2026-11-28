"""Exports each rendered slide deck in _site/slides to a PDF in slides/pdf.

Run after `quarto render`:  python3 slides/make_pdfs.py
Requires the playwright package and a Chrome or Chromium browser.
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site" / "slides"
OUT = ROOT / "slides" / "pdf"


async def main(chrome=None):
    OUT.mkdir(exist_ok=True)
    async with async_playwright() as p:
        kwargs = {"args": ["--no-sandbox"]}
        if chrome:
            kwargs["executable_path"] = chrome
        browser = await p.chromium.launch(**kwargs)
        page = await browser.new_page()
        for deck in sorted(SITE.glob("week*.html")):
            await page.goto(deck.as_uri() + "?print-pdf")
            await page.wait_for_timeout(3000)
            target = OUT / (deck.stem + ".pdf")
            await page.pdf(path=str(target), width="1050px", height="700px",
                           print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            print("wrote", target.relative_to(ROOT))
        await browser.close()


asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else None))
