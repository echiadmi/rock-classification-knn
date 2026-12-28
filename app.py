
import streamlit as st
import cv2
import numpy as np
import joblib
from PIL import Image

# Load trained model and scaler
knn_model = joblib.load("knn_model.pkl")
scaler = joblib.load("scaler.pkl")

st.set_page_config(
    page_title="Rock Classification",
    page_icon="🪨"
)

st.title("🪨 Rock Classification System")
st.write("Upload an image to identify the type of rock.")

uploaded_file = st.file_uploader(
    "Choose a rock image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded Rock Image", use_container_width=True)

    if st.button("Classify Rock"):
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
        st.subheader(f"Predicted Rock Type: {prediction}")
