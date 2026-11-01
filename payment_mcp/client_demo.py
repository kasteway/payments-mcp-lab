"""A real MCP client: launch, discover, call, and read a resource."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


def _tool_data(result):
    """SDK v2 may return a dict as a text block rather than structured content."""
    data = result.structured_content
    if data is None:
        blocks = [item.text for item in result.content if hasattr(item, "text")]
        if not blocks:
            raise RuntimeError("Tool returned no readable content")
        data = json.loads(blocks[0])
    if isinstance(data, dict) and set(data) == {"result"}:
        data = data["result"]
    return data


async def run():
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "payment_mcp.server"],
        cwd=str(Path(__file__).resolve().parents[1]),
    )
    async with Client(server) as client:
        catalog = await client.list_tools()
        print("1. DISCOVERED TOOLS:", [tool.name for tool in catalog.tools])
        result = await client.call_tool("get_overview", {})
        if result.is_error:
            raise RuntimeError("get_overview failed")
        data = _tool_data(result)
        print("2. TOOL RESULT:", json.dumps(data, indent=2))
        resource = await client.read_resource("dataset://provenance")
        print("3. RESOURCE:", resource.contents[0].text)
        print("4. CLIENT DECISION: Review the leading issue with get_issue_trend.")
        trend = await client.call_tool("get_issue_trend", {"issue": data["top_issues"][0]["issue"]})
        if trend.is_error:
            raise RuntimeError("get_issue_trend failed")
        print("5. TREND:", json.dumps(_tool_data(trend), indent=2))


def main():
    asyncio.run(run())


if __name__ == "__main__":
    main()

