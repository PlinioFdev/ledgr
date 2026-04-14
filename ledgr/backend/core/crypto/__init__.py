import hashlib
import json


def compute_hash(data: dict) -> str:
    serialized = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(serialized.encode()).hexdigest()


def compute_chain_hash(prev_hash: str, payload: dict) -> str:
    combined = prev_hash + json.dumps(payload, sort_keys=True, default=str)
    return hashlib.sha256(combined.encode()).hexdigest()
