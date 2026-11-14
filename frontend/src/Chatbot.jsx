import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom';
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function Chatbot() {
  const navigate = useNavigate();
  const [chat, setChat] = useState([]);
  const [error, setError] = useState("");
  const [prompt, setPrompt] = useState("");
  const [name, setName] = useState("");

  async function navigateViaUserID() {
    try {
      const token = localStorage.getItem("jwt");
      const res = await fetch("http://localhost:5000/api/user/getid", {
        method: "GET",
        headers: {
            "Content-Type": "application/json",
            Authorization: "Bearer " + token,
      }});
      const data = await res.json();

      if (!res.ok) {
        setError(data.message || "Failed to grab user's ID.");
        return;
      }

      navigate(`/profile/${data.userID}`);
    }
    catch (err) {
      console.error(err)
      setError("Server communication failed.")
    }
  }

  useEffect(() => {
    async function getName(){
      try {
        const token = localStorage.getItem("jwt");
        const res = await fetch("http://localhost:5000/api/user/getusername", {
          method: "GET",
          headers: {
              "Content-Type": "application/json",
              Authorization: "Bearer " + token,
        }});
        const data = await res.json();

        if (!res.ok) {
          setError(data.message || "Failed to grab user's ID.");
          return;
        }
        if (!(data.display_name)) {
          setName(data.username);
        }
        else {
          setName(data.display_name);
        }
        
      }
      catch (err) {
        console.error(err)
        setError("Server communication failed.")
      }
    }

    getName();
  }, []);

  async function getAnswer(){
    try {
      const token = localStorage.getItem("jwt");
      const res = await fetch('http://localhost:5000/api/bree', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + token
           },
          body: JSON.stringify({'prompt': prompt}),
        });
      const data = await res.json();

      if (!res.ok) {
        setError(data.message || "Feed failed to load.");
        return;
      }
      setChat(prev => [
      ...prev,
      { role: 'User', text: prompt },
      { role: 'Bree', text: data.message }]);
      setPrompt("");
    }
    catch (err) {
      console.error(err)
      setError("Server communication failed.")
    }
  }


  function logout() {
      localStorage.removeItem("jwt");
      navigate('/login');
  }

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Chat With Bree</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href = '/feed'>Home</a></li>
            <li><a onClick={navigateViaUserID}>Profile</a></li>
            <li><a href = '/search'>Search</a></li>
            <li><a href = '/settings'>Settings</a></li>
          </ul>
        </nav>

        <main className = "chatbot"> 
          <div>
              <div className = "chat">
              {chat.map((item, iter) => 
              (<div key = {iter} id = {iter}> 
                <div className = "speechBubble">{((item.role === 'User') ? (name) : (item.role))}: {item.text}</div>
              </div>))}
            </div>
          </div>
            <form onSubmit={(e) => {e.preventDefault(); getAnswer();}} className="chatSubmission">
              <div>
              <div></div>
              <label>Ask Bree</label>
              <br />
              <textarea 
                type="text" 
                value={prompt} 
                onChange={(e) => setPrompt(e.target.value)} 
                required 
                placeholder="Enter Question"
              /><br></br>
              </div>
              <div>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Submit</button>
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

export default Chatbot;
