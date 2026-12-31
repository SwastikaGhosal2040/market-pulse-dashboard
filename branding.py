"""Name, colours and logos shared by the dashboard and the PDF guide. Edit here to change them everywhere."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"

APP_NAME = "Market Pulse"
TAGLINE = "Follow Indian and global markets, and see how your own portfolio compares"

DARK_GREEN = "#134e4a"
GREEN = "#0f766e"
PALE_GREEN = "#ccfbf1"
AMBER = "#d97706"

LOGO_LIGHT = str(ASSETS / "logo_light.png")  # for dark backgrounds
LOGO_DARK = str(ASSETS / "logo_dark.png")    # for white backgrounds
