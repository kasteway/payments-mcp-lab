# Payments Operations MCP Lab

[![Offline checks](https://github.com/kasteway/payments-mcp-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/kasteway/payments-mcp-lab/actions/workflows/checks.yml)

**Learn MCP by running a real client and server against public financial-services data.** This project is a small, original companion to [Tech With Tim's MCP Servers Explained & Built](https://www.youtube.com/watch?v=He8tUwLzLnU). It uses a real six-month slice of the [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) to answer an operational question: **Which money-transfer complaint issues deserve an analyst's review?**

> Start with the [step-by-step study guide](STUDY_GUIDE.md). The [mobile-friendly study page](https://kasteway.github.io/payments-mcp-lab/) is the same lesson in a faster reading format.

## Try it

Requires Python 3.11+ and the official MCP Python SDK v2. The tested version was 2.3.0.

```bash
git clone https://github.com/kasteway/payments-mcp-lab.git
cd payments-mcp-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m payment_mcp.client_demo
python -m unittest discover -s tests -v
```

The client launches a local MCP server over **stdio**, discovers its tools, calls `get_overview`, reads the provenance resource, and calls `get_issue_trend`. The expected overview has **7,953** complaints in the filtered slice; **Fraud or scam** is the largest issue label with **2,929 (36.8%)**. Those are public complaint **counts**, not a fraud incidence rate or a representative consumer sample.

## What you will learn

```text
You → Python client/host → MCP connection → MCP server → ordinary Python analytics → CSV
                         list_tools()          get_overview()          7,953-row source snapshot
                         call_tool()           get_issue_trend()      aggregated to monthly counts
```

| Piece | File | Its job |
|---|---|---|
| Source data | [`data/monthly_issues.csv`](data/monthly_issues.csv) | Monthly issue counts from the public CFPB slice |
| Business logic | [`payment_mcp/metrics.py`](payment_mcp/metrics.py) | Checks labels and computes totals; independent of MCP |
| MCP server | [`payment_mcp/server.py`](payment_mcp/server.py) | Advertises tools, a resource, and a prompt |
| MCP client | [`payment_mcp/client_demo.py`](payment_mcp/client_demo.py) | Connects, discovers, calls, and reads results |
| Study guide | [`STUDY_GUIDE.md`](STUDY_GUIDE.md) | Explains each role and maps it to the video |

The current demo is **local and read-only**. It does not access American Express systems, expose a remote endpoint, or implement OAuth. The video also discusses remote servers and authentication; the guide explains when those are needed without claiming this lab has deployed them.

## Why this is a job showcase

It shows that I can define a financial-services operations question, prepare public data, implement bounded analytics, expose the results through a standardized AI tool interface, and explain the client/server trust boundary. A production version would add permissioned internal data, transaction denominators, authentication, monitoring, and governance before any operational decision.

**Data provenance:** The aggregate CSV is derived from [SignalDesk AI's documented 7,953-row public snapshot](https://github.com/kasteway/signaldesk-ai/blob/main/data/provenance.json). See [`data/provenance.json`](data/provenance.json) for filters and the source hash. The dataset is not a statistical sample; raw complaint volume needs context, as the [CFPB cautions](https://www.consumerfinance.gov/data-research/consumer-complaints/).

## Automated checks

GitHub Actions runs the existing offline tests on every push and pull request, using Python 3.11 and 3.13. These checks require no API keys and make no paid model calls. They validate the underlying payment metrics and invalid-input handling; they do not exercise the optional SDK installation or MCP client/server connection.

## References

- [MCP tutorial](https://www.youtube.com/watch?v=He8tUwLzLnU)
- [Official MCP Python SDK](https://py.sdk.modelcontextprotocol.io/)
- [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture)
- [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)
- [Related RAG lab](https://github.com/kasteway/payments-rag-lab)
- [Related agent harness](https://github.com/kasteway/agent-harness-lab)

MIT licensed. See [LICENSE](LICENSE).

