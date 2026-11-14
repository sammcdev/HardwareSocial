import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function PostView() {
  const navigate = useNavigate();
  const {id} = useParams();
  const [posts, setPosts] = useState([]);
  const [liked, setLike] = useState(false);
  const [comments, setComments] = useState([]);
  const [error, setError] = useState("");
  const [likes, setLikes] = useState("");
  const [replyCount, setReplyCount] = useState({});
  const [likedComments, setLikedComments] = useState([]);
  const [commentLikeCounts, setCommentLikeCounts] = useState({});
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

  async function navigateViaPostID() {
     navigate(`/create/comment/${id}`);
  }

  async function navigateViaCommentID(commentID) {
     navigate(`/create/comment/reply/${commentID}`);
  }

  async function checkIfLiked() {
      try {
        const res = await fetch(`http://localhost:5000/api/liked/posts/${id}`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Post failed to load.");
            return;
        }
        
        setLike(data.like);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }

  async function postLikeCount() { 
          try {
            const res = await fetch(`http://localhost:5000/api/posts/likes/count/${id}`, {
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
            setLikes(data.likes);
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
            return;
          }
  }

    async function like() { 
        if (!liked){
          try {
            const res = await fetch(`http://localhost:5000/api/posts/like/${id}`, {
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
            setLike(true);
            checkIfLiked();
            postLikeCount();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function unlike() { 
        if (liked){
          try {
            const res = await fetch(`http://localhost:5000/api/posts/unlike/${id}`, {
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
            setLike(false);
            checkIfLiked();
            postLikeCount();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

 async function checkIfCommentLiked(commentID) {
      try {
        const res = await fetch(`http://localhost:5000/api/liked/comments/${commentID}`, {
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

  async function commentLikeCount(commentID) { 
          try {
            const res = await fetch(`http://localhost:5000/api/comments/likes/count/${commentID}`, {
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

  async function commentLikeStatus(){
    const tempCommentListDict = {};
    const tempLikeCounts = {};
    for (let i = 0; i < comments.length; i++) {
      const state = await checkIfCommentLiked(comments[i].id);
      tempCommentListDict[comments[i].id] = state;
      tempLikeCounts[comments[i].id] = await commentLikeCount(comments[i].id);
    }
    setCommentLikeCounts(tempLikeCounts);
    setLikedComments(tempCommentListDict);
  }

    async function commentLike(commentID) { 
        if (!likedComments[commentID]){
          try {
            const res = await fetch(`http://localhost:5000/api/comments/like/${commentID}`, {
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
            commentLikeStatus();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function commentUnlike(commentID) { 
        if (likedComments[commentID]){
          try {
            const res = await fetch(`http://localhost:5000/api/comments/unlike/${commentID}`, {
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
            commentLikeStatus();
          }
          catch (err) {
            console.error(err);
            setError("Server connection failed.");
          }
        }
  }

  async function retrievePostComments(){
    try {
        const res = await fetch(`http://localhost:5000/api/comments/post/${id}`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Post failed to load.");
            return;
        }
        
        setComments(data.comments);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
    
  }

  async function retrieveReplyCommentCounts(){
    try {
      const res = await fetch(`http://localhost:5000/api/comments/post/comment/${id}/count`, {
        headers: {
          Authorization: "Bearer " + localStorage.getItem("jwt"),
        },
      });
      const data = await res.json();
      if (!res.ok) {
          setError(data.message || "Post failed to load.");
          return;
      }    
      setReplyCount(data.commentCount);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }
  
useEffect(() => {
  async function loadPost() {
    try {
      const res = await fetch(`http://localhost:5000/api/posts/${id}`, {
        headers: {
          Authorization: "Bearer " + localStorage.getItem("jwt"),
        },
      });
      const data = await res.json();
      if (!res.ok) {
          setError(data.message || "Post failed to load.");
          return;
      }
        
      setPosts(data.posts);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }

    loadPost();
    retrievePostComments();
    checkIfLiked();
    postLikeCount();
    getUserID();
  }, [id]);

  useEffect(() => {
  if (comments.length > 0) {
    retrieveReplyCommentCounts();
    commentLikeStatus();
  }
}, [comments]);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Post View</h1>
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
            <div className = "posts">
              {(posts.length === 0 ? 
              (<div>Sorry, there are no posts available right now.</div>)
              : 
              (posts.map((post) => 
              (<div key = {post.id} id = {post.id} className = "post"> 
              <h2 className = "title">{post.title}</h2>
              <p className = "author">By: <a onClick={() => navigate(`/profile/${post.userID}`)}>{post.username}</a></p>
              <p className = "body">{post.description}</p>
              <span className = "postDate">Posted On: {new Date(post.creation_date).toLocaleString()}</span>
              <span className = "tags">Subject Tag: <a onClick={() => {if (post.subjectName !== "None") {navigate(`/subject/${post.subjectID}`);}}}>{post.subjectName}</a></span>
              <p className = "likeCount">{likes} Likes</p>
              {(liked) ? (<button className = "likeButton" onClick={unlike}>Unlike</button>) 
              : (<button className = "likeButton" onClick={like}>Like</button>)}
              <span className = "replyButton"><button onClick={() => navigate(`/create/comment/${post.id}`)}>Reply</button></span>
              {(post.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/post/${post.id}`)}>Edit</button>) : (<></ >)}
              <details className = "replies">
                <summary>Comments ({comments.length})</summary>
                <p className = "posts">
                  <ul>
                      {((comments.length === 0) ? 
                        (<li className = "post"><div>Sorry, there are no comments available right now.</div></li>)
                        : 
                        (comments.map((comment, iter) => 
                        (<li className = "post"><div key = {comment.id} id = {comment.id} className = "post"> 
                        <div className = "author">By: <a onClick={() => navigate(`/profile/${comment.userID}`)}>{comment.username}</a></div>
                        <div className = "body"><a onClick={() => navigate(`/comment/${comment.id}`)}>{comment.description}</a></div>
                        <div className = "replyCount">{replyCount[comment.id] ? replyCount[comment.id] : 0} Replies</div>
                        <div className = "postDate">Posted On: {new Date(comment.creation_date).toLocaleString()}</div>
                        <div className = "likeCount">{commentLikeCounts[comment.id]} Likes</div>
                        {(likedComments[comment.id]) ? (<button className = "likeButton" onClick={() => commentUnlike(comment.id)}>Unlike</button>) : (<button className = "likeButton" onClick={() => commentLike(comment.id)}>Like</button>)}
                        <span className = "replyButton"><button onClick={() => navigate(`/create/comment/reply/${comment.id}`)}>Reply</button></span>
                        <span className = "unrollThreadButton"><button onClick={() => navigate(`/comment/${comment.id}`)}>Unroll Thread</button></span>
                        {(comment.userID == userID) ? (<button className = "likeButton" onClick={() => navigate(`/edit/comment/${comment.id}`)}>Edit</button>) : (<></ >)}
                        </div></li>)))
                      )}
                  </ul>
                </p>
              </details>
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

export default PostView;
