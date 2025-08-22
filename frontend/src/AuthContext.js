// frontend/src/AuthContext.js

import React, { createContext, useState, useContext } from 'react';

// Create the context
const AuthContext = createContext(null);

// Create the provider component
export const AuthProvider = ({ children }) => {
  // We use localStorage to keep the user logged in even if they refresh the page
  const [token, setToken] = useState(localStorage.getItem('token'));

  const login = (newToken) => {
    setToken(newToken);
    localStorage.setItem('token', newToken);
  };

  const logout = () => {
    setToken(null);
    localStorage.removeItem('token');
  };

  // The value provided to the context consumers
  const value = {
    token,
    login,
    logout,
    isAuthenticated: !!token, // A handy boolean to check if logged in
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Create a custom hook to use the auth context easily in other components
export const useAuth = () => {
  return useContext(AuthContext);
};