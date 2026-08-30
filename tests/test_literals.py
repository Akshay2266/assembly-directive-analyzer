"""Tests for literal detection and LTORG literal pools."""

from analyzer import AssemblyAnalyzer


def test_literal_detection_in_operand():
    source = "MOVER AREG, ='5'\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_table) == 1
    assert result.literal_table[0].literal == "='5'"
    assert result.literal_table[0].line == 1


def test_duplicate_literal_recorded_once():
    source = "MOVER AREG, ='5'\nADD AREG, ='5'\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_table) == 1


def test_ltorg_creates_pool_from_pending_literals():
    source = "MOVER AREG, ='5'\nADD AREG, ='10'\nLTORG\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_pools) == 1
    pool = result.literal_pools[0]
    assert pool.origin_statement == "LTORG"
    assert [l.literal for l in pool.literals] == ["='5'", "='10'"]


def test_multiple_ltorg_create_multiple_pools():
    source = "MOVER AREG, ='5'\nLTORG\nMOVER BREG, ='10'\nLTORG\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_pools) == 2
    assert [l.literal for l in result.literal_pools[0].literals] == ["='5'"]
    assert [l.literal for l in result.literal_pools[1].literals] == ["='10'"]


def test_pending_literals_flushed_at_end():
    source = "MOVER AREG, ='5'\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_pools) == 1
    assert result.literal_pools[0].origin_statement == "END (implicit)"
    entry = result.literal_table[0]
    assert entry.status == "ASSIGNED"
    assert entry.pool == 1


def test_literal_in_sample_complete():
    source = "MOVER AREG, ='5'\nADD AREG, ='10'\nLTORG\n"
    result = AssemblyAnalyzer().analyze(source)
    assert len(result.literal_table) == 2
    literals = {e.literal for e in result.literal_table}
    assert literals == {"='5'", "='10'"}
