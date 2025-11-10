# main/services/ai_tool_metering.py
"""
Metering wrapper for AI tools - tracks usage when tools are called
"""
from functools import wraps
from datetime import datetime
from metering_service import MeteringService

class AIMeteringMiddleware:
    def __init__(self, metering_service: MeteringService):
        self.metering = metering_service
    
    def meter_tool_usage(self, metric_name: str, quantity: float = 1.0):
        """Decorator to meter AI tool usage"""
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Extract user_id from context
                user_id = kwargs.get('user_id')
                if user_id is None and args:
                    user_id = getattr(args[0], 'user_id', None)
                if user_id is None:
                    raise ValueError("user_id must be provided either as a kwarg or as an attribute of the first argument")
                
                # Execute the tool
                result = func(*args, **kwargs)
                
                # Record usage
                self.metering.record_usage(
                    user_id=user_id,
                    metric=metric_name,
                    quantity=quantity
                )
                return result
            return wrapper
        return decorator