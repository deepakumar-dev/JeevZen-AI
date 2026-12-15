
import streamlit as st
from PIL import Image
from datetime import datetime
from collections import Counter
from textwrap import dedent
import json
import re
import html
import io

from database.db import (
    initialize_database,
    save_analysis as save_analysis_to_db,
    get_analysis_history,
    get_dashboard_stats,
    search_analysis_history,
)

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
    translate_report,
)

from utils.pdf_generator import generate_pdf_report
from services.url_security import inspect_url


# =====================================================
# 1. PAGE CONFIGURATION AND DATABASE
# =====================================================

st.set_page_config(
    page_title="JeevShield AI | AI Scam Detection & Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    initialize_database()
except Exception as error:
    st.error("Unable to initialize the JeevShield database.")
    st.exception(error)
    st.stop()


# =====================================================
# 2. SESSION STATE
# =====================================================

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []

if "latest_analysis" not in st.session_state:
    st.session_state.latest_analysis = None

if "latest_url_security" not in st.session_state:
    st.session_state.latest_url_security = None


def go_to(page):
    st.session_state.current_page = page


# =====================================================
# 3. HTML RENDERING
# =====================================================

def render_html(content):
    st.html(dedent(content))


def safe_html(value):
    return html.escape(str(value))


# =====================================================
# INPUT VALIDATION AND UPLOAD SAFETY
# =====================================================

MAX_TEXT_CHARS = 15000
MAX_URL_CHARS = 2048
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
MAX_AUDIO_BYTES = 15 * 1024 * 1024


def validate_text_input(value, label="Input", max_chars=MAX_TEXT_CHARS):
    """Validate user-provided text before sending it to the AI service."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Please enter {label.lower()} first.")
    if len(value) > max_chars:
        raise ValueError(
            f"{label} is too long. Maximum allowed length is {max_chars:,} characters."
        )
    if "\\x00" in value:
        raise ValueError(f"{label} contains an invalid character.")
    return value.strip()


def load_validated_image(uploaded_file):
    """Validate image size, format and dimensions before decoding it."""
    if uploaded_file is None:
        raise ValueError("Please upload a screenshot.")

    image_bytes = uploaded_file.getvalue()
    if not image_bytes:
        raise ValueError("The uploaded image is empty.")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Image is too large. Maximum allowed size is 8 MB.")

    try:
        with Image.open(io.BytesIO(image_bytes)) as probe:
            if probe.format not in {"PNG", "JPEG", "WEBP"}:
                raise ValueError("Only PNG, JPG, JPEG and WEBP images are supported.")
            width, height = probe.size
            if width <= 0 or height <= 0:
                raise ValueError("The image dimensions are invalid.")
            if width * height > MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions are too large. Maximum is 20 megapixels.")
            probe.verify()

        with Image.open(io.BytesIO(image_bytes)) as source:
            return source.convert("RGB")

    except ValueError:
        raise
    except Exception as error:
        raise ValueError("The uploaded file is not a valid supported image.") from error


def validate_audio_upload(uploaded_file):
    """Validate audio upload size and accepted content type."""
    if uploaded_file is None:
        raise ValueError("Please upload an audio recording.")

    audio_bytes = uploaded_file.getvalue()
    if not audio_bytes:
        raise ValueError("The uploaded audio file is empty.")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise ValueError("Audio file is too large. Maximum allowed size is 15 MB.")

    allowed_types = {
        "audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav",
        "audio/aac", "audio/ogg", "audio/flac", "audio/mp4",
        "audio/aiff", "audio/x-m4a", "application/octet-stream",
    }
    mime_type = (uploaded_file.type or "").lower().strip()
    if mime_type not in allowed_types:
        raise ValueError(
            "Unsupported audio content type. Please upload MP3, WAV, AAC, OGG, FLAC or M4A."
        )

    return audio_bytes, mime_type if mime_type != "application/octet-stream" else "audio/mp4"


# =====================================================
# 4. LOAD CSS
# =====================================================

def load_css():
    try:
        with open(
            "assets/style.css",
            "r",
            encoding="utf-8"
        ) as file:
            css = file.read()

        st.html(f"<style>{css}</style>")

    except FileNotFoundError:
        st.warning(
            "assets/style.css was not found. "
            "The application will use Streamlit default styling."
        )


load_css()


# =====================================================
# 4A. STREAMLIT HEADER AND ANALYSIS UI STYLING
# =====================================================

st.markdown("""
<style>

/* Remove Streamlit's top header, toolbar and Deploy control */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
#MainMenu,
footer {
    display: none !important;
    visibility: hidden !important;
}

/* Recover the space previously used by the header */
[data-testid="stAppViewBlockContainer"],
[data-testid="stMainBlockContainer"] {
    padding-top: 1.1rem !important;
}

/* Main risk assessment card */
.js-analysis-shell {
    position: relative;
    overflow: hidden;
    border: 1px solid rgba(255,90,125,.42);
    border-radius: 22px;
    padding: clamp(18px, 3vw, 30px);
    margin: 16px 0 20px;
    background:
        radial-gradient(
            circle at 92% 4%,
            rgba(239,62,75,.19),
            transparent 32%
        ),
        linear-gradient(
            135deg,
            #251923 0%,
            #191d2d 58%,
            #20283a 100%
        );
    box-shadow: 0 14px 38px rgba(0,0,0,.28);
}

.js-analysis-topline {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 12px;
}

.js-shield-icon {
    font-size: 20px;
}

.js-analysis-kicker {
    color: #bac7d8;
    font-size: .70rem;
    font-weight: 850;
    letter-spacing: .13em;
    text-transform: uppercase;
}

.js-analysis-title {
    color: #fff;
    font-size: clamp(1.35rem, 2.5vw, 1.9rem);
    font-weight: 850;
    line-height: 1.25;
    margin: 0 0 16px;
    overflow-wrap: anywhere;
}

.js-risk-row {
    margin: 8px 0 18px;
}

.js-risk-pill {
    display: inline-flex;
    align-items: center;
    padding: 8px 14px;
    border-radius: 999px;
    font-size: .78rem;
    font-weight: 900;
    letter-spacing: .035em;
    border: 1px solid currentColor;
}

.js-risk-low {
    color: #35dfa0;
    background: rgba(53,223,160,.12);
}

.js-risk-medium {
    color: #ffd166;
    background: rgba(255,209,102,.12);
}

.js-risk-high {
    color: #ff9b50;
    background: rgba(255,155,80,.13);
}

.js-risk-critical {
    color: #ff6573;
    background: rgba(255,83,99,.15);
}

.js-risk-inconclusive,
.js-risk-unknown {
    color: #bdc8d8;
    background: rgba(189,200,216,.10);
}

.js-score-section {
    padding: 16px 18px;
    border: 1px solid rgba(255,255,255,.09);
    border-radius: 16px;
    background: rgba(255,255,255,.045);
}

.js-score-label {
    color: #c5cede;
    font-size: .75rem;
    font-weight: 850;
    letter-spacing: .10em;
}

.js-score-number {
    color: #fff;
    font-size: clamp(2rem, 4vw, 2.8rem);
    font-weight: 900;
    line-height: 1.25;
    margin: 5px 0 12px;
    overflow-wrap: anywhere;
}

.js-score-track {
    width: 100%;
    height: 11px;
    border-radius: 99px;
    overflow: hidden;
    background: rgba(255,255,255,.13);
}

.js-score-fill {
    height: 100%;
    border-radius: 99px;
    transition: width .4s ease;
}

.js-verdict-card {
    margin-top: 16px;
    padding: 17px 18px;
    border-left: 4px solid #ff5968;
    border-radius: 12px;
    background: rgba(255,255,255,.055);
}

.js-verdict-heading {
    color: #fff;
    font-size: .95rem;
    font-weight: 850;
    margin-bottom: 8px;
}

.js-verdict {
    color: #edf1f8;
    font-size: .97rem;
    line-height: 1.85;
    overflow-wrap: anywhere;
    white-space: normal;
    word-break: normal;
}

.js-analysis-note {
    color: #aebbd0;
    font-size: .77rem;
    line-height: 1.7;
    margin-top: 16px;
}

/* Tamil text font fallbacks */
.js-analysis-shell {
    font-family:
        "Noto Sans Tamil",
        "Nirmala UI",
        "Latha",
        sans-serif;
}

/* Improve the full-report expander */
div[data-testid="stExpander"] {
    border: 1px solid rgba(255,255,255,.12);
    border-radius: 14px;
}

/* Responsive layout */
@media (max-width: 640px) {
    .js-analysis-shell {
        padding: 17px;
        border-radius: 16px;
    }

    .js-analysis-title {
        font-size: 1.35rem;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 5. COMMON FUNCTIONS
# =====================================================

def section_heading(title, description=""):
    render_html(f"""
        <div class="section-heading">
            {safe_html(title)}
        </div>

        <div class="section-description">
            {safe_html(description)}
        </div>
    """)


def save_session_analysis(module):
    st.session_state.analysis_history.insert(
        0,
        {
            "module": module,
            "time": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
        },
    )

    st.session_state.analysis_history = (
        st.session_state.analysis_history[:20]
    )


# =====================================================
# 5A. RISK SCORE EXTRACTION
# =====================================================

def extract_risk_score(report):
    """Extract an explicitly stated risk score from the AI report."""

    text = str(report)

    patterns = [
        r"(?:RISK\s*SCORE|அபாய\s*மதிப்பெண்|ஆபத்து\s*மதிப்பெண்)"
        r"\s*[:：\-]?\s*(\d{1,3})\s*/\s*100",

        r"(?:SCORE|மதிப்பெண்)"
        r"\s*[:：\-]?\s*(\d{1,3})\s*/\s*100",

        r"\b(\d{1,3})\s*/\s*100\b",
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if match:
            score = int(match.group(1))

            if 0 <= score <= 100:
                return score

    return None


# =====================================================
# 5B. RISK LEVEL EXTRACTION
# =====================================================

def extract_risk_level(report):
    """Extract English or Tamil risk labels."""

    text = str(report)

    english_pattern = (
        r"(?:RISK\s*LEVEL|THREAT\s*LEVEL|SECURITY\s*LEVEL)"
        r"\s*[:：\-*]*\s*"
        r"(LOW|MEDIUM|HIGH|CRITICAL|INCONCLUSIVE)\b"
    )

    match = re.search(
        english_pattern,
        text,
        flags=re.IGNORECASE
    )

    if match:
        return match.group(1).upper()

    tamil_patterns = [
        (
            r"(?:அபாய\s*நிலை|ஆபத்து\s*நிலை)"
            r"\s*[:：\-]?\s*மிக\s*அதிக",
            "CRITICAL"
        ),
        (
            r"(?:அபாய\s*நிலை|ஆபத்து\s*நிலை)"
            r"\s*[:：\-]?\s*குறைந்த",
            "LOW"
        ),
        (
            r"(?:அபாய\s*நிலை|ஆபத்து\s*நிலை)"
            r"\s*[:：\-]?\s*மிதமான",
            "MEDIUM"
        ),
        (
            r"(?:அபாய\s*நிலை|ஆபத்து\s*நிலை)"
            r"\s*[:：\-]?\s*அதிக",
            "HIGH"
        ),
        (
            r"(?:அபாய\s*நிலை|ஆபத்து\s*நிலை)"
            r"\s*[:：\-]?\s*தெளிவற்ற",
            "INCONCLUSIVE"
        ),
    ]

    for pattern, level in tamil_patterns:
        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        ):
            return level

    # Derive a display category only when the AI
    # explicitly supplied a numerical score.
    score = extract_risk_score(text)

    if score is not None:

        if score >= 80:
            return "CRITICAL"

        if score >= 60:
            return "HIGH"

        if score >= 35:
            return "MEDIUM"

        return "LOW"

    return "Not available"


# =====================================================
# 5C. VERDICT EXTRACTION
# =====================================================

def extract_verdict(report):
    """Extract the verdict in English or Tamil."""

    text = str(report)

    patterns = [
        (
            r"(?:FINAL\s*VERDICT|AI\s*VERDICT)"
            r"\s*[:：\-]*\s*"
            r"(.*?)(?=\n\s*(?:#{1,3}\s*)?"
            r"(?:RISK\s*SCORE|RISK\s*LEVEL|"
            r"WARNING\s*SIGNS|RECOMMENDED\s*SAFETY|"
            r"RECOMMENDATIONS)|\Z)"
        ),
        (
            r"(?:இறுதி\s*முடிவு|AI\s*முடிவு|முடிவு)"
            r"\s*[:：\-]*\s*"
            r"(.*?)(?=\n\s*\d+[\.\)]|\Z)"
        ),
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:

            verdict = match.group(1).strip()

            if verdict:
                return verdict[:1200]

    return "See the complete AI analysis below."


# =====================================================
# 5D. PERMANENT ANALYSIS STORAGE
# =====================================================

def save_permanent_analysis(module, result):
    """Save the complete AI report permanently in SQLite."""

    save_analysis_to_db(
        module=module,
        input_summary=(
            f"{module} analysis "
            "(original input not stored)"
        ),
        risk_level=extract_risk_level(result),
        verdict=extract_verdict(result),
        result=str(result),
    )


# =====================================================
# 5E. LANGUAGE DETECTION
# =====================================================

def detect_report_language(report):
    """Detect Tamil characters in a report."""

    if re.search(
        r"[\u0B80-\u0BFF]",
        str(report)
    ):
        return "Tamil"

    return "English"


# =====================================================
# 5F. REDESIGNED ANALYSIS RESULT DISPLAY
# =====================================================

def display_analysis_result(
    report,
    module,
    language="English"
):
    """Display risk score, risk level and verdict."""

    score = extract_risk_score(report)
    risk_level = extract_risk_level(report)
    verdict = extract_verdict(report)

    tamil = str(language).lower().startswith("tamil")

    labels = {
        "title": (
            "பாதுகாப்பு ஆய்வு முடிவு"
            if tamil else "Security Assessment"
        ),
        "score": (
            "அபாய மதிப்பெண்"
            if tamil else "RISK SCORE"
        ),
        "level": (
            "அபாய நிலை"
            if tamil else "RISK LEVEL"
        ),
        "verdict": (
            "AI முடிவு"
            if tamil else "AI VERDICT"
        ),
        "unavailable": (
            "கிடைக்கவில்லை"
            if tamil else "Not available"
        ),
        "language": (
            "பகுப்பாய்வு மொழி"
            if tamil else "Analysis language"
        ),
        "full_report": (
            "முழுமையான AI பகுப்பாய்வைப் படிக்கவும்"
            if tamil else "Read Complete AI Analysis"
        ),
        "notice": (
            "இந்த AI மதிப்பீடு உதவிக்காக மட்டுமே. "
            "முக்கியமான தகவல்களை அதிகாரப்பூர்வமாக சரிபார்க்கவும்."
            if tamil else
            "AI assessment is an aid, not proof. "
            "Verify important claims independently."
        ),
    }

    risk_labels = {
        "LOW": (
            "குறைந்த அபாயம்"
            if tamil else "LOW RISK"
        ),
        "MEDIUM": (
            "மிதமான அபாயம்"
            if tamil else "MEDIUM RISK"
        ),
        "HIGH": (
            "அதிக அபாயம்"
            if tamil else "HIGH RISK"
        ),
        "CRITICAL": (
            "மிக அதிக அபாயம்"
            if tamil else "CRITICAL RISK"
        ),
        "INCONCLUSIVE": (
            "தெளிவற்றது"
            if tamil else "INCONCLUSIVE"
        ),
        "Not available": labels["unavailable"],
    }

    colors = {
        "LOW": "#20c997",
        "MEDIUM": "#f4c542",
        "HIGH": "#ff963b",
        "CRITICAL": "#ff4d5e",
        "INCONCLUSIVE": "#9aa9bd",
        "Not available": "#9aa9bd",
    }

    classes = {
        "LOW": "js-risk-low",
        "MEDIUM": "js-risk-medium",
        "HIGH": "js-risk-high",
        "CRITICAL": "js-risk-critical",
        "INCONCLUSIVE": "js-risk-inconclusive",
        "Not available": "js-risk-unknown",
    }

    color = colors.get(
        risk_level,
        colors["Not available"]
    )

    css_class = classes.get(
        risk_level,
        "js-risk-unknown"
    )

    if score is None:

        score_display = labels["unavailable"]
        score_bar = ""

    else:

        score_display = f"{score}/100"

        score_bar = f"""
            <div class="js-score-track"
                 role="img"
                 aria-label="{score} out of 100">

                <div class="js-score-fill"
                     style="width:{score}%; background:{color};">
                </div>

            </div>
        """

    safe_module = safe_html(module)
    safe_title = safe_html(labels["title"])
    safe_score_label = safe_html(labels["score"])
    safe_level_label = safe_html(labels["level"])
    safe_verdict_label = safe_html(labels["verdict"])

    safe_risk_label = safe_html(
        risk_labels.get(
            risk_level,
            risk_level
        )
    )

    safe_score = safe_html(score_display)

    safe_verdict = safe_html(
        verdict
    ).replace("\n", "<br>")

    safe_language = safe_html(language)
    safe_language_label = safe_html(labels["language"])
    safe_notice = safe_html(labels["notice"])

    render_html(f"""
        <div class="js-analysis-shell">

            <div class="js-analysis-topline">

                <span class="js-shield-icon">🛡️</span>

                <span class="js-analysis-kicker">
                    JEEVSHIELD AI · {safe_title}
                </span>

            </div>

            <div class="js-analysis-title">
                {safe_module}
            </div>

            <div class="js-risk-row">

                <span class="js-risk-pill {css_class}">
                    {safe_level_label}: {safe_risk_label}
                </span>

            </div>

            <div class="js-score-section">

                <div class="js-score-label">
                    {safe_score_label}
                </div>

                <div class="js-score-number">
                    {safe_score}
                </div>

                {score_bar}

            </div>

            <div class="js-verdict-card">

                <div class="js-verdict-heading">
                    {safe_verdict_label}
                </div>

                <div class="js-verdict">
                    {safe_verdict}
                </div>

            </div>

            <div class="js-analysis-note">
                {safe_language_label}: {safe_language}<br>
                {safe_notice}
            </div>

        </div>
    """)

    with st.expander(
        f"📋 {labels['full_report']}",
        expanded=False
    ):
        st.markdown(report)


# =====================================================
# 5G. LOCAL URL SECURITY BREAKDOWN
# =====================================================

def display_url_security_breakdown(security_result, language="English"):
    """Display local URL structure checks and their severity breakdown."""
    if not security_result:
        return

    tamil = str(language).lower().startswith("tamil")
    labels = {
        "title": "URL பாதுகாப்பு விவரம்" if tamil else "URL Threat Breakdown",
        "high": "அதிக அபாயம்" if tamil else "High",
        "medium": "மிதமான அபாயம்" if tamil else "Medium",
        "low": "குறைந்த அபாயம்" if tamil else "Low",
        "host": "டொமைன் பெயர்" if tamil else "Hostname",
        "scheme": "நெறிமுறை" if tamil else "Scheme",
        "port": "போர்ட்" if tamil else "Port",
        "indicators": "கண்டறியப்பட்ட குறியீடுகள்" if tamil else "Detected indicators",
        "checks": "செய்யப்பட்ட சரிபார்ப்புகள்" if tamil else "Checks performed",
        "details": "கூடுதல் குறிப்புகள்" if tamil else "Additional observations",
        "limits": "வரம்புகள்" if tamil else "Limitations",
        "none": "குறிப்பிடத்தக்க சந்தேகக் குறியீடுகள் எதுவும் கண்டறியப்படவில்லை." if tamil else "No basic suspicious URL patterns were detected.",
        "notice": "இது URL அமைப்பை மட்டும் ஆய்வு செய்கிறது. இணையதளத்தின் பாதுகாப்பை உறுதிப்படுத்தாது." if tamil else "This checks URL structure only. It does not certify that the website is safe.",
    }

    counts = security_result.get("severity_counts", {})
    st.markdown(f"### {labels['title']}")
    c1, c2, c3 = st.columns(3)
    c1.metric(f"🔴 {labels['high']}", counts.get("high", 0))
    c2.metric(f"🟠 {labels['medium']}", counts.get("medium", 0))
    c3.metric(f"🟡 {labels['low']}", counts.get("low", 0))

    info1, info2, info3 = st.columns([2, 1, 1])
    info1.markdown(f"**{labels['host']}:** `{security_result.get('hostname') or '—'}`")
    info2.markdown(f"**{labels['scheme']}:** {security_result.get('scheme') or '—'}")
    info3.markdown(f"**{labels['port']}:** {security_result.get('port') or 'Default / not specified'}")

    indicators = security_result.get("indicators", [])
    st.markdown(f"#### {labels['indicators']} ({len(indicators)})")
    if indicators:
        for item in indicators:
            severity = str(item.get("severity", "low")).lower()
            icon = {"high": "🔴", "medium": "🟠", "low": "🟡"}.get(severity, "ℹ️")
            st.markdown(f"{icon} **{severity.upper()}** — {item.get('message', '')}")
    else:
        st.success(labels["none"])

    details = security_result.get("details", [])
    if details:
        with st.expander(labels["details"], expanded=True):
            for detail in details:
                st.write(f"• {detail}")

    checks = security_result.get("checks_performed", [])
    with st.expander(f"{labels['checks']} ({len(checks)})"):
        for check in checks:
            st.write(f"✓ {check}")

    limitations = security_result.get("limitations", [])
    with st.expander(labels["limits"]):
        for limitation in limitations:
            st.write(f"• {limitation}")

    st.info(labels["notice"])


# =====================================================
# 6. PDF DOWNLOAD FUNCTION
# =====================================================

def display_pdf_download(
    report,
    module,
    key_suffix="latest",
    source_language=None,
    url_security_result=None,
):
    """Prepare a PDF and preserve its download button after Streamlit reruns.

    For Link Analysis, include the local URL security inspection data
    in the exported PDF. Other modules continue using the same interface.
    """

    language_key = f"pdf_language_{key_suffix}"
    prepared_key = f"prepared_pdf_{key_suffix}"

    pdf_language = st.selectbox(
        "Choose PDF report language",
        ["English", "Tamil"],
        key=language_key,
    )

    if source_language not in {"English", "Tamil"}:
        source_language = detect_report_language(report)

    security_signature = json.dumps(
        url_security_result,
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    ) if url_security_result is not None else ""

    report_signature = str(
        hash((str(report), module, security_signature))
    )

    prepare_clicked = st.button(
        f"Prepare {pdf_language} PDF",
        key=f"prepare_pdf_{key_suffix}",
        use_container_width=True,
        type="primary",
    )

    if prepare_clicked:
        try:
            with st.spinner(f"Preparing your {pdf_language} PDF..."):
                pdf_report = translate_report(
                    report=report,
                    source_language=source_language,
                    target_language=pdf_language,
                )

                pdf_bytes = generate_pdf_report(
                    report_text=pdf_report,
                    module_name=module,
                    pdf_language=pdf_language,
                    url_security_result=(
                        url_security_result
                        if module == "Link Analysis"
                        else None
                    ),
                )

            if hasattr(pdf_bytes, "getvalue"):
                pdf_bytes = pdf_bytes.getvalue()

            if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
                raise ValueError("The generated PDF is empty or invalid.")

            if not pdf_bytes.startswith(b"%PDF"):
                raise ValueError("The generated file is not a valid PDF.")

            safe_module = re.sub(r"[^A-Za-z0-9_-]+", "_", module)

            prepared = {
                "data": pdf_bytes,
                "language": pdf_language,
                "filename": (
                    f"JeevShield_AI_{safe_module}_"
                    f"{pdf_language}_Report.pdf"
                ),
                "report_signature": report_signature,
            }

            st.session_state[prepared_key] = prepared
            st.success(
                f"{pdf_language} PDF is ready. Click the download button below."
            )

        except Exception as error:
            st.session_state[prepared_key] = None
            st.error("Unable to generate the PDF report.")
            st.exception(error)
            return

    # Re-read the prepared PDF after the button-triggered rerun.
    prepared = st.session_state.get(prepared_key)

    if (
        prepared
        and prepared.get("language") == pdf_language
        and prepared.get("report_signature") == report_signature
    ):
        st.download_button(
            label=f"⬇️ Download {pdf_language} PDF Report",
            data=prepared["data"],
            file_name=prepared["filename"],
            mime="application/pdf",
            key=f"download_pdf_{key_suffix}_{pdf_language}",
            use_container_width=True,
        )
    elif prepared:
        st.info(
            "The selected language or report has changed. "
            "Click Prepare PDF to create the updated report."
        )


# =====================================================
# 7. RUN ANALYSIS FUNCTION
# =====================================================

def run_analysis(
    module,
    function,
    *args,
    language="English",
    **kwargs,
):
    """Run selected analysis and save its result in session state."""

    try:

        language = (
            language or "English"
        ).strip().title()

        if language not in {"English", "Tamil"}:

            st.error(
                "Unsupported language. Please select English or Tamil."
            )

            return

        with st.spinner(
            f"JeevShield AI is analysing {module.lower()}..."
        ):

            result = function(
                *args,
                language=language,
                **kwargs,
            )

        if not result or not str(result).strip():

            st.warning(
                "The AI returned an empty response. Please try again."
            )

            return

        result = str(result)

        save_session_analysis(module)

        try:

            save_permanent_analysis(
                module,
                result
            )

            # Keep dashboard and history fresh after a new analysis is saved.
            load_database_history.clear()
            load_dashboard_analytics.clear()
            load_filtered_history.clear()

            st.success(
                "Analysis completed and saved successfully."
            )

        except Exception as db_error:

            st.warning(
                "Analysis completed, but database saving failed."
            )

            st.error(str(db_error))

        st.session_state.latest_analysis = {
            "module": module,
            "result": result,
            "language": language,
            "time": datetime.now().strftime(
                "%d %b %Y, %I:%M %p"
            ),
        }

        st.session_state["prepared_pdf_latest"] = None

    except Exception as error:

        st.error(
            f"Unable to analyse {module.lower()}."
        )

        st.exception(error)


# =====================================================
# 8. DATABASE HISTORY HELPER
# =====================================================

@st.cache_data(ttl=20, show_spinner=False)
def load_database_history(limit=100):
    """Cache recent SQLite history to make page reruns faster."""

    try:
        return get_analysis_history(limit=limit)

    except Exception as error:

        st.error(
            "Unable to retrieve analysis history from SQLite."
        )

        st.exception(error)

        return []


@st.cache_data(ttl=30, show_spinner=False)
def load_dashboard_analytics(days=7):
    """Cache dashboard aggregates instead of recalculating them on every rerun."""
    return get_dashboard_stats(days=days)


@st.cache_data(ttl=20, show_spinner=False)
def load_filtered_history(search_text="", module="All", risk_level="All", limit=2000):
    """Cache identical history searches while users navigate or rerun the page."""
    return search_analysis_history(
        search_text=search_text,
        module=module,
        risk_level=risk_level,
        limit=limit,
    )


def get_saved_report(item):
    """Read the saved report from supported database fields."""

    saved_result = (
        item.get("result_json")
        or item.get("result")
        or item.get("report")
    )

    if not saved_result:
        return "No saved report is available."

    try:

        decoded_result = json.loads(saved_result)

        if isinstance(decoded_result, (dict, list)):

            return json.dumps(
                decoded_result,
                ensure_ascii=False,
                indent=2,
            )

        return str(decoded_result)

    except (json.JSONDecodeError, TypeError):

        return str(saved_result)


# =====================================================
# 9. SIDEBAR NAVIGATION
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

    render_html("""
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
    """)

    selected_page = st.radio(
        "Main navigation",
        pages,
        key="current_page",
        label_visibility="collapsed",
    )

    render_html("""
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
    """)


# =====================================================
# 10. DASHBOARD — PROFESSIONAL OVERVIEW
# =====================================================

# Dashboard-specific visual system. This does not alter the About page.
st.markdown("""
<style>
.dashboard-hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    padding: 34px 36px;
    border-radius: 24px;
    border: 1px solid rgba(255,255,255,.13);
    background:
        radial-gradient(ellipse at 76% 52%, rgba(255,0,72,.58) 0%, rgba(255,0,72,.22) 24%, transparent 48%),
        radial-gradient(ellipse at 82% 48%, rgba(255,48,130,.30) 0%, transparent 58%),
        linear-gradient(120deg, #111820 0%, #151b25 48%, #101923 100%);
    box-shadow: 0 0 22px rgba(255,25,95,.42), 0 0 58px rgba(255,0,72,.24), inset 0 0 30px rgba(255,40,100,.10);
    min-height: 250px;
}
.dashboard-hero::before,
.dashboard-hero::after {
    content: "";
    position: absolute;
    z-index: -1;
    pointer-events: none;
    width: 420px;
    height: 170px;
    right: -52px;
    top: 30px;
    border: 2px solid rgba(255, 35, 105, .88);
    border-radius: 50%;
    transform: rotate(-13deg);
    box-shadow: 0 0 12px rgba(255, 25, 100, .82), inset 0 0 18px rgba(255, 25, 100, .20);
}
.dashboard-hero::after {
    width: 490px;
    height: 220px;
    right: -88px;
    top: 4px;
    border-color: rgba(255, 75, 145, .55);
    transform: rotate(-13deg);
    box-shadow: 0 0 18px rgba(255, 25, 100, .48);
}
.dashboard-kicker { color:#00ed69; font-size:.72rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
.dashboard-title { color:#fff; font-size:clamp(2.2rem,4vw,3.4rem); font-weight:900; line-height:1.08; margin:14px 0 10px; }
.dashboard-title span { color:#00ed69; }
.dashboard-subtitle { color:#f4f6fb; font-size:1.08rem; font-weight:650; margin-bottom:10px; }
.dashboard-copy { color:#bdc7d7; font-size:.94rem; line-height:1.75; max-width:700px; }
.dashboard-chip-row { display:flex; flex-wrap:wrap; gap:9px; margin-top:22px; }
.dashboard-chip { border:1px solid rgba(255,45,120,.72); background:rgba(255,35,115,.13); color:#ffffff; border-radius:999px; padding:7px 12px; font-size:.76rem; font-weight:700; }
.dashboard-shield-wrap { display:flex; height:245px; align-items:center; justify-content:center; }
.dashboard-shield { width:142px; height:164px; display:flex; align-items:center; justify-content:center; clip-path:polygon(50% 0%,91% 16%,87% 66%,50% 100%,13% 66%,9% 16%); border:0; background:linear-gradient(145deg,#f04452,#a91e39); filter:drop-shadow(0 12px 24px rgba(239,55,75,.28)); }
.dashboard-shield-inner { width:128px; height:150px; clip-path:polygon(50% 0%,91% 16%,87% 66%,50% 100%,13% 66%,9% 16%); background:linear-gradient(145deg,#271018,#09090c); display:flex; align-items:center; justify-content:center; color:#00ed69; font-size:4.2rem; font-weight:900; }
.dashboard-section-title { color:#ffffff; font-size:1.04rem; font-weight:850; margin:0 0 4px; text-shadow:0 0 12px rgba(255,45,125,.55); }
.dashboard-section-copy { color:#d6e0ea; font-size:.78rem; margin-bottom:0; }
.dashboard-module-card { position:relative; overflow:hidden; height:100%; min-height:168px; border-radius:18px; padding:19px; border:1.5px solid rgba(255,45,115,.88); background:radial-gradient(ellipse at 100% 0%,rgba(255,35,105,.30),transparent 52%),linear-gradient(145deg,rgba(0,255,145,.17),rgba(255,35,120,.15) 52%,rgba(17,24,32,.92)); box-shadow:0 0 15px rgba(255,35,105,.24),0 0 10px rgba(0,255,145,.13),inset 0 0 22px rgba(255,35,120,.10); transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease; }
.dashboard-module-card::before { content:""; position:absolute; width:150px; height:150px; right:-72px; top:-82px; border:1px solid rgba(255,70,145,.65); border-radius:50%; box-shadow:0 0 14px rgba(255,35,105,.38),0 0 0 12px rgba(255,35,105,.045),0 0 0 25px rgba(0,255,145,.035); pointer-events:none; }
.dashboard-module-card::after { content:""; position:absolute; left:18px; right:18px; bottom:0; height:2px; background:linear-gradient(90deg,#ff245f,#ff68a6,#00ff91); box-shadow:0 0 10px rgba(255,35,105,.7); }
.dashboard-module-card:hover { transform:translateY(-4px); border-color:#ff2d73; box-shadow:0 0 24px rgba(255,45,115,.38),0 0 16px rgba(0,255,145,.18); }
.dashboard-module-icon { width:42px; height:42px; border-radius:13px; display:flex; align-items:center; justify-content:center; background:rgba(0,255,145,.20); border:1px solid rgba(0,255,145,.62); box-shadow:0 0 12px rgba(0,255,145,.25); font-size:1.35rem; margin-bottom:13px; }
.dashboard-module-name { color:#f5f7fb; font-size:1rem; font-weight:800; margin-bottom:7px; }
.dashboard-module-desc { color:#b6c0cf; font-size:.8rem; line-height:1.55; min-height:48px; }
.dashboard-panel { border:1px solid rgba(255,255,255,.11); border-radius:18px; padding:18px; background:rgba(255,255,255,.045); min-height:100%; }
.dashboard-panel-title { color:#f6f8fb; font-weight:850; font-size:1rem; margin-bottom:14px; }
.dashboard-stat-label { color:#aeb9c9; font-size:.75rem; font-weight:700; }
.dashboard-stat-value { color:#fff; font-size:1.75rem; font-weight:900; margin-top:5px; }
.dashboard-small-note { color:#aeb9c9; font-size:.76rem; line-height:1.55; }
.dashboard-tip { padding:10px 0; border-bottom:1px solid rgba(255,255,255,.08); color:#dce3ed; font-size:.82rem; line-height:1.5; }
.dashboard-tip:last-child { border-bottom:0; }
 .dashboard-hero-full {
    width:100%;
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:24px;
    box-sizing:border-box;
}
.dashboard-hero-content { position:relative; z-index:2; flex:1 1 auto; min-width:0; }
.dashboard-hero-shield {
    position:relative;
    z-index:2;
    flex:0 0 190px;
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    padding:8px 4px;
    border-left:0;
}
.dashboard-shield-wrap { height:185px; width:100%; }
.dashboard-shield { filter:drop-shadow(0 0 12px rgba(255,35,105,.72)) drop-shadow(0 0 20px rgba(0,255,145,.18)); }
.dashboard-shield-inner { background:linear-gradient(145deg,#171d28,#0b1018); color:#00ff91; text-shadow:0 0 18px rgba(0,255,145,.8); }
.dashboard-shield-caption { text-align:center; color:#f6f8fb; font-size:.66rem; font-weight:850; letter-spacing:.12em; text-shadow:0 0 10px rgba(255,45,115,.65); }
@media (max-width:760px) {
    .dashboard-hero-full { gap:8px; padding:24px 20px; }
    .dashboard-hero-shield { flex-basis:112px; border-left:0; }
    .dashboard-shield-wrap { height:140px; }
    .dashboard-shield { transform:scale(.78); }
}
@media (max-width:520px) {
    .dashboard-hero-full { flex-direction:column; align-items:flex-start; }
    .dashboard-hero-shield { align-self:center; width:100%; }
    .dashboard-shield-wrap { height:125px; }
}
</style>
""", unsafe_allow_html=True)

if selected_page == "Dashboard":

    render_html("""
        <div class="dashboard-hero dashboard-hero-full">
            <div class="dashboard-hero-content">
                <div class="dashboard-kicker">● YOUR DIGITAL SAFETY WORKSPACE</div>
                <h1 class="dashboard-title">JeevShield <span>AI</span></h1>
                <div class="dashboard-subtitle">
    AI-Powered Scam Detection &amp; Digital Safety Assistant
</div>
<div class="dashboard-copy">
    JeevShield AI helps you identify and understand potential online scams,
    phishing links, suspicious SMS and WhatsApp messages, fake job offers,
    screenshots and voice recordings. Get AI-assisted security analysis
    and practical safety recommendations in English and Tamil.
</div>
                <div class="dashboard-chip-row">
                    <span class="dashboard-chip">🛡️ AI-assisted protection</span>
                    <span class="dashboard-chip">⚡ Five analysis modules</span>
                    <span class="dashboard-chip">🌐 English &amp; Tamil</span>
                    <span class="dashboard-chip">📄 PDF reports</span>
                </div>
            </div>
            <div class="dashboard-hero-shield">
                <div class="dashboard-shield-wrap">
                    <div class="dashboard-shield">
                        <div class="dashboard-shield-inner">✓</div>
                    </div>
                </div>
                <div class="dashboard-shield-caption">PAUSE · CHECK · PROTECT</div>
            </div>
        </div>
    """)

    render_html("""
        <div class="dashboard-security-heading">
            <div class="dashboard-security-heading-glow"></div>
            <div class="dashboard-section-title">Start a security check</div>
            <div class="dashboard-section-copy">Choose the type of content you want JeevShield AI to inspect.</div>
        </div>
    """)

    modules = [
        {"name": "Message Analysis", "icon": "💬", "description": "Inspect SMS, WhatsApp messages, emails and suspicious text."},
        {"name": "Screenshot Analysis", "icon": "▧", "description": "Review screenshots of chats, payment alerts and online offers."},
        {"name": "Link Analysis", "icon": "🔗", "description": "Check URL structure for common phishing and suspicious patterns."},
        {"name": "Job Scam Analysis", "icon": "💼", "description": "Review recruitment messages, job offers and payment requests."},
        {"name": "Voice Analysis", "icon": "🎙️", "description": "Examine uploaded audio for suspicious spoken requests or claims."},
    ]

    module_rows = [modules[:3], modules[3:]]
    for row_index, row_modules in enumerate(module_rows):
        cols = st.columns(3, gap="medium")
        for index, module in enumerate(row_modules):
            with cols[index]:
                render_html(f"""
                    <div class="dashboard-module-card module-card-{row_index * 3 + index}">
                        <div class="dashboard-module-icon">{module['icon']}</div>
                        <div class="dashboard-module-name">{safe_html(module['name'])}</div>
                        <div class="dashboard-module-desc">{safe_html(module['description'])}</div>
                    </div>
                """)
                st.button(
                    "Open analysis →",
                    key=f"professional_module_{row_index}_{index}",
                    use_container_width=True,
                    on_click=go_to,
                    args=(module["name"],),
                )

    st.markdown("---")
    history = load_database_history(limit=100)
    counts = Counter(item.get("module", "Unknown") for item in history)

    render_html("""
        <div class="dashboard-section-title">Your activity overview</div>
        <div class="dashboard-section-copy">A quick view of saved analysis activity on this device.</div>
    """)

    stat_cols = st.columns(4, gap="medium")
    stat_values = [
        ("TOTAL ANALYSES", len(history), "📊", "activity-total"),
        ("MESSAGE CHECKS", counts.get("Message Analysis", 0), "💬", "activity-message"),
        ("LINK CHECKS", counts.get("Link Analysis", 0), "🔗", "activity-link"),
        ("JOB OFFER CHECKS", counts.get("Job Scam Analysis", 0), "💼", "activity-job"),
    ]
    for col, (label, value, icon, card_class) in zip(stat_cols, stat_values):
        with col:
            render_html(f"""
                <div class="dashboard-panel activity-stat-card {card_class}">
                    <div class="activity-stat-icon">{icon}</div>
                    <div class="dashboard-stat-label">{label}</div>
                    <div class="dashboard-stat-value">{value}</div>
                    <div class="dashboard-small-note">Saved in your local analysis history</div>
                    <div class="activity-stat-line"></div>
                </div>
            """)

    recent_col, tips_col = st.columns([1.25, 1], gap="large")

    with recent_col:
        render_html('<div class="dashboard-panel"><div class="dashboard-panel-title">◷ Recent analyses</div>')
        if history:
            for item in history[:5]:
                module_name = safe_html(item.get("module", "Unknown"))
                created_at = safe_html(item.get("created_at", "Date unavailable"))
                render_html(f"""
                    <div class="dashboard-tip">
                        <strong>🛡️ {module_name}</strong><br>
                        <span style="color:#9eabbc;font-size:.75rem;">{created_at}</span>
                    </div>
                """)
        else:
            render_html('<div class="dashboard-small-note">Your completed analyses will appear here.</div>')
        render_html("</div>")

    with tips_col:
        render_html("""
            <div class="dashboard-panel">
                <div class="dashboard-panel-title">🛡️ Essential safety reminders</div>
                <div class="dashboard-tip">🔐 Never share OTPs, PINs or passwords.</div>
                <div class="dashboard-tip">🔗 Check website addresses before entering personal details.</div>
                <div class="dashboard-tip">💼 Verify job offers through official company channels.</div>
                <div class="dashboard-tip">💳 Do not pay fees to secure a job, prize or loan.</div>
                <div class="dashboard-tip">📞 Verify callers independently before transferring money.</div>
            </div>
        """)

    st.markdown("---")
    render_html("""
        <div class="security-analytics-heading">
            <div class="security-analytics-heading-title">📈 Security Analytics</div>
            <div class="security-analytics-heading-copy">
                Database-backed trends from your saved JeevShield AI analyses.
            </div>
        </div>
    """)

    try:
        dashboard_stats = load_dashboard_analytics(days=7)
    except Exception as error:
        dashboard_stats = None
        st.error("Unable to load dashboard analytics.")
        st.exception(error)

    if dashboard_stats is not None:
        total_analyses = dashboard_stats.get("total_analyses", 0)
        risk_counts = dashboard_stats.get("risk_counts", {})
        module_counts = dashboard_stats.get("module_counts", {})
        daily_trend = dashboard_stats.get("daily_trend", [])

        high_count = risk_counts.get("HIGH", 0) + risk_counts.get("CRITICAL", 0)
        medium_count = risk_counts.get("MEDIUM", 0)
        low_count = risk_counts.get("LOW", 0)
        other_count = sum(
            count for level, count in risk_counts.items()
            if level not in {"HIGH", "CRITICAL", "MEDIUM", "LOW"}
        )

        metric_columns = st.columns(5, gap="small")
        analytics_metrics = [
            ("TOTAL ANALYSES", total_analyses, "📊", "metric-total"),
            ("HIGH / CRITICAL", high_count, "🚨", "metric-high"),
            ("MEDIUM RISK", medium_count, "⚠️", "metric-medium"),
            ("LOW RISK", low_count, "🛡️", "metric-low"),
            ("OTHER / UNKNOWN", other_count, "❔", "metric-other"),
        ]
        for metric_col, (metric_label, metric_value, metric_icon, metric_class) in zip(metric_columns, analytics_metrics):
            with metric_col:
                render_html(f"""
                    <div class="analytics-metric-card {metric_class}">
                        <div class="analytics-metric-top"><span>{metric_icon}</span><span>{metric_label}</span></div>
                        <div class="analytics-metric-value">{metric_value}</div>
                        <div class="analytics-metric-foot">Saved analysis records</div>
                    </div>
                """)

        chart_left, chart_right = st.columns(2, gap="large")
        with chart_left:
            st.markdown("#### Risk Distribution")
            ordered_risks = {
                label: risk_counts.get(label, 0)
                for label in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INCONCLUSIVE", "UNKNOWN", "NOT AVAILABLE")
                if risk_counts.get(label, 0) > 0
            }
            if ordered_risks:
                risk_chart_data = [
                    {"Risk level": label, "Analyses": int(value)}
                    for label, value in ordered_risks.items()
                ]
                donut_spec = {
                    "mark": {"type": "arc", "innerRadius": 62, "outerRadius": 112, "stroke": "#17191f", "strokeWidth": 2},
                    "encoding": {
                        "theta": {"field": "Analyses", "type": "quantitative"},
                        "color": {
                            "field": "Risk level",
                            "type": "nominal",
                            "scale": {
                                "domain": ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INCONCLUSIVE", "UNKNOWN", "NOT AVAILABLE"],
                                "range": ["#ff315b", "#ff667f", "#ffb347", "#00ed8a", "#9b8cff", "#8b98a8", "#657080"]
                            },
                            "legend": {"orient": "bottom", "labelColor": "#f1f3f7", "titleColor": "#f1f3f7"}
                        },
                        "tooltip": [
                            {"field": "Risk level", "type": "nominal"},
                            {"field": "Analyses", "type": "quantitative"}
                        ]
                    },
                    "view": {"stroke": None},
                    "background": "transparent",
                    "width": "container",
                    "height": 260,
                    "data": {"values": risk_chart_data}
                }
                st.vega_lite_chart(donut_spec, use_container_width=True)
                with st.expander("View risk counts as a bar chart"):
                    st.bar_chart(ordered_risks)
            else:
                st.info("Risk-level statistics will appear after analyses are saved.")

        with chart_right:
            st.markdown("#### Module Usage")
            if module_counts:
                st.bar_chart(module_counts)
            else:
                st.info("Module statistics will appear after analyses are saved.")

        st.markdown("#### Analysis Activity — Last 7 Days")
        if daily_trend:
            trend_data = {item["date"]: item["total"] for item in daily_trend}
            st.line_chart(trend_data)
        else:
            st.info("Daily activity will appear after analyses are saved.")

        st.caption(
            "Analytics are calculated from saved SQLite records. Risk labels are extracted "
            "from each AI report and may be unavailable when a report does not contain "
            "a recognised risk label."
        )


# =====================================================
# 11. MESSAGE ANALYSIS
# =====================================================

elif selected_page == "Message Analysis":

    render_html(
        '<div class="page-eyebrow">TEXT SECURITY</div>'
    )

    section_heading(
        "💬 Message Analysis",
        "Check suspicious SMS, WhatsApp messages and other communications.",
    )

    message = st.text_area(
        "Enter suspicious message",
        placeholder="Paste your suspicious message here...",
        height=190,
        max_chars=MAX_TEXT_CHARS,
        key="message_input",
    )

    analysis_language = st.selectbox(
        "Choose analysis language",
        ["English", "Tamil"],
        key="message_analysis_language",
    )

    if st.button(
        "🛡 Analyse Message",
        type="primary",
        use_container_width=True,
        key="analyse_message_button",
    ):

        if not message.strip():

            st.warning(
                "Please enter a message first."
            )

        else:
            try:
                clean_message = validate_text_input(message, "Message")
                run_analysis(
                    "Message Analysis",
                    analyze_message,
                    clean_message,
                    language=analysis_language,
                )
            except ValueError as error:
                st.error(str(error))


# =====================================================
# 12. SCREENSHOT ANALYSIS
# =====================================================

elif selected_page == "Screenshot Analysis":

    render_html(
        '<div class="page-eyebrow">IMAGE SECURITY</div>'
    )

    section_heading(
        "▧ Screenshot Analysis",
        "Upload a suspicious SMS, conversation, payment notification or job offer.",
    )

    uploaded_image = st.file_uploader(
        "Upload screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        key="screenshot_upload",
    )

    if uploaded_image is not None:

        try:

            image = load_validated_image(uploaded_image)

            st.image(
                image,
                caption="Uploaded screenshot",
                use_container_width=True,
            )

            analysis_language = st.selectbox(
                "Choose analysis language",
                ["English", "Tamil"],
                key="screenshot_analysis_language",
            )

            if st.button(
                "🛡 Analyse Screenshot",
                type="primary",
                use_container_width=True,
                key="analyse_screenshot_button",
            ):

                run_analysis(
                    "Screenshot Analysis",
                    analyze_screenshot,
                    image,
                    language=analysis_language,
                )

        except Exception as error:

            st.error(str(error))


# =====================================================
# 13. LINK ANALYSIS
# =====================================================

elif selected_page == "Link Analysis":

    render_html(
        '<div class="page-eyebrow">URL SECURITY</div>'
    )

    section_heading(
        "🔗 Link Analysis",
        "Examine a suspicious URL for possible phishing indicators.",
    )

    url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com",
        max_chars=MAX_URL_CHARS,
        key="link_input",
    )

    st.warning(
        "The application analyses the URL text. "
        "It does not open or visit the website."
    )

    analysis_language = st.selectbox(
        "Choose analysis language",
        ["English", "Tamil"],
        key="link_analysis_language",
    )

    if st.button(
        "🛡 Analyse Link",
        type="primary",
        use_container_width=True,
        key="analyse_link_button",
    ):
        if not url.strip():
            st.warning("Please enter a URL first.")
        else:
            try:
                clean_url = validate_text_input(
                    url,
                    "URL",
                    max_chars=MAX_URL_CHARS,
                )
                # Run local, deterministic URL checks before the Gemini report.
                security_result = inspect_url(clean_url)
                st.session_state.latest_url_security = {
                    "url": clean_url,
                    "result": security_result,
                    "language": analysis_language,
                }
                run_analysis(
                    "Link Analysis",
                    analyze_link,
                    clean_url,
                    language=analysis_language,
                )
            except ValueError as error:
                st.session_state.latest_url_security = None
                st.error(str(error))
            except Exception as error:
                st.session_state.latest_url_security = None
                st.error("Unable to inspect this URL.")
                st.exception(error)


# =====================================================
# 14. JOB SCAM ANALYSIS
# =====================================================

elif selected_page == "Job Scam Analysis":

    render_html(
        '<div class="page-eyebrow">RECRUITMENT SECURITY</div>'
    )

    section_heading(
        "💼 Job Scam Analysis",
        "Review suspicious job offers, recruiter messages and fee requests.",
    )

    job_message = st.text_area(
        "Enter job offer or recruitment message",
        placeholder="Paste the job offer or recruiter message here...",
        height=210,
        max_chars=MAX_TEXT_CHARS,
        key="job_input",
    )

    st.info(
        "This checks recruitment-related warning signs. "
        "It does not independently verify a company's identity."
    )

    analysis_language = st.selectbox(
        "Choose analysis language",
        ["English", "Tamil"],
        key="job_analysis_language",
    )

    if st.button(
        "🛡 Analyse Job Offer",
        type="primary",
        use_container_width=True,
        key="analyse_job_button",
    ):

        if not job_message.strip():

            st.warning(
                "Please enter a job offer or recruitment message."
            )

        else:
            try:
                clean_job_message = validate_text_input(
                    job_message,
                    "Job offer message",
                )
                run_analysis(
                    "Job Scam Analysis",
                    analyze_job_offer,
                    clean_job_message,
                    language=analysis_language,
                )
            except ValueError as error:
                st.error(str(error))


# =====================================================
# 15. VOICE ANALYSIS
# =====================================================

elif selected_page == "Voice Analysis":

    render_html(
        '<div class="page-eyebrow">AUDIO SECURITY</div>'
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

        try:
            audio_bytes, validated_mime_type = validate_audio_upload(uploaded_audio)
            st.audio(audio_bytes, format=validated_mime_type)

        except ValueError as error:
            st.error(str(error))
            audio_bytes = None
            validated_mime_type = None

        analysis_language = st.selectbox(
            "Choose analysis language",
            ["English", "Tamil"],
            key="voice_analysis_language",
        )

        if st.button(
            "🛡 Analyse Voice Recording",
            type="primary",
            use_container_width=True,
            key="analyse_voice_button",
        ):

            if audio_bytes is not None and validated_mime_type is not None:
                run_analysis(
                    "Voice Analysis",
                    analyze_voice,
                    audio_bytes=audio_bytes,
                    mime_type=validated_mime_type,
                    language=analysis_language,
                )


# =====================================================
# 16. ANALYSIS HISTORY
# =====================================================

elif selected_page == "Analysis History":

    render_html(
        '<div class="page-eyebrow">YOUR ACTIVITY</div>'
    )

    section_heading(
        "◷ Analysis History",
        "Search, filter and reopen reports saved in your JeevShield database.",
    )

    # Load available filter choices from the saved database records.
    all_history = load_database_history(limit=2000)

    available_modules = sorted({
        str(item.get("module") or "Unknown")
        for item in all_history
    })

    available_risks = sorted({
        str(item.get("risk_level") or "UNKNOWN").strip().upper()
        for item in all_history
    })

    filter_col1, filter_col2, filter_col3 = st.columns([2, 1, 1])

    with filter_col1:
        history_search = st.text_input(
            "Search saved reports",
            placeholder="Search module, verdict or report content...",
            key="history_search_text",
        )

    with filter_col2:
        selected_module_filter = st.selectbox(
            "Analysis module",
            ["All"] + available_modules,
            key="history_module_filter",
        )

    with filter_col3:
        selected_risk_filter = st.selectbox(
            "Risk level",
            ["All"] + available_risks,
            key="history_risk_filter",
        )

    try:
        history = load_filtered_history(
            search_text=history_search,
            module=selected_module_filter,
            risk_level=selected_risk_filter,
            limit=2000,
        )
    except Exception as error:
        history = []
        st.error("Unable to search analysis history.")
        st.exception(error)

    st.caption(
        f"Showing {len(history)} matching record(s). "
        "Search includes saved report text and verdicts."
    )

    if history:

        for index, item in enumerate(history):

            module_name = item.get(
                "module",
                "Unknown"
            )

            created_at = item.get(
                "created_at",
                "Date unavailable"
            )

            risk_label = item.get("risk_level") or "Not available"

            with st.expander(
                f"{module_name} · {risk_label} · {created_at}"
            ):

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:
                    st.write("**Module:**", module_name)
                    st.write("**Date:**", created_at)

                with detail_col2:
                    st.write("**Risk Level:**", risk_label)
                    st.write(
                        "**Record ID:**",
                        item.get("id", "Not available"),
                    )

                st.write(
                    "**Verdict:**",
                    item.get("verdict") or "Not available"
                )

                st.write(
                    "**Input Summary:**",
                    item.get("input_summary") or "Not available"
                )

                saved_report = get_saved_report(item)
                saved_language = detect_report_language(saved_report)

                display_analysis_result(
                    report=saved_report,
                    module=module_name,
                    language=saved_language,
                )

                display_pdf_download(
                    report=saved_report,
                    module=module_name,
                    key_suffix=f"history_{item.get('id', index)}",
                    source_language=saved_language,
                )

    elif all_history:
        st.info(
            "No records match these search and filter settings. "
            "Try another keyword or select All filters."
        )

    else:
        st.info(
            "No saved analysis records found yet. "
            "Complete an analysis and it will appear here."
        )


# =====================================================
# 17. SAFETY TIPS — INTERACTIVE DIGITAL SAFETY CENTRE
# =====================================================

elif selected_page == "Safety Tips":

    render_html('<div class="page-eyebrow">DIGITAL AWARENESS CENTRE</div>')

    render_html("""
        <section class="safety-hero">
            <div class="safety-hero-copy">
                <div class="safety-kicker">JEEVSHIELD AI · STAY ONE STEP AHEAD</div>
                <h1>Make every <span>click safer.</span></h1>
                <p>Explore practical guidance, recognise common warning signs and build safer digital habits.</p>
                <div class="safety-hero-tags">
                    <span>🛡️ Prevention</span><span>🔎 Awareness</span><span>✅ Safer decisions</span>
                </div>
            </div>
            <div class="safety-hero-mark">🛡️</div>
        </section>
    """)

    section_heading(
        "Explore safety topics",
        "Choose a topic to see warning signs, practical actions and what to avoid.",
    )

    safety_topics = {
        "All topics": [
            ("🔐", "OTP & PIN protection", "Never share OTPs, UPI PINs, passwords or card security codes. Banks and legitimate support staff should not ask you to disclose them.", "A caller says your bank account will be blocked unless you read out an OTP.", "End the call. Contact your bank using the number in its official app or on your card.", "Sharing an OTP or PIN; installing an app at a caller's request."),
            ("🔗", "Suspicious links & phishing", "Check the full domain before opening a link or entering information. A padlock or HTTPS alone does not prove a site is genuine.", "A message claims you must verify a parcel, bank account or reward through an unfamiliar link.", "Open the organisation's official app or type its known website address yourself.", "Shortened links, misspelled domains and urgent requests for credentials."),
            ("💼", "Job & recruitment scams", "Verify the employer, recruiter and vacancy through the organisation's official careers page.", "A recruiter offers guaranteed selection but asks for registration, interview or training fees.", "Contact the company through contact details published on its official website.", "Advance fees, unrealistic salary promises and interviews only through unofficial accounts."),
            ("💳", "UPI & payment safety", "A UPI PIN is used to authorise a payment, not to receive money. Review the recipient and amount before approving.", "Someone sends a collect request and says you must enter your PIN to receive a refund.", "Decline unexpected collect requests and verify refunds through the official payment app.", "Unknown collect requests, screen-sharing requests and pressure to act immediately."),
            ("📞", "Impersonation & social engineering", "Do not trust a caller's identity based only on their display name, profile photo or claimed authority.", "A caller pretends to be police, a courier, a bank employee or a family member in an emergency.", "Hang up and independently call the person or organisation using a trusted number.", "Threats, secrecy, urgency and requests to transfer money or reveal personal details."),
            ("🎁", "Prize, loan & refund traps", "Treat unexpected prizes, instant loans and refunds with caution, especially when a fee or sensitive information is requested.", "A message says you won a prize but must pay a processing charge first.", "Verify the offer with the named organisation through its official channel; do not pay to claim an unexpected prize.", "Upfront charges, requests for identity documents and guaranteed returns."),
        ],
        "OTP & PIN": [],
        "Links & phishing": [],
        "Job scams": [],
        "UPI & payments": [],
        "Impersonation": [],
        "Prizes & refunds": [],
    }
    topic_map = {
        "OTP & PIN": "🔐",
        "Links & phishing": "🔗",
        "Job scams": "💼",
        "UPI & payments": "💳",
        "Impersonation": "📞",
        "Prizes & refunds": "🎁",
    }
    topic_category = {
        "🔐": "OTP & PIN",
        "🔗": "Links & phishing",
        "💼": "Job scams",
        "💳": "UPI & payments",
        "📞": "Impersonation",
        "🎁": "Prizes & refunds",
    }
    selected_safety_topic = st.selectbox(
        "Filter by topic",
        ["All topics", "OTP & PIN", "Links & phishing", "Job scams",
         "UPI & payments", "Impersonation", "Prizes & refunds"],
        key="safety_topic_filter",
    )

    all_safety_cards = safety_topics["All topics"]
    visible_safety_cards = [
        card for card in all_safety_cards
        if selected_safety_topic == "All topics"
        or topic_category[card[0]] == selected_safety_topic
    ]

    safety_cols = st.columns(2, gap="medium")
    for idx, (icon, title, detail, example, action, warning) in enumerate(visible_safety_cards):
        with safety_cols[idx % 2]:
            render_html(f"""
                <article class="safety-topic-card">
                    <div class="safety-topic-icon">{icon}</div>
                    <div class="safety-topic-label">{safe_html(topic_category[icon])}</div>
                    <h3>{safe_html(title)}</h3>
                    <p>{safe_html(detail)}</p>
                </article>
            """)
            with st.expander(f"Explore: {title}", expanded=False):
                st.markdown("**Real-world example**")
                st.write(example)
                st.markdown("**Safer action**")
                st.success(action)
                st.markdown("**Warning signs to notice**")
                st.warning(warning)

    st.markdown("---")
    section_heading(
        "Quick knowledge check",
        "Try these short scenarios to check your understanding. Your answers are checked locally.",
    )

    quiz_questions = [
        {
            "question": "A caller asks you to share an OTP to stop your bank account from being blocked. What should you do?",
            "options": ["Share it quickly", "End the call and contact the bank through an official channel", "Forward it to a friend"],
            "answer": "End the call and contact the bank through an official channel",
            "why": "Never disclose an OTP. Contact your bank independently using a trusted official channel.",
        },
        {
            "question": "A UPI collect request arrives unexpectedly. What does entering your UPI PIN do?",
            "options": ["It may authorise a payment", "It verifies your identity to receive money", "It automatically cancels the request"],
            "answer": "It may authorise a payment",
            "why": "A UPI PIN authorises a transaction. Do not enter it for an unexpected collect request.",
        },
        {
            "question": "A recruiter promises a job after you pay a registration fee. What is the safest next step?",
            "options": ["Pay immediately", "Share your banking password", "Verify the vacancy through the company's official careers channel"],
            "answer": "Verify the vacancy through the company's official careers channel",
            "why": "Verify the employer and vacancy independently, and be cautious about advance fees.",
        },
    ]

    if "safety_quiz_answers" not in st.session_state:
        st.session_state.safety_quiz_answers = {}
    quiz_score = 0
    for q_index, question in enumerate(quiz_questions):
        st.markdown(f"**Question {q_index + 1} of {len(quiz_questions)}**")
        st.write(question["question"])
        answer = st.radio(
            f"Choose your answer — question {q_index + 1}",
            question["options"],
            key=f"safety_quiz_{q_index}",
            index=None,
        )
        if answer:
            st.session_state.safety_quiz_answers[q_index] = answer
            if answer == question["answer"]:
                quiz_score += 1
                st.success("Correct. " + question["why"])
            else:
                st.info("Not quite. " + question["why"])

    answered_count = len(st.session_state.safety_quiz_answers)
    st.progress(answered_count / len(quiz_questions), text=f"{answered_count} of {len(quiz_questions)} questions answered")
    if answered_count == len(quiz_questions):
        st.metric("Your knowledge check score", f"{quiz_score} / {len(quiz_questions)}")
        if quiz_score == len(quiz_questions):
            st.success("Excellent. You recognised all three safer actions.")
        else:
            st.info("Review the explanations above and try the questions again.")

    st.markdown("---")
    section_heading(
        "Your personal safety checklist",
        "Tick the habits you already follow. This checklist is for awareness and is not a security certification.",
    )
    checklist_items = [
        "I never share OTPs, PINs or passwords.",
        "I verify links and website domains before entering details.",
        "I check job offers through official company channels.",
        "I review UPI requests before approving payments.",
        "I independently verify urgent calls and messages.",
    ]
    completed_safety = 0
    checklist_cols = st.columns(2)
    for idx, item in enumerate(checklist_items):
        with checklist_cols[idx % 2]:
            if st.checkbox(item, key=f"safety_check_{idx}"):
                completed_safety += 1
    st.progress(completed_safety / len(checklist_items), text=f"{completed_safety} of {len(checklist_items)} safety habits checked")
    st.caption("If you believe you have lost money to cyber fraud in India, contact your bank immediately and report it through the official cybercrime reporting channels.")


# =====================================================
# 18. ABOUT — PROJECT SHOWCASE
# =====================================================

elif selected_page == "About":

    render_html("""
        <section class="about-hero">
            <div class="about-hero-copy">
                <div class="about-kicker">THE PROJECT · JEEVSHIELD AI</div>
                <h1>Digital safety, <span>made clearer.</span></h1>
                <p>A multimodal AI-powered scam detection and digital safety assistant designed to help people examine suspicious digital content and understand safer next steps.</p>
                <div class="about-badges">
                    <span>🛡️ AI-assisted analysis</span>
                    <span>🌐 English & Tamil</span>
                    <span>📄 PDF reports</span>
                </div>
            </div>
            <div class="about-hero-shield">🛡️</div>
        </section>
    """)

    section_heading(
        "Why JeevShield AI exists",
        "A practical awareness tool for everyday digital interactions.",
    )
    render_html("""
        <div class="about-purpose-grid">
            <article class="about-purpose-card">
                <div class="about-card-icon">🎯</div>
                <h3>Our purpose</h3>
                <p>Help users examine suspicious messages, screenshots, links, job offers and voice recordings, identify visible warning signs, and consider safer next steps.</p>
            </article>
            <article class="about-purpose-card">
                <div class="about-card-icon">🤝</div>
                <h3>Who it supports</h3>
                <p>Students, job seekers, working professionals, business owners, senior citizens and anyone who wants to make more informed digital decisions.</p>
            </article>
            <article class="about-purpose-card">
                <div class="about-card-icon">⚖️</div>
                <h3>Responsible analysis</h3>
                <p>AI findings are guidance, not proof. The application communicates uncertainty and encourages independent verification through official sources.</p>
            </article>
        </div>
    """)

    section_heading(
        "Five ways to examine suspicious content",
        "Each module focuses on a different type of digital content.",
    )
    about_modules = [
        ("💬", "Message analysis", "Review suspicious SMS, WhatsApp messages, emails and copied text."),
        ("🖼️", "Screenshot analysis", "Extract and examine visible text from uploaded screenshots."),
        ("🔗", "Link analysis", "Inspect URL structure for common suspicious and phishing indicators."),
        ("💼", "Job scam analysis", "Review recruitment offers, job claims and requests for payment."),
        ("🎙️", "Voice analysis", "Examine uploaded audio for suspicious spoken requests or claims."),
    ]
    about_cols = st.columns(3, gap="medium")
    for idx, (icon, title, description) in enumerate(about_modules):
        with about_cols[idx % 3]:
            render_html(f"""
                <article class="about-module-card">
                    <div class="about-card-icon">{icon}</div>
                    <h3>{safe_html(title)}</h3>
                    <p>{safe_html(description)}</p>
                    <div class="about-card-accent"></div>
                </article>
            """)

    section_heading(
        "How the platform works",
        "A simple, transparent workflow from input to informed action.",
    )
    workflow = [
        ("01", "Choose a module", "Select the type of message, image, URL, job offer or audio you want to examine."),
        ("02", "Submit content", "Enter text or upload a supported file for analysis."),
        ("03", "Review findings", "Read the AI explanation, risk indicators and stated limitations."),
        ("04", "Choose safer next steps", "Use the recommendations and verify important claims independently."),
        ("05", "Keep a report", "Where available, save analysis history and prepare a PDF report."),
    ]
    for step, title, description in workflow:
        render_html(f"""
            <div class="about-workflow-step">
                <div class="about-step-number">{step}</div>
                <div><h3>{safe_html(title)}</h3><p>{safe_html(description)}</p></div>
            </div>
        """)

    with st.expander("Important limitations and responsible use", expanded=False):
        st.write(
            "JeevShield AI provides AI-assisted guidance and basic URL structure checks. "
            "It does not guarantee that a message, caller, file or website is safe or fraudulent. "
            "A URL structure check does not visit the website or provide live domain reputation. "
            "Do not use an AI result as the sole basis for financial, legal or emergency decisions. "
            "Verify important claims with the relevant organisation through independently obtained official contact details."
        )

    render_html("""
        <section class="about-developer about-developer-featured">
            <div class="about-developer-mark">DK</div>
            <div class="about-developer-details">
                <div class="about-developer-label">PROJECT DEVELOPER</div>
                <h2>Deepa Kumar M</h2>
                <p>Creator of JeevShield AI · Digital Safety &amp; AI Project</p>
            </div>
            <div class="about-developer-shield">🛡️</div>
        </section>
    """)


# =====================================================
# 19. DISPLAY LATEST ANALYSIS AND PDF CONTROLS
# =====================================================

analysis_pages = {
    "Message Analysis",
    "Screenshot Analysis",
    "Link Analysis",
    "Job Scam Analysis",
    "Voice Analysis",
}

latest = st.session_state.get("latest_analysis")

if (
    selected_page in analysis_pages
    and latest
    and latest.get("module") == selected_page
):
    if selected_page == "Link Analysis":
        saved_url_security = st.session_state.get("latest_url_security")
        if saved_url_security and saved_url_security.get("url") == st.session_state.get("link_input", "").strip():
            display_url_security_breakdown(
                saved_url_security.get("result"),
                language=latest.get("language", "English"),
            )
            st.markdown("---")

    display_analysis_result(
        report=latest["result"],
        module=latest["module"],
        language=latest.get("language", "English"),
    )

    st.markdown("---")
    st.markdown("### 📄 Export Your Analysis")

    st.caption(
        "Choose your preferred language, prepare your PDF, "
        "and download your analysis report."
    )

    latest_url_security_result = None

    if selected_page == "Link Analysis":
        saved_url_security = st.session_state.get("latest_url_security")

        if (
            saved_url_security
            and saved_url_security.get("url")
            == st.session_state.get("link_input", "").strip()
        ):
            latest_url_security_result = saved_url_security.get("result")

    display_pdf_download(
        report=latest["result"],
        module=latest["module"],
        key_suffix="latest",
        source_language=latest.get("language", "English"),
        url_security_result=latest_url_security_result,
    )


# =====================================================
# 20. FOOTER
# =====================================================

render_html("""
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

        <div style="margin-top:6px;font-size:10px;letter-spacing:.04em;color:rgba(220,225,235,.55);">
            Developed by Deepa Kumar M
        </div>

    </div>
""")
