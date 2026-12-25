import os
from datetime import datetime, timezone

from pymongo import MongoClient


MONGODB_URI = os.environ["MONGODB_URI"]
MONGODB_DATABASE = os.environ["MONGODB_DATABASE"]


client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=3000,
)

database = client[MONGODB_DATABASE]
audit_events = database["audit_events"]


def save_audit_event(
    event_type: str,
    request_id: int,
    payload: dict,
) -> None:
    event = {
        "event_type": event_type,
        "request_id": request_id,
        "payload": payload,
        "created_at": datetime.now(timezone.utc),
    }

    audit_events.insert_one(event)