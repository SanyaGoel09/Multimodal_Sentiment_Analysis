import React from 'react'
import './Fea.css'
import f_1 from '../../assets/textt.jpeg'
import f_2 from '../../assets/audio1.png'
import f_3 from '../../assets/vedi.png'
import f_4 from '../../assets/video.jpeg'
import f_11 from '../../assets/text-icon.png'
import f_22 from '../../assets/audio-icon.png'
import f_33 from '../../assets/video-icon.png'
import f_44 from '../../assets/multi.png'

const features = () => {
  return (
    <div className='features'>
      <div className='feature'>
        <img src={f_1} className = 'square' alt="" />
        <a href="#text" className="caption">
          <img src={f_11} alt="" />
          <p>Text Analysis</p>
        </a>
      </div>
      <div className='feature'>
        <img src={f_2} className = 'square' alt="" />
        <a href="#audio" className="caption">
          <img src={f_22} alt="" />
          <p>Audio Analysis</p>
        </a>
      </div>
      <div className='feature'>
        <img src={f_3} className = 'square' alt="" />
        <a href="#video" className="caption">
          <img src={f_33} alt="" />
          <p>Video Analysis</p>
        </a>
      </div>
      <div className='feature'>
        <img src={f_4} className = 'square' alt="" />
        <a href="#multi" className="caption">
          <img src={f_44} alt="" />
          <p>MultiModal Analysis</p>
        </a>
      </div>
    </div>
  )
}

export default features
