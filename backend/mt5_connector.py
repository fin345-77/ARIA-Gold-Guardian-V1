class MT5Connector:

    def __init__(self, terminal=None):
        self.mt5 = terminal
        self.connected = False

    def connect(self):
        if self.mt5 is None:
            try:
                import MetaTrader5 as mt5
                self.mt5 = mt5
            except ImportError:
                return {
                    "status": "DISCONNECTED",
                    "reason": "MetaTrader5 package is unavailable",
                }

        try:
            if not self.mt5.initialize():
                return {
                    "status": "DISCONNECTED",
                    "reason": str(self.mt5.last_error()),
                }

            self.connected = True

            return {
                "status": "CONNECTED",
                "trade_authorized": False,
            }

        except Exception as exc:
            return {
                "status": "ERROR",
                "reason": str(exc),
            }

    def disconnect(self):
        if self.connected:
            self.mt5.shutdown()
            self.connected = False

        return {"status": "DISCONNECTED"}

    def get_account_info(self):
        if not self.connected:
            return {"status": "DISCONNECTED"}

        account = self.mt5.account_info()

        if account is None:
            return {
                "status": "ERROR",
                "reason": str(self.mt5.last_error()),
            }

        return {
            "status": "SUCCESS",
            "balance": account.balance,
            "equity": account.equity,
            "currency": account.currency,
            "server": account.server,
            "trade_allowed": account.trade_allowed,
        }

    def get_symbol_info(self, symbol="XAUUSD"):
        if not self.connected:
            return {"status": "DISCONNECTED"}

        if not self.mt5.symbol_select(symbol, True):
            return {
                "status": "ERROR",
                "reason": str(self.mt5.last_error()),
            }

        info = self.mt5.symbol_info(symbol)
        tick = self.mt5.symbol_info_tick(symbol)

        if info is None or tick is None:
            return {
                "status": "ERROR",
                "reason": str(self.mt5.last_error()),
            }

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "bid": tick.bid,
            "ask": tick.ask,
            "tick_size": info.trade_tick_size,
            "tick_value": info.trade_tick_value_loss,
            "volume_min": info.volume_min,
            "volume_max": info.volume_max,
            "volume_step": info.volume_step,
            "digits": info.digits,
        }

    def get_open_positions(self, symbol=None):
        if not self.connected:
            return {"status": "DISCONNECTED"}

        positions = self.mt5.positions_get(symbol=symbol)

        if positions is None:
            return {
                "status": "ERROR",
                "reason": str(self.mt5.last_error()),
            }

        return {
            "status": "SUCCESS",
            "count": len(positions),
            "positions": [
                {
                    "symbol": p.symbol,
                    "volume": p.volume,
                    "price_open": p.price_open,
                    "sl": p.sl,
                    "tp": p.tp,
                    "profit": p.profit,
                }
                for p in positions
            ],
            "trade_authorized": False,
        }
