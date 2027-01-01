"""Regression test for issue #11: keep the tools/list response small.

Some MCP clients (Claude Desktop builds from early 2026 among them)
truncate or silently drop a large tools/list response, so the server's
tools never reach the model. FastMCP derives an outputSchema from every
tool's return annotation; with every tool returning StandardResponse,
those schemas made up most of the listing. The NoOutputSchema transform
in main.py strips outputSchema from the listing while the tools keep
returning their results unchanged.

Skipped when fastmcp is not installed.
"""

import asyncio

import pytest


def test_tools_list_has_no_output_schema():
    pytest.importorskip("fastmcp")

    # Imported after importorskip so collection cannot fail without fastmcp
    from amazing_marvin_mcp.main import mcp  # noqa: PLC0415

    tools = asyncio.run(mcp.list_tools())

    # The README lists 35 tools; 28 was the count in the issue report
    assert len(tools) >= 28
    assert all(tool.output_schema is None for tool in tools)
