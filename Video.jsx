import React, { useRef, useState, useEffect } from "react";
import Webcam from "react-webcam";
import axios from "axios";
import './Video.css';
import * as faceapi from 'face-api.js';
import { Player } from '@lottiefiles/react-lottie-player';
import robotAnimation from '../../assets/robot2.json';

const Video = () => {
  const webcamRef = useRef(null);
  const videoRef = useRef(null);

  const [prediction, setPrediction] = useState(null);
  const [isWebcamActive, setIsWebcamActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [faceDetected, setFaceDetected] = useState(false);
  const [faceBox, setFaceBox] = useState(null);
  const [videoFile, setVideoFile] = useState(null);

  const loadModels = async () => {
    await faceapi.nets.ssdMobilenetv1.loadFromUri('/models');
    await faceapi.nets.faceLandmark68Net.loadFromUri('/models');
    await faceapi.nets.faceRecognitionNet.loadFromUri('/models');
  };

  const startWebcam = () => {
    setIsWebcamActive(true);
    setVideoFile(null);
    setPrediction(null);
  };

  const stopWebcam = () => {
    setIsWebcamActive(false);
  };

  const captureAndPredict = async (imageSrc) => {
    setLoading(true);
    const blob = await fetch(imageSrc).then(res => res.blob());
    const formData = new FormData();
    formData.append("file", blob, "frame.jpg");

    try {
      const res = await axios.post("http://localhost:8000/predict_live_frame", formData);
      setPrediction(res.data.emotion);
      setError(null);
    } catch (err) {
      setError("Prediction failed. Please try again.");
      console.error("Prediction failed:", err);
    } finally {
      setLoading(false);
    }
  };

  const detectFace = async (videoElement) => {
    const detections = await faceapi
      .detectAllFaces(videoElement)
      .withFaceLandmarks()
      .withFaceDescriptors();

    if (detections.length > 0) {
      setFaceDetected(true);
      const box = detections[0].detection.box;
      setFaceBox(box);
    } else {
      setFaceDetected(false);
    }
  };

  useEffect(() => {
    loadModels();

    let interval;
    if (isWebcamActive && webcamRef.current) {
      interval = setInterval(() => {
        const imageSrc = webcamRef.current.getScreenshot();
        if (imageSrc) {
          captureAndPredict(imageSrc);
        }
        detectFace(webcamRef.current.video);
      }, 1000);
    }

    return () => clearInterval(interval);
  }, [isWebcamActive]);

  useEffect(() => {
    loadModels();

    let interval;
    if (videoFile && videoRef.current) {
      interval = setInterval(() => {
        const video = videoRef.current;
        if (video && !video.paused && !video.ended) {
          const canvas = document.createElement("canvas");
          canvas.width = video.videoWidth;
          canvas.height = video.videoHeight;
          const ctx = canvas.getContext("2d");
          ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
          const imageSrc = canvas.toDataURL("image/jpeg");

          captureAndPredict(imageSrc);
          detectFace(video);
        }
      }, 1000);
    }

    return () => clearInterval(interval);
  }, [videoFile]);

  return (
    <div className="vid">
      <p>Video Sentiment Analysis</p>

      <div className="content1">
        {!isWebcamActive && !videoFile && (
          <div className="robot-animation-container">
            <Player autoplay loop src={robotAnimation} className="robot2" />
          </div>
        )}

        {!isWebcamActive && (
          <button onClick={startWebcam} className="btn">
            Open Webcam
          </button>
        )}
        {isWebcamActive && (
          <button onClick={stopWebcam} className="btn">
            Close Webcam
          </button>
        )}

        {!isWebcamActive && (
          <input
            type="file"
            accept="video/*"
            onChange={(e) => {
              const file = e.target.files[0];
              if (file) {
                setVideoFile(URL.createObjectURL(file));
                setPrediction(null);
                setError(null);
              }
            }}
            className="btn"
          />
        )}

        {loading && <p className="prediction-info small-text">Loading prediction...</p>}

        {prediction && !loading && (
          <div className="prediction-info small-text">
            <p>Predicted Emotion: {prediction}</p>
          </div>
        )}

        {error && <div className="error small-text">{error}</div>}

        {isWebcamActive && (
          <div className="webcam-container">
            <Webcam
              audio={false}
              ref={webcamRef}
              screenshotFormat="image/jpeg"
              className="webcam"
            />
            {faceDetected && faceBox && (
              <div
                style={{
                  position: 'absolute',
                  left: `${faceBox.x}px`,
                  top: `${faceBox.y}px`,
                  width: `${faceBox.width}px`,
                  height: `${faceBox.height}px`,
                  border: '2px solid red',
                }}
              ></div>
            )}
          </div>
        )}

      
        {videoFile && (
          <div className="webcam-container">
            <video
              ref={videoRef}
              src={videoFile}
              controls
              className="webcam"
              onLoadedMetadata={() => videoRef.current.play()}
            />
            {faceDetected && faceBox && (
              <div
                style={{
                  position: 'absolute',
                  left: `${faceBox.x}px`,
                  top: `${faceBox.y}px`,
                  width: `${faceBox.width}px`,
                  height: `${faceBox.height}px`,
                  border: '2px solid red',
                }}
              ></div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default Video;
