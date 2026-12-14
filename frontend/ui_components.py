import json
import html
import re
from pathlib import Path

import streamlit as st


BASE_DIRECTORY = Path(__file__).resolve().parent

TRANSLATIONS = json.loads(
    (BASE_DIRECTORY / "translations.json").read_text(
        encoding="utf-8"
    )
)


def translate(key):

    language = st.session_state.get(
        "interface_language",
        "English"
    )

    return TRANSLATIONS.get(
        language,
        TRANSLATIONS["English"]
    ).get(key, key)


def detect_text_direction(text):

    arabic_count = len(
        re.findall(r"[\u0621-\u064A]", str(text))
    )

    english_count = len(
        re.findall(r"[A-Za-z]", str(text))
    )

    return "rtl" if arabic_count > english_count else "ltr"


def apply_custom_style():

    css = (
        BASE_DIRECTORY / "assets" / "style.html"
    ).read_text(encoding="utf-8")

    st.markdown(
        css,
        unsafe_allow_html=True
    )


def initialize_ui_state():

    defaults = {
        "interface_language": "English",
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
        "requires_human_review": True
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def render_header():

    subtitle = html.escape(
        translate("subtitle")
    )

    direction = (
        "rtl"
        if st.session_state.interface_language == "Arabic"
        else "ltr"
    )

    st.markdown(
        f"""
        <div class="toneshift-header">
            <div class="toneshift-title">ToneShift</div>
            <div class="toneshift-subtitle"
                 dir="{direction}">
                {subtitle}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_safe_text(text):

    direction = detect_text_direction(text)

    alignment = (
        "right" if direction == "rtl" else "left"
    )

    escaped_text = html.escape(str(text))

    st.markdown(
        f"""
        <div dir="{direction}"
             style="text-align:{alignment};
                    white-space:pre-wrap;
                    overflow-wrap:anywhere;
                    line-height:1.8;">
            {escaped_text}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_sidebar(backend_health, interactive=False):

    with st.sidebar:

        st.markdown("## ToneShift")

        st.caption("AI Research Prototype")

        st.selectbox(
            translate("interface_language"),
            ["English", "Arabic"],
            key="interface_language"
        )

        new_conversation = st.button(
            translate("new_conversation"),
            key="new_conversation_button",
            use_container_width=True,
            disabled=not interactive
        )

        st.divider()

        if backend_health.get("status") == "ready":

            st.success(
                translate("backend_online")
            )

        else:

            st.error(
                translate("backend_offline")
            )

        st.markdown(
            "### " + translate("system_information")
        )

        st.caption(translate("model"))

        st.write("Qwen3-4B + QLoRA")

        st.caption(translate("workflow"))

        st.write("LangGraph V10 / Multi-Turn V3")

        st.divider()

        st.metric(
            translate("clarifications"),
            st.session_state.clarification_count
        )

        st.metric(
            translate("revisions"),
            st.session_state.revision_count
        )

        st.metric(
            translate("versions"),
            len(st.session_state.email_versions)
        )

        st.divider()

        with st.expander(translate("examples")):

            render_safe_text(
                translate("example_ar")
            )

            st.divider()

            render_safe_text(
                translate("example_en")
            )

        with st.expander(translate("about")):

            st.write(
                "ToneShift transforms informal Arabic "
                "and English messages into professional "
                "workplace email drafts."
            )

            st.caption(
                translate("research_notice")
            )

        return new_conversation


def render_conversation():

    st.subheader(
        translate("conversation")
    )

    if not st.session_state.messages:

        with st.chat_message("assistant"):

            render_safe_text(
                translate("welcome")
            )

    for message in st.session_state.messages:

        role = message.get(
            "role",
            "assistant"
        )

        if role not in {"user", "assistant"}:

            role = "assistant"

        with st.chat_message(role):

            render_safe_text(
                message.get("content", "")
            )


def render_confirmation_controls(interactive=False):

    if not st.session_state.pending_confirmation:

        return None

    st.warning(
        translate("confirmation_required")
    )

    if st.session_state.pending_answers:

        for field, value in (
            st.session_state.pending_answers.items()
        ):

            render_safe_text(
                f"{field}: {value}"
            )

    if st.session_state.proposed_source:

        render_safe_text(
            st.session_state.proposed_source
        )

    confirm_column, reject_column = st.columns(2)

    with confirm_column:

        approved = st.button(
            translate("confirm"),
            key="approve_confirmation",
            type="primary",
            use_container_width=True,
            disabled=not interactive
        )

    with reject_column:

        rejected = st.button(
            translate("reject"),
            key="reject_confirmation",
            use_container_width=True,
            disabled=not interactive
        )

    if approved:

        return True

    if rejected:

        return False

    return None


def render_email_preview():

    st.subheader(
        translate("email_preview")
    )

    email = st.session_state.latest_email

    if not email:

        st.info(
            translate("empty_email")
        )

        return

    direction = detect_text_direction(email)

    alignment = (
        "right" if direction == "rtl" else "left"
    )

    safe_email = html.escape(email)

    st.markdown(
        f"""
        <div class="email-preview"
             dir="{direction}"
             style="text-align:{alignment};">
            {safe_email}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.warning(
        translate("human_review")
    )

    st.download_button(
        label=translate("download"),
        data=email.encode("utf-8"),
        file_name="ToneShift_Email_Draft.txt",
        mime="text/plain",
        use_container_width=True
    )


def render_validation():

    st.subheader(
        translate("validation")
    )

    labels = {
        "tone_valid": "tone",
        "meaning_valid": "meaning",
        "language_valid": "language",
        "structure_valid": "structure"
    }

    for field, label in labels.items():

        value = st.session_state.validation.get(field)

        if value is True:

            status_class = "status-pass"

            status_label = translate("passed")

        elif value is False:

            status_class = "status-review"

            status_label = translate("review")

        else:

            status_class = "status-pending"

            status_label = translate("pending")

        st.markdown(
            f"""
            <div class="validation-row">
                <span>
                    {html.escape(translate(label))}
                </span>
                <span class="{status_class}">
                    {html.escape(status_label)}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

    if st.session_state.validation_feedback:

        with st.expander(
            translate("review")
        ):

            render_safe_text(
                st.session_state.validation_feedback
            )


def render_version_history():

    st.subheader(
        translate("version_history")
    )

    versions = st.session_state.email_versions

    if not versions:

        st.caption(
            translate("no_versions")
        )

        return

    for index, version in reversed(
        list(enumerate(versions, start=1))
    ):

        with st.expander(
            f"Version {index}",
            expanded=False
        ):

            email = ""

            for key in [
                "email",
                "generated_email",
                "email_text",
                "content",
                "text"
            ]:

                if isinstance(version.get(key), str):

                    email = version[key]

                    break

            if email:

                render_safe_text(email)

                st.download_button(
                    translate("download"),
                    data=email.encode("utf-8"),
                    file_name=(
                        f"ToneShift_Version_{index}.txt"
                    ),
                    mime="text/plain",
                    key=f"download_version_{index}"
                )

            timestamp = version.get("timestamp")

            if timestamp:

                st.caption(str(timestamp))


def render_conversation_information():

    with st.expander(
        translate("confirmed_facts")
    ):

        if st.session_state.confirmed_facts:

            for field, value in (
                st.session_state.confirmed_facts.items()
            ):

                render_safe_text(
                    f"{field}: {value}"
                )

        else:

            st.caption(translate("pending"))

    if st.session_state.missing_information:

        with st.expander(
            translate("missing_information")
        ):

            for field in (
                st.session_state.missing_information
            ):

                st.write(
                    "- " + str(field)
                )

    if st.session_state.execution_time:

        st.caption(
            translate("execution_time")
            + f": {st.session_state.execution_time:.2f}s"
        )