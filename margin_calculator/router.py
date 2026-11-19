from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.core.permissions import require_permission
from .calculator import SaleBreakdown, calculate_sale, parse_decimal
from app.routes.backoffice_guard import require_backoffice_permission
from app.routes.web_common import render_backoffice_template
from app.schemas.user import UserInternal

PERMISSION = "margin_calculator:use"

api_router = APIRouter(prefix="/margin-calculator", tags=["Plugin: Margin Calculator"])
web_router = APIRouter(prefix="/margin-calculator", include_in_schema=False)


class MarginResult(BaseModel):
    list_price_inc_vat: Decimal
    list_price_exc_vat: Decimal
    discount_percent: Decimal
    vat_percent: Decimal
    supplier_cost_exc_vat: Decimal
    supplier_cost_inc_vat: Decimal
    break_even_price_inc_vat: Decimal
    selling_price_inc_vat: Optional[Decimal] = None
    selling_price_exc_vat: Optional[Decimal] = None
    customer_discount_percent: Optional[Decimal] = None
    net_vat_payable: Optional[Decimal] = None
    net_profit: Optional[Decimal] = None


def _result(breakdown: SaleBreakdown) -> MarginResult:
    return MarginResult(**vars(breakdown))


@api_router.get("/calculate", response_model=MarginResult, summary="Calculate break-even price and margin")
def calculate(
    list_price: str = Query(..., description="List price, VAT included"),
    discount: str = Query("0", description="Supplier discount, percent"),
    vat: str = Query("22", description="VAT rate, percent"),
    selling_price: Optional[str] = Query(None, description="Selling price, VAT included"),
    current_user: UserInternal = Depends(require_permission(PERMISSION)),
):
    """Break-even price and, given a selling price, net profit and VAT payable."""
    try:
        return _result(
            calculate_sale(
                parse_decimal(list_price, "list_price"),
                parse_decimal(discount, "discount"),
                parse_decimal(vat, "vat"),
                parse_decimal(selling_price, "selling_price") if selling_price and selling_price.strip() else None,
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@web_router.get("", response_class=HTMLResponse)
def margin_calculator_page(
    request: Request,
    current_user: UserInternal = Depends(require_backoffice_permission(PERMISSION)),
):
    return render_backoffice_template(
        request=request,
        view_template="margin_calculator/templates/margin_calculator.jinja2",
        active_view="margin_calculator",
        user=current_user,
    )
