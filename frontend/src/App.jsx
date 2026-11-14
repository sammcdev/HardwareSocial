import { useState, useEffect } from 'react'
import { useLocation, useNavigate } from "react-router-dom";
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import heroImg from './assets/hero.png'

import Login from './Login';
import Register from './Register';
import Feed from './Feed'; 
import Profile from './Profile';
import Settings from './Settings';
import PostView from './PostView';
import CreatePost from './CreatePost';
import HardwareView from './HardwareView';
import ReviewView from './ReviewView';
import CreateReview from './CreateReview';
import Search from './Search';
import Subject from './Subject';
import Support from './Support';
import CommentView from './CommentView';
import SupportTicket from './SupportTicket';
import EditPost from './EditPost';
import EditReview from './EditReview';
import EditComment from './EditComment';
import Chatbot from './Chatbot';
import CreateComment from './CreateComment';
import CreateCommentReply from './CreateCommentReply';
import AdminDashboard from './AdminDashboard';
import ModerationLogs from './ModerationLogs';

import './index.css'

function App() {
  const [userToken, setUserToken] = useState(localStorage.getItem("jwt"));
  const [err, setError] = useState(0);

  async function checkToken() {
    if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
      try {
        const res = await fetch('http://localhost:5000/api/protected', {
          method: 'GET',
          headers: { 'Content-Type': 'application/json',
            Authorization: "Bearer " + userToken,
          }
        });

        const data = await res.json();

        if (res.ok) {
          return;
        } 
        else {
          alert(data.message || 'Authentication check failed.');
          localStorage.removeItem("jwt");
          setUserToken(null);
          window.location.href = "/login";
          return;
        }

      } catch (err) {
        console.error(err);
        setError('Server connection failed.');
        localStorage.removeItem("jwt");
        setUserToken(null);
        window.location.href = "/login";
      }
    }
  }

  useEffect(() => {
    if (!userToken) {
      return;
    }
    const interval = setInterval(() => {
        checkToken();
      }, 60000);
    return () => clearInterval(interval);
  }, [userToken]);

  return (
    <Router>
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={<Login />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected Routes */}
        <Route path="/feed" element={userToken ? <Feed /> : <Navigate to="/login" />} />
        <Route path="/profile/:id" element={userToken ? <Profile /> : <Navigate to="/login" />} />
        <Route path="/settings" element={userToken ? <Settings /> : <Navigate to="/login" />} />
        <Route path="/post/:id" element={userToken ? <PostView /> : <Navigate to="/login" />} />
        <Route path="/create/post" element={userToken ? <CreatePost /> : <Navigate to="/login" />} />
        <Route path="/create/comment/:id" element={userToken ? <CreateComment /> : <Navigate to="/login" />} />
        <Route path="/create/comment/reply/:id" element={userToken ? <CreateCommentReply /> : <Navigate to="/login" />} />
        <Route path="/edit/post/:id" element={userToken ? <EditPost /> : <Navigate to="/login" />} />
        <Route path="/edit/review/:id" element={userToken ? <EditReview /> : <Navigate to="/login" />} />
        <Route path="/edit/comment/:id" element={userToken ? <EditComment /> : <Navigate to="/login" />} />
        <Route path="/hardware/:id" element={userToken ? <HardwareView /> : <Navigate to="/login" />} />
        <Route path="/review/:id" element={userToken ? <ReviewView /> : <Navigate to="/login" />} />
        <Route path="/create/review/:id" element={userToken ? <CreateReview /> : <Navigate to="/login" />} />
        <Route path="/search" element={userToken ? <Search /> : <Navigate to="/login" />} />
        <Route path="/subject/:id" element={userToken ? <Subject /> : <Navigate to="/login" />} />
        <Route path="/support" element={userToken ? <Support /> : <Navigate to="/login" />} />
        <Route path="/ticket/:id" element={userToken ? <SupportTicket /> : <Navigate to="/login" />} />
        <Route path="/comment/:id" element={userToken ? <CommentView /> : <Navigate to="/login" />} />
        <Route path="/bree" element={userToken ? <Chatbot /> : <Navigate to="/login" />} />
        <Route path="/admin/dashboard" element={userToken ? <AdminDashboard /> : <Navigate to="/login" />} />
        <Route path="/admin/logs" element={userToken ? <ModerationLogs /> : <Navigate to="/login" />} />

        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </Router>
  )
}

export default App;
