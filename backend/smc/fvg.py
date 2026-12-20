from typing import Any
from math import isfinite


def validate_candles(candles: list[dict[str, Any]]) -> bool:
    if not isinstance(candles, list) or len(candles) < 3:
        return False

    for candle in candles:
        if not isinstance(candle, dict):
            return False

        values = []
        for key in ("open", "high", "low", "close"):
            value = candle.get(key)

            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return False

            if not isfinite(value):
                return False

            values.append(value)

        o, h, l, c = values

        if l > h or not l <= o <= h or not l <= c <= h:
            return False

    return True


def detect_fvg(candles: list[dict[str, Any]]) -> list[dict]:
    if not validate_candles(candles):
        return []

    results = []

    for i in range(2, len(candles)):
        first = candles[i - 2]
        third = candles[i]

        first_high = float(first["high"])
        first_low = float(first["low"])
        third_high = float(third["high"])
        third_low = float(third["low"])

        if third_low > first_high:
            results.append({
                "type": "BULLISH_FVG",
                "index": i,
                "lower": first_high,
                "upper": third_low,
            })

        elif third_high < first_low:
            results.append({
                "type": "BEARISH_FVG",
                "index": i,
                "lower": third_high,
                "upper": first_low,
            })

    return results


def detect_ifvg(
    candles: list[dict[str, Any]],
    fvgs: list[dict] | None = None,
) -> list[dict]:
    if not validate_candles(candles):
        return []

    fvgs = detect_fvg(candles) if fvgs is None else fvgs

    if not isinstance(fvgs, list):
        return []

    results = []

    for fvg in fvgs:
        if not isinstance(fvg, dict):
            continue

        kind = fvg.get("type")
        index = fvg.get("index")
        lower = fvg.get("lower")
        upper = fvg.get("upper")

        if kind not in ("BULLISH_FVG", "BEARISH_FVG"):
            continue

        if isinstance(index, bool) or not isinstance(index, int):
            continue

        if not 0 <= index < len(candles) - 1:
            continue

        if any(
            isinstance(v, bool)
            or not isinstance(v, (int, float))
            or not isfinite(v)
            for v in (lower, upper)
        ):
            continue

        if lower >= upper:
            continue

        later = candles[index + 1:]
        closes = [float(c["close"]) for c in later]

        if kind == "BULLISH_FVG" and any(c < lower for c in closes):
            results.append({
                **fvg,
                "type": "BEARISH_IFVG",
            })

        elif kind == "BEARISH_FVG" and any(c > upper for c in closes):
            results.append({
                **fvg,
                "type": "BULLISH_IFVG",
            })

    return results

def detect_bpr(fvgs: list[dict]) -> list[dict]:
    if not isinstance(fvgs, list):
        return []

    bullish = []
    bearish = []

    for fvg in fvgs:
        if not isinstance(fvg, dict):
            continue

        kind = fvg.get("type")
        lower = fvg.get("lower")
        upper = fvg.get("upper")
        index = fvg.get("index")

        if kind not in ("BULLISH_FVG", "BEARISH_FVG"):
            continue

        if (
            isinstance(index, bool)
            or not isinstance(index, int)
            or index < 0
        ):
            continue

        if any(
            isinstance(v, bool)
            or not isinstance(v, (int, float))
            or not isfinite(v)
            for v in (lower, upper)
        ):
            continue

        if lower >= upper:
            continue

        if kind == "BULLISH_FVG":
            bullish.append(fvg)
        else:
            bearish.append(fvg)

    results = []

    for bull in bullish:
        for bear in bearish:
            lower = max(bull["lower"], bear["lower"])
            upper = min(bull["upper"], bear["upper"])

            if lower < upper:
                results.append({
                    "type": "BPR",
                    "lower": lower,
                    "upper": upper,
                    "bullish_index": bull["index"],
                    "bearish_index": bear["index"],
                })

    return results

