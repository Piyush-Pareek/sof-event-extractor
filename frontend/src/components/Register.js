// frontend/src/components/Register.js

import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

function Register() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const navigate = useNavigate();

  const handleRegister = async (e) => {
    e.preventDefault();
    setMessage('Registering...');

    try {
      // Make sure the server URL is correct (using port 8000 or 8001 as we debugged)
      await axios.post('http://127.0.0.1:8000/users/', {
        email: email,
        password: password,
      });

      setMessage('Registration successful! Redirecting to login...');
      
      setTimeout(() => {
        navigate('/login');
      }, 2000);

    } catch (error) {
      if (error.response && error.response.data) {
        setMessage(`Error: ${error.response.data.detail}`);
      } else {
        setMessage('Error: Could not connect to the server.');
      }
      console.error('Registration error:', error);
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-form" onSubmit={handleRegister}>
        <h2>Create an Account</h2>
        <div className="form-group">
          <label htmlFor="email">Email</label>
          <input
            type="email"
            id="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>
        <button type="submit" className="auth-button">Register</button>
        {message && <p className="status-message">{message}</p>}
      </form>
    </div>
  );
}

export default Register;
