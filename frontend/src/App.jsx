import React from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  useLocation,
  Navigate,
} from "react-router-dom";
import { ToastContainer } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import Header from "./components/Header";
import { AlertProvider } from "./context/AlertContext";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute from "./components/auth/ProtectedRoute";
import RoleSelectorPage from "./pages/LoginPage";
import RegistrationPage from "./pages/RegistrationPage";
import Dashboard from "./pages/Dashboard";
import AuthorityDashboard from "./pages/AuthorityDashboard";
import ProfilePage from "./pages/ProfilePage";
import "./index.css"; // Ensure global styles are imported

function App() {
  return (
    <AlertProvider>
      <Router>
        <AuthProvider>
          <AppContent />
          <ToastContainer
            position="bottom-right"
            autoClose={5000}
            hideProgressBar={false}
          />
        </AuthProvider>
      </Router>
    </AlertProvider>
  );
}

function AppContent() {
  const { pathname } = useLocation();
  const { isAuthenticated, isAuthority, isTourist, loading } = useAuth();
  const hideHeaderOn = ["/", "/register", "/login"];

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <>
      {!hideHeaderOn.includes(pathname) && <Header />}
      <main>
        <Routes>
          <Route path="/login" element={<RoleSelectorPage />} />
          <Route path="/register" element={<RegistrationPage />} />
          <Route path="/" element={<RootRoute />} />
          <Route
            path="/tourist-dashboard"
            element={
              <ProtectedRoute requiredRole="tourist">
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/authority-dashboard"
            element={
              <ProtectedRoute requiredRole="authority">
                <AuthorityDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute requiredRole="tourist">
                <ProfilePage />
              </ProtectedRoute>
            }
          />
        </Routes>
      </main>
    </>
  );
}

function RootRoute() {
  const { isAuthenticated, isAuthority, isTourist } = useAuth();
  
  if (!isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }
  
  // If authenticated, show appropriate dashboard based on role
  if (isAuthority()) {
    return <AuthorityDashboard />;
  }
  
  if (isTourist()) {
    return <Dashboard />;
  }
  
  // Fallback - should not reach here
  return <Navigate to="/login" replace />;
}

export default App;
