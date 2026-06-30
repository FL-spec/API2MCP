"""Smoke tests — keep CI green from the very first commit.

These assert the scaffold is coherent (package imports, sample spec is a valid
OpenAPI document with the operations the contract test relies on). The behavioral
contract test in test_contract.py is implemented by /autopilot.
"""

from __future__ import annotations

from typing import Any

import api2mcp


def test_package_version() -> None:
    assert isinstance(api2mcp.__version__, str)
    assert api2mcp.__version__


def test_sample_spec_is_valid_openapi(sample_spec: dict[str, Any]) -> None:
    assert sample_spec["openapi"].startswith("3.")
    assert "paths" in sample_spec


def test_sample_spec_has_expected_operations(sample_spec: dict[str, Any]) -> None:
    operation_ids = {
        op["operationId"]
        for path in sample_spec["paths"].values()
        for op in path.values()
        if "operationId" in op
    }
    # read-only (GET), write (POST), and a path-param GET — covers annotation cases.
    assert {"listPets", "createPet", "getPet"} <= operation_ids
