import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom';
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'
import './index.css'

function Search() {
  const navigate = useNavigate();
  const [searchQuery, setSearch] = useState("")
  const [searchType, setSearchType] = useState("")
  const [error, setError] = useState('');
  const [searchResults, setResults] = useState([]);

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
        setError(data.message || "Failed to grab user's ID.");
        return;
      }

      navigate(`/profile/${data.userID}`);
    }
    catch (err) {
      console.error(err)
      setError("Server communication failed.")
    }
  }

  async function navigateViaType(variant, itemID) {
    if (variant === "users"){
      navigate(`/profile/${itemID}`);
    }
    else if (variant === "hardware"){
      navigate(`/hardware/${itemID}`)
      return;
    }
    else if (variant === "subjects"){
      navigate(`/subject/${itemID}`)
      return;
    }
    
  }

  async function search() {
    const userToken = localStorage.getItem("jwt");
      try {
        const res = await fetch('http://localhost:5000/api/search', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json',
            "Authorization": "Bearer " + userToken 
           },
          body: JSON.stringify({'searchType': searchType, 'searchQuery': searchQuery}),
        });

        const data = await res.json();

        if (!res.ok) {
          setError(data.message || 'Search.');
          return;
        }
        setResults(data[searchType] || []);
      }
       catch (err) {
        console.error(err);
        setError('Server connection failed.');
      }
    }

  useEffect(() => {
  const timeout = setTimeout(() => {
      if (!searchType || !searchQuery) {
        setResults([])
        return
      }
        search();
      }, 300);
    return () => clearTimeout(timeout);
    }, [searchQuery, searchType]);

  return (
    <>
    <div id="wrap">
      <header>
        <h1>HardwareSocial - Search Page</h1>
      </header>

      <div id="wrapflex">
        <nav>
          <ul>
            <li><a href = '/feed'>Home</a></li>
            <li><a onClick={navigateViaUserID}>Profile</a></li>
            <li><a href = '/bree'>Chat With Bree</a></li>
            <li><a href = '/settings'>Settings</a></li>
          </ul>
        </nav>

        <main className = "searchPage"> 
            <form className="search">
              <div>
              <div></div>
              <label><h2  className = "title">Search</h2></label>
              <br />
              <select className="searchType" onChange={(e) => setSearchType(e.target.value)}>
                <option value = "">Select one to search through.</option>
                <option value = "users">Users</option>
                <option value = "hardware">Hardware</option>
                <option value = "subjects">Subject</option>
              </select>
              <input
                type="text" 
                value={searchQuery} 
                onChange={(e) => setSearch(e.target.value)} 
                required 
                placeholder="Search..."
                className = "searchBar"
              /><br></br>
              </div>
              <div>
              </div>
            </form>
            <div>
              <div className = "searchResults">
              {searchResults.map((item, iter) => 
              (<div key = {iter} id = {iter}> 
                <a className = "searchItem" onClick={() => navigateViaType(searchType, item.id)}><div>{(item.name || item.username)}</div></a>
              </div>))}
            </div>
          </div>
          <br /><br /><br /><br /><br />
        </main>
      </div>

      <footer></footer>
    </div>
    </>
  )
}

export default Search;
