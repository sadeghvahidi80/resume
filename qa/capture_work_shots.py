"""Capture fresh work-sample screenshots from the live client sites.

Output: assets/shots/<slug>-1280.webp (1280x800) and -640.webp (640x400),
matching the width/height declared in works.html.
"""

from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "assets" / "shots"
SHOTS.mkdir(parents=True, exist_ok=True)

SITES = [
    ("sabzevartamir", "https://sabzevartamir.ir/"),
    ("nasibagol", "https://nasibagol.ir/"),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for slug, url in SITES:
        page = browser.new_page(
            viewport={"width": 1280, "height": 800}, device_scale_factor=1
        )
        page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3200)
        big = page.screenshot(path=str(SHOTS / f"{slug}-1280.png"))
        page.close()

        img = Image.open(SHOTS / f"{slug}-1280.png").convert("RGB")
        print(slug, "captured", img.size)
        img.save(SHOTS / f"{slug}-1280.webp", "WEBP", quality=82, method=6)
        small = img.resize((640, 400), Image.LANCZOS)
        small.save(SHOTS / f"{slug}-640.webp", "WEBP", quality=82, method=6)
    browser.close()

for f in sorted(SHOTS.glob("*.webp")):
    if any(s in f.name for s in ("sabzevartamir", "nasibagol")):
        im = Image.open(f)
        print(f.name, im.size, f.stat().st_size)
