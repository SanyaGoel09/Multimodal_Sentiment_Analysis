import React, { useState } from 'react';
import './Audio.css';
import { Player } from '@lottiefiles/react-lottie-player';
import robotAnimation from '../../assets/robot4.json';
import axios from 'axios';

const Audio = () => {
  const [file, setFile] = useState(null);
  const [prediction, setPrediction] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select an audio file first.");
      return;
    }

    setLoading(true);
    setError('');
    setPrediction('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://localhost:8001/predict_audio', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      if (response.data.emotion) {
        setPrediction(response.data.emotion);
      } else if (response.data.error) {
        setError(response.data.error);
      } else {
        setError("Unknown response from server.");
      }
    } catch (err) {
      setError("Failed to get prediction. Check if the backend is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="audio">
      <p>Audio Sentiment Analysis</p>
      <div className="content2">
        <input type="file" accept="audio/*" onChange={handleFileChange} className="input-box" />
        <button onClick={handleUpload} className="btn">Analyze</button>

        <Player autoplay loop src={robotAnimation} className="robot4" />
      </div>
      <div className="content22">
      {loading && <p>Analyzing audio...</p>}
        {prediction && <p>Predicted Emotion: {prediction}</p>}
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
};

export default Audio;
