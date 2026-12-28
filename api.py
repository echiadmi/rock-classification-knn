
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import numpy as np
import cv2
import joblib

app = FastAPI(title="GMH Rock Classification API")

# Load your existing KNN model and scaler
model = joblib.load("knn_model.pkl")
scaler = joblib.load("scaler.pkl")


def extract_features(image_bytes):
    image_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid image")

    image = cv2.resize(image, (128, 128))
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    hist = cv2.calcHist(
        [hsv], [0, 1, 2], None,
        [8, 8, 8],
        [0, 180, 0, 256, 0, 256]
    )

    hist = cv2.normalize(hist, hist).flatten()
    return hist


@app.get("/")
def home():
    return {"message": "GMH Rock Classification API is running"}


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()

        features = extract_features(image_bytes)
        features = features.reshape(1, -1)

        features_scaled = scaler.transform(features)

        prediction = model.predict(features_scaled)[0]

        probabilities = model.predict_proba(features_scaled)[0]
        confidence = float(np.max(probabilities)) * 100

        return {
            "rock_type": str(prediction),
            "confidence": round(confidence, 2),
            "classes": model.classes_.tolist()
        }

    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": str(e)}
        )
