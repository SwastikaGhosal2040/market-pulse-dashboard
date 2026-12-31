"""Save a screenshot of every dashboard tab. Start the app first, then pass its address if it is not the default."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
OUT = Path(__file__).resolve().parent / "screenshots"
TABS = ["Overview", "Technicals", "Risk & Returns", "Fundamentals", "Data", "Portfolio"]

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1500, "height": 1700})
    page.goto(URL)
    page.get_by_text("not investment advice").wait_for(state="attached", timeout=90_000)
    for i, tab in enumerate(TABS, 1):
        page.get_by_role("tab", name=tab).click()
        page.wait_for_timeout(3000)
        page.screenshot(path=OUT / f"{i}_{tab.split()[0].lower()}.png")
        print("Saved", tab)
    browser.close()
