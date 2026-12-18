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
    errors = []

    try:
        balance = Decimal(str(account_balance))
        risk = Decimal(str(planned_risk_amount))
        daily_loss = Decimal(str(daily_loss_pct))
        sl = Decimal(str(stop_loss))

        values = (balance, risk, daily_loss, sl)

        if not all(value.is_finite() for value in values):
            raise ValueError("Non-finite risk value")

    except (InvalidOperation, ValueError, TypeError):
        return {
            "status": "REJECTED",
            "reasons": ["Invalid or missing risk information"],
            "trade_authorized": False,
        }

    if balance <= 0:
        errors.append("Account balance must be positive")

    if risk < 0:
        errors.append("Planned risk cannot be negative")

    if daily_loss < 0:
        errors.append("Daily loss cannot be negative")

    if sl <= 0:
        errors.append("Stop loss must be positive")

    if type(open_positions) is not int or open_positions < 0:
        errors.append("Invalid open position count")

    if type(entry_batch_positions) is not int:
        errors.append("Invalid entry batch count")
    elif not MIN_BATCH_POSITIONS <= entry_batch_positions <= MAX_BATCH_POSITIONS:
        errors.append("Entry batch must contain 1 to 3 positions")

    if balance > 0 and risk > balance * RISK_PER_TRADE:
        errors.append("Trade risk exceeds the 0.5% limit")

    if daily_loss >= DAILY_LOSS_LIMIT:
        errors.append("Daily loss limit of 5% reached")

    if (
        type(open_positions) is int
        and open_positions >= 0
        and type(entry_batch_positions) is int
        and MIN_BATCH_POSITIONS <= entry_batch_positions <= MAX_BATCH_POSITIONS
        and open_positions + entry_batch_positions > MAX_OPEN_POSITIONS
    ):
        errors.append("Maximum of 10 open positions would be exceeded")

    if errors:
        return {
            "status": "REJECTED",
            "reasons": errors,
            "trade_authorized": False,
        }

    return {
        "status": "APPROVED_FOR_USER_REVIEW",
        "reasons": [
            "Risk checks passed; user approval is still required"
        ],
        "calculated_risk": float(risk),
        "trade_authorized": False,
    }
