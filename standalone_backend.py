
"""
ToneShift Standalone FastAPI Backend.

The backend imports the recovered runtime directly.
It does not depend on the original notebook kernel.

Structural mode disables inference until the model
has been explicitly loaded.
"""

import os
import json
import secrets
import threading

from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException
from fastapi.encoders import jsonable_encoder

from pydantic import BaseModel, Field, StrictBool

import toneshift_runtime as runtime


ROOT = Path(__file__).resolve().parent

CONFIG = json.loads(
    (ROOT / "standalone_config.json").read_text(
        encoding="utf-8"
    )
)

API_TOKEN = os.environ.get(
    "TONESHIFT_API_TOKEN",
    ""
)

STRUCTURAL_MODE = (
    os.environ.get(
        "TONESHIFT_STRUCTURAL_MODE",
        "0"
    ) == "1"
)

ADAPTER_PATH = os.environ.get(
    "TONESHIFT_ADAPTER_PATH",
    str(ROOT / "adapter")
)

INFERENCE_LOCK = threading.RLock()

PENDING_STATUSES = {
    "awaiting_user_confirmation",
    "awaiting_revision_confirmation"
}

GENERATABLE_STATUSES = {
    "ready_to_generate",
    "ready_for_revision",
    "revision_confirmed"
}


@asynccontextmanager
async def lifespan(app):

    if not API_TOKEN:

        raise RuntimeError(
            "TONESHIFT_API_TOKEN must be configured."
        )

    if not STRUCTURAL_MODE:

        runtime.initialize_model(
            ADAPTER_PATH
        )

    yield


app = FastAPI(
    title="ToneShift Standalone API",
    version=CONFIG["application_version"],
    lifespan=lifespan
)


class StartRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=5000
    )


class MessageRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=200
    )

    message: str = Field(
        min_length=1,
        max_length=5000
    )


class ConfirmRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=200
    )

    approved: StrictBool


class SessionRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=200
    )


def authenticate(token):

    if (
        not token
        or not secrets.compare_digest(
            token,
            API_TOKEN
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid API token."
        )


def require_model():

    health = runtime.runtime_health()

    if not health["model_loaded"]:

        raise HTTPException(
            status_code=503,
            detail=(
                "Model inference is unavailable. "
                "Initialize the trained model first."
            )
        )


def require_session(session_id):

    try:

        state = runtime.conversation_memory.get_state(
            session_id
        )

    except (KeyError, ValueError):

        state = None

    if state is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation session not found."
        )

    return state


def read_state_value(state, name, default=None):

    if isinstance(state, dict):

        return state.get(name, default)

    return getattr(
        state,
        name,
        default
    )


def safe_result(result):

    return jsonable_encoder(result)


@app.get("/health")
def health():

    result = runtime.runtime_health()

    return {
        **result,
        "application": "ToneShift",
        "backend": "standalone",
        "structural_mode": STRUCTURAL_MODE,
        "inference_available": (
            result["model_loaded"]
        ),
        "production_ready": False
    }


@app.post("/conversation/start")
def start(
    request: StartRequest,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    if not request.message.strip():

        raise HTTPException(
            status_code=422,
            detail="Message cannot be empty."
        )

    require_model()

    with INFERENCE_LOCK:

        return safe_result(
            runtime.start_conversation(
                request.message.strip()
            )
        )


@app.post("/conversation/message")
def message(
    request: MessageRequest,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    if not request.message.strip():

        raise HTTPException(
            status_code=422,
            detail="Message cannot be empty."
        )

    require_model()

    with INFERENCE_LOCK:

        state = require_session(
            request.session_id
        )

        if read_state_value(
            state,
            "status"
        ) in PENDING_STATUSES:

            raise HTTPException(
                status_code=409,
                detail=(
                    "Explicit confirmation is required "
                    "before another message."
                )
            )

        return safe_result(
            runtime.send_conversation_message(
                request.session_id,
                request.message.strip()
            )
        )


@app.post("/conversation/confirm")
def confirm(
    request: ConfirmRequest,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    require_model()

    with INFERENCE_LOCK:

        state = require_session(
            request.session_id
        )

        if read_state_value(
            state,
            "status"
        ) not in PENDING_STATUSES:

            raise HTTPException(
                status_code=409,
                detail="No pending confirmation."
            )

        return safe_result(
            runtime.confirm_conversation_action(
                request.session_id,
                request.approved
            )
        )


@app.post("/conversation/generate")
def generate(
    request: SessionRequest,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    require_model()

    with INFERENCE_LOCK:

        state = require_session(
            request.session_id
        )

        status = read_state_value(
            state,
            "status"
        )

        missing = read_state_value(
            state,
            "missing_information",
            []
        )

        if (
            status not in GENERATABLE_STATUSES
            or missing
        ):

            raise HTTPException(
                status_code=409,
                detail=(
                    "Conversation is not ready "
                    "for email generation."
                )
            )

        return safe_result(
            runtime.invoke_conversation(
                action="generate",
                session_id=request.session_id
            )
        )


@app.post("/conversation/close")
def close(
    request: SessionRequest,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    with INFERENCE_LOCK:

        require_session(
            request.session_id
        )

        return safe_result(
            runtime.end_conversation(
                request.session_id
            )
        )


@app.get("/conversation/state/{session_id}")
def conversation_state(
    session_id: str,
    x_api_token: str = Header(default="")
):

    authenticate(x_api_token)

    with INFERENCE_LOCK:

        state = require_session(
            session_id
        )

        return safe_result({
            "session_id": session_id,
            "language": read_state_value(
                state,
                "language",
                ""
            ),
            "status": read_state_value(
                state,
                "status",
                ""
            ),
            "latest_email": read_state_value(
                state,
                "latest_email",
                ""
            ),
            "confirmed_facts": read_state_value(
                state,
                "confirmed_facts",
                {}
            ),
            "missing_information": read_state_value(
                state,
                "missing_information",
                []
            ),
            "email_versions": read_state_value(
                state,
                "email_versions",
                []
            ),
            "clarification_count": read_state_value(
                state,
                "clarification_count",
                0
            ),
            "revision_count": read_state_value(
                state,
                "revision_count",
                0
            ),
            "validation": {
                "tone_valid": read_state_value(
                    state,
                    "tone_valid",
                    False
                ),
                "meaning_valid": read_state_value(
                    state,
                    "meaning_valid",
                    False
                ),
                "language_valid": read_state_value(
                    state,
                    "language_valid",
                    False
                ),
                "structure_valid": read_state_value(
                    state,
                    "structure_valid",
                    False
                )
            },
            "validation_feedback": read_state_value(
                state,
                "validation_feedback",
                ""
            ),
            "requires_human_review": read_state_value(
                state,
                "requires_human_review",
                True
            )
        })
