import unittest

from trade_validation import validate_trade


class TestTradeValidation(unittest.TestCase):

    def test_valid_buy(self):
        result = validate_trade("BUY", 2300, 2290, 2315)
        self.assertEqual(result["status"], "APPROVED_FOR_USER_REVIEW")
        self.assertFalse(result["trade_authorized"])
        self.assertEqual(result["calculated_rr"], 1.5)

    def test_valid_sell(self):
        result = validate_trade("SELL", 2300, 2310, 2285)
        self.assertEqual(result["status"], "APPROVED_FOR_USER_REVIEW")
        self.assertFalse(result["trade_authorized"])
        self.assertEqual(result["calculated_rr"], 1.5)

    def test_invalid_direction(self):
        result = validate_trade("HOLD", 2300, 2290, 2315)
        self.assertEqual(result["status"], "REJECTED")

    def test_buy_wrong_stop_loss(self):
        result = validate_trade("BUY", 2300, 2310, 2320)
        self.assertEqual(result["status"], "REJECTED")

    def test_buy_wrong_take_profit(self):
        result = validate_trade("BUY", 2300, 2290, 2280)
        self.assertEqual(result["status"], "REJECTED")

    def test_sell_wrong_stop_loss(self):
        result = validate_trade("SELL", 2300, 2290, 2280)
        self.assertEqual(result["status"], "REJECTED")

    def test_sell_wrong_take_profit(self):
        result = validate_trade("SELL", 2300, 2310, 2320)
        self.assertEqual(result["status"], "REJECTED")

    def test_risk_reward_below_minimum(self):
        result = validate_trade("BUY", 2300, 2290, 2310)
        self.assertEqual(result["status"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
