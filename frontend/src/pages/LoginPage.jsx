import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import { FaShieldAlt, FaUserCheck, FaUserShield } from "react-icons/fa";
import { useAuth } from "../context/useAuth";
import styles from "./LoginPage.module.css";

const LoginPage = () => {
  const navigate = useNavigate();
  const { signInTourist, signInAuthority, signInDemo } = useAuth();
  const [activeTab, setActiveTab] = useState("tourist");
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      if (activeTab === "tourist") {
        await signInTourist(identifier.trim(), password);
        toast.success("Signed in to Tourist Portal.");
        navigate("/tourist-dashboard");
      } else {
        await signInAuthority(identifier.trim(), password);
        toast.success("Signed in to Authority Control.");
        navigate("/authority-dashboard");
      }
    } catch (error) {
      toast.error(
        error.response?.data?.detail || "Invalid credentials. Please try again."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDemoLogin = async (role) => {
    setIsSubmitting(true);
    try {
      await signInDemo(role);
      toast.success(
        role === "tourist"
          ? "Entered Demo Mode as Priya Sharma"
          : "Entered Demo Mode as Authority Officer"
      );
      navigate(role === "tourist" ? "/tourist-dashboard" : "/authority-dashboard");
    } catch (error) {
      toast.error(
        error.response?.data?.detail || "Could not start demo session."
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={styles.pageContainer}>
      <div className={styles.loginCard}>
        <div className={styles.header}>
          <div className={styles.brandMark}>
            <FaShieldAlt aria-hidden="true" />
          </div>
          <h1 className={styles.title}>YatraRakshak</h1>
          <p className={styles.subtitle}>
            Smart Tourist Safety Monitoring &amp; Incident Response System
          </p>
        </div>

        <div className={styles.tabsContainer} role="tablist" aria-label="Account role">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "tourist"}
            className={`${styles.tab} ${activeTab === "tourist" ? styles.activeTab : ""}`}
            onClick={() => {
              setActiveTab("tourist");
              setIdentifier("");
              setPassword("");
            }}
          >
            Tourist Sign In
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === "authority"}
            className={`${styles.tab} ${activeTab === "authority" ? styles.activeTab : ""}`}
            onClick={() => {
              setActiveTab("authority");
              setIdentifier("");
              setPassword("");
            }}
          >
            Authority Sign In
          </button>
        </div>

        <form onSubmit={handleSubmit} className={styles.form}>
          <div className={styles.fieldGroup}>
            <label htmlFor="login-identifier" className={styles.label}>
              {activeTab === "tourist" ? "Email address" : "Officer username"}
            </label>
            <input
              id="login-identifier"
              type={activeTab === "tourist" ? "email" : "text"}
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              placeholder={
                activeTab === "tourist"
                  ? "priya.sharma@example.com"
                  : "police"
              }
              required
              className={styles.inputField}
            />
          </div>

          <div className={styles.fieldGroup}>
            <label htmlFor="login-password" className={styles.label}>
              Password
            </label>
            <input
              id="login-password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
              required
              className={styles.inputField}
            />
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className={styles.submitButton}
          >
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className={styles.demoSection}>
          <p className={styles.demoHeading}>Quick Demo Access</p>
          <div className={styles.demoGrid}>
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() => handleDemoLogin("tourist")}
              className={styles.demoButton}
            >
              <FaUserCheck aria-hidden="true" />
              <span>Tourist Demo (Priya)</span>
            </button>
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() => handleDemoLogin("authority")}
              className={styles.demoButtonSecondary}
            >
              <FaUserShield aria-hidden="true" />
              <span>Authority Demo</span>
            </button>
          </div>
        </div>

        <div className={styles.registerLink}>
          New traveller? <Link to="/register">Create a Digital Tourist ID</Link>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
