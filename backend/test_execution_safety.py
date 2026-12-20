import unittest

from execution_safety import ExecutionSafety


class TestExecutionSafety(unittest.TestCase):

    def setUp(self):
        self.safety = ExecutionSafety()
        self.request = {
            "approval_status": "APPROVED",
            "trade_signal": {
                "side": "BUY",
                "entry_price": 2300,
                "stop_loss": 2290,
                "take_profit": 2315,
            },
        }

    def check(self, request=None, risk=50, daily_loss=0, positions=0):
        return self.safety.check(
            request or self.request,
            10000,
            risk,
            daily_loss,
            positions,
        )

    def test_valid_approved_trade(self):
        result = self.check()
        self.assertEqual(result["status"], "READY_FOR_EXECUTION_REVIEW")
        self.assertFalse(result["trade_authorized"])
        self.assertFalse(result["order_sent"])

    def test_approval_required(self):
        request = {**self.request, "approval_status": "PENDING"}
        result = self.check(request=request)
        self.assertEqual(result["status"], "REJECTED")

    def test_missing_stop_loss(self):
        request = {
            "approval_status": "APPROVED",
            "trade_signal": {
                "side": "BUY",
                "entry_price": 2300,
                "take_profit": 2315,
            },
        }
        result = self.check(request=request)
        self.assertEqual(result["status"], "REJECTED")

    def test_invalid_trade_rejected(self):
        request = {
            **self.request,
            "trade_signal": {
                **self.request["trade_signal"],
                "stop_loss": 2310,
            },
        }
        result = self.check(request=request)
        self.assertEqual(result["stage"], "TRADE_VALIDATION")

    def test_risk_limit_rejected(self):
        result = self.check(risk=51)
        self.assertEqual(result["stage"], "RISK_GUARD")

    def test_daily_loss_rejected(self):
        result = self.check(daily_loss=5)
        self.assertEqual(result["status"], "REJECTED")

    def test_existing_position_rejected(self):
        result = self.check(positions=1)
        self.assertEqual(result["status"], "REJECTED")

    def test_invalid_request_rejected(self):
        result = self.safety.check(None, 10000, 50, 0, 0)
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])


if __name__ == "__main__":
    unittest.main()
