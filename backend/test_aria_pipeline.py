import unittest

from human_approval import HumanApproval
from execution_safety import ExecutionSafety


class TestARIAPipeline(unittest.TestCase):

    def setUp(self):
        self.approval = HumanApproval()
        self.safety = ExecutionSafety()

        self.signal = {
            "side": "BUY",
            "entry_price": 2300,
            "stop_loss": 2290,
            "take_profit": 2315,
        }

    def test_complete_approval_pipeline(self):
        created = self.approval.create_request(
            self.signal, 10000, 50, 0, 0
        )

        self.assertEqual(created["status"], "PENDING")

        request_id = created["request_id"]

        pending = self.approval.get_request(request_id)

        blocked = self.safety.check(
            pending, 10000, 50, 0, 0
        )
        self.assertEqual(blocked["status"], "REJECTED")

        approved = self.approval.approve(request_id)
        self.assertEqual(approved["status"], "APPROVED")

        approved_request = self.approval.get_request(request_id)

        ready = self.safety.check(
            approved_request, 10000, 50, 0, 0
        )

        self.assertEqual(
            ready["status"], "READY_FOR_EXECUTION_REVIEW"
        )
        self.assertFalse(ready["trade_authorized"])
        self.assertFalse(ready["order_sent"])

    def test_rejected_request_cannot_execute(self):
        created = self.approval.create_request(
            self.signal, 10000, 50, 0, 0
        )

        request_id = created["request_id"]
        self.approval.reject(request_id)

        rejected_request = self.approval.get_request(request_id)

        result = self.safety.check(
            rejected_request, 10000, 50, 0, 0
        )

        self.assertEqual(result["status"], "REJECTED")
        self.assertFalse(result["trade_authorized"])


if __name__ == "__main__":
    unittest.main()
