
import streamlit as st
import numpy as np
import cv2
import joblib
import os
from PIL import Image

# =========================
# PAGE CONFIGURATION
# =========================

st.set_page_config(
    page_title="GMH | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

# =========================
# LOAD MODEL AND SCALER
# =========================

@st.cache_resource
def load_models():
    model = joblib.load("knn_model.pkl")
    scaler = joblib.load("scaler.pkl")
    return model, scaler

try:
    model, scaler = load_models()
except Exception as e:
    st.error("Unable to load the classification model.")
    st.stop()

# =========================
# CUSTOM DESIGN
# =========================

st.markdown("""
<style>
.stApp {
    background-color: #ffffff;
    color: #111111;
}

header {
    background-color: transparent;
}

.hero {
    background: linear-gradient(135deg, #111111, #333333);
    padding: 65px 25px;
    border-radius: 18px;
    text-align: center;
    color: white;
    margin-top: 20px;
    margin-bottom: 35px;
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero p {
    color: #dddddd;
    font-size: 17px;
    line-height: 1.8;
}

.tag {
    color: #cccccc;
    letter-spacing: 3px;
    font-size: 12px;
}

.section-title {
    text-align: center;
    font-size: 27px;
    font-weight: bold;
    color: #111111;
    margin-top: 25px;
}

.subtitle {
    text-align: center;
    color: #777777;
    margin-bottom: 25px;
}

div.stButton > button {
    background-color: #111111;
    color: white;
    border: 1px solid #111111;
    border-radius: 8px;
    padding: 12px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background-color: #444444;
    color: white;
    border-color: #444444;
}

.result-box {
    background: #171717;
    color: white;
    padding: 30px;
    border-radius: 15px;
    text-align: center;
    margin-top: 20px;
}

.footer {
    text-align: center;
    color: #888888;
    border-top: 1px solid #eeeeee;
    padding: 25px;
    margin-top: 60px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# HEADER AND LOGO
# =========================

col1, col2 = st.columns([1, 4])

with col1:
    if os.path.exists("logo_ecole.webp"):
        st.image("logo_ecole.webp", width=125)

with col2:
    st.markdown("""
    <h2 style="margin-top:25px; color:#111;">
        GMH
    </h2>
    <p style="color:#777;">ROCK CLASSIFICATION PROJECT</p>
    """, unsafe_allow_html=True)

st.divider()

# =========================
# LANDING PAGE
# =========================

st.markdown("""
<div class="hero">
    <div class="tag">GMH • ARTIFICIAL INTELLIGENCE</div>
    <h1>DISCOVER THE WORLD OF ROCKS</h1>
    <p>
        Every rock has a story. Let AI reveal it.<br>
        Explore the geological identity of rocks
        using our intelligent KNN classification system.
    </p>
</div>
""", unsafe_allow_html=True)

# =========================
# ROCK TYPES
# =========================

st.markdown(
    '<div class="section-title">EXPLORE ROCK CLASSIFICATION</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Three major geological rock categories</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div style="border:1px solid #dddddd; padding:20px;
    border-radius:12px; text-align:center;">
        <h3>IGNEOUS</h3>
        <p style="color:#777;">Formed from cooled magma or lava.</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div style="border:1px solid #dddddd; padding:20px;
    border-radius:12px; text-align:center;">
        <h3>METAMORPHIC</h3>
        <p style="color:#777;">Transformed by heat and pressure.</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div style="border:1px solid #dddddd; padding:20px;
    border-radius:12px; text-align:center;">
        <h3>SEDIMENTARY</h3>
        <p style="color:#777;">Formed through accumulated sediments.</p>
    </div>
    """, unsafe_allow_html=True)

# =========================
# IMAGE UPLOAD
# =========================

st.markdown("---")

st.markdown(
    '<div class="section-title">IDENTIFY YOUR ROCK</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Upload a rock image to discover its geological classification.</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, PNG"
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")

    left, right = st.columns([1, 1])

    with left:
        st.image(
            image,
            caption="Your uploaded rock image",
            use_container_width=True
        )

    with right:
        st.markdown("### Ready for analysis?")
        st.write("Click the button below to identify your rock.")

        if st.button("CLASSIFY ROCK"):

            with st.spinner("Analyzing rock image..."):

                # Convert image to OpenCV format
                image_array = np.array(image)
                image_bgr = cv2.cvtColor(
                    image_array,
                    cv2.COLOR_RGB2BGR
                )

                # Extract the same features used during training
                resized = cv2.resize(image_bgr, (128, 128))

                hsv = cv2.cvtColor(
                    resized,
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

                # Scale and predict
                scaled_features = scaler.transform(features)
                prediction = model.predict(scaled_features)[0]

            st.markdown(f"""
            <div class="result-box">
                <p style="color:#cccccc; letter-spacing:2px;">
                    PREDICTED ROCK TYPE
                </p>
                <h1 style="color:white; font-size:35px;">
                    {prediction}
                </h1>
                <p style="color:#cccccc;">
                    Classification completed successfully
                </p>
            </div>
            """, unsafe_allow_html=True)

# =========================
# FOOTER
# =========================

st.markdown("""
<div class="footer">
    <h3 style="color:#222;">GMH</h3>
    <p>Rock Classification Using K-Nearest Neighbors (KNN)</p>
    <p>Abdeljalil Echiadmi & Walid Et-Tatta</p>
    <p>Academic Project • Geological Classification</p>
</div>
""", unsafe_allow_html=True)
