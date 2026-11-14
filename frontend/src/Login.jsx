import { useState } from 'react'
import { useNavigate } from 'react-router-dom';
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

async function login() {
    try {
      const res = await fetch('http://localhost:5000/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        setError(data.message || 'Login failed');
        alert('Login failed.');
        return;
      }

      if (data.token) {
        localStorage.setItem('jwt', data.token);
        window.location.href = '/feed' // redirect to feed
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
        <h1>HardwareSocial - HardwareSocial Login</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/register">Register</a></li>
          </ul>
        </nav>

        <main className = "formpage"> 
          
            <form onSubmit={(e) => {e.preventDefault(); login();}} className="form">
              <div>
              <label>Username</label><br />
              <input 
                type="text" 
                value={username} 
                onChange={(e) => setUsername(e.target.value)} 
                required 
                placeholder="Enter Username"
              /><br></br>
              </div>
              <div>
              <label>Password</label><br />
              <input 
                type="password" 
                value={password} 
                onChange={(e) => setPassword(e.target.value)} 
                required 
                placeholder="Enter Password"
              /><br></br>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Sign In</button>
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

export default Login;
