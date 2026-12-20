from decimal import Decimal, InvalidOperation

MIN_RISK_REWARD = Decimal("1.5")


def validate_trade(side, entry_price, stop_loss, take_profit):
    errors = []

    if not isinstance(side, str):
        return {
            "status": "REJECTED",
            "reasons": ["Invalid trade direction"],
            "trade_authorized": False,
        }

    side = side.strip().upper()

    if side not in ("BUY", "SELL"):
        errors.append("Trade direction must be BUY or SELL")

    try:
        entry = Decimal(str(entry_price))
        sl = Decimal(str(stop_loss))
        tp = Decimal(str(take_profit))

        values = (entry, sl, tp)

        if not all(value.is_finite() for value in values):
            raise ValueError("Non-finite price")

    except (InvalidOperation, ValueError, TypeError):
        return {
            "status": "REJECTED",
            "reasons": ["Invalid or missing price information"],
            "trade_authorized": False,
        }

    if entry <= 0:
        errors.append("Entry price must be positive")

    if sl <= 0:
        errors.append("Stop Loss must be positive")

    if tp <= 0:
        errors.append("Take Profit must be positive")

    if errors:
        return {
            "status": "REJECTED",
            "reasons": errors,
            "trade_authorized": False,
        }

    if side == "BUY":
        if not sl < entry:
            errors.append("BUY Stop Loss must be below Entry Price")
        if not tp > entry:
            errors.append("BUY Take Profit must be above Entry Price")

    elif side == "SELL":
        if not sl > entry:
            errors.append("SELL Stop Loss must be above Entry Price")
        if not tp < entry:
            errors.append("SELL Take Profit must be below Entry Price")

    if errors:
        return {
            "status": "REJECTED",
            "reasons": errors,
            "trade_authorized": False,
        }

    risk_distance = abs(entry - sl)
    reward_distance = abs(tp - entry)
    risk_reward = reward_distance / risk_distance

    if risk_reward < MIN_RISK_REWARD:
        return {
            "status": "REJECTED",
            "reasons": ["Risk Reward is below the minimum 1:1.5"],
            "calculated_rr": float(risk_reward),
            "trade_authorized": False,
        }

    return {
        "status": "APPROVED_FOR_USER_REVIEW",
        "reasons": ["Trade prices and Risk Reward passed validation"],
        "calculated_rr": float(risk_reward),
        "trade_authorized": False,
    }
