import React, { createContext, useContext, useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    // Check for existing role on app load
    const savedRole = localStorage.getItem('userRole');
    if (savedRole) {
      setUser({
        role: savedRole,
        id: savedRole === 'tourist' ? 1 : 'authority' // Demo IDs
      });
    }
    setLoading(false);
  }, []);

  const setUserRole = (role) => {
    const userData = {
      role: role,
      id: role === 'tourist' ? 1 : 'authority' // Demo IDs
    };
    
    setUser(userData);
    localStorage.setItem('userRole', role);
  };

  const onLogout = () => {
    setUser(null);
    localStorage.removeItem('userRole');
    navigate('/login');
  };

  const isAuthenticated = () => {
    return !!user;
  };

  const isAuthority = () => {
    return user?.role === 'authority';
  };

  const isTourist = () => {
    return user?.role === 'tourist';
  };

  const value = {
    user,
    loading,
    setUserRole,
    onLogout,
    isAuthenticated,
    isAuthority,
    isTourist
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
