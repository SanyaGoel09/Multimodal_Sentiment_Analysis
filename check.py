import os
import cv2
import numpy as np
import librosa
import joblib
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image
from pydub import AudioSegment

class CNN(nn.Module):
    def __init__(self):
        super(CNN, self).__init__()
        self.conv1 = nn.Conv2d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.conv4 = nn.Conv2d(128, 256, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        self.dropout1 = nn.Dropout(0.1)
        self.dropout2 = nn.Dropout(0.2)
        self.fc1 = nn.Linear(256 * 6 * 6, 512)
        self.fc2 = nn.Linear(512, 7)

    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = F.relu(self.conv3(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = F.relu(self.conv4(x))
        x = self.pool(x)
        x = self.dropout1(x)
        x = x.view(x.size(0), -1)
        x = F.relu(self.fc1(x))
        x = self.dropout2(x)
        x = self.fc2(x)
        return x

video_model = CNN()
video_model.load_state_dict(torch.load("C:/minor_final/backend/model_file (1).pth", map_location=torch.device("cpu")))
video_model.eval()
video_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']

transform = transforms.Compose([
    transforms.Grayscale(num_output_channels=1),
    transforms.Resize((48, 48)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.5], std=[0.5])
])

audio_model = joblib.load("C:/minor_final/backend/audio_model.joblib")
encoder = joblib.load("C:/minor_final/backend/label_encoder.joblib")
scaler = joblib.load("C:/minor_final/backend/scaler.joblib")

def extract_audio_features(audio_file):
    y, sr = librosa.load(audio_file, sr=22050)
    if np.max(y) < 1e-5:
        return None
    mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40).T, axis=0)
    chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr).T, axis=0)
    contrast = np.mean(librosa.feature.spectral_contrast(y=y, sr=sr).T, axis=0)
    tonnetz = np.mean(librosa.feature.tonnetz(y=librosa.effects.harmonic(y), sr=sr).T, axis=0)
    zcr = np.mean(librosa.feature.zero_crossing_rate(y=y))
    rms = np.mean(librosa.feature.rms(y=y))
    return np.hstack((mfccs, chroma, contrast, tonnetz, zcr, rms))

def predict_audio_emotion(audio_path):
    features = extract_audio_features(audio_path)
    if features is None:
        return "Silent Audio"
    scaled = scaler.transform([features])
    pred = audio_model.predict(scaled)
    return encoder.inverse_transform(pred)[0]

def predict_video_emotion(video_path):
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        return "Frame extraction failed"
    img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    img_tensor = transform(img).unsqueeze(0)
    with torch.no_grad():
        output = video_model(img_tensor)
        pred = torch.argmax(F.softmax(output, dim=1)).item()
        return video_labels[pred]


def predict_from_video(video_path):
    
    audio_path = video_path.replace(".mp4", ".wav")
    AudioSegment.from_file(video_path).export(audio_path, format="wav")

    audio_emotion = predict_audio_emotion(audio_path)
    video_emotion = predict_video_emotion(video_path)


    if os.path.exists(audio_path):
        os.remove(audio_path)

    return audio_emotion, video_emotion


if __name__ == "__main__":
    video_file = "C:/Users/SANYA GOEL/Downloads/WhatsApp Video 2025-05-06 at 19.24.39.mp4"  # Change this to your video path
    audio_emotion, video_emotion = predict_from_video(video_file)
    print(f"Audio Emotion: {audio_emotion}")
    print(f"Video Emotion: {video_emotion}")
