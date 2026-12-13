
import streamlit as st
from pathlib import Path
from datetime import datetime
from html import escape
import base64

from PIL import Image

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
CSS_FILE = ASSETS_DIR / "style.css"

# Prefer transparent PNG; use JPEG as fallback.
BOT_IMAGE = (
    ASSETS_DIR / "jeevshield_bot.png"
    if (ASSETS_DIR / "jeevshield_bot.png").exists()
    else ASSETS_DIR / "jeevshield_bot.jpeg"
)


# =====================================================
# SESSION STATE
# =====================================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


# =====================================================
# HTML HELPER
# =====================================================

def render_html(content):
    st.html(content)


# =====================================================
# NAVIGATION
# =====================================================

def navigate(page):
    st.session_state.current_page = page


# =====================================================
# ANALYSIS HISTORY
# =====================================================

def save_analysis(module, result):

    st.session_state.analysis_history.insert(
        0,
        {
            "module": module,
            "time": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
            "result": result,
        },
    )

    st.session_state.analysis_history = (
        st.session_state.analysis_history[:30]
    )


def result_to_text(result):

    if isinstance(result, dict):
        return " ".join(
            str(key) + " " + str(value)
            for key, value in result.items()
        )

    if isinstance(result, list):
        return " ".join(str(item) for item in result)

    return str(result)


# =====================================================
# DISPLAY ANALYSIS RESULT
# =====================================================

def show_result(result):

    render_html(
        """
        <div class="report-heading">
            ANALYSIS REPORT
        </div>
        """
    )

    if isinstance(result, dict):

        for key, value in result.items():

            render_html(
                f"""
                <div class="report-card">

                    <div class="report-label">
                        {escape(str(key).replace("_", " ").title())}
                    </div>

                    <div class="report-value">
                        {escape(str(value))}
                    </div>

                </div>
                """
            )

    elif isinstance(result, list):

        for item in result:
            st.write("•", item)

    else:

        render_html(
            f"""
            <div class="report-card">
                <div class="report-value">
                    {escape(str(result))}
                </div>
            </div>
            """
        )


# =====================================================
# RUN ANALYSIS
# =====================================================

def run_analysis(module, function, *args, **kwargs):

    try:

        with st.spinner(
            "JeevShield AI is analysing your content..."
        ):

            result = function(*args, **kwargs)

        save_analysis(module, result)

        st.success("Analysis completed successfully.")

        show_result(result)

    except Exception as error:

        st.error("Analysis could not be completed.")

        st.warning(
            "Check your internet connection, Gemini API "
            "configuration and input, then try again."
        )

        with st.expander("Technical details"):
            st.code(str(error))


# =====================================================
# LOAD CSS
# =====================================================

if CSS_FILE.exists():

    css_content = CSS_FILE.read_text(
        encoding="utf-8"
    )

    render_html(
        f"<style>{css_content}</style>"
    )

else:

    st.error(
        "CSS file not found. Please check assets/style.css."
    )


# =====================================================
# SIDEBAR
# =====================================================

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

with st.sidebar:

    render_html(
        """
        <div class="brand">

            <div class="brand-shield">✓</div>

            <div class="brand-text">

                <div class="brand-name">
                    Jeev<span>Shield</span> <b>AI</b>
                </div>

                <div class="brand-subtitle">
                    Scam Detection & Digital Safety Assistant
                </div>

            </div>

        </div>

        <div class="sidebar-line"></div>

        <div class="sidebar-section">
            MAIN MENU
        </div>
        """
    )

    selected_page = st.radio(
        "Navigation",
        pages,
        key="current_page",
        label_visibility="collapsed",
    )

    render_html(
        """
        <div class="sidebar-alert">

            <div class="sidebar-alert-icon">
                ✓
            </div>

            <div>

                <div class="sidebar-alert-title">
                    Stay Alert
                </div>

                <div class="sidebar-alert-text">
                    Stay Safe Online
                </div>

            </div>

        </div>

        <div class="sidebar-powered">
            AI-ASSISTED DIGITAL PROTECTION
        </div>
        """
    )


# =====================================================
# TOP BAR
# =====================================================

top_left, top_right = st.columns([8, 2])

with top_left:

    render_html(
        """
        <div class="topbar-label">
            DIGITAL SAFETY DASHBOARD
        </div>
        """
    )

with top_right:

    render_html(
        """
        <div class="topbar-language">
            ◉ &nbsp; English
        </div>
        """
    )


# =====================================================
# DASHBOARD
# =====================================================

if selected_page == "Dashboard":

    # -------------------------------------------------
    # ROBOT IMAGE
    # -------------------------------------------------

    bot_html = ""

    if BOT_IMAGE.exists():

        image_bytes = BOT_IMAGE.read_bytes()

        image_base64 = base64.b64encode(
            image_bytes
        ).decode("utf-8")

        if BOT_IMAGE.suffix.lower() == ".png":
            mime_type = "image/png"
        else:
            mime_type = "image/jpeg"

        bot_html = f"""
            <img
                class="hero-bot"
                src="data:{mime_type};base64,{image_base64}"
                alt="JeevShield AI Robot Assistant"
            />
        """

    else:

        bot_html = """
            <div class="bot-missing">
                Add jeevshield_bot.png or jeevshield_bot.jpeg
                inside the assets folder.
            </div>
        """

    # -------------------------------------------------
    # HERO BANNER
    # -------------------------------------------------

    render_html(
        f"""
        <div class="hero-banner">

            <div class="hero-content">

                <div class="hero-kicker">
                    <span class="live-dot"></span>
                    YOUR DIGITAL SAFETY COMPANION
                </div>

                <div class="hero-title">
                    JeevShield <span>AI</span>
                </div>

                <div class="hero-subtitle">
                    Multimodal Scam Detection & Digital Safety Assistant
                </div>

                <div class="hero-badges">

                    <span class="red-badge">
                        ⚡ Powered by Gemini
                    </span>

                    <span class="green-badge">
                        ✓ AI Scam Detection
                    </span>

                    <span class="red-badge">
                        ⚡ Fast & Reliable
                    </span>

                </div>

            </div>

            <div class="hero-image-area">
                {bot_html}
            </div>

        </div>
        """
    )

    # -------------------------------------------------
    # MODULE HEADING
    # -------------------------------------------------

    render_html(
        """
        <div class="module-heading">

            <div class="module-heading-title">
                <span class="heading-grid">▦</span>
                Choose an Analysis Module
            </div>

            <div class="module-heading-caption">
                Detect scams, verify information and stay safe online.
            </div>

        </div>
        """
    )

    # -------------------------------------------------
    # FIVE ANALYSIS MODULES
    # -------------------------------------------------

    modules = [
        {
            "name": "Message Analysis",
            "description": "Check SMS, WhatsApp or any text for scam risk.",
            "symbol": "▤",
            "theme": "green",
        },
        {
            "name": "Screenshot Analysis",
            "description": "Analyse screenshots, offers, OTP and bank alerts.",
            "symbol": "▧",
            "theme": "red",
        },
        {
            "name": "Link Analysis",
            "description": "Verify suspicious links and check for threats.",
            "symbol": "↗",
            "theme": "green",
        },
        {
            "name": "Job Scam Analysis",
            "description": "Check job offers, work-from-home and hiring messages.",
            "symbol": "▣",
            "theme": "red",
        },
        {
            "name": "Voice Analysis",
            "description": "Analyse voice messages for suspicious content.",
            "symbol": "♩",
            "theme": "green",
        },
    ]

    columns = st.columns(5, gap="small")

    for index, module in enumerate(modules):

        with columns[index]:

            render_html(
                f"""
                <div class="module-card {module["theme"]}">

                    <div class="module-symbol">
                        {module["symbol"]}
                    </div>

                    <div class="module-card-title">
                        {module["name"]}
                    </div>

                    <div class="module-card-description">
                        {module["description"]}
                    </div>

                </div>
                """
            )

            st.button(
                "Analyse Now  →",
                key=f"module_{index}",
                use_container_width=True,
                on_click=navigate,
                args=(module["name"],),
            )

    # -------------------------------------------------
    # SUMMARY COUNTS
    # -------------------------------------------------

    history = st.session_state.analysis_history

    high_count = 0
    low_count = 0
    uncertain_count = 0

    for entry in history:

        content = result_to_text(
            entry["result"]
        ).lower()

        if "uncertain" in content or "inconclusive" in content:
            uncertain_count += 1

        elif "high risk" in content or "scam" in content:
            high_count += 1

        elif "low risk" in content or "safe" in content:
            low_count += 1

    total = len(history)

    # -------------------------------------------------
    # LOWER DASHBOARD PANELS
    # -------------------------------------------------

    panel1, panel2, panel3 = st.columns(
        [1.2, 1, 0.9],
        gap="medium",
    )

    # RECENT ANALYSES

    with panel1:

        render_html(
            """
            <div class="dashboard-panel">

                <div class="panel-title">
                    ◷ &nbsp; Recent Analyses
                </div>
            """
        )

        if history:

            for entry in history[:4]:

                render_html(
                    f"""
                    <div class="recent-item">

                        <div class="recent-icon">
                            ◈
                        </div>

                        <div class="recent-info">

                            <div class="recent-name">
                                {escape(entry["module"])}
                            </div>

                            <div class="recent-time">
                                {escape(entry["time"])}
                            </div>

                        </div>

                        <div class="recent-status">
                            Done
                        </div>

                    </div>
                    """
                )

        else:

            render_html(
                """
                <div class="empty-state">
                    No analyses yet. Start with one of the five modules.
                </div>
                """
            )

        render_html("</div>")

        if history:

            if st.button(
                "View All History →",
                key="view_all_history",
                use_container_width=True,
            ):
                navigate("Analysis History")
                st.rerun()

    # ANALYSIS SUMMARY

    with panel2:

        render_html(
            f"""
            <div class="dashboard-panel summary-panel">

                <div class="panel-title">
                    ▥ &nbsp; Analysis Summary
                </div>

                <div class="summary-total">
                    {total}
                </div>

                <div class="summary-total-label">
                    Total Analyses
                </div>

                <div class="summary-row">
                    <span class="summary-dot red-dot"></span>
                    High Risk / Scam indicators
                    <b>{high_count}</b>
                </div>

                <div class="summary-row">
                    <span class="summary-dot green-dot"></span>
                    Low Risk / Safe indicators
                    <b>{low_count}</b>
                </div>

                <div class="summary-row">
                    <span class="summary-dot grey-dot"></span>
                    Uncertain / Inconclusive
                    <b>{uncertain_count}</b>
                </div>

                <div class="summary-note">
                    Counts are estimated from result text,
                    not independently verified classifications.
                </div>

            </div>
            """
        )

    # QUICK SAFETY TIPS

    with panel3:

        render_html(
            """
            <div class="dashboard-panel safety-panel">

                <div class="panel-title">
                    ✓ &nbsp; Quick Safety Tips
                </div>

                <div class="quick-tip">
                    ✓ &nbsp; Never share OTP, PIN or passwords.
                </div>

                <div class="quick-tip">
                    ✓ &nbsp; Verify job offers on official websites.
                </div>

                <div class="quick-tip">
                    ✓ &nbsp; Avoid clicking unknown links.
                </div>

                <div class="quick-tip">
                    ✓ &nbsp; Be cautious with lottery or prize messages.
                </div>

                <div class="quick-tip">
                    ✓ &nbsp; Report suspicious calls and messages.
                </div>

            </div>
            """
        )

    render_html(
        """
        <div class="dashboard-disclaimer">
            JeevShield AI provides AI-assisted safety analysis.
            Results may be inaccurate and should not be treated as proof.
            Verify important information through official sources.
        </div>
        """
    )


# =====================================================
# MESSAGE ANALYSIS
# =====================================================

elif selected_page == "Message Analysis":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">MODULE 01</div>
            <div class="page-title">Message Analysis</div>
            <div class="page-description">
                Check suspicious SMS, emails and chat messages.
            </div>
        </div>
        """
    )

    message = st.text_area(
        "Paste your suspicious message",
        height=220,
        placeholder="Paste the message here...",
    )

    st.caption(
        "Never paste passwords, OTPs, PINs or banking secrets."
    )

    if st.button(
        "Analyse Message",
        use_container_width=True,
    ):

        if message.strip():

            run_analysis(
                "Message Analysis",
                analyze_message,
                message,
            )

        else:

            st.warning("Please enter a message.")


# =====================================================
# SCREENSHOT ANALYSIS
# =====================================================

elif selected_page == "Screenshot Analysis":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">MODULE 02</div>
            <div class="page-title">Screenshot Analysis</div>
            <div class="page-description">
                Examine screenshots for potential scam indicators.
            </div>
        </div>
        """
    )

    uploaded_image = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
    )

    if uploaded_image:

        image = Image.open(
            uploaded_image
        ).convert("RGB")

        st.image(
            image,
            caption="Uploaded screenshot",
            use_container_width=True,
        )

        if st.button(
            "Analyse Screenshot",
            use_container_width=True,
        ):

            run_analysis(
                "Screenshot Analysis",
                analyze_screenshot,
                image,
            )


# =====================================================
# LINK ANALYSIS
# =====================================================

elif selected_page == "Link Analysis":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">MODULE 03</div>
            <div class="page-title">Link Analysis</div>
            <div class="page-description">
                Examine suspicious website URLs.
            </div>
        </div>
        """
    )

    url = st.text_input(
        "Enter suspicious URL",
        placeholder="https://example.com",
    )

    st.info(
        "This examines URL text. It does not open the website "
        "or guarantee that a website is safe."
    )

    if st.button(
        "Analyse Link",
        use_container_width=True,
    ):

        if url.strip():

            run_analysis(
                "Link Analysis",
                analyze_link,
                url.strip(),
            )

        else:

            st.warning("Please enter a URL.")


# =====================================================
# JOB SCAM ANALYSIS
# =====================================================

elif selected_page == "Job Scam Analysis":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">MODULE 04</div>
            <div class="page-title">Job Scam Analysis</div>
            <div class="page-description">
                Review recruitment messages and job offers.
            </div>
        </div>
        """
    )

    job_offer = st.text_area(
        "Paste job offer or recruitment message",
        height=220,
        placeholder="Paste the job offer here...",
    )

    st.info(
        "This checks recruitment-related warning signs. "
        "It does not independently verify a company's identity."
    )

    if st.button(
        "Analyse Job Offer",
        use_container_width=True,
    ):

        if job_offer.strip():

            run_analysis(
                "Job Scam Analysis",
                analyze_job_offer,
                job_offer,
            )

        else:

            st.warning("Please enter a job offer.")


# =====================================================
# VOICE ANALYSIS
# =====================================================

elif selected_page == "Voice Analysis":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">MODULE 05</div>
            <div class="page-title">Voice Analysis</div>
            <div class="page-description">
                Examine uploaded audio recordings for suspicious content.
            </div>
        </div>
        """
    )

    audio = st.file_uploader(
        "Upload voice recording",
        type=["mp3", "wav", "m4a", "ogg", "webm"],
    )

    st.info(
        "Audio analysis examines spoken content. It cannot independently "
        "verify a caller's identity or prove that a voice is AI-generated."
    )

    if audio:

        st.audio(audio)

        if st.button(
            "Analyse Voice",
            use_container_width=True,
        ):

            run_analysis(
                "Voice Analysis",
                analyze_voice,
                audio_bytes=audio.getvalue(),
                mime_type=audio.type,
            )


# =====================================================
# ANALYSIS HISTORY
# =====================================================

elif selected_page == "Analysis History":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">ACTIVITY LOG</div>
            <div class="page-title">Analysis History</div>
            <div class="page-description">
                Review analyses performed during this app session.
            </div>
        </div>
        """
    )

    if st.session_state.analysis_history:

        for entry in st.session_state.analysis_history:

            with st.expander(
                f'{entry["module"]} — {entry["time"]}'
            ):

                show_result(entry["result"])

        if st.button("Clear History"):

            st.session_state.analysis_history = []
            st.rerun()

    else:

        st.info("No analysis history available yet.")


# =====================================================
# SAFETY TIPS
# =====================================================

elif selected_page == "Safety Tips":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">STAY PROTECTED</div>
            <div class="page-title">Digital Safety Tips</div>
            <div class="page-description">
                Simple habits to help you avoid common online scams.
            </div>
        </div>
        """
    )

    tips = [
        (
            "Never share OTPs",
            "Never share OTPs, passwords, PINs or banking credentials.",
        ),
        (
            "Verify payment requests",
            "Confirm unexpected money requests through trusted channels.",
        ),
        (
            "Check website addresses",
            "Look for misspellings and suspicious domains.",
        ),
        (
            "Be careful with job offers",
            "Be cautious about requests for registration fees or deposits.",
        ),
        (
            "Avoid unknown attachments",
            "Do not open unexpected files from unknown senders.",
        ),
        (
            "Verify before acting",
            "Contact organisations through their official contact details.",
        ),
    ]

    for index, (title, description) in enumerate(
        tips,
        start=1,
    ):

        render_html(
            f"""
            <div class="tip-card">

                <div class="tip-number">
                    {index:02}
                </div>

                <div>

                    <div class="tip-title">
                        {title}
                    </div>

                    <div class="tip-description">
                        {description}
                    </div>

                </div>

            </div>
            """
        )


# =====================================================
# ABOUT
# =====================================================

elif selected_page == "About":

    render_html(
        """
        <div class="page-heading">
            <div class="page-kicker">ABOUT THE PROJECT</div>
            <div class="page-title">JeevShield AI</div>
            <div class="page-description">
                Multimodal Scam Detection & Digital Safety Assistant.
            </div>
        </div>

        <div class="about-card">

            <div class="about-title">
                Our Purpose
            </div>

            <div class="about-description">
                JeevShield AI helps users recognise potential digital
                scam warning signs by analysing different types of
                digital content with AI assistance.
            </div>

        </div>
        """
    )

    st.markdown("### Project Modules")

    st.write(
        "Message Analysis · Screenshot Analysis · Link Analysis · "
        "Job Scam Analysis · Voice Analysis"
    )

    st.markdown("### Technologies")

    st.write(
        "Python · Streamlit · Google Gemini API · Pillow"
    )


# =====================================================
# FOOTER
# =====================================================

render_html(
    """
    <div class="app-footer">

        <div class="footer-brand">
            JeevShield <span>AI</span>
        </div>

        <div class="footer-tagline">
            THINK SMART. STAY ALERT. STAY SAFE.
        </div>

        <div class="footer-copy">
            AI-assisted digital safety awareness
        </div>

    </div>
    """
)
