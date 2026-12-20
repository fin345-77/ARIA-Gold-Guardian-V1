from decimal import Decimal, InvalidOperation, ROUND_DOWN

from risk_guard import RISK_PER_TRADE


def calculate_lot_size(
    account_balance,
    entry_price,
    stop_loss,
    tick_size,
    tick_value,
    volume_step,
    min_volume,
    max_volume,
):
    try:
        balance = Decimal(str(account_balance))
        entry = Decimal(str(entry_price))
        sl = Decimal(str(stop_loss))
        tick = Decimal(str(tick_size))
        tick_val = Decimal(str(tick_value))
        step = Decimal(str(volume_step))
        min_lot = Decimal(str(min_volume))
        max_lot = Decimal(str(max_volume))

        values = (
            balance, entry, sl, tick,
            tick_val, step, min_lot, max_lot
        )

        if not all(v.is_finite() for v in values):
            raise ValueError("Non-finite input")

    except (InvalidOperation, ValueError, TypeError):
        return {
            "status": "REJECTED",
            "reasons": ["Invalid or missing calculator input"],
            "trade_authorized": False,
        }

    if balance <= 0 or entry <= 0 or sl <= 0:
        return {
            "status": "REJECTED",
            "reasons": ["Balance and prices must be positive"],
            "trade_authorized": False,
        }

    if tick <= 0 or tick_val <= 0 or step <= 0:
        return {
            "status": "REJECTED",
            "reasons": ["Invalid broker tick or volume specifications"],
            "trade_authorized": False,
        }

    if min_lot <= 0 or max_lot < min_lot:
        return {
            "status": "REJECTED",
            "reasons": ["Invalid broker volume limits"],
            "trade_authorized": False,
        }

    risk_amount = balance * RISK_PER_TRADE
    stop_distance = abs(entry - sl)

    loss_per_lot = (stop_distance / tick) * tick_val

    if loss_per_lot <= 0:
        return {
            "status": "REJECTED",
            "reasons": ["Invalid loss per lot"],
            "trade_authorized": False,
        }

    raw_volume = risk_amount / loss_per_lot

    volume_units = (raw_volume / step).to_integral_value(
        rounding=ROUND_DOWN
    )
    volume = volume_units * step

    if volume > max_lot:
        max_units = (max_lot / step).to_integral_value(
            rounding=ROUND_DOWN
        )
        volume = max_units * step

    if volume < min_lot:
        return {
            "status": "REJECTED",
            "reasons": ["Calculated volume is below broker minimum"],
            "risk_amount": float(risk_amount),
            "raw_volume": float(raw_volume),
            "trade_authorized": False,
        }

    estimated_risk = loss_per_lot * volume

    return {
        "status": "CALCULATED_FOR_USER_REVIEW",
        "risk_amount": float(risk_amount),
        "raw_volume": float(raw_volume),
        "volume": float(volume),
        "estimated_risk": float(estimated_risk),
        "risk_percent": float(
            estimated_risk / balance * 100
        ),
        "trade_authorized": False,
    }
