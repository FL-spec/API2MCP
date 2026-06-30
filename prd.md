# PRD — API2MCP: Agnostic API-to-MCP Base

## Problem

Wrapping a third-party API as an MCP server that behaves correctly in both Claude
and ChatGPT is repetitive, error-prone work: spec ingestion, tool generation,
annotations, two separate auth links, context-safe responses, deployment, and tests
get rebuilt from scratch every time. There is no reusable base that turns an
OpenAPI-described API into a working remote MCP server with, in the clean case, only
a configuration change.

## Solution

A reusable repository, cloned per API, with two strictly separated layers:

- An **agnostic core** — never edited per API — that ingests an OpenAPI spec,
  generates MCP tools, applies annotations, handles both auth links, protects the
  context window, serves both transports, and ships with tests, a container, and CI.
- A **per-API layer** — the only divergence — consisting of one configuration file
  and an optional folder of custom workflow tools.

For an API with a clean spec and no need for workflow tools, shipping is a
configuration change with zero code. The core's behavior is identical across every
clone, so an integration that works for one API works the same way for the next.

### Locked architectural decisions

- **Framework & transport:** FastMCP (Python); Streamable HTTP for deployment, stdio
  for local development; no SSE. (ADR 0001)
- **Two-layer auth:** the server is an OAuth 2.1 Resource Server for the
  client↔server link and never an Authorization Server; the server↔upstream link uses
  a pluggable credential injector selected in configuration. (ADR 0002)
- **Stateless:** the core retains no session state and no handle store; continuity is
  carried only by explicit opaque arguments passed back to tools.

## User Stories

- **As an integrator with a clean OpenAPI spec,** I clone the repo, point the
  configuration at my spec and base URL, choose an upstream auth mode, and get a
  working MCP server exposing generated tools — without writing code.
- **As an integrator with a large API,** I curate the exposed surface with
  include/exclude/promote rules and am warned at startup when the tool count is high,
  so the server stays usable for the model.
- **As an integrator who needs a workflow,** I drop a custom tool into the per-API
  folder; it auto-loads and, if it shares a name with a generated tool, cleanly
  overrides it.
- **As an integrator targeting ChatGPT Deep Research,** I enable search/fetch by
  naming a search operation and a get-by-id operation plus a field map, with the
  option to override with a custom implementation.
- **As an operator,** I deploy over Streamable HTTP with OAuth, confident that the
  spec is reproducible, large responses won't blow the context window, and upstream
  failures surface actionably without duplicate writes.
- **As a developer,** I run the server locally over stdio with environment
  credentials and confirm the tool list and a single tool call before deploying.

## Implementation Decisions

**Configuration is the single per-API surface.** One configuration file declares the
spec location, the upstream base URL, the client↔server auth (external issuer
details), the server↔upstream auth mode and its parameters, tool curation and
annotation rules, response limits, reliability settings, and optional Deep Research
mapping. Configuration is validated on load and **hard-fails loudly** on anything
invalid.

**Auth is two independent layers.**
- *Client↔server:* the server validates incoming JWT bearer tokens (signature,
  issuer, audience, expiry, required scopes) against an externally configured
  Authorization Server and advertises OAuth 2.0 Protected Resource Metadata so
  clients can discover where to authenticate. It issues no tokens and performs no
  dynamic client registration. Under stdio, credentials come from the environment.
- *Server↔upstream:* a pluggable credential injector with three built-in modes —
  an API key (header or query), a static service bearer token from the environment,
  and pass-through of the validated client token (only when the upstream shares the
  client's identity provider). Adding a new scheme is a core change, never a per-API
  one.

**Tool generation from the spec.** Every operation becomes a generated tool by
default, so a clean spec works with no curation. Curation rules (matched on path,
method, or tag) include, exclude, or promote operations. When the generated tool
count exceeds a configurable threshold, the server emits a prominent startup warning
naming the count and pointing at the curation configuration, but **does not refuse to
start**. Tool names use the spec's operation identifier when present and otherwise a
sanitized method-and-path fallback, de-duplicated deterministically.

**Annotations are derived, then overridable.** The full MCP annotation set is derived
from the HTTP method by default — read-only and idempotent for safe reads, idempotent
for replacements, destructive for deletes, and open-world for all (it is an external
API). Per-route annotation rules in configuration flip any exception the spec cannot
express.

**Responses are context-safe.** Upstream responses pass through faithfully up to a
configurable size cap. Above the cap, the response is truncated and a clear marker
tells the model the payload was truncated and to narrow the query or paginate. The
core performs no automatic pagination or reshaping; that belongs to custom tools.

**Upstream calls are resilient but write-safe.** A configurable timeout bounds every
call. Upstream HTTP errors map to MCP tool errors carrying the status code and a
trimmed body so the model can self-correct. Automatic retry with bounded backoff
applies only to idempotent methods on transient errors (rate-limit and
service-unavailable); non-idempotent writes are never auto-retried.

**The spec is loaded once, reproducibly.** The spec is read at process start from a
configured local path or remote URL, with a vendored local file documented as the
default for deployment. Tools are fixed for the process lifetime; there is no
hot-reload. A spec that cannot be loaded or parsed prevents startup with a clear
error.

**Custom tools are the only per-repo code.** Each custom module exposes a single
registration entrypoint that the loader auto-discovers and invokes; no central wiring
is edited. On a name collision with a generated tool, the custom tool shadows the
generated one and the override is logged at startup.

**ChatGPT search/fetch is opt-in and mapped.** When enabled, the search tool maps to
a configured search/list operation and the fetch tool to a configured get-by-id
operation, with a field map reshaping results to the required identifier, title, URL,
and text shape. An integrator whose corpus does not fit this shape overrides with a
custom implementation. It is off by default.

**Handles are convention, not infrastructure.** The core stores nothing. A tool
needing continuity encodes its state into an opaque, self-contained argument it
returns and later accepts, so the server remains genuinely stateless and horizontally
scalable.

**Transport is environment-selected.** The same assembled server runs over stdio for
local development and Streamable HTTP for deployment, chosen at runtime.

**Conventional defaults** (not requiring per-API judgment): Python 3.11+ managed with
uv; configuration validated with a typed schema; structured logging; a container
image and CI pipeline shipped in the base.

## Testing Decisions

- **The CI gate is a deterministic contract test.** It loads a bundled sample spec
  (e.g. Petstore), mocks the upstream HTTP layer so no real network is touched,
  asserts that the tool list contains the expected generated tools with correct
  annotations, and confirms a single tool call returns the mocked upstream response.
- **Golden prompt→tool-call tasks are a manual or scheduled ergonomics check** run
  against a real model out of band. They never block CI, so CI stays fast,
  deterministic, and key-free.
- **Definition of done:** the server runs over both stdio and Streamable HTTP; the
  tool list returns generated tools for the sample spec with zero custom code; the
  contract test passes and CI is green; onboarding a new API requires only
  configuration edits unless it genuinely needs workflow tools.

## Out of Scope

- Any business logic, per-API tools, or hardcoded endpoints in the core — these live
  only in the per-API configuration file and the custom tools folder.
- Acting as an OAuth Authorization Server (token issuance, dynamic client
  registration).
- A server-side handle/session store of any kind.
- Automatic pagination, response aggregation, or response reshaping in the core.
- Hot-reloading or periodic refresh of the OpenAPI spec at runtime.
- Running LLM-based golden evaluations as part of CI.
- SSE transport.
