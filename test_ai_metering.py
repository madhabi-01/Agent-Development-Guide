# test_ai_metering.py
"""
Test AI agent metering integration
"""
import pytest
from datetime import datetime, timedelta, UTC
from metering_service import MeteringService
from ai_agent_integration import MeteredAITool
from ai_tool_metering import AIMeteringMiddleware

def test_metered_ai_tool():
    metering = MeteringService()
    
    class TestTool(MeteredAITool):
        def __init__(self, metering_service: MeteringService):
            super().__init__(
                name="test_tool",
                description="Test tool for metering",
                metering_service=metering_service
            )
        
        def _run(self, user_id: str, **kwargs):
            super()._run(user_id=user_id, **kwargs)  # Record usage first
            return "tool_result"
    
    tool = TestTool(metering_service=metering)
    
    # Test tool execution records usage
    result = tool.run(user_id="test_user")
    assert result == "tool_result"
    
    # Get today's usage
    today = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    usage = metering.tracker.get_usage("test_user", start=today, end=tomorrow)
    assert len(usage) == 1
    assert usage[0].metric == "tool_test_tool"

def test_ai_metering_middleware():
    metering = MeteringService()
    middleware = AIMeteringMiddleware(metering)
    
    @middleware.meter_tool_usage("custom_tool")
    def test_tool(user_id: str):
        return "middleware_result"
    
    # Test middleware records usage
    result = test_tool(user_id="test_user2")
    assert result == "middleware_result"
    
    # Get today's usage
    today = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    usage = metering.tracker.get_usage("test_user2", start=today, end=tomorrow)
    assert len(usage) == 1
    assert usage[0].metric == "custom_tool"