import unittest

from market_direction import detect_bos


class TestBOS(unittest.TestCase):

    def make_candles(self, final_high, final_low, final_close):
        return [
            {"open": 10, "high": 11, "low": 9, "close": 10},
            {"open": 10, "high": 12, "low": 9, "close": 11},
            {"open": 10, "high": 14, "low": 7, "close": 10},
            {"open": 10, "high": 12, "low": 9, "close": 11},
            {"open": 10, "high": 11, "low": 8, "close": 9},
            {"open": 10, "high": final_high, "low": final_low,
             "close": final_close},
        ]

    def test_bullish_bos(self):
        candles = self.make_candles(16, 10, 15)
        result = detect_bos(candles)
        self.assertEqual(result["bos"], "BULLISH")
        self.assertFalse(result["trade_authorized"])

    def test_bearish_bos(self):
        candles = self.make_candles(10, 5, 6)
        result = detect_bos(candles)
        self.assertEqual(result["bos"], "BEARISH")
        self.assertFalse(result["trade_authorized"])

    def test_wick_only_is_not_bos(self):
        candles = self.make_candles(15, 10, 12)
        result = detect_bos(candles)
        self.assertIsNone(result["bos"])

    def test_invalid_data_returns_wait(self):
        result = detect_bos([])
        self.assertEqual(result["status"], "WAIT")
        self.assertFalse(result["trade_authorized"])


if __name__ == "__main__":
    unittest.main()
