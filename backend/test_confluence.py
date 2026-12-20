import pytest

from smc.confluence import evaluate_confluence


def evaluate(**overrides):
    data = {
        "market_direction": {"direction": "NEUTRAL"},
        "bos": {},
        "choch": {},
        "liquidity": [],
        "order_blocks": [],
        "fvgs": [],
        "ifvgs": [],
        "bprs": [],
    }
    data.update(overrides)
    return evaluate_confluence(**data)


def test_bullish_signal():
    result = evaluate(
        market_direction={"direction": "BULLISH"},
        bos={"bos": "BULLISH"},
        liquidity=[{"sweep": {"type": "SELL_SIDE_SWEEP"}}],
    )
    assert result["signal"] == "BUY"
    assert result["bullish_score"] == 5
    assert result["trade_authorized"] is False


def test_bearish_signal():
    result = evaluate(
        market_direction={"direction": "BEARISH"},
        bos={"bos": "BEARISH"},
        liquidity=[{"sweep": {"type": "BUY_SIDE_SWEEP"}}],
    )
    assert result["signal"] == "SELL"
    assert result["bearish_score"] == 5
    assert result["trade_authorized"] is False


def test_wait_when_score_is_low():
    result = evaluate(
        market_direction={"direction": "BULLISH"},
        order_blocks=[{"type": "BULLISH_OB"}],
    )
    assert result["signal"] == "WAIT"


def test_wait_when_directions_conflict():
    result = evaluate(
        bos={"bos": "BULLISH"},
        choch={"choch": "BEARISH"},
        liquidity=[{"sweep": {"type": "SELL_SIDE_SWEEP"}}],
    )
    assert result["signal"] == "WAIT"


def test_invalid_list_input():
    with pytest.raises(ValueError):
        evaluate(liquidity=None)


def test_neutral_bpr_does_not_create_direction():
    result = evaluate(
        bprs=[{
            "type": "BPR",
            "bullish_index": 1,
            "bearish_index": 2,
        }]
    )
    assert result["signal"] == "WAIT"
    assert result["bullish_score"] == 0
    assert result["bearish_score"] == 0
    assert result["trade_authorized"] is False


def test_multiple_fvgs_alone_must_wait():
    result = evaluate(
        market_direction={"direction": "NEUTRAL"},
        fvgs=[
            {"type": "BULLISH_FVG"},
            {"type": "BULLISH_FVG"},
            {"type": "BULLISH_FVG"},
            {"type": "BULLISH_FVG"},
        ],
    )

    assert result["signal"] == "WAIT"
    assert result["trade_authorized"] is False
