import React from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import styles from "./LoginPage.module.css";

const RoleSelectorPage = () => {
  const navigate = useNavigate();
  const { setUserRole } = useAuth();

  const handleRoleSelection = (role) => {
    // Set the user role in context
    setUserRole(role);
    
    // Navigate to appropriate dashboard
    if (role === "tourist") {
      navigate("/tourist-dashboard");
    } else if (role === "authority") {
      navigate("/authority-dashboard");
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex flex-col justify-center items-center">
      <div className="w-full max-w-md bg-white rounded-lg shadow-xl p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-1">
            YatraRakshak
          </h1>
          <p className="text-sm font-medium text-blue-700 mb-3">
            Smart Tourist Safety Monitoring &amp; Incident Response System
          </p>
          <p className="text-gray-600">
            Select your role to continue
          </p>
        </div>

        <div className="space-y-4">
          <button
            onClick={() => handleRoleSelection("tourist")}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-4 px-6 rounded-lg transition duration-200 transform hover:scale-105 shadow-lg"
          >
            <div className="flex items-center justify-center space-x-3">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
              <span className="text-lg">Tourist Portal</span>
            </div>
            <p className="text-sm text-blue-100 mt-1">
              Access your digital ID and safety features
            </p>
          </button>

          <button
            onClick={() => handleRoleSelection("authority")}
            className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-4 px-6 rounded-lg transition duration-200 transform hover:scale-105 shadow-lg"
          >
            <div className="flex items-center justify-center space-x-3">
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.031 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
              </svg>
              <span className="text-lg">Authority Dashboard</span>
            </div>
            <p className="text-sm text-green-100 mt-1">
              Monitor tourist safety and manage incidents
            </p>
          </button>
        </div>

        <div className="mt-8 text-center">
          <p className="text-sm text-gray-500">
            Demo Mode - No authentication required
          </p>
        </div>
      </div>
    </div>
  );
};

export default RoleSelectorPage;
