import os
import secrets

from fastapi import Header, HTTPException


def require_approval_token(
    x_approval_token: str = Header(default="")
):
    expected = os.getenv("ARIA_APPROVAL_TOKEN")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Approval token is not configured"
        )

    if not secrets.compare_digest(x_approval_token, expected):
        raise HTTPException(
            status_code=401,
            detail="Invalid approval token"
        )

    return True
