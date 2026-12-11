"""Manual check for round five 2b (spec-runde-fem-dager.md, MT-150).

Start the local server after `uv run manage.py seed_testdata`, then:
    uvx --with playwright python -I dager-sjekk.py <out-dir> [base-url]
(base-url defaults to http://127.0.0.1:8771). In Edge at 390 x 844 and
320 x 568 it walks Mona's days step with each of the three choices, with
JavaScript on and off; takes Synne through Thursday alone to «se over»; and
opens the admin overview's «Kommer torsdag». Prints one line per check and
saves the screenshots in <out-dir> (resultat.jpg is a sheet of them).
"""

import sys

from playwright.sync_api import sync_playwright

OUT = sys.argv[1]
BASE = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8771").rstrip("/")
MONA = f"{BASE}/test-mona0000000000000/svar/"
SYNNE = f"{BASE}/test-synne000000000000/svar/"
SIZES = ((390, 844), (320, 568))
failures = []


def check(ok, text):
    print(("OK   " if ok else "FAIL ") + text)
    if not ok:
        failures.append(text)


def no_sideways(pg, where):
    width = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
    check(width[0] <= width[1], f"{where}: document {width[0]} px, screen {width[1]} px")


def groups_state(pg):
    """(hidden, number of enabled day boxes) for the day groups."""
    return pg.evaluate(
        "(() => { const g = document.querySelector('[data-day-groups]');"
        " return [g.hidden, [...g.querySelectorAll('input[type=checkbox]')]"
        ".filter(b => !b.disabled).length]; })()"
    )


def forward(pg):
    with pg.expect_navigation():
        pg.locator("button[value=continue]:visible").click()
    pg.wait_for_load_state("networkidle")


def mona_to_days(pg):
    pg.goto(MONA)
    for radio in pg.locator("input[type=radio][value=yes]").all():
        radio.check()
    forward(pg)
    check("/dager/" in pg.url, f"Mona on the days step ({pg.url})")


def js_on(browser, w, h):
    tag = f"{w}x{h} JS"
    ctx = browser.new_context(viewport={"width": w, "height": h})
    pg = ctx.new_page()
    mona_to_days(pg)
    check(pg.locator("h1").inner_text() == "Hvilke dager skal dere være med?", f"{tag}: question")
    check(pg.locator("input[name=whole]").count() == 3, f"{tag}: three choices")
    check(groups_state(pg) == [True, 0], f"{tag}: groups hidden and disabled at first")
    pg.locator("#whole_pick").check()
    check(groups_state(pg) == [False, 8], f"{tag}: choice 3 shows 2 x 4 boxes at once")
    no_sideways(pg, f"{tag} choice 3")
    pg.screenshot(path=f"{OUT}/{w}-js-valg3.png", full_page=True)
    for choice in ("weekend", "early"):
        pg.locator(f"#whole_{choice}").check()
        check(groups_state(pg) == [True, 0], f"{tag}: {choice} hides the groups again")
    pg.screenshot(path=f"{OUT}/{w}-js-valg2.png", full_page=True)
    forward(pg)
    check("/overnatting/" in pg.url, f"{tag}: choice 2 goes on to overnight")
    pg.goto(MONA + "dager/")
    check(pg.locator("#whole_early").is_checked(), f"{tag}: choice 2 is kept")
    pg.locator("#whole_pick").check()
    pg.locator("input[type=checkbox][value=sat]").first.check()
    pg.locator("input[type=checkbox][value=sat]").last.check()
    forward(pg)
    pg.goto(MONA + "dager/")
    check(groups_state(pg)[0] is False, f"{tag}: a stored choice 3 reopens with the groups shown")
    ctx.close()


def js_off(browser, w, h):
    tag = f"{w}x{h} no JS"
    ctx = browser.new_context(viewport={"width": w, "height": h}, java_script_enabled=False)
    pg = ctx.new_page()
    mona_to_days(pg)
    check(groups_state_no_js(pg) is True, f"{tag}: groups hidden")
    pg.locator("#whole_pick").check()
    forward(pg)
    check(pg.url.endswith("#velg-dager"), f"{tag}: «Fortsett» reveals the groups ({pg.url})")
    check(groups_state_no_js(pg) is False, f"{tag}: groups shown")
    no_sideways(pg, f"{tag} groups")
    pg.screenshot(path=f"{OUT}/{w}-nojs-valg3.png", full_page=True)
    for box in pg.locator("input[type=checkbox][value=fri]").all():
        box.check()
    forward(pg)
    check("/overnatting/" not in pg.url, f"{tag}: Friday only has no overnight step ({pg.url})")
    for choice in ("weekend", "early"):
        pg.goto(MONA + "dager/")
        pg.locator(f"#whole_{choice}").check()
        forward(pg)
        check("/overnatting/" in pg.url, f"{tag}: {choice} goes on to overnight")
    ctx.close()


def groups_state_no_js(pg):
    return pg.locator("[data-day-groups]").get_attribute("hidden") is not None


def thursday_only(browser, w, h):
    tag = f"{w}x{h} Synne"
    ctx = browser.new_context(viewport={"width": w, "height": h})
    pg = ctx.new_page()
    pg.goto(SYNNE + "dager/")
    pg.wait_for_load_state("networkidle")
    pg.locator("#whole_pick").check()
    for box in pg.locator("input[type=checkbox]").all():
        box.uncheck()
    pg.locator("input[type=checkbox][value=thu]").check()
    forward(pg)
    check("/allergier/" in pg.url, f"{tag}: Thursday alone goes to allergies ({pg.url})")
    forward(pg)
    check("/se-over/" in pg.url, f"{tag}: on to «se over»")
    text = pg.locator("main").inner_text()
    check("Synne: torsdag 25. mai" in text, f"{tag}: «Synne: torsdag 25. mai»")
    check("Overnatting" not in text, f"{tag}: no overnight block")
    no_sideways(pg, f"{tag} se over")
    pg.screenshot(path=f"{OUT}/{w}-synne-se-over.png", full_page=True)
    ctx.close()


def overview(browser, w, h):
    tag = f"{w}x{h} admin"
    ctx = browser.new_context(viewport={"width": w, "height": h})
    pg = ctx.new_page()
    pg.goto(f"{BASE}/admin/logg-inn/")
    pg.fill("input[name=username]", "testpar")
    pg.fill("input[name=password]", "bryllup-test-2028")
    with pg.expect_navigation():
        pg.click("button[type=submit]")
    panel = pg.locator("section, div").filter(has_text="Kommer torsdag").last
    check(pg.get_by_text("Kommer torsdag").count() >= 1, f"{tag}: «Kommer torsdag» panel")
    check("Eva" in panel.inner_text(), f"{tag}: Eva named in the panel")
    check("Fjelltur" not in pg.locator("body").inner_text(), f"{tag}: no «Fjelltur»")
    no_sideways(pg, tag)
    pg.get_by_text("Kommer torsdag").first.scroll_into_view_if_needed()
    pg.screenshot(path=f"{OUT}/{w}-admin-torsdag.png")
    ctx.close()


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for w, h in SIZES:
        js_on(browser, w, h)
        js_off(browser, w, h)
        thursday_only(browser, w, h)
        overview(browser, w, h)
    browser.close()

print(f"{len(failures)} failures")
sys.exit(1 if failures else 0)
