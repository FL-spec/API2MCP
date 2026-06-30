# 0001 — Framework and transport

- **Status:** Accepted
- **Date:** 2026-06-30

## Context

API2MCP must turn any OpenAPI-described API into a remote MCP server that works in
both Claude and ChatGPT, and stay maintainable across many cloned repos. We need a
framework with first-class OpenAPI ingestion and a transport supported by both
clients.

## Decision

- **Framework:** FastMCP (Python). It has native OpenAPI import (`FastMCP.from_openapi`)
  and is the framework OpenAI's own MCP documentation is built on.
- **Transport:** Streamable HTTP for deployment; stdio for local development. No SSE.

Transport is selected at runtime from an environment variable.

## Consequences

- Tool generation rides on FastMCP's OpenAPI support; we inherit its route-map and
  annotation model rather than building our own.
- Dropping SSE keeps the surface small and matches current client support; if a
  future client requires SSE this ADR must be revisited.
- Python + uv is the toolchain for every clone.

## Alternatives considered

- **Hand-rolled MCP server** — full control, but we'd reimplement OpenAPI ingestion
  and transport plumbing that FastMCP already provides.
- **SSE transport** — older MCP transport; redundant given Streamable HTTP and adds
  surface area.
