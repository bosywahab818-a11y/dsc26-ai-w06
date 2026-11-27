"""Hisn's asset, runbook and related-alert tools."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from hisn.retrieval import search_runbooks

_DATA = Path(__file__).resolve().parent / "data"
_ASSETS = json.loads((_DATA / "assets.json").read_text(encoding="utf-8"))
_ALERTS = [json.loads(line) for line in (_DATA / "alerts.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


def lookup_asset(host: str) -> dict:
    """Look up asset owner, criticality and environment by host name."""
    normalized = host.strip().casefold() if isinstance(host, str) else ""
    for asset in _ASSETS:
        if asset["host"].casefold() == normalized:
            return {**asset, "known": True}
    return {"host": host, "known": False}


def related_alerts(rule_id: str, agent: str, around: str, window_minutes: int = 60) -> dict:
    """Count matching alerts on the same agent in the inclusive preceding time window."""
    if isinstance(window_minutes, bool) or not isinstance(window_minutes, int) or not 1 <= window_minutes <= 1440:
        raise ValueError("window_minutes must be between 1 and 1440")
    end = datetime.fromisoformat(around.replace("Z", "+00:00"))
    if end.tzinfo is None:
        end = end.replace(tzinfo=timezone.utc)
    start = end - timedelta(minutes=window_minutes)
    matches = []
    for alert in _ALERTS:
        if str(alert.get("rule", {}).get("id")) != str(rule_id):
            continue
        if str(alert.get("agent", {}).get("name", "")).casefold() != str(agent).casefold():
            continue
        stamp = datetime.fromisoformat(str(alert["timestamp"]).replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        if start <= stamp <= end:
            matches.append(alert["id"])
    return {"count": len(matches), "alert_ids": matches}


TOOLS: dict = {
    "lookup_asset": lookup_asset,
    "search_runbooks": search_runbooks,
    "related_alerts": related_alerts,
}

TOOL_SCHEMAS: list = [
    {"name": "lookup_asset", "description": "Look up the owner, criticality and environment for a host.",
     "input_schema": {"type": "object", "properties": {"host": {"type": "string"}},
                      "required": ["host"], "additionalProperties": False}},
    {"name": "search_runbooks", "description": "Search the SOC runbooks for relevant response guidance.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}, "k": {"type": "integer"}},
                      "required": ["query"], "additionalProperties": False}},
    {"name": "related_alerts", "description": "Count matching rule alerts on an agent in a preceding time window.",
     "input_schema": {"type": "object", "properties": {"rule_id": {"type": "string"},
                      "agent": {"type": "string"}, "around": {"type": "string"},
                      "window_minutes": {"type": "integer"}},
                      "required": ["rule_id", "agent", "around"], "additionalProperties": False}},
]
