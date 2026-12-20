import pytest
from smc.liquidity import detect_liquidity


def test_buy_side_liquidity_and_sweep():
    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9},
        {"open": 10, "high": 12, "low": 9, "close": 11},
        {"open": 10, "high": 12.1, "low": 9, "close": 11},
        {"open": 11, "high": 13, "low": 10, "close": 11},
    ]

    result = detect_liquidity(candles, tolerance=0.2)

    buy_side = next(item for item in result if item["type"] == "BUY_SIDE")

    assert buy_side["touches"] == 2
    assert buy_side["sweep"]["type"] == "BUY_SIDE_SWEEP"
    assert buy_side["sweep"]["index"] == 3


def test_sell_side_liquidity_and_sweep():
    candles = [
        {"open": 11, "high": 12, "low": 10, "close": 11},
        {"open": 10, "high": 11, "low": 8, "close": 9},
        {"open": 10, "high": 11, "low": 8.1, "close": 9},
        {"open": 9, "high": 10, "low": 7, "close": 9},
    ]

    result = detect_liquidity(candles, tolerance=0.2)

    sell_side = next(item for item in result if item["type"] == "SELL_SIDE")

    assert sell_side["touches"] == 2
    assert sell_side["sweep"]["type"] == "SELL_SIDE_SWEEP"
    assert sell_side["sweep"]["index"] == 3


def test_invalid_candles():
    with pytest.raises(ValueError):
        detect_liquidity([])


def test_invalid_tolerance():
    candles = [
        {"open": 9, "high": 10, "low": 8, "close": 9},
        {"open": 9, "high": 11, "low": 8, "close": 10},
    ]

    with pytest.raises(ValueError):
        detect_liquidity(candles, tolerance=-1)
