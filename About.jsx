import React from 'react'
import './About.css'
import Sans from '../../assets/Sansss.jpeg'

const About = () => {
  return (
    <div className='about'>
  <div className='feat'>
    <img src={Sans} alt="Sanya" />
    <div className="picss">
      <p>Sanya Goel</p>
      <a href="https://www.linkedin.com/in/sanya-goel-73313b252/" target="_blank">LinkedIn</a>
    </div>
  </div>
</div>
)
}

export default About
