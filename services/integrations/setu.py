import os
import time
import httpx
import json
from dotenv import load_dotenv
from contracts.events import PanVerificationCompletePayload

load_dotenv()

SETU_CLIENT_ID = os.getenv("SETU_CLIENT_ID")
SETU_CLIENT_SECRET = os.getenv("SETU_CLIENT_SECRET")
SETU_PRODUCT_ID = os.getenv("SETU_PRODUCT_ID")
SETU_BASE_URL = "https://dg-sandbox.setu.co/api/verify/pan"

class SetuClientError(Exception):
    pass

async def verify_pan(pan: str) -> PanVerificationCompletePayload:
    """
    Verifies a PAN using the Setu Sandbox API and returns the internal data schema.
    """
    if not all([SETU_CLIENT_ID, SETU_CLIENT_SECRET]):
        raise ValueError("Setu credentials not found in environment.")

    headers = {
        "x-client-id": SETU_CLIENT_ID,
        "x-client-secret": SETU_CLIENT_SECRET,
        "x-product-instance-id": SETU_PRODUCT_ID or "",
        "Content-Type": "application/json"
    }

    payload = {
        "pan": pan,
        "consent": "Y",
        "reason": "Verifying customer PAN for RBI loan processing compliance"
    }

    start_time = time.time()
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                SETU_BASE_URL,
                headers=headers,
                json=payload,
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
            print(f"RAW SETU RESPONSE: {json.dumps(data, indent=2)}")
        except httpx.HTTPError as e:
            # Let's attach the response body if it's available for debugging
            error_body = getattr(e, "response", None)
            err_txt = error_body.text if error_body else str(e)
            raise SetuClientError(f"Setu API call failed: {err_txt}")

    end_time = time.time()
    response_time_ms = int((end_time - start_time) * 1000)

    is_valid = False
    
    # Parse actual Setu Sandbox response format
    if "verification" in data:
        status = data.get("verification", "").lower()
        if status == "success":
            is_valid = True
            
    # As requested in the implementation plan, we simulate the name match score to 1.0 for valid sandbox PANs.
    name_match_score = 1.0 if is_valid else 0.0

    return PanVerificationCompletePayload(
        pan_number=pan,
        is_valid=is_valid,
        name_match_score=name_match_score,
        provider_response_time_ms=response_time_ms
    )
