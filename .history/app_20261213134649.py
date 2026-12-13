
import streamlit as st
from PIL import Image

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice
)

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. LOAD CUSTOM CSS
# ==========================================

def load_css():
    try:
        with open("assets/style.css", "r", encoding="utf-8") as file:
            css = file.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    except FileNotFoundError:
        st.warning("Design file not found: assets/style.css")


load_css()


# ==========================================
# 3. APPLICATION CONFIGURATION
# ==========================================

MODULES = [
    "Dashboard",
    "Message Analysis",
    "Screenshot Analysis",
    "Link Analysis",
    "Job Scam Analysis",
    "Voice Scam Analysis"
]

MODULE_DETAILS = {
    "Message Analysis": {
        "icon": "💬",
        "description": "Analyse SMS, WhatsApp messages and suspicious text.",
        "color": "green"
    },
    "Screenshot Analysis": {
        "icon": "🖼️",
        "description": "Inspect screenshots, alerts and digital conversations.",
        "color": "red"
    },
    "Link Analysis": {
        "icon": "🔗",
        "description": "Examine suspicious URLs for phishing indicators.",
        "color": "green"
    },
    "Job Scam Analysis": {
        "icon": "💼",
        "description": "Review job offers, recruiter messages and payment requests.",
        "color": "red"
    },
    "Voice Scam Analysis": {
        "icon": "🎙️",
        "description": "Analyse audio recordings and suspicious spoken content.",
        "color": "green"
    }
}


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">🛡️</div>
        <div class="sidebar-name">
            Jeev<span>Shield</span> <b>AI</b>
        </div>
        <div class="sidebar-caption">
            DIGITAL SAFETY ASSISTANT
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-section-label">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    if "selected_module" not in st.session_state:
        st.session_state.selected_module = "Dashboard"

    module = st.radio(
        "Navigation",
        MODULES,
        key="selected_module",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-section-label">PREFERENCES</div>',
        unsafe_allow_html=True
    )

    language = st.selectbox(
        "Choose your language",
        ["English", "Tamil"],
        key="language_selection"
    )

    st.markdown("---")

    st.markdown("""
    <div class="sidebar-safety">
        <div class="safety-icon">🛡️</div>
        <div class="safety-title">Stay Alert. Stay Safe.</div>
        <div class="safety-description">
            Think before you click, share or pay.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-footer">JeevShield AI · Version 1.0</div>',
        unsafe_allow_html=True
    )


# ==========================================
# 5. REUSABLE RESULT DISPLAY
# ==========================================

def show_analysis_result(result, heading):
    st.markdown(
        f"""
        <div class="result-heading">
            <span class="result-heading-icon">🛡️</span>
            <span>{heading}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="analysis-result">',
        unsafe_allow_html=True
    )

    st.markdown(result)

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "AI-generated assessment. Verify important information independently."
    )


def show_error(error, message):
    st.error(message)
    with st.expander("Technical details"):
        st.exception(error)


# ==========================================
# 6. DASHBOARD
# ==========================================

if module == "Dashboard":

    st.markdown("""
    <div class="hero-section">
        <div class="hero-content">
            <div class="hero-eyebrow">
                🛡️ YOUR DIGITAL SAFETY COMPANION
            </div>

            <div class="hero-title">
                Jeev<span>Shield</span> AI
            </div>

            <div class="hero-subtitle">
                Multimodal AI-Powered Scam Detection
                & Digital Safety Assistant
            </div>

            <p class="hero-description">
                Detect suspicious messages, inspect links,
                examine screenshots, review job offers
                and analyse voice recordings.
            </p>

            <div class="hero-tags">
                <span>⚡ Powered by Gemini AI</span>
                <span>🔴 Threat Awareness</span>
                <span>🟢 Digital Protection</span>
            </div>
        </div>

        <div class="hero-shield">🛡️</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Your Security Workspace</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Choose an analysis module to examine suspicious digital activity.'
        '</div>',
        unsafe_allow_html=True
    )

    # Module cards
    columns = st.columns(5, gap="medium")

    for column, (name, details) in zip(
        columns,
        MODULE_DETAILS.items()
    ):

        with column:

            card_color = details["color"]

            st.markdown(
                f"""
                <div class="module-card {card_color}">
                    <div class="module-icon">
                        {details["icon"]}
                    </div>

                    <div class="module-title">
                        {name}
                    </div>

                    <div class="module-description">
                        {details["description"]}
                    </div>

                    <div class="module-card-label">
                        OPEN FROM SIDEBAR →
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown(
        '<div class="section-heading">How JeevShield AI Helps</div>',
        unsafe_allow_html=True
    )

    info1, info2, info3 = st.columns(3)

    with info1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon red-icon">⚠️</div>
            <h3>Identify Warning Signs</h3>
            <p>
                Recognise suspicious requests, unusual urgency,
                misleading offers and possible phishing indicators.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with info2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon green-icon">🔍</div>
            <h3>Understand the Evidence</h3>
            <p>
                Review the reasons behind an AI assessment
                instead of relying only on a risk label.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with info3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon green-icon">🛡️</div>
            <h3>Make Safer Decisions</h3>
            <p>
                Receive practical recommendations to help
                protect your accounts and personal information.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Digital Safety Essentials</div>',
        unsafe_allow_html=True
    )

    tip1, tip2 = st.columns(2)

    with tip1:
        st.markdown("""
        <div class="safety-tip-card">
            <h3>🔴 Never share sensitive information</h3>
            <p>
                Never share your OTP, ATM PIN, passwords
                or banking credentials with callers or strangers.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tip2:
        st.markdown("""
        <div class="safety-tip-card safe">
            <h3>🟢 Verify before taking action</h3>
            <p>
                Independently verify websites, recruiters,
                payment requests and unexpected messages.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# 7. MESSAGE ANALYSIS
# ==========================================

elif module == "Message Analysis":

    st.markdown(
        '<div class="page-eyebrow">TEXT INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.title("💬 Message Analysis")

    st.write(
        "Analyse suspicious SMS, WhatsApp messages "
        "or other digital communications."
    )

    message = st.text_area(
        "Enter your message",
        placeholder=(
            "Paste a suspicious SMS, WhatsApp message "
            "or other communication here..."
        ),
        height=190,
        key="message_input"
    )

    st.caption(
        "Do not enter real OTPs, passwords or private banking information."
    )

    if st.button(
        "🔍 Analyse Message",
        type="primary",
        use_container_width=True
    ):

        if not message.strip():
            st.warning("Please enter a message first.")

        else:

            with st.spinner(
                "JeevShield AI is analysing your message..."
            ):

                try:
                    result = analyze_message(message)

                    st.success("Message analysis completed!")

                    show_analysis_result(
                        result,
                        "Message Scam Analysis Report"
                    )

                except Exception as error:
                    show_error(
                        error,
                        "Unable to analyse the message."
                    )


# ==========================================
# 8. SCREENSHOT ANALYSIS
# ==========================================

elif module == "Screenshot Analysis":

    st.markdown(
        '<div class="page-eyebrow">IMAGE INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.title("🖼️ Screenshot Analysis")

    st.write(
        "Upload screenshots of suspicious SMS, WhatsApp "
        "conversations, payment alerts or job offers."
    )

    uploaded_file = st.file_uploader(
        "Upload your screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        key="screenshot_upload"
    )

    if uploaded_file is not None:

        try:
            image = Image.open(uploaded_file).convert("RGB")

            st.image(
                image,
                caption="Uploaded Screenshot",
                use_container_width=True
            )

            if st.button(
                "🔍 Analyse Screenshot",
                type="primary",
                use_container_width=True
            ):

                with st.spinner(
                    "JeevShield AI is analysing the screenshot..."
                ):

                    try:
                        result = analyze_screenshot(image)

                        st.success(
                            "Screenshot analysis completed!"
                        )

                        show_analysis_result(
                            result,
                            "Screenshot Scam Analysis Report"
                        )

                    except Exception as error:
                        show_error(
                            error,
                            "Unable to analyse the screenshot."
                        )

        except Exception as error:
            show_error(
                error,
                "Unable to open the uploaded image."
            )


# ==========================================
# 9. LINK ANALYSIS
# ==========================================

elif module == "Link Analysis":

    st.markdown(
        '<div class="page-eyebrow">URL INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.title("🔗 Link Analysis")

    st.write(
        "Examine suspicious website URLs for possible "
        "phishing and scam indicators."
    )

    url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com",
        key="link_input"
    )

    st.warning(
        "JeevShield AI analyses the URL string only. "
        "It does not open the website or independently "
        "verify its current safety."
    )

    if st.button(
        "🔍 Analyse Link",
        type="primary",
        use_container_width=True
    ):

        if not url.strip():
            st.warning("Please enter a URL first.")

        else:

            with st.spinner(
                "JeevShield AI is analysing the URL..."
            ):

                try:
                    result = analyze_link(url)

                    st.success("Link analysis completed!")

                    show_analysis_result(
                        result,
                        "URL Scam Analysis Report"
                    )

                except Exception as error:
                    show_error(
                        error,
                        "Unable to analyse the URL."
                    )


# ==========================================
# 10. JOB SCAM ANALYSIS
# ==========================================

elif module == "Job Scam Analysis":

    st.markdown(
        '<div class="page-eyebrow">RECRUITMENT INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.title("💼 Job Scam Analysis")

    st.write(
        "Examine suspicious job offers, recruitment messages, "
        "registration fees and interview communications."
    )

    job_message = st.text_area(
        "Enter job offer or recruitment message",
        placeholder=(
            "Paste the job advertisement, recruiter message "
            "or interview communication here..."
        ),
        height=210,
        key="job_input"
    )

    st.info(
        "The analysis examines recruitment-related warning signs. "
        "It does not independently verify company identities "
        "or job vacancies."
    )

    if st.button(
        "🔍 Analyse Job Offer",
        type="primary",
        use_container_width=True
    ):

        if not job_message.strip():

            st.warning(
                "Please enter a job offer or recruitment message."
            )

        else:

            with st.spinner(
                "JeevShield AI is analysing the job offer..."
            ):

                try:
                    result = analyze_job_offer(job_message)

                    st.success(
                        "Job scam analysis completed!"
                    )

                    show_analysis_result(
                        result,
                        "Job Scam Analysis Report"
                    )

                except Exception as error:
                    show_error(
                        error,
                        "Unable to analyse the job offer."
                    )


# ==========================================
# 11. VOICE SCAM ANALYSIS
# ==========================================

elif module == "Voice Scam Analysis":

    st.markdown(
        '<div class="page-eyebrow">AUDIO INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.title("🎙️ Voice Scam Analysis")

    st.write(
        "Upload suspicious voice recordings or phone-call "
        "audio to identify possible scam indicators."
    )

    st.info(
        "Audio analysis examines spoken content. "
        "It cannot independently verify a caller's identity "
        "or prove that a voice is AI-generated."
    )

    uploaded_audio = st.file_uploader(
        "Upload audio recording",
        type=[
            "mp3",
            "wav",
            "aac",
            "ogg",
            "flac",
            "m4a"
        ],
        key="voice_upload"
    )

    if uploaded_audio is not None:

        st.audio(uploaded_audio)

        if st.button(
            "🔍 Analyse Voice Recording",
            type="primary",
            use_container_width=True
        ):

            with st.spinner(
                "JeevShield AI is analysing the audio..."
            ):

                try:
                    result = analyze_voice(
                        audio_bytes=uploaded_audio.getvalue(),
                        mime_type=uploaded_audio.type
                    )

                    st.success(
                        "Voice analysis completed!"
                    )

                    show_analysis_result(
                        result,
                        "Voice Scam Analysis Report"
                    )

                except Exception as error:
                    show_error(
                        error,
                        "Unable to analyse the audio recording."
                    )


# ==========================================
# 12. FOOTER
# ==========================================

st.markdown("""
<div class="app-footer">
    <div class="footer-brand">
        🛡️ Jeev<span>Shield</span> AI
    </div>

    <div class="footer-description">
        Multimodal AI-Powered Scam Detection & Digital Safety Assistant
    </div>

    <div class="footer-note">
        AI-generated results may contain errors.
        Always independently verify important information.
    </div>
</div>
""", unsafe_allow_html=True)
