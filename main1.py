from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import librosa
import numpy as np
import joblib
import os
import tempfile

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "C:/minor_final/backend/audio_model.joblib"
ENCODER_PATH = "C:/minor_final/backend/label_encoder.joblib"
SCALER_PATH = "C:/minor_final/backend/scaler.joblib"

try:
    model = joblib.load(MODEL_PATH)
    encoder = joblib.load(ENCODER_PATH)
    scaler = joblib.load(SCALER_PATH)
except Exception as e:
    raise RuntimeError(f"Model or preprocessing files not found: {e}")

observed_emotions = {
    "01": "neutral",
    "02": "calm",
    "03": "happy",
    "04": "sad",
    "05": "angry",
    "06": "fearful",
    "07": "disgust",
    "08": "surprised"
}

def extract_features(file_path):
    try:
        print(f"🔍 Extracting features from: {file_path}")
        audio, sample_rate = librosa.load(file_path, sr=22050)

        if np.max(audio) < 1e-5:
            print("⚠️ Skipped due to silence or too low volume")
            return None

        mfccs = np.mean(librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=40).T, axis=0)
        chroma = np.mean(librosa.feature.chroma_stft(y=audio, sr=sample_rate).T, axis=0)
        contrast = np.mean(librosa.feature.spectral_contrast(y=audio, sr=sample_rate).T, axis=0)
        tonnetz = np.mean(librosa.feature.tonnetz(y=librosa.effects.harmonic(audio), sr=sample_rate).T, axis=0)
        zcr = np.mean(librosa.feature.zero_crossing_rate(y=audio))
        rms = np.mean(librosa.feature.rms(y=audio))

        return np.hstack((mfccs, chroma, contrast, tonnetz, zcr, rms))
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return None

def predict_emotion(file_path):
    features = extract_features(file_path)
    if features is None:
        return "Error: Could not extract features"
    
    features_scaled = scaler.transform([features])  

    prediction = model.predict(features_scaled)  
    
    return encoder.inverse_transform(prediction)[0]

@app.post("/predict_audio")
async def predict_audio(file: UploadFile = File(...)):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        emotion = predict_emotion(tmp_path)

        os.remove(tmp_path)  

        return {"emotion": emotion}

    except Exception as e:
        return {"error": f"Server error: {str(e)}"}
