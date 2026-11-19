"""Margin calculation logic: break-even price, net profit and VAT payable (framework-agnostic)."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")
HUNDRED = Decimal("100")


@dataclass(frozen=True)
class SaleBreakdown:
    """Risultato dettagliato del calcolo della vendita."""

    list_price_inc_vat: Decimal
    list_price_exc_vat: Decimal
    discount_percent: Decimal
    vat_percent: Decimal
    supplier_cost_exc_vat: Decimal
    supplier_cost_inc_vat: Decimal
    break_even_price_inc_vat: Decimal
    selling_price_inc_vat: Decimal | None
    selling_price_exc_vat: Decimal | None
    customer_discount_percent: Decimal | None
    net_vat_payable: Decimal | None
    net_profit: Decimal | None


def parse_decimal(raw_value: str, field_name: str) -> Decimal:
    """Converte una stringa (con ',' o '.') in Decimal."""
    cleaned = raw_value.strip().replace(" ", "").replace(",", ".")
    if not cleaned:
        raise ValueError(f"Inserisci un valore per '{field_name}'.")
    try:
        return Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"Valore non valido per '{field_name}': {raw_value}") from exc


def round_currency(value: Decimal) -> Decimal:
    """Arrotonda un importo al centesimo, evitando '-0.00'."""
    rounded = value.quantize(CENT, rounding=ROUND_HALF_UP)
    return Decimal("0.00") if rounded == 0 else rounded


def calculate_sale(
    list_price_inc_vat: Decimal,
    discount_percent: Decimal,
    vat_percent: Decimal = Decimal("22"),
    selling_price_inc_vat: Decimal | None = None,
) -> SaleBreakdown:
    """Calcola prezzo di pareggio, guadagno netto e IVA dedotta da versare.

    La percentuale di sconto del fornitore si applica al prezzo di listino
    al netto dell'IVA.
    """
    if list_price_inc_vat < 0:
        raise ValueError("Il prezzo di listino non può essere negativo.")
    if not (Decimal("0") <= discount_percent <= HUNDRED):
        raise ValueError("La percentuale di sconto deve essere tra 0 e 100.")
    if vat_percent < 0:
        raise ValueError("L'aliquota IVA non può essere negativa.")
    if selling_price_inc_vat is not None and selling_price_inc_vat < 0:
        raise ValueError("Il prezzo di vendita non può essere negativo.")

    vat_multiplier = Decimal("1") + (vat_percent / HUNDRED)
    list_price_exc_vat = list_price_inc_vat / vat_multiplier
    supplier_cost_exc_vat = list_price_exc_vat * (Decimal("1") - discount_percent / HUNDRED)
    supplier_cost_inc_vat = supplier_cost_exc_vat * vat_multiplier
    vat_paid = supplier_cost_inc_vat - supplier_cost_exc_vat

    selling_price_exc_vat: Decimal | None = None
    customer_discount_percent: Decimal | None = None
    net_vat_payable: Decimal | None = None
    net_profit: Decimal | None = None

    if selling_price_inc_vat is not None:
        selling_price_exc_vat = selling_price_inc_vat / vat_multiplier
        vat_collected = selling_price_inc_vat - selling_price_exc_vat
        net_vat_payable = round_currency(vat_collected - vat_paid)
        net_profit = round_currency(selling_price_exc_vat - supplier_cost_exc_vat)
        selling_price_exc_vat = round_currency(selling_price_exc_vat)
        if list_price_inc_vat > 0:
            customer_discount_percent = round_currency(
                (Decimal("1") - (selling_price_inc_vat / list_price_inc_vat)) * HUNDRED
            )
        else:
            customer_discount_percent = Decimal("0.00")

    return SaleBreakdown(
        list_price_inc_vat=round_currency(list_price_inc_vat),
        list_price_exc_vat=round_currency(list_price_exc_vat),
        discount_percent=discount_percent,
        vat_percent=vat_percent,
        supplier_cost_exc_vat=round_currency(supplier_cost_exc_vat),
        supplier_cost_inc_vat=round_currency(supplier_cost_inc_vat),
        break_even_price_inc_vat=round_currency(supplier_cost_inc_vat),
        selling_price_inc_vat=(
            round_currency(selling_price_inc_vat) if selling_price_inc_vat is not None else None
        ),
        selling_price_exc_vat=selling_price_exc_vat,
        customer_discount_percent=customer_discount_percent,
        net_vat_payable=net_vat_payable,
        net_profit=net_profit,
    )
