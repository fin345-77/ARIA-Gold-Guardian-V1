import unittest

from risk_guard import evaluate_risk


class TestRiskGuard(unittest.TestCase):

    def test_safe_trade(self):
        result = evaluate_risk(10000, 50, 0, 0, 1, 2300)
        self.assertEqual(result["status"], "APPROVED_FOR_USER_REVIEW")
        self.assertFalse(result["trade_authorized"])

    def test_risk_over_limit(self):
        result = evaluate_risk(10000, 51, 0, 0, 1, 2300)
        self.assertEqual(result["status"], "REJECTED")

    def test_daily_loss_limit(self):
        result = evaluate_risk(10000, 50, 5, 0, 1, 2300)
        self.assertEqual(result["status"], "REJECTED")

    def test_max_positions(self):
        result = evaluate_risk(10000, 50, 0, 8, 3, 2300)
        self.assertEqual(result["status"], "REJECTED")

    def test_reject_second_open_position(self):
        result = evaluate_risk(10000, 50, 0, 1, 1, 2300)
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])

    def test_reject_multiple_entry_batch(self):
        result = evaluate_risk(10000, 50, 0, 0, 2, 2300)
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])

    def test_missing_stop_loss_rejected(self):
        result = evaluate_risk(10000, 50, 0, 0, 1, None)
        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])

    def test_zero_stop_loss_rejected(self):
        result = evaluate_risk(10000, 50, 0, 0, 1, 0)
        self.assertEqual(result["status"], "REJECTED")

    def test_negative_stop_loss_rejected(self):
        result = evaluate_risk(10000, 50, 0, 0, 1, -2300)
        self.assertEqual(result["status"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
