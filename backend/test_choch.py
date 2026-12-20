import unittest

from market_direction import detect_choch


class TestCHoCH(unittest.TestCase):

    def make_candles(self, final_high, final_low, final_close):
        candles = [
            {"open": 10, "high": 11, "low": 9, "close": 10},
            {"open": 10, "high": 12, "low": 8, "close": 10},
            {"open": 10, "high": 15, "low": 5, "close": 10},
            {"open": 10, "high": 12, "low": 8, "close": 10},
            {"open": 10, "high": 11, "low": 9, "close": 10},
            {"open": 10, "high": 12, "low": 8, "close": 10},
            {"open": 10, "high": 11, "low": 9, "close": 10},
            {
                "open": 10,
                "high": final_high,
                "low": final_low,
                "close": final_close,
            },
        ]
        return candles

    def test_bearish_choch(self):
        result = detect_choch(
            self.make_candles(10, 3, 4), "BULLISH"
        )
        self.assertEqual(result["choch"], "BEARISH")
        self.assertFalse(result["trade_authorized"])

    def test_bullish_choch(self):
        result = detect_choch(
            self.make_candles(17, 10, 16), "BEARISH"
        )
        self.assertEqual(result["choch"], "BULLISH")
        self.assertFalse(result["trade_authorized"])

    def test_invalid_direction_returns_wait(self):
        result = detect_choch(
            self.make_candles(11, 9, 10), "NEUTRAL"
        )
        self.assertEqual(result["status"], "WAIT")

    def test_no_break_returns_wait(self):
        result = detect_choch(
            self.make_candles(11, 9, 10), "BULLISH"
        )
        self.assertEqual(result["status"], "WAIT")


if __name__ == "__main__":
    unittest.main()
