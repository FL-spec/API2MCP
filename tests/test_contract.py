"""The contract test — the CI gate (per prd.md).

It loads the bundled sample spec, mocks the upstream HTTP layer, asserts that
tools/list returns the expected generated tools with correct annotations, and
that one tool call returns the mocked upstream response. Deterministic, offline,
no LLM.

The harness (fixtures in conftest.py, bundled spec) is in place. The assertions
below are skipped until /autopilot builds the server; un-skip each as the
corresponding slice lands. Imports of the not-yet-existing server live INSIDE the
test bodies so collection stays green.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import respx

REASON = "server not implemented yet — /autopilot builds this slice"


@pytest.mark.skip(reason=REASON)
def test_tools_list_matches_spec(sample_spec_path: Path) -> None:
    """tools/list exposes one tool per spec operation with derived annotations."""
    from api2mcp.server import build_server  # noqa: F401

    # server = build_server(config_for(sample_spec_path))
    # tools = {t.name: t for t in server.list_tools()}
    # assert {"listPets", "createPet", "getPet"} <= tools.keys()
    # assert tools["listPets"].annotations["readOnlyHint"] is True
    # assert tools["createPet"].annotations.get("readOnlyHint", False) is False


@pytest.mark.skip(reason=REASON)
def test_one_tool_call_hits_mocked_upstream(
    sample_spec_path: Path, mock_upstream: respx.MockRouter
) -> None:
    """Calling a generated tool returns the mocked upstream response."""
    from api2mcp.server import build_server  # noqa: F401

    # server = build_server(config_for(sample_spec_path))
    # result = server.call_tool("listPets", {})
    # assert result[0]["name"] == "Rex"
    # assert mock_upstream.calls.called
