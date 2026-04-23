from __future__ import annotations

import os
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from contracts.events import EventType
from services.common import require_internal_api_key

app = FastAPI(title="session-service", version="0.2.0")


class SessionCreateRequest(BaseModel):
    campaign_id: str = Field(min_length=1, max_length=64)


class SessionEventRequest(BaseModel):
    event_type: EventType
    payload: dict[str, Any] = Field(default_factory=dict)


class SessionEventResponse(BaseModel):
    seq: int = Field(ge=1)
    event_type: str
    payload: dict[str, Any]
    timestamp: datetime


class SessionResponse(BaseModel):
    session_id: UUID
    campaign_id: str
    status: str
    created_at: datetime
    events: list[SessionEventResponse] = Field(default_factory=list)


_SESSION_STORE: dict[UUID, SessionResponse] = {}


def _load_positive_int_env(var_name: str, default_value: int) -> int:
    raw_value = os.getenv(var_name)
    if raw_value is None:
        return default_value
    try:
        parsed_value = int(raw_value)
    except ValueError:
        return default_value
    return parsed_value if parsed_value > 0 else default_value


_MAX_SESSION_STORE_ENTRIES = _load_positive_int_env("SESSION_STORE_MAX_ENTRIES", 10000)


def _store_session(session: SessionResponse) -> None:
    if len(_SESSION_STORE) >= _MAX_SESSION_STORE_ENTRIES:
        oldest_session_id = next(iter(_SESSION_STORE))
        _SESSION_STORE.pop(oldest_session_id)
    _SESSION_STORE[session.session_id] = session


def _get_session_or_404(session_id: UUID) -> SessionResponse:
    session = _SESSION_STORE.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="session_not_found")
    return session


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "session", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "session",
        "domain": "session-lifecycle",
        "sprint": "1",
    }


@app.post("/v1/sessions", response_model=SessionResponse)
def create_session(
    request: SessionCreateRequest,
    _: None = Depends(require_internal_api_key),
) -> SessionResponse:
    session_id = uuid4()
    session = SessionResponse(
        session_id=session_id,
        campaign_id=request.campaign_id,
        status="INITIATED",
        created_at=datetime.now(UTC),
    )
    _store_session(session)
    return session


@app.get("/v1/sessions/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: UUID,
    _: None = Depends(require_internal_api_key),
) -> SessionResponse:
    return _get_session_or_404(session_id)


@app.post(
    "/v1/sessions/{session_id}/events",
    response_model=SessionEventResponse,
)
def add_session_event(
    session_id: UUID,
    request: SessionEventRequest,
    campaign_id: str = Query(min_length=1),
    _: None = Depends(require_internal_api_key),
) -> SessionEventResponse:
    session = _get_session_or_404(session_id)
    if session.campaign_id != campaign_id:
        raise HTTPException(status_code=403, detail="session_campaign_mismatch")

    event = SessionEventResponse(
        seq=len(session.events) + 1,
        event_type=request.event_type.value,
        payload=request.payload,
        timestamp=datetime.now(UTC),
    )
    session.events.append(event)

    if request.event_type is EventType.SESSION_ENDED:
        session.status = "COMPLETED"

    return event


@app.get(
    "/v1/sessions/{session_id}/events",
    response_model=list[SessionEventResponse],
)
def list_session_events(
    session_id: UUID,
    campaign_id: str = Query(min_length=1),
    _: None = Depends(require_internal_api_key),
) -> list[SessionEventResponse]:
    session = _get_session_or_404(session_id)
    if session.campaign_id != campaign_id:
        raise HTTPException(status_code=403, detail="session_campaign_mismatch")
    return session.events
