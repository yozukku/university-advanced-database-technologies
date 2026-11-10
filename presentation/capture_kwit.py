import datetime
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/agorokh/Projects/Personal/_work/ztb-plan/koncepcje3/out/vB.html")
OUT = Path(__file__).parent / "shots"
FIXED = datetime.datetime(2026, 12, 4, 13, 32, 0, tzinfo=datetime.timezone.utc)
errors = []


def settle(pg, ms=1200):
    try:
        pg.wait_for_load_state("networkidle", timeout=6000)
    except Exception:
        pass
    pg.wait_for_timeout(ms)
    try:
        pg.wait_for_function("!document.querySelector('.map[data-moving]') && !document.querySelector('.map[data-settling]')", timeout=6000)
    except Exception:
        pass
    pg.wait_for_timeout(200)


def click(pg, sel):
    pg.locator(sel).locator("visible=true").first.click()


def shot(pg, name):
    png = pg.screenshot()
    img = Image.open(io.BytesIO(png)).convert("RGB")
    img.save(OUT / f"{name}.webp", "WEBP", quality=84, method=6)
    print(name, img.size, (OUT / f"{name}.webp").stat().st_size)


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5, color_scheme="light", locale="pl-PL", timezone_id="Europe/Warsaw")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.clock.set_fixed_time(FIXED)
        pg.goto(SRC.as_uri())
        settle(pg, 1800)
        shot(pg, "01-rez-form")
        click(pg, '#flow-rez [data-pane="form"] button[type=submit]')
        pg.wait_for_timeout(600)
        shot(pg, "02-rez-pay")
        click(pg, "#flow-rez [data-pay]")
        pg.wait_for_timeout(1600)
        settle(pg, 600)
        shot(pg, "03-rez-done")
        click(pg, '.tabs a[data-tab="wysylka"]')
        settle(pg, 900)
        click(pg, "#wys-to-btn")
        pg.wait_for_timeout(300)
        pg.keyboard.type("gda")
        pg.wait_for_timeout(250)
        click(pg, '#wys-to-pop .loc-opt:has-text("Gdańsk Główny")')
        settle(pg, 1500)
        pg.locator("#wys-name").fill("Jan Malinowski")
        pg.locator("#wys-phone").fill("502345678")
        pg.locator("#wys-phone").blur()
        pg.wait_for_timeout(300)
        shot(pg, "04-wys-route")
        click(pg, '.tabs a[data-tab="odbior"]')
        settle(pg, 900)
        shot(pg, "05-odbior")
        click(pg, '#view-odbior [data-act="open"][data-id="W-660318"]')
        pg.wait_for_timeout(500)
        shot(pg, "06-dlg-open")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(300)
        click(pg, '.tabs a[data-tab="moje"]')
        settle(pg, 600)
        click(pg, '#view-moje a.row[href="#/moje/W-771204"]')
        settle(pg, 900)
        shot(pg, "07-moje-parcel")
        br.close()
    print("errors", errors)


if __name__ == "__main__":
    main()
