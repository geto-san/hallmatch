"""Capture the scenario register (synthetic) for the report and demo fallback.

Run against the disposable server described in capture_demo.py. Writes
demo/screenshots/07-scenario-register.png. All records are SYNTHETIC.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8878"
KEY = os.environ["HALLMATCH_OPERATOR_KEY"]
OUT = Path(__file__).resolve().parent.parent / "demo" / "screenshots"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 1100}, device_scale_factor=2)
    page.goto(BASE + "/register")
    page.click("#access > summary")
    page.fill("#key", KEY)
    page.click("#unlock")
    page.wait_for_selector("#setup:not([hidden])")
    page.click("#example")
    page.wait_for_timeout(800)
    page.click("#run")
    page.wait_for_selector("#report:not([hidden])", timeout=20000)
    page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "07-scenario-register.png"), full_page=True)
    print("wrote 07-scenario-register")
    browser.close()
