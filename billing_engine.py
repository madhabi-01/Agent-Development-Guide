# billing_engine.py
"""
Billing engine: simple tiered pricing and invoice creation.
"""

from datetime import datetime
from uuid import uuid4
from typing import Dict, List, Optional, Union, TypedDict

class PricingTier(TypedDict, total=False):
    up_to: Optional[float]
    unit_price: float
import logging

from models.dtos import InvoiceLine, Invoice, UsageRecord

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class PricingError(Exception):
    pass


class BillingEngine:
    """
    Example pricing model:
      - price_per_unit (default)
      - optional metric-specific tiers: [{"up_to": 1000, "unit_price": 0.01}, {"up_to": None, "unit_price": 0.007}]
    """

    def __init__(self, pricing_config: Optional[Dict[str, List[PricingTier]]] = None, default_price: float = 0.01):
        """Initialize BillingEngine with pricing configuration.
        
        Args:
            pricing_config: Dictionary mapping metrics to their pricing tiers
            default_price: Default price per unit when no tiers defined
        """
        self.pricing_config = pricing_config or {}
        self.default_price = default_price

    def _get_tiers(self, metric: str) -> Optional[List[PricingTier]]:
        """Get pricing tiers for a metric."""
        return self.pricing_config.get(metric)

    def price_quantity(self, metric: str, quantity: float) -> tuple[float, List[InvoiceLine]]:
        """Calculate price for quantity using tiers.
        
        Args:
            metric: The usage metric to price
            quantity: Amount to price
            
        Returns:
            Tuple of (total_price, invoice_lines)
            
        Raises:
            PricingError: If pricing tiers don't cover full quantity
        """
        tiers = self._get_tiers(metric)
        if not tiers:
            unit = self.default_price
            total = quantity * unit
            return total, [InvoiceLine(metric=metric, quantity=quantity, unit_price=unit, line_total=total)]

        remaining = quantity
        lines: List[InvoiceLine] = []
        total = 0.0
        for tier in tiers:
            up_to = tier.get("up_to")
            unit_price = float(tier["unit_price"])
            if up_to is None:
                qty = remaining
            else:
                qty = min(remaining, max(0, up_to))
            if qty <= 0:
                continue
            line_total = qty * unit_price
            lines.append(InvoiceLine(metric=metric, quantity=qty, unit_price=unit_price, line_total=line_total))
            total += line_total
            remaining -= qty
            if remaining <= 0:
                break
        if remaining > 0:
            raise PricingError("Pricing tiers did not cover all quantity")
        return total, lines

    def generate_invoice(self, user_id: str, usage_records: List[UsageRecord], period_start: datetime, period_end: datetime) -> Invoice:
        """Generate an invoice for user's usage during the specified period.
        
        Args:
            user_id: User to generate invoice for
            usage_records: List of usage records to bill
            period_start: Start of billing period
            period_end: End of billing period
            
        Returns:
            Generated invoice with usage-based line items
        """
        # aggregate by metric
        agg: Dict[str, float] = {}
        for u in usage_records:
            agg[u.metric] = agg.get(u.metric, 0.0) + float(u.quantity)

        lines: List[InvoiceLine] = []
        total = 0.0
        for metric, qty in agg.items():
            metric_total, metric_lines = self.price_quantity(metric, qty)
            lines.extend(metric_lines)
            total += metric_total

        invoice = Invoice(
            invoice_id=str(uuid4()),
            user_id=user_id,
            period_start=period_start,
            period_end=period_end,
            lines=lines,
            total=round(total, 6),
        )
        logger.info("Generated invoice %s for user %s total=%s", invoice.invoice_id, user_id, invoice.total)
        return invoice
