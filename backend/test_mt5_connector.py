import unittest
from types import SimpleNamespace

from mt5_connector import MT5Connector


class FakeMT5:

    def __init__(self):
        self.initialized = False

    def initialize(self):
        self.initialized = True
        return True

    def shutdown(self):
        self.initialized = False

    def last_error(self):
        return (1, "Mock error")

    def account_info(self):
        return SimpleNamespace(
            balance=10000.0,
            equity=10100.0,
            currency="USD",
            server="Demo-Server",
            trade_allowed=True,
        )

    def symbol_select(self, symbol, enabled):
        return symbol == "XAUUSD" and enabled

    def symbol_info(self, symbol):
        return SimpleNamespace(
            trade_tick_size=0.01,
            trade_tick_value_loss=1.0,
            volume_min=0.01,
            volume_max=100.0,
            volume_step=0.01,
            digits=2,
        )

    def symbol_info_tick(self, symbol):
        return SimpleNamespace(bid=2300.0, ask=2300.2)

    def positions_get(self, symbol=None):
        return ()


class TestMT5Connector(unittest.TestCase):

    def setUp(self):
        self.fake = FakeMT5()
        self.connector = MT5Connector(self.fake)

    def test_connect_success(self):
        result = self.connector.connect()
        self.assertEqual(result["status"], "CONNECTED")
        self.assertFalse(result["trade_authorized"])

    def test_disconnect(self):
        self.connector.connect()
        result = self.connector.disconnect()
        self.assertEqual(result["status"], "DISCONNECTED")
        self.assertFalse(self.connector.connected)

    def test_account_info(self):
        self.connector.connect()
        result = self.connector.get_account_info()
        self.assertEqual(result["balance"], 10000.0)
        self.assertEqual(result["currency"], "USD")

    def test_symbol_info(self):
        self.connector.connect()
        result = self.connector.get_symbol_info()
        self.assertEqual(result["symbol"], "XAUUSD")
        self.assertEqual(result["tick_size"], 0.01)
        self.assertEqual(result["volume_step"], 0.01)

    def test_open_positions(self):
        self.connector.connect()
        result = self.connector.get_open_positions()
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["count"], 0)
        self.assertFalse(result["trade_authorized"])

    def test_reject_when_disconnected(self):
        result = self.connector.get_account_info()
        self.assertEqual(result["status"], "DISCONNECTED")


if __name__ == "__main__":
    unittest.main()
