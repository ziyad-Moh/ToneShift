import streamlit as st

from api_client import ToneShiftClient

from ui_components import (
    translate,
    apply_custom_style,
    initialize_ui_state,
    render_header,
    render_sidebar,
    render_conversation,
    render_confirmation_controls,
    render_email_preview,
    render_validation,
    render_version_history,
    render_conversation_information
)

from interaction_controller import (
    initialize_interaction_state,
    handle_user_message,
    handle_confirmation,
    handle_generation,
    reset_conversation,
    synchronize_backend_state,
    GENERATABLE_STATUSES
)


st.set_page_config(
    page_title="ToneShift | AI Email Assistant",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_ui_state()

initialize_interaction_state()

apply_custom_style()


# Connect to the local backend.

try:

    client = ToneShiftClient()

    backend_health = client.health()

    backend_online = (
        backend_health.get("status") == "ready"
    )

except Exception:

    client = None

    backend_health = {"status": "offline"}

    backend_online = False


# Sidebar and conversation reset.

new_conversation = render_sidebar(
    backend_health,
    interactive=backend_online
)

if new_conversation:

    try:

        reset_conversation(client)

        st.rerun()

    except Exception as error:

        st.session_state.interaction_error = str(error)


# Main application header.

render_header()

st.caption(
    translate("live_application")
)

st.caption(
    translate("research_notice")
)

if not backend_online:

    st.error(
        translate("connection_error")
    )

if st.session_state.interaction_error:

    st.error(
        st.session_state.interaction_error
    )


# Recover frontend state if synchronization failed.

if st.session_state.state_sync_required:

    if st.button(
        translate("refresh_state"),
        key="refresh_backend_state",
        disabled=not backend_online
    ):

        try:

            synchronize_backend_state(client)

            st.session_state.interaction_error = ""

            st.rerun()

        except Exception as error:

            st.session_state.interaction_error = str(error)


# Main two-column workspace.

conversation_column, email_column = st.columns(
    [1.15, 1],
    gap="large"
)


# Conversation workspace.

with conversation_column:

    render_conversation()

    can_interact = (
        backend_online
        and not st.session_state.state_sync_required
    )

    confirmation = render_confirmation_controls(
        interactive=can_interact
    )

    if confirmation is not None:

        try:

            with st.spinner(
                translate("processing")
            ):

                handle_confirmation(
                    client,
                    confirmation
                )

            st.rerun()

        except Exception as error:

            st.session_state.interaction_error = str(error)

            st.rerun()

    if st.session_state.pending_confirmation:

        st.info(
            translate("pending_confirmation_notice")
        )

    input_disabled = (
        not can_interact
        or st.session_state.pending_confirmation
        or st.session_state.conversation_status
        == "new_task_requested"
    )

    user_message = st.chat_input(
        translate("input_placeholder"),
        max_chars=5000,
        disabled=input_disabled
    )

    if user_message:

        try:

            with st.spinner(
                translate("processing")
            ):

                handle_user_message(
                    client,
                    user_message
                )

            st.rerun()

        except Exception as error:

            st.session_state.interaction_error = str(error)

            st.rerun()

    if (
        st.session_state.conversation_status
        in GENERATABLE_STATUSES
        and not st.session_state.pending_confirmation
        and not st.session_state.missing_information
    ):

        if st.button(
            translate("generate_email"),
            key="generate_email_button",
            type="primary",
            disabled=not can_interact
        ):

            try:

                with st.spinner(
                    translate("processing")
                ):

                    handle_generation(client)

                st.rerun()

            except Exception as error:

                st.session_state.interaction_error = str(error)

                st.rerun()

    render_conversation_information()


# Email workspace.

with email_column:

    preview_tab, validation_tab, history_tab = st.tabs([
        translate("email_preview"),
        translate("validation"),
        translate("version_history")
    ])

    with preview_tab:

        if (
            st.session_state.conversation_status
            == "email_requires_review"
        ):

            st.warning(
                translate("draft_requires_review")
            )

        render_email_preview()

    with validation_tab:

        render_validation()

    with history_tab:

        render_version_history()


# Research and safety notice.

st.divider()

st.caption(
    "ToneShift | Qwen3-4B | QLoRA | LangGraph | Streamlit"
)

st.caption(
    translate("human_review")
)