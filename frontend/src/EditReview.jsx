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
  const [rating, setRating] = useState(0);
  const [error, setError] = useState('');
  const [review, setReview] = useState({});
  const [deleteCount, setDeleteCount] = useState(0);
  const [hardwareID, setHardwareID] = useState(null);

  async function submitReview() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/reviews/edit/${id}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + userToken 
           },
          body: JSON.stringify({'title': title, 'description': description, 'rating': rating}),
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Post failed.');
          alert(data.message || 'Post failed.');
          return;
        }
        else {
          window.location.href = `/hardware/${hardwareID}`;
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function loadReview() {
      const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/reviews/${id}`, {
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
          setReview(data.reviews);
          setTitle(data.reviews.title);
          setDescription(data.reviews.description);
          setRating(data.reviews.rating);
          setHardwareID(data.reviews.hardwareID);
          return;
        }
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

    async function deleteReview() {
       if (deleteCount == 0) {
            setDeleteCount(1);
            return;
       }
      else {
        const userToken = localStorage.getItem("jwt");
        try {
          const res = await fetch(`http://localhost:5000/api/reviews/delete/${id}`, {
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
              window.location.href = `/hardware/${hardwareID}`;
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
        loadReview();
      }, []);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Edit Review</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
          </ul>
        </nav>

        <main> 
            <div className = "formpage">
            <form onSubmit={(e) => {e.preventDefault(); submitReview();}} className="form">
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
              <label>Choose a Rating: {rating}</label><br></br>
              1 <input type="range" 
                name="rating" 
                id="rating" 
                value = {rating}
                onChange={(e) => setRating(e.target.value)} 
                min="1" 
                step="0.5"
                max="5"
              /> 5<br></br>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Post Review</button>
              </div>
            </form>
            </div>
            <div className = "formpage">
            <div className = "form">
              <div><button type = "button" className="save-btn full-width" onClick={deleteReview}>Delete Review</button></div>
             {(deleteCount == 1) ? (<span>Are you sure you want to delete this review?</span>) : (<></>)}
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
