import streamlit as st
from pathlib import Path
from datetime import datetime

from PIL import Image

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
)


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
CSS_FILE = ASSETS_DIR / "style.css"
BOT_IMAGE = ASSETS_DIR / "jeevshield_bot.jpeg"


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


def go_to(page):
    st.session_state.current_page = page


def save_analysis(module_name, result):
    st.session_state.analysis_history.insert(
        0,
        {
            "module": module_name,
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "result": result,
        },
    )

    st.session_state.analysis_history = (
        st.session_state.analysis_history[:20]
    )


# ---------------------------------------------------------
# LOAD CSS
# ---------------------------------------------------------

if CSS_FILE.exists():
    st.markdown(
        f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )
else:
    st.warning("The CSS file was not found. Check assets/style.css.")


# ---------------------------------------------------------
# COMMON UI FUNCTIONS
# ---------------------------------------------------------

def section_heading(eyebrow, heading, description=""):
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="section-eyebrow">{eyebrow}</div>
            <div class="section-title">{heading}</div>
            <div class="section-description">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def display_result(result):
    st.markdown(
        '<div class="result-heading">ANALYSIS REPORT</div>',
        unsafe_allow_html=True,
    )

    if isinstance(result, dict):
        for key, value in result.items():
            formatted_key = str(key).replace("_", " ").title()

            st.markdown(
                f"""
                <div class="result-card">
                    <div class="result-label">{formatted_key}</div>
                    <div class="result-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    elif isinstance(result, list):
        for item in result:
            st.markdown(f"- {item}")

    else:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-value">{result}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def run_analysis(module_name, analysis_function, *args, **kwargs):
    try:
        with st.spinner("JeevShield AI is analysing your input..."):
            result = analysis_function(*args, **kwargs)

        save_analysis(module_name, result)

        st.success("Analysis completed.")
        display_result(result)

    except Exception as error:
        st.error("The analysis could not be completed.")
        st.warning(
            "Please check your internet connection, Gemini API "
            "configuration and input, then try again."
        )
        with st.expander("Technical details"):
            st.code(str(error))


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">JS</div>
            <div>
                <div class="sidebar-name">JeevShield AI</div>
                <div class="sidebar-caption">
                    SCAM DETECTION & DIGITAL SAFETY
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-menu-title">MAIN MENU</div>',
        unsafe_allow_html=True,
    )

    pages = [
        "Dashboard",
        "Message Analysis",
        "Screenshot Analysis",
        "Link Analysis",
        "Job Scam Analysis",
        "Voice Analysis",
        "Analysis History",
        "Safety Tips",
        "About",
    ]

    selected_page = st.radio(
        "Navigation",
        pages,
        key="current_page",
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="sidebar-safety">
            <div class="safety-dot"></div>
            <div class="safety-title">AI SAFETY ASSISTANT</div>
            <div class="safety-description">
                Stay alert. Think before you click.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sidebar-footer">Powered by Gemini AI</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------

if selected_page == "Dashboard":

    left, right = st.columns([7, 3], vertical_alignment="center")

    with left:
        st.markdown(
            """
            <div class="hero-panel">
                <div class="hero-eyebrow">
                    <span class="hero-status-dot"></span>
                    YOUR DIGITAL SAFETY COMPANION
                </div>

                <div class="hero-title">
                    JeevShield <span>AI</span>
                </div>

                <div class="hero-subtitle">
                    Multimodal Scam Detection & Digital Safety Assistant
                </div>

                <div class="hero-description">
                    Examine suspicious messages, screenshots, website
                    links, recruitment offers and voice recordings
                    with AI assistance.
                </div>

                <div class="hero-tags">
                    <span>AI Powered</span>
                    <span>Digital Protection</span>
                    <span>Scam Awareness</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        if BOT_IMAGE.exists():
            bot = Image.open(BOT_IMAGE)
            st.image(bot, use_container_width=True)
        else:
            st.markdown(
                '<div class="bot-placeholder">🤖</div>',
                unsafe_allow_html=True,
            )

    st.markdown("<div class='space-large'></div>", unsafe_allow_html=True)

    section_heading(
        "PROTECTION TOOLS",
        "Choose an analysis module",
        "Select a module to examine suspicious digital content.",
    )

    module_data = [
        (
            "01",
            "Message Analysis",
            "Check suspicious SMS, emails and WhatsApp messages.",
            "message",
            "Message Analysis",
        ),
        (
            "02",
            "Screenshot Analysis",
            "Examine screenshots for possible scam indicators.",
            "image",
            "Screenshot Analysis",
        ),
        (
            "03",
            "Link Analysis",
            "Inspect suspicious URLs and identify warning signs.",
            "link",
            "Link Analysis",
        ),
        (
            "04",
            "Job Scam Analysis",
            "Review recruitment messages and job offers.",
            "job",
            "Job Scam Analysis",
        ),
        (
            "05",
            "Voice Analysis",
            "Examine uploaded voice recordings for suspicious content.",
            "voice",
            "Voice Analysis",
        ),
    ]

    cards = st.columns(3)

    for index, item in enumerate(module_data):
        number, title, description, icon, page = item

        with cards[index % 3]:
            st.markdown(
                f"""
                <div class="module-card">
                    <div class="module-top">
                        <span class="module-icon">{icon.upper()}</span>
                        <span class="module-number">{number}</span>
                    </div>
                    <div class="module-title">{title}</div>
                    <div class="module-description">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.button(
                "Open module →",
                key=f"open_{number}",
                use_container_width=True,
                on_click=go_to,
                args=(page,),
            )

    st.markdown("<div class='space-large'></div>", unsafe_allow_html=True)

    section_heading(
        "ACTIVITY",
        "Recent analysis",
        "Your latest analyses in this session.",
    )

    if st.session_state.analysis_history:
        for entry in st.session_state.analysis_history[:5]:
            st.markdown(
                f"""
                <div class="history-item">
                    <div>
                        <div class="history-module">{entry["module"]}</div>
                        <div class="history-time">{entry["time"]}</div>
                    </div>
                    <div class="history-status">Completed</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No analysis has been performed in this session yet.")

    st.markdown(
        """
        <div class="disclaimer">
            JeevShield AI provides AI-assisted safety analysis.
            Results are not proof that content is genuine or fraudulent.
            Always verify important information through official sources.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# MESSAGE ANALYSIS
# ---------------------------------------------------------

elif selected_page == "Message Analysis":

    section_heading(
        "MODULE 01",
        "Message Analysis",
        "Check suspicious messages, SMS, emails and chat messages.",
    )

    message_text = st.text_area(
        "Paste your message",
        placeholder="Paste the suspicious message here...",
        height=220,
    )

    st.caption("Do not include passwords, OTPs, bank PINs or other secrets.")

    if st.button("Analyse Message", use_container_width=True):
        if message_text.strip():
            run_analysis(
                "Message Analysis",
                analyze_message,
                message_text,
            )
        else:
            st.warning("Please enter a message before analysing.")


# ---------------------------------------------------------
# SCREENSHOT ANALYSIS
# ---------------------------------------------------------

elif selected_page == "Screenshot Analysis":

    section_heading(
        "MODULE 02",
        "Screenshot Analysis",
        "Upload a screenshot containing a suspicious message or offer.",
    )

    uploaded_image = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
    )

    if uploaded_image:
        image = Image.open(uploaded_image).convert("RGB")
        st.image(image, caption="Uploaded screenshot", use_container_width=True)

        if st.button("Analyse Screenshot", use_container_width=True):
            run_analysis(
                "Screenshot Analysis",
                analyze_screenshot,
                image,
            )
    else:
        st.info("Upload an image to begin screenshot analysis.")


# ---------------------------------------------------------
# LINK ANALYSIS
# ---------------------------------------------------------

elif selected_page == "Link Analysis":

    section_heading(
        "MODULE 03",
        "Link Analysis",
        "Examine a suspicious URL for possible warning signs.",
    )

    url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com",
    )

    st.warning(
        "This analysis examines the URL text. "
        "It does not open the website or guarantee that a website is safe."
    )

    if st.button("Analyse Link", use_container_width=True):
        if url.strip():
            run_analysis(
                "Link Analysis",
                analyze_link,
                url.strip(),
            )
        else:
            st.warning("Please enter a URL.")


# ---------------------------------------------------------
# JOB SCAM ANALYSIS
# ---------------------------------------------------------

elif selected_page == "Job Scam Analysis":

    section_heading(
        "MODULE 04",
        "Job Scam Analysis",
        "Review recruitment messages, job offers and placement claims.",
    )

    job_text = st.text_area(
        "Paste job offer or recruitment message",
        placeholder="Paste the job description, recruiter message or offer...",
        height=220,
    )

    st.info(
        "This checks recruitment-related warning signs. "
        "It does not independently verify a company's identity."
    )

    if st.button("Analyse Job Offer", use_container_width=True):
        if job_text.strip():
            run_analysis(
                "Job Scam Analysis",
                analyze_job_offer,
                job_text,
            )
        else:
            st.warning("Please enter the job offer or message.")


# ---------------------------------------------------------
# VOICE ANALYSIS
# ---------------------------------------------------------

elif selected_page == "Voice Analysis":

    section_heading(
        "MODULE 05",
        "Voice Analysis",
        "Upload an audio recording for AI-assisted content analysis.",
    )

    uploaded_audio = st.file_uploader(
        "Upload voice recording",
        type=["mp3", "wav", "m4a", "ogg", "webm"],
    )

    st.info(
        "Audio analysis examines spoken content. "
        "It cannot independently verify a caller's identity "
        "or prove that a voice is AI-generated."
    )

    if uploaded_audio:
        st.audio(uploaded_audio)

        if st.button("Analyse Voice", use_container_width=True):
            run_analysis(
                "Voice Analysis",
                analyze_voice,
                audio_bytes=uploaded_audio.getvalue(),
                mime_type=uploaded_audio.type,
            )
    else:
        st.info("Upload an audio file to begin voice analysis.")


# ---------------------------------------------------------
# ANALYSIS HISTORY
# ---------------------------------------------------------

elif selected_page == "Analysis History":

    section_heading(
        "ACTIVITY LOG",
        "Analysis History",
        "Review analyses performed during this app session.",
    )

    history = st.session_state.analysis_history

    if history:
        for index, entry in enumerate(history):
            with st.expander(
                f'{entry["module"]} — {entry["time"]}'
            ):
                display_result(entry["result"])

        if st.button("Clear Session History"):
            st.session_state.analysis_history = []
            st.rerun()
    else:
        st.info("Your analysis history is currently empty.")


# ---------------------------------------------------------
# SAFETY TIPS
# ---------------------------------------------------------

elif selected_page == "Safety Tips":

    section_heading(
        "STAY PROTECTED",
        "Digital Safety Tips",
        "Simple habits that can help you avoid common online scams.",
    )

    tips = [
        (
            "01",
            "Never share OTPs",
            "Never share OTPs, passwords, PINs or banking credentials.",
        ),
        (
            "02",
            "Verify payment requests",
            "Confirm unexpected money requests through a trusted channel.",
        ),
        (
            "03",
            "Check website addresses",
            "Look carefully for misspellings and suspicious domains.",
        ),
        (
            "04",
            "Be careful with job offers",
            "Be suspicious of requests for registration fees or deposits.",
        ),
        (
            "05",
            "Avoid unknown attachments",
            "Do not open unexpected files or links from unknown senders.",
        ),
        (
            "06",
            "Verify before acting",
            "Contact the organisation using its official contact details.",
        ),
    ]

    for number, title, description in tips:
        st.markdown(
            f"""
            <div class="tip-card">
                <div class="tip-number">{number}</div>
                <div>
                    <div class="tip-title">{title}</div>
                    <div class="tip-description">{description}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------
# ABOUT
# ---------------------------------------------------------

elif selected_page == "About":

    section_heading(
        "ABOUT THE PROJECT",
        "JeevShield AI",
        "Multimodal AI Scam Detection & Digital Safety Assistant.",
    )

    st.markdown(
        """
        <div class="about-card">
            <div class="about-title">Our purpose</div>
            <div class="about-description">
                JeevShield AI is designed to help users recognise
                potential digital scam warning signs by analysing
                different types of digital content with AI assistance.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Project modules")

    st.markdown(
        """
        - Message Analysis
        - Screenshot Analysis
        - Link Analysis
        - Job Scam Analysis
        - Voice Analysis
        """
    )

    st.markdown("### Technology")

    st.markdown(
        """
        - Python
        - Streamlit
        - Google Gemini API
        - Pillow
        """
    )

    st.markdown(
        """
        <div class="disclaimer">
            AI-generated results can be inaccurate. JeevShield AI is
            an awareness and assistance tool, not a replacement for
            independent verification or official reporting.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown(
    """
    <div class="app-footer">
        <div class="footer-brand">JeevShield AI</div>
        <div class="footer-caption">
            THINK SMART. STAY ALERT. STAY SAFE.
        </div>
        <div class="footer-copy">
            AI-assisted digital safety awareness
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)