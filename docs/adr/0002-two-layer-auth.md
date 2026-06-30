# 0002 — Two-layer auth: OAuth 2.1 Resource Server + pluggable upstream injector

- **Status:** Accepted
- **Date:** 2026-06-30

## Context

The MCP server sits on two distinct auth links: the client (Claude/ChatGPT) talking
to the server, and the server talking to the real upstream API. The original plan
named "OAuth 2.1 over HTTP" but only described the first link. The second link varies
wildly across APIs (API key, static bearer, OAuth) and is the part that must stay
agnostic so most clones ship with config only.

## Decision

Auth is split into two independently configured layers:

1. **Client ↔ MCP server** — the MCP server is an OAuth 2.1 **Resource Server** and
   **never an Authorization Server**. The AS is external, configured in
   `config/api.yaml` by issuer URL (+ JWKS/discovery). The server validates incoming
   JWT bearer tokens (signature, issuer, audience, expiry, required scopes) and serves
   **OAuth 2.0 Protected Resource Metadata (RFC 9728)** pointing at that AS so MCP
   clients can discover where to authenticate. No token issuance, no Dynamic Client
   Registration in the core. This is locked and identical in every clone. For stdio
   local dev, credentials come from the environment instead.
2. **Server ↔ upstream API** — a pluggable **upstream credential injector** selected
   in `config/api.yaml`, with three built-in modes:
   - `api_key` — inject a key as a header or query parameter.
   - `bearer` — inject a static service token read from the environment.
   - `oauth_passthrough` — forward the validated client token upstream (only valid
     when the upstream shares the client's identity provider).

## Consequences

- ~90% of APIs configure `api_key` or `bearer` and ship with zero auth code.
- `oauth_passthrough` preserves per-user identity at the upstream when IdPs align.
- The two links can be reasoned about and tested independently.
- Adding a new upstream auth scheme means adding an injector mode in the core, not
  editing per-API code.

## Alternatives considered

- **Service credential only** — one app-level upstream credential; simpler but the
  upstream loses per-user identity for every API.
- **OAuth passthrough only** — cleanest identity story but breaks for the many APIs
  authenticated by API key or static bearer.
