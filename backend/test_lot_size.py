import unittest

from lot_size import calculate_lot_size


class TestLotSize(unittest.TestCase):

    def test_calculate_correct_lot(self):
        result = calculate_lot_size(
            10000, 2300, 2290,
            0.01, 1, 0.01, 0.01, 100
        )
        self.assertEqual(result["status"], "CALCULATED_FOR_USER_REVIEW")
        self.assertEqual(result["volume"], 0.05)
        self.assertLessEqual(result["risk_percent"], 0.5)
        self.assertFalse(result["trade_authorized"])

    def test_volume_rounds_down(self):
        result = calculate_lot_size(
            10000, 2300, 2290,
            0.01, 3, 0.01, 0.01, 100
        )
        self.assertEqual(result["volume"], 0.01)
        self.assertLessEqual(result["risk_percent"], 0.5)

    def test_reject_below_minimum_volume(self):
        result = calculate_lot_size(
            10000, 2300, 2290,
            0.01, 10, 0.01, 0.01, 100
        )
        self.assertEqual(result["status"], "REJECTED")

    def test_maximum_volume_cap(self):
        result = calculate_lot_size(
            10000, 2300, 2290,
            0.01, 1, 0.01, 0.01, 0.03
        )
        self.assertEqual(result["volume"], 0.03)
        self.assertLessEqual(result["risk_percent"], 0.5)

    def test_reject_invalid_tick_size(self):
        result = calculate_lot_size(
            10000, 2300, 2290,
            0, 1, 0.01, 0.01, 100
        )
        self.assertEqual(result["status"], "REJECTED")

    def test_reject_zero_stop_distance(self):
        result = calculate_lot_size(
            10000, 2300, 2300,
            0.01, 1, 0.01, 0.01, 100
        )
        self.assertEqual(result["status"], "REJECTED")


if __name__ == "__main__":
    unittest.main()
