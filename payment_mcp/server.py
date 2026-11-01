"""MCP server: advertises read-only tools, a resource, and a reusable prompt."""

import json

from mcp.server import MCPServer

from .metrics import compare_months, issue_trend, overview, provenance

mcp = MCPServer("Payments Operations Signals", instructions="Use read-only public data. Report counts and cite the source; never call them fraud rates.")


@mcp.tool()
def get_overview() -> dict:
    """Summarize the public money-transfer complaint slice and leading issue counts."""
    return overview()


@mcp.tool()
def get_issue_trend(issue: str) -> dict:
    """Return monthly public complaint counts for one exact issue label."""
    return issue_trend(issue)


@mcp.tool()
def compare_issue_months(issue: str, first_month: str, second_month: str) -> dict:
    """Compare two months' complaint counts for one issue; no causal claim."""
    return compare_months(issue, first_month, second_month)


@mcp.resource("dataset://provenance")
def dataset_provenance() -> str:
    """Explain where the snapshot came from and its analysis limits."""
    return json.dumps(provenance(), indent=2)


@mcp.prompt()
def investigate_payment_issue(issue: str) -> str:
    """A reusable, cautious investigation question for an AI host."""
    return (f"Review the public complaint trend for {issue}. State the counts and source, "
            "separate observations from hypotheses, and suggest what internal denominators "
            "and operational evidence an analyst would need before acting.")


if __name__ == "__main__":
    mcp.run()  # Local stdio transport; no network listener or login is claimed.

