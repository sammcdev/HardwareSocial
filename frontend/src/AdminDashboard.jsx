import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function AdminDashboard() {
  const [error, setError] = useState('');
  const [role, setRole] = useState(null);
  const navigate = useNavigate();

  const [userID, setUserID] = useState(null);
  const [postID, setPostID] = useState(null);
  const [commentID, setCommentID] = useState(null);
  const [reviewID, setReviewID] = useState(null);
  const [hardwareID, setHardwareID] = useState(null);
  const [subjectID, setSubjectID] = useState(null);

  const [reason, setReason] = useState('');

  //body: JSON.stringify({ 'name': hName, 'description': hDesc, 'brand': hBrand,
          //'model': hModel, 'specs': hSpecs, 'type': hType, 'speed': hSpeed, 'image_url': hIMG
  const [hName, setHName] = useState('');
  const [hDesc, setHDesc] = useState('');
  const [hBrand, setHBrand] = useState('');
  const [hModel, setHModel] = useState('');
  const [hSpecs, setHSpecs] = useState('');
  const [hType, setHType] = useState('');
  const [hSpeed, setHSpeed] = useState('');
  const [hIMG, setHIMG] = useState(null);

  // { 'name': sName, 'description': sDescription, 'pfp_url': sPFP }
  const [sName, setSName] = useState('');
  const [sDescription, setSDesc] = useState('');
  const [sPFP, setSPFP] = useState(null);

  async function checkRole() {
    try {
        const res = await fetch(`http://localhost:5000/api/user/role`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Failed to load user data.");
            setRole(false);
            localStorage.removeItem("jwt");
            navigate('/login');
            return;
        }
        setRole(true);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }

  function nav() {
    if (!role) {
      localStorage.removeItem("jwt");
      navigate('/login');
    }
  }

  async function banUser() {
    try {
      const res = await fetch(`http://localhost:5000/api/user/${userID}/ban`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setUserID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Ban failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function pardonUser() {
    try {
      const res = await fetch(`http://localhost:5000/api/user/${userID}/pardon`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setUserID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Pardon failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function createHardware() {
    try {
      const res = await fetch('http://localhost:5000/api/hardware/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'name': hName, 'description': hDesc, 'brand': hBrand,
          'model': hModel, 'specs': hSpecs, 'type': hType, 'speed': hSpeed, 'image_url': hIMG
         }),
      });

      const data = await res.json();

      if (res.ok) {
        setHName('');
        setHDesc('');
        setHBrand('');
        setHModel('');
        setHType('');
        setHSpeed('');
        setHSpecs('');
        setHIMG(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Creation failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function deleteHardware() {
    try {
      const res = await fetch(`http://localhost:5000/api/hardware/delete/${hardwareID}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         }
      });

      const data = await res.json();

      if (res.ok) {
        setHardwareID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Deletion failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function createSubject() {
    try {
      const res = await fetch('http://localhost:5000/api/subjects/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'name': sName, 'description': sDescription, 'pfp_url': sPFP }),
      });

      const data = await res.json();

      if (res.ok) {
        setSName('');
        setSDesc('');
        setSPFP(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Creation failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function deleteSubject() {
    try {
      const res = await fetch(`http://localhost:5000/api/subjects/delete/${subjectID}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         }
      });

      const data = await res.json();

      if (res.ok) {
        setSubjectID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Registration failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function hidePost() {
    try {
      const res = await fetch(`http://localhost:5000/api/post/${postID}/hide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setPostID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Hiding failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function showPost() {
    try {
      const res = await fetch(`http://localhost:5000/api/post/${postID}/show`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setPostID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Show failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function hideReview() {
    try {
      const res = await fetch(`http://localhost:5000/api/review/${reviewID}/hide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setReviewID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Hiding failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function showReview() {
    try {
      const res = await fetch(`http://localhost:5000/api/review/${reviewID}/show`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
          body: JSON.stringify({ 'reason': reason }),
        });

      const data = await res.json();

      if (res.ok) {
        setReviewID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Show failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function hideComment() {
    try {
      const res = await fetch(`http://localhost:5000/api/comment/${commentID}/hide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setCommentID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Hiding failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function showComment() {
    try {
      const res = await fetch(`http://localhost:5000/api/comment/${commentID}/show`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setCommentID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Registration failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function demoteUser() {
    try {
      const res = await fetch(`http://localhost:5000/api/user/${userID}/demote`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setUserID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Demotion failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  async function promoteUser() {
    try {
      const res = await fetch(`http://localhost:5000/api/user/${userID}/promote`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'reason': reason }),
      });

      const data = await res.json();

      if (res.ok) {
        setUserID(null);
        setReason('');
        return;
      } 
      else {
        alert(data.message || 'Demotion failed.');
        return;
      }

    } catch (err) {
      console.error(err);
      setError('Server connection failed.');
    }
  } 

  useEffect(() => {
      checkRole();
    }, []);


  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Admin Dashboard</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/settings">Back</a></li>
            <li><a href="/feed">Home</a></li>
            <li><a href="/admin/logs">Logs</a></li>
          </ul>
        </nav>

        <main> 
          <br />
          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); banUser();}} className="form">
              <h2>Ban User</h2>
              <div>
              <label>User ID</label><br></br>
              <input
                type="number" 
                value={userID} 
                onChange={(e) => setUserID(Number(e.target.value))} 
                required 
                placeholder="Enter UserID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); pardonUser();}} className="form">
              <h2>Pardon User</h2>
              <div>
              <label>User ID</label><br></br>
              <input
                type="number" 
                value={userID} 
                onChange={(e) => setUserID(Number(e.target.value))} 
                required 
                placeholder="Enter UserID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); demoteUser();}} className="form">
              <h2>Demote User</h2>
              <div>
              <label>User ID</label><br></br>
              <input
                type="number" 
                value={userID} 
                onChange={(e) => setUserID(Number(e.target.value))} 
                required 
                placeholder="Enter UserID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); promoteUser();}} className="form">
              <h2>Promote User</h2>
              <div>
              <label>User ID</label><br></br>
              <input
                type="number" 
                value={userID} 
                onChange={(e) => setUserID(Number(e.target.value))} 
                required 
                placeholder="Enter UserID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); createHardware();}} className="form">
              <h2>Create Hardware</h2>
              <div>
              <label>Hardware Name</label><br></br>
              <input
                type="text"
                maxLength="30"
                value={hName} 
                onChange={(e) => setHName(e.target.value)} 
                required 
                placeholder="Enter Hardware Name"
              /><br></br>
              </div>
              <div>
              <label>Hardware Description</label><br></br>
              <textarea
                type="text"
                maxLength="200"
                value={hDesc} 
                onChange={(e) => setHDesc(e.target.value)} 
                required 
                placeholder="Enter Description"
              /><br></br>
              </div>
              <div>
              <label>Hardware Brand</label><br></br>
              <input
                type="text"
                maxLength="15"
                value={hBrand} 
                onChange={(e) => setHBrand(e.target.value)} 
                required 
                placeholder="Enter Hardware Brand"
              /><br></br>
              </div>
              <div>
              <label>Hardware Model</label><br></br>
              <input
                type="text"
                maxLength="30"
                value={hModel} 
                onChange={(e) => setHModel(e.target.value)} 
                required 
                placeholder="Enter Hardware Model"
              /><br></br>
              </div>
              <div>
              <label>Hardware Specs</label><br></br>
              <input
                type="text"
                maxLength="50"
                value={hSpecs} 
                onChange={(e) => setHSpecs(e.target.value)} 
                required 
                placeholder="Enter Hardware Specs"
              /><br></br>
              </div>
              <div>
              <label>Hardware Type</label><br></br>
              <input
                type="text"
                maxLength="20"
                value={hType} 
                onChange={(e) => setHType(e.target.value)} 
                required 
                placeholder="Enter Hardware Type"
              /><br></br>
              </div>
              <div>
              <label>Hardware Speed</label><br></br>
              <input
                type="text"
                maxLength="10"
                value={hSpeed} 
                onChange={(e) => setHSpeed(e.target.value)} 
                required 
                placeholder="Enter Hardware Speed"
              /><br></br>
              </div>
              <div>
              <label>Hardware Image</label><br></br>
              <textarea
                type="url"
                maxLength="255"
                value={hIMG} 
                onChange={(e) => setHIMG(e.target.value)} 
                placeholder="Enter Image URL"
              /><br></br>
              </div>
              <div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); createSubject();}} className="form">
              <h2>Create Subject</h2>
              <div>
              <label>Subject Name</label><br></br>
              <input
                type="text"
                maxLength="20"
                value={sName} 
                onChange={(e) => setSName(e.target.value)} 
                required 
                placeholder="Enter Subject Name"
              /><br></br>
              </div>
              <div>
              <label>Subject Description</label><br></br>
              <textarea
                type="text"
                maxLength="250"
                value={sDescription} 
                onChange={(e) => setSDesc(e.target.value)} 
                required 
                placeholder="Enter Description"
              /><br></br>
              </div>
              <div>
              <label>Subject Image URL</label><br></br>
              <textarea
                type="url"
                maxLength="255"
                value={sPFP} 
                onChange={(e) => setSPFP(e.target.value)} 
                placeholder="Enter Profile Picture URL"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); deleteHardware();}} className="form">
              <h2>Delete Hardware</h2>
              <div>
              <label>Hardware ID</label><br></br>
              <input
                type="number" 
                value={hardwareID} 
                onChange={(e) => setHardwareID(Number(e.target.value))} 
                required 
                placeholder="Enter HardwareID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); deleteSubject();}} className="form">
              <h2>Delete Subject</h2>
              <div>
              <label>Subject ID</label><br></br>
              <input
                type="number" 
                value={subjectID} 
                onChange={(e) => setSubjectID(Number(e.target.value))} 
                required 
                placeholder="Enter UserID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
            </div>
            <br /><br /><br />

            <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); hidePost();}} className="form">
              <h2>Hide Post</h2>
              <div>
              <label>Post ID</label><br></br>
              <input
                type="number" 
                value={postID} 
                onChange={(e) => setPostID(Number(e.target.value))} 
                required 
                placeholder="Enter PostID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); showPost();}} className="form">
              <h2>Show Post</h2>
              <div>
              <label>Post ID</label><br></br>
              <input
                type="number" 
                value={postID} 
                onChange={(e) => setPostID(Number(e.target.value))} 
                required 
                placeholder="Enter PostID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); hideReview();}} className="form">
              <h2>Hide Review</h2>
              <div>
              <label>Review ID</label><br></br>
              <input
                type="number" 
                value={reviewID} 
                onChange={(e) => setReviewID(Number(e.target.value))} 
                required 
                placeholder="Enter ReviewID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); showReview();}} className="form">
              <h2>Show Review</h2>
              <div>
              <label>Review ID</label><br></br>
              <input
                type="number" 
                value={reviewID} 
                onChange={(e) => setReviewID(Number(e.target.value))} 
                required 
                placeholder="Enter ReviewID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); hideComment();}} className="form">
              <h2>Hide Comment</h2>
              <div>
              <label>Comment ID</label><br></br>
              <input
                type="number" 
                value={commentID} 
                onChange={(e) => setCommentID(Number(e.target.value))} 
                required 
                placeholder="Enter CommentID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); showComment();}} className="form">
              <h2>Show Comment</h2>
              <div>
              <label>Comment ID</label><br></br>
              <input
                type="number" 
                value={commentID} 
                onChange={(e) => setCommentID(Number(e.target.value))} 
                required 
                placeholder="Enter CommentID"
              /><br></br>
              </div>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={reason} 
                onChange={(e) => setReason(e.target.value)} 
                required 
                placeholder="Enter a Reason"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default AdminDashboard;
