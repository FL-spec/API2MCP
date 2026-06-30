<div align="center">

# API2MCP

**Turn any OpenAPI-described API into a remote MCP server for Claude and ChatGPT — by editing one config file.**

OpenAPI in · MCP out · Same core every clone · Per-API code only where it must differ

</div>

---

API2MCP is a reusable base you clone per API. An **agnostic core** does the universal
work — spec ingestion, tool generation, annotations, auth, context-safe responses,
transport, tests, and deploy — and never changes between clones. The **only** place
repos diverge is one configuration file and an optional folder of custom workflow
tools. For an API with a clean spec and no special workflows, shipping is a config
change with **zero code**.

## Two layers, strictly separated

| Layer | What it is | Changes per API? |
| ----- | ---------- | ---------------- |
| **Agnostic core** | Spec → tools, annotations, OAuth resource-server auth, pluggable upstream credentials, response limits, retries, transport, CI | **Never** |
| **Per-API layer** | `config/api.yaml` + `tools/custom/` | **Yes — the only divergence** |

> If your core ever needs an API-specific edit, that's a bug in the core. Business
> logic, per-API tools, and hardcoded endpoints live only in config and custom tools.

## What the core does (identical every time)

- **Generates tools from the spec** — every operation becomes an MCP tool by default;
  `include`/`exclude`/`promote` rules curate large APIs, with a startup warning when
  the tool count gets high.
- **Annotates tools** — `readOnlyHint`/`destructiveHint`/`idempotentHint`/`openWorldHint`
  derived from HTTP method, overridable per route.
- **Two independent auth layers** — an OAuth 2.1 **Resource Server** for the
  client↔server link (never an Authorization Server), and a pluggable **upstream
  credential injector** (`api_key` · `bearer` · `oauth_passthrough`) for the
  server↔upstream link.
- **Protects the context window** — faithful response pass-through up to a configurable
  size cap, then truncates with a clear marker. No magic reshaping.
- **Survives flaky upstreams** — configurable timeout, error passthrough with status +
  trimmed body, and retry only for idempotent methods (never POST).
- **Speaks both transports** — stdio for local dev, Streamable HTTP for deployment.
- **Optional ChatGPT Deep Research** — opt-in `search`/`fetch` mapped to two configured
  operations, or overridden by a custom tool.

See [prd.md](prd.md) for the full spec and [docs/adr/](docs/adr/) for the locked
decisions and their rationale.

## Onboard a new API

1. Clone this repo.
2. Edit [config/api.yaml](config/api.yaml) — spec location, base URL, upstream auth,
   and tool curation.
3. Run locally over stdio; confirm `tools/list` and one tool call.
4. Add workflow tools in `tools/custom/` **only if the API needs them**.
5. Deploy over Streamable HTTP with OAuth.

## How this repo was (and is) built

This repo uses a spec-driven, test-driven flow: **`/idea` → `/grill` → `/autopilot`**.
Humans make the design decisions in `/grill`; agents implement the spec in
`/autopilot`, one tested vertical slice at a time. Domain language lives in
[CONTEXT.md](CONTEXT.md); hard-to-reverse decisions are recorded as ADRs in
[docs/adr/](docs/adr/). `CLAUDE.md` tells Claude where you are in the flow each
session.

## Stack

Python 3.11+ · [uv](https://docs.astral.sh/uv/) · [FastMCP](https://github.com/jlowin/fastmcp) ·
deterministic contract tests in CI (no LLM in the loop).
