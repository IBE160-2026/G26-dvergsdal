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


def test_the_css_points_to_the_hashed_fonts(collected):
    """A font address left plain inside the CSS would be cached for a year and never change."""
    root, paths = collected
    css = (root / paths["css/site.css"]).read_text(encoding="utf-8")
    font_urls = re.findall(r'url\("([^"]*fonts/[^"]*)"\)', css)
    assert len(font_urls) == 3
    for url in font_urls:
        assert HASHED.search(url), url
        assert (root / "css" / url).resolve().is_file(), url


def test_vercel_keeps_static_files_for_a_year():
    config = json.loads((BASE_DIR / "vercel.json").read_text(encoding="utf-8"))
    rules = {rule["source"]: rule["headers"] for rule in config["headers"]}
    assert rules["/static/(.*)"] == [
        {"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}
    ]


def test_every_static_address_in_a_template_goes_through_the_static_tag():
    """A hand-written `/static/...` address would keep its plain name and go stale for a year."""
    offenders = [
        str(path.relative_to(BASE_DIR))
        for folder in ("wedding", "guests", "dashboard")
        for path in (BASE_DIR / folder).rglob("*.html")
        if re.search(r"""(?:href|src|content)=["']/static/""", path.read_text(encoding="utf-8"))
    ]
    assert offenders == []


@pytest.mark.parametrize(
    "font",
    ["eb-garamond-roman.woff2", "imperial-script-400.woff2", "eb-garamond-italic.woff2"],
)
def test_preloaded_fonts_exist(font):
    assert finders.find(f"fonts/{font}")


def test_the_base_template_preloads_the_body_font_with_crossorigin(rf):
    """Fonts are always fetched in CORS mode; without `crossorigin` the preload is wasted."""
    html = render_to_string("wedding/base.html", request=rf.get("/"))
    preload = re.search(r'<link rel="preload"[^>]*eb-garamond-roman\.woff2[^>]*>', html)
    assert preload
    assert 'as="font"' in preload.group(0)
    assert "crossorigin" in preload.group(0)
    assert settings.STATIC_URL in preload.group(0)
