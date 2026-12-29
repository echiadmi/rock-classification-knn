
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
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image as PDFImage
)


# ==================================================
# 1. CREATE GEOLOGICAL PDF REPORT
# ==================================================

def create_geological_pdf(
    image_bytes,
    criteria,
    prediction,
    confidence,
    analysis
):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "AESSSTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#111111"),
        alignment=1,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "AESSSSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#555555"),
        alignment=1,
        spaceAfter=16
    )

    heading_style = ParagraphStyle(
        "AESSSHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#222222"),
        spaceBefore=12,
        spaceAfter=7,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        "AESSSBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        spaceAfter=5,
        wordWrap="CJK"
    )

    story = []

    # REPORT TITLE

    story.append(
        Paragraph(
            "AESSS - ROCK CLASSIFICATION",
            title_style
        )
    )

    story.append(
        Paragraph(
            "GEOLOGICAL ANALYSIS REPORT",
            subtitle_style
        )
    )

    # ROCK IMAGE

    if image_bytes:

        try:

            photo = PDFImage(
                io.BytesIO(image_bytes),
                width=9.5 * cm,
                height=7 * cm,
                kind="proportional"
            )

            photo.hAlign = "CENTER"

            story.append(photo)
            story.append(Spacer(1, 10))

        except Exception:

            story.append(
                Paragraph(
                    "The uploaded image could not be embedded.",
                    body_style
                )
            )

    # CLASSIFICATION RESULT

    story.append(
        Paragraph(
            "1. ROCK CLASSIFICATION RESULT",
            heading_style
        )
    )

    story.append(
        Paragraph(
            "<b>Predicted rock family:</b> "
            + escape(str(prediction)),
            body_style
        )
    )

    # GEOLOGICAL CRITERIA

    story.append(
        Paragraph(
            "2. GEOLOGICAL CRITERIA",
            heading_style
        )
    )

    table_data = [
        [
            Paragraph("<b>Criterion</b>", body_style),
            Paragraph("<b>Selected value</b>", body_style)
        ]
    ]

    for key, value in criteria.items():

        table_data.append([
            Paragraph(
                escape(str(key)),
                body_style
            ),
            Paragraph(
                escape(str(value)),
                body_style
            )
        ])

    criteria_table = Table(
        table_data,
        colWidths=[5 * cm, 11 * cm],
        repeatRows=1
    )

    criteria_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#222222")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#AAAAAA")
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "LEFTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),
            (
                "RIGHTPADDING",
                (0, 0),
                (-1, -1),
                7
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                6
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                6
            )
        ])
    )

    story.append(criteria_table)

    # COMPLETE GEMINI ANALYSIS

    story.append(
        Paragraph(
            "3. COMPLETE GEOLOGICAL ANALYSIS",
            heading_style
        )
    )

    # IMPORTANT:
    # Convert Gemini Markdown into safe plain text.
    # This prevents ReportLab HTML tag nesting errors.

    for raw_line in str(analysis).splitlines():

        line = raw_line.strip()

        if not line:

            story.append(Spacer(1, 4))
            continue

        # Markdown headings

        heading_match = re.match(
            r"^#{1,6}\s+(.+)$",
            line
        )

        if heading_match:

            heading_text = escape(
                heading_match.group(1)
            )

            story.append(
                Paragraph(
                    heading_text,
                    heading_style
                )
            )

            continue

        # Markdown bullet points

        line = re.sub(
            r"^\s*[-*+]\s+",
            "• ",
            line
        )

        # Remove Markdown bold and italic markers
        # without creating HTML tags.

        line = re.sub(
            r"\*\*(.*?)\*\*",
            r"\1",
            line
        )

        line = re.sub(
            r"__(.*?)__",
            r"\1",
            line
        )

        line = re.sub(
            r"\*(.*?)\*",
            r"\1",
            line
        )

        line = re.sub(
            r"_(.*?)_",
            r"\1",
            line
        )

        line = re.sub(
            r"`(.*?)`",
            r"\1",
            line
        )

        # Escape special characters for ReportLab.

        line = escape(line)

        # Display safe text in PDF.

        story.append(
            Paragraph(
                line,
                body_style
            )
        )

    # REPORT FOOTER

    story.append(Spacer(1, 18))

    story.append(
        Paragraph(
            "<b>AESSS - Academic Project</b>",
            body_style
        )
    )

    story.append(
        Paragraph(
            "Realized by: Abdeljalil Echiadmi",
            body_style
        )
    )

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AESSS | Rock Classification",
    page_icon="🪨",
    layout="wide"
)


# ==================================================
# 3. SESSION HISTORY
# ==================================================

if "analysis_history" not in st.session_state:

    st.session_state.analysis_history = []


# ==================================================
# 4. DESIGN - BLACK AND WHITE
# ==================================================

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
    color: white !important;
    font-size: 42px;
    letter-spacing: 3px;
}

.hero h2 {
    color: white !important;
}

.hero p {
    color: #dddddd !important;
}

.rock-card {
    border: 1px solid #cccccc;
    border-radius: 12px;
    padding: 15px;
    text-align: center;
    min-height: 130px;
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


# ==================================================
# 5. LOAD KNN MODEL AND SCALER
# ==================================================

@st.cache_resource
def load_models():

    model = joblib.load("knn_model.pkl")

    scaler = joblib.load("scaler.pkl")

    return model, scaler


try:

    knn_model, scaler = load_models()

except Exception as e:

    st.error(
        "The analysis service could not be initialized."
    )

    st.exception(e)

    st.stop()


# ==================================================
# 6. HEADER
# ==================================================

st.html("""
<div class="hero">

    <h2>AESSS</h2>

    <h1>ROCK CLASSIFICATION</h1>

    <p>AI-ASSISTED GEOLOGICAL ANALYSIS</p>

    <p>Discover and identify different types of rocks</p>

</div>
""")

st.write("")


# ==================================================
# 7. ROCK FAMILIES
# ==================================================

st.markdown(
    "### THREE MAIN TYPES OF ROCKS"
)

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


# ==================================================
# 8. IMAGE UPLOAD
# ==================================================

st.write("")

st.markdown(
    "### 1. UPLOAD ROCK IMAGE"
)

uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(
        uploaded_file
    ).convert("RGB")

    st.image(
        image,
        caption="Uploaded Rock Image",
        width=400
    )


# ==================================================
# 9. GEOLOGICAL CRITERIA
# ==================================================

st.write("")

st.markdown(
    "### 2. GEOLOGICAL CRITERIA"
)

st.write(
    "Select the characteristics that best describe your rock. "
    "If a characteristic is unknown, leave it as Not specified."
)

with st.form("rock_analysis_form"):

    col1, col2 = st.columns(2)

    # COLOR

    with col1:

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
                "Multicolored"
            ]
        )

    # TEXTURE

    with col2:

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
                "Fossiliferous"
            ]
        )

    # GRAIN SIZE

    with col1:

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

    # MINERALS

    with col2:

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
                "Not identified"
            ]
        )

    # HARDNESS

    with col1:

        hardness = st.selectbox(
            "Hardness (Mohs)",
            [
                "Not specified",
                "Very soft (1-2)",
                "Soft (2-3)",
                "Medium (3-5)",
                "Hard (5-6)",
                "Very hard (6-7)",
                "Extremely hard (7-10)"
            ]
        )

    # STRUCTURE

    with col2:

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
                "Porous"
            ]
        )

    # ACID REACTION

    with col1:

        acid_reaction = st.selectbox(
            "Reaction with Dilute HCl",
            [
                "Not tested",
                "Strong effervescence",
                "Weak effervescence",
                "No visible reaction"
            ]
        )

    # MAGNETISM

    with col2:

        magnetism = st.selectbox(
            "Magnetic Properties",
            [
                "Not tested",
                "Magnetic",
                "Weakly magnetic",
                "Non-magnetic"
            ]
        )

    # GEOLOGICAL SETTING

    with col1:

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
                "Hydrothermal environment"
            ]
        )

    # FOSSILS

    with col2:

        fossils = st.selectbox(
            "Fossils",
            [
                "Not specified",
                "Fossils present",
                "No visible fossils",
                "Possible fossil fragments"
            ]
        )

    additional_observations = st.text_area(
        "Additional Observations",
        placeholder=(
            "Describe other visible characteristics, "
            "such as fractures, veins, weathering or special features..."
        )
    )

    st.write("")

    analyze = st.form_submit_button(
        "ANALYZE ROCK",
        use_container_width=True
    )


# ==================================================
# 10. ROCK ANALYSIS
# ==================================================

if analyze:

    if uploaded_file is None:

        st.warning(
            "Please upload a rock image before starting the analysis."
        )

    else:

        with st.spinner(
            "Analyzing your rock. Please wait..."
        ):

            try:

                # ----------------------------------
                # STEP 1: KNN CLASSIFICATION
                # ----------------------------------

                img = np.array(image)

                img = cv2.cvtColor(
                    img,
                    cv2.COLOR_RGB2BGR
                )

                # Original feature extraction - preserved

                img = cv2.resize(
                    img,
                    (128, 128)
                )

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

                features = hist.reshape(
                    1,
                    -1
                )

                features_scaled = scaler.transform(
                    features
                )

                knn_prediction = knn_model.predict(
                    features_scaled
                )[0]

                probabilities = knn_model.predict_proba(
                    features_scaled
                )[0]

                confidence = float(
                    np.max(probabilities) * 100
                )

                # ----------------------------------
                # STEP 2: COLLECT CRITERIA
                # ----------------------------------

                criteria = {

                    "Color": color,

                    "Texture": texture,

                    "Grain size": grain_size,

                    "Visible minerals": (
                        ", ".join(minerals)
                        if minerals
                        else "Not specified"
                    ),

                    "Hardness": hardness,

                    "Geological structure": structure,

                    "Reaction with dilute HCl": acid_reaction,

                    "Magnetic properties": magnetism,

                    "Geological setting": geological_setting,

                    "Fossils": fossils,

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

                # ----------------------------------
                # STEP 3: GEMINI API
                # ----------------------------------

                api_key = st.secrets["GEMINI_API_KEY"]

                client = genai.Client(
                    api_key=api_key
                )

                model_name = st.secrets.get(
                    "GEMINI_MODEL",
                    "gemini-3.1-flash-lite"
                )

                prompt = f"""
You are ABDEL AI, a professional geological rock analysis assistant
for the AESSS Rock Classification academic project.

Analyze the uploaded rock image and all the geological criteria below.

GEOLOGICAL CRITERIA:

{criteria_text}

YOUR TASK:

Provide a complete, structured geological analysis in English.

1. ROCK IDENTIFICATION

- Give the most likely rock name.
- Give alternative possible rock names when appropriate.
- Explain the identification.

2. ROCK FAMILY

- Identify the most likely family:
  Igneous, Sedimentary or Metamorphic.
- Explain the geological evidence.

3. VISUAL DESCRIPTION

- Analyze color.
- Analyze texture.
- Analyze grain size.
- Describe visible structures and patterns.

4. MINERALOGICAL ANALYSIS

- Discuss minerals that may be present.
- Explain which observations support the mineral interpretation.
- Clearly distinguish visible evidence from assumptions.

5. GEOLOGICAL CLASSIFICATION

- Explain the possible geological formation.
- If Igneous, discuss possible intrusive or extrusive origin.
- If Sedimentary, discuss possible sedimentary processes.
- If Metamorphic, discuss possible metamorphic processes.

6. FINAL GEOLOGICAL CONCLUSION

- Give the most likely identification.
- Summarize the strongest supporting criteria.
- State the level of certainty qualitatively.

7. RECOMMENDATIONS

- Suggest useful additional observations or laboratory tests.
- Explain what would help confirm the identification.

IMPORTANT SCIENTIFIC RULES:

- Do not invent observations.
- Do not claim that uncertain minerals are confirmed.
- Image analysis cannot reliably establish exact mineral composition.
- Hardness cannot be measured from an image.
- Do not treat KNN confidence as geological certainty.
- If information is insufficient, clearly explain the limitations.
- Treat user-entered criteria as observations supplied by the user,
  not as independently verified facts.

Use clear headings, detailed explanations and professional geological
vocabulary. Make the analysis understandable to a geology student.
"""

                image_bytes = uploaded_file.getvalue()

                mime_type = (
                    uploaded_file.type
                    or "image/jpeg"
                )

                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        prompt,
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=mime_type
                        )
                    ]
                )

                # ----------------------------------
                # STEP 4: DISPLAY RESULT
                # ----------------------------------

                if response.text:

                    st.success(
                        "Rock analysis completed successfully!"
                    )

                    # Save in session history

                    st.session_state.analysis_history.append({

                        "Date": datetime.now().strftime(
                            "%Y-%m-%d %H:%M"
                        ),

                        "Rock family": str(knn_prediction),

                        "Image": uploaded_file.name,

                        "Criteria": criteria.copy(),

                        "Analysis": response.text

                    })

                    st.markdown("---")

                    st.markdown(
                        "## GEOLOGICAL ANALYSIS RESULT"
                    )

                    st.markdown(
                        response.text
                    )

                    # ----------------------------------
                    # STEP 5: CREATE PDF
                    # ----------------------------------

                    pdf_file = create_geological_pdf(

                        image_bytes=image_bytes,

                        criteria=criteria,

                        prediction=knn_prediction,

                        confidence=confidence,

                        analysis=response.text

                    )

                    st.write("")

                    st.download_button(

                        label="DOWNLOAD GEOLOGICAL REPORT PDF",

                        data=pdf_file,

                        file_name="AESSS_Geological_Analysis_Report.pdf",

                        mime="application/pdf",

                        use_container_width=True

                    )

                else:

                    st.warning(
                        "The analysis returned an empty result. "
                        "Please try again."
                    )


            # ----------------------------------
            # DEBUGGING: SHOW REAL ERROR
            # ----------------------------------

            except KeyError as e:

                st.error(
                    "A required configuration key is missing."
                )

                st.exception(e)

            except Exception as e:

                st.error(
                    "ANALYSIS ERROR"
                )

                st.exception(e)


# ==================================================
# 11. ANALYSIS HISTORY AND STATISTICS
# ==================================================

st.markdown("---")

st.markdown(
    "## ANALYSIS HISTORY"
)

history = st.session_state.analysis_history

if history:

    total_analyses = len(history)

    family_counts = {

        "Igneous": sum(
            1 for item in history
            if item["Rock family"] == "Igneous"
        ),

        "Sedimentary": sum(
            1 for item in history
            if item["Rock family"] == "Sedimentary"
        ),

        "Metamorphic": sum(
            1 for item in history
            if item["Rock family"] == "Metamorphic"
        )

    }

    st.markdown(
        "### STATISTICS"
    )

    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric(
        "Total analyses",
        total_analyses
    )

    stat2.metric(
        "Igneous",
        family_counts["Igneous"]
    )

    stat3.metric(
        "Sedimentary",
        family_counts["Sedimentary"]
    )

    stat4.metric(
        "Metamorphic",
        family_counts["Metamorphic"]
    )

    # HISTORY TABLE

    st.markdown(
        "### PREVIOUS ANALYSES"
    )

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

    # ----------------------------------
    # CSV EXPORT
    # ----------------------------------

    csv_buffer = io.StringIO()

    csv_fields = [

        "Date",

        "Rock family",

        "Image",

        "Criteria",

        "Analysis"

    ]

    writer = csv.DictWriter(
        csv_buffer,
        fieldnames=csv_fields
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


# ==================================================
# 12. FOOTER
# ==================================================

st.markdown("---")

st.markdown("""
<div style="
    text-align:center;
    padding:15px;
    color:#111111;
">

    <h3>AESSS</h3>

    <p><b>Academic Project</b></p>

    <p>Realized by: Abdeljalil Echiadmi</p>

    <p>AI-Assisted Rock Classification</p>

</div>
""", unsafe_allow_html=True)
