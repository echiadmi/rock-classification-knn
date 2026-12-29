
import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image
from google import genai
from google.genai import types

st.set_page_config(
    page_title="GMH | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

# Black & white design
st.markdown("""
<style>
.stApp {
    background: #ffffff;
    color: #111111;
}
header {visibility: hidden;}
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
.hero p {color: #dddddd;}
.section {
    border: 1px solid #222222;
    border-radius: 15px;
    padding: 22px;
    background: white;
}
.rock-card {
    border: 1px solid #cccccc;
    border-radius: 12px;
    padding: 15px;
    text-align: center;
}
.rock-card h4 {color: #111111;}
footer {visibility: hidden;}
.stButton button {
    background: #111111;
    color: white;
    border-radius: 10px;
    border: 1px solid black;
    width: 100%;
    height: 48px;
    font-weight: bold;
}
.stButton button:hover {
    background: #444444;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# Load trained model
@st.cache_resource
def load_models():
    model = joblib.load("knn_model.pkl")
    scaler = joblib.load("scaler.pkl")
    return model, scaler


try:
    knn_model, scaler = load_models()
except Exception:
    st.error("Unable to load the trained model. Check model files.")
    st.stop()


# Header
st.markdown("""
<div class="hero">
    <h2>GMH</h2>
    <h1>ROCK CLASSIFICATION</h1>
    <p>Artificial Intelligence • Machine Learning • KNN Algorithm</p>
    <p>Discover and identify different types of rocks</p>
</div>
""", unsafe_allow_html=True)

st.write("")


# Rock types
st.markdown("### THREE MAIN TYPES OF ROCKS")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        '<div class="rock-card"><h4>IGNEOUS</h4>'
        '<p>Formed from cooled magma or lava.</p></div>',
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        '<div class="rock-card"><h4>METAMORPHIC</h4>'
        '<p>Changed by heat and pressure.</p></div>',
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        '<div class="rock-card"><h4>SEDIMENTARY</h4>'
        '<p>Formed from accumulated sediments.</p></div>',
        unsafe_allow_html=True
    )


# Image upload
st.write("")
st.markdown("### ROCK IDENTIFICATION")
st.write(
    "Upload an image of a rock and let our KNN model predict its type."
)

uploaded_file = st.file_uploader(
    "Choose a rock image (optional if you enter geological criteria)",
    type=["jpg", "jpeg", "png"]
)


# Geological criteria
st.write("")
st.markdown("### GEOLOGICAL CRITERIA")
st.write(
    "Upload a rock image, enter its visible characteristics, or provide both."
)

left, right = st.columns([1, 1])

image_bytes = None
image_type = None


# LEFT SIDE: IMAGE AND KNN
with left:

    st.markdown("#### ROCK IMAGE")

    if uploaded_file:

        image = Image.open(uploaded_file).convert("RGB")
        image_bytes = uploaded_file.getvalue()
        image_type = uploaded_file.type or "image/jpeg"

        st.image(
            image,
            caption="Your Rock Image",
            use_container_width=True
        )

        if st.button("CLASSIFY ROCK WITH KNN"):

            with st.spinner("KNN is analyzing the rock image..."):

                img = np.array(image)
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                img = cv2.resize(img, (128, 128))

                hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

                hist = cv2.calcHist(
                    [hsv], [0, 1, 2], None,
                    [8, 8, 8],
                    [0, 180, 0, 256, 0, 256]
                )

                hist = cv2.normalize(hist, hist).flatten()

                features = hist.reshape(1, -1)
                features_scaled = scaler.transform(features)

                prediction = knn_model.predict(features_scaled)[0]

                probabilities = knn_model.predict_proba(
                    features_scaled
                )[0]

                confidence = float(np.max(probabilities)) * 100

                st.session_state["gmh_prediction"] = str(prediction)
                st.session_state["gmh_confidence"] = confidence

    else:
        st.info(
            "No image uploaded. You can still request a text-based ABDEL AI analysis."
        )


    # KNN result
    if st.session_state.get("gmh_prediction"):

        st.success("KNN classification completed!")

        st.markdown(
            f"## {st.session_state['gmh_prediction'].upper()}"
        )

        st.write(
            f"KNN confidence: **{st.session_state['gmh_confidence']:.2f}%**"
        )

        st.caption(
            "Confidence represents the proportion of KNN neighbors voting "
            "for this class; it is not a guarantee of correctness."
        )

    elif uploaded_file is None:

        st.caption(
            "KNN image classification requires an uploaded image."
        )


# RIGHT SIDE: GEOLOGICAL CRITERIA
with right:

    st.markdown("#### ENTER ROCK CHARACTERISTICS")

    rock_color = st.text_input(
        "Color",
        placeholder="Example: dark grey, white, reddish..."
    )

    rock_texture = st.text_input(
        "Texture",
        placeholder="Example: rough, smooth, glassy, porous..."
    )

    grain_size = st.text_input(
        "Grain size",
        placeholder="Example: fine-grained, medium, coarse..."
    )

    minerals = st.text_input(
        "Visible minerals",
        placeholder="Example: quartz, feldspar, mica (if known)..."
    )

    hardness = st.text_input(
        "Hardness",
        placeholder="Example: soft, hard, scratches glass, unknown..."
    )

    structure = st.text_input(
        "Geological structure",
        placeholder="Example: layers, bands, fractures, fossils..."
    )

    extra_notes = st.text_area(
        "Additional observations",
        placeholder="Write any other details about the rock...",
        height=90
    )


    # ABDEL AI ANALYSIS
    if st.button("ANALYZE WITH ABDEL AI"):

        criteria = {
            "Color": rock_color,
            "Texture": rock_texture,
            "Grain size": grain_size,
            "Visible minerals": minerals,
            "Hardness": hardness,
            "Geological structure": structure,
            "Additional observations": extra_notes
        }

        entered_criteria = {
            key: value.strip()
            for key, value in criteria.items()
            if value and value.strip()
        }

        if not uploaded_file and not entered_criteria:

            st.warning(
                "Please upload a rock image or enter at least one "
                "geological criterion."
            )

        else:

            try:

                api_key = st.secrets["GEMINI_API_KEY"]
                client = genai.Client(api_key=api_key)

                model_name = st.secrets.get(
                    "GEMINI_MODEL",
                    "gemini-3.1-flash-lite"
                )

                prediction = st.session_state.get("gmh_prediction")
                confidence = st.session_state.get("gmh_confidence")

                criteria_text = (
                    "\n".join(
                        f"- {key}: {value}"
                        for key, value in entered_criteria.items()
                    )
                    if entered_criteria
                    else "No additional geological criteria were provided."
                )

                knn_context = (
                    f"KNN image prediction: {prediction} "
                    f"(confidence: {confidence:.2f}%)."
                    if prediction is not None and uploaded_file
                    else "No KNN prediction is available for this request."
                )

                prompt = f"""
You are a careful geology assistant helping with the GMH Rock Classification project.

Your assistant name is ABDEL AI.

User-provided geological criteria:
{criteria_text}

{knn_context}

Analyze the uploaded image if one is provided, and consider the user's
written observations. Distinguish clearly between visible evidence,
user-provided information, and uncertain hypotheses.

Return the analysis in clear English with these sections:

1. Possible rock name (give alternatives if uncertain).
2. Most likely rock family: Igneous, Sedimentary, or Metamorphic.
3. Visible or reported texture, grain size, color, layering, and structures.
4. Minerals that may be present; mark these as tentative unless verified.
5. Possible geological formation.
6. Comparison with the KNN prediction, if available.
7. Limitations and what laboratory tests would be needed for confirmation.

Do not invent measurements or claim certainty. An image or text description
alone cannot confirm exact mineral composition, hardness, or geological origin.
If the information is insufficient, clearly say what is missing.
"""

                contents = [prompt]

                if uploaded_file:

                    contents.append(
                        types.Part.from_bytes(
                            data=image_bytes,
                            mime_type=image_type
                        )
                    )

                with st.spinner(
                    "ABDEL AI is analyzing the rock information..."
                ):

                    response = client.models.generate_content(
                        model=model_name,
                        contents=contents
                    )

                st.markdown("### ABDEL AI GEOLOGICAL ANALYSIS")

                st.write(
                    response.text or "ABDEL AI returned an empty response."
                )

            except KeyError:

                st.error(
                    "GEMINI_API_KEY is missing. Add it in "
                    "Streamlit App settings → Secrets."
                )

            except Exception as e:

                st.error(f"ABDEL AI API error: {e}")


# Footer
st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3>GMH</h3>
    <p><b>Academic Project</b></p>
    <p>Realized by: Abdeljalil Echiadmi &amp; Walid Et-Tatta</p>
    <p>Rock Classification using KNN Algorithm</p>
</div>
""", unsafe_allow_html=True)
