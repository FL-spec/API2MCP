# CONTEXT.md — Domain Language

The shared vocabulary for this project. Every fuzzy term gets pinned here the
moment it comes up in `/grill`, so agents and humans mean the same thing.

Keep it current. This file is loaded into every slice subagent and survives after
`prd.md` is archived — it is part of the long-term source of truth.

## Glossary

> One row per term. Pin the meaning, and call out collisions explicitly.
> Example: _"**Account** → the billing entity (a `Customer`), NOT a login (`User`)."_

| Term | Means | Not to be confused with |
| ---- | ----- | ----------------------- |
| **MCP server** | The process this repo builds; speaks MCP to a client and HTTP to the upstream API. | The upstream API itself. |
| **Upstream API** | The real third-party HTTP API being wrapped, described by an OpenAPI spec. | The MCP server. |
| **Client↔server auth** | How the MCP client (Claude/ChatGPT) authenticates to the MCP server. Locked: OAuth 2.1 Resource Server. | Server↔upstream auth — a separate link. |
| **Server↔upstream auth** | How the MCP server authenticates its outbound calls to the upstream API. Pluggable: `api_key` \| `bearer` \| `oauth_passthrough`. | Client↔server auth. |
| **Upstream credential injector** | The pluggable component that attaches upstream credentials to outbound requests, selected in `config/api.yaml`. | OAuth Resource Server validation (inbound). |
| **Generated tool** | An MCP tool auto-derived from one OpenAPI operation by `FastMCP.from_openapi`. | Custom/workflow tool. |
| **Custom (workflow) tool** | A hand-written per-API tool in `tools/custom/`; the only per-repo code divergence. | Generated tool. |
| **Handle** | An explicit opaque token a tool mints and returns so the model can pass it back later — the only way continuity exists in a stateless server. | Server-side session state (there is none). |

## Domain rules

> Invariants and rules that are always true in this domain.

- The server is **stateless**: no session state is retained between calls. Continuity is carried only by explicit handles passed as tool arguments.
- The **agnostic core** is never edited per API. The only per-API divergence is `config/api.yaml` and `tools/custom/`.
- Client↔server auth and server↔upstream auth are **independent layers** configured separately.
- The MCP server is a **Resource Server only**, never an Authorization Server. The AS is external and configured.
- **Tool selection** is include-all by default; `include`/`exclude`/`promote` rules curate. A startup warning fires above a configurable tool-count threshold (default ~50) but never blocks startup.
- **Annotations** are derived from HTTP method (GET/HEAD→readOnly+idempotent, PUT→idempotent, DELETE→destructive, openWorldHint always true), overridable per route via `annotate` rules.
- **Upstream responses** pass through faithfully up to a configurable size cap; above the cap they are truncated with a marker. No auto-pagination/reshaping in the core.
- **ChatGPT search/fetch** is off by default; when enabled it maps to two config-designated operations (search + get-by-id) with a field map, overridable by a custom tool.
- The **OpenAPI spec** is loaded once at startup from a `path` or `url` (vendored local file recommended for prod); no hot-reload; hard-fail on load/parse error.
- **Config errors and spec-load errors hard-fail at startup**; the tool-count threshold only warns. (Loud failure for config, soft warning for curation.)
- **Upstream reliability:** configurable timeout; upstream errors map to MCP errors carrying status + trimmed body; auto-retry only idempotent methods (GET/HEAD/PUT/DELETE) on 429/503 with backoff; never auto-retry POST.
- **Custom tools** auto-load via a `register(mcp)` entrypoint per module; on a name collision the custom tool shadows the generated one (logged at startup).
- **CI gate** is a deterministic contract test (sample spec + mocked upstream); golden prompt→tool-call evals are manual/scheduled and never block CI.
- A **handle** is pure convention: an opaque self-contained argument minted and re-accepted by a tool. The core keeps no handle store — statelessness stays literally true.

## Boundaries

> What lives where — the major modules and their responsibilities.

- **config.py** — load + validate `config/api.yaml`; fail loudly on bad config.
- **openapi.py** — `FastMCP.from_openapi` wiring: route maps (filter/promote), `readOnlyHint` annotation.
- **auth.py** — inbound OAuth 2.1 Resource Server validation + the pluggable upstream credential injector.
- **server.py** — assembly + stdio/HTTP transport switch.
- **tools/custom/** — per-API workflow tools (the only per-repo code).
- **tools/chatgpt.py** — optional `search`/`fetch` pair for ChatGPT Deep Research.
