"""Browser check for the envelope opening (spec-konvolutt-apning.md, MT-152).

Start the local server with the seeded test data, then:
    uvx --with playwright --with pillow==13.0.0 python -I konvolutt-sjekk.py <out-dir> [base-url]
(base-url defaults to http://127.0.0.1:8772). In Edge at 390 x 844 and
320 x 568 it walks the spec's I/O matrix (and checks that the cover fits a
phone held sideways, 844 x 390 and 667 x 375): the first visit and the whole
opening, a reload, the second tap, the keyboard (Enter, Space, and Tab out of
the cover), reduced motion, no JavaScript and blocked storage, and that the
info pages have no envelope. Prints one line per check and saves the
screenshots in <out-dir> (resultat.jpg is a sheet of them).
"""

import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1])
BASE = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8772").rstrip("/")
FRONT = f"{BASE}/test-sigmund0000000000/"
SIZES = ((390, 844), (320, 568))
COVER_FILES = ("konvolutt-bakgrunn", "segl.png")
failures = []
shots = []


def check(ok, text):
    print(("OK   " if ok else "FAIL ") + text)
    if not ok:
        failures.append(text)


def shot(pg, name):
    path = OUT / f"{name}.png"
    pg.screenshot(path=str(path))
    shots.append((name, path))


def state(pg):
    return pg.evaluate(
        """() => ({
            shown: document.documentElement.classList.contains("has-envelope"),
            cover: !!document.querySelector("[data-envelope]"),
            display: document.querySelector("[data-envelope]")
                ? getComputedStyle(document.querySelector("[data-envelope]")).display : null,
            flag: (() => { try { return localStorage.getItem("konvolutt-apnet"); }
                           catch (e) { return "blocked"; } })(),
            focus: document.activeElement.className || document.activeElement.tagName,
            scrollY: window.scrollY,
            heroVisible: getComputedStyle(document.querySelector(".hero")).visibility,
            flying: !!document.querySelector(".envelope-flying"),
        })"""
    )


def context(browser, w, h, **options):
    ctx = browser.new_context(viewport={"width": w, "height": h}, **options)
    ctx.requested = []
    ctx.on("request", lambda request: ctx.requested.append(request.url))
    return ctx


def page(ctx, errors):
    pg = ctx.new_page()
    pg.on("pageerror", lambda error: errors.append(str(error)))
    pg.on("console", lambda msg: msg.type == "error" and errors.append(msg.text))
    return pg


def fetched_cover_files(ctx):
    return [name for name in COVER_FILES if any(name in url for url in ctx.requested)]


def first_visit(browser, w, h):
    tag = f"{w}x{h}"
    errors = []
    ctx = context(browser, w, h)
    pg = page(ctx, errors)
    pg.goto(FRONT, wait_until="load")
    s = state(pg)
    check(s["shown"] and s["display"] == "grid", f"{tag} first visit: the cover shows")
    check(s["flag"] is None, f"{tag} first visit: no flag before the tap")
    check(
        fetched_cover_files(ctx) == list(COVER_FILES),
        f"{tag} first visit: picture 15 and the seal are fetched ({fetched_cover_files(ctx)})",
    )
    hit = pg.evaluate(
        "() => !!document.elementFromPoint(innerWidth / 2, 20).closest('[data-envelope]')"
    )
    check(hit, f"{tag} first visit: the cover lies over the nav bar and the invitation")
    pg.mouse.move(w / 2, h / 2)
    pg.mouse.wheel(0, 400)
    pg.wait_for_timeout(600)
    scroll = pg.evaluate("window.scrollY")
    check(scroll == 0, f"{tag} first visit: the guest cannot scroll under the cover ({scroll})")
    shot(pg, f"{tag}-1-cover")

    pg.locator("button.envelope").click()
    start = time.monotonic()
    rule_widths = []
    for at, name in ((1.2, "2-flap"), (3.0, "3-rise"), (4.5, "4-fall"), (6.3, "5-settle")):
        pg.wait_for_timeout(max(0, (at - (time.monotonic() - start)) * 1000))
        rule_widths += pg.evaluate(
            "() => [...document.querySelectorAll('.envelope__card .hero__rule,"
            " .envelope-flying .hero__rule')].map(r => parseFloat(getComputedStyle(r).width))"
        )
        shot(pg, f"{tag}-{name}")
    pg.wait_for_function("() => !document.querySelector('[data-envelope]')", timeout=5000)
    took = time.monotonic() - start
    check(6.8 <= took <= 8.0, f"{tag} opening: the cover is gone after {took:.1f} s (7.3 s)")
    check(
        all(width == 84 for width in rule_widths) and rule_widths,
        f"{tag} opening: the hero rules in the card stay 84px ({sorted(set(round(x) for x in rule_widths))})",
    )
    s = state(pg)
    check(not s["shown"] and not s["cover"] and not s["flying"], f"{tag} end: cover and copy gone")
    check(s["flag"] == "1", f"{tag} end: the flag is stored")
    check(s["scrollY"] == 0, f"{tag} end: scrolled to the top")
    check("hero" not in s["focus"] and "envelope" not in s["focus"], f"{tag} end: after a tap, no focus (no ring) on the sheet or envelope ({s['focus']})")
    check(s["heroVisible"] == "visible", f"{tag} end: the hero is visible")
    shot(pg, f"{tag}-6-invitation")

    ctx.requested.clear()
    pg.reload(wait_until="load")
    s = state(pg)
    check(not s["shown"] and s["display"] == "none", f"{tag} reload: no cover")
    check(fetched_cover_files(ctx) == [], f"{tag} reload: picture 15 and the seal are not fetched")
    check(errors == [], f"{tag} first visit and reload: no console errors {errors}")
    ctx.close()


def second_tap(browser, w, h):
    tag = f"{w}x{h}"
    for delay in (1500, 5200):
        errors = []
        ctx = context(browser, w, h)
        pg = page(ctx, errors)
        pg.goto(FRONT, wait_until="load")
        pg.locator("button.envelope").click()
        pg.wait_for_timeout(delay)
        pg.mouse.click(w / 2, h / 2)
        pg.wait_for_timeout(50)
        s = state(pg)
        check(
            not s["cover"] and not s["flying"] and s["heroVisible"] == "visible",
            f"{tag} second tap after {delay} ms: straight to the invitation",
        )
        check("hero" not in s["focus"] and s["flag"] == "1", f"{tag} second tap: no ring on the sheet, flag stored")
        check(errors == [], f"{tag} second tap: no console errors {errors}")
        ctx.close()


def keyboard(browser, w, h):
    tag = f"{w}x{h}"
    for key in ("Enter", " "):
        ctx = context(browser, w, h)
        pg = page(ctx, [])
        pg.goto(FRONT, wait_until="load")
        pg.keyboard.press("Tab")
        focused = pg.evaluate("document.activeElement.getAttribute('aria-label')")
        check(focused == "Åpne invitasjonen", f"{tag} keyboard: Tab reaches the envelope first")
        if key == "Enter":
            shot(pg, f"{tag}-7-focus")
        pg.keyboard.press(key)
        pg.wait_for_timeout(300)
        check(
            pg.evaluate("!!document.querySelector('.envelope-cover.is-opening')"),
            f"{tag} keyboard: {key!r} opens the envelope",
        )
        if key == " ":
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(50)
            check(not state(pg)["cover"], f"{tag} keyboard: a second key jumps to the end")
        else:
            pg.wait_for_function("() => !document.querySelector('[data-envelope]')", timeout=8000)
        check("hero" in state(pg)["focus"], f"{tag} keyboard {key!r}: focus on the hero sheet")
        ctx.close()

    ctx = context(browser, w, h)
    pg = page(ctx, [])
    pg.goto(FRONT, wait_until="load")
    pg.keyboard.press("Tab")
    pg.keyboard.press("Tab")
    s = state(pg)
    check(
        not s["cover"] and s["focus"] != "envelope",
        f"{tag} keyboard: Tab out of the cover skips it, focus stays on {s['focus']}",
    )
    ctx.close()


def skipped(browser, w, h):
    tag = f"{w}x{h}"
    cases = {
        "reduced motion": {"reduced_motion": "reduce"},
        "no JavaScript": {"java_script_enabled": False},
        "forced colours": {"forced_colors": "active"},
        "storage blocked": {},
    }
    for name, options in cases.items():
        errors = []
        ctx = context(browser, w, h, **options)
        if name == "storage blocked":
            ctx.add_init_script(
                "Object.defineProperty(window, 'localStorage', {get() {"
                " throw new DOMException('blocked', 'SecurityError'); }});"
            )
        pg = page(ctx, errors)
        pg.goto(FRONT, wait_until="load")
        display = pg.evaluate(
            "() => getComputedStyle(document.querySelector('[data-envelope]')).display"
        )
        hero = pg.evaluate("() => document.querySelector('.hero').getBoundingClientRect().top")
        check(display == "none" and hero < h, f"{tag} {name}: the invitation at once")
        check(fetched_cover_files(ctx) == [], f"{tag} {name}: picture 15 is not fetched")
        check(errors == [], f"{tag} {name}: no console errors {errors}")
        if name == "no JavaScript":
            shot(pg, f"{tag}-8-no-js")
        ctx.close()

    ctx = context(browser, w, h)
    pg = page(ctx, [])
    pg.goto(f"{FRONT}program/", wait_until="load")
    check(
        pg.evaluate("() => !document.querySelector('[data-envelope]')"),
        f"{tag} /program/: no envelope",
    )
    ctx.close()


def landscape(browser, w, h):
    """A phone held sideways: the title, the envelope and the hint all fit."""
    tag = f"{w}x{h}"
    ctx = context(browser, w, h)
    pg = page(ctx, [])
    pg.goto(FRONT, wait_until="load")
    boxes = pg.evaluate(
        "() => ['.envelope-cover__title', '.envelope', '.envelope-cover__hint'].map(s => {"
        " const r = document.querySelector(s).getBoundingClientRect();"
        " return [r.top, r.bottom, r.left, r.right]; })"
    )
    check(
        all(top >= 0 and bottom <= h and left >= 0 and right <= w for top, bottom, left, right in boxes),
        f"{tag} landscape: title, envelope and hint fit on the screen {[[round(v) for v in b] for b in boxes]}",
    )
    shot(pg, f"{tag}-landscape")
    ctx.close()


def sheet():
    thumbs = []
    for name, path in shots:
        image = Image.open(path).convert("RGB")
        image.thumbnail((260, 560))
        thumbs.append((name, image))
    columns = 6
    rows = (len(thumbs) + columns - 1) // columns
    out = Image.new("RGB", (columns * 270, rows * 590), "white")
    draw = ImageDraw.Draw(out)
    for index, (name, image) in enumerate(thumbs):
        x, y = (index % columns) * 270 + 5, (index // columns) * 590 + 5
        out.paste(image, (x, y + 20))
        draw.text((x, y + 2), name, fill="black")
    out.save(OUT / "resultat.jpg", quality=80)
    for _name, path in shots:
        path.unlink()


OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for w, h in SIZES:
        first_visit(browser, w, h)
        second_tap(browser, w, h)
        keyboard(browser, w, h)
        skipped(browser, w, h)
    landscape(browser, 844, 390)
    landscape(browser, 667, 375)
    browser.close()
sheet()
print(f"\n{len(failures)} failed" if failures else "\nAll checks passed")
sys.exit(1 if failures else 0)
