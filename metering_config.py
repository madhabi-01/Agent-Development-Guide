# metering_config.py
"""
Configuration for AI agent metering.
Defines pricing tiers for different AI tools.
"""
from typing import Dict, List, TypedDict, Optional
import logging

logger = logging.getLogger(__name__)

class PricingTier(TypedDict, total=False):
    up_to: Optional[float]  # Maximum quantity for this tier (None for unlimited)
    unit_price: float  # Price per unit in this tier

def validate_pricing_tiers(tiers: List[PricingTier]) -> bool:
    """Validate a list of pricing tiers.
    
    Args:
        tiers: List of pricing tiers to validate
        
    Returns:
        True if tiers are valid, False otherwise
        
    Validation rules:
    - All tiers must have unit_price
    - unit_price must be positive
    - up_to must increase between tiers
    - Last tier should have up_to=None
    """
    if not tiers:
        logger.error("Empty pricing tiers")
        return False
        
    last_limit = 0.0
    for i, tier in enumerate(tiers):
        # Check required fields
        if "unit_price" not in tier:
            logger.error(f"Tier {i} missing unit_price")
            return False
            
        # Validate unit price
        if tier["unit_price"] <= 0:
            logger.error(f"Tier {i} has invalid unit_price: {tier['unit_price']}")
            return False
            
        # Validate up_to field
        up_to = tier.get("up_to")
        if i < len(tiers) - 1:  # Not last tier
            if up_to is None:
                logger.error(f"Tier {i} missing up_to limit")
                return False
            if up_to <= last_limit:
                logger.error(f"Tier {i} up_to ({up_to}) must be greater than previous tier ({last_limit})")
                return False
            last_limit = up_to
        else:  # Last tier
            if up_to is not None:
                logger.error("Last tier should have up_to=None for unlimited usage")
                return False
                
    return True

# Pricing configuration for different AI tools
AI_TOOL_PRICING: Dict[str, List[PricingTier]] = {
    "tool_web_search": [
        {"up_to": 100, "unit_price": 0.001},
        {"up_to": 1000, "unit_price": 0.0008},
        {"up_to": None, "unit_price": 0.0005}
    ],
    "tool_calculator": [
        {"up_to": None, "unit_price": 0.0001}
    ],
    "tool_database_query": [
        {"up_to": 50, "unit_price": 0.002},
        {"up_to": None, "unit_price": 0.001}
    ]
}

# Validate all pricing tiers at module load time
for tool, tiers in AI_TOOL_PRICING.items():
    if not validate_pricing_tiers(tiers):
        raise ValueError(f"Invalid pricing tiers for {tool}")