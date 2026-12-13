
import streamlit as st
from PIL import Image
from datetime import datetime
from collections import Counter

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. SESSION STATE
# =========================================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


def go_to(page: str) -> None:
    st.session_state.current_page = page


# =========================================================
# 3. LOAD CUSTOM CSS
# =========================================================

def load_css() -> None:
    css_path = "assets/style.css"

    try:
        with open(css_path, "r", encoding="utf-8") as css_file:
            css_content = css_file.read()

        # Use Markdown HTML rendering for compatibility.
        st.markdown(
            f"<style>{css_content}</style>",
            unsafe_allow_html=True,
        )

    except FileNotFoundError:
        st.warning(
            "Could not find assets/style.css. "
            "Check that the file is inside the assets folder."
        )


load_css()


# =========================================================
# 4. SHARED HELPERS
# =========================================================

def save_analysis(module_name: str) -> None:
    """Save analysis activity for the current app session."""

    st.session_state.analysis_history.insert(
        0,
        {
            "module": module_name,
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        },
    )

    st.session_state.analysis_history = (
        st.session_state.analysis_history[:20]
    )


def run_analysis(
    module_name: str,
    analysis_function,
    *args,
    **kwargs,
) -> None:
    """Run an existing Gemini service function and show its result."""

    try:
        with st.spinner(
            f"JeevShield AI is analysing your {module_name.lower()}..."
        ):
            result = analysis_function(*args, **kwargs)

        if not result or not str(result).strip():
            st.warning(
                "The AI returned an empty response. Please try again."
            )
            return

        save_analysis(module_name)

        st.success("Analysis completed.")

        st.markdown(
            """
            <div class="result-heading">
                <span>🛡️</span>
                JeevShield AI Analysis Report
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Gemini result is displayed as Markdown, not HTML.
        st.markdown(result)

    except Exception as error:
        st.error(
            f"Unable to analyse the {module_name.lower()}."
        )

        with st.expander("Technical details"):
            st.exception(error)


def section_heading(
    title: str,
    description: str = "",
) -> None:
    st.markdown(
        f"""
        <div class="section-heading">{title}</div>
        <div class="section-description">{description}</div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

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

    st.markdown(
        """
        <div class="sidebar-brand">

            <div class="sidebar-brand-row">

                <span class="sidebar-shield">🛡️</span>

                <span class="sidebar-name">
                    Jeev<span>Shield</span> <b>AI</b>
                </span>

            </div>

            <div class="sidebar-caption">
                SCAM DETECTION &amp; DIGITAL SAFETY ASSISTANT
            </div>

        </div>

        <div class="sidebar-section-label">
            MAIN MENU
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_page = st.radio(
        "Main navigation",
        pages,
        key="current_page",
        label_visibility="collapsed",
    )

    st.markdown(
        """
        <div class="sidebar-safety">

            <div class="sidebar-safety-icon">🛡️</div>

            <div>
                <div class="sidebar-safety-title">
                    Stay Alert<br>Stay Safe
                </div>

                <div class="sidebar-safety-copy">
                    Think before you click.
                    Protect your digital identity.
                </div>
            </div>

        </div>

        <div class="sidebar-footer">
            JeevShield AI<br>
            Your Digital Safety Companion
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 6. TOP LANGUAGE SELECTOR
# =========================================================

top_spacer, language_column = st.columns([8, 2])

with language_column:

    language = st.selectbox(
        "Language",
        ["English", "Tamil"],
        label_visibility="collapsed",
        key="language_choice",
    )


# =========================================================
# 7. DASHBOARD
# =========================================================

if selected_page == "Dashboard":

    # -----------------------------------------------------
    # HERO TEXT
    # -----------------------------------------------------

    hero_text, hero_shield_column = st.columns(
        [7, 3],
        gap="small",
    )

    with hero_text:

        st.markdown(
            """
            <div class="hero-panel">

                <div class="hero-eyebrow">
                    <span class="status-dot"></span>
                    YOUR DIGITAL SAFETY COMPANION
                </div>

                <div class="hero-title">
                    JeevShield <span>AI</span>
                </div>

                <div class="hero-subtitle">
                    Multimodal Scam Detection &amp;
                    Digital Safety Assistant
                </div>

                <div class="hero-description">
                    Examine suspicious messages, screenshots,
                    website links, recruitment offers and voice
                    recordings with AI assistance.
                </div>

                <div class="hero-tags">

                    <span class="tag-red">
                        ⚡ Powered by Gemini
                    </span>

                    <span class="tag-green">
                        🛡 AI Scam Detection
                    </span>

                    <span class="tag-red">
                        ⚡ Fast Analysis
                    </span>

                </div>

                <div class="hero-status">
                    DIGITAL PROTECTION WORKSPACE
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------
    # STATIC SHIELD — NO BOT IMAGE
    # -----------------------------------------------------

    with hero_shield_column:

        st.markdown(
            """
            <div class="hero-shield-area">

                <div class="shield-ring shield-ring-one"></div>
                <div class="shield-ring shield-ring-two"></div>
                <div class="shield-ring shield-ring-three"></div>

                <svg
                    class="hero-shield"
                    viewBox="0 0 240 270"
                    xmlns="http://www.w3.org/2000/svg"
                    role="img"
                    aria-label="JeevShield AI protection shield"
                >

                    <defs>

                        <linearGradient
                            id="shieldRed"
                            x1="0"
                            y1="0"
                            x2="1"
                            y2="1"
                        >
                            <stop offset="0%" stop-color="#ff7885"/>
                            <stop offset="48%" stop-color="#ff2039"/>
                            <stop offset="100%" stop-color="#850013"/>
                        </linearGradient>

                        <linearGradient
                            id="shieldDark"
                            x1="0"
                            y1="0"
                            x2="0"
                            y2="1"
                        >
                            <stop offset="0%" stop-color="#29232a"/>
                            <stop offset="100%" stop-color="#08090d"/>
                        </linearGradient>

                        <filter id="shieldGlow">
                            <feGaussianBlur
                                stdDeviation="7"
                                result="blur"
                            />
                            <feMerge>
                                <feMergeNode in="blur"/>
                                <feMergeNode in="SourceGraphic"/>
                            </feMerge>
                        </filter>

                        <filter id="checkGlow">
                            <feGaussianBlur
                                stdDeviation="5"
                                result="blur"
                            />
                            <feMerge>
                                <feMergeNode in="blur"/>
                                <feMergeNode in="SourceGraphic"/>
                            </feMerge>
                        </filter>

                    </defs>

                    <!-- Outer glowing red shield -->

                    <path
                        d="
                            M120 10
                            L218 48
                            L207 151
                            Q197 216 120 258
                            Q43 216 33 151
                            L22 48 Z
                        "
                        fill="none"
                        stroke="url(#shieldRed)"
                        stroke-width="9"
                        stroke-linejoin="round"
                        filter="url(#shieldGlow)"
                    />

                    <!-- Dark inner shield -->

                    <path
                        d="
                            M120 26
                            L201 57
                            L192 148
                            Q183 202 120 239
                            Q57 202 48 148
                            L39 57 Z
                        "
                        fill="url(#shieldDark)"
                        stroke="#ff4055"
                        stroke-width="3"
                    />

                    <!-- Green glowing checkmark -->

                    <path
                        d="M78 133 L107 162 L166 96"
                        fill="none"
                        stroke="#00f58a"
                        stroke-width="15"
                        stroke-linecap="round"
                        stroke-linejoin="round"
                        filter="url(#checkGlow)"
                    />

                </svg>

                <div class="shield-caption">
                    YOUR DIGITAL PROTECTION
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    # -----------------------------------------------------
    # ANALYSIS MODULE CARDS
    # -----------------------------------------------------

    section_heading(
        "🟥 Choose an Analysis Module",
        "Detect suspicious activity, verify information "
        "and stay safer online.",
    )

    modules = [
        {
            "name": "Message Analysis",
            "icon": "💬",
            "description": (
                "Check SMS, WhatsApp or other text "
                "for scam indicators."
            ),
            "tone": "green",
        },
        {
            "name": "Screenshot Analysis",
            "icon": "▧",
            "description": (
                "Analyse screenshots, offers, OTP "
                "and bank alerts."
            ),
            "tone": "red",
        },
        {
            "name": "Link Analysis",
            "icon": "🔗",
            "description": (
                "Review suspicious website links "
                "for warning signs."
            ),
            "tone": "green",
        },
        {
            "name": "Job Scam Analysis",
            "icon": "💼",
            "description": (
                "Check job offers, recruitment "
                "and fee requests."
            ),
            "tone": "red",
        },
        {
            "name": "Voice Analysis",
            "icon": "🎙️",
            "description": (
                "Analyse voice recordings for "
                "suspicious spoken content."
            ),
            "tone": "green",
        },
    ]

    module_columns = st.columns(5, gap="small")

    for index, module_info in enumerate(modules):

        with module_columns[index]:

            st.markdown(
                f"""
                <div class="module-card {module_info['tone']}">

                    <div class="module-icon">
                        {module_info['icon']}
                    </div>

                    <div class="module-title">
                        {module_info['name']}
                    </div>

                    <div class="module-description">
                        {module_info['description']}
                    </div>

                </div>
                """,
                unsafe_allow_html=True,
            )

            st.button(
                "Analyse Now  →",
                key=f"open_module_{index}",
                use_container_width=True,
                type=(
                    "primary"
                    if module_info["tone"] == "red"
                    else "secondary"
                ),
                on_click=go_to,
                args=(module_info["name"],),
            )


    # -----------------------------------------------------
    # DASHBOARD LOWER PANELS
    # -----------------------------------------------------

    st.markdown(
        '<div class="dashboard-gap"></div>',
        unsafe_allow_html=True,
    )

    recent_col, summary_col, tips_col = st.columns(
        [4, 3, 3],
        gap="small",
    )

    history = st.session_state.analysis_history

    module_counts = Counter(
        item["module"] for item in history
    )

    # RECENT ANALYSES

    with recent_col:

        st.markdown(
            """
            <div class="dashboard-panel">
                <div class="panel-heading">
                    ◷ Recent Analyses
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if history:

            for item in history[:4]:

                st.markdown(
                    f"""
                    <div class="history-item">

                        <div class="history-icon">🛡️</div>

                        <div class="history-details">
                            <strong>{item['module']}</strong>
                            <small>{item['time']}</small>
                        </div>

                        <span class="history-status">
                            Completed
                        </span>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        else:

            st.markdown(
                """
                <div class="empty-state">
                    Your recent analyses will appear here
                    after you run a check.
                </div>
                """,
                unsafe_allow_html=True,
            )


    # ANALYSIS SUMMARY

    with summary_col:

        st.markdown(
            """
            <div class="dashboard-panel">
                <div class="panel-heading">
                    ▥ Analysis Summary
                </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="summary-number">
                {len(history)}
            </div>

            <div class="summary-caption">
                Analyses completed this session
            </div>
            """,
            unsafe_allow_html=True,
        )

        if module_counts:

            for module_name, count in module_counts.most_common():

                st.markdown(
                    f"""
                    <div class="summary-row">
                        <span>{module_name}</span>
                        <strong>{count}</strong>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        else:

            st.markdown(
                """
                <div class="empty-state">
                    No analysis activity yet.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)


    # QUICK SAFETY TIPS

    with tips_col:

        st.markdown(
            """
            <div class="dashboard-panel tips-panel">

                <div class="panel-heading">
                    🛡️ Quick Safety Tips
                </div>

                <div class="tip-item">
                    🟢 Never share OTPs, PINs or passwords.
                </div>

                <div class="tip-item">
                    🟢 Verify job offers on official websites.
                </div>

                <div class="tip-item">
                    🟢 Avoid clicking unknown links.
                </div>

                <div class="tip-item">
                    🟢 Be cautious of unexpected prize messages.
                </div>

                <div class="tip-item">
                    🟢 Verify callers before sending money.
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# 8. MESSAGE ANALYSIS
# =========================================================

elif selected_page == "Message Analysis":

    st.markdown(
        '<div class="page-eyebrow">TEXT SECURITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "💬 Message Analysis",
        "Check suspicious SMS, WhatsApp messages "
        "and other digital communications.",
    )

    message = st.text_area(
        "Enter suspicious message",
        placeholder="Paste your suspicious message here...",
        height=190,
        key="message_input",
    )

    if st.button(
        "🛡 Analyse Message",
        type="primary",
        use_container_width=True,
    ):

        if not message.strip():
            st.warning("Please enter a message first.")

        else:
            run_analysis(
                "Message Analysis",
                analyze_message,
                message,
            )


# =========================================================
# 9. SCREENSHOT ANALYSIS
# =========================================================

elif selected_page == "Screenshot Analysis":

    st.markdown(
        '<div class="page-eyebrow">IMAGE SECURITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "▧ Screenshot Analysis",
        "Upload a suspicious SMS, conversation, "
        "payment notification or job offer.",
    )

    uploaded_image = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        key="screenshot_upload",
    )

    if uploaded_image is not None:

        try:
            image = Image.open(uploaded_image).convert("RGB")

            st.image(
                image,
                caption="Uploaded screenshot",
                use_container_width=True,
            )

            if st.button(
                "🛡 Analyse Screenshot",
                type="primary",
                use_container_width=True,
            ):

                run_analysis(
                    "Screenshot Analysis",
                    analyze_screenshot,
                    image,
                )

        except Exception as error:
            st.error("Unable to open this image.")
            st.exception(error)


# =========================================================
# 10. LINK ANALYSIS
# =========================================================

elif selected_page == "Link Analysis":

    st.markdown(
        '<div class="page-eyebrow">URL SECURITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "🔗 Link Analysis",
        "Examine a suspicious URL for possible phishing indicators.",
    )

    url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com",
        key="link_input",
    )

    st.warning(
        "The application analyses the URL text. "
        "It does not open the website."
    )

    if st.button(
        "🛡 Analyse Link",
        type="primary",
        use_container_width=True,
    ):

        if not url.strip():
            st.warning("Please enter a URL first.")

        else:
            run_analysis(
                "Link Analysis",
                analyze_link,
                url.strip(),
            )


# =========================================================
# 11. JOB SCAM ANALYSIS
# =========================================================

elif selected_page == "Job Scam Analysis":

    st.markdown(
        '<div class="page-eyebrow">RECRUITMENT SECURITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "💼 Job Scam Analysis",
        "Review suspicious job offers, recruiter messages "
        "and registration-fee requests.",
    )

    job_message = st.text_area(
        "Enter job offer or recruitment message",
        placeholder="Paste the job offer or recruiter message here...",
        height=210,
        key="job_input",
    )

    st.info(
        "This checks recruitment-related warning signs. "
        "It does not independently verify a company's identity."
    )

    if st.button(
        "🛡 Analyse Job Offer",
        type="primary",
        use_container_width=True,
    ):

        if not job_message.strip():
            st.warning(
                "Please enter a job offer or recruitment message."
            )

        else:
            run_analysis(
                "Job Scam Analysis",
                analyze_job_offer,
                job_message,
            )


# =========================================================
# 12. VOICE ANALYSIS
# =========================================================

elif selected_page == "Voice Analysis":

    st.markdown(
        '<div class="page-eyebrow">AUDIO SECURITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "🎙️ Voice Analysis",
        "Upload a suspicious voice recording or phone-call audio.",
    )

    st.info(
        "Audio analysis examines spoken content. It cannot independently "
        "verify a caller's identity or prove that a voice is AI-generated."
    )

    uploaded_audio = st.file_uploader(
        "Upload audio recording",
        type=["mp3", "wav", "aac", "ogg", "flac", "m4a"],
        key="voice_upload",
    )

    if uploaded_audio is not None:

        st.audio(uploaded_audio)

        if st.button(
            "🛡 Analyse Voice Recording",
            type="primary",
            use_container_width=True,
        ):

            run_analysis(
                "Voice Analysis",
                analyze_voice,
                audio_bytes=uploaded_audio.getvalue(),
                mime_type=uploaded_audio.type,
            )


# =========================================================
# 13. ANALYSIS HISTORY
# =========================================================

elif selected_page == "Analysis History":

    st.markdown(
        '<div class="page-eyebrow">YOUR ACTIVITY</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "◷ Analysis History",
        "Analyses completed during this active application session.",
    )

    history = st.session_state.analysis_history

    if history:

        for item in history:

            st.markdown(
                f"""
                <div class="history-item">

                    <div class="history-icon">🛡️</div>

                    <div class="history-details">
                        <strong>{item['module']}</strong>
                        <small>{item['time']}</small>
                    </div>

                    <span class="history-status">
                        Completed
                    </span>

                </div>
                """,
                unsafe_allow_html=True,
            )

        if st.button("Clear Session History"):
            st.session_state.analysis_history = []
            st.rerun()

    else:
        st.info(
            "No analysis history is available in this session."
        )


# =========================================================
# 14. SAFETY TIPS
# =========================================================

elif selected_page == "Safety Tips":

    st.markdown(
        '<div class="page-eyebrow">DIGITAL AWARENESS</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "🛡️ Digital Safety Tips",
        "Practical habits to help protect yourself from online fraud.",
    )

    tips = [
        (
            "🔐 Protect your OTP",
            "Never share OTPs, PINs or passwords with anyone.",
        ),
        (
            "🔗 Check website links",
            "Check website addresses before entering personal details.",
        ),
        (
            "💼 Verify job offers",
            "Use company websites and official recruitment channels.",
        ),
        (
            "💳 Avoid advance payments",
            "Be cautious when someone asks for money to secure a job or prize.",
        ),
        (
            "📞 Verify callers",
            "Independently verify a caller before sharing information or transferring money.",
        ),
        (
            "🎁 Beware of prizes",
            "Unexpected lottery and prize messages may be attempts to collect personal information.",
        ),
    ]

    tip_columns = st.columns(2)

    for index, (title, description) in enumerate(tips):

        with tip_columns[index % 2]:

            st.markdown(
                f"""
                <div class="feature-card">

                    <div class="feature-icon">🟢</div>

                    <h3>{title}</h3>

                    <p>{description}</p>

                </div>
                """,
                unsafe_allow_html=True,
            )


# =========================================================
# 15. ABOUT
# =========================================================

elif selected_page == "About":

    st.markdown(
        '<div class="page-eyebrow">ABOUT THE PROJECT</div>',
        unsafe_allow_html=True,
    )

    section_heading(
        "🛡️ About JeevShield AI",
        "Multimodal AI-powered scam detection "
        "and digital safety assistant.",
    )

    st.markdown(
        """
        <div class="feature-card">

            <h3>Our Purpose</h3>

            <p>
                JeevShield AI helps users examine suspicious digital
                communications and recognise possible scam indicators.
            </p>

            <h3>Technology</h3>

            <p>
                Python · Streamlit · Google Gemini API
            </p>

            <h3>Analysis Modules</h3>

            <p>
                Message · Screenshot · Link · Job Scam · Voice Analysis
            </p>

            <h3>Important Notice</h3>

            <p>
                AI analysis is an aid, not proof of fraud or safety.
                Verify important information through official sources.
            </p>

        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 16. FOOTER
# =========================================================

st.markdown(
    """
    <div class="app-footer">

        <div class="footer-brand">
            Jeev<span>Shield</span> AI 🛡️
        </div>

        <div class="footer-description">
            Multimodal AI-Powered Scam Detection
            &amp; Digital Safety Assistant
        </div>

        <div class="footer-note">
            STAY ALERT · THINK BEFORE YOU CLICK · STAY SAFE
        </div>

    </div>
    """,
    unsafe_allow_html=True,
)
