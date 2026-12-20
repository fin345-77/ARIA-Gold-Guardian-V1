from smc.fvg import (
    validate_candles,
    detect_fvg,
    detect_ifvg,
    detect_bpr,
)


def test_bullish_fvg():
    candles = [
        {"open": 10, "high": 11, "low": 9, "close": 10},
        {"open": 12, "high": 14, "low": 12, "close": 13},
        {"open": 13, "high": 15, "low": 12, "close": 14},
    ]
    result = detect_fvg(candles)
    assert result[0]["type"] == "BULLISH_FVG"
    assert result[0]["lower"] == 11
    assert result[0]["upper"] == 12


def test_bearish_fvg():
    candles = [
        {"open": 14, "high": 15, "low": 13, "close": 14},
        {"open": 12, "high": 13, "low": 10, "close": 11},
        {"open": 10, "high": 12, "low": 9, "close": 10},
    ]
    result = detect_fvg(candles)
    assert result[0]["type"] == "BEARISH_FVG"


def test_invalid_candles():
    assert validate_candles([]) is False
    assert detect_fvg([]) == []


def test_bullish_ifvg():
    candles = [
        {"open": 10, "high": 11, "low": 9, "close": 10},
        {"open": 12, "high": 14, "low": 12, "close": 13},
        {"open": 13, "high": 15, "low": 12, "close": 14},
        {"open": 10, "high": 11, "low": 8, "close": 10},
    ]
    result = detect_ifvg(candles)
    assert result[0]["type"] == "BEARISH_IFVG"


def test_bpr_overlap():
    fvgs = [
        {"type": "BULLISH_FVG", "lower": 10, "upper": 15, "index": 2},
        {"type": "BEARISH_FVG", "lower": 12, "upper": 17, "index": 5},
    ]
    result = detect_bpr(fvgs)
    assert len(result) == 1
    assert result[0]["lower"] == 12
    assert result[0]["upper"] == 15
