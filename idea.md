# API2MCP — Agnostic API-to-MCP Base (Build Plan)

## Goal

A reusable repo that turns any API with an OpenAPI spec into a remote MCP server that works in both Claude and ChatGPT. Clone it per API. For a well-specced API, you ship by editing one config file. The only place repos diverge is custom workflow tools.

## Core principle

Two layers, strictly separated:

- **Agnostic core** — shared, never edited per API: spec ingestion, tool generation, transport, auth, tests, deploy.
- **Per-API layer** — the only divergence: `config/api.yaml` and `src/api2mcp/tools/custom/`.

If an API has a clean spec and needs no workflow tools, shipping is a config change with zero code.

## Locked decisions

These are fixed so every cloned repo behaves identically across clients. Any change is recorded as an ADR.

- **Framework:** FastMCP (Python). Native OpenAPI import; the framework OpenAI's own MCP docs are built on.
- **Transport:** Streamable HTTP for deployment; stdio for local dev. No SSE.
- **Auth:** OAuth 2.1 over HTTP; environment credentials for stdio.
- **Tools:** generated base tools from the spec + optional curated workflow tools. Every read-only tool carries `readOnlyHint`. Optional `search`/`fetch` pair for ChatGPT Deep Research.
- **Stateless:** no session state. Tools that need continuity mint an explicit handle and have the model pass it back as an argument.

## Repo skeleton

```
api2mcp/
  README.md
  pyproject.toml              # uv-managed
  .env.example
  config/
    api.yaml                  # the per-API file: spec location, base URL, auth, tool filters
  src/
    api2mcp/
      __init__.py
      server.py               # assembles and runs the server (transport switch)
      config.py               # loads + validates config/api.yaml
      openapi.py              # FastMCP.from_openapi wiring: route maps, filtering, annotations
      auth.py                 # OAuth 2.1 (http) / env credentials (stdio)
      tools/
        __init__.py           # loader: auto-registers anything in custom/
        custom/               # THE ONLY PER-REPO DIVERGENCE — workflow tools live here
          .gitkeep
        chatgpt.py            # optional search/fetch for Deep Research compatibility
  tests/
    test_contract.py          # tools/list + one tool call against a mock API
    golden/
      tasks.md                # golden prompts -> expected tool calls
  docs/
    adr/
      0001-framework-and-transport.md
  Dockerfile
  .github/workflows/ci.yml
```

## File responsibilities

- `config/api.yaml` — spec path or URL, upstream base URL, auth scheme, and include/exclude/annotate rules for tools. The only file most APIs need to touch.
- `config.py` — parses and validates `api.yaml`; fails loudly on a bad config.
- `openapi.py` — calls `FastMCP.from_openapi`, applies route maps to exclude noise and promote key routes, and tags read-only tools with `readOnlyHint`.
- `server.py` — loads config, builds generated tools, mounts custom tools, selects transport from an env var, runs.
- `auth.py` — OAuth 2.1 for HTTP deploys; reads credentials from the environment for stdio.
- `tools/custom/` — per-API workflow tools (e.g. `onboard_customer`). Empty in the base.
- `tools/chatgpt.py` — `search`/`fetch` implementation, enabled by config only when Deep Research support is wanted.

## Per-API workflow

1. Clone the template.
2. Edit `config/api.yaml`.
3. Run locally over stdio; confirm `tools/list` and one tool call.
4. Add workflow tools in `tools/custom/` only if the API needs them.
5. Deploy over Streamable HTTP with OAuth.

## Build order

Ordered so each step is independently verifiable. Build and test in this sequence.

1. Project scaffold: `pyproject.toml`, uv, `.env.example`, `README.md`.
2. `config.py` + `config/api.yaml` schema + validation.
3. `openapi.py`: spec import, route-map filtering, read-only annotation.
4. `server.py`: assembly + stdio/HTTP transport switch.
5. `auth.py`: OAuth 2.1 for HTTP, env credentials for stdio.
6. `tools/__init__.py` loader + `tools/chatgpt.py` (optional search/fetch).
7. `tests/`: contract test against a mock API + golden tasks.
8. `Dockerfile` + CI.
9. `docs/adr/0001`.

## Definition of done

- Server runs over both stdio and Streamable HTTP.
- `tools/list` returns generated tools for a sample spec (e.g. Petstore) with zero custom code.
- Contract test passes; CI is green.
- Adding a new API requires only `config/api.yaml` edits unless it needs workflow tools.

## Out of scope for the core

No business logic, no per-API tools, no hardcoded endpoints in the core. Those belong only in `config/api.yaml` and `tools/custom/`.
