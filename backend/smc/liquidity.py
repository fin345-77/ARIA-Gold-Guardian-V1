from math import isfinite


def validate_candles(candles):
    if not isinstance(candles, list) or len(candles) < 2:
        raise ValueError("At least 2 candles are required")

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


def detect_liquidity(candles, tolerance=0.5, min_touches=2):
    validate_candles(candles)

    if (
        isinstance(tolerance, bool)
        or not isinstance(tolerance, (int, float))
        or not isfinite(tolerance)
        or tolerance < 0
    ):
        raise ValueError("tolerance must be non-negative")

    if (
        isinstance(min_touches, bool)
        or not isinstance(min_touches, int)
        or min_touches < 2
    ):
        raise ValueError("min_touches must be at least 2")

    results = []

    for side, key in (
        ("BUY_SIDE", "high"),
        ("SELL_SIDE", "low"),
    ):
        clusters = []

        for index, candle in enumerate(candles):
            level = candle[key]
            matched = None

            for cluster in clusters:
                prices = [item["price"] for item in cluster]

                # Prevent chained clusters outside tolerance.
                if max(max(prices), level) - min(min(prices), level) <= tolerance:
                    matched = cluster
                    break

            if matched is None:
                clusters.append([{
                    "price": level,
                    "index": index,
                }])
            else:
                matched.append({
                    "price": level,
                    "index": index,
                })

        for cluster in clusters:
            if len(cluster) < min_touches:
                continue

            level = sum(
                item["price"] for item in cluster
            ) / len(cluster)

            last_touch = cluster[-1]["index"]
            sweep = None

            for index in range(last_touch + 1, len(candles)):
                candle = candles[index]

                if (
                    side == "BUY_SIDE"
                    and candle["high"] > level
                    and candle["close"] < level
                ):
                    sweep = {
                        "index": index,
                        "type": "BUY_SIDE_SWEEP",
                    }
                    break

                if (
                    side == "SELL_SIDE"
                    and candle["low"] < level
                    and candle["close"] > level
                ):
                    sweep = {
                        "index": index,
                        "type": "SELL_SIDE_SWEEP",
                    }
                    break

            results.append({
                "type": side,
                "level": level,
                "touches": len(cluster),
                "indices": [item["index"] for item in cluster],
                "sweep": sweep,
            })

    return results
