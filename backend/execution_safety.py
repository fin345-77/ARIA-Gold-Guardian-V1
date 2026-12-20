from trade_validation import validate_trade
from risk_guard import evaluate_risk


class ExecutionSafety:

    def check(self, approval_request, account_balance,
              planned_risk_amount, daily_loss_pct, open_positions):

        if not isinstance(approval_request, dict):
            return {
                "status": "REJECTED",
                "reason": "Invalid approval request",
                "trade_authorized": False,
            }

        if approval_request.get("approval_status") != "APPROVED":
            return {
                "status": "REJECTED",
                "reason": "Human approval required",
                "trade_authorized": False,
            }

        signal = approval_request.get("trade_signal")

        if not isinstance(signal, dict):
            return {
                "status": "REJECTED",
                "reason": "Missing trade signal",
                "trade_authorized": False,
            }

        required = ("side", "entry_price", "stop_loss", "take_profit")

        if any(key not in signal for key in required):
            return {
                "status": "REJECTED",
                "reason": "Missing SL, TP or trade information",
                "trade_authorized": False,
            }

        validation = validate_trade(
            signal["side"],
            signal["entry_price"],
            signal["stop_loss"],
            signal["take_profit"],
        )

        if validation["status"] != "APPROVED_FOR_USER_REVIEW":
            return {
                "status": "REJECTED",
                "stage": "TRADE_VALIDATION",
                "trade_authorized": False,
            }

        risk = evaluate_risk(
            account_balance,
            planned_risk_amount,
            daily_loss_pct,
            open_positions,
            1,
            signal["stop_loss"],
        )

        if risk["status"] != "APPROVED_FOR_USER_REVIEW":
            return {
                "status": "REJECTED",
                "stage": "RISK_GUARD",
                "trade_authorized": False,
            }

        return {
            "status": "READY_FOR_EXECUTION_REVIEW",
            "trade_authorized": False,
            "order_sent": False,
        }
