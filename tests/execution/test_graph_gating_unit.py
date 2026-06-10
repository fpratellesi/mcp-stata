"""Unit tests for the graph-pipeline gating predicate."""

import pytest

from mcp_stata.stata_client import _command_may_produce_graph


@pytest.mark.parametrize(
    "code",
    [
        "summarize price mpg",
        "regress price mpg weight",
        "gen x = 1",
        "list in 1/5",
        "tabulate foreign",
        "use mydata, clear",
        "count",
    ],
)
def test_known_non_graph_commands_are_gated(code):
    assert _command_may_produce_graph(code) is False


@pytest.mark.parametrize(
    "code",
    [
        "twoway scatter price mpg",
        "histogram price",
        "graph bar price, over(foreign)",
        "marginsplot",
        "coefplot",
        "kdensity price",
    ],
)
def test_graph_commands_keep_the_pipeline(code):
    assert _command_may_produce_graph(code) is True


@pytest.mark.parametrize(
    "code",
    [
        # Prefixes hide the real verb - must stay safe.
        "by foreign: scatter price mpg",
        "quietly: regress y x",
        "bysort id: gen n = _n",
        # Multi-statement blocks - must stay safe.
        "regress y x\ntwoway scatter y x",
        "gen a = 1; scatter a a",
        # Unknown user programs - must stay safe.
        "mycustomprog price",
        # Explicit graph options force detection even on gated verbs.
        "scatter price mpg, name(g1)",
        "regress y x, saving(g2)",
    ],
)
def test_uncertain_commands_default_to_safe(code):
    assert _command_may_produce_graph(code) is True


def test_env_toggle_always(monkeypatch):
    monkeypatch.setenv("MCP_STATA_GRAPH_AUTODETECT", "always")
    assert _command_may_produce_graph("summarize price") is True


def test_env_toggle_off(monkeypatch):
    monkeypatch.setenv("MCP_STATA_GRAPH_AUTODETECT", "off")
    assert _command_may_produce_graph("twoway scatter price mpg") is False


def test_empty_command():
    assert _command_may_produce_graph("") is False
    assert _command_may_produce_graph("   ") is False
