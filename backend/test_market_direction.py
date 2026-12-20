import unittest

from market_direction import (
    validate_candles,
    find_swing_points,
    determine_market_structure,
)


class TestMarketDirection(unittest.TestCase):

    def setUp(self):
        self.candles = [
            {"open": 9, "high": 10, "low": 8, "close": 9},
            {"open": 10, "high": 12, "low": 9, "close": 11},
            {"open": 9, "high": 11, "low": 7, "close": 9},
            {"open": 12, "high": 13, "low": 8, "close": 12},
            {"open": 8, "high": 10, "low": 6, "close": 8},
            {"open": 10, "high": 11, "low": 7, "close": 10},
            {"open": 7, "high": 9, "low": 5, "close": 7},
        ]

    def test_valid_candles(self):
        self.assertTrue(validate_candles(self.candles))

    def test_invalid_candles(self):
        self.assertFalse(validate_candles([]))

    def test_find_swing_points(self):
        result = find_swing_points(
            self.candles,
            left=1,
            right=1,
        )

        self.assertEqual(
            [point["index"] for point in result["swing_highs"]],
            [1, 3, 5],
        )

        self.assertEqual(
            [point["index"] for point in result["swing_lows"]],
            [2, 4],
        )

    def test_insufficient_structure_returns_wait(self):
        result = determine_market_structure(self.candles)

        self.assertEqual(result["status"], "WAIT")
        self.assertEqual(result["direction"], "NEUTRAL")
        self.assertFalse(result.get("trade_authorized", False))


if __name__ == "__main__":
    unittest.main()
