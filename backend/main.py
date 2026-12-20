from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from risk_guard import evaluate_risk
from lot_size import calculate_lot_size
from trade_validation import validate_trade
from smc.fvg import detect_fvg, detect_ifvg, detect_bpr
from smc.liquidity import detect_liquidity
from smc.order_block import detect_order_blocks, detect_ob_mitigations
from smc.confluence import evaluate_confluence
from market_direction import (
    ENGINE_VERSION,
    VALID_TIMEFRAMES,
    validate_candles,
    determine_market_structure,
    detect_bos,
    detect_choch,
)

app = FastAPI(
    title="ARIA Gold Guardian",
    version="0.8.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {
        "system": "ARIA Gold Guardian",
        "status": "Backend connected",
        "trading_enabled": False,
        "market_engine": ENGINE_VERSION
    }


@app.post("/v1/risk/evaluate")
def risk_evaluate(data: dict):
    return evaluate_risk(
        account_balance=data.get("account_balance"),
        planned_risk_amount=data.get("planned_risk_amount"),
        daily_loss_pct=data.get("daily_loss_pct"),
        open_positions=data.get("open_positions"),
        entry_batch_positions=data.get("entry_batch_positions"),
        stop_loss=data.get("stop_loss")
    )


@app.post("/v1/market/direction")
def market_direction(data: dict):
    timeframe = data.get("timeframe")
    candles = data.get("candles")
    previous_direction = data.get("previous_direction")

    if timeframe not in VALID_TIMEFRAMES:
        raise HTTPException(
            status_code=400,
            detail={
                "reason": "Invalid timeframe",
                "valid_timeframes": VALID_TIMEFRAMES
            }
        )

    if not validate_candles(candles):
        raise HTTPException(
            status_code=400,
            detail="Invalid OHLC candle data"
        )

    structure = determine_market_structure(candles)
    bos = detect_bos(candles)

    choch = detect_choch(
        candles,
        previous_direction
    )

    return {
        "system": "ARIA Gold Guardian",
        "engine_version": ENGINE_VERSION,
        "timeframe": timeframe,
        "market_structure": structure,
        "bos": bos,
        "choch": choch,
        "trade_authorized": False
    }


@app.post("/v1/smc/analyze")
def smc_analyze(data: dict):
    timeframe = data.get("timeframe")
    candles = data.get("candles")
    previous_direction = data.get("previous_direction")

    if timeframe not in VALID_TIMEFRAMES:
        raise HTTPException(
            status_code=400,
            detail="Invalid timeframe"
        )

    if not validate_candles(candles):
        raise HTTPException(
            status_code=400,
            detail="Invalid OHLC candle data"
        )

    try:
        market_structure = determine_market_structure(candles)
        bos = detect_bos(candles)
        choch = detect_choch(candles, previous_direction)

        liquidity = detect_liquidity(candles)

        fvgs = detect_fvg(candles)
        ifvgs = detect_ifvg(candles, fvgs)
        bprs = detect_bpr(fvgs)

        detected_blocks = detect_order_blocks(candles)
        mitigated_blocks = detect_ob_mitigations(
            candles,
            detected_blocks
        )

        active_blocks = [
            block for block in mitigated_blocks
            if not block["mitigated"]
        ]

        confluence = evaluate_confluence(
            market_structure,
            bos,
            choch,
            liquidity,
            active_blocks,
            fvgs,
            ifvgs,
            bprs,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    return {
        "system": "ARIA Gold Guardian",
        "timeframe": timeframe,
        "market_structure": market_structure,
        "bos": bos,
        "choch": choch,
        "liquidity": liquidity,
        "fvgs": fvgs,
        "ifvgs": ifvgs,
        "bprs": bprs,
        "order_blocks": mitigated_blocks,
        "active_order_blocks": active_blocks,
        "confluence": confluence,
        "trade_authorized": False,
    }

@app.post("/v1/trade/validate")
def trade_validate(data: dict):
    return validate_trade(
        side=data.get("side"),
        entry_price=data.get("entry_price"),
        stop_loss=data.get("stop_loss"),
        take_profit=data.get("take_profit"),
    )

@app.post("/v1/lot/calculate")
def lot_calculate(data: dict):
    return calculate_lot_size(
        account_balance=data.get("account_balance"),
        entry_price=data.get("entry_price"),
        stop_loss=data.get("stop_loss"),
        tick_size=data.get("tick_size"),
        tick_value=data.get("tick_value"),
        volume_step=data.get("volume_step"),
        min_volume=data.get("min_volume"),
        max_volume=data.get("max_volume"),
    )


# Human Approval and Execution Safety API
from fastapi import Depends
from human_approval import HumanApproval
from execution_safety import ExecutionSafety
from approval_auth import require_approval_token

approval_manager = HumanApproval()
execution_safety = ExecutionSafety()


@app.post("/v1/approval/requests")
def create_approval_request(
    data: dict,
    authenticated: bool = Depends(require_approval_token),
):
    return approval_manager.create_request(
        trade_signal=data.get("trade_signal"),
        account_balance=data.get("account_balance"),
        planned_risk_amount=data.get("planned_risk_amount"),
        daily_loss_pct=data.get("daily_loss_pct"),
        open_positions=data.get("open_positions"),
    )


@app.get("/v1/approval/requests/{request_id}")
def get_approval_request(
    request_id: str,
    authenticated: bool = Depends(require_approval_token),
):
    result = approval_manager.get_request(request_id)

    if result.get("status") == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Request not found")

    return result


@app.post("/v1/approval/requests/{request_id}/approve")
def approve_trade_request(
    request_id: str,
    authenticated: bool = Depends(require_approval_token),
):
    result = approval_manager.approve(request_id)

    if result.get("status") == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Request not found")

    return result


@app.post("/v1/approval/requests/{request_id}/reject")
def reject_trade_request(
    request_id: str,
    authenticated: bool = Depends(require_approval_token),
):
    result = approval_manager.reject(request_id)

    if result.get("status") == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Request not found")

    return result


@app.post("/v1/execution/check")
def execution_check(
    data: dict,
    authenticated: bool = Depends(require_approval_token),
):
    request_id = data.get("request_id")
    approval_request = approval_manager.get_request(request_id)

    if approval_request.get("status") == "NOT_FOUND":
        raise HTTPException(status_code=404, detail="Request not found")

    return execution_safety.check(
        approval_request=approval_request,
        account_balance=data.get("account_balance"),
        planned_risk_amount=data.get("planned_risk_amount"),
        daily_loss_pct=data.get("daily_loss_pct"),
        open_positions=data.get("open_positions"),
    )
