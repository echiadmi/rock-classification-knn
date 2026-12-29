
import io
import re
import csv
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image

from google import genai
from google.genai import types

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as PDFImage,
    Flowable,
    HRFlowable
)


# =========================================================
# 1. APPLICATION CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AESSS | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


# =========================================================
# 2. PROFESSIONAL SIGNATURE FOR PDF
# =========================================================

class SignatureFlowable(Flowable):

    def __init__(self):
        super().__init__()
        self.width = 16 * cm
        self.height = 105

    def draw(self):

        c = self.canv
        c.saveState()

        navy = colors.HexColor("#17243A")

        # Handwritten-style name
        c.setFillColor(navy)
        c.setFont("Times-Italic", 25)

        c.drawCentredString(
            self.width / 2,
            55,
            "Abdeljalil Echiadmi"
        )

        # Signature flourish
        c.setStrokeColor(navy)
        c.setLineWidth(1.5)
        c.setLineCap(1)

        path = c.beginPath()

        path.moveTo(45, 52)
        path.curveTo(60, 83, 77, 86, 75, 54)
        path.curveTo(73, 39, 93, 42, 108, 57)
        path.curveTo(121, 72, 134, 74, 145, 54)
        path.curveTo(156, 36, 170, 41, 165, 56)
        path.curveTo(160, 72, 184, 72, 199, 54)
        path.curveTo(214, 37, 228, 42, 222, 56)
        path.curveTo(216, 70, 243, 67, 264, 53)

        c.drawPath(path)

        # Elegant underline
        underline = c.beginPath()
        underline.moveTo(65, 34)
        underline.curveTo(125, 27, 205, 29, 270, 37)

        c.setLineWidth(0.8)
        c.drawPath(underline)

        # Official name
        c.setFillColor(colors.HexColor("#333333"))
        c.setFont("Helvetica-Bold", 9)

        c.drawCentredString(
            self.width / 2,
            12,
            "ABDELJALIL ECHIADMI"
        )

        c.restoreState()


# =========================================================
# 3. PDF TEXT FORMAT
# =========================================================

def pdf_format_text(value):

    value = escape(str(value).strip())

    value = re.sub(
        r"\*\*(.+?)\*\*",
        r"<b>\1</b>",
        value
    )

    value = re.sub(
        r"(?<!\*)\*([^*]+?)\*(?!\*)",
        r"<i>\1</i>",
        value
    )

    value = re.sub(
        r"`([^`]+?)`",
        r"<font name='Courier'>\1</font>",
        value
    )

    return value


def draw_pdf_page(canvas, doc):

    canvas.saveState()

    page_width, page_height = A4

    navy = colors.HexColor("#17243A")
    grey = colors.HexColor("#64748B")

    canvas.setStrokeColor(
        colors.HexColor("#D6DEE7")
    )

    canvas.setLineWidth(0.6)

    canvas.line(
        1.5 * cm,
        page_height - 1.1 * cm,
        page_width - 1.5 * cm,
        page_height - 1.1 * cm
    )

    canvas.setFillColor(navy)
    canvas.setFont("Helvetica-Bold", 8)

    canvas.drawString(
        1.5 * cm,
        page_height - 0.85 * cm,
        "AESSS | GEOLOGICAL ANALYSIS"
    )

    canvas.setFillColor(grey)
    canvas.setFont("Helvetica", 7.5)

    canvas.drawRightString(
        page_width - 1.5 * cm,
        0.75 * cm,
        f"AESSS Academic Project | Page {doc.page}"
    )

    canvas.restoreState()


# =========================================================
# 4. CREATE GEOLOGICAL PDF
# =========================================================

def create_geological_pdf(
    image_bytes,
    criteria,
    prediction,
    confidence,
    analysis
):

    buffer = io.BytesIO()

    navy = colors.HexColor("#17243A")
    blue = colors.HexColor("#315D82")
    pale = colors.HexColor("#EEF3F7")
    line_color = colors.HexColor("#D5DEE7")
    ink = colors.HexColor("#243447")
    muted = colors.HexColor("#64748B")

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.5 * cm,
        title="AESSS Geological Analysis Report",
        author="Abdeljalil Echiadmi",
        subject="AI-assisted geological rock classification"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "AESSTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        alignment=1,
        textColor=navy,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        "AESSSubtitle",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=muted,
        spaceAfter=12
    )

    section_style = ParagraphStyle(
        "AESSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=navy,
        spaceBefore=11,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "AESBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=ink,
        spaceAfter=5,
        alignment=4
    )

    small_style = ParagraphStyle(
        "AESSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=muted
    )

    cell_style = ParagraphStyle(
        "AESCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.7,
        leading=10,
        textColor=ink
    )

    cell_bold = ParagraphStyle(
        "AESCellBold",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=navy
    )

    story = []

    story.append(Spacer(1, 5))

    story.append(
        Paragraph("AESSS", title_style)
    )

    story.append(
        Paragraph(
            "GEOLOGICAL ANALYSIS REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "ROCK CLASSIFICATION | ACADEMIC TECHNICAL REPORT",
            subtitle_style
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1.2,
            color=navy,
            spaceAfter=12
        )
    )

    # Report information

    metadata = [
        [
            Paragraph("REPORT DATE", cell_bold),
            Paragraph(
                escape(datetime.now().strftime("%d %B %Y - %H:%M")),
                cell_style
            )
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
            Paragraph(
                f"{float(confidence):.2f}%",
                cell_style
            )
        ],
        [
            Paragraph("SPECIMEN IMAGE", cell_bold),
            Paragraph(
                escape(str(criteria.get("Image filename", "Uploaded specimen"))),
                cell_style
            )
        ]
    ]

    metadata_table = Table(
        metadata,
        colWidths=[3.5 * cm, 6 * cm]
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), pale),
        ("BOX", (0, 0), (-1, -1), 0.6, line_color),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, line_color),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    # Specimen photograph

    try:

        specimen = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        image_width, image_height = specimen.size

        scale = min(
            (5 * cm) / image_width,
            (4.5 * cm) / image_height
        )

        photo = PDFImage(
            io.BytesIO(image_bytes),
            width=image_width * scale,
            height=image_height * scale
        )

        photo.hAlign = "CENTER"

    except Exception:

        photo = Paragraph(
            "Specimen image could not be embedded.",
            small_style
        )

    photo_box = Table(
        [[photo]],
        colWidths=[5.5 * cm],
        rowHeights=[4.8 * cm]
    )

    photo_box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.6, line_color),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER")
    ]))

    overview = Table(
        [[metadata_table, photo_box]],
        colWidths=[9.7 * cm, 5.5 * cm]
    )

    overview.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0)
    ]))

    story.append(overview)

    # Criteria

    story.append(
        Paragraph(
            "01 | GEOLOGICAL OBSERVATIONS",
            section_style
        )
    )

    rows = [[
        Paragraph("CRITERION", cell_bold),
        Paragraph("USER-PROVIDED OBSERVATION", cell_bold)
    ]]

    for key, value in criteria.items():

        rows.append([
            Paragraph(escape(str(key)), cell_bold),
            Paragraph(
                escape(str(value)).replace("\n", "<br/>"),
                cell_style
            )
        ])

    criteria_table = Table(
        rows,
        colWidths=[4.8 * cm, 10.5 * cm],
        repeatRows=1
    )

    criteria_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F6F8FA")
        ]),
        ("GRID", (0, 0), (-1, -1), 0.35, line_color),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(criteria_table)

    # AI analysis

    story.append(
        Paragraph(
            "02 | AI GEOLOGICAL INTERPRETATION",
            section_style
        )
    )

    paragraph_buffer = []

    def flush_paragraph():

        if paragraph_buffer:

            joined = " ".join(
                part.strip()
                for part in paragraph_buffer
                if part.strip()
            )

            if joined:
                story.append(
                    Paragraph(
                        pdf_format_text(joined),
                        body_style
                    )
                )

            paragraph_buffer.clear()

    lines = (
        str(analysis)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .split("\n")
    )

    for raw_line in lines:

        item = raw_line.strip()

        if not item or item in ("---", "***", "___"):

            flush_paragraph()
            continue

        heading = re.match(
            r"^#{1,4}\s+(.+)$",
            item
        )

        if heading:

            flush_paragraph()

            story.append(
                Paragraph(
                    pdf_format_text(heading.group(1)),
                    section_style
                )
            )

            continue

        bullet = re.match(
            r"^(?:[-*•])\s+(.+)$",
            item
        )

        numbered = re.match(
            r"^(\d+[.)])\s+(.+)$",
            item
        )

        if bullet:

            flush_paragraph()

            story.append(
                Paragraph(
                    "&#8226; " + pdf_format_text(bullet.group(1)),
                    body_style
                )
            )

        elif numbered:

            flush_paragraph()

            story.append(
                Paragraph(
                    f"<b>{escape(numbered.group(1))}</b> "
                    + pdf_format_text(numbered.group(2)),
                    body_style
                )
            )

        else:

            paragraph_buffer.append(item)

    flush_paragraph()

    # Scientific note

    disclaimer = (
        "<b>Scientific limitation:</b> This report is a preliminary "
        "AI-assisted interpretation based on a digital image and "
        "user-provided observations. A photograph cannot confirm exact "
        "mineral composition, hardness or geological origin. "
        "Definitive identification may require field examination, "
        "thin-section petrography and laboratory tests. "
        "KNN model score is not equivalent to geological certainty."
    )

    note_box = Table(
        [[Paragraph(disclaimer, small_style)]],
        colWidths=[15.3 * cm]
    )

    note_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), pale),
        ("BOX", (0, 0), (-1, -1), 0.6, line_color),
        ("LINEBEFORE", (0, 0), (0, 0), 2.5, blue),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.extend([
        Spacer(1, 8),
        Paragraph("03 | SCIENTIFIC NOTE", section_style),
        note_box,
        Spacer(1, 14),
        Paragraph("PROJECT AUTHENTICATION", section_style),
        Paragraph(
            "AESSS Academic Project | Geological Rock Classification",
            small_style
        ),
        Spacer(1, 8),
        SignatureFlowable()
    ])

    doc.build(
        story,
        onFirstPage=draw_pdf_page,
        onLaterPages=draw_pdf_page
    )

    return buffer.getvalue()


# =========================================================
# 5. DESIGN
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F5F7;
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
    background: linear-gradient(135deg, #101820, #263746);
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
    background: white;
    border: 1px solid #D5D9DE;
    border-radius: 12px;
    padding: 18px 15px;
    min-height: 110px;
    text-align: center;
}

.rock-card h4 {
    color: #111111;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #D5D9DE;
    border-radius: 14px;
    padding: 20px;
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


# =========================================================
# 6. LOAD KNN MODEL
# =========================================================

@st.cache_resource(show_spinner=False)
def load_models():

    model_path = Path("knn_model.pkl")
    scaler_path = Path("scaler.pkl")

    if not model_path.exists():
        raise FileNotFoundError(
            "knn_model.pkl is missing from the repository."
        )

    if not scaler_path.exists():
        raise FileNotFoundError(
            "scaler.pkl is missing from the repository."
        )

    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)

    if not hasattr(model, "predict"):
        raise TypeError("Invalid KNN model file.")

    if not hasattr(scaler, "transform"):
        raise TypeError("Invalid scaler file.")

    return model, scaler


# =========================================================
# 7. HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h2>AESSS</h2>
    <h1>ROCK CLASSIFICATION</h1>
    <p>AI-ASSISTED GEOLOGICAL ANALYSIS</p>
    <p>Discover and identify different types of rocks</p>
</div>
""", unsafe_allow_html=True)

st.write("")


# =========================================================
# 8. ROCK FAMILIES
# =========================================================

st.markdown("### THREE MAIN TYPES OF ROCKS")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="rock-card">
        <h4>IGNEOUS</h4>
        <p>Formed from cooled magma or lava.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="rock-card">
        <h4>METAMORPHIC</h4>
        <p>Changed by heat and pressure.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="rock-card">
        <h4>SEDIMENTARY</h4>
        <p>Formed from accumulated sediments.</p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 9. IMAGE UPLOAD
# =========================================================

st.write("")
st.markdown("### 1. UPLOAD ROCK IMAGE")

uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"]
)

image = None

if uploaded_file is not None:

    try:

        image_bytes = uploaded_file.getvalue()

        image = Image.open(
            io.BytesIO(image_bytes)
        ).convert("RGB")

        st.image(
            image,
            caption="Uploaded Rock Image",
            width=400
        )

    except Exception as image_error:

        st.error(
            f"Invalid image file: {image_error}"
        )


# =========================================================
# 10. GEOLOGICAL CRITERIA
# =========================================================

st.write("")
st.markdown("### 2. GEOLOGICAL CRITERIA")

st.write(
    "Select the characteristics that best describe your rock. "
    "Leave unknown characteristics as Not specified."
)

with st.form("rock_analysis_form"):

    c1, c2 = st.columns(2)

    with c1:

        color = st.selectbox(
            "Color",
            [
                "Not specified",
                "White",
                "Black",
                "Dark grey",
                "Light grey",
                "Brown",
                "Red",
                "Pink",
                "Green",
                "Yellow",
                "Orange",
                "Blue",
                "Purple",
                "Beige",
                "Cream",
                "Tan",
                "Grey-green",
                "Blue-grey",
                "Dark green",
                "Rusty",
                "Black and white",
                "Red-brown",
                "Multicolored"
            ]
        )

    with c2:

        texture = st.selectbox(
            "Texture",
            [
                "Not specified",
                "Fine-grained",
                "Medium-grained",
                "Coarse-grained",
                "Glassy",
                "Crystalline",
                "Granular",
                "Porphyritic",
                "Vesicular",
                "Aphanitic",
                "Phaneritic",
                "Foliated",
                "Non-foliated",
                "Banded",
                "Layered",
                "Massive",
                "Clastic",
                "Fossiliferous",
                "Pyroclastic",
                "Pegmatitic",
                "Oolitic",
                "Mylonitic",
                "Cataclastic"
            ]
        )

    with c1:

        grain_size = st.selectbox(
            "Grain Size",
            [
                "Not specified",
                "Very fine",
                "Fine",
                "Medium",
                "Coarse",
                "Very coarse",
                "Microscopic",
                "Variable grain size"
            ]
        )

    with c2:

        minerals = st.multiselect(
            "Visible Minerals",
            [
                "Quartz",
                "Feldspar",
                "Potassium feldspar",
                "Plagioclase",
                "Biotite",
                "Muscovite",
                "Amphibole",
                "Pyroxene",
                "Olivine",
                "Calcite",
                "Dolomite",
                "Gypsum",
                "Halite",
                "Garnet",
                "Chlorite",
                "Epidote",
                "Andalusite",
                "Kyanite",
                "Sillimanite",
                "Magnetite",
                "Hematite",
                "Clay minerals",
                "Tourmaline",
                "Zircon",
                "Apatite",
                "Pyrite",
                "Graphite",
                "Not identified"
            ]
        )

    with c1:

        hardness = st.selectbox(
            "Hardness (Mohs)",
            [
                "Not specified",
                "Very soft (1-2)",
                "Soft (2-3)",
                "Medium (3-5)",
                "Hard (5-6)",
                "Very hard (6-7)",
                "Extremely hard (7-10)",
                "Mohs 1 (talc)",
                "Mohs 2 (gypsum)",
                "Mohs 3 (calcite)",
                "Mohs 4 (fluorite)",
                "Mohs 5 (apatite)",
                "Mohs 6 (feldspar)",
                "Mohs 7 (quartz)",
                "Mohs 8 (topaz)",
                "Mohs 9 (corundum)",
                "Mohs 10 (diamond)",
                "Not measured"
            ]
        )

    with c2:

        structure = st.selectbox(
            "Geological Structure",
            [
                "Not specified",
                "Massive",
                "Foliated",
                "Schistosity",
                "Gneissic banding",
                "Bedding",
                "Stratified",
                "Cross-bedding",
                "Fractured",
                "Jointed",
                "Vesicular",
                "Amygdaloidal",
                "Folded",
                "Faulted",
                "Laminated",
                "Porous",
                "Vuggy",
                "Columnar joints",
                "Pillow structure",
                "Flow banding",
                "Ropy structure",
                "Scoriaceous",
                "Pumiceous",
                "Breccia",
                "Conglomerate",
                "Mud cracks",
                "Ripple marks",
                "Graded bedding",
                "Veined",
                "Sheared",
                "Mylonitic fabric"
            ]
        )

    with c1:

        acid_reaction = st.selectbox(
            "Reaction with Dilute HCl",
            [
                "Not tested",
                "Strong effervescence",
                "Weak effervescence",
                "No visible reaction",
                "Delayed weak reaction",
                "Reaction only on powdered surface",
                "Reaction after scratching",
                "Not applicable / not performed"
            ]
        )

    with c2:

        magnetism = st.selectbox(
            "Magnetic Properties",
            [
                "Not tested",
                "Magnetic",
                "Weakly magnetic",
                "Non-magnetic",
                "Strongly magnetic",
                "Attracted weakly",
                "Attracted strongly",
                "Magnetic grains visible",
                "Not applicable / not performed"
            ]
        )

    with c1:

        geological_setting = st.selectbox(
            "Geological Setting",
            [
                "Not specified",
                "Volcanic environment",
                "Plutonic environment",
                "Sedimentary basin",
                "River environment",
                "Marine environment",
                "Desert environment",
                "Metamorphic region",
                "Contact metamorphic aureole",
                "Mountain belt",
                "Hydrothermal environment",
                "Glacial environment",
                "Lacustrine environment",
                "Deltaic environment",
                "Fluvial environment",
                "Alluvial fan",
                "Coastal environment",
                "Deep marine environment",
                "Shallow marine environment",
                "Reef environment",
                "Evaporitic basin",
                "Aeolian environment",
                "Floodplain",
                "Turbidite system",
                "Subduction zone",
                "Rift setting",
                "Mid-ocean ridge",
                "Island arc",
                "Continental arc",
                "Orogenic belt",
                "Regional metamorphism",
                "Burial metamorphism",
                "Dynamic metamorphism",
                "Unknown / not recorded"
            ]
        )

    with c2:

        fossils = st.selectbox(
            "Fossils",
            [
                "Not specified",
                "Fossils present",
                "No visible fossils",
                "Possible fossil fragments",
                "Shell fragments",
                "Corals",
                "Crinoids",
                "Brachiopods",
                "Bivalves",
                "Gastropods",
                "Trilobites",
                "Ammonites",
                "Plant remains",
                "Trace fossils",
                "Microfossils",
                "Stromatolites",
                "Fossil wood",
                "Fossils not assessed"
            ]
        )

    with c1:

        luster = st.selectbox(
            "Luster",
            [
                "Not specified",
                "Metallic",
                "Submetallic",
                "Vitreous (glassy)",
                "Pearly",
                "Silky",
                "Resinous",
                "Greasy",
                "Waxy",
                "Adamantine",
                "Dull / earthy",
                "Non-metallic",
                "Variable"
            ]
        )

    with c2:

        cleavage = st.selectbox(
            "Cleavage",
            [
                "Not specified",
                "Perfect",
                "Good",
                "Distinct",
                "Poor",
                "None observed",
                "One direction",
                "Two directions at 90 degrees",
                "Two directions not at 90 degrees",
                "Three directions at 90 degrees",
                "Three directions not at 90 degrees",
                "Four directions",
                "Six directions",
                "Basal",
                "Prismatic",
                "Rhombohedral"
            ]
        )

    with c1:

        fracture = st.selectbox(
            "Fracture",
            [
                "Not specified",
                "Conchoidal",
                "Uneven",
                "Irregular",
                "Splintery",
                "Hackly",
                "Earthy",
                "Fibrous",
                "Stepped",
                "No fracture observed"
            ]
        )

    with c2:

        weathering = st.selectbox(
            "Weathering / Alteration",
            [
                "Not specified",
                "Fresh surface",
                "Slightly weathered",
                "Moderately weathered",
                "Highly weathered",
                "Oxidized",
                "Iron staining",
                "Clay alteration",
                "Serpentinized",
                "Chloritized",
                "Silicified",
                "Carbonatized",
                "Kaolinized",
                "Weathering rind",
                "Differential weathering"
            ]
        )

    with c1:

        sorting = st.selectbox(
            "Grain Sorting",
            [
                "Not specified",
                "Very well sorted",
                "Well sorted",
                "Moderately sorted",
                "Poorly sorted",
                "Very poorly sorted",
                "Bimodal / polymodal",
                "Not applicable"
            ]
        )

    with c2:

        roundness = st.selectbox(
            "Grain / Clast Roundness",
            [
                "Not specified",
                "Very angular",
                "Angular",
                "Sub-angular",
                "Sub-rounded",
                "Rounded",
                "Well-rounded",
                "Not applicable"
            ]
        )

    with c1:

        porosity = st.selectbox(
            "Porosity",
            [
                "Not specified",
                "Very low",
                "Low",
                "Moderate",
                "High",
                "Very high",
                "Intergranular",
                "Fracture porosity",
                "Vuggy porosity",
                "Vesicular",
                "Not assessed"
            ]
        )

    with c2:

        veins = st.selectbox(
            "Veins / Secondary Features",
            [
                "Not specified",
                "No visible veins",
                "Quartz veins",
                "Calcite veins",
                "Gypsum veins",
                "Oxide veins",
                "Sulphide veins",
                "Multiple vein generations",
                "Mineral-filled fractures",
                "Geodes / cavities",
                "Secondary mineral coatings"
            ]
        )

    with c1:

        density = st.selectbox(
            "Relative Density (Field Estimate)",
            [
                "Not specified",
                "Very low",
                "Low",
                "Moderate",
                "High",
                "Very high",
                "Feels unusually heavy",
                "Feels unusually light",
                "Not measured"
            ]
        )

    with c2:

        field_test = st.selectbox(
            "Other Field Test",
            [
                "Not performed",
                "Scratch test",
                "Streak test",
                "Cleavage test",
                "Magnet test",
                "Dilute acid test",
                "Specific gravity test",
                "Hand lens examination",
                "Thin-section examination",
                "Other"
            ]
        )

    additional_observations = st.text_area(
        "Additional Observations",
        placeholder=(
            "Describe fractures, veins, weathering, mineral relationships "
            "or other field observations..."
        )
    )

    analyze = st.form_submit_button(
        "ANALYZE ROCK",
        use_container_width=True
    )


# =========================================================
# 11. RUN KNN AND GEMINI ANALYSIS
# =========================================================

if analyze:

    if uploaded_file is None or image is None:

        st.warning(
            "Please upload a valid rock image before starting the analysis."
        )

    else:

        with st.spinner("Analyzing your rock..."):

            image_bytes = uploaded_file.getvalue()

            criteria = {
                "Image filename": uploaded_file.name,
                "Color": color,
                "Texture": texture,
                "Grain size": grain_size,
                "Visible minerals": (
                    ", ".join(minerals)
                    if minerals else "Not specified"
                ),
                "Hardness": hardness,
                "Geological structure": structure,
                "Reaction with dilute HCl": acid_reaction,
                "Magnetic properties": magnetism,
                "Geological setting": geological_setting,
                "Fossils": fossils,
                "Luster": luster,
                "Cleavage": cleavage,
                "Fracture": fracture,
                "Weathering / alteration": weathering,
                "Grain sorting": sorting,
                "Grain / clast roundness": roundness,
                "Porosity": porosity,
                "Veins / secondary features": veins,
                "Relative density": density,
                "Other field test": field_test,
                "Additional observations": (
                    additional_observations.strip()
                    if additional_observations.strip()
                    else "Not specified"
                )
            }

            criteria_text = "\n".join(
                f"- {key}: {value}"
                for key, value in criteria.items()
            )

            # -------------------------------------------------
            # KNN CLASSIFICATION
            # -------------------------------------------------

            knn_prediction = None
            confidence = 0.0
            knn_error = None

            try:

                knn_model, scaler = load_models()

                # Original KNN feature extraction: unchanged
                img = np.array(image)

                img = cv2.cvtColor(
                    img,
                    cv2.COLOR_RGB2BGR
                )

                img = cv2.resize(img, (128, 128))

                hsv = cv2.cvtColor(
                    img,
                    cv2.COLOR_BGR2HSV
                )

                hist = cv2.calcHist(
                    [hsv],
                    [0, 1, 2],
                    None,
                    [8, 8, 8],
                    [0, 180, 0, 256, 0, 256]
                )

                hist = cv2.normalize(
                    hist,
                    hist
                ).flatten()

                features = hist.reshape(1, -1)

                features_scaled = scaler.transform(
                    features
                )

                knn_prediction = knn_model.predict(
                    features_scaled
                )[0]

                if hasattr(knn_model, "predict_proba"):

                    probabilities = knn_model.predict_proba(
                        features_scaled
                    )[0]

                    confidence = float(
                        np.max(probabilities) * 100
                    )

            except Exception as e:

                knn_error = str(e)

            # -------------------------------------------------
            # GEMINI GEOLOGICAL ANALYSIS
            # -------------------------------------------------

            ai_analysis = None
            gemini_error = None

            try:

                api_key = st.secrets.get(
                    "GEMINI_API_KEY",
                    ""
                )

                if not api_key:
                    raise ValueError(
                        "GEMINI_API_KEY is missing from Streamlit Secrets."
                    )

                model_name = st.secrets.get(
                    "GEMINI_MODEL",
                    "gemini-3.1-flash-lite"
                )

                client = genai.Client(
                    api_key=api_key
                )

                prompt = f"""
You are ABDEL AI, a professional geological rock analysis assistant
for the AESSS Rock Classification academic project.

Analyze the uploaded rock image and all the observations below.

GEOLOGICAL OBSERVATIONS:

{criteria_text}

KNN CLASSIFICATION RESULT:

Predicted family: {knn_prediction if knn_prediction is not None else "Unavailable"}
KNN model score: {confidence:.2f}%

Prepare a complete professional geological report in English.

Use these sections:

1. EXECUTIVE SUMMARY
2. ROCK IDENTIFICATION
3. ROCK FAMILY CLASSIFICATION
4. MACROSCOPIC DESCRIPTION
5. TEXTURAL AND STRUCTURAL ANALYSIS
6. MINERALOGICAL INTERPRETATION
7. PETROGRAPHIC INTERPRETATION
8. GEOLOGICAL FORMATION AND SETTING
9. EVIDENCE AND UNCERTAINTY
10. RECOMMENDED CONFIRMATION TESTS
11. FINAL GEOLOGICAL CONCLUSION

Scientific requirements:

- Consider the uploaded image and all user-provided criteria.
- Discuss possible rock names and reasonable alternatives.
- Compare the KNN result with your geological interpretation.
- Never invent observations or test results.
- Distinguish observed characteristics from hypotheses.
- Do not claim exact mineral composition from a photograph.
- Do not claim that image analysis can measure Mohs hardness.
- Do not infer a precise geographic origin without evidence.
- Explain uncertainties and contradictory observations.
- Recommend appropriate field or laboratory tests.
- Use professional geological vocabulary.
- Make the report detailed and understandable to a geology student.
"""

                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        prompt,
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=(
                                uploaded_file.type or "image/jpeg"
                            )
                        )
                    ]
                )

                ai_analysis = response.text

                if not ai_analysis:
                    raise ValueError(
                        "Gemini returned an empty response."
                    )

            except Exception as e:

                gemini_error = str(e)

            # -------------------------------------------------
            # DISPLAY KNN RESULT
            # -------------------------------------------------

            st.markdown("---")
            st.markdown("## ROCK CLASSIFICATION RESULT")

            if knn_prediction is not None:

                st.success(
                    f"KNN predicted rock family: {knn_prediction}"
                )

                st.metric(
                    "KNN model score",
                    f"{confidence:.2f}%"
                )

                st.caption(
                    "The model score is not a guarantee of geological correctness."
                )

            else:

                st.error(
                    "KNN classification could not be completed."
                )

                st.code(knn_error or "Unknown KNN error")

            # -------------------------------------------------
            # DISPLAY GEMINI RESULT
            # -------------------------------------------------

            st.markdown("---")
            st.markdown("## GEOLOGICAL ANALYSIS")

            if ai_analysis:

                st.success(
                    "AI geological analysis completed."
                )

                st.markdown(ai_analysis)

            else:

                st.warning(
                    "Gemini analysis is currently unavailable. "
                    "The KNN result is kept separately."
                )

                st.code(gemini_error or "Unknown Gemini error")

                ai_analysis = (
                    "AI geological analysis was unavailable during "
                    "this request. The KNN classification result is "
                    "shown separately. Please retry the Gemini analysis "
                    "when the API is available."
                )

            # -------------------------------------------------
            # SAVE HISTORY
            # -------------------------------------------------

            st.session_state.analysis_history.append({
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Rock family": (
                    str(knn_prediction)
                    if knn_prediction is not None
                    else "Unavailable"
                ),
                "Image": uploaded_file.name,
                "Criteria": criteria.copy(),
                "Analysis": ai_analysis
            })

            # -------------------------------------------------
            # PDF GENERATION
            # -------------------------------------------------

            st.markdown("---")
            st.markdown("## PDF GEOLOGICAL REPORT")

            try:

                pdf_file = create_geological_pdf(
                    image_bytes=image_bytes,
                    criteria=criteria,
                    prediction=(
                        knn_prediction
                        if knn_prediction is not None
                        else "Unavailable"
                    ),
                    confidence=confidence,
                    analysis=ai_analysis
                )

                st.download_button(
                    label="DOWNLOAD GEOLOGICAL REPORT PDF",
                    data=pdf_file,
                    file_name="AESSS_Geological_Analysis_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            except Exception as pdf_error:

                st.error(
                    f"PDF generation failed: {pdf_error}"
                )


# =========================================================
# 12. ANALYSIS HISTORY AND STATISTICS
# =========================================================

st.markdown("---")
st.markdown("## ANALYSIS HISTORY")

history = st.session_state.analysis_history

if history:

    total = len(history)

    igneous_count = sum(
        1 for item in history
        if item["Rock family"] == "Igneous"
    )

    sedimentary_count = sum(
        1 for item in history
        if item["Rock family"] == "Sedimentary"
    )

    metamorphic_count = sum(
        1 for item in history
        if item["Rock family"] == "Metamorphic"
    )

    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric("Total analyses", total)
    stat2.metric("Igneous", igneous_count)
    stat3.metric("Sedimentary", sedimentary_count)
    stat4.metric("Metamorphic", metamorphic_count)

    st.markdown("### PREVIOUS ANALYSES")

    history_table = [
        {
            "Date": item["Date"],
            "Rock family": item["Rock family"],
            "Image": item["Image"]
        }
        for item in reversed(history)
    ]

    st.dataframe(
        history_table,
        use_container_width=True,
        hide_index=True
    )

    # CSV export

    csv_buffer = io.StringIO()

    fields = [
        "Date",
        "Rock family",
        "Image",
        "Criteria",
        "Analysis"
    ]

    writer = csv.DictWriter(
        csv_buffer,
        fieldnames=fields
    )

    writer.writeheader()

    for item in history:

        writer.writerow({
            "Date": item["Date"],
            "Rock family": item["Rock family"],
            "Image": item["Image"],
            "Criteria": " | ".join(
                f"{key}: {value}"
                for key, value in item["Criteria"].items()
            ),
            "Analysis": item["Analysis"]
        })

    st.download_button(
        label="DOWNLOAD ANALYSIS HISTORY (CSV)",
        data="\ufeff" + csv_buffer.getvalue(),
        file_name="AESSS_Analysis_History.csv",
        mime="text/csv",
        use_container_width=True
    )

else:

    st.info(
        "No analyses have been completed in this session yet."
    )


# =========================================================
# 13. FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    padding:22px 16px;
    margin:18px auto 8px auto;
    max-width:900px;
    background:#f7f7f7;
    border:1px solid #e5e5e5;
    border-radius:12px;
    color:#111111;
">

    <h3 style="
        margin:0 0 10px 0;
        color:#111111;
        letter-spacing:1px;
    ">
        AESSS
    </h3>

    <p style="
        margin:7px 0;
        font-weight:600;
        color:#222222;
    ">
        Academic Project
    </p>

    <p style="
        margin:7px 0;
        color:#333333;
    ">
        Realized by: Abdeljalil Echiadmi
    </p>

    <p style="
        margin:7px 0 0 0;
        color:#666666;
        font-size:13px;
    ">
        AI-Assisted Rock Classification
    </p>

</div>
""", unsafe_allow_html=True)
