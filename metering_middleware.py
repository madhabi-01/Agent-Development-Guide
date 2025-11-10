# metering_middleware.py
"""
AWS Lambda handler example for receiving a usage event (HTTP API / API Gateway)
Expected JSON body:
  {
    "user_id": "...",
    "metric": "calls",
    "quantity": 1.0
  }
This is a minimal example that records usage through MeteringService.
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict, Optional, Union

from metering_service import MeteringService

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

service = MeteringService()  # created at cold start

def validate_payload(body: Dict[str, Any]) -> None:
    """Validate the incoming request payload.
    
    Args:
        body: Request body to validate
        
    Raises:
        KeyError: If required fields are missing
        ValueError: If field values are invalid
    """
    if not isinstance(body.get("user_id"), str):
        raise ValueError("user_id must be a string")
    if not isinstance(body.get("metric"), str):
        raise ValueError("metric must be a string")
    quantity = body.get("quantity", 1.0)
    if not isinstance(quantity, (int, float)) or quantity <= 0:
        raise ValueError("quantity must be a positive number")

def lambda_handler(event: Dict[str, Any], context: Optional[Any] = None) -> Dict[str, Any]:
    """AWS Lambda handler for metering events.
    
    Args:
        event: Lambda event
        context: Lambda context
        
    Returns:
        API Gateway response
    """
    try:
        # Parse request body
        body_raw = event.get("body") or event
        body: Dict[str, Any] = json.loads(body_raw) if isinstance(body_raw, str) else body_raw

        # Validate payload
        validate_payload(body)
        
        # Extract fields
        user_id = body["user_id"]
        metric = body["metric"]
        quantity = float(body.get("quantity", 1.0))
        
        # Parse timestamp if provided
        ts = body.get("timestamp")
        try:
            timestamp = datetime.fromisoformat(ts) if ts else datetime.utcnow()
        except ValueError as e:
            logger.error(f"Invalid timestamp format: {ts}")
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "error": "Invalid timestamp format. Expected ISO format (YYYY-MM-DDTHH:MM:SS)",
                    "detail": str(e)
                }),
                "headers": {"Content-Type": "application/json"}
            }

        # Record usage
        rec_id = service.record_usage(
            user_id=user_id,
            metric=metric,
            quantity=quantity,
            timestamp=timestamp
        )
        logger.info(f"Recorded usage: user={user_id} metric={metric} quantity={quantity}")

        return {
            "statusCode": 200,
            "body": json.dumps({
                "status": "OK",
                "record_id": rec_id,
                "timestamp": timestamp.isoformat()
            }),
            "headers": {"Content-Type": "application/json"}
        }
    except KeyError as e:
        error_msg = f"Missing required field: {e.args[0]}"
        logger.error(error_msg)
        return {
            "statusCode": 400,
            "body": json.dumps({"error": error_msg}),
            "headers": {"Content-Type": "application/json"}
        }
    except ValueError as e:
        error_msg = f"Invalid input: {str(e)}"
        logger.error(error_msg)
        return {
            "statusCode": 400,
            "body": json.dumps({"error": error_msg}),
            "headers": {"Content-Type": "application/json"}
        }
    except Exception as e:
        error_msg = f"Internal server error: {str(e)}"
        logger.exception(error_msg)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": error_msg}),
            "headers": {"Content-Type": "application/json"}
        }
