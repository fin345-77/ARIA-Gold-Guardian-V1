ENGINE_VERSION = "1.0.1"


def evaluate_confluence(
    market_direction,
    bos,
    choch,
    liquidity,
    order_blocks,
    fvgs,
    ifvgs,
    bprs,
):
    inputs = {
        "liquidity": liquidity,
        "order_blocks": order_blocks,
        "fvgs": fvgs,
        "ifvgs": ifvgs,
        "bprs": bprs,
    }

    if not isinstance(market_direction, dict):
        market_direction = {"direction": "NEUTRAL"}

    for name, value in inputs.items():
        if not isinstance(value, list):
            raise ValueError(f"{name} must be a list")

    bullish = 0
    bearish = 0
    evidence = []

    def add(direction, points, reason):
        nonlocal bullish, bearish

        if direction == "BULLISH":
            bullish += points
            evidence.append(reason)
        elif direction == "BEARISH":
            bearish += points
            evidence.append(reason)

    direction = market_direction.get("direction")

    if direction == "BULLISH":
        add("BULLISH", 1, "BULLISH_MARKET_STRUCTURE")
    elif direction == "BEARISH":
        add("BEARISH", 1, "BEARISH_MARKET_STRUCTURE")

    if isinstance(bos, dict):
        if bos.get("bos") in ("BULLISH", "BEARISH"):
            add(bos["bos"], 2, f'{bos["bos"]}_BOS')

    if isinstance(choch, dict):
        if choch.get("choch") in ("BULLISH", "BEARISH"):
            add(choch["choch"], 2, f'{choch["choch"]}_CHOCH')

    for item in liquidity:
        if not isinstance(item, dict):
            continue

        sweep = item.get("sweep")
        if not isinstance(sweep, dict):
            continue

        if sweep.get("type") == "SELL_SIDE_SWEEP":
            add("BULLISH", 2, "SELL_SIDE_LIQUIDITY_SWEEP")
        elif sweep.get("type") == "BUY_SIDE_SWEEP":
            add("BEARISH", 2, "BUY_SIDE_LIQUIDITY_SWEEP")

    for item in order_blocks:
        if not isinstance(item, dict):
            continue

        if item.get("type") == "BULLISH_OB":
            add("BULLISH", 1, "BULLISH_ORDER_BLOCK")
        elif item.get("type") == "BEARISH_OB":
            add("BEARISH", 1, "BEARISH_ORDER_BLOCK")

    for item in fvgs + ifvgs:
        if not isinstance(item, dict):
            continue

        kind = item.get("type")

        if kind in ("BULLISH_FVG", "BULLISH_IFVG"):
            add("BULLISH", 1, kind)
        elif kind in ("BEARISH_FVG", "BEARISH_IFVG"):
            add("BEARISH", 1, kind)

    for item in bprs:
        if not isinstance(item, dict):
            continue

        bullish_index = item.get("bullish_index")
        bearish_index = item.get("bearish_index")

        if isinstance(bullish_index, int) and isinstance(bearish_index, int):
            add("NEUTRAL", 1, "BPR_OVERLAP")

    # Safety rules:
    # Neutral market direction must always WAIT.
    # Conflicting directional evidence must always WAIT.
    if direction not in ("BULLISH", "BEARISH"):
        signal = "WAIT"
    elif bullish > 0 and bearish > 0:
        signal = "WAIT"
    elif direction == "BULLISH" and bullish >= 4:
        signal = "BUY"
    elif direction == "BEARISH" and bearish >= 4:
        signal = "SELL"
    else:
        signal = "WAIT"

    return {
        "engine_version": ENGINE_VERSION,
        "signal": signal,
        "bullish_score": bullish,
        "bearish_score": bearish,
        "evidence": evidence,
        "trade_authorized": False,
    }
