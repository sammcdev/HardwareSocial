import { useState } from 'react'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

// Template
function CreatePost() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [subjectName, setSubjectName] = useState('');
  const [error, setError] = useState('');

  async function submitPost() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch('http://localhost:5000/api/posts/create', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + userToken 
           },
          body: JSON.stringify({'title': title, 'description': description, 'subjectName': subjectName}),
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Post failed.');
          alert(data.message || 'Post failed.');
          return;
        }
        else {
          window.location.href = '/feed' // redirect to feed
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Create Post</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
          </ul>
        </nav>

        <main className = "formpage"> 
          
            <form onSubmit={(e) => {e.preventDefault(); submitPost();}} className="form">
              <div>
              <label>Title</label><br></br>
              <textarea 
                type="text" 
                maxLength="20"
                value={title} 
                onChange={(e) => setTitle(e.target.value)} 
                required 
                placeholder="Title"
              /><br></br>
              </div>
              <div>
              <label>Body</label><br></br>
              <textarea
                type="text" 
                maxLength="250"
                value={description} 
                onChange={(e) => setDescription(e.target.value)} 
                required 
                placeholder="Description"
              /><br></br>
              </div>
              <div>
              <label>Subject Tag</label><br></br>
              <input 
                type="text" 
                maxLength="20"
                value={subjectName} 
                onChange={(e) => setSubjectName(e.target.value)} 
                placeholder="Subject Tag"
              /><br></br>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Post</button>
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

export default CreatePost;
