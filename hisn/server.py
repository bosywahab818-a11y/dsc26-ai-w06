"""MCP v2 server exposing Hisn's three tools."""
from __future__ import annotations

from mcp.server import MCPServer
from hisn.tools import lookup_asset, related_alerts
from hisn.retrieval import search_runbooks

server = MCPServer("hisn-triage")


@server.tool()
def lookup_asset_tool(host: str) -> dict:
    """Look up the owner, criticality and environment for a host."""
    return lookup_asset(host)


@server.tool(name="search_runbooks")
def search_runbooks_tool(query: str, k: int = 3) -> list[dict]:
    """Search the SOC runbooks for relevant response guidance."""
    return search_runbooks(query, k)


@server.tool()
def related_alerts_tool(rule_id: str, agent: str, around: str, window_minutes: int = 60) -> dict:
    """Count matching alerts on an agent in the inclusive preceding time window."""
    return related_alerts(rule_id, agent, around, window_minutes)


# Register aliases using the required public tool names.
# MCPServer's decorator supports an explicit name; the functions above expose those names.
# lookup_asset_tool and related_alerts_tool are registered below with the canonical names.
server.remove_tool("lookup_asset_tool")
server.remove_tool("related_alerts_tool")


@server.tool(name="lookup_asset")
def lookup_asset(host: str) -> dict:  # type: ignore[no-redef]
    """Look up the owner, criticality and environment for a host."""
    return __import__("hisn.tools", fromlist=["lookup_asset"]).lookup_asset(host)


@server.tool(name="related_alerts")
def related_alerts(rule_id: str, agent: str, around: str, window_minutes: int = 60) -> dict:  # type: ignore[no-redef]
    """Count matching alerts on an agent in the inclusive preceding time window."""
    return __import__("hisn.tools", fromlist=["related_alerts"]).related_alerts(rule_id, agent, around, window_minutes)


if __name__ == "__main__":
    server.run()
