"""Save a screenshot of every dashboard section. Start the app first, then pass its address if it is not the default."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501"
OUT = Path(__file__).resolve().parent / "screenshots"
SECTIONS = ["Watchlist", "Chart", "Risk", "Company", "Portfolio", "Downloads"]

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1400, "height": 1500})
    page.goto(URL)
    page.get_by_text("not investment advice").wait_for(state="attached", timeout=90_000)
    for i, name in enumerate(SECTIONS, 1):
        page.get_by_role("radio", name=name, exact=True).click()
        page.wait_for_timeout(1000)
        page.locator("[data-testid=stStatusWidget]").wait_for(state="detached", timeout=60_000)
        page.wait_for_timeout(1500)
        page.screenshot(path=OUT / f"{i}_{name.lower()}.png")
        print("Saved", name)
    browser.close()
