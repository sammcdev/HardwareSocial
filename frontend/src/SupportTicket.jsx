import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function SupportTicket() {
  const [count, setCount] = useState(0)

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Support Ticket</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
          </ul>
        </nav>

        <main> 
          <br />
          <p>
            This page is under construction.
          </p>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default SupportTicket;
