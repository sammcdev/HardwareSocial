import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function HardwareView() {
  const navigate = useNavigate();
  const {id} = useParams();
  const [count, setCount] = useState(0);
  const [posts, setPosts] = useState([]);
  const [hardware, setHardware] = useState([]);
  const [likedPosts, setLikedPosts] = useState({});
  const [postLikeCounts, setLikeCounts] = useState({});
  const [error, setError] = useState("");
  const [rating, setRating] = useState(0);
  const [summary, setSummary] = useState("");
  const [summaryRetrieved, setSummaryStatus] = useState(false);
  const [userID, setUserID] = useState(null);

  async function getUserID() {
    try {
      const res = await fetch(`http://localhost:5000/api/user/getid`, {
        method: "GET",
        headers: {
        Authorization: "Bearer " + localStorage.getItem("jwt"),
        },
        });
        const data = await res.json();
        if (!res.ok) {
          setError(data.message || "Failed to unfollow.");
          return;
        }
          setUserID(data.userID);
        }
      catch (err) {
        console.error(err);
        setError("Server connection failed.");
      }

  }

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
        setError(data.message || "Feed failed to load.");
        return;
      }

      navigate(`/profile/${data.userID}`);
    }
    catch (err) {
      console.error(err)
      setError("Server communication failed.")
    }

    return
  }

  async function navigateViaHardwareID() {
    navigate(`/create/review/${id}`);
  }

  async function checkIfLiked(reviewID) {
    try {
      const res = await fetch(`http://localhost:5000/api/liked/reviews/${reviewID}`, {
        headers: {
           Authorization: "Bearer " + localStorage.getItem("jwt"),
        },
      });
      const data = await res.json();
      if (!res.ok) {
          setError(data.message || "Post failed to load.");
          return false;
      }
        
      return data.like;
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
      return false;
    }
  }

  async function postLikeCount(reviewID) { 
          try {
            const res = await fetch(`http://localhost:5000/api/reviews/likes/count/${reviewID}`, {
              method: "GET",
              headers: {
                Authorization: "Bearer " + localStorage.getItem("jwt"),
              },
            });
            const data = await res.json();
            if (!res.ok) {
              setError(data.message || "Failed to unfollow.");
              return 0;
            }
            return data.likes;
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
            return 0;
          }
    }

  async function postLikeStatus(){
    const tempPostListDict = {};
    const tempLikeCounts = {};
    for (let i = 0; i < posts.length; i++) {
      const state = await checkIfLiked(posts[i].id);
      tempPostListDict[posts[i].id] = state;
      tempLikeCounts[posts[i].id] = await postLikeCount(posts[i].id);
    }
    setLikeCounts(tempLikeCounts);
    setLikedPosts(tempPostListDict);
  }

  async function like(reviewID) { 
        if (!likedPosts[reviewID]){
          try {
            const res = await fetch(`http://localhost:5000/api/reviews/like/${reviewID}`, {
              method: "POST",
              headers: {
                Authorization: "Bearer " + localStorage.getItem("jwt"),
              },
            });
            const data = await res.json();
            if (!res.ok) {
              setError(data.message || "Failed to follow.");
              return;
            }
            postLikeStatus();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function unlike(reviewID) { 
        if (likedPosts[reviewID]){
          try {
            const res = await fetch(`http://localhost:5000/api/reviews/unlike/${reviewID}`, {
              method: "DELETE",
              headers: {
                Authorization: "Bearer " + localStorage.getItem("jwt"),
              },
            });
            const data = await res.json();
            if (!res.ok) {
              setError(data.message || "Failed to unfollow.");
              return;
            }
            postLikeStatus();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function fetchSummary() {
    if (!summaryRetrieved) {
      try {
        const token = localStorage.getItem("jwt");
    
        const res = await fetch(`http://localhost:5000/api/reviews/hardware/${id}/summarize`, {
          method: "GET",
          headers: {
            "Content-Type": "application/json",
            Authorization: "Bearer " + token,
          },
        });
    
        const data = await res.json();
    
        if (!res.ok) {
          setError(data.message || "Feed failed to load.");
          return;
        }

        setSummary(data.message);
        setRating(data.rating);
        setSummaryStatus(true);
      } catch (err) {
        console.error(err);
        setError("Server connection failed.");
      }
    }
  }

    useEffect(() => {
      async function fetchHardwareInfo() {
        try {
          const token = localStorage.getItem("jwt");
  
          const res = await fetch(`http://localhost:5000/api/hardware/${id}`, {
            method: "GET",
            headers: {
              "Content-Type": "application/json",
              Authorization: "Bearer " + token,
            },
          });
  
          const data = await res.json();
  
          if (!res.ok) {
            setError(data.message || "Feed failed to load.");
            return;
          }
  
          setHardware(data.hardware);
        } catch (err) {
          console.error(err);
          setError("Server connection failed.");
        }

      }

      async function fetchFeed() {
        try {
          const token = localStorage.getItem("jwt");
  
          const res = await fetch(`http://localhost:5000/api/feed/reviews/${id}`, {
            method: "GET",
            headers: {
              "Content-Type": "application/json",
              Authorization: "Bearer " + token,
            },
          });
  
          const data = await res.json();
  
          if (!res.ok) {
            setError(data.message || "Feed failed to load.");
            return;
          }
  
          setPosts(data.posts);
        } catch (err) {
          console.error(err);
          setError("Server connection failed.");
        }
      }

      fetchHardwareInfo();
      fetchFeed();
      getUserID();
    }, []);
  
    useEffect(() => {
      if (posts.length > 0) {
        postLikeStatus();
      }
    }, [posts]);

    useEffect(() => {

      if (hardware.length > 0 && posts.length > 0 && count == 0) {
        fetchSummary(); 
        setCount(1)
      }
    }, [hardware, posts]);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Hardware View</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href = '/feed'>Home</a></li>
            <li><a onClick={navigateViaUserID}>Profile</a></li>
            <li><a href = '/bree'>Chat With Bree</a></li>
            <li><a href = '/search'>Search</a></li>
            <li><a href = '/settings'>Settings</a></li>
          </ul>
        </nav>

        <main>
            <br />
            <div className = "hardware">
              {(hardware.length === 0 ? 
              (<div>Sorry, there is no hardware available right now.</div>)
              : 
              (hardware.map((hardwareInfo) => 
              (<div key = {hardwareInfo.id} id = {hardwareInfo.id} className = "hardware"> 
              <h2 className = "title">{hardwareInfo.brand} {hardwareInfo.name} {hardwareInfo.type}</h2>
              <p className = "specs">{hardwareInfo.specs}</p>
              <p className = "body">{hardwareInfo.description}</p>
              <p className = "rating">Average Rating: {rating} / 5.0 Stars</p>
              <p className = "body">AI Summary of Reviews: {summary}</p>
              <p><span className = "newReview"><button onClick={() => navigateViaHardwareID()}>+ New Review</button></span></p>
              </div>))))}
              
            </div>


            <div className = "posts">
              <h2 className = "title">Reviews</h2>
              {(posts.length === 0 ? 
              (<div>Sorry, there are no reviews available right now.</div>)
              : 
              (posts.map((review) => 
              (<div key = {review.id} id = {review.id} className = "post"> 
              <h2 className = "title">{review.title}</h2>
              <p className = "rating">Rating: {review.rating} / 5.0 Stars</p>
              <p className = "author">By: <a onClick={() => navigate(`/profile/${review.userID}`)}>{review.username}</a></p>
              <p className = "body">{review.description}</p>
              <p className = "postDate">Posted On: {new Date(review.creation_date).toLocaleString()}</p>
              <p className = "likeCount">{postLikeCounts[review.id]} Likes</p>
              {(likedPosts[review.id]) ? (<button className = "likeButton" onClick={() => unlike(review.id)}>Unlike</button>) : (<button className = "likeButton" onClick={() => like(review.id)}>Like</button>)}
              {(review.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/review/${review.id}`)}>Edit</button>) : (<></ >)}
              <span className = "unrollThreadButton"><button onClick={() => navigate(`/review/${review.id}`)}>See Review</button></span>
              </div>))))}
            </div>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default HardwareView;
