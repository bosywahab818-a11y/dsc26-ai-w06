# AI usage disclosure — Week 6

## Tools and what they do
- `lookup_asset(host)` reads the supplied asset inventory and returns the owner, criticality, and environment, or an explicit unknown-host result.
- `search_runbooks(query, k)` performs deterministic offline BM25-style lexical retrieval over the ten supplied SOC runbooks.
- `related_alerts(rule_id, agent, around, window_minutes)` counts matching alerts in the inclusive preceding time window, preserving source-file order.
- The MCP server exposes exactly those three functions. The agent validates tool arguments, contains tool errors, validates final notes, and filters citations against runbooks retrieved during that run.

## MCP SDK version check
The starter requires the MCP Python SDK v2 API. The older `FastMCP` import belongs to the v1-style interface and is not used here. I checked the v2.2.0 SDK source and used `from mcp.server import MCPServer` with `@server.tool()`.

## Additional hostile model move
A model could return a syntactically valid note that cites a runbook it never retrieved, or mix a genuine citation with fabricated IDs. The loop retains only IDs observed in successful `search_runbooks` results and records the rest in `dropped_citations`. If no citation survives, it routes the result to human review.
