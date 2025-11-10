# ai_agent_integration.py
"""
Base implementation for metered AI tools.
Provides usage tracking for AI tool executions.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from metering_service import MeteringService

class BaseAITool(ABC):
    """Base class for AI tools."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def _run(self, *args: Any, **kwargs: Dict[str, Any]) -> Any:
        """Execute the tool's core functionality."""
        pass

    def run(self, *args: Any, **kwargs: Dict[str, Any]) -> Any:
        """Run the tool and handle any errors."""
        return self._run(*args, **kwargs)

class MeteredAITool(BaseAITool):
    """AI tool with built-in usage metering."""
    
    def __init__(self, name: str, description: str, metering_service: MeteringService):
        """Initialize the metered AI tool.
        
        Args:
            name: Tool name, used in metrics
            description: Tool description
            metering_service: Service to track usage
        """
        super().__init__(name=name, description=description)
        self.metering = metering_service
    
    def _extract_user_id(self, *args: Any, **kwargs: Dict[str, Any]) -> str:
        """Extract user_id from tool inputs.
        
        Override this method in subclasses for custom user ID extraction.
        
        Args:
            *args: Positional arguments passed to the tool
            **kwargs: Keyword arguments passed to the tool
            
        Returns:
            Extracted user ID
            
        Raises:
            ValueError: If user_id cannot be found in the inputs
        """
        if "user_id" in kwargs:
            return str(kwargs["user_id"])
        raise ValueError("user_id must be provided in tool kwargs")

    def _run(self, *args: Any, **kwargs: Dict[str, Any]) -> Any:
        """Run the tool with usage metering.
        
        This implementation records the tool usage. Subclasses
        should call super()._run() first to ensure usage is recorded.
        
        Args:
            *args: Positional arguments for the tool
            **kwargs: Keyword arguments for the tool
            
        Returns:
            Tool execution result
        """
        # Extract user context
        user_id = self._extract_user_id(*args, **kwargs)
        
        # Record tool usage
        self.metering.record_usage(
            user_id=user_id,
            metric=f"tool_{self.name}",
            quantity=1.0
        )

# Example implementation
class ExampleTool(MeteredAITool):
    """Example implementation of a metered AI tool."""
    
    def __init__(self, metering_service: MeteringService):
        super().__init__(
            name="example_tool",
            description="Example tool that demonstrates metering integration",
            metering_service=metering_service
        )
    
    def _run(self, *args: Any, **kwargs: Dict[str, Any]) -> str:
        """Execute the example tool functionality.
        
        First records the usage through the metering service,
        then performs the tool-specific operation.
        
        Args:
            *args: Positional arguments (not used in this example)
            **kwargs: Must include 'user_id'
            
        Returns:
            Success message
        """
        # Extract user context and record usage (no need to call super()._run)
        user_id = self._extract_user_id(*args, **kwargs)
        
        # Record usage
        self.metering.record_usage(
            user_id=user_id,
            metric=f"tool_{self.name}",
            quantity=1.0
        )
        
        # Perform tool-specific functionality
        return f"Example tool executed successfully for user {user_id}"

# Example usage when run directly
if __name__ == "__main__":
    from metering_service import MeteringService
    
    def test_tool():
        """Test the example tool implementation."""
        # Create services
        print("\nInitializing services...")
        metering = MeteringService()
        tool = ExampleTool(metering)
        
        # Test normal execution
        print("\nTesting tool execution...")
        result = tool.run(user_id="test_user")
        print(f"Tool execution result: {result}")
        
        # Check recorded usage
        usage = metering.tracker.get_usage("test_user")
        print(f"\nRecorded usage statistics:")
        print(f"Total records: {len(usage)}")
        for record in usage:
            print(f"- Metric: {record.metric}")
            print(f"  Quantity: {record.quantity}")
            print(f"  Timestamp: {record.timestamp}")
        
        # Test error case (missing user_id)
        print("\nTesting error handling...")
        try:
            tool.run()  # This should raise an error
        except ValueError as e:
            print(f"Caught expected error: {e}")
    
    try:
        test_tool()
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        raise