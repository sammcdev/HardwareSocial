import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom"
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function CreateReview() {
  const navigate = useNavigate();
  const [title, setTitle] = useState('');
  const {id} = useParams();
  const [description, setDescription] = useState('');
  const [rating, setRating] = useState(0);
  const [error, setError] = useState('');

  async function navigateViaHardwareID() {
    navigate(`/hardware/${id}`);
  }

  async function submitPost() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch(`http://localhost:5000/api/reviews/create/${id}`, {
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
          navigate(`/hardware/${id}`) // redirect to feed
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
        <h1>HardwareSocial - Create Review</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a onClick={navigateViaHardwareID}>Back</a></li>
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

export default CreateReview;
