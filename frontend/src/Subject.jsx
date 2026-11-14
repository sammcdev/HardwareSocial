import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

//onClick={navigateViaUserID}
function Subject() {
  const navigate = useNavigate();
  const {id} = useParams();
  const [posts, setPosts] = useState([]);
  const [userInfo, setUserInfo] = useState([]);
  const [error, setError] = useState("");
  const [following, setFollowStatus] = useState(false);
  const [canFollow, setSelfCheck] = useState(false);
  const [userFollowers, setFollowers] = useState([]);
  const [userFollowing, setFollowedAccounts] = useState([]);
  const [likedPosts, setLikedPosts] = useState({});
  const [postLikeCounts, setLikeCounts] = useState({});
  const [subjectInfo, setSubjectInfo] = useState({});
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

  async function follow() { 
        if (!following && canFollow){
          try {
            const res = await fetch(`http://localhost:5000/api/subject/follow/${id}`, {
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
            setFollowStatus(true);
            getFollowers();
            getFollowing();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function unfollow() { 
        if (following && canFollow){
          try {
            const res = await fetch(`http://localhost:5000/api/subject/unfollow/${id}`, {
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
            setFollowStatus(false);
            getFollowers();
            getFollowing();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function checkIfLiked(postID) {
      try {
        const res = await fetch(`http://localhost:5000/api/liked/posts/${postID}`, {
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

  async function postLikeCount(postID) { 
          try {
            const res = await fetch(`http://localhost:5000/api/posts/likes/count/${postID}`, {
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

  async function like(postID) { 
        if (!likedPosts[postID]){
          try {
            const res = await fetch(`http://localhost:5000/api/posts/like/${postID}`, {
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

  async function unlike(postID) { 
        if (likedPosts[postID]){
          try {
            const res = await fetch(`http://localhost:5000/api/posts/unlike/${postID}`, {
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

  useEffect(() => {
    async function loadProfile() {
      try {
        const res = await fetch(`http://localhost:5000/api/subjects/${id}`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Feed failed to load.");
            return;
        }
        
        setUserInfo(data.subjects);
        setSubjectInfo(data.subjects[0]);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
    }
    async function getFollowStatus() { 
      try {
        const res = await fetch(`http://localhost:5000/api/subject/check/following/${id}`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Failed to check following status.");
            return;
        }
        
        setSelfCheck(data.followPossible)
        setFollowStatus(data.following)
      }
      catch (err) {
        console.error(err);
        setError("Server connection failed.");
    }
  }

    async function fetchFeed() {
        try {
          const token = localStorage.getItem("jwt");

          const res = await fetch(`http://localhost:5000/api/subject/${id}/posts`, {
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

    loadProfile();
    fetchFeed();
    getFollowStatus();
    getUserID();
  }, [id]);

  useEffect(() => {
    if (posts.length > 0) {
      postLikeStatus();
    }
  }, [posts]);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Subject Page</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
            <li><a onClick={navigateViaUserID}>Profile</a></li>
            <li><a href = '/bree'>Chat With Bree</a></li>
            <li><a href = '/search'>Search</a></li>
            <li><a href = '/settings'>Settings</a></li>
          </ul>
        </nav>

        <main> 
          <br />
          <h2>Subject</h2>
          <div className = "posts">
            {(userInfo.length === 0 ? 
            (<div>Error retrieving user data. This user may not exist.</div>)
            : 
            (<div key = {subjectInfo.id} id = {subjectInfo.id} className = "post"> 
            <h2>{subjectInfo.name}</h2>
            <p className = "bio">{subjectInfo.description}</p>
            </div>))}
            {((following) ? (<button className = "followButton" onClick={unfollow}>Unfollow</button>) : (<button className = "followButton" onClick={follow}>Follow</button>))}
            </div>
            <h2>User Posts</h2>
            <div className = "posts">
              {(posts.length === 0 ? 
              (<div>Sorry, there are no posts available right now.</div>)
              : 
              (posts.map((post) => 
              (<div key = {post.id} id = {post.id} className = "post"> 
              <a onClick={() => navigate(`/post/${post.id}`)}><h2 className = "title">{post.title}</h2></a>
              <p className = "author">By: {post.username}</p>
              <p>{post.description}</p>
              <p className = "postDate">Posted On: {new Date(post.creation_date).toLocaleString()}</p>
              <p className = "tags">Subject Tag: <a onClick={() => navigate(`/subject/${post.subjectID}`)}>{post.subjectName}</a></p>
              <p className = "likeCount">{postLikeCounts[post.id]} Likes</p>
              {(likedPosts[post.id]) ? (<button className = "likeButton" onClick={() => unlike(post.id)}>Unlike</button>) : (<button className = "likeButton" onClick={() => like(post.id)}>Like</button>)}
              <span className = "replyButton"><button onClick={() => navigate(`/create/comment/${post.id}`)}>Reply</button></span>
              <span className = "unrollThreadButton"><button onClick={() => navigate(`/post/${post.id}`)}>See Replies</button></span>
              {(post.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/post/${post.id}`)}>Edit</button>) : (<></ >)}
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

export default Subject;
