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
import Spinner from "./components/common/Spinner";
import { AlertProvider } from "./context/AlertContext";
import { AuthProvider } from "./context/AuthContext";
import { useAuth } from "./context/useAuth";
import ProtectedRoute from "./components/auth/ProtectedRoute";
import LoginPage from "./pages/LoginPage";
import RegistrationPage from "./pages/RegistrationPage";
import Dashboard from "./pages/Dashboard";
import AuthorityDashboard from "./pages/AuthorityDashboard";
import ProfilePage from "./pages/ProfilePage";
import "./index.css";

function App() {
  return (
    <AlertProvider>
      <Router>
        <AuthProvider>
          <AppContent />
          <ToastContainer
            position="bottom-right"
            autoClose={4500}
            hideProgressBar={false}
          />
        </AuthProvider>
      </Router>
    </AlertProvider>
  );
}

function AppContent() {
  const { pathname } = useLocation();
  const { loading } = useAuth();
  const hideHeaderOn = ["/register", "/login"];

  if (loading) {
    return <Spinner />;
  }

  return (
    <>
      {!hideHeaderOn.includes(pathname) && pathname !== "/" && <Header />}
      <main id="main-content">
        <Routes>
          <Route path="/login" element={<LoginPage />} />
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
          <Route path="*" element={<Navigate to="/" replace />} />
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
  if (isAuthority()) {
    return <Navigate to="/authority-dashboard" replace />;
  }
  if (isTourist()) {
    return <Navigate to="/tourist-dashboard" replace />;
  }
  return <Navigate to="/login" replace />;
}

export default App;
