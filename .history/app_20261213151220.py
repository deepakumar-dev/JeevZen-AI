
import streamlit as st
from PIL import Image
from pathlib import Path
from datetime import datetime

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
CSS_FILE = ASSETS_DIR / "style.css"
BOT_FILE = ASSETS_DIR / "jeevshield_bot.png"

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


def go_to(page):
    st.session_state.current_page = page


def save_analysis(module, result):
    st.session_state.analysis_history.insert(
        0,
        {
            "module": module,
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "result": str(result)[:500],
        },
    )
    st.session_state.analysis_history = (
        st.session_state.analysis_history[:30]
    )


def show_result(module, function, *args, **kwargs):
    try:
        with st.spinner("JeevShield AI is analysing..."):
            result = function(*args, **kwargs)

        st.session_state.last_result = result
        save_analysis(module, result)

        st.markdown("### Analysis Result")
        st.success("Analysis completed.")
        st.write(result)

    except Exception as error:
        st.error("Analysis could not be completed.")
        st.exception(error)


# --------------------------------------------------
# LOAD CSS
# --------------------------------------------------

if CSS_FILE.exists():
    st.markdown(
        f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )
else:
    st.warning("CSS file not found. Check assets/style.css.")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div class="brand-area">
            <div class="brand-shield">✓</div>
            <div>
                <div class="brand-name">
                    Jeev<span>Shield</span> <b>AI</b>
                </div>
                <div class="brand-caption">
                    SCAM DETECTION & DIGITAL SAFETY
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sidebar-label">MAIN MENU</div>',
                unsafe_allow_html=True)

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
            <div class="safety-symbol">✓</div>
            <div>
                <b>Stay Alert</b><br>
                <span>Stay Safe Online</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sidebar-footer">Powered by Gemini AI</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# COMMON HEADER
# --------------------------------------------------

def page_heading(title, subtitle):
    st.markdown(
        f"""
        <div class="page-heading">
            <div class="eyebrow">JEEVSHIELD AI DIGITAL SAFETY</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if selected_page == "Dashboard":

    left, right = st.columns([7, 3], vertical_alignment="center")

    with left:
        st.markdown(
            """
            <div class="hero-panel">
                <div class="hero-eyebrow">
                    <span class="status-dot"></span>
                    YOUR DIGITAL SAFETY COMPANION
                </div>

                <h1 class="hero-title">
                    JeevShield <span>AI</span>
                </h1>

                <div class="hero-subtitle">
                    Multimodal Scam Detection & Digital Safety Assistant
                </div>

                <p class="hero-description">
                    Examine suspicious messages, screenshots, website links,
                    recruitment offers and voice recordings with AI assistance.
                </p>

                <div class="hero-badges">
                    <span class="red-badge">⚡ Powered by Gemini</span>
                    <span class="green-badge">✓ AI Scam Detection</span>
                    <span class="red-badge">⚡ Digital Protection</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        if BOT_FILE.exists():
            st.image(
                Image.open(BOT_FILE),
                use_container_width=True,
            )
        else:
            st.warning(
                "Bot image missing. Add jeevshield_bot.png to assets."
            )

    st.markdown(
        """
        <div class="section-heading">
            <h2>▦ Choose an Analysis Module</h2>
            <span>Detect scams, verify information and stay safe online.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    modules = [
        (
            "Message Analysis",
            "▤",
            "Check SMS, WhatsApp or any text for scam risk.",
            "green",
        ),
        (
            "Screenshot Analysis",
            "▧",
            "Analyse screenshots, offers, OTP and bank alerts.",
            "red",
        ),
        (
            "Link Analysis",
            "↗",
            "Verify suspicious links and check for threats.",
            "green",
        ),
        (
            "Job Scam Analysis",
            "▣",
            "Check job offers, work-from-home and hiring messages.",
            "red",
        ),
        (
            "Voice Analysis",
            "♫",
            "Analyse voice messages for suspicious content.",
            "green",
        ),
    ]

    columns = st.columns(5)

    for column, item in zip(columns, modules):
        title, symbol, description, theme = item

        with column:
            st.markdown(
                f"""
                <div class="module-card {theme}">
                    <div class="module-icon">{symbol}</div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.button(
                "Analyse Now →",
                key=f"open_{title}",
                use_container_width=True,
                on_click=go_to,
                args=(title,),
            )

    st.markdown("<br>", unsafe_allow_html=True)

    recent_col, summary_col, tips_col = st.columns([1.2, 1, 0.85])

    with recent_col:
        st.markdown('<div class="dashboard-panel">', unsafe_allow_html=True)
        st.markdown("### ◷ Recent Analyses")

        history = st.session_state.analysis_history

        if history:
            for entry in history[:4]:
                st.markdown(
                    f"""
                    <div class="history-item">
                        <b>{entry["module"]}</b>
                        <small>{entry["time"]}</small>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No analyses yet. Start with one of the five modules.")

        if st.button("View All →", key="view_history"):
            go_to("Analysis History")
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with summary_col:
        st.markdown('<div class="dashboard-panel">', unsafe_allow_html=True)
        st.markdown("### ▥ Analysis Summary")
        st.metric("Total analyses", len(st.session_state.analysis_history))
        st.caption(
            "History is stored in this Streamlit session. "
            "It is not permanent database storage."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with tips_col:
        st.markdown('<div class="dashboard-panel tips-panel">', unsafe_allow_html=True)
        st.markdown("### ✓ Quick Safety Tips")
        st.markdown(
            """
            - Never share OTP, PIN or passwords.
            - Verify job offers on official websites.
            - Avoid unknown links.
            - Be cautious with prize messages.
            - Report suspicious calls and messages.
            """
        )
        st.markdown("</div>", unsafe_allow_html=True)


# --------------------------------------------------
# MESSAGE ANALYSIS
# --------------------------------------------------

elif selected_page == "Message Analysis":

    page_heading(
        "Message Analysis",
        "Check suspicious SMS, WhatsApp messages and other text.",
    )

    message = st.text_area(
        "Enter the message",
        height=180,
        placeholder="Paste the suspicious message here...",
    )

    if st.button("Analyse Message", type="primary"):
        if message.strip():
            show_result("Message Analysis", analyze_message, message)
        else:
            st.warning("Please enter a message first.")


# --------------------------------------------------
# SCREENSHOT ANALYSIS
# --------------------------------------------------

elif selected_page == "Screenshot Analysis":

    page_heading(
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

        if st.button("Analyse Screenshot", type="primary"):
            show_result("Screenshot Analysis", analyze_screenshot, image)


# --------------------------------------------------
# LINK ANALYSIS
# --------------------------------------------------

elif selected_page == "Link Analysis":

    page_heading(
        "Link Analysis",
        "Check suspicious website URLs and links.",
    )

    st.warning(
        "The application analyses the URL text. "
        "It does not open the website."
    )

    url = st.text_input(
        "Enter suspicious URL",
        placeholder="https://example.com",
    )

    if st.button("Analyse Link", type="primary"):
        if url.strip():
            show_result("Link Analysis", analyze_link, url.strip())
        else:
            st.warning("Please enter a URL first.")


# --------------------------------------------------
# JOB SCAM ANALYSIS
# --------------------------------------------------

elif selected_page == "Job Scam Analysis":

    page_heading(
        "Job Scam Analysis",
        "Check recruitment messages and suspicious job offers.",
    )

    st.info(
        "This checks recruitment-related warning signs. "
        "It does not independently verify a company's identity."
    )

    job_offer = st.text_area(
        "Paste job offer or recruitment message",
        height=200,
        placeholder="Paste the job description or recruitment message...",
    )

    if st.button("Analyse Job Offer", type="primary"):
        if job_offer.strip():
            show_result("Job Scam Analysis", analyze_job_offer, job_offer)
        else:
            st.warning("Please enter the job offer first.")


# --------------------------------------------------
# VOICE ANALYSIS
# --------------------------------------------------

elif selected_page == "Voice Analysis":

    page_heading(
        "Voice Analysis",
        "Upload an audio recording for suspicious-content analysis.",
    )

    st.info(
        "Audio analysis examines spoken content. "
        "It cannot independently verify a caller's identity "
        "or prove that a voice is AI-generated."
    )

    uploaded_audio = st.file_uploader(
        "Upload audio recording",
        type=["mp3", "wav", "m4a", "ogg", "webm"],
    )

    if uploaded_audio:
        st.audio(uploaded_audio)

        if st.button("Analyse Voice", type="primary"):
            show_result(
                "Voice Analysis",
                analyze_voice,
                audio_bytes=uploaded_audio.getvalue(),
                mime_type=uploaded_audio.type,
            )


# --------------------------------------------------
# ANALYSIS HISTORY
# --------------------------------------------------

elif selected_page == "Analysis History":

    page_heading(
        "Analysis History",
        "Review the analyses performed in this session.",
    )

    history = st.session_state.analysis_history

    if history:
        for index, entry in enumerate(history, start=1):
            with st.expander(
                f'{index}. {entry["module"]} — {entry["time"]}'
            ):
                st.write(entry["result"])

        if st.button("Clear Session History"):
            st.session_state.analysis_history = []
            st.rerun()
    else:
        st.info("No analysis history available yet.")


# --------------------------------------------------
# SAFETY TIPS
# --------------------------------------------------

elif selected_page == "Safety Tips":

    page_heading(
        "Digital Safety Tips",
        "Simple habits to protect yourself from online scams.",
    )

    safety_tips = [
        ("Never share OTPs", "Banks and genuine support teams will not ask you to reveal your OTP or PIN."),
        ("Check website addresses", "Look carefully for misspellings and suspicious domains."),
        ("Verify job offers", "Check the employer's official website and contact details."),
        ("Avoid advance payments", "Be careful if someone asks for money to provide a job or prize."),
        ("Be careful with calls", "Do not trust urgent requests for money or confidential information."),
        ("Protect personal details", "Avoid sharing passwords, banking details and identity documents unnecessarily."),
        ("Report suspicious activity", "Contact the relevant bank, platform or cybercrime authority when needed."),
    ]

    for title, description in safety_tips:
        st.markdown(
            f"""
            <div class="safety-tip-card">
                <span>✓</span>
                <div><b>{title}</b><p>{description}</p></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif selected_page == "About":

    page_heading(
        "About JeevShield AI",
        "Multimodal Scam Detection & Digital Safety Assistant.",
    )

    st.markdown(
        """
        <div class="about-panel">
            <h2>JeevShield AI</h2>
            <p>
                JeevShield AI is an AI-powered digital safety project
                designed to help users examine suspicious messages,
                screenshots, links, job offers and voice recordings.
            </p>
            <h3>Project Modules</h3>
            <ul>
                <li>Message Analysis</li>
                <li>Screenshot Analysis</li>
                <li>Link Analysis</li>
                <li>Job Scam Analysis</li>
                <li>Voice Analysis</li>
            </ul>
            <p>
                AI-generated results are guidance, not proof that a
                person, message, website or organisation is fraudulent.
                Always verify important information independently.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
    """
    <div class="app-footer">
        <span>JeevShield AI</span>
        <p>Stay Alert • Stay Safe • Think Before You Click</p>
    </div>
    """,
    unsafe_allow_html=True,
)
