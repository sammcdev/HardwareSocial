import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function EditComment() {
  const {id} = useParams();
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const [comment, setComment] = useState({});
  const [deleteCount, setDeleteCount] = useState(0);
  const [commentID, setCommentID] = useState(null); 

  async function submitComment() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/comments/edit/${id}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + userToken 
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
          window.location.href = `/feed`;
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function loadComment() {
      const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/comments/${id}`, {
          method: 'GET',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + userToken 
          }
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Post failed.');
          alert(data.message || 'Post failed.');
          return;
        }
        else {
          setComment(data.comment);
          setDescription(data.comment.description);
          setPostID(data.comment.postID);
          setCommentID(data.comment.commentID);
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function deleteComment() {
       if (deleteCount == 0) {
            setDeleteCount(1);
            return;
       }
      else {
        const userToken = localStorage.getItem("jwt");
        try {
          const res = await fetch(`http://localhost:5000/api/comments/delete/${id}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json',
              "Authorization": "Bearer " + userToken 
            }
          });

          const data = await res.json();

          if (!res.ok) {
            setError(data.message || 'Deletion failed.');
            alert(data.message || 'Deletion failed.');
            return;
          }
          else {
              window.location.href = `/feed`;
              return;
          }
        }
        catch (err) {
          console.error(err);
          setError('Server connection failed.');
        }
    }
  }

    useEffect(() => {
        loadComment();
      }, []);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Edit Comment</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
          </ul>
        </nav>

        <main> 
            <div className = "formpage">
            <form onSubmit={(e) => {e.preventDefault(); submitComment();}} className="form">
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
              <button type="submit" className="save-btn full-width">Post Comment</button>
              </div>
              
            </form>
            </div>
            <div className = "formpage">
            <div className = "form"><button type = "button" className="save-btn full-width" onClick={deleteComment}>Delete Comment</button><br /><br />
             {(deleteCount == 1) ? (<span>Are you sure you want to delete this comment?</span>) : (<></>)}</div>
             </div>
          </main>
      </div></div>
      <footer></footer>
      </>
  )
}

export default EditComment;
