import React from 'react';
import Navbar from './components/Navbar/Navbar'
import Hero from './components/Hero/Hero'
import Fea from './components/Fea/Fea'
import Title from './components/Title/Title'
import About from './components/About/About'
import Text from './components/Text/Text'
import Audio from './components/Audio1/Audio'
import Video from './components/Video1/Video'
import Multi from './components/Multi/Multi'

const App = () => {
  return (
    <div>
      <Navbar />

      <div id='home'>
        <Hero />
      </div>

      <div className="container">
        <div id="features">
          <Title subTitle='Sentiment Analysis' title='Features' />
          <Fea />
        </div>
      </div>
        <div id="text">
          <Text />
        </div>
        <div id="audio">
          <Audio />
        </div>
        <div id="video">
          <Video />
        </div>
        <div id="multi">
          <Multi />
        </div>
        <div id="about">
          <Title subTitle='About Us' title='Contributors' />
          <About />
        </div>

      </div>
  )
}

export default App
