# usage_tracker.py
"""
Usage tracker: records and retrieves usage.
Supports DynamoDB if boto3 configured, else falls back to in-memory store.
"""

from typing import List
from datetime import datetime, UTC
import os
import logging

from models.dtos import UsageRecord

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class BaseStorage:
    def put(self, item: dict) -> None:
        raise NotImplementedError

    def query_user(self, user_id: str, start: datetime = None, end: datetime = None) -> List[dict]:
        raise NotImplementedError


# In-memory store (for tests and local dev)
class MemoryStorage(BaseStorage):
    def __init__(self):
        self._data = []

    def put(self, item: dict) -> None:
        self._data.append(item)
        logger.debug("MemoryStorage put: %s", item)

    def query_user(self, user_id: str, start: datetime = None, end: datetime = None) -> List[dict]:
        results = []
        for r in self._data:
            if r.get("user_id") != user_id:
                continue
            ts = datetime.fromisoformat(r["timestamp"])
            # Ensure timezone-aware comparison
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=UTC)
            if start and ts < start:
                continue
            if end and ts > end:
                continue
            results.append(r)
        return results


# DynamoDB storage (optional, requires boto3 and AWS creds)
try:
    import boto3
    from boto3.dynamodb.conditions import Key
    boto3  # silence lint
    HAS_BOTO3 = True
except Exception:
    HAS_BOTO3 = False

class DynamoDBStorage(BaseStorage):
    def __init__(self, table_name: str):
        if not HAS_BOTO3:
            raise RuntimeError("boto3 is required for DynamoDBStorage")
        self.dynamodb = boto3.resource("dynamodb")
        self.table = self.dynamodb.Table(table_name)

    def put(self, item: dict) -> None:
        self.table.put_item(Item=item)

    def query_user(self, user_id: str, start: datetime = None, end: datetime = None) -> List[dict]:
        # Assumes table has GSI on user_id + timestamp or uses user_id as partition key.
        # For simplicity we'll do a KeyConditionExpression on user_id (partition key) if available.
        kwargs = {"KeyConditionExpression": Key("user_id").eq(user_id)}
        if start:
            kwargs["KeyConditionExpression"] = kwargs["KeyConditionExpression"] & Key("timestamp").gte(start.isoformat())
        if end:
            kwargs["KeyConditionExpression"] = kwargs["KeyConditionExpression"] & Key("timestamp").lte(end.isoformat())
        response = self.table.query(**kwargs)
        return response.get("Items", [])


class UsageTracker:
    def __init__(self, storage: BaseStorage | None = None, dynamo_table_env: str = "USAGE_TABLE"):
        if storage:
            self.storage = storage
        else:
            table = os.getenv(dynamo_table_env)
            if table and HAS_BOTO3:
                logger.info("Using DynamoDB table %s for usage tracking", table)
                self.storage = DynamoDBStorage(table)
            else:
                logger.info("Using MemoryStorage for usage tracking")
                self.storage = MemoryStorage()

    def record(self, record: UsageRecord) -> None:
        item = record.to_dict()
        # Keep basic shape
        self.storage.put(item)
        logger.info("Recorded usage %s for user %s", record.metric, record.user_id)

    def get_usage(self, user_id: str, start: datetime = None, end: datetime = None) -> List[UsageRecord]:
        items = self.storage.query_user(user_id, start=start, end=end)
        return [UsageRecord(**item) for item in items]
        return [UsageRecord(**item) for item in items]
        # convert back to UsageRecord dataclasses
        out = []
        for i in items:
            ts = datetime.fromisoformat(i["timestamp"])
            out.append(UsageRecord(user_id=i["user_id"], metric=i["metric"], quantity=float(i["quantity"]), timestamp=ts, record_id=i.get("record_id")))
        return out
