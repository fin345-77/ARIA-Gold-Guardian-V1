import asyncio
import httpx

from main import app


def call_api(method, path, payload=None):
    async def request():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test"
        ) as client:
            return await client.request(
                method,
                path,
                json=payload
            )

    return asyncio.run(request())


def test_health_check():
    response = call_api("GET", "/")

    assert response.status_code == 200
    assert response.json()["status"] == "Backend connected"
    assert response.json()["trading_enabled"] is False


def test_market_direction_success():
    candles = [
        {"open": 10, "high": 11, "low": 9, "close": 10},
        {"open": 10, "high": 12, "low": 9, "close": 11},
        {"open": 9, "high": 11, "low": 7, "close": 9},
        {"open": 12, "high": 13, "low": 8, "close": 12},
        {"open": 8, "high": 10, "low": 6, "close": 8},
        {"open": 10, "high": 11, "low": 7, "close": 10},
        {"open": 7, "high": 9, "low": 5, "close": 7}
    ]

    response = call_api(
        "POST",
        "/v1/market/direction",
        {
            "timeframe": "M15",
            "previous_direction": "BULLISH",
            "candles": candles
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["timeframe"] == "M15"
    assert "market_structure" in result
    assert "bos" in result
    assert "choch" in result
    assert result["trade_authorized"] is False


def test_invalid_timeframe():
    response = call_api(
        "POST",
        "/v1/market/direction",
        {
            "timeframe": "M1",
            "previous_direction": "BULLISH",
            "candles": []
        }
    )

    assert response.status_code == 400


def test_invalid_candles():
    response = call_api(
        "POST",
        "/v1/market/direction",
        {
            "timeframe": "M15",
            "previous_direction": "BULLISH",
            "candles": []
        }
    )

    assert response.status_code == 400


def test_smc_analyze_success():
    candles = [
        {"open": 10, "high": 12, "low": 9, "close": 11},
        {"open": 11, "high": 13, "low": 10, "close": 12},
        {"open": 12, "high": 14, "low": 11, "close": 13},
        {"open": 13, "high": 15, "low": 12, "close": 14},
        {"open": 14, "high": 16, "low": 13, "close": 15},
        {"open": 15, "high": 17, "low": 14, "close": 16},
    ]

    response = call_api(
        "POST",
        "/v1/smc/analyze",
        {
            "timeframe": "M15",
            "previous_direction": "BULLISH",
            "candles": candles,
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "confluence" in result
    assert "liquidity" in result
    assert "fvgs" in result
    assert "order_blocks" in result
    assert result["trade_authorized"] is False
    assert result["confluence"]["trade_authorized"] is False


def test_smc_analyze_invalid_timeframe():
    response = call_api(
        "POST",
        "/v1/smc/analyze",
        {"timeframe": "M1", "candles": []}
    )

    assert response.status_code == 400


def test_smc_analyze_invalid_ohlc():
    candles = [
        {"open": 10, "high": 9, "low": 8, "close": 9},
        {"open": 10, "high": 12, "low": 9, "close": 11},
        {"open": 11, "high": 13, "low": 10, "close": 12},
        {"open": 12, "high": 14, "low": 11, "close": 13},
        {"open": 13, "high": 15, "low": 12, "close": 14},
    ]

    response = call_api(
        "POST",
        "/v1/smc/analyze",
        {"timeframe": "M15", "candles": candles}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid OHLC candle data"


def test_trade_validate_valid_buy():
    response = call_api(
        "POST",
        "/v1/trade/validate",
        {
            "side": "BUY",
            "entry_price": 2300,
            "stop_loss": 2290,
            "take_profit": 2315,
        }
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "APPROVED_FOR_USER_REVIEW"
    assert result["calculated_rr"] == 1.5
    assert result["trade_authorized"] is False


def test_trade_validate_valid_sell():
    response = call_api(
        "POST",
        "/v1/trade/validate",
        {
            "side": "SELL",
            "entry_price": 2300,
            "stop_loss": 2310,
            "take_profit": 2285,
        }
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "APPROVED_FOR_USER_REVIEW"
    assert result["trade_authorized"] is False


def test_trade_validate_wrong_stop_loss():
    response = call_api(
        "POST",
        "/v1/trade/validate",
        {
            "side": "BUY",
            "entry_price": 2300,
            "stop_loss": 2310,
            "take_profit": 2320,
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "REJECTED"
    assert response.json()["trade_authorized"] is False


def test_trade_validate_low_risk_reward():
    response = call_api(
        "POST",
        "/v1/trade/validate",
        {
            "side": "BUY",
            "entry_price": 2300,
            "stop_loss": 2290,
            "take_profit": 2310,
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "REJECTED"


def test_lot_calculate_success():
    response = call_api(
        "POST",
        "/v1/lot/calculate",
        {
            "account_balance": 10000,
            "entry_price": 2300,
            "stop_loss": 2290,
            "tick_size": 0.01,
            "tick_value": 1,
            "volume_step": 0.01,
            "min_volume": 0.01,
            "max_volume": 100,
        }
    )

    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "CALCULATED_FOR_USER_REVIEW"
    assert result["volume"] == 0.05
    assert result["risk_percent"] <= 0.5
    assert result["trade_authorized"] is False


def test_lot_calculate_invalid_broker_data():
    response = call_api(
        "POST",
        "/v1/lot/calculate",
        {
            "account_balance": 10000,
            "entry_price": 2300,
            "stop_loss": 2290,
            "tick_size": 0,
            "tick_value": 1,
            "volume_step": 0.01,
            "min_volume": 0.01,
            "max_volume": 100,
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "REJECTED"
    assert response.json()["trade_authorized"] is False
