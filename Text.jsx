import React, { useState } from 'react';
import './Text.css';
import { Player } from '@lottiefiles/react-lottie-player';
import robotAnimation from '../../assets/robot5.json';

const Text = () => {
  const [inputText, setInputText] = useState('');
  const [prediction, setPrediction] = useState(null);

  const handleTextChange = (e) => {
    setInputText(e.target.value);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'text/plain') {
      const reader = new FileReader();
      reader.onload = (event) => {
        setInputText(event.target.result);
      };
      reader.readAsText(file);
    } else {
      alert('Please upload a valid .txt file.');
    }
  };

  const handleSubmit = async () => {
    if (!inputText.trim()) return;

    try {
      const res = await fetch("http://localhost:8002/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ text: inputText })
      });

      const data = await res.json();
      setPrediction(data);
    } catch (error) {
      console.error("Prediction error:", error);
    }
  };

  return (
    <div className="text">
      <p>Text Sentiment Analysis</p>

      <div className="content">
        <Player autoplay loop src={robotAnimation} className="robot5" />
        <div className="input-section">
          <input
            type="text"
            placeholder="Enter your text here"
            className="input-box"
            value={inputText}
            onChange={handleTextChange}
          />

          <input
            type="file"
            accept=".txt"
            onChange={handleFileUpload}
            className="input-box"
          />
          </div>
          <button onClick={handleSubmit} className="analyze-button">
            Analyze
          </button>
      </div>

      {prediction && (
        <div className="prediction">
          <h3>Prediction:</h3>
          <p>Negative: {prediction.negative.toFixed(2)}</p>
          <p>Neutral: {prediction.neutral.toFixed(2)}</p>
          <p>Positive: {prediction.positive.toFixed(2)}</p>
        </div>
      )}
    </div>
  );
};

export default Text;
