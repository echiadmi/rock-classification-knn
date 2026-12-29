
import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image
from google import genai
from google.genai import types

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="GMH | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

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
    st.error(f"Unable to load KNN model: {e}")
    st.stop()


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h2>GMH</h2>
    <h1>ROCK CLASSIFICATION</h1>
    <p>Artificial Intelligence • Machine Learning • KNN Algorithm</p>
    <p>Discover and identify different types of rocks</p>
</div>
""", unsafe_allow_html=True)

st.write("")


# ==========================================
# ROCK FAMILIES
# ==========================================

st.markdown("### THREE MAIN TYPES OF ROCKS")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="rock-card">
        <h4>IGNEOUS</h4>
        <p>Formed from cooled magma or lava.</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="rock-card">
        <h4>METAMORPHIC</h4>
        <p>Changed by heat and pressure.</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="rock-card">
        <h4>SEDIMENTARY</h4>
        <p>Formed from accumulated sediments.</p>
    </div>
    """, unsafe_allow_html=True)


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


# ==========================================
# GEOLOGICAL CRITERIA
# ==========================================

st.write("")
st.markdown("### 2. GEOLOGICAL CRITERIA")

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

    # OBSERVATIONS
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
        "ANALYZE WITH ABDEL AI",
        use_container_width=True
    )


# ==========================================
# ANALYSIS
# ==========================================

if analyze:

    if uploaded_file is None:
        st.warning(
            "Please upload a rock image before starting the analysis."
        )

    else:

        with st.spinner(
            "ABDEL AI is analyzing your rock..."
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

                # Preserve the original feature extraction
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
                # STEP 3: GEMINI API / ABDEL AI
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
for the GMH Rock Classification academic project.

Analyze the uploaded rock image and all the geological criteria below.

GEOLOGICAL CRITERIA:

{criteria_text}

KNN MACHINE LEARNING RESULT:

Predicted rock family: {knn_prediction}
KNN confidence: {confidence:.2f}%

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

6. KNN CLASSIFICATION
- Report the KNN predicted family and confidence.
- Compare the KNN result with your geological interpretation.
- Explain possible agreement or disagreement.

7. FINAL GEOLOGICAL CONCLUSION
- Give the most likely identification.
- Summarize the strongest supporting criteria.
- State the level of certainty qualitatively.

8. RECOMMENDATIONS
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
                # STEP 4: DISPLAY COMPLETE RESULTS
                # ----------------------------------

                st.success(
                    "Rock analysis completed successfully!"
                )

                st.markdown("---")

                st.markdown(
                    "## KNN CLASSIFICATION RESULT"
                )

                result_col1, result_col2 = st.columns(2)

                with result_col1:
                    st.metric(
                        "Predicted Rock Family",
                        str(knn_prediction)
                    )

                with result_col2:
                    st.metric(
                        "KNN Confidence",
                        f"{confidence:.2f}%"
                    )

                st.markdown("---")

                st.markdown(
                    "## ABDEL AI - COMPLETE GEOLOGICAL ANALYSIS"
                )

                if response.text:
                    st.markdown(response.text)
                else:
                    st.warning(
                        "ABDEL AI returned an empty response. "
                        "Please try again."
                    )

            except KeyError:
                st.error(
                    "GEMINI_API_KEY is missing. "
                    "Please check Streamlit Secrets."
                )

            except Exception as e:
                st.error(
                    f"ABDEL AI analysis error: {e}"
                )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3>GMH</h3>
    <p><b>Academic Project</b></p>
    <p>Realized by: Abdeljalil Echiadmi &amp; Walid Et-Tatta</p>
    <p>Rock Classification using KNN Algorithm</p>
</div>
""", unsafe_allow_html=True)
