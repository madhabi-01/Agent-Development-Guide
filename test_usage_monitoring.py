# test_usage_monitoring.py
"""
Tests for usage monitoring functionality
"""
import pytest
from datetime import datetime, timedelta, UTC
from metering_service import MeteringService
from usage_monitoring import UsageMonitor
from models.dtos import UsageRecord

@pytest.fixture
def mock_metering():
    """Create MeteringService with test data."""
    service = MeteringService()
    
    # Add some test usage records
    now = datetime.now(UTC)
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    records = [
        UsageRecord(user_id="test_user", metric="web_search", quantity=50.0, timestamp=start + timedelta(days=1)),
        UsageRecord(user_id="test_user", metric="web_search", quantity=25.0, timestamp=start + timedelta(days=2)),
        UsageRecord(user_id="test_user", metric="database_query", quantity=10.0, timestamp=start + timedelta(days=1))
    ]
    
    for record in records:
        service.tracker.record(record)
        
    return service

@pytest.fixture
def usage_monitor(mock_metering):
    """Create UsageMonitor with mock metering service."""
    return UsageMonitor(metering_service=mock_metering)

def test_get_current_usage(usage_monitor):
    """Test getting current usage for a user."""
    usage_data = usage_monitor.get_current_usage("test_user")
    
    assert usage_data["user_id"] == "test_user"
    assert usage_data["total_usage_count"] == 3
    assert len(usage_data["details"]) == 2  # Two unique metrics
    
    # Check aggregated quantities
    details = {d["metric"]: d["quantity"] for d in usage_data["details"]}
    assert details["web_search"] == 75.0  # 50 + 25
    assert details["database_query"] == 10.0

def test_get_current_usage_no_records(usage_monitor):
    """Test getting usage for user with no records."""
    with pytest.raises(ValueError, match="No usage records found for user unknown_user"):
        usage_monitor.get_current_usage("unknown_user")