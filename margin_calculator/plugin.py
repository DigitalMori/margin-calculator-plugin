from typing import Dict, List

from app.core.i18n import N_
from app.core.plugin_contracts import BasePlugin

PERMISSION = "margin_calculator:use"
PAGE_SLUG = "calculator"


class MarginCalculatorPlugin(BasePlugin):
    """Back-office margin calculator. Declares its page and sidebar entry; the ZenShop core serves it."""

    id = "margin_calculator"
    name = "Margin Calculator"
    version = "1.2.1"
    description = "Calculates break-even price, net profit and VAT payable from the supplier list price and discount."
    author = "ZenShop Core Team"

    def get_permissions(self) -> List[Dict[str, str]]:
        return [{"code": PERMISSION, "description": N_("Use the margin calculator")}]

    def get_backoffice_pages(self) -> List[Dict[str, str]]:
        return [
            {
                "slug": PAGE_SLUG,
                "template": "margin_calculator/templates/margin_calculator.jinja2",
                "permission": PERMISSION,
                "active_view": "margin_calculator",
            }
        ]

    def get_backoffice_overlays(self) -> List[Dict[str, str]]:
        """Floating calculator button on every backoffice page (needs ZenShop core support)."""
        return [
            {
                "template": "margin_calculator/templates/overlay.jinja2",
                "permission": PERMISSION,
            }
        ]

    def get_navigation_items(self) -> List[Dict[str, str]]:
        return [
            {
                "title": N_("Margin calculator"),
                "url": "/backoffice/plugins/margin_calculator/" + PAGE_SLUG,
                "icon": "ti ti-calculator",
                "active_view": "margin_calculator",
                "permission": PERMISSION,
            }
        ]
