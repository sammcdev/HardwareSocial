import { useState, useEffect } from 'react'
import { useParams, useNavigate } from "react-router-dom";
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function ModerationLogs() {
  const [error, setError] = useState('');
  const [role, setRole] = useState(null);
  const [logs, setLogs] = useState([]);
  const [logError, setLogError] = useState(false);
  const navigate = useNavigate();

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

  async function fetchLogs() {
      try {
        const token = localStorage.getItem("jwt");

        const res = await fetch("http://localhost:5000/api/logs/fetch", {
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

        setLogs(data.logs);
      } catch (err) {
        console.error(err);
        setError("Server connection failed.");
      }
    }

  useEffect(() => {
        checkRole();
        fetchLogs();
      }, []);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Moderation Logs</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href="/admin/dashboard">Back</a></li>
          </ul>
        </nav>

        <main> 
          <br />
          <div className = "tableDiv">
          <table className = "tableFormat">
          <thead>
            <tr>
              <th>id</th>
              <th>modID</th>
              <th>Date Recorded</th>
              <th>Type Moderated</th>
              <th>Action</th>
              <th>Reason</th>
              <th>ID of Item Acted On</th>
            </tr>
          </thead>
          <tbody>
            {(logError ? 
              (<div>Error retrieving user data. This user may not exist.</div>)
              : 
              (logs.map((log) => 
              <tr key = {log.id} id = {log.id}> 
              <td>{log.id}</td>
              <td>{log.modID}</td>
              <td>{log.dateTimeTaken}</td>
              <td>{log.typeModerated}</td>
              <td>{log.action}</td>
              <td>{log.reason}</td>
              <td>{log.itemID}</td>
              </tr>)))}
          </tbody>

          </table>
          </div>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default ModerationLogs;
