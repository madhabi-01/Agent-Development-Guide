# usage_monitoring.py
"""
Usage monitoring and billing system.
Provides functions to track and report usage metrics.
"""
from datetime import datetime, timedelta, timezone, UTC
from typing import Dict, List, Optional, Any
import json
from metering_service import MeteringService
from models.dtos import UsageRecord

class UsageMonitor:
    """Handles usage monitoring and reporting."""
    
    def __init__(self, metering_service: Optional[MeteringService] = None):
        """Initialize UsageMonitor with a MeteringService instance.
        
        Args:
            metering_service: Optional MeteringService instance to use.
                            If not provided, a new instance will be created.
        """
        self.metering_service = metering_service or MeteringService()
        
    def record_usage(self, user_id: str, metric: str, quantity: float) -> None:
        """Record usage for a given user and metric.
        
        Args:
            user_id: ID of the user to record usage for
            metric: Name of the metric being recorded
            quantity: Amount of usage to record
        """
        record = UsageRecord(
            user_id=user_id,
            metric=metric,
            quantity=quantity,
            timestamp=datetime.now(UTC)
        )
        self.metering_service.tracker.record(record)
    
    def get_current_usage(self, user_id: str) -> Dict[str, Any]:
        """Get current billing period usage and charges.
        
        Args:
            user_id: ID of the user to get usage for
            
        Returns:
            Dictionary containing usage details and charges
            
        Raises:
            ValueError: If user has no usage records
        """
        # Calculate billing period (current month)
        now = datetime.now(UTC)
        period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        period_end = now
        
        # Get usage and calculate charges
        usage = self.metering_service.tracker.get_usage(user_id, period_start, period_end)
        if not usage:
            raise ValueError(f"No usage records found for user {user_id}")
            
        invoice = self.metering_service.bill_user(user_id, period_start, period_end)
        
        # Aggregate usage by metric
        metric_totals: Dict[str, float] = {}
        for record in usage:
            metric_totals[record.metric] = metric_totals.get(record.metric, 0.0) + record.quantity
            
        return {
            "user_id": user_id,
            "period_start": period_start.date().isoformat(),
            "period_end": period_end.date().isoformat(),
            "total_usage_count": len(usage),
            "current_charges": invoice.total,
            "details": [
                {"metric": metric, "quantity": qty}
                for metric, qty in metric_totals.items()
            ]
        }
    
    def get_usage_report(self, user_id: str, start_date: Optional[datetime] = None, 
                        end_date: Optional[datetime] = None) -> str:
        """Generate a usage report for the specified period.
        
        Args:
            user_id: User ID to generate report for
            start_date: Optional start date (defaults to start of current month)
            end_date: Optional end date (defaults to current time)
            
        Returns:
            JSON formatted usage report
        """
        if not start_date:
            start_date = datetime.now(UTC).replace(day=1)
        if not end_date:
            end_date = datetime.now(UTC)
            
        try:
            usage_data = self.get_current_usage(user_id)
            return json.dumps(usage_data, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)}, indent=2)

# Example usage when run directly
def create_test_data(monitor: UsageMonitor):
    """Create some test usage records for demonstration."""
    now = datetime.now(UTC)
    test_records = [
        UsageRecord(
            user_id="test_user",
            metric="web_search",
            quantity=50.0,
            timestamp=now - timedelta(days=2)
        ),
        UsageRecord(
            user_id="test_user",
            metric="web_search",
            quantity=25.0,
            timestamp=now - timedelta(days=1)
        ),
        UsageRecord(
            user_id="test_user",
            metric="database_query",
            quantity=10.0,
            timestamp=now - timedelta(hours=12)
        )
    ]
    
    for record in test_records:
        monitor.metering_service.tracker.record(record)

if __name__ == "__main__":
    monitor = UsageMonitor()
    
    # Create test data
    create_test_data(monitor)
    
    try:
        usage = monitor.get_current_usage("test_user")
        print("\nCurrent Usage Report:")
        print("-" * 20)
        print(json.dumps(usage, indent=2))
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise