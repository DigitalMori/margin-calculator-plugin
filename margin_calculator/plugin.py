from typing import Any, Dict, List, Optional

from fastapi import APIRouter

from app.core.i18n import N_
from app.core.plugins import BasePlugin
from .router import api_router, web_router

PERMISSION = "margin_calculator:use"


class MarginCalculatorPlugin(BasePlugin):
    """Back-office margin calculator, listed in the sidebar plugins section."""

    id = "margin_calculator"
    name = "Margin Calculator"
    version = "1.0.0"
    description = "Calculates break-even price, net profit and VAT payable from the supplier list price and discount."
    author = "ZenShop Core Team"

    def get_permissions(self) -> List[Dict[str, str]]:
        return [{"code": PERMISSION, "description": N_("Use the margin calculator")}]

    def get_api_router(self) -> Optional[APIRouter]:
        return api_router

    def get_web_router(self) -> Optional[APIRouter]:
        return web_router

    def get_navigation_items(self) -> List[Dict[str, Any]]:
        return [
            {
                "title": N_("Margin calculator"),
                "url": "/backoffice/plugins/margin-calculator",
                "icon": "ti ti-calculator",
                "active_view": "margin_calculator",
                "permission": PERMISSION,
            }
        ]
