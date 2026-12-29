import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image
from google import genai
from google.genai import types
import io
import re
import csv
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image as PDFImage, Flowable,
    KeepTogether, HRFlowable
)


# ==========================================
# PROFESSIONAL PDF FUNCTIONS
# ==========================================

def _pdf_inline_markup(value):
    value = escape(str(value).strip())
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<i>\1</i>", value)
    value = re.sub(r"`([^`]+?)`", r"<font name='Courier'>\1</font>", value)
    return value


def _draw_report_page(canvas, doc):
    canvas.saveState()
    page_w, page_h = A4
    navy = colors.HexColor("#17324D")
    muted = colors.HexColor("#64748B")

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.setLineWidth(0.55)
    canvas.line(
        1.55 * cm, page_h - 1.12 * cm,
        page_w - 1.55 * cm, page_h - 1.12 * cm
    )

    canvas.setFillColor(navy)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(
        1.55 * cm, page_h - 0.88 * cm,
        "GMH  |  GEOLOGICAL ANALYSIS"
    )

    canvas.setFillColor(muted)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawRightString(
        page_w - 1.55 * cm, 0.85 * cm,
        f"GMH Academic Project  •  Page {doc.page}"
    )

    canvas.line(
        1.55 * cm, 1.12 * cm,
        page_w - 1.55 * cm, 1.12 * cm
    )
    canvas.restoreState()


def create_geological_pdf(image_bytes, criteria, prediction, confidence, analysis):
    buffer = io.BytesIO()

    navy = colors.HexColor("#17324D")
    blue = colors.HexColor("#2F6690")
    pale = colors.HexColor("#EEF3F7")
    line = colors.HexColor("#D5DEE7")
    ink = colors.HexColor("#243447")
    muted = colors.HexColor("#64748B")

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.65 * cm,
        leftMargin=1.65 * cm,
        topMargin=1.55 * cm,
        bottomMargin=1.65 * cm,
        title="GMH | Geological Analysis Report",
        author="GMH Rock Classification",
        subject="AI-assisted geological rock classification"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "GMHReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        alignment=1,
        textColor=navy,
        spaceBefore=4,
        spaceAfter=3
    )

    subtitle_style = ParagraphStyle(
        "GMHSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        alignment=1,
        textColor=muted,
        tracking=1.2,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "GMHSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=13,
        textColor=navy,
        spaceBefore=11,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "GMHBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.7,
        leading=13,
        textColor=ink,
        spaceAfter=5,
        alignment=4,
        allowWidows=0,
        allowOrphans=0
    )

    bullet_style = ParagraphStyle(
        "GMHBullet",
        parent=body_style,
        leftIndent=12,
        firstLineIndent=-8,
        bulletIndent=0,
        spaceAfter=3
    )

    small_style = ParagraphStyle(
        "GMHSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.4,
        leading=10,
        textColor=muted
    )

    cell_style = ParagraphStyle(
        "GMHCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.8,
        leading=10.5,
        textColor=ink
    )

    cell_bold = ParagraphStyle(
        "GMHCellBold",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=navy
    )

    story = []
    generated = datetime.now().strftime("%d %B %Y  |  %H:%M")

    story.append(Spacer(1, 5))

    story.append(Paragraph(
        "GMH",
        ParagraphStyle(
            "GMHMark",
            parent=title_style,
            fontSize=25,
            leading=28,
            textColor=blue,
            spaceAfter=1
        )
    ))

    story.append(Paragraph(
        "GEOLOGICAL ANALYSIS REPORT",
        title_style
    ))

    story.append(Paragraph(
        "ROCK CLASSIFICATION  •  ACADEMIC TECHNICAL REPORT",
        subtitle_style
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1.2,
        color=navy,
        spaceAfter=10
    ))

    # Executive summary

    summary_rows = [
        [
            Paragraph("REPORT DATE", cell_bold),
            Paragraph(escape(generated), cell_style)
        ],
        [
            Paragraph("KNN ROCK FAMILY", cell_bold),
            Paragraph(
                f"<b>{escape(str(prediction))}</b>",
                cell_style
            )
        ],
        [
            Paragraph("KNN MODEL SCORE", cell_bold),
            Paragraph(f"{float(confidence):.2f}%", cell_style)
        ],
        [
            Paragraph("IMAGE FILE", cell_bold),
            Paragraph(
                escape(str(criteria.get(
                    "Image filename",
                    "Uploaded specimen"
                ))),
                cell_style
            )
        ]
    ]

    summary_table = Table(
        summary_rows,
        colWidths=[3.3 * cm, 6.1 * cm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), pale),
        ("BOX", (0, 0), (-1, -1), 0.6, line),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, line),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    # Specimen image

    try:
        specimen = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        iw, ih = specimen.size
        max_w = 5.4 * cm
        max_h = 4.8 * cm

        scale = min(max_w / iw, max_h / ih)

        photo = PDFImage(
            io.BytesIO(image_bytes),
            width=iw * scale,
            height=ih * scale
        )

        photo.hAlign = "CENTER"

    except Exception:
        photo = Paragraph(
            "Specimen image unavailable",
            small_style
        )

    right_panel = Table(
        [[photo]],
        colWidths=[6.0 * cm],
        rowHeights=[5.0 * cm]
    )

    right_panel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.6, line),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5)
    ]))

    top = Table(
        [[summary_table, right_panel]],
        colWidths=[9.6 * cm, 6.0 * cm]
    )

    top.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0)
    ]))

    story.append(top)

    # Geological observations table

    story.append(Paragraph(
        "01  |  GEOLOGICAL OBSERVATIONS",
        section_style
    ))

    table_data = [[
        Paragraph("CRITERION", cell_bold),
        Paragraph("OBSERVATION", cell_bold)
    ]]

    for key, value in criteria.items():

        if key == "Image filename":
            continue

        table_data.append([
            Paragraph(escape(str(key)), cell_bold),
            Paragraph(
                escape(str(value)).replace("\n", "<br/>"),
                cell_style
            )
        ])

    observations = Table(
        table_data,
        colWidths=[5.0 * cm, 10.6 * cm],
        repeatRows=1,
        hAlign="LEFT"
    )

    observations.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F7F9FB")
        ]),
        ("GRID", (0, 0), (-1, -1), 0.35, line),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(observations)

    story.append(Paragraph(
        "02  |  AI GEOLOGICAL INTERPRETATION",
        section_style
    ))

    story.append(Paragraph(
        "The following interpretation is generated from the submitted "
        "specimen image and the observations entered by the user.",
        small_style
    ))

    # Convert Gemini Markdown into real PDF headings and bullets

    raw_lines = (
        str(analysis)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .split("\n")
    )

    paragraph_lines = []

    def flush_paragraph():

        if paragraph_lines:

            content = " ".join(
                x.strip()
                for x in paragraph_lines
                if x.strip()
            )

            if content:
                story.append(Paragraph(
                    _pdf_inline_markup(content),
                    body_style
                ))

            paragraph_lines.clear()

    for raw in raw_lines:

        line_text = raw.strip()

        if not line_text or line_text in ("---", "***", "___"):
            flush_paragraph()
            continue

        heading = re.match(
            r"^#{1,4}\s+(.+)$",
            line_text
        )

        if heading:
            flush_paragraph()
            story.append(Paragraph(
                _pdf_inline_markup(heading.group(1)),
                section_style
            ))
            continue

        bullet = re.match(
            r"^(?:[-*•])\s+(.+)$",
            line_text
        )

        numbered = re.match(
            r"^(\d+[.)])\s+(.+)$",
            line_text
        )

        if bullet:

            flush_paragraph()

            story.append(Paragraph(
                "•  " + _pdf_inline_markup(bullet.group(1)),
                bullet_style
            ))

        elif numbered:

            flush_paragraph()

            story.append(Paragraph(
                f"<b>{escape(numbered.group(1))}</b>  "
                f"{_pdf_inline_markup(numbered.group(2))}",
                bullet_style
            ))

        else:
            paragraph_lines.append(line_text)

    flush_paragraph()

    # Scientific disclaimer

    disclaimer = (
        "<b>Scientific limitation:</b> This report is an AI-assisted "
        "preliminary interpretation based on a digital image and "
        "user-provided observations. A photograph cannot confirm exact "
        "mineral composition, hardness, or geological origin. Field "
        "examination, thin-section petrography and appropriate laboratory "
        "tests are required for definitive identification. KNN model "
        "score is not a measure of geological certainty."
    )

    disclaimer_box = Table(
        [[Paragraph(disclaimer, small_style)]],
        colWidths=[15.6 * cm]
    )

    disclaimer_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), pale),
        ("BOX", (0, 0), (-1, -1), 0.7, line),
        ("LINEBEFORE", (0, 0), (0, 0), 2.5, blue),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.extend([
        Spacer(1, 8),
        Paragraph("03  |  SCIENTIFIC NOTE", section_style),
        disclaimer_box,
        Spacer(1, 14),
        Paragraph("PROJECT AUTHENTICATION", section_style),
        Paragraph(
            "GMH Academic Project  •  Geologie Miniere et Hydrique Energetique",
            small_style
        ),
        Spacer(1, 5),
        KeepTogether([SignatureFlowable()])
    ])

    doc.build(
        story,
        onFirstPage=_draw_report_page,
        onLaterPages=_draw_report_page
    )

    return buffer.getvalue()


# ==========================================
# SIGNATURES AND GMH STAMP
# ==========================================

class SignatureFlowable(Flowable):

    def __init__(self):
        super().__init__()
        self.width = 16 * cm
        self.height = 125

    def draw(self):

        c = self.canv
        navy = colors.HexColor("#17243A")
        stamp_blue = colors.HexColor("#243F70")
        slot_width = self.width / 2

        names = [
            "Abdeljalil Echiadmi",
            "Walid Et-tatta"
        ]

        for index, name in enumerate(names):

            center = slot_width * (index + 0.5)

            c.saveState()
            c.setFillColor(navy)
            c.setFont("Times-Italic", 17)
            c.drawCentredString(center, 67, name)

            c.setStrokeColor(navy)
            c.setLineWidth(1.35)
            c.setLineCap(1)

            path = c.beginPath()
            path.moveTo(center - 68, 56)
            path.curveTo(center - 58, 83, center - 43, 86, center - 38, 59)
            path.curveTo(center - 34, 39, center - 19, 44, center - 7, 59)
            path.curveTo(center + 5, 74, center + 17, 76, center + 27, 57)
            path.curveTo(center + 38, 39, center + 51, 46, center + 45, 60)
            path.curveTo(center + 39, 75, center + 59, 72, center + 69, 57)
            c.drawPath(path)

            underline = c.beginPath()
            underline.moveTo(center - 61, 36)
            underline.curveTo(
                center - 18, 29,
                center + 29, 30,
                center + 62, 38
            )

            c.setLineWidth(0.85)
            c.drawPath(underline)

            c.setFillColor(colors.HexColor("#333333"))
            c.setFont("Helvetica-Bold", 7.5)
            c.drawCentredString(center, 17, name.upper())

            c.restoreState()

        # GMH seal stamped over both signatures

        c.saveState()

        try:
            c.setFillAlpha(0.78)
            c.setStrokeAlpha(0.78)
        except AttributeError:
            pass

        cx = self.width / 2
        cy = 62

        c.setStrokeColor(stamp_blue)
        c.setFillColor(stamp_blue)
        c.setLineWidth(2.0)
        c.circle(cx, cy, 51, stroke=1, fill=0)

        c.setLineWidth(0.9)
        c.circle(cx, cy, 46, stroke=1, fill=0)

        c.setFont("Helvetica-Bold", 6.4)
        c.drawCentredString(cx, cy + 32, "GEOLOGIE MINIERE")
        c.drawCentredString(cx, cy - 35, "ET HYDRIQUE ENERGETIQUE")

        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(cx, cy - 7, "GMH")

        c.setLineWidth(0.8)
        c.line(cx - 23, cy - 14, cx + 23, cy - 14)

        c.setFont("Helvetica-Bold", 5.8)
        c.drawCentredString(cx, cy + 18, "ACADEMIC PROJECT")

        c.restoreState()


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="GMH | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


# ==========================================
# DESIGN - BLACK & WHITE
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: white;
    color: #111111;
}
header {
    visibility: hidden;
}
.block-container {
    padding-top: 1.5rem;
    max-width: 1150px;
}
.hero {
    background: #111111;
    color: white;
    padding: 35px 25px;
    border-radius: 18px;
    text-align: center;
}
.hero h1 {
    color: white;
    font-size: 42px;
    letter-spacing: 3px;
}
.hero p {
    color: #dddddd;
}
.rock-card {
    border: 1px solid #cccccc;
    border-radius: 12px;
    padding: 15px;
    text-align: center;
}
.rock-card h4 {
    color: #111111;
}
.stButton button,
.stFormSubmitButton button {
    background: #111111;
    color: white;
    border-radius: 10px;
    border: 1px solid black;
    width: 100%;
    min-height: 48px;
    font-weight: bold;
}
.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #444444;
    color: white;
}
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD KNN MODEL AND SCALER
# ==========================================

@st.cache_resource
def load_models():
    model = joblib.load("knn_model.pkl")
    scaler = joblib.load("scaler.pkl")
    return model, scaler


try:
    knn_model, scaler = load_models()
except Exception as e:
    st.error(
        "The analysis service could not be initialized. "
        "Please contact the administrator."
    )
    st.stop()


# ==========================================
# HEADER
# ==========================================

st.html("""
<div class="hero">
    <h2>GMH</h2>
    <h1>ROCK CLASSIFICATION</h1>
    <p>AI-ASSISTED GEOLOGICAL ANALYSIS</p>
    <p>Discover and identify different types of rocks</p>
</div>
""")

st.write("")


# ==========================================
# ROCK FAMILIES
# ==========================================

st.markdown("### THREE MAIN TYPES OF ROCKS")

c1, c2, c3 = st.columns(3)

with c1:
    st.html("""
    <div class="rock-card">
        <h4>IGNEOUS</h4>
        <p>Formed from cooled magma or lava.</p>
    </div>
    """)

with c2:
    st.html("""
    <div class="rock-card">
        <h4>METAMORPHIC</h4>
        <p>Changed by heat and pressure.</p>
    </div>
    """)

with c3:
    st.html("""
    <div class="rock-card">
        <h4>SEDIMENTARY</h4>
        <p>Formed from accumulated sediments.</p>
    </div>
    """)


# ==========================================
# IMAGE UPLOAD
# ==========================================

st.write("")
st.markdown("### 1. UPLOAD ROCK IMAGE")

uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")

    st.image(
        image,
        caption="Uploaded Rock Image",
        width=400
    )
