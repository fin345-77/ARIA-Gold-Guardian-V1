from math import isfinite


def validate_candles(candles):
    if not isinstance(candles, list) or len(candles) < 3:
        raise ValueError("At least 3 candles are required")

    for candle in candles:
        if not isinstance(candle, dict):
            raise ValueError("Each candle must be a dictionary")

        for key in ("open", "high", "low", "close"):
            value = candle.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"Invalid {key}")
            if not isfinite(value):
                raise ValueError(f"Invalid {key}")

        if candle["high"] < max(candle["open"], candle["close"]):
            raise ValueError("Invalid candle high")
        if candle["low"] > min(candle["open"], candle["close"]):
            raise ValueError("Invalid candle low")
        if candle["high"] < candle["low"]:
            raise ValueError("Invalid candle range")


def detect_order_blocks(candles, lookback=5):
    validate_candles(candles)

    if not isinstance(lookback, int) or isinstance(lookback, bool) or lookback < 1:
        raise ValueError("lookback must be a positive integer")

    results = []

    for i in range(1, len(candles)):
        current = candles[i]

        # Bullish displacement: close above previous candle high.
        if current["close"] > candles[i - 1]["high"]:
            start = max(0, i - lookback)
            for j in range(i - 1, start - 1, -1):
                candle = candles[j]
                if candle["close"] < candle["open"]:
                    results.append({
                        "type": "BULLISH_OB",
                        "lower": candle["low"],
                        "upper": candle["high"],
                        "index": j,
                        "confirmation_index": i,
                    })
                    break

        # Bearish displacement: close below previous candle low.
        if current["close"] < candles[i - 1]["low"]:
            start = max(0, i - lookback)
            for j in range(i - 1, start - 1, -1):
                candle = candles[j]
                if candle["close"] > candle["open"]:
                    results.append({
                        "type": "BEARISH_OB",
                        "lower": candle["low"],
                        "upper": candle["high"],
                        "index": j,
                        "confirmation_index": i,
                    })
                    break

    return results


def detect_ob_mitigations(candles, order_blocks):
    validate_candles(candles)

    if not isinstance(order_blocks, list):
        raise ValueError("order_blocks must be a list")

    results = []

    for block in order_blocks:
        if not isinstance(block, dict):
            continue

        kind = block.get("type")
        lower = block.get("lower")
        upper = block.get("upper")
        confirmation = block.get("confirmation_index")

        if kind not in ("BULLISH_OB", "BEARISH_OB"):
            continue

        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            for value in (lower, upper)
        ):
            continue

        if lower >= upper:
            continue

        if (
            isinstance(confirmation, bool)
            or not isinstance(confirmation, int)
            or not 0 <= confirmation < len(candles)
        ):
            continue

        mitigation = None

        for i in range(confirmation + 1, len(candles)):
            candle = candles[i]

            if candle["low"] <= upper and candle["high"] >= lower:
                mitigation = i
                break

        results.append({
            **block,
            "mitigated": mitigation is not None,
            "mitigation_index": mitigation,
        })

    return results
