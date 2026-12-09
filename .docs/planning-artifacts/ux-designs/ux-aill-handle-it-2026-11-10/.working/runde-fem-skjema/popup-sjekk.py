"""Manual check for round five 2a (spec-runde-fem-skjema-tekst.md, MT-149).

Start the local server after `uv run manage.py seed_testdata`, then:
    uvx --with playwright python -I popup-sjekk.py <out-dir> [base-url]
(base-url defaults to http://127.0.0.1:8766). Walks Mona's form in Edge at
390 x 844, 320 x 568 and 180 x 320 and, on the days, overnight and allergy
steps, opens each pop-up and closes it with «Lukk», Esc and a tap on the
backdrop, checking that focus goes back to the button and that nothing
scrolls sideways. It also opens a pop-up with the keyboard alone, shoots it
under forced colours, shoots the wood «Fortsett» and «Se over svarene», and
tries the buttons with JavaScript off. Prints one line per check and saves
the screenshots in <out-dir>.
"""

import sys

from playwright.sync_api import sync_playwright

OUT = sys.argv[1]
BASE = (sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8766").rstrip("/")
CODE = "test-mona0000000000000"
FORM = f"{BASE}/{CODE}/svar/"
SIZES = ((390, 844), (320, 568), (180, 320))
POPUPS = (
    ("dager", "info-programmet", "Se programmet"),
    ("overnatting", "info-hardingasete", "Praktisk informasjon om Hardingasete"),
    ("allergier", "info-personvern", "Les mer om personvern"),
)
failures = []


def check(ok, text):
    print(("OK   " if ok else "FAIL ") + text)
    if not ok:
        failures.append(text)


def heading(pg):
    return pg.locator("h1").inner_text()


def no_sideways(pg, where):
    width = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
    check(width[0] <= width[1], f"{where}: document {width[0]} px, screen {width[1]} px")


def answer_and_continue(pg):
    """The first radio of each group, except «Nei» to consent; then the forward button."""
    names = pg.evaluate(
        "[...new Set([...document.querySelectorAll('#rsvp-form input[type=radio]')]"
        ".filter(i => i.name !== 'respondent').map(i => i.name))]"
    )
    for name in names:
        radios = pg.locator(f"input[name='{name}']")
        (radios.last if name.startswith("consent_") else radios.first).check()
    with pg.expect_navigation():
        pg.locator("button[value=continue]:visible").click()
    pg.wait_for_load_state("networkidle")


def walk_to(pg, slug):
    pg.goto(FORM, wait_until="networkidle")
    for _ in range(7):
        if pg.url.rstrip("/").endswith(slug) or (slug == "" and pg.url == FORM):
            return
        answer_and_continue(pg)
    raise SystemExit(f"did not reach {slug}: {pg.url} {heading(pg)}")


def dialog_open(pg, dialog_id):
    return pg.evaluate(f"document.getElementById('{dialog_id}').open")


def focused_is_opener(pg, dialog_id):
    return pg.evaluate(f"document.activeElement?.dataset?.infoDialog === '{dialog_id}'")


def try_popup(pg, slug, dialog_id, label, size):
    tag = f"{size[0]}x{size[1]} {slug}"
    opener = pg.locator(f"[data-info-dialog='{dialog_id}']")
    check(opener.inner_text().strip() == label, f"{tag}: button reads «{label}»")
    no_sideways(pg, f"{tag} step")
    pg.screenshot(path=f"{OUT}/{size[0]}-{slug}-steg.png", full_page=True)
    for how in ("lukk", "esc", "backdrop"):
        opener.click()
        check(dialog_open(pg, dialog_id), f"{tag}: opens ({how})")
        check(
            pg.evaluate("document.activeElement?.hasAttribute('data-info-dialog-close')"),
            f"{tag}: focus starts on «Lukk»",
        )
        if how == "lukk":
            no_sideways(pg, f"{tag} pop-up")
            body = pg.locator(f"#{dialog_id} .info-dialog__body")
            scrolls = body.evaluate("b => b.scrollHeight > b.clientHeight")
            box = pg.locator(f"#{dialog_id}").bounding_box()
            check(
                box["height"] <= size[1],
                f"{tag}: pop-up {box['height']:.0f} px fits the screen; body scrolls: {scrolls}",
            )
            # Nothing inside is wider than the pop-up, so the sheet never slides away.
            fits = pg.evaluate(
                f"""(() => {{
                    const d = document.getElementById('{dialog_id}');
                    const b = d.querySelector('.info-dialog__body');
                    const h = d.querySelector('.info-dialog__head');
                    return [d.scrollLeft, h.scrollWidth - h.clientWidth, b.scrollWidth - b.clientWidth];
                }})()"""
            )
            check(fits == [0, 0, 0], f"{tag}: no sideways overflow in the pop-up {fits}")
            pg.screenshot(path=f"{OUT}/{size[0]}-{slug}-popup.png")
            pg.locator(f"#{dialog_id} [data-info-dialog-close]").click()
        elif how == "esc":
            pg.keyboard.press("Escape")
        else:
            pg.mouse.click(2, 2)
        check(not dialog_open(pg, dialog_id), f"{tag}: closes with {how}")
        check(focused_is_opener(pg, dialog_id), f"{tag}: focus back on the button after {how}")


def keyboard_only(pg, slug, dialog_id):
    """Tab to the button, open with Enter (Space for links too), scroll with the keys, close with Esc."""
    pg.evaluate("document.activeElement?.blur()")
    for _ in range(40):
        pg.keyboard.press("Tab")
        if focused_is_opener(pg, dialog_id):
            break
    check(focused_is_opener(pg, dialog_id), f"keyboard {slug}: Tab reaches the button")
    pg.keyboard.press("Enter")
    check(dialog_open(pg, dialog_id), f"keyboard {slug}: Enter opens")
    pg.keyboard.press("Tab")
    body_focused = pg.evaluate("document.activeElement?.classList.contains('info-dialog__body')")
    check(body_focused, f"keyboard {slug}: Tab goes from «Lukk» to the body")
    before = pg.locator(f"#{dialog_id} .info-dialog__body").evaluate("b => b.scrollTop")
    pg.keyboard.press("PageDown")
    pg.wait_for_timeout(600)  # the browser scrolls smoothly
    after = pg.locator(f"#{dialog_id} .info-dialog__body").evaluate("b => b.scrollTop")
    check(after > before, f"keyboard {slug}: PageDown scrolls the body ({before} -> {after})")
    pg.screenshot(path=f"{OUT}/tastatur-{slug}.png")
    pg.keyboard.press("Escape")
    check(not dialog_open(pg, dialog_id), f"keyboard {slug}: Esc closes")
    if slug != "allergier":
        pg.keyboard.press("Space")
        check(dialog_open(pg, dialog_id), f"keyboard {slug}: Space opens the link-button")
        pg.keyboard.press("Escape")


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for size in SIZES:
        context = browser.new_context(viewport={"width": size[0], "height": size[1]})
        pg = context.new_page()
        for slug, dialog_id, label in POPUPS:
            walk_to(pg, slug)
            try_popup(pg, slug, dialog_id, label, size)
        context.close()

    # The heading, the wood buttons, the keyboard and forced colours at 390.
    context = browser.new_context(viewport={"width": 390, "height": 844})
    pg = context.new_page()
    walk_to(pg, "overnatting")
    check(heading(pg) == "Skal dere bo på Hardingasete?", f"heading: {heading(pg)}")
    forward = pg.locator("button[value=continue]:visible")
    check(forward.inner_text() == "Fortsett", "overnight: «Fortsett»")
    check(
        "treknapp" in forward.evaluate("b => getComputedStyle(b).borderImageSource"),
        "overnight: wood",
    )
    forward.screenshot(path=f"{OUT}/fortsett.png")
    for slug, dialog_id, _ in POPUPS:
        walk_to(pg, slug)
        keyboard_only(pg, slug, dialog_id)
    walk_to(pg, "fjelltur")
    forward = pg.locator("button[value=continue]:visible")
    check(forward.inner_text() == "Se over svarene", f"hike: «{forward.inner_text()}»")
    forward.scroll_into_view_if_needed()
    pg.screenshot(path=f"{OUT}/se-over-svarene.png")
    context.close()

    context = browser.new_context(viewport={"width": 390, "height": 844}, forced_colors="active")
    pg = context.new_page()
    for slug, dialog_id, _ in POPUPS:
        walk_to(pg, slug)
        pg.locator(f"[data-info-dialog='{dialog_id}']").click()
        pg.screenshot(path=f"{OUT}/tvungne-farger-{slug}.png")
        pg.keyboard.press("Escape")
    walk_to(pg, "fjelltur")
    pg.locator("button[value=continue]:visible").scroll_into_view_if_needed()
    pg.screenshot(path=f"{OUT}/tvungne-farger-se-over-svarene.png")
    context.close()

    # Without JavaScript the two links open the pages in a new tab and the privacy
    # button keeps the step and opens the privacy page.
    context = browser.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False)
    pg = context.new_page()
    for slug, dialog_id, _ in POPUPS[:2]:
        walk_to(pg, slug)
        with context.expect_page() as new_tab:
            pg.locator(f"[data-info-dialog='{dialog_id}']").click()
        tab = new_tab.value
        tab.wait_for_load_state()
        check(tab.url.startswith(f"{BASE}/{CODE}/"), f"no JS {slug}: new tab {tab.url}")
        check(pg.url.rstrip("/").endswith(slug), f"no JS {slug}: the form stays")
        tab.close()
    walk_to(pg, "allergier")
    pg.locator("[data-info-dialog='info-personvern']").click()
    pg.wait_for_load_state()
    check("/personvern/" in pg.url and "steg=allergier" in pg.url, f"no JS allergier: {pg.url}")
    context.close()
    browser.close()

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
