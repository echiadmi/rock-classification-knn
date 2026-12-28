
import streamlit as st
import numpy as np
import cv2
import joblib
import os
from PIL import Image

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="GMH | Rock Identification",
    page_icon="🪨",
    layout="wide"
)

# =====================================
# LOAD MODEL AND SCALER
# =====================================

@st.cache_resource
def load_models():
    model = joblib.load("knn_model.pkl")
    scaler = joblib.load("scaler.pkl")
    return model, scaler

try:
    model, scaler = load_models()
except Exception:
    st.error("Unable to load the model or scaler. Check your files.")
    st.stop()

# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #ffffff;
    color: #111111;
}

header {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

.hero {
    background: linear-gradient(135deg, #080808, #383838);
    padding: 65px 25px;
    border-radius: 18px;
    text-align: center;
    margin-top: 25px;
    margin-bottom: 35px;
}

.hero-tag {
    color: #cccccc;
    font-size: 12px;
    letter-spacing: 3px;
    margin-bottom: 20px;
}

.hero h1 {
    color: #ffffff;
    font-size: 43px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 15px;
}

.hero p {
    color: #dddddd;
    font-size: 17px;
    line-height: 1.8;
}

.hero-line {
    width: 65px;
    height: 3px;
    background: white;
    margin: 25px auto;
    border-radius: 5px;
}

.section-title {
    text-align: center;
    font-size: 28px;
    font-weight: 800;
    color: #111111;
    margin-top: 35px;
}

.section-subtitle {
    text-align: center;
    color: #777777;
    margin-bottom: 30px;
}

.rock-card {
    border: 1px solid #dddddd;
    padding: 25px 15px;
    border-radius: 12px;
    text-align: center;
    background: #fafafa;
    min-height: 145px;
}

.rock-card h3 {
    color: #111111;
    font-size: 19px;
}

.rock-card p {
    color: #777777;
    font-size: 14px;
}

div.stButton > button {
    background-color: #111111;
    color: white;
    border: 1px solid #111111;
    border-radius: 9px;
    width: 100%;
    padding: 12px;
    font-weight: bold;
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
    border-top: 1px solid #eeeeee;
    margin-top: 60px;
    padding: 30px;
    color: #777777;
}

.footer h3 {
    color: #111111;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# HEADER
# =====================================

logo_col, title_col = st.columns([1, 4])

with logo_col:
    if os.path.exists("logo_ecole.webp"):
        st.image("logo_ecole.webp", width=130)

with title_col:
    st.markdown("""
    <div style="padding-top:15px;">
        <h2 style="color:#111111;">GMH</h2>
        <p style="color:#777777; letter-spacing:2px;">
            GEOLOGY • MINING • HYDROGEOLOGY
        </p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# =====================================
# LANDING PAGE
# =====================================

st.markdown("""
<div class="hero">

    <div class="hero-tag">
        GMH • ARTIFICIAL INTELLIGENCE PROJECT
    </div>

    <h1>DISCOVER THE WORLD OF ROCKS</h1>

    <div class="hero-line"></div>

    <p>
        Every rock has a story. Let AI reveal it.
        <br>
        Upload a rock image and explore its geological identity
        with our intelligent KNN classification system.
    </p>

</div>
""", unsafe_allow_html=True)

# =====================================
# ROCK CLASSIFICATION CATEGORIES
# =====================================

st.markdown("""
<div class="section-title">
    EXPLORE ROCK CLASSIFICATION
</div>

<div class="section-subtitle">
    Discover the three major geological rock categories.
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="rock-card">
        <h3>IGNEOUS</h3>
        <p>Formed from cooled magma or lava.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="rock-card">
        <h3>METAMORPHIC</h3>
        <p>Transformed by heat and pressure.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="rock-card">
        <h3>SEDIMENTARY</h3>
        <p>Formed through accumulated sediments.</p>
    </div>
    """, unsafe_allow_html=True)

# =====================================
# IMAGE UPLOAD SECTION
# =====================================

st.markdown("---")

st.markdown("""
<div class="section-title">
    IDENTIFY YOUR ROCK
</div>

<div class="section-subtitle">
    Upload a clear rock image to discover its geological classification.
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Upload your rock image",
    type=["jpg", "jpeg", "png"],
    help="Maximum file size: 200 MB. Supported formats: JPG, PNG."
)

# =====================================
# IMAGE PROCESSING AND PREDICTION
# =====================================

if uploaded_file is not None:

    try:
        image = Image.open(uploaded_file).convert("RGB")

        image_col, result_col = st.columns([1, 1])

        with image_col:
            st.image(
                image,
                caption="Uploaded Rock Image",
                use_container_width=True
            )

        with result_col:
            st.markdown("### Ready for analysis?")
            st.write(
                "Our KNN model will analyze the visual features "
                "of your rock image."
            )

            if st.button("CLASSIFY ROCK"):

                with st.spinner("Analyzing your rock..."):

                    # Convert RGB to BGR
                    image_array = np.array(image)
                    image_bgr = cv2.cvtColor(
                        image_array,
                        cv2.COLOR_RGB2BGR
                    )

                    # Resize image
                    resized = cv2.resize(
                        image_bgr,
                        (128, 128)
                    )

                    # Convert to HSV
                    hsv = cv2.cvtColor(
                        resized,
                        cv2.COLOR_BGR2HSV
                    )

                    # Extract histogram features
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

                    # Scale features
                    features = hist.reshape(1, -1)
                    scaled_features = scaler.transform(features)

                    # Predict rock type
                    prediction = model.predict(scaled_features)[0]

                st.markdown(f"""
                <div class="result-box">

                    <p style="color:#cccccc; letter-spacing:2px;">
                        CLASSIFICATION RESULT
                    </p>

                    <h1 style="color:white; font-size:35px;">
                        {prediction}
                    </h1>

                    <p style="color:#cccccc;">
                        Rock classification completed successfully.
                    </p>

                </div>
                """, unsafe_allow_html=True)

    except Exception as e:
        st.error("An error occurred while processing the image.")
        st.exception(e)

# =====================================
# FOOTER
# =====================================

st.markdown("""
<div class="footer">

    <h3>GMH</h3>

    <p>
        Rock Classification Using K-Nearest Neighbors (KNN)
    </p>

    <p>
        Developed by Abdeljalil Echiadmi & Walid Et-Tatta
    </p>

    <p style="font-size:12px;">
        Academic Project • GMH
    </p>

</div>
""", unsafe_allow_html=True)
