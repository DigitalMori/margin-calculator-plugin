"""Margin Calculator plugin: declared page/navigation and the page served by the ZenShop core.

Run from a ZenShop checkout (it needs ZenShop's conftest and database fixtures):
install the plugin as app/plugins/margin_calculator, copy this file into ZenShop/tests/ and run pytest.
"""

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.plugins import plugin_manager
from app.main import app
from tests.conftest import ADMIN_HEADERS

client = TestClient(app)
PAGE_URL = "/backoffice/plugins/margin_calculator/calculator"
STATIC_URL = "/plugins/margin_calculator/static"


def _plugin_dir() -> Path:
    plugin = plugin_manager.get_plugin("margin_calculator")
    return Path(sys.modules[type(plugin).__module__].__file__).resolve().parent


def test_declared_page_and_navigation_match():
    plugin = plugin_manager.get_plugin("margin_calculator")
    assert plugin is not None, "install the plugin in ZenShop first"
    (page,) = plugin.get_backoffice_pages()
    (nav,) = plugin.get_navigation_items()
    assert nav["url"] == f"/backoffice/plugins/margin_calculator/{page['slug']}"
    assert nav["permission"] == page["permission"]
    assert page["template"].startswith("margin_calculator/")


@pytest.fixture
def enabled(monkeypatch):
    monkeypatch.setattr(plugin_manager.registry, "is_enabled", lambda plugin_id, session=None: True)
    monkeypatch.setitem(plugin_manager._enabled_cache, "margin_calculator", True)


def test_page_is_served_and_listed_after_the_standard_sidebar(enabled):
    res = client.get(PAGE_URL, headers=ADMIN_HEADERS)
    assert res.status_code == 200, res.text[:300]
    html = res.text
    assert 'id="mcListPrice"' in html
    sidebar = html.index('id="sidebar"')
    assert html.index('href="/backoffice/settings"', sidebar) < html.index(f'href="{PAGE_URL}"', sidebar)


def test_unknown_page_is_404(enabled):
    assert client.get("/backoffice/plugins/margin_calculator/nope", headers=ADMIN_HEADERS).status_code == 404


def test_disabled_plugin_page_is_404(monkeypatch):
    monkeypatch.setattr(plugin_manager.registry, "is_enabled", lambda plugin_id, session=None: False)
    assert client.get(PAGE_URL, headers=ADMIN_HEADERS).status_code == 404


def test_italian_catalog_translates_every_message():
    from app.core.i18n import get_translator

    catalog = json.loads((_plugin_dir() / "locales/it.json").read_text("utf-8"))
    translate = get_translator("it")
    assert translate("Margin calculator") == "Calcolatore di margine"
    assert all(translate(msgid) == msgstr for msgid, msgstr in catalog.items())
    assert get_translator("en")("Margin calculator") == "Margin calculator"


def test_floating_calculator_on_other_backoffice_pages(enabled):
    html = client.get("/backoffice/settings", headers=ADMIN_HEADERS).text
    assert 'id="mcwToggle"' in html and 'id="mcwListPrice"' in html


def test_floating_calculator_hidden_on_the_full_page(enabled):
    html = client.get(PAGE_URL, headers=ADMIN_HEADERS).text
    assert 'id="mcListPrice"' in html
    assert 'id="mcwToggle"' not in html


def test_floating_calculator_absent_when_plugin_disabled(monkeypatch):
    monkeypatch.setitem(plugin_manager._enabled_cache, "margin_calculator", False)
    html = client.get("/backoffice/settings", headers=ADMIN_HEADERS).text
    assert 'id="mcwToggle"' not in html


def test_pages_load_the_static_assets_without_inline_scripts(enabled):
    html = client.get(PAGE_URL, headers=ADMIN_HEADERS).text
    assert f'src="{STATIC_URL}/calculator.js' in html
    assert f'href="{STATIC_URL}/calculator.css' in html
    assert 'data-msg-list="' in html and "calculate(" not in html
    assert f'src="{STATIC_URL}/overlay.js' in client.get("/backoffice/settings", headers=ADMIN_HEADERS).text


@pytest.mark.parametrize("name, media_type", [
    ("calculator.js", "text/javascript"),
    ("overlay.js", "text/javascript"),
    ("calculator.css", "text/css"),
])
def test_static_assets_are_served_by_the_core(enabled, name, media_type):
    res = client.get(f"{STATIC_URL}/{name}")
    assert res.status_code == 200
    assert res.headers["content-type"].startswith(media_type)
    assert res.content == (_plugin_dir() / "static" / name).read_bytes()


def test_static_assets_absent_when_plugin_disabled(monkeypatch):
    monkeypatch.setattr(plugin_manager, "is_enabled", lambda plugin_id, session=None: False)
    assert client.get(f"{STATIC_URL}/calculator.js").status_code == 404
