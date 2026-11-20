import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
OUT.mkdir(parents=True, exist_ok=True)
URL = (HERE / "index.html").as_uri()
report = {"errors": [], "overflow": [], "shots": 0}


def run(pw, name, viewport, reduced, all_steps):
    br = pw.chromium.launch()
    ctx = br.new_context(viewport=viewport, reduced_motion="reduce" if reduced else "no-preference")
    pg = ctx.new_page()
    pg.on("console", lambda m: report["errors"].append(f"{name} console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: report["errors"].append(f"{name} pageerror: {e}"))
    pg.goto(URL)
    pg.wait_for_timeout(600)
    total = pg.evaluate("DECK.total")
    for i in range(total):
        builds = pg.evaluate(f"+document.querySelectorAll('.slide')[{i}].dataset.builds || 0")
        steps = range(builds + 1) if all_steps else [builds]
        for n in steps:
            if n == 0 or not all_steps:
                pg.evaluate(f"DECK.show({i}, 0, true)")
                pg.wait_for_timeout(50)
                pg.evaluate(f"DECK.show({i - 1 if i else 0}, 0, true)") if i else None
                pg.evaluate(f"DECK.show({i}, 0, false)")
                for _ in range(n):
                    pg.wait_for_timeout(200)
                    pg.evaluate("DECK.next()")
            else:
                pg.evaluate("DECK.next()")
            pg.wait_for_timeout(250 if reduced else 2300)
            over = pg.evaluate("""() => { const s = document.querySelector('.slide.is-active'); const r = []; s.querySelectorAll('*').forEach(el => { if (el.closest('.note') || el.closest('.screen')) return; const b = el.getBoundingClientRect(); const st = document.querySelector('.stage').getBoundingClientRect(); if (b.width && (b.right > st.right + 1 || b.bottom > st.bottom + 1 || b.left < st.left - 1)) r.push(el.tagName + '.' + (typeof el.className === 'string' ? el.className : el.className.baseVal)); }); s.querySelectorAll('g > rect:first-child + text, .node, .chip, .cat li').forEach(el => { const box = el.tagName === 'text' ? el.previousElementSibling.getBoundingClientRect() : el.getBoundingClientRect(); const over = el.tagName === 'text' ? el.getBoundingClientRect().right > box.right + 1 : el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1; if (over) r.push('clip:' + (el.textContent || '').trim().slice(0, 30)); }); return r.slice(0, 8); }""")
            if over:
                report["overflow"].append(f"{name} {i + 1}.{n}: {over}")
            pg.screenshot(path=str(OUT / f"{name}-{i + 1:02d}-{n}.png"))
            report["shots"] += 1
    br.close()


with sync_playwright() as pw:
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    if mode in ("all", "main"):
        run(pw, "w1920", {"width": 1920, "height": 1080}, False, True)
    if mode in ("all", "small"):
        run(pw, "w1366", {"width": 1366, "height": 768}, False, False)
    if mode in ("all", "rm"):
        run(pw, "rm", {"width": 1920, "height": 1080}, True, False)
print(json.dumps(report, indent=1, ensure_ascii=False))
