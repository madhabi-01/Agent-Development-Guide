# metering_service.py
"""
Metering service: orchestrates usage recording and billing.
"""

from datetime import datetime, timedelta, UTC
from typing import Optional
import logging

from usage_tracker import UsageTracker, MemoryStorage
from billing_engine import BillingEngine
from models.dtos import UsageRecord, Invoice

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class MeteringService:
    def __init__(self, storage: Optional[UsageTracker] = None, billing_engine: Optional[BillingEngine] = None):
        # storage can be either a UsageTracker instance or None to auto-create one
        if isinstance(storage, UsageTracker):
            self.tracker = storage
        else:
            # If a storage object is passed in as BaseStorage, wrap it in UsageTracker
            self.tracker = UsageTracker(storage=storage) if storage else UsageTracker()
        self.billing_engine = billing_engine or BillingEngine()

    def record_usage(self, user_id: str, metric: str, quantity: float, timestamp: Optional[datetime] = None) -> str:
        ts = timestamp or datetime.now(UTC)
        rec = UsageRecord(user_id=user_id, metric=metric, quantity=quantity, timestamp=ts)
        self.tracker.record(rec)
        logger.debug("Recorded usage: %s", rec)
        return rec.record_id

    def bill_user(self, user_id: str, period_start: Optional[datetime] = None, period_end: Optional[datetime] = None) -> Invoice:
        # default: bill the last 30 days
        if period_end is None:
            period_end = datetime.utcnow()
        if period_start is None:
            period_start = period_end - timedelta(days=30)

        usage = self.tracker.get_usage(user_id, start=period_start, end=period_end)
        invoice = self.billing_engine.generate_invoice(user_id, usage, period_start, period_end)
        return invoice
