
import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image

st.set_page_config(
    page_title="GMH | Rock Classification",
    page_icon="🪨",
    layout="wide"
)

# Load KNN model and scaler
@st.cache_resource
def load_models():
    return joblib.load("knn_model.pkl"), joblib.load("scaler.pkl")

try:
    knn_model, scaler = load_models()
except Exception as e:
    st.error(f"Model loading error: {e}")
    st.stop()

# Professional black and white design
st.markdown("""
<style>
.stApp {
    background-color: #ffffff;
    color: #111111;
}
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}
header {visibility: hidden;}

.header {
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 2px solid #111;
    padding: 15px 0 25px 0;
}
.header img {
    width: 115px;
    height: 115px;
    object-fit: contain;
}
.header-title {
    text-align: center;
    flex: 1;
}
.header-title h1 {
    font-size: 43px;
    letter-spacing: 5px;
    color: #111;
    margin: 0;
}
.header-title p {
    color: #555;
    letter-spacing: 2px;
}
.hero {
    background: #111;
    color: white;
    padding: 35px;
    border-radius: 14px;
    text-align: center;
    margin-top: 25px;
}
.hero h2 {
    color: white;
    font-size: 32px;
}
.hero p {color: #ddd;}
.stButton button {
    background: #111;
    color: white;
    border-radius: 8px;
    border: 1px solid #111;
    width: 100%;
    height: 48px;
    font-weight: bold;
}
.stButton button:hover {
    background: #444;
    color: white;
}
.rock-box {
    border: 1px solid #ddd;
    padding: 18px;
    border-radius: 12px;
    text-align: center;
}
.footer {
    text-align: center;
    border-top: 1px solid #111;
    padding: 22px;
    margin-top: 35px;
    color: #555;
}
</style>
""", unsafe_allow_html=True)

# Header with college logo
try:
    logo = Image.open("logo_ecole.webp")
    col_logo, col_title = st.columns([1, 4])
    with col_logo:
        st.image(logo, width=115)
    with col_title:
        st.markdown("""
        <div class="header-title">
            <h1>GMH</h1>
            <p>GEOLOGY • MINERALOGY • HERITAGE</p>
        </div>
        """, unsafe_allow_html=True)
except Exception:
    st.markdown("<h1 style='text-align:center'>GMH</h1>",
                unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h2>ROCK CLASSIFICATION</h2>
    <p>Intelligent Rock Identification Using Machine Learning</p>
    <p>Powered by K-Nearest Neighbors (KNN)</p>
</div>
""", unsafe_allow_html=True)

st.write("")

st.markdown("### THREE MAIN ROCK TYPES")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="rock-box">
    <h3>IGNEOUS</h3>
    <p>Formed from cooled magma or lava.</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="rock-box">
    <h3>METAMORPHIC</h3>
    <p>Changed by heat and pressure.</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="rock-box">
    <h3>SEDIMENTARY</h3>
    <p>Formed from accumulated sediments.</p>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.markdown("### ROCK IDENTIFICATION")
st.write("Upload a rock image to discover its geological classification.")

uploaded_file = st.file_uploader(
    "Upload your rock image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    left, right = st.columns(2)

    with left:
        st.image(image, caption="Uploaded Rock",
                 use_container_width=True)

    with right:
        st.markdown("#### KNN ANALYSIS")

        if st.button("CLASSIFY ROCK"):
            with st.spinner("Analyzing image..."):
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

            st.success("Classification completed!")
            st.markdown(f"## {prediction.upper()}")
            st.write("Predicted using K-Nearest Neighbors.")

st.markdown("""
<div class="footer">
    <h3>GMH | ACADEMIC PROJECT</h3>
    <p>Realized by</p>
    <b>Abdeljalil Echiadmi & Walid Et-Tatta</b>
    <p>Rock Classification Using KNN Algorithm</p>
</div>
""", unsafe_allow_html=True)
