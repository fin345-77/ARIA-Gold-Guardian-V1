
from typing import Any

ENGINE_VERSION = "1.0.0"

VALID_TIMEFRAMES = ("H4", "H1", "M15", "M5")


def validate_candles(candles: list[dict[str, Any]]) -> bool:
    """Validate OHLC candle data before market analysis."""

    if not isinstance(candles, list) or len(candles) < 5:
        return False

    required = {"open", "high", "low", "close"}

    for candle in candles:
        if not isinstance(candle, dict):
            return False

        if not required.issubset(candle):
            return False

        try:
            open_price = float(candle["open"])
            high = float(candle["high"])
            low = float(candle["low"])
            close = float(candle["close"])
        except (TypeError, ValueError):
            return False

        prices = (open_price, high, low, close)

        if not all(map(lambda value: value == value and abs(value) != float("inf"), prices)):
            return False

        if low > high:
            return False

        if not low <= open_price <= high:
            return False

        if not low <= close <= high:
            return False

    return True


def find_swing_points(
    candles: list[dict[str, Any]],
    left: int = 2,
    right: int = 2,
) -> dict[str, list[dict[str, Any]]]:
    """Find confirmed swing highs and lows."""

    if not validate_candles(candles):
        return {"swing_highs": [], "swing_lows": []}

    if type(left) is not int or type(right) is not int:
        return {"swing_highs": [], "swing_lows": []}

    if left < 1 or right < 1:
        return {"swing_highs": [], "swing_lows": []}

    swing_highs = []
    swing_lows = []

    for index in range(left, len(candles) - right):
        current_high = float(candles[index]["high"])
        current_low = float(candles[index]["low"])

        previous = candles[index - left:index]
        following = candles[index + 1:index + right + 1]

        if all(current_high > float(c["high"]) for c in previous + following):
            swing_highs.append({
                "index": index,
                "price": current_high,
            })

        if all(current_low < float(c["low"]) for c in previous + following):
            swing_lows.append({
                "index": index,
                "price": current_low,
            })

    return {
        "swing_highs": swing_highs,
        "swing_lows": swing_lows,
    }


def determine_market_structure(
    candles: list[dict[str, Any]],
) -> dict[str, Any]:
    """Classify structure using the latest confirmed swing points."""

    if not validate_candles(candles):
        return {
            "status": "WAIT",
            "direction": "NEUTRAL",
            "reason": "Insufficient or invalid OHLC data",
        }

    swings = find_swing_points(candles)

    highs = swings["swing_highs"]
    lows = swings["swing_lows"]

    if len(highs) < 2 or len(lows) < 2:
        return {
            "status": "WAIT",
            "direction": "NEUTRAL",
            "reason": "Not enough confirmed swing points",
        }

    previous_high, latest_high = highs[-2], highs[-1]
    previous_low, latest_low = lows[-2], lows[-1]

    higher_high = latest_high["price"] > previous_high["price"]
    higher_low = latest_low["price"] > previous_low["price"]

    lower_high = latest_high["price"] < previous_high["price"]
    lower_low = latest_low["price"] < previous_low["price"]

    if higher_high and higher_low:
        direction = "BULLISH"
    elif lower_high and lower_low:
        direction = "BEARISH"
    else:
        direction = "NEUTRAL"

    return {
        "status": "ANALYZED",
        "direction": direction,
        "higher_high": higher_high,
        "higher_low": higher_low,
        "lower_high": lower_high,
        "lower_low": lower_low,

        "latest_swing_high": latest_high["price"],
        "latest_swing_low": latest_low["price"],
        "trade_authorized": False,
    }

def detect_bos(candles: list[dict[str, Any]]) -> dict[str, Any]:
    """Detect BOS using the latest candle close and confirmed prior swings."""

    if not validate_candles(candles) or len(candles) < 6:
        return {
            "status": "WAIT",
            "bos": None,
            "reason": "Insufficient or invalid OHLC data",
            "trade_authorized": False,
        }

    # Exclude the latest candle when identifying previous swing levels.
    history = candles[:-1]
    swings = find_swing_points(history)

    latest_close = float(candles[-1]["close"])
    highs = swings["swing_highs"]
    lows = swings["swing_lows"]

    if highs and latest_close > highs[-1]["price"]:
        return {
            "status": "DETECTED",
            "bos": "BULLISH",
            "broken_level": highs[-1]["price"],
            "latest_close": latest_close,
            "trade_authorized": False,
        }

    if lows and latest_close < lows[-1]["price"]:
        return {
            "status": "DETECTED",
            "bos": "BEARISH",
            "broken_level": lows[-1]["price"],
            "latest_close": latest_close,
            "trade_authorized": False,
        }

    return {
        "status": "WAIT",
        "bos": None,
        "reason": "No confirmed candle-close break",
        "trade_authorized": False,
    }


def detect_choch(
    candles: list[dict[str, Any]],
    previous_direction: str,
) -> dict[str, Any]:
    """Detect a change of character against the prior market direction."""

    wait_result = {
        "status": "WAIT",
        "choch": None,
        "broken_level": None,
        "trade_authorized": False,
    }

    if not validate_candles(candles):
        return wait_result

    if previous_direction not in ("BULLISH", "BEARISH"):
        return wait_result

    history = candles[:-1]
    swings = find_swing_points(history)

    latest_close = float(candles[-1]["close"])
    highs = swings["swing_highs"]
    lows = swings["swing_lows"]

    if previous_direction == "BULLISH" and lows:
        level = lows[-1]["price"]

        if latest_close < level:
            return {
                "status": "DETECTED",
                "choch": "BEARISH",
                "broken_level": level,
                "latest_close": latest_close,
                "trade_authorized": False,
            }

    if previous_direction == "BEARISH" and highs:
        level = highs[-1]["price"]

        if latest_close > level:
            return {
                "status": "DETECTED",
                "choch": "BULLISH",
                "broken_level": level,
                "latest_close": latest_close,
                "trade_authorized": False,
            }

    return wait_result
