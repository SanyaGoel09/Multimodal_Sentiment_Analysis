import React, { useEffect, useState } from 'react'
import './Navbar.css'

const Navbar = () => {
    const [sticky, setSticky] = useState(false);
    useEffect(()=>{
        window.addEventListener('scroll', ()=>{
            window.scrollY > 70 ? setSticky(true) : setSticky(false)
        })
    },[]);

  return (
    <nav className={`container ${sticky? 'dark-nav' : ''}`}>
        <ul>
            <li><a href="#home">Home</a></li>
            <li><a href="#features">Features</a></li>
            <li><a href="#text">Text</a></li>
            <li><a href="#audio">Audio</a></li>
            <li><a href="#video">Video</a></li>
            <li><a href="#multi">MultiModal</a></li>
            <li><a href="#about">About Us</a></li>
        </ul>
    </nav>
  )
}

export default Navbar
