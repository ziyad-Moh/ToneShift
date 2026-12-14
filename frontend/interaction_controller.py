import streamlit as st

from ui_components import translate


PENDING_STATUSES = {
    "awaiting_user_confirmation",
    "awaiting_revision_confirmation"
}

GENERATABLE_STATUSES = {
    "ready_to_generate",
    "revision_requested",
    "revision_confirmed"
}


def append_message(role, content):

    if content:

        st.session_state.messages.append({
            "role": role,
            "content": str(content)
        })


def initialize_interaction_state():

    defaults = {
        "interaction_error": "",
        "state_sync_required": False
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def synchronize_backend_state(client):

    session_id = st.session_state.conversation_id

    if not session_id:

        return

    state = client.state(session_id)

    st.session_state.conversation_status = (
        state.get("status", "unknown")
    )

    st.session_state.latest_email = (
        state.get("latest_email", "")
    )

    st.session_state.email_versions = (
        state.get("email_versions", [])
    )

    st.session_state.confirmed_facts = (
        state.get("confirmed_facts", {})
    )

    st.session_state.missing_information = (
        state.get("missing_information", [])
    )

    st.session_state.clarification_count = (
        state.get("clarification_count", 0)
    )

    st.session_state.revision_count = (
        state.get("revision_count", 0)
    )

    st.session_state.validation = (
        state.get("validation", {})
    )

    st.session_state.validation_feedback = (
        state.get("validation_feedback", "")
    )

    st.session_state.pending_confirmation = (
        st.session_state.conversation_status
        in PENDING_STATUSES
    )

    st.session_state.requires_human_review = True

    st.session_state.state_sync_required = False


def apply_backend_response(client, result):

    if result.get("session_id"):

        st.session_state.conversation_id = (
            result["session_id"]
        )

    status = result.get("status", "unknown")

    st.session_state.conversation_status = status

    st.session_state.execution_time = (
        result.get("execution_time", 0)
    )

    st.session_state.pending_confirmation = (
        status in PENDING_STATUSES
    )

    st.session_state.pending_answers = (
        result.get("pending_answers", {})
    )

    st.session_state.proposed_source = (
        result.get("proposed_source", "")
    )

    if result.get("generated_email"):

        st.session_state.latest_email = (
            result["generated_email"]
        )

    append_message(
        "assistant",
        result.get("response", "")
    )

    if status == "new_task_requested":

        append_message(
            "assistant",
            translate("start_new_task")
        )

    st.session_state.requires_human_review = True

    try:

        synchronize_backend_state(client)

    except Exception:

        st.session_state.state_sync_required = True

        st.session_state.interaction_error = (
            translate("state_refresh_failed")
        )


def handle_user_message(client, message):

    message = str(message).strip()

    if not message:

        raise ValueError(
            translate("empty_message")
        )

    if len(message) > 5000:

        raise ValueError(
            translate("input_too_long")
        )

    if st.session_state.pending_confirmation:

        raise RuntimeError(
            translate("pending_confirmation_notice")
        )

    if st.session_state.state_sync_required:

        raise RuntimeError(
            translate("state_refresh_failed")
        )

    st.session_state.interaction_error = ""

    if not st.session_state.conversation_id:

        result = client.start(message)

    else:

        result = client.message(
            st.session_state.conversation_id,
            message
        )

    append_message("user", message)

    apply_backend_response(client, result)

    return result


def handle_confirmation(client, approved):

    if type(approved) is not bool:

        raise ValueError(
            "Confirmation must be Boolean."
        )

    if not st.session_state.pending_confirmation:

        raise RuntimeError(
            "No confirmation is pending."
        )

    if st.session_state.state_sync_required:

        raise RuntimeError(
            translate("state_refresh_failed")
        )

    st.session_state.interaction_error = ""

    result = client.confirm(
        st.session_state.conversation_id,
        approved
    )

    append_message(
        "user",
        translate(
            "confirmation_accepted"
            if approved
            else "confirmation_rejected"
        )
    )

    apply_backend_response(client, result)

    return result


def handle_generation(client):

    if (
        st.session_state.conversation_status
        not in GENERATABLE_STATUSES
    ):

        raise RuntimeError(
            "Email generation is not currently available."
        )

    if (
        st.session_state.pending_confirmation
        or st.session_state.missing_information
        or st.session_state.state_sync_required
    ):

        raise RuntimeError(
            "Required information or confirmation is missing."
        )

    st.session_state.interaction_error = ""

    result = client.generate(
        st.session_state.conversation_id
    )

    apply_backend_response(client, result)

    return result


def reset_conversation(client):

    session_id = st.session_state.conversation_id

    if session_id:

        try:

            client.close(session_id)

        except RuntimeError as error:

            if "not found" not in str(error).lower():

                raise

    defaults = {
        "conversation_id": "",
        "conversation_status": "initialized",
        "messages": [],
        "latest_email": "",
        "email_versions": [],
        "confirmed_facts": {},
        "missing_information": [],
        "pending_answers": {},
        "proposed_source": "",
        "pending_confirmation": False,
        "clarification_count": 0,
        "revision_count": 0,
        "execution_time": 0.0,
        "validation": {
            "tone_valid": None,
            "meaning_valid": None,
            "language_valid": None,
            "structure_valid": None
        },
        "validation_feedback": "",
        "interaction_error": "",
        "state_sync_required": False,
        "requires_human_review": True
    }

    for key, value in defaults.items():

        st.session_state[key] = value