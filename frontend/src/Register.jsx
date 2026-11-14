import { useState } from 'react'
import { useNavigate } from 'react-router-dom';
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function Register() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [email, setEmail] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  async function register() {
    try {
      const res = await fetch('http://localhost:5000/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, displayName, password, confirmPassword, email }),
      });

      const data = await res.json();


      if (res.ok) {
        navigate('/login');
        return;
      } 
      else {
        alert(data.message || 'Registration failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  }

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial Account Registration</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/login">Login</a></li>
          </ul>
        </nav>

        <main className = "formpage"> 
          <form onSubmit={(e) => {e.preventDefault(); register();}} className="form">
              <div><label>Username</label><br />
              <input 
                type="text" 
                maxLength="20"
                value={username} 
                onChange={(e) => setUsername(e.target.value)} 
                required 
                placeholder="Enter Username"
              /><br></br>
              </div>
              <div><label>Display Name</label><br />
              <input 
                type="text" 
                maxLength="20"
                value={displayName} 
                onChange={(e) => setDisplayName(e.target.value)} 
                required 
                placeholder="Enter Display Name"
              /><br></br>
              </div>
              <div>
                <label>Password</label><br />
                <input 
                  type="password" 
                  maxLength="128"
                  value={password} 
                  onChange={(e) => setPassword(e.target.value)} 
                  required 
                  placeholder="Enter Password"
                />
              </div>
              <div>
                <label>Confirm Password</label><br />
                <input 
                  type="password" 
                  maxLength="128"
                  value={confirmPassword} 
                  onChange={(e) => setConfirmPassword(e.target.value)} 
                  required 
                  placeholder="Re-enter Password"
                />
              </div>
              <div>
              <label>Email</label><br />
              <input 
                type="email" 
                value={email} 
                maxLength="100"
                onChange={(e) => setEmail(e.target.value)} 
                required 
                placeholder="Enter Email"
              /><br></br>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Register</button>
              </div>
            </form>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default Register;
