from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from risk_guard import evaluate_risk

app = FastAPI(
    title="ARIA Gold Guardian",
    version="0.7.0"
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
        "trading_enabled": False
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
