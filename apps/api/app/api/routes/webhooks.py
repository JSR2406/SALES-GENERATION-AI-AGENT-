"""Inbound provider integration disabled until signed and tenant-bound."""

from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.post("/email")
async def handle_email_webhook():
    # Do not read, classify, log or persist untrusted inbound messages.
    raise HTTPException(status_code=503, detail="Inbound webhook disabled")
