import pytest
from smc.order_block import detect_order_blocks


def test_bullish_order_block():
    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9.5},
        {"open": 10, "high": 11, "low": 8, "close": 9},
        {"open": 10, "high": 13, "low": 9.5, "close": 12},
    ]

    result = detect_order_blocks(candles)

    assert len(result) == 1
    assert result[0]["type"] == "BULLISH_OB"
    assert result[0]["index"] == 1


def test_bearish_order_block():
    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9.5},
        {"open": 9, "high": 11, "low": 8, "close": 10},
        {"open": 9, "high": 10, "low": 6, "close": 7},
    ]

    result = detect_order_blocks(candles)

    assert len(result) == 1
    assert result[0]["type"] == "BEARISH_OB"
    assert result[0]["index"] == 1


def test_invalid_candles():
    with pytest.raises(ValueError):
        detect_order_blocks([])


def test_bullish_ob_mitigated():
    from smc.order_block import detect_ob_mitigations

    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9},
        {"open": 10, "high": 13, "low": 9, "close": 12},
        {"open": 11, "high": 12, "low": 9, "close": 10},
    ]

    blocks = [{
        "type": "BULLISH_OB",
        "lower": 8,
        "upper": 11,
        "confirmation_index": 1,
    }]

    result = detect_ob_mitigations(candles, blocks)

    assert result[0]["mitigated"] is True
    assert result[0]["mitigation_index"] == 2


def test_bullish_ob_not_mitigated():
    from smc.order_block import detect_ob_mitigations

    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9},
        {"open": 10, "high": 13, "low": 9, "close": 12},
        {"open": 12, "high": 14, "low": 12, "close": 13},
    ]

    blocks = [{
        "type": "BULLISH_OB",
        "lower": 8,
        "upper": 11,
        "confirmation_index": 1,
    }]

    result = detect_ob_mitigations(candles, blocks)

    assert result[0]["mitigated"] is False
    assert result[0]["mitigation_index"] is None


def test_invalid_order_blocks():
    from smc.order_block import detect_ob_mitigations

    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9},
        {"open": 10, "high": 13, "low": 9, "close": 12},
        {"open": 12, "high": 14, "low": 12, "close": 13},
    ]

    blocks = [{
        "type": "BULLISH_OB",
        "lower": 11,
        "upper": 8,
        "confirmation_index": 1,
    }]

    assert detect_ob_mitigations(candles, blocks) == []


def test_bearish_ob_mitigated():
    from smc.order_block import detect_ob_mitigations

    candles = [
        {"open": 10, "high": 12, "low": 9, "close": 11},
        {"open": 9, "high": 11, "low": 7, "close": 8},
        {"open": 8, "high": 10, "low": 7, "close": 9},
    ]

    blocks = [{
        "type": "BEARISH_OB",
        "lower": 9,
        "upper": 12,
        "confirmation_index": 1,
    }]

    result = detect_ob_mitigations(candles, blocks)

    assert result[0]["mitigated"] is True
    assert result[0]["mitigation_index"] == 2
