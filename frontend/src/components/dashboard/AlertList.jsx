import React, { useState } from "react";
import {
  FaExclamationTriangle,
  FaUserSlash,
  FaBroadcastTower,
  FaTimes,
  FaCheck,
} from "react-icons/fa";
import { toast } from "react-toastify";
import { logFir, resolveAlert } from "../../services/api";
import { useAlerts } from "../../context/useAlerts";
import styles from "./AlertList.module.css";

const alertIcons = {
  "Panic Signal": <FaExclamationTriangle />,
  "Zone Breach": <FaBroadcastTower />,
  "Missing Person": <FaUserSlash />,
  "Prolonged Inactivity": <FaUserSlash />,
  "Location Dropout": <FaBroadcastTower />,
};

const EFIRModal = ({ alert, onClose, onSuccess }) => {
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!alert?.touristId) {
      toast.error("Cannot file E-FIR without a linked tourist ID.");
      return;
    }
    setIsSubmitting(true);
    try {
      const firData = {
        tourist_id: alert.touristId,
        alert_id: typeof alert.id === "number" ? alert.id : undefined,
        alert_details: {
          type: alert.type,
          name: alert.name,
          details: alert.details,
          lastLocation: alert.lastLocation,
          time: alert.time,
        },
      };
      const response = await logFir(firData);
      toast.success(response.data.message);
      if (onSuccess) onSuccess(alert.id);
      onClose();
    } catch (error) {
      toast.error("Failed to log E-FIR.");
      console.error("E-FIR submission error:", error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={styles.modalOverlay} role="dialog" aria-modal="true">
      <div className={styles.modalContent}>
        <button type="button" onClick={onClose} className={styles.closeButton} aria-label="Close">
          <FaTimes />
        </button>
        <h3 className={styles.modalTitle}>Generate E-FIR</h3>
        <form className={styles.modalForm} onSubmit={handleSubmit}>
          <div className={styles.formGroup}>
            <label>Tourist Name</label>
            <input type="text" readOnly value={alert.name || "Unknown"} />
          </div>
          <div className={styles.formGroup}>
            <label>Incident Type</label>
            <input type="text" readOnly value={alert.type || "Safety Alert"} />
          </div>
          <div className={styles.formGroup}>
            <label>Last Known Location (Lat, Lng)</label>
            <input type="text" readOnly value={alert.lastLocation || "Unavailable"} />
          </div>
          <div className={styles.formGroup}>
            <label>Time of Alert</label>
            <input type="text" readOnly value={alert.time || "Just now"} />
          </div>
          <div className={styles.modalActions}>
            <button
              type="button"
              onClick={onClose}
              className={styles.cancelButton}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button type="submit" className={styles.submitButton} disabled={isSubmitting}>
              {isSubmitting ? "Submitting..." : "Submit E-FIR"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

const AlertList = ({ onAlertUpdated }) => {
  const [selectedAlert, setSelectedAlert] = useState(null);
  const { alerts, removeAlert } = useAlerts();

  const handleResolve = async (alert) => {
    try {
      await resolveAlert(alert.id);
      removeAlert(alert.id);
      toast.success(`Resolved ${alert.type} for ${alert.name}.`);
      if (onAlertUpdated) onAlertUpdated();
    } catch (error) {
      console.error("Resolve alert error:", error);
      toast.error("Could not resolve alert.");
    }
  };

  const handleFirComplete = (alertId) => {
    removeAlert(alertId);
    if (onAlertUpdated) onAlertUpdated();
  };

  return (
    <>
      <div className={styles.card}>
        <h3 className={styles.title}>Active Incident Queue</h3>
        <div className={styles.listContainer}>
          {alerts.length === 0 && (
            <p className={styles.emptyState}>No active alerts. All monitored zones nominal.</p>
          )}
          {alerts.map((alert) => (
            <div
              key={alert.id}
              className={`${styles.alertItem} ${styles[alert.level] || styles.medium}`}
            >
              <div className={styles.alertIcon}>
                {alertIcons[alert.type] || <FaExclamationTriangle />}
              </div>
              <div className={styles.alertDetails}>
                <p className={styles.alertType}>{alert.type}</p>
                <p className={styles.alertInfo}>
                  {alert.name} &bull; {alert.time}
                </p>
                {alert.details && <p className={styles.alertDesc}>{alert.details}</p>}
              </div>
              <div className={styles.alertActions}>
                <button
                  type="button"
                  onClick={() => handleResolve(alert)}
                  className={styles.resolveButton}
                  title="Mark resolved"
                >
                  <FaCheck aria-hidden="true" /> Resolve
                </button>
                {alert.touristId && (
                  <button
                    type="button"
                    onClick={() => setSelectedAlert(alert)}
                    className={styles.firButton}
                  >
                    E-FIR
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
      {selectedAlert && (
        <EFIRModal
          alert={selectedAlert}
          onClose={() => setSelectedAlert(null)}
          onSuccess={handleFirComplete}
        />
      )}
    </>
  );
};

export default AlertList;
