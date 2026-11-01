# MCP study guide: one client, one server, one business question

This is your on-the-go companion to [Tech With Tim's MCP video](https://www.youtube.com/watch?v=He8tUwLzLnU). Its chapters cover [what a server is](https://www.youtube.com/watch?v=He8tUwLzLnU&t=15s), [local versus remote](https://www.youtube.com/watch?v=He8tUwLzLnU&t=188s), [access control](https://www.youtube.com/watch?v=He8tUwLzLnU&t=253s), [the protocol](https://www.youtube.com/watch?v=He8tUwLzLnU&t=558s), [building a server](https://www.youtube.com/watch?v=He8tUwLzLnU&t=712s), and [authentication](https://www.youtube.com/watch?v=He8tUwLzLnU&t=1220s). This repository is an original financial-services example, not the video's code.

## The story to tell

An operations leader asks which money-transfer complaints should receive analyst attention. The sample contains real **public CFPB issue counts** from January–June 2024. A read-only tool calculates the leading issue, and another returns its monthly trend. A human still needs internal transactions and service context before deciding whether an issue reflects elevated risk.

Run `python -m payment_mcp.client_demo` and follow the numbered output. The client's printed **tool list** is the moment of discovery.

## 1. Who is the host, client, server, and data source?

```text
Person → host application → MCP client ⇄ MCP server → analytics function → local CSV
                         discovery   tool call    ordinary Python      public counts
```

- **Host:** the application that decides how to use MCP. Here it is the small command-line demo.
- **Client:** the MCP connection inside that application. It initializes, asks what the server offers, and sends a call.
- **Server:** the program that advertises and runs approved capabilities.
- **Tool:** a named operation such as `get_issue_trend("Fraud or scam")`.
- **Resource:** readable context at a URI. `dataset://provenance` explains the source and limits.
- **Prompt:** a reusable question template. `investigate_payment_issue` helps frame careful analysis.

**Important:** This client demo does not call an LLM. It isolates the client/server round trip. In an AI host, a model could *propose* a tool call, but the host and server would still execute it.

## 2. The calculation lives outside MCP

Open [`metrics.py`](payment_mcp/metrics.py). `overview()` reads the monthly aggregate CSV and sums complaint counts. `issue_trend()` validates an issue label before returning six monthly values. The server does not invent those numbers.

```python
issue_totals[row["issue"]] += row["complaints"]
top = sorted(issue_totals.items(), key=lambda item: (-item[1], item[0]))[:5]
```

**Read it:** Add each row's count to its issue, sort highest first, and take five. For this filtered slice, `Fraud or scam` has 2,929 complaints out of 7,953. It is the largest label **in this dataset**, not a fraud rate.

**Try it:** Run `python -c "from payment_mcp.metrics import overview; print(overview())"`. You used the business logic with no MCP. That proves the distinction between the calculation and the protocol.

## 3. The server advertises capabilities

Open [`server.py`](payment_mcp/server.py):

```python
mcp = MCPServer("Payments Operations Signals")

@mcp.tool()
def get_overview() -> dict:
    return overview()
```

`MCPServer` handles the protocol. `@mcp.tool()` makes an ordinary function discoverable. The other two tools expose an issue trend and a two-month comparison. `@mcp.resource("dataset://provenance")` shares source context. `@mcp.prompt()` advertises a reusable investigation template.

**Try it:** Add a new *read-only* tool that returns the number of distinct issue labels. Add a test for its result, then run the client and confirm the new name appears in its discovered list.

## 4. The client asks, then calls

Open [`client_demo.py`](payment_mcp/client_demo.py):

```python
async with Client(server) as client:
    catalog = await client.list_tools()
    result = await client.call_tool("get_overview", {})
```

The client first opens a connection to a local server subprocess over **stdio**. `list_tools()` is **discovery**. `call_tool()` sends a named request and arguments. The MCP server runs the function and returns a JSON result (in this SDK run, as a text content block). The client also reads `dataset://provenance` so the source travels with the number.

**Try it:** Change the called tool name to a nonexistent name. Notice that discovery still works, but the call fails. Restore it and try `compare_issue_months` for January and June.

## 5. Local versus remote and access control

This demo uses local stdio: the client launches a subprocess on the same computer. That is excellent for learning and desktop AI tools. A **remote** server uses an HTTP transport so several clients can reach a deployed service. At that point, authentication, authorization, transport security, and audit logs become essential.

The present server is **not** authenticated. That is acceptable only because it is local, read-only, and limited to public aggregate data. Do not point an unauthenticated version at internal records. The official [MCP authorization guidance](https://py.sdk.modelcontextprotocol.io/run/authorization/) explains remote protection. A model never needs to see an API key; the client/server execution layer handles credentials.

## 6. When MCP makes sense

Use a direct Python function or API if one small application has a few known operations. MCP helps when multiple AI hosts need to discover and reuse the same capabilities. It does not replace the underlying API or calculations. For a runnable direct-API comparison, see [Agent Harness Lab's API-vs-MCP walkthrough](https://github.com/kasteway/agent-harness-lab/blob/main/STUDY_GUIDE.md#api-versus-mcp-watch-the-complete-round-trip).

## 7. Interview explanation

> “I built a read-only MCP server over public payment-complaint analytics. The metrics code computes counts independently. An MCP client launches the server, discovers three tools, calls one, and reads a provenance resource. I kept the demo local because it uses public data. For an internal deployment I would add authentication, per-user authorization, observability, and transaction denominators before supporting decisions.”

## Practice questions

1. Why can `overview()` run without MCP?
2. Which line makes a function discoverable to an MCP client?
3. What happens between `list_tools()` and `call_tool()`?
4. What is the difference between `dataset://provenance` and `get_overview()`?
5. Why would a remote server need access control even when a prompt says “read only”?

