"""Static files can be cached for a year on the host (speed story, 2026-12-06, NFR-7).

Production collects every file under a name with a hash of its content
(`STORAGES` in `config/settings.py`), and `vercel.json` tells phones to keep
`/static/` for a year. These tests prove the two halves fit: `collectstatic`
with the manifest storage succeeds on the real files and rewrites the font
addresses inside the CSS, the header is there, and the preloaded fonts exist.
"""

import json
import re
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.template.loader import render_to_string

BASE_DIR = Path(__file__).resolve().parent.parent
MANIFEST_STORAGE = "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
MONA = "test-mona0000000000000"  # seed.toml: has not answered
HASHED = re.compile(r"\.[0-9a-f]{12}\.")


@pytest.fixture
def collected(tmp_path, settings):
    """Run `collectstatic` the way the host does, with the production storage."""
    settings.STATIC_ROOT = tmp_path
    settings.STORAGES = {**settings.STORAGES, "staticfiles": {"BACKEND": MANIFEST_STORAGE}}
    call_command("collectstatic", interactive=False, verbosity=0)
    manifest = json.loads((tmp_path / "staticfiles.json").read_text(encoding="utf-8"))
    return tmp_path, manifest["paths"]


def test_every_collected_file_gets_a_hashed_name(collected):
    _, paths = collected
    assert paths, "collectstatic found no files"
    for original, hashed in paths.items():
        assert HASHED.search(hashed), f"{original} kept its plain name"


def test_every_file_address_in_the_collected_css_is_hashed(collected):
    """A plain address inside a CSS file would never change; `data:` and `#id` are not files."""
    root, paths = collected
    checked = 0
    for original, hashed in paths.items():
        if not original.endswith(".css"):
            continue
        css = (root / hashed).read_text(encoding="utf-8")
        for url in re.findall(r"""url\(\s*["']?([^"')]+)["']?\s*\)""", css):
            if url.startswith(("data:", "#", "%23")):
                continue
            assert HASHED.search(url), f"{original}: {url}"
            assert ((root / hashed).parent / url).resolve().is_file(), f"{original}: {url}"
            checked += 1
    assert checked, "no file addresses found in the CSS"


def _template_files():
    return [
        path
        for folder in ("wedding", "guests", "dashboard", "config")
        for path in (BASE_DIR / folder).rglob("*.html")
    ]


def test_every_static_name_in_a_template_is_in_the_collected_manifest(collected):
    """With the manifest a misspelt `{% static %}` name fails the whole page, not one file."""
    _, paths = collected
    names = {
        name
        for path in _template_files()
        for name in re.findall(r"""{%\s*static\s+["']([^"']+)["']""", path.read_text("utf-8"))
    }
    assert names
    assert sorted(name for name in names if name not in paths) == []


def test_vercel_keeps_only_hashed_static_names_for_a_year(collected):
    """A plain name (`site.css`, also collected) must not be kept for a year: it can change."""
    _, paths = collected
    config = json.loads((BASE_DIR / "vercel.json").read_text(encoding="utf-8"))
    [rule] = config["headers"]
    assert rule["headers"] == [
        {"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}
    ]
    source = re.compile(rf"^{rule['source']}$")
    for original, hashed in paths.items():
        assert source.match(f"/static/{hashed}"), hashed
        assert not source.match(f"/static/{original}"), original


def test_no_hand_written_static_address_in_templates_scripts_or_styles():
    """A `/static/...` address or `STATIC_URL` outside `{% static %}` would keep its plain name."""
    files = [
        *_template_files(),
        *(BASE_DIR / "static").rglob("*.js"),
        *(BASE_DIR / "static").rglob("*.css"),
    ]
    offenders = [
        str(path.relative_to(BASE_DIR))
        for path in files
        if re.search(r"""["'(]/static/|{{\s*STATIC_URL""", path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


def _font_preloads(html):
    """The preloaded font files, each checked for `as="font"` and `crossorigin`.

    Fonts are always fetched in CORS mode; without `crossorigin` the preload is wasted.
    """
    links = re.findall(r'<link rel="preload"[^>]*>', html)
    for link in links:
        assert 'as="font"' in link, link
        assert 'type="font/woff2"' in link, link
        assert "crossorigin" in link, link
    return [re.search(r'href="([^"]+)"', link).group(1) for link in links]


def test_every_page_preloads_the_body_font(rf):
    html = render_to_string("wedding/base.html", request=rf.get("/"))
    assert _font_preloads(html) == [f"{settings.STATIC_URL}fonts/eb-garamond-roman.woff2"]


@pytest.mark.django_db
@pytest.mark.usefixtures("seeded")
def test_the_front_page_also_preloads_the_hero_s_two_fonts(client):
    html = client.get(f"/{MONA}/").content.decode()
    assert _font_preloads(html) == [
        f"{settings.STATIC_URL}fonts/{name}"
        for name in (
            "eb-garamond-roman.woff2",
            "imperial-script-400.woff2",
            "eb-garamond-italic.woff2",
        )
    ]
    for href in _font_preloads(html):
        assert finders.find(href.removeprefix(settings.STATIC_URL)), href
