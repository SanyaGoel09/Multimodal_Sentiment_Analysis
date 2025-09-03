import os
import shutil
import torch
import joblib
import librosa
import numpy as np
import cv2
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from torchvision import transforms
from moviepy.editor import VideoFileClip
from transformers import RobertaTokenizer, RobertaForSequenceClassification
import speech_recognition as sr
import warnings
warnings.filterwarnings("ignore")

class CNN(torch.nn.Module):
    def __init__(self):
        super(CNN, self).__init__()
        self.conv1 = torch.nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = torch.nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.conv3 = torch.nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv4 = torch.nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.pool = torch.nn.MaxPool2d(kernel_size=2, stride=2)
        self.dropout1 = torch.nn.Dropout(0.1)
        self.dropout2 = torch.nn.Dropout(0.2)
        self.fc1 = torch.nn.Linear(256 * 6 * 6, 512)
        self.fc2 = torch.nn.Linear(512, 7)

    def forward(self, x):
        x = torch.nn.functional.relu(self.conv1(x))
        x = torch.nn.functional.relu(self.conv2(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = torch.nn.functional.relu(self.conv3(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = torch.nn.functional.relu(self.conv4(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = x.view(x.size(0), -1)
        x = torch.nn.functional.relu(self.fc1(x))
        x = self.dropout2(x)
        x = self.fc2(x)
        return x

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
video_model = CNN().to(device)
video_model.load_state_dict(torch.load("model_file (1).pth", map_location=device))
video_model.eval()

audio_model = joblib.load("audio_model.joblib")
scaler = joblib.load("scaler.joblib")
encoder = joblib.load("label_encoder.joblib")

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

text_tokenizer = RobertaTokenizer.from_pretrained("roberta_finetuned_twitter")
text_model = RobertaForSequenceClassification.from_pretrained("roberta_finetuned_twitter").to(device)
text_model.eval()

video_class_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']
audio_to_video_mapping = {
    "angry": "Angry", "disgust": "Disgust", "fearful": "Fear",
    "happy": "Happy", "neutral": "Neutral", "calm": "Neutral",
    "sad": "Sad", "surprised": "Surprise"
}
transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Grayscale(),
    transforms.Resize((48, 48)),
    transforms.ToTensor()
])

def extract_audio_from_video(video_path, output_path):
    clip = VideoFileClip(video_path)
    if clip.audio is None:
        raise ValueError("No audio found in video")
    clip.audio.write_audiofile(output_path, codec='pcm_s16le', verbose=False, logger=None)

def extract_audio_features(file_path):
    audio, sample_rate = librosa.load(file_path, sr=22050)
    mfccs = np.mean(librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=40).T, axis=0)
    chroma = np.mean(librosa.feature.chroma_stft(y=audio, sr=sample_rate).T, axis=0)
    contrast = np.mean(librosa.feature.spectral_contrast(y=audio, sr=sample_rate).T, axis=0)
    tonnetz = np.mean(librosa.feature.tonnetz(y=librosa.effects.harmonic(audio), sr=sample_rate).T, axis=0)
    zcr = np.mean(librosa.feature.zero_crossing_rate(y=audio))
    rms = np.mean(librosa.feature.rms(y=audio))
    return np.hstack((mfccs, chroma, contrast, tonnetz, zcr, rms))

def extract_text_from_audio(audio_path):
    recognizer = sr.Recognizer()
    with sr.AudioFile(audio_path) as source:
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio)
    except:
        return None

def analyze_text_sentiment(text):
    inputs = text_tokenizer(text, return_tensors='pt', padding=True, truncation=True, max_length=512).to(device)
    with torch.no_grad():
        outputs = text_model(**inputs)
        logits = outputs.logits
        prediction = logits.argmax(dim=-1).item()
    return ['negative', 'neutral', 'positive'][prediction]

def predict_video_emotion(video_path):
    cap = cv2.VideoCapture(video_path)
    frame_count = 0
    emotions = []
    while True:
        ret, frame = cap.read()
        if not ret or frame_count > 50:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            roi = gray[y:y+h, x:x+w]
            if roi.size == 0:
                continue
            roi = transform(roi).unsqueeze(0).to(device)
            with torch.no_grad():
                output = video_model(roi)
                pred = output.argmax(dim=1).item()
                emotions.append(video_class_labels[pred])
            break
        frame_count += 1
    cap.release()
    return max(set(emotions), key=emotions.count) if emotions else "No face detected"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze/")
async def analyze_video(file: UploadFile = File(...)):
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    video_path = os.path.join(temp_dir, file.filename)
    
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        audio_path = os.path.join(temp_dir, "audio.wav")
        extract_audio_from_video(video_path, audio_path)

        try:
            audio_features = extract_audio_features(audio_path)
            audio_scaled = scaler.transform([audio_features])
            audio_pred = encoder.inverse_transform(audio_model.predict(audio_scaled))[0]
            audio_emotion = audio_to_video_mapping.get(audio_pred.lower(), audio_pred)
        except:
            audio_emotion = "Unavailable"

        text = extract_text_from_audio(audio_path)
        text_emotion = analyze_text_sentiment(text) if text else "Unavailable"
        video_emotion = predict_video_emotion(video_path)

        result = {
            "video_emotion": video_emotion,
            "audio_emotion": audio_emotion,
            "text_emotion": text_emotion,
            "transcribed_text": text or "[No speech recognized]"
        }
        return JSONResponse(content=result)

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

    finally:
        shutil.rmtree(temp_dir)
