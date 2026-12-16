import React, { useState, useContext } from 'react';
import { FaExclamationTriangle, FaUserSlash, FaBroadcastTower, FaTimes } from 'react-icons/fa';
import { logFir } from '../../services/api';
import { toast } from 'react-toastify';
import styles from './AlertList.module.css';
import { AlertContext } from '../../context/AlertContext';

// Alerts are now provided via context

const alertIcons = {
  'Panic Signal': <FaExclamationTriangle />,
  'Zone Breach': <FaBroadcastTower />,
  'Missing Person': <FaUserSlash />,
  'Prolonged Inactivity': <FaUserSlash />,
};

const EFIRModal = ({ alert, onClose }) => {
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    try {
      const firData = {
        tourist_id: alert.touristId,
        alert_details: {
          type: alert.type,
          name: alert.name,
          lastLocation: alert.lastLocation,
          time: alert.time,
        },
      };
      const response = await logFir(firData);
      toast.success(response.data.message);
      onClose();
    } catch (error) {
      toast.error("Failed to log E-FIR.");
      console.error("E-FIR submission error:", error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={styles.modalOverlay}>
      <div className={styles.modalContent}>
        <button onClick={onClose} className={styles.closeButton}><FaTimes /></button>
        <h3 className={styles.modalTitle}>Generate E-FIR</h3>
        <form className={styles.modalForm} onSubmit={handleSubmit}>
          <div className={styles.formGroup}>
            <label>Tourist Name</label>
            <input type="text" readOnly value={alert.name} />
          </div>
          <div className={styles.formGroup}>
            <label>Last Known Location (Lat, Lng)</label>
            <input type="text" readOnly value={alert.lastLocation} />
          </div>
          <div className={styles.formGroup}>
            <label>Time of Last Contact</label>
            <input type="text" readOnly value={new Date().toLocaleString()} />
          </div>
          <div className={styles.formGroup}>
            <label>Reported By</label>
            <input type="text" readOnly value="System (Auto-Generated)" />
          </div>
          <div className={styles.modalActions}>
            <button type="button" onClick={onClose} className={styles.cancelButton} disabled={isSubmitting}>
              Cancel
            </button>
            <button type="submit" className={styles.submitButton} disabled={isSubmitting}>
              {isSubmitting ? 'Submitting...' : 'Submit E-FIR'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

const AlertList = () => {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const { alerts } = useContext(AlertContext);

  const handleGenerateFIR = (alert) => {
    setSelectedAlert(alert);
    setIsModalOpen(true);
  };

  return (
    <>
      <div className={styles.card}>
        <h3 className={styles.title}>Recent Alerts</h3>
        <div className={styles.listContainer}>
          {alerts.map(alert => (
            <div key={alert.id} className={`${styles.alertItem} ${styles[alert.level]}`}>
              <div className={styles.alertIcon}>{alertIcons[alert.type]}</div>
              <div className={styles.alertDetails}>
                <p className={styles.alertType}>{alert.type}</p>
                <p className={styles.alertInfo}>{alert.name} &bull; {alert.time}</p>
              </div>
              {alert.type === 'Missing Person' && (
                <button onClick={() => handleGenerateFIR(alert)} className={styles.firButton}>
                  Generate E-FIR
                </button>
              )}
            </div>
          ))}
        </div>
      </div>
      {isModalOpen && <EFIRModal alert={selectedAlert} onClose={() => setIsModalOpen(false)} />}
    </>
  );
};

export default AlertList;