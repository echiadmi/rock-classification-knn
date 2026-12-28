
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

.hero p {
    color: #dddddd;
}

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

.rock-card h4 {
    color: #111111;
}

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
except Exception as e:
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


st.write("")
st.markdown("### ROCK IDENTIFICATION")
st.write(
    "Upload an image of a rock and let our KNN model predict its type."
)


uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"]
)


if uploaded_file:

    image = Image.open(uploaded_file).convert("RGB")
    image_bytes = uploaded_file.getvalue()

    left, right = st.columns([1, 1])

    with left:
        st.image(
            image,
            caption="Your Rock Image",
            use_container_width=True
        )

    with right:

        st.markdown("#### CLASSIFICATION")

        if st.button("CLASSIFY ROCK"):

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
                st.session_state["gmh_image_bytes"] = image_bytes
                st.session_state["gmh_image_type"] = uploaded_file.type

        # Display KNN result
        if st.session_state.get("gmh_prediction"):

            prediction = st.session_state["gmh_prediction"]
            confidence = st.session_state["gmh_confidence"]

            st.success("KNN classification completed!")

            st.markdown(f"## {prediction.upper()}")

            st.write(
                f"KNN confidence: **{confidence:.2f}%**"
            )

            st.caption(
                "Confidence is the proportion of neighbors voting "
                "for this class; it is not a guarantee that the "
                "identification is correct."
            )

            st.markdown("---")

            st.markdown("#### GEMINI GEOLOGICAL ANALYSIS")

            if st.button("ANALYZE WITH GEMINI AI"):

                try:

                    api_key = st.secrets["GEMINI_API_KEY"]

                    client = genai.Client(
                        api_key=api_key
                    )

                    model_name = st.secrets.get(
                        "GEMINI_MODEL",
                        "gemini-3.5-flash-lite"
                    )

                    with st.spinner(
                        "Gemini is analyzing the visible rock features..."
                    ):

                        response = client.models.generate_content(
                            model=model_name,
                            contents=[
                                types.Part.from_bytes(
                                    data=st.session_state[
                                        "gmh_image_bytes"
                                    ],
                                    mime_type=st.session_state[
                                        "gmh_image_type"
                                    ]
                                ),

                                f"""
You are a careful geology assistant.

The image classification model KNN predicted: {prediction}.
KNN confidence: {confidence:.2f}%.

Analyze only what can reasonably be inferred
from the uploaded image.

Return these sections in clear English:

1. Possible rock name (give alternatives if uncertain).
2. Visible texture, grain size, color, layering, and structures.
3. Possible rock family and geological formation.
4. Minerals that may be visible, clearly marking them as tentative.
5. Short explanation of how the visual evidence relates
   to the KNN result.
6. Limitations: state that mineral composition, hardness,
   and exact geological origin cannot be confirmed
   from an image alone.

Do not claim certainty or invent laboratory measurements.

If the image is unclear or is not a rock, say so.
"""
                            ]
                        )

                    st.markdown("**Gemini AI analysis**")

                    st.write(
                        response.text or
                        "Gemini returned an empty response."
                    )

                except KeyError:

                    st.error(
                        "GEMINI_API_KEY is missing. Add it in "
                        "Streamlit App settings → Secrets."
                    )

                except Exception as e:

                    st.error(f"Gemini API error: {e}")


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
