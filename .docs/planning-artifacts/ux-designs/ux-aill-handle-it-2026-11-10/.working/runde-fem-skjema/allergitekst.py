"""Prototype for round five 2a: the allergy step's text now and shortened.

Start the local server on port 8765 after `uv run manage.py seed_testdata`, then:
    uvx --with playwright python -I allergitekst.py <out-dir>
Walks Mona's form to «Allergier og matbehov» and screenshots the top of the
sheet as it is (N) and with the shorter text (K). The K text was Claude's
first draft; Rikke replaced it with her own wording, the three sentences now
in rsvp/includes/consent_text.html.
"""

import sys

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/test-mona0000000000000/svar/"
OUT = sys.argv[1]
SHORT = """(() => {
  const t = document.getElementById('samtykke-tekst');
  t.innerHTML = '<p>Vi lagrer allergiopplysningene bare for dem dere sier ja for, og bare så kjøkkenet kan lage mat dere tåler. Dere kan trekke samtykket tilbake når som helst.</p>';
  const notes = [...document.querySelectorAll('p.form-note')];
  const btn = notes.find(p => p.querySelector('button[value=privacy]'));
  btn.innerHTML = '<button class="button button--secondary" type="button">Les mer om personvern</button>';
  notes.find(p => p.textContent.includes('blir tatt vare på')).remove();
})()"""


def walk(pg):
    pg.goto(BASE, wait_until="networkidle")
    for _ in range(6):
        if "Allergier" in pg.locator("h1").inner_text():
            return
        for name in pg.evaluate(
            "[...new Set([...document.querySelectorAll('input[type=radio]')].map(i => i.name))]"
        ):
            pg.locator(f"input[name='{name}']").first.check()
        pg.locator("button[value=continue]:visible").click()
        pg.wait_for_load_state("networkidle")
    raise SystemExit("did not reach the allergy step: " + pg.locator("h1").inner_text())


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    for key in ("N", "K"):
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        walk(pg)
        if key == "K":
            pg.evaluate(SHORT)
        pg.evaluate("document.fonts.ready")
        top = pg.evaluate("document.querySelector('h1').getBoundingClientRect().top + scrollY - 16")
        end = pg.evaluate(
            "document.querySelector('fieldset.allergy-group legend').getBoundingClientRect().bottom + scrollY + 12"
        )
        pg.screenshot(
            path=f"{OUT}/{key}.png",
            clip={"x": 0, "y": top, "width": 390, "height": end - top},
            full_page=True,
        )
        pg.close()
    b.close()
