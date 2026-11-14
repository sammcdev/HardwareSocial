import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function EditPost() {
  const {id} = useParams();
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [subjectName, setSubjectName] = useState('');
  const [error, setError] = useState('');
  const [post, setPost] = useState({});
  const [deleteCount, setDeleteCount] = useState(0);

  async function submitPost() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/posts/edit/${id}`, {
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
          window.location.href = `/post/${id}`;
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function loadPost() {
      const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/posts/dict/${id}`, {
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
          setPost(data.posts);
          setTitle(data.posts.title);
          setDescription(data.posts.description);
          if (data.posts.subjectName == 'None') {
            setSubjectName(null);
          }
          else {
            setSubjectName(data.posts.subjectName);
          }
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function deletePost() {
       if (deleteCount == 0) {
            setDeleteCount(1);
            return;
       }
      else {
        const userToken = localStorage.getItem("jwt");
        try {
          const res = await fetch(`http://localhost:5000/api/posts/delete/${id}`, {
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
        loadPost();
      }, []);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Edit Post</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
          </ul>
        </nav>

        <main> 
            <div className = "formpage">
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
            </div>
            <div className = "formpage">
            <div className = "form">
              <div><button type = "button" className="save-btn full-width" onClick={deletePost}>Delete Post</button></div>
             {(deleteCount == 1) ? (<span>Are you sure you want to delete this post?</span>) : (<></>)}
             </div>
             </div>
          <br /><br /><br /><br /><br />
      </main>
      </div></div>
      <footer></footer>
      </>
  )
}

export default EditPost;
