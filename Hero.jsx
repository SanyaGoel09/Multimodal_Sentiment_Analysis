import React, { useEffect, useState } from 'react';
import './Hero.css';

const Hero = () => {
  const emotions = ['Happy', 'Sad', 'Angry', 'Excited', 'Calm'];
  const [text, setText] = useState('');
  const [index, setIndex] = useState(0);
  const [char, setChar] = useState(0);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const current = emotions[index];
    let typingSpeed = isDeleting ? 100 : 200;

    const timeout = setTimeout(() => {
      setText(
        isDeleting
          ? current.substring(0, char - 1)
          : current.substring(0, char + 1)
      );
      setChar((prev) => (isDeleting ? prev - 1 : prev + 1));

      if (!isDeleting && char === current.length) {
        setIsDeleting(true);
        typingSpeed = 1000;
      } else if (isDeleting && char === 0) {
        setIsDeleting(false);
        setIndex((prev) => (prev + 1) % emotions.length);
      }
    }, typingSpeed);

    return () => clearTimeout(timeout);
  }, [char, isDeleting]);

  return (
    <div className='hero container'>
      <div className='hero-text'>
        <h1>TriSense</h1>
        <h1> Sentiment Analysis</h1>
        <h1 className="dynamic-text">{text}<span className="cursor">|</span></h1>
        <p>Uncover the true emotion behind every word, voice, and expression. Experience sentiment analysis that listens, watches, and understands.</p>
      </div>
    </div>
  );
};

export default Hero;
