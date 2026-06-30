"""Shared contract-test harness fixtures.

These provide the deterministic, offline building blocks the contract test uses:
a bundled sample OpenAPI spec and a mocked upstream HTTP layer. No real network,
no LLM. The /autopilot slices consume these to assert tools/list + one tool call.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import respx

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE_SPEC = FIXTURES / "petstore-mini.json"
SAMPLE_BASE_URL = "https://petstore.example.com/v1"


@pytest.fixture
def sample_spec_path() -> Path:
    """Path to the bundled mini Petstore OpenAPI spec."""
    return SAMPLE_SPEC


@pytest.fixture
def sample_spec() -> dict[str, Any]:
    """The bundled mini Petstore spec, parsed."""
    return json.loads(SAMPLE_SPEC.read_text())


@pytest.fixture
def mock_upstream() -> Iterator[respx.MockRouter]:
    """A mocked upstream so tool calls never touch the real network.

    Routes mirror the bundled spec's operations. Extend per assertion as the
    contract test grows.
    """
    with respx.mock(base_url=SAMPLE_BASE_URL, assert_all_called=False) as router:
        router.get("/pets").respond(
            json=[{"id": "1", "name": "Rex", "status": "available"}]
        )
        router.get(url__regex=r"/pets/.+").respond(
            json={"id": "1", "name": "Rex", "status": "available"}
        )
        router.post("/pets").respond(status_code=201)
        yield router
