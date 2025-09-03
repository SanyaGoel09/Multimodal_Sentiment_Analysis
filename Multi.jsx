import React, { useState } from 'react';
import './Multi.css';
import { Player } from '@lottiefiles/react-lottie-player';
import robotAnimation from '../../assets/robot3.json';

const Multi = () => {
  const [videoFile, setVideoFile] = useState(null);
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    setVideoFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!videoFile) return;

    const formData = new FormData();
    formData.append('file', videoFile);

    try {
      const response = await fetch("http://127.0.0.1:8004/analyze/", {
        method: "POST",
        body: formData
      });

      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error("Error uploading file:", error);
    }
  };

  return (
    <div className="multi">
      <p id='right'>Multi Modal Sentiment Analysis</p>

      <div className="content3">
        <input
          type="file"
          accept="video/*"
          onChange={handleFileChange}
          className="input-box"
        />
        <button onClick={handleUpload} className="upload-button">Analyze</button>

        <Player autoplay loop src={robotAnimation} className="robot3" />
      </div>

      {result && (
        <div className="results">
          <h3>Prediction Results:</h3>
          <p>Video Emotion: {result.video_emotion}</p>
          <p>Audio Emotion: {result.audio_emotion}</p>
          <p>Text Emotion: {result.text_emotion}</p>
        </div>
      )}
    </div>
  );
};

export default Multi;
