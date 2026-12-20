import unittest

from human_approval import HumanApproval


class TestHumanApproval(unittest.TestCase):

    def setUp(self):
        self.approval = HumanApproval()
        self.signal = {
            "side": "BUY",
            "entry_price": 2300,
            "stop_loss": 2290,
            "take_profit": 2315,
        }

    def create(self, signal=None, risk=50, daily_loss=0, positions=0):
        return self.approval.create_request(
            signal or self.signal,
            10000,
            risk,
            daily_loss,
            positions,
        )

    def test_valid_request_pending(self):
        result = self.create()
        self.assertEqual(result["status"], "PENDING")
        self.assertFalse(result["trade_authorized"])

    def test_approve_request(self):
        created = self.create()
        result = self.approval.approve(created["request_id"])
        self.assertEqual(result["status"], "APPROVED")
        self.assertFalse(result["trade_authorized"])

    def test_reject_request(self):
        created = self.create()
        result = self.approval.reject(created["request_id"])
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])

    def test_invalid_trade_rejected(self):
        signal = {**self.signal, "stop_loss": 2310}
        result = self.create(signal=signal)
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["stage"], "TRADE_VALIDATION")

    def test_risk_over_limit_rejected(self):
        result = self.create(risk=51)
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["stage"], "RISK_GUARD")

    def test_daily_loss_limit_rejected(self):
        result = self.create(daily_loss=5)
        self.assertEqual(result["status"], "REJECTED")

    def test_existing_position_rejected(self):
        result = self.create(positions=1)
        self.assertEqual(result["status"], "REJECTED")

    def test_unknown_request(self):
        result = self.approval.approve("unknown-id")
        self.assertEqual(result["status"], "NOT_FOUND")

    def test_cannot_approve_twice(self):
        created = self.create()
        request_id = created["request_id"]
        self.approval.approve(request_id)
        result = self.approval.approve(request_id)
        self.assertEqual(result["status"], "ALREADY_PROCESSED")

    def test_missing_trade_fields(self):
        result = self.create(signal={"side": "BUY"})
        self.assertEqual(result["status"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
