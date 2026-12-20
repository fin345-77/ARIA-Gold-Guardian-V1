from uuid import uuid4

from trade_validation import validate_trade
from risk_guard import evaluate_risk


class HumanApproval:

    def __init__(self):
        self.pending_requests = {}

    def create_request(
        self,
        trade_signal,
        account_balance,
        planned_risk_amount,
        daily_loss_pct,
        open_positions,
    ):
        if not isinstance(trade_signal, dict):
            return {
                "status": "REJECTED",
                "reason": "Invalid trade signal",
                "trade_authorized": False,
            }

        required = ("side", "entry_price", "stop_loss", "take_profit")

        if any(key not in trade_signal for key in required):
            return {
                "status": "REJECTED",
                "reason": "Missing trade fields",
                "trade_authorized": False,
            }

        validation = validate_trade(
            trade_signal["side"],
            trade_signal["entry_price"],
            trade_signal["stop_loss"],
            trade_signal["take_profit"],
        )

        if validation["status"] != "APPROVED_FOR_USER_REVIEW":
            return {
                "status": "REJECTED",
                "stage": "TRADE_VALIDATION",
                "details": validation,
                "trade_authorized": False,
            }

        risk = evaluate_risk(
            account_balance,
            planned_risk_amount,
            daily_loss_pct,
            open_positions,
            1,
            trade_signal["stop_loss"],
        )

        if risk["status"] != "APPROVED_FOR_USER_REVIEW":
            return {
                "status": "REJECTED",
                "stage": "RISK_GUARD",
                "details": risk,
                "trade_authorized": False,
            }

        request_id = str(uuid4())

        self.pending_requests[request_id] = {
            "trade_signal": trade_signal.copy(),
            "validation": validation,
            "risk": risk,
            "approval_status": "PENDING",
            "trade_authorized": False,
        }

        return {
            "status": "PENDING",
            "request_id": request_id,
            "validation": "PASSED",
            "risk_check": "PASSED",
            "trade_authorized": False,
        }

    def approve(self, request_id):
        request = self.pending_requests.get(request_id)

        if request is None:
            return {"status": "NOT_FOUND", "trade_authorized": False}

        if request["approval_status"] != "PENDING":
            return {
                "status": "ALREADY_PROCESSED",
                "trade_authorized": False,
            }

        request["approval_status"] = "APPROVED"

        return {
            "status": "APPROVED",
            "request_id": request_id,
            "trade_authorized": False,
            "next_step": "READY_FOR_EXECUTION_SAFETY_CHECK",
        }

    def reject(self, request_id):
        request = self.pending_requests.get(request_id)

        if request is None:
            return {"status": "NOT_FOUND", "trade_authorized": False}

        if request["approval_status"] != "PENDING":
            return {
                "status": "ALREADY_PROCESSED",
                "trade_authorized": False,
            }

        request["approval_status"] = "REJECTED"

        return {
            "status": "REJECTED",
            "request_id": request_id,
            "trade_authorized": False,
        }

    def get_request(self, request_id):
        request = self.pending_requests.get(request_id)

        if request is None:
            return {"status": "NOT_FOUND"}

        return {
            "request_id": request_id,
            **request,
        }
