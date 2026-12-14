
import os
import re
import uuid
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

# =====================================================
# JEEVSHIELD AI CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TAMIL_FONT_PATH = os.path.join(
    BASE_DIR,
    "assets",
    "fonts",
    "NotoSansTamil-Regular.ttf"
)

FONT_REGISTERED = False

RED = colors.HexColor("#E53935")
GREEN = colors.HexColor("#159957")
DARK = colors.HexColor("#18332D")
TEXT = colors.HexColor("#263238")
MUTED = colors.HexColor("#68746F")
LIGHT_BG = colors.HexColor("#F5F8F6")
LIGHT_GREEN = colors.HexColor("#EAF5EE")
LIGHT_RED = colors.HexColor("#FCEDEC")
BORDER = colors.HexColor("#DCE6DF")
LIGHT_YELLOW = colors.HexColor("#FFF5DF")


# =====================================================
# LANGUAGE SUPPORT
# =====================================================

def normalise_language(language):

    language = (language or "English").strip().title()

    if language not in {"English", "Tamil"}:
        raise ValueError("PDF language must be English or Tamil.")

    return language


def register_tamil_font():
    """
    Register Noto Sans Tamil with ReportLab HarfBuzz shaping.
    Install uharfbuzz for proper Tamil glyph shaping.
    """

    global FONT_REGISTERED

    if FONT_REGISTERED:
        return True

    if not os.path.exists(TAMIL_FONT_PATH):
        raise FileNotFoundError(
            "Tamil font not found. Place NotoSansTamil-Regular.ttf "
            "inside assets/fonts/."
        )

    try:
        import uharfbuzz  # noqa: F401

    except ImportError as error:
        raise RuntimeError(
            "Tamil PDF shaping requires uharfbuzz. "
            "Run: python -m pip install uharfbuzz"
        ) from error

    try:
        font = TTFont(
            "JeevShieldTamil",
            TAMIL_FONT_PATH,
            shapable=True,
        )

        pdfmetrics.registerFont(font)
        FONT_REGISTERED = True

        return True

    except Exception as error:
        raise RuntimeError(
            "Unable to register the Tamil font with shaping enabled: "
            f"{error}"
        ) from error


# =====================================================
# PDF LABELS
# =====================================================

def get_pdf_labels(language):

    if language == "Tamil":

        return {
            "title": "பாதுகாப்பு பகுப்பாய்வு அறிக்கை",
            "subtitle": "டிஜிட்டல் பாதுகாப்பு மற்றும் மோசடி கண்டறிதல்",
            "tagline": "எச்சரிக்கையாக இருங்கள். பாதுகாப்பாக இருங்கள்.",
            "priority": "உங்கள் டிஜிட்டல் பாதுகாப்பே எங்கள் முன்னுரிமை.",
            "report_id": "அறிக்கை எண்",
            "module": "பகுப்பாய்வு வகை",
            "generated": "உருவாக்கப்பட்ட தேதி",
            "results": "பகுப்பாய்வு முடிவுகள்",
            "disclaimer_title": "பாதுகாப்பு அறிவிப்பு",
            "disclaimer": (
                "இந்த செயற்கை நுண்ணறிவு அறிக்கை தகவல் வழங்குவதற்காக "
                "மட்டுமே உருவாக்கப்பட்டுள்ளது. இது ஒரு தகவல் பாதுகாப்பானது "
                "அல்லது மோசடியானது என்பதற்கான முழுமையான உத்தரவாதம் அல்ல. "
                "சந்தேகத்திற்கிடமான தகவல்களை அதிகாரப்பூர்வ வழிகளில் "
                "சரிபார்த்த பிறகே நடவடிக்கை எடுக்கவும்."
            ),
            "page": "பக்கம்",
        }

    return {
        "title": "SECURITY ANALYSIS REPORT",
        "subtitle": "DIGITAL SAFETY & SCAM DETECTION",
        "tagline": "Stay Alert. Stay Protected. Stay Secure.",
        "priority": "YOUR DIGITAL SAFETY IS OUR PRIORITY.",
        "report_id": "Report ID",
        "module": "Analysis Module",
        "generated": "Generated On",
        "results": "Analysis Results",
        "disclaimer_title": "Safety Notice",
        "disclaimer": (
            "This AI-generated report is an informational assessment, "
            "not a guarantee that content is safe or fraudulent. "
            "Verify suspicious claims through official channels "
            "before taking action."
        ),
        "page": "Page",
    }


def get_module_name(module_name, language):

    if language != "Tamil":
        return module_name

    translations = {
        "Message Analysis": "செய்தி பகுப்பாய்வு",
        "Screenshot Analysis": "திரைப்பிடிப்பு பகுப்பாய்வு",
        "Link Analysis": "இணைப்பு பகுப்பாய்வு",
        "Job Scam Analysis": "வேலைவாய்ப்பு மோசடி பகுப்பாய்வு",
        "Voice Analysis": "குரல் பகுப்பாய்வு",
    }

    return translations.get(module_name, module_name)


# =====================================================
# TEXT FORMATTING
# =====================================================

def safe_paragraph_text(text):

    text = str(text)

    text = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    text = re.sub(
        r"\*\*(.*?)\*\*",
        r"<b>\1</b>",
        text,
    )

    return text


# =====================================================
# PDF STYLES
# =====================================================

def create_styles(language):

    styles = getSampleStyleSheet()

    if language == "Tamil":

        register_tamil_font()

        body_font = "JeevShieldTamil"
        heading_font = "JeevShieldTamil"
        shaping_enabled = 1

    else:

        body_font = "Helvetica"
        heading_font = "Helvetica-Bold"
        shaping_enabled = 0

    styles.add(ParagraphStyle(
        name="JeevTitle",
        parent=styles["Title"],
        fontName=heading_font,
        fontSize=16,
        leading=29 if language == "Tamil" else 25,
        alignment=TA_CENTER,
        textColor=DARK,
        spaceAfter=8,
        shaping=shaping_enabled,
    ))

    styles.add(ParagraphStyle(
        name="JeevBody",
        parent=styles["BodyText"],
        fontName=body_font,
        fontSize=9 if language == "English" else 10,
        leading=16 if language == "English" else 22,
        alignment=TA_LEFT,
        textColor=TEXT,
        spaceAfter=8,
        shaping=shaping_enabled,
        splitLongWords=1,
    ))

    styles.add(ParagraphStyle(
        name="JeevHeading",
        parent=styles["Heading2"],
        fontName=heading_font,
        fontSize=11,
        leading=23 if language == "Tamil" else 19,
        textColor=GREEN,
        spaceBefore=13,
        spaceAfter=8,
        shaping=shaping_enabled,
        keepWithNext=True,
    ))

    styles.add(ParagraphStyle(
        name="JeevMeta",
        parent=styles["Normal"],
        fontName=body_font,
        fontSize=8,
        leading=19 if language == "Tamil" else 14,
        textColor=TEXT,
        shaping=shaping_enabled,
    ))

    styles.add(ParagraphStyle(
        name="JeevDisclaimer",
        parent=styles["Normal"],
        fontName=body_font,
        fontSize=8,
        leading=19 if language == "Tamil" else 14,
        textColor=MUTED,
        shaping=shaping_enabled,
    ))

    return styles


# =====================================================
# VECTOR SHIELD LOGO
# =====================================================

def draw_shield(canvas, x, y, size=13 * mm):

    canvas.saveState()

    path = canvas.beginPath()

    path.moveTo(x + size * 0.50, y + size)
    path.lineTo(x + size * 0.92, y + size * 0.82)
    path.lineTo(x + size * 0.86, y + size * 0.36)
    path.lineTo(x + size * 0.50, y)
    path.lineTo(x + size * 0.14, y + size * 0.36)
    path.lineTo(x + size * 0.08, y + size * 0.82)

    path.close()

    canvas.setFillColor(LIGHT_GREEN)
    canvas.setStrokeColor(GREEN)
    canvas.setLineWidth(1.8)

    canvas.drawPath(path, fill=1, stroke=1)

    check = canvas.beginPath()

    check.moveTo(x + size * 0.30, y + size * 0.52)
    check.lineTo(x + size * 0.44, y + size * 0.38)
    check.lineTo(x + size * 0.72, y + size * 0.67)

    canvas.setStrokeColor(RED)
    canvas.setLineWidth(2.1)
    canvas.setLineCap(1)

    canvas.drawPath(check, stroke=1, fill=0)

    canvas.restoreState()


# =====================================================
# RED AND GREEN JEEVSHIELD WORDMARK
# =====================================================

def draw_brand_name(canvas, x, y):

    canvas.saveState()

    canvas.setFont("Helvetica-Bold", 21)
    canvas.setFillColor(RED)
    canvas.drawString(x, y, "Jeev")

    x += pdfmetrics.stringWidth(
        "Jeev", "Helvetica-Bold", 21
    )

    canvas.setFillColor(GREEN)
    canvas.drawString(x, y, "Shield")

    x += pdfmetrics.stringWidth(
        "Shield", "Helvetica-Bold", 21
    ) + 5

    canvas.setFillColor(RED)
    canvas.setFont("Helvetica-Bold", 13)
    canvas.drawString(x, y + 2, "AI")

    canvas.restoreState()


# =====================================================
# PAGE HEADER AND FOOTER
# =====================================================

def draw_page_chrome(
    canvas,
    doc,
    report_id,
    labels,
    language,
):

    canvas.saveState()

    page_width, page_height = A4

    canvas.setFillColor(LIGHT_BG)

    canvas.rect(
        0,
        0,
        page_width,
        page_height,
        fill=1,
        stroke=0
    )

    canvas.setFillColor(RED)

    canvas.rect(
        0,
        page_height - 3 * mm,
        page_width / 2,
        3 * mm,
        fill=1,
        stroke=0
    )

    canvas.setFillColor(GREEN)

    canvas.rect(
        page_width / 2,
        page_height - 3 * mm,
        page_width / 2,
        3 * mm,
        fill=1,
        stroke=0
    )

    draw_shield(
        canvas,
        20 * mm,
        page_height - 24 * mm,
        13 * mm,
    )

    draw_brand_name(
        canvas,
        37 * mm,
        page_height - 17 * mm,
    )

    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)

    canvas.drawString(
        37 * mm,
        page_height - 22 * mm,
        "DIGITAL SAFETY & PROTECTION",
    )

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.7)

    canvas.line(
        20 * mm,
        page_height - 29 * mm,
        page_width - 20 * mm,
        page_height - 29 * mm,
    )

    canvas.line(
        20 * mm,
        17 * mm,
        page_width - 20 * mm,
        17 * mm,
    )

    canvas.setFillColor(MUTED)

    if language == "Tamil":

        canvas.setFont("JeevShieldTamil", 8)

        canvas.drawString(
            20 * mm,
            11 * mm,
            f"JeevShield AI | {report_id}",
        )

        canvas.drawRightString(
            page_width - 20 * mm,
            11 * mm,
            f"{labels['page']} {doc.page}",
            shaping=True,
        )

    else:

        canvas.setFont("Helvetica", 7)

        canvas.drawString(
            20 * mm,
            11 * mm,
            f"JeevShield AI | {report_id}",
        )

        canvas.drawRightString(
            page_width - 20 * mm,
            11 * mm,
            f"{labels['page']} {doc.page}",
        )

    canvas.restoreState()


# =====================================================
# REPORT CONTENT
# =====================================================

def add_report_content(story, report_text, styles):

    for line in str(report_text).splitlines():

        cleaned = line.strip()

        if not cleaned:

            story.append(Spacer(1, 3))
            continue

        if cleaned.startswith("#"):

            heading = cleaned.lstrip("#").strip()

            story.append(Paragraph(
                safe_paragraph_text(heading),
                styles["JeevHeading"],
            ))

        elif re.match(
            r"^\d+[.)]\s+.{1,90}$",
            cleaned
        ):

            story.append(Paragraph(
                safe_paragraph_text(cleaned),
                styles["JeevHeading"],
            ))

        elif cleaned.startswith(("- ", "* ", "• ")):

            bullet_text = re.sub(
                r"^[-*•]\s*",
                "",
                cleaned
            )

            story.append(Paragraph(
                "&#8226;&nbsp;" + safe_paragraph_text(bullet_text),
                styles["JeevBody"],
            ))

        else:

            story.append(Paragraph(
                safe_paragraph_text(cleaned),
                styles["JeevBody"],
            ))


# =====================================================
# URL SECURITY BREAKDOWN FOR PDF
# =====================================================

def add_url_security_section(
    story,
    security_result,
    styles,
    language
):
    """
    Add local URL security inspection findings to the PDF.

    The function does not independently verify the URL.
    It displays the results supplied by url_security.py.
    """

    if not isinstance(security_result, dict):
        return

    if language == "Tamil":

        labels = {
            "title": "இணைய முகவரி பாதுகாப்பு விவரங்கள்",
            "hostname": "டொமைன் பெயர்",
            "scheme": "நெறிமுறை",
            "port": "போர்ட்",
            "high": "அதிக ஆபத்து",
            "medium": "நடுத்தர ஆபத்து",
            "low": "குறைந்த ஆபத்து",
            "indicators": "கண்டறியப்பட்ட எச்சரிக்கைகள்",
            "checks": "மேற்கொள்ளப்பட்ட பாதுகாப்பு சோதனைகள்",
            "limitations": "பகுப்பாய்வின் வரம்புகள்",
            "none": "விவரங்கள் எதுவும் இல்லை.",
            "not_available": "கிடைக்கவில்லை",
        }

    else:

        labels = {
            "title": "URL SECURITY BREAKDOWN",
            "hostname": "Hostname",
            "scheme": "URL Scheme",
            "port": "Port",
            "high": "High Risk",
            "medium": "Medium Risk",
            "low": "Low Risk",
            "indicators": "Detected Security Indicators",
            "checks": "Security Checks Performed",
            "limitations": "Analysis Limitations",
            "none": "No details available.",
            "not_available": "Not available",
        }

    hostname = security_result.get(
        "hostname",
        labels["not_available"]
    )

    scheme = security_result.get(
        "scheme",
        labels["not_available"]
    )

    port = security_result.get(
        "port"
    )

    severity_counts = security_result.get(
        "severity_counts",
        {}
    )

    if not isinstance(severity_counts, dict):
        severity_counts = {}

    high_count = severity_counts.get("high", 0)
    medium_count = severity_counts.get("medium", 0)
    low_count = severity_counts.get("low", 0)

    story.append(Spacer(1, 7 * mm))

    story.append(Paragraph(
        safe_paragraph_text(labels["title"]),
        styles["JeevHeading"],
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1.2,
        color=GREEN,
        spaceBefore=1,
        spaceAfter=8,
    ))

    # -------------------------------------------------
    # URL METADATA
    # -------------------------------------------------

    metadata = [
        [labels["hostname"], str(hostname)],
        [labels["scheme"], str(scheme)],
        [
            labels["port"],
            str(port if port is not None else "Default")
        ],
    ]

    metadata_table = Table(
        [
            [
                Paragraph(
                    safe_paragraph_text(row[0]),
                    styles["JeevMeta"],
                ),
                Paragraph(
                    safe_paragraph_text(row[1]),
                    styles["JeevMeta"],
                ),
            ]
            for row in metadata
        ],
        colWidths=[43 * mm, 127 * mm],
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_GREEN),
        ("BACKGROUND", (1, 0), (1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(metadata_table)
    story.append(Spacer(1, 4 * mm))

    # -------------------------------------------------
    # SEVERITY SUMMARY
    # -------------------------------------------------

    severity_data = [[
        Paragraph(
            f"<b>{safe_paragraph_text(labels['high'])}</b><br/>"
            f"<font size='15'>{high_count}</font>",
            styles["JeevMeta"],
        ),
        Paragraph(
            f"<b>{safe_paragraph_text(labels['medium'])}</b><br/>"
            f"<font size='15'>{medium_count}</font>",
            styles["JeevMeta"],
        ),
        Paragraph(
            f"<b>{safe_paragraph_text(labels['low'])}</b><br/>"
            f"<font size='15'>{low_count}</font>",
            styles["JeevMeta"],
        ),
    ]]

    severity_table = Table(
        severity_data,
        colWidths=[
            56.67 * mm,
            56.67 * mm,
            56.66 * mm,
        ],
    )

    severity_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), LIGHT_RED),
        ("BACKGROUND", (1, 0), (1, 0), LIGHT_YELLOW),
        ("BACKGROUND", (2, 0), (2, 0), LIGHT_GREEN),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(severity_table)
    story.append(Spacer(1, 5 * mm))

    # -------------------------------------------------
    # DETECTED SECURITY INDICATORS
    # -------------------------------------------------

    story.append(Paragraph(
        safe_paragraph_text(labels["indicators"]),
        styles["JeevHeading"],
    ))

    indicators = security_result.get(
        "indicators",
        []
    )

    if indicators:

        for item in indicators:

            if isinstance(item, dict):

                message = item.get(
                    "message",
                    ""
                )

                severity = str(
                    item.get("severity", "low")
                ).lower()

            else:

                message = str(item)
                severity = "low"

            if severity == "high":
                marker = "HIGH"

            elif severity == "medium":
                marker = "MEDIUM"

            else:
                marker = "LOW"

            story.append(Paragraph(
                f"<b>[{marker}]</b> "
                f"{safe_paragraph_text(message)}",
                styles["JeevBody"],
            ))

    else:

        story.append(Paragraph(
            safe_paragraph_text(labels["none"]),
            styles["JeevBody"],
        ))

    # -------------------------------------------------
    # SECURITY CHECKS
    # -------------------------------------------------

    story.append(Paragraph(
        safe_paragraph_text(labels["checks"]),
        styles["JeevHeading"],
    ))

    checks = security_result.get(
        "checks_performed",
        []
    )

    if checks:

        for check in checks:

            story.append(Paragraph(
                "&#8226;&nbsp;" + safe_paragraph_text(check),
                styles["JeevBody"],
            ))

    else:

        story.append(Paragraph(
            safe_paragraph_text(labels["none"]),
            styles["JeevBody"],
        ))

    # -------------------------------------------------
    # ANALYSIS LIMITATIONS
    # -------------------------------------------------

    story.append(Paragraph(
        safe_paragraph_text(labels["limitations"]),
        styles["JeevHeading"],
    ))

    limitations = security_result.get(
        "limitations",
        []
    )

    if limitations:

        for limitation in limitations:

            story.append(Paragraph(
                "&#8226;&nbsp;" + safe_paragraph_text(limitation),
                styles["JeevBody"],
            ))

    else:

        story.append(Paragraph(
            safe_paragraph_text(labels["none"]),
            styles["JeevBody"],
        ))


# =====================================================
# MAIN PDF GENERATOR
# =====================================================

def generate_pdf_report(
    report_text: str,
    module_name: str = "Scam Analysis",
    pdf_language: str = "English",
    url_security_result=None,
) -> bytes:
    """
    Generate a complete JeevShield AI PDF report.

    URL security details are optional and are included
    only when url_security_result is supplied for Link Analysis.
    """

    if not report_text or not str(report_text).strip():

        raise ValueError(
            "Cannot generate a PDF from an empty report."
        )

    pdf_language = normalise_language(pdf_language)

    if pdf_language == "Tamil":
        register_tamil_font()

    labels = get_pdf_labels(pdf_language)

    report_id = "JS-" + uuid.uuid4().hex[:10].upper()

    generated_at = datetime.now().strftime(
        "%d-%m-%Y %I:%M %p"
    )

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=35 * mm,
        bottomMargin=25 * mm,
        title="JeevShield AI Security Analysis Report",
        author="JeevShield AI",
    )

    styles = create_styles(pdf_language)

    story = []

    # -------------------------------------------------
    # REPORT TITLE
    # -------------------------------------------------

    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph(
        safe_paragraph_text(labels["title"]),
        styles["JeevTitle"],
    ))

    story.append(Paragraph(
        safe_paragraph_text(labels["subtitle"]),
        styles["JeevMeta"],
    ))

    story.append(Spacer(1, 3 * mm))

    # -------------------------------------------------
    # TAGLINE
    # -------------------------------------------------

    tagline_table = Table(
        [[
            Paragraph(
                f"<b>{safe_paragraph_text(labels['tagline'])}</b><br/>"
                f"{safe_paragraph_text(labels['priority'])}",
                styles["JeevMeta"],
            )
        ]],
        colWidths=[170 * mm],
    )

    tagline_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GREEN),
        ("BOX", (0, 0), (-1, -1), 0.8, GREEN),
        ("LINEBEFORE", (0, 0), (0, -1), 3, RED),
        ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(tagline_table)
    story.append(Spacer(1, 6 * mm))

    # -------------------------------------------------
    # REPORT METADATA
    # -------------------------------------------------

    metadata = [
        [labels["report_id"], report_id],
        [
            labels["module"],
            get_module_name(module_name, pdf_language)
        ],
        [labels["generated"], generated_at],
    ]

    metadata_table = Table(
        [
            [
                Paragraph(
                    safe_paragraph_text(row[0]),
                    styles["JeevMeta"],
                ),
                Paragraph(
                    safe_paragraph_text(row[1]),
                    styles["JeevMeta"],
                ),
            ]
            for row in metadata
        ],
        colWidths=[43 * mm, 127 * mm],
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_GREEN),
        ("BACKGROUND", (1, 0), (1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(metadata_table)
    story.append(Spacer(1, 7 * mm))

    # -------------------------------------------------
    # ANALYSIS RESULTS
    # -------------------------------------------------

    story.append(Paragraph(
        safe_paragraph_text(labels["results"]),
        styles["JeevHeading"],
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1.2,
        color=GREEN,
        spaceBefore=1,
        spaceAfter=8,
    ))

    add_report_content(
        story,
        report_text,
        styles
    )

    # -------------------------------------------------
    # OPTIONAL URL SECURITY BREAKDOWN
    # -------------------------------------------------

    if (
        module_name == "Link Analysis"
        and url_security_result is not None
    ):

        add_url_security_section(
            story=story,
            security_result=url_security_result,
            styles=styles,
            language=pdf_language,
        )

    # -------------------------------------------------
    # DISCLAIMER
    # -------------------------------------------------

    story.append(Spacer(1, 7 * mm))

    story.append(HRFlowable(
        width="100%",
        thickness=0.8,
        color=BORDER,
        spaceAfter=8,
    ))

    disclaimer_content = (
        f"<b>{safe_paragraph_text(labels['disclaimer_title'])}</b><br/>"
        f"{safe_paragraph_text(labels['disclaimer'])}"
    )

    disclaimer_table = Table(
        [[
            Paragraph(
                disclaimer_content,
                styles["JeevDisclaimer"],
            )
        ]],
        colWidths=[170 * mm],
    )

    disclaimer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_RED),
        ("BOX", (0, 0), (-1, -1), 0.6, RED),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))

    story.append(disclaimer_table)

    # -------------------------------------------------
    # PAGE HEADER AND FOOTER
    # -------------------------------------------------

    page_callback = lambda canvas, doc: draw_page_chrome(
        canvas,
        doc,
        report_id,
        labels,
        pdf_language,
    )

    # -------------------------------------------------
    # BUILD PDF
    # -------------------------------------------------

    doc.build(
        story,
        onFirstPage=page_callback,
        onLaterPages=page_callback,
    )

    buffer.seek(0)

    return buffer.getvalue()
