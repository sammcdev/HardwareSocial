import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function CreateCommentReply() {
  const navigate = useNavigate();
  const {id} = useParams(); //is the commentID passed by the URL
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');

  async function navigateViaPostID() {
    try {
        const token = localStorage.getItem("jwt");
        const res = await fetch(`http://localhost:5000/api/comments/${id}`, {
          method: 'GET',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + token 
           },
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Post failed.');
          alert(data.message || 'Post failed.');
          return;
        }
        else {
          navigate(`/post/${data.comment.postID}`); // redirect to post view
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
  }

  async function submitPost() {
    const token = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/comments/create/reply/${id}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + token 
           },
          body: JSON.stringify({'description': description}),
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Post failed.');
          alert(data.message || 'Post failed.');
          return;
        }
        else {
          navigate(`/comment/${id}`); // redirect to post view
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
        <h1>HardwareSocial - Create Comment</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a onClick={navigateViaPostID}>Back to Post</a></li>
          </ul>
        </nav>

        <main className = "formpage"> 
          
            <form onSubmit={(e) => {e.preventDefault(); submitPost();}} className="form">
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

export default CreateCommentReply;
