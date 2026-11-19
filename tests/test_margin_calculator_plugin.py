"""Margin Calculator plugin: sidebar placement under Purchases, page and calculation API."""

from decimal import Decimal

from app.plugins.margin_calculator.calculator import calculate_sale
from app.plugins.margin_calculator.plugin import MarginCalculatorPlugin


def test_navigation_item():
    (item,) = MarginCalculatorPlugin().get_navigation_items()
    assert item["url"] == "/backoffice/plugins/margin-calculator"


def test_calculate_sale_break_even():
    result = calculate_sale(Decimal("122"), Decimal("10"), Decimal("22"), Decimal("122"))
    assert result.break_even_price_inc_vat == Decimal("109.80")
    assert result.net_profit == Decimal("10.00")
    assert result.net_vat_payable == Decimal("2.20")


import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.plugins import plugin_manager
from app.main import app
from tests.conftest import ADMIN_HEADERS

client = TestClient(app)


@pytest.fixture
def enabled(monkeypatch):
    monkeypatch.setattr(plugin_manager.registry, "is_enabled", lambda plugin_id, session=None: True)
    monkeypatch.setitem(plugin_manager._enabled_cache, "margin_calculator", True)


def test_calculate_endpoint(enabled):
    res = client.get(
        f"{settings.API_V1_STR}/plugins/margin-calculator/calculate",
        params={"list_price": "122", "discount": "10", "selling_price": "122"},
        headers=ADMIN_HEADERS,
    )
    assert res.status_code == 200, res.text
    assert Decimal(res.json()["break_even_price_inc_vat"]) == Decimal("109.80")


def test_calculate_endpoint_rejects_bad_input(enabled):
    res = client.get(
        f"{settings.API_V1_STR}/plugins/margin-calculator/calculate",
        params={"list_price": "abc"},
        headers=ADMIN_HEADERS,
    )
    assert res.status_code == 422


def test_page_renders_and_sidebar_lists_it_after_all_standard_items(enabled):
    res = client.get("/backoffice/plugins/margin-calculator", headers=ADMIN_HEADERS)
    assert res.status_code == 200, res.text[:300]
    html = res.text
    plugin_link = html.index('href="/backoffice/plugins/margin-calculator"', html.index('id="sidebar"'))
    assert html.index('href="/backoffice/settings"') < plugin_link
