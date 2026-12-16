"""2.3.1: no tool takes an amount the person pays (a copay, a price elsewhere).

OpenAI's review of the ChatGPT plugin (2.3.0) rejected ``compare_prices`` for
collecting the medicine, strength, quantity AND the person's insurance copay.
The amount is gone from every input schema, every result and the instructions;
an assistant compares a price the person mentions with the dated card prices
itself. These tests keep it gone.
"""
from __future__ import annotations

import re

from finerx_mcp import server

# Argument names that would carry what a person pays or their insurance.
AMOUNT_ARGS = re.compile(r"compare|copay|co_pay|insurance|deductible|pay|amount|target", re.I)


async def test_no_input_schema_takes_an_amount_the_person_pays():
    tools = await server.mcp.list_tools()
    assert tools
    for tool in tools:
        props = (tool.inputSchema or {}).get("properties", {})
        offending = [name for name in props if AMOUNT_ARGS.search(name)]
        assert not offending, f"{tool.name} takes {offending}"


async def test_no_tool_description_asks_for_a_copay():
    for tool in await server.mcp.list_tools():
        assert "copay" not in (tool.description or "").lower(), tool.name


def test_instructions_keep_the_amount_in_the_conversation():
    text = server.INSTRUCTIONS
    assert "compare_to" not in text
    assert "copay" not in text.lower()
    assert "no FineRx tool takes that amount" in text
    assert "do not argue for the card" in text
    assert "all my prescriptions" not in text
