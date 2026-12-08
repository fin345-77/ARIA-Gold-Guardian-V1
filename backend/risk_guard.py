
from decimal import Decimal, InvalidOperation

RISK_PER_TRADE = Decimal("0.005")
DAILY_LOSS_LIMIT = Decimal("5")
MAX_OPEN_POSITIONS = 10
MIN_BATCH_POSITIONS = 1
MAX_BATCH_POSITIONS = 3


def evaluate_risk(
    account_balance,
    planned_risk_amount,
    daily_loss_pct,
    open_positions,
    entry_batch_positions,
    stop_loss,
):
    """Check a proposed trade before requesting user approval."""

    errors = []

    try:
        balance = Decimal(str(account_balance))
        risk = Decimal(str(planned_risk_amount))
        daily_loss = Decimal(str(daily_loss_pct))
        sl = Decimal(str(stop_loss))

        if balance <= 0 or risk < 0 or daily_loss < 0 or sl <= 0:
            raise ValueError("Invalid risk input")

    except (InvalidOperation, ValueError, TypeError):
        return {
            "status": "REJECTED",
            "reasons": ["Invalid or missing risk information"],
            "trade_authorized": False,
        }

    if not isinstance(open_positions, int) or open_positions < 0:
        errors.append("Invalid open position count")

    if not isinstance(entry_batch_positions, int):
        errors.append("Invalid entry batch count")
    elif not MIN_BATCH_POSITIONS <= entry_batch_positions <= MAX_BATCH_POSITIONS:
        errors.append("Entry batch must contain 1 to 3 positions")

    if risk > balance * RISK_PER_TRADE:
        errors.append("Trade risk exceeds the 0.5% limit")

    if daily_loss >= DAILY_LOSS_LIMIT:
        errors.append("Daily loss limit of 5% reached")

    if isinstance(open_positions, int) and isinstance(entry_batch_positions, int):
        if open_positions + entry_batch_positions > MAX_OPEN_POSITIONS:
            errors.append("Maximum of 10 open positions would be exceeded")

    if errors:
        return {
            "status": "REJECTED",
            "reasons": errors,
            "trade_authorized": False,
        }

    return {
        "status": "APPROVED_FOR_USER_REVIEW",
        "reasons": ["Risk checks passed; user approval is still required"],
        "trade_authorized": False,
    }
