import asyncio
import os

import httpx
import pytest

from main import app


def call_api(method, path, payload=None, headers=None):
    async def request():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            return await client.request(
                method,
                path,
                json=payload,
                headers=headers,
            )

    return asyncio.run(request())


def test_approval_api_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("ARIA_APPROVAL_TOKEN", "test-secret-token")

    response = call_api(
        "POST",
        "/v1/approval/requests",
        {},
    )

    assert response.status_code == 401


def test_approval_api_rejects_wrong_token(monkeypatch):
    monkeypatch.setenv("ARIA_APPROVAL_TOKEN", "test-secret-token")

    response = call_api(
        "POST",
        "/v1/approval/requests",
        {},
        headers={"X-Approval-Token": "wrong-token"},
    )

    assert response.status_code == 401


def test_approval_api_rejects_when_secret_missing(monkeypatch):
    monkeypatch.delenv("ARIA_APPROVAL_TOKEN", raising=False)

    response = call_api(
        "POST",
        "/v1/approval/requests",
        {},
    )

    assert response.status_code == 503


def test_approval_api_accepts_token(monkeypatch):
    monkeypatch.setenv("ARIA_APPROVAL_TOKEN", "test-secret-token")

    response = call_api(
        "POST",
        "/v1/approval/requests",
        {
            "trade_signal": {
                "side": "BUY",
                "entry_price": 2300,
                "stop_loss": 2290,
                "take_profit": 2315,
            },
            "account_balance": 10000,
            "planned_risk_amount": 50,
            "daily_loss_pct": 0,
            "open_positions": 0,
        },
        headers={"X-Approval-Token": "test-secret-token"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PENDING"
    assert response.json()["trade_authorized"] is False


def create_test_request(monkeypatch):
    monkeypatch.setenv("ARIA_APPROVAL_TOKEN", "test-secret-token")

    return call_api(
        "POST",
        "/v1/approval/requests",
        {
            "trade_signal": {
                "side": "BUY",
                "entry_price": 2300,
                "stop_loss": 2290,
                "take_profit": 2315,
            },
            "account_balance": 10000,
            "planned_risk_amount": 50,
            "daily_loss_pct": 0,
            "open_positions": 0,
        },
        headers={"X-Approval-Token": "test-secret-token"},
    )


def test_approval_workflow_approve(monkeypatch):
    response = create_test_request(monkeypatch)
    request_id = response.json()["request_id"]

    result = call_api(
        "POST",
        f"/v1/approval/requests/{request_id}/approve",
        headers={"X-Approval-Token": "test-secret-token"},
    )

    assert result.status_code == 200
    assert result.json()["status"] == "APPROVED"
    assert result.json()["trade_authorized"] is False


def test_approval_workflow_reject(monkeypatch):
    response = create_test_request(monkeypatch)
    request_id = response.json()["request_id"]

    result = call_api(
        "POST",
        f"/v1/approval/requests/{request_id}/reject",
        headers={"X-Approval-Token": "test-secret-token"},
    )

    assert result.status_code == 200
    assert result.json()["status"] == "REJECTED"
    assert result.json()["trade_authorized"] is False


def test_approval_cannot_be_processed_twice(monkeypatch):
    response = create_test_request(monkeypatch)
    request_id = response.json()["request_id"]
    headers = {"X-Approval-Token": "test-secret-token"}

    first = call_api(
        "POST",
        f"/v1/approval/requests/{request_id}/approve",
        headers=headers,
    )

    second = call_api(
        "POST",
        f"/v1/approval/requests/{request_id}/approve",
        headers=headers,
    )

    assert first.json()["status"] == "APPROVED"
    assert second.json()["status"] == "ALREADY_PROCESSED"
    assert second.json()["trade_authorized"] is False


def test_execution_check_blocks_pending_request(monkeypatch):
    response = create_test_request(monkeypatch)
    request_id = response.json()["request_id"]

    result = call_api(
        "POST",
        "/v1/execution/check",
        {
            "request_id": request_id,
            "account_balance": 10000,
            "planned_risk_amount": 50,
            "daily_loss_pct": 0,
            "open_positions": 0,
        },
        headers={"X-Approval-Token": "test-secret-token"},
    )

    assert result.status_code == 200
    assert result.json()["status"] == "REJECTED"
    assert result.json()["trade_authorized"] is False


def test_execution_check_after_approval(monkeypatch):
    response = create_test_request(monkeypatch)
    request_id = response.json()["request_id"]
    headers = {"X-Approval-Token": "test-secret-token"}

    approved = call_api(
        "POST",
        f"/v1/approval/requests/{request_id}/approve",
        headers=headers,
    )
    assert approved.json()["status"] == "APPROVED"

    result = call_api(
        "POST",
        "/v1/execution/check",
        {
            "request_id": request_id,
            "account_balance": 10000,
            "planned_risk_amount": 50,
            "daily_loss_pct": 0,
            "open_positions": 0,
        },
        headers=headers,
    )

    assert result.status_code == 200
    assert result.json()["status"] == "READY_FOR_EXECUTION_REVIEW"
    assert result.json()["trade_authorized"] is False
    assert result.json()["order_sent"] is False
