// frontend/src/App.js
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import './App.css';
import './styles.css';
import ProtectedRoute from './components/ProtectedRoute';
import { useAuth } from './AuthContext';
import Uploader from './components/Uploader';
import Login from './components/Login';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import EventCalendar from './components/Calendar'; // Correctly named Calendar.js
import EditDocument from './components/EditDocument'; // Ensure this is imported for the edit route

const Navigation = () => {
  const { isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="navbar">
      <Link to="/" className="nav-link">Uploader</Link>
      {isAuthenticated && <Link to="/dashboard" className="nav-link">Dashboard</Link>}
      {isAuthenticated && <Link to="/calendar" className="nav-link">Calendar</Link>}

      {isAuthenticated ? (
        <button onClick={handleLogout} className="nav-button">Logout</button>
      ) : (
        <>
          <Link to="/login" className="nav-link">Login</Link>
          <Link to="/register" className="nav-link">Register</Link>
        </>
      )}
    </div>
  );
};

function App() {
  return (
    <Router>
      <div className="App">
        <Navigation />

        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<ProtectedRoute><Uploader /></ProtectedRoute>} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/calendar" element={<ProtectedRoute><EventCalendar /></ProtectedRoute>} />
          {/* Route for editing a specific document */}
          <Route path="/documents/:documentId/edit" element={<ProtectedRoute><EditDocument /></ProtectedRoute>} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;