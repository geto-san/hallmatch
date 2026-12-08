"""Capture fallback screenshots of the custodian desk on a disposable database.

Not part of the tested build. Run against a disposable server, for example:

    HALLMATCH_OPERATOR_KEY=... HALLMATCH_DATABASE_URL=sqlite:////tmp/hallmatch-demo.sqlite3 \
      .venv/bin/uvicorn --app-dir src hallmatch.web:app --port 8877
    .venv/bin/python scripts/capture_demo.py http://127.0.0.1:8877

All records are SYNTHETIC. Images are written to demo/screenshots/.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8877"
KEY = os.environ["HALLMATCH_OPERATOR_KEY"]
OUT = Path(__file__).resolve().parent.parent / "demo" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)


def shot(page, name):
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
    print("wrote", name)


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 1000}, device_scale_factor=2)
    page.goto(BASE + "/")
    page.wait_for_selector("#staff-key")
    shot(page, "01-sign-in")

    page.fill("#staff-key", KEY)
    page.eval_on_selector("#login", "form => form.requestSubmit()")
    page.wait_for_selector("#desk:not([hidden])")
    shot(page, "02-desk-empty")

    page.click("#new-intake > summary")
    page.fill("#create input[name=cycle]", "demo-2026")
    page.click("#create button")
    page.wait_for_selector("#desk-data:not([hidden])")

    page.click("#entry > summary")
    page.fill("#application input[name=id]", "SYN-002")
    page.click("#directory")
    page.wait_for_selector("#directory-result:has-text('Matched')")
    page.select_option("#application select[name=source]", "email")
    page.click("#application button:not(#directory)")
    page.wait_for_selector("#roster:has-text('Proposed')")
    page.click("[data-panel=applications]")
    shot(page, "03-proposed-placement")

    page.click("#publish")
    page.wait_for_timeout(600)
    shot(page, "04-offers-published")

    page.click("#roster button")
    page.fill("#reason", "Synthetic residence confirmed")
    page.click("#action-form button")
    page.wait_for_timeout(800)
    page.click("[data-panel=fees]")
    shot(page, "05-residence-fee")

    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(400)
    shot(page, "06-mobile-desk")

    browser.close()
