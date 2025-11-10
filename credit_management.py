# credit_management.py
"""
Simple credit management system for managing user credits (top-up / check).
Provides basic credit management functionality without web framework dependencies.
"""

from dataclasses import dataclass
from typing import Dict, Optional
import json

@dataclass
class CreditUpdate:
    """Request data for credit updates."""
    user_id: str
    amount: float  # positive for top-up, negative for deduction
    reason: Optional[str] = None

@dataclass
class CreditResponse:
    """Response data for credit operations."""
    user_id: str
    balance: float
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps({
            "user_id": self.user_id,
            "balance": self.balance
        }, indent=2)

class CreditManagementError(Exception):
    """Base class for credit management errors."""
    pass

class InsufficientFundsError(CreditManagementError):
    """Raised when trying to deduct more credits than available."""
    pass

class InvalidAmountError(CreditManagementError):
    """Raised when amount is invalid for the operation."""
    pass

class CreditManager:
    """Manages user credits with top-up and deduction capabilities."""
    
    def __init__(self):
        """Initialize credit manager with empty credit store."""
        self._credit_store: Dict[str, float] = {}
    
    def topup(self, user_id: str, amount: float, reason: Optional[str] = None) -> CreditResponse:
        """Add credits to a user's account.
        
        Args:
            user_id: ID of the user to top up
            amount: Amount to add (must be positive)
            reason: Optional reason for the top-up
            
        Returns:
            CreditResponse with new balance
            
        Raises:
            InvalidAmountError: If amount is not positive
        """
        if amount <= 0:
            raise InvalidAmountError("Topup amount must be positive")
            
        bal = self._credit_store.get(user_id, 0.0) + amount
        self._credit_store[user_id] = bal
        return CreditResponse(user_id=user_id, balance=bal)
    
    def deduct(self, user_id: str, amount: float, reason: Optional[str] = None) -> CreditResponse:
        """Deduct credits from a user's account.
        
        Args:
            user_id: ID of the user to deduct from
            amount: Amount to deduct (must be negative)
            reason: Optional reason for the deduction
            
        Returns:
            CreditResponse with new balance
            
        Raises:
            InvalidAmountError: If amount is not negative
            InsufficientFundsError: If user has insufficient credits
        """
        if amount >= 0:
            raise InvalidAmountError("Deduct amount must be negative")
            
        current_balance = self._credit_store.get(user_id, 0.0)
        new_balance = current_balance + amount
        
        if new_balance < 0:
            raise InsufficientFundsError(
                f"Insufficient funds: balance={current_balance}, requested={abs(amount)}"
            )
            
        self._credit_store[user_id] = new_balance
        return CreditResponse(user_id=user_id, balance=new_balance)
    
    def get_balance(self, user_id: str) -> CreditResponse:
        """Get current balance for a user.
        
        Args:
            user_id: ID of the user to check
            
        Returns:
            CreditResponse with current balance
        """
        balance = self._credit_store.get(user_id, 0.0)
        return CreditResponse(user_id=user_id, balance=balance)

# Example usage when run directly
if __name__ == "__main__":
    # Create credit manager
    manager = CreditManager()
    
    def print_balance(response: CreditResponse):
        """Helper to print credit response."""
        print(response.to_json())
    
    # Test credit management
    try:
        # Test top-up
        print("\nTesting top-up:")
        print_balance(manager.topup("user1", 100.0))
        
        # Test balance check
        print("\nChecking balance:")
        print_balance(manager.get_balance("user1"))
        
        # Test successful deduction
        print("\nTesting deduction:")
        print_balance(manager.deduct("user1", -30.0))
        
        # Test insufficient funds
        print("\nTesting insufficient funds:")
        manager.deduct("user1", -80.0)  # Should raise error
        
    except CreditManagementError as e:
        print(f"\nCredit operation failed: {str(e)}")
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
        raise
