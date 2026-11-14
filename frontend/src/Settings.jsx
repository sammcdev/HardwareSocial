import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

//onClick={navigateViaUserID}
function Settings() {
  const navigate = useNavigate();
  const [userInfo, setUserInfo] = useState({});
  const [password, setPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confPassword, setConfPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [bio, setBio] = useState('');
  const [error, setError] = useState("");
  const [role, setRole] = useState(false);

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

  async function showDashboardButton() {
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
            return;
        }
        setRole(true);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }

  function logout() {
    localStorage.removeItem("jwt");
    navigate('/login');
  }

  async function loadProfile() {
      try {
        const res = await fetch(`http://localhost:5000/api/user/profile/personal`, {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("jwt"),
          },
        });
        const data = await res.json();
        if (!res.ok) {
            setError(data.message || "Failed to load user data.");
            logout();
            return;
        }
        
        setUserInfo(data.user);
        setBio(data.user.bio);
    }
    catch (err) {
      console.error(err);
      setError("Server connection failed.");
    }
  }

  async function changePassword() {
    try {
      const res = await fetch('http://localhost:5000/api/changepwd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({'password': password, 'newPassword': newPassword, 'confirmPassword': confPassword}),
      });

      const data = await res.json();

      if (res.ok) {
        logout();
        navigate('/login');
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

  async function changeDisplayName() {
    try {
      const res = await fetch('http://localhost:5000/api/change/displayName', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'display_name': displayName }),
      });

      const data = await res.json();

      if (res.ok) {
        await loadProfile();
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

  async function changeBio() {
    try {
      const res = await fetch('http://localhost:5000/api/change/bio', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json',
          Authorization: "Bearer " + localStorage.getItem("jwt"),
         },
        body: JSON.stringify({ 'bio': bio }),
      });

      const data = await res.json();

      if (res.ok) {
        await loadProfile();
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

  useEffect(() => {
    loadProfile();
    showDashboardButton();
  }, []);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Settings</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/feed">Home</a></li>
            <li><a onClick={navigateViaUserID}>Profile</a></li>
            <li><a href = '/bree'>Chat With Bree</a></li>
            <li><a href = '/search'>Search</a></li>
            <li><a onClick={logout}>Logout</a></li>
            {((role) ? (<li><a href = '/admin/dashboard'>Admin</a></li>) : (<></>))}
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
            <p>{userInfo.bio}</p>
            <p className = "aboutPost">Created Account On: {new Date(userInfo.creation_date).toLocaleString()}</p>
            </div>))}
            </div>

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); changeBio();}} className="form">
              <h2>Edit Bio</h2>
              <div>
              <textarea
                type="text" 
                maxLength="200"
                value={bio} 
                onChange={(e) => setBio(e.target.value)} 
                required 
                placeholder="Enter a Bio"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); changeDisplayName();}} className="form">
              <h2>Change Display Name</h2>
              <div>
              <label>New Display Name</label><br></br>
              <input
                type="text" 
                maxLength="20"
                value={displayName} 
                onChange={(e) => setDisplayName(e.target.value)} 
                required 
                placeholder="Enter New Display Name"
              /><br></br>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
              
            </form>
          </div>
          <br /><br /><br />

          <div className = "formpage"> 
            <form onSubmit={(e) => {e.preventDefault(); changePassword();}} className="form">
              <h2>Change Password</h2>
              <div>
              <label>Current Password</label><br></br>
              <input
                type="password" 
                maxLength="128"
                value={password} 
                onChange={(e) => setPassword(e.target.value)} 
                required 
                placeholder="Enter Password"
              /><br></br>
              </div>
              <div>
              <div>
              <label>New Password</label><br></br>
              <input
                type="password" 
                maxLength="128"
                value={newPassword} 
                onChange={(e) => setNewPassword(e.target.value)} 
                required 
                placeholder="Enter New Password"
              /><br></br>
              </div>
              <div>
              <label>Confirm</label><br></br>
              <input
                type="password" 
                maxLength="128"
                value={confPassword} 
                onChange={(e) => setConfPassword(e.target.value)} 
                required 
                placeholder="Confirm New Password"
              /><br></br>
              </div>
              <div></div>
              <div></div>
              <button type="submit" className="save-btn full-width">Submit Changes</button>
              </div>
            </form>
          </div>
          

          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default Settings;
