import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

//onClick={navigateViaUserID}
function Profile() {
  const navigate = useNavigate();
  const {id} = useParams();
  const [posts, setPosts] = useState([]);
  const [userInfo, setUserInfo] = useState([]);
  const [userID, setUserID] = useState(null);
  const [error, setError] = useState("");
  const [following, setFollowStatus] = useState(false);
  const [canFollow, setSelfCheck] = useState(false);
  const [userFollowers, setFollowers] = useState([]);
  const [userFollowing, setFollowedAccounts] = useState([]);
  const [likedPosts, setLikedPosts] = useState({});
  const [postLikeCounts, setLikeCounts] = useState({});
  const [postsLikedByUser, setUserProfileLikes] = useState([]);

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

  async function follow() { 
        if (!following && canFollow){
          try {
            const res = await fetch(`http://localhost:5000/api/profile/follow/${id}`, {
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
            const res = await fetch(`http://localhost:5000/api/profile/unfollow/${id}`, {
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

  async function getFollowers() { 
          try {
            const res = await fetch(`http://localhost:5000/api/profile/followers/${id}`, {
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
            setFollowers(data.users);
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
    }

    async function getFollowing() { 
        try {
            const res = await fetch(`http://localhost:5000/api/profile/following/${id}`, {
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
            setFollowedAccounts(data.users);
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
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
    const allPosts = [...posts, ...postsLikedByUser];
    for (let i = 0; i < allPosts.length; i++) {
      const state = await checkIfLiked(allPosts[i].id);
      tempPostListDict[allPosts[i].id] = state;
      tempLikeCounts[allPosts[i].id] = await postLikeCount(allPosts[i].id);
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
        const res = await fetch(`http://localhost:5000/api/user/profile/${id}`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Feed failed to load.");
            return;
        }
        
        setUserInfo(data.user);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
    }
    async function getFollowStatus() { 
      try {
        const res = await fetch(`http://localhost:5000/api/profile/check/following/${id}`, {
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

          const res = await fetch(`http://localhost:5000/api/user/${id}/profile/posts`, {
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

      async function fetchLikedFeed() {
        try {
          const token = localStorage.getItem("jwt");

          const res = await fetch(`http://localhost:5000/api/user/${id}/profile/posts/liked`, {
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

          setUserProfileLikes(data.posts);
        } catch (err) {
          console.error(err);
          setError("Server connection failed.");
        }
      }

    loadProfile();
    fetchFeed();
    fetchLikedFeed();
    getFollowStatus();
    getFollowers();
    getFollowing();
    getUserID();
  }, [id]);

  useEffect(() => {
    if (posts.length > 0 || postsLikedByUser.length > 0) {
      postLikeStatus();
    }
  }, [posts, postsLikedByUser]);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Profile</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href = '/feed'>Home</a></li>
            <li><a href = '/bree'>Chat With Bree</a></li>
            <li><a href = '/search'>Search</a></li>
            <li><a href = '/settings'>Settings</a></li>
          </ul>
        </nav>

        <main> 
          <br />
          <h2>User Information</h2>
          <div className = "posts">
            {(userInfo.length === 0 ? 
            (<div>Error retrieving user data. This user may not exist.</div>)
            : 
            (<div key = {userInfo.id} id = {userInfo.id} className = "post"> 
            <h2>@{userInfo.username}<br />{userInfo.display_name}</h2>
            <p className = "bio">{userInfo.bio}</p>
            <p className = "aboutPost">Created Account On: {new Date(userInfo.creation_date).toLocaleString()}</p>
            </div>))}
            {(canFollow) ? ((following) ? (<button className = "followButton" onClick={unfollow}>Unfollow</button>) : (<button className = "followButton" onClick={follow}>Follow</button>)) : (<br />)}
            <span className = "detailsContainer">
            <details>
              <summary>Followers ({userFollowers.length})</summary>
              <p>
              <ul className = "searchResults">
                {userFollowers.map((user) => (
                 <a className = "searchItem" onClick={() => navigate(`/profile/${user.id}`)}><li key={user.id}>{user.display_name} (@{user.username})</li></a>
                ))}
              </ul>
              </p>
            </details>
            <details>
              <summary>Following ({userFollowing.length})</summary>
              <p>
              <ul className = "searchResults">
                {userFollowing.map((user) => (
                 <a className = "searchItem" onClick={() => navigate(`/profile/${user.id}`)}><li key={user.id}>{user.display_name} (@{user.username})</li></a>
                ))}
              </ul>
              </p>
            </details>
            </span>
            </div>
            <h2>Posts</h2>
            <details>
              <summary>Personal Posts</summary>
            <div className = "posts">
              {(posts.length === 0 ? 
              (<div>Sorry, there are no posts available right now.</div>)
              : 
              (posts.map((post) => 
              (<div key = {post.id} id = {post.id} className = "post"> 
              <a onClick={() => navigate(`/post/${post.id}`)}><h2 className = "title">{post.title}</h2></a>
              <p className = "author">By: {post.username}</p>
              <p className = "body">{post.description}</p>
              <span className = "postDate">Posted On: {new Date(post.creation_date).toLocaleString()}</span>
              <span className = "tags">Subject Tag: <a onClick={() => {if (post.subjectName !== "None") {navigate(`/subject/${post.subjectID}`);}}}>{post.subjectName}</a></span>
              <p className = "likeCount">{postLikeCounts[post.id]} Likes</p>
              {(likedPosts[post.id]) ? (<button className = "likeButton" onClick={() => unlike(post.id)}>Unlike</button>) : (<button className = "likeButton" onClick={() => like(post.id)}>Like</button>)}
              <span className = "replyButton"><button onClick={() => navigate(`/create/comment/${post.id}`)}>Reply</button></span>
              <span className = "unrollThreadButton"><button onClick={() => navigate(`/post/${post.id}`)}>See Replies</button></span>
              {(post.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/post/${post.id}`)}>Edit</button>) : (<></ >)}
              </div>))))}
            </div>
            </details>
            <details>
              <summary>Liked Posts</summary>
            <div className = "posts">
              {(postsLikedByUser.length === 0 ? 
              (<div>Sorry, there are no posts available right now.</div>)
              : 
              (postsLikedByUser.map((post) => 
              (<div key = {post.id} id = {post.id} className = "post"> 
              <a onClick={() => navigate(`/post/${post.id}`)}><h2 className = "title">{post.title}</h2></a>
              <p className = "author">By: {post.username}</p>
              <p className = "body">{post.description}</p>
              <span className = "postDate">Posted On: {new Date(post.creation_date).toLocaleString()}</span>
              <span className = "tags">Subject Tag: <a onClick={() => {if (post.subjectName !== "None") {navigate(`/subject/${post.subjectID}`);}}}>{post.subjectName}</a></span>
              <p className = "likeCount">{postLikeCounts[post.id]} Likes</p>
              {(likedPosts[post.id]) ? (<button className = "likeButton" onClick={() => unlike(post.id)}>Unlike</button>) : (<button className = "likeButton" onClick={() => like(post.id)}>Like</button>)}
              <span className = "replyButton"><button onClick={() => navigate(`/create/comment/${post.id}`)}>Reply</button></span>
              <span className = "unrollThreadButton"><button onClick={() => navigate(`/post/${post.id}`)}>See Replies</button></span>
              {(post.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/post/${post.id}`)}>Edit</button>) : (<></ >)}
              </div>))))}
            </div>
            </details>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default Profile;
