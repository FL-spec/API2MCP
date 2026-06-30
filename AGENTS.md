# AGENTS.md

Repo conventions every agent (and human) follows. Keep this current — it's loaded
into every slice subagent.

## Commands

> Python 3.11+ managed with uv. These match `.github/workflows/ci.yml`.

- Install: `uv sync`
- Run (stdio, local dev): `uv run api2mcp` (transport selected by env var)
- Run (Streamable HTTP): `API2MCP_TRANSPORT=http uv run api2mcp`
- Test (all): `uv run pytest`
- Test one file: `uv run pytest <path>`
- Typecheck: `uv run mypy src`
- Lint: `uv run ruff check .`
- Format: `uv run ruff format .`

## Conventions

- Use the terms pinned in `CONTEXT.md`, nothing fuzzier (MCP server vs. upstream API;
  generated vs. custom tool; the two auth layers; handle).
- **The agnostic core is never edited per API.** The only per-API divergence is
  `config/api.yaml` and `src/api2mcp/tools/custom/`. If a change to the core is needed
  to support one specific API, treat it as a core capability (config-driven), not a
  one-off.
- No business logic, per-API tools, or hardcoded endpoints in the core.
- Favor **deep modules**: a simple interface over meaningful work (config loading,
  tool generation, the upstream injector, response capping).

## PR / commit rules

- **One vertical slice per PR.** No unrelated changes.
- Tests + typecheck + lint must pass before commit.
- Conventional, descriptive commit messages.
- Never weaken or skip a test to make it green.

## Security

- **Never commit secrets.** Upstream credentials and OAuth issuer config come from env
  / config and are validated loudly at startup.
- **Ask before adding a dependency.**
- Treat all external input — spec contents, tool arguments, upstream responses — as
  untrusted.

## Testing

- TDD: RED → GREEN → REFACTOR.
- The CI gate is the deterministic contract test (bundled sample spec + mocked
  upstream HTTP). **No LLM in CI.**
- Golden prompt→tool-call tasks (`tests/golden/`) are a manual/scheduled ergonomics
  check and never block CI.

## Gotchas

> Appended automatically during builds. Real, surprising things that bit us.

- _(none yet)_
