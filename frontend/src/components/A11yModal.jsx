import React from 'react';
import { FaMicrophone, FaTimes } from 'react-icons/fa';
import { useTranslation } from 'react-i18next';
import styles from './A11yModal.module.css';

const A11yModal = ({ isOpen, onClose }) => {
  const { t } = useTranslation();

  if (!isOpen) return null;

  return (
    <div className={styles.modalOverlay} role="dialog" aria-modal="true" aria-labelledby="a11y-modal-title">
      <div className={styles.modalContent}>
        <button onClick={onClose} className={styles.closeButton} aria-label="Close dialog">
          <FaTimes />
        </button>
        <h2 id="a11y-modal-title" className={styles.modalTitle}>
          {t('a11y_modal_title')}
        </h2>
        <form className={styles.modalForm}>
          <div className={styles.formGroup}>
            <label htmlFor="emergency-description" className={styles.srOnly}>
              {t('a11y_modal_title')}
            </label>
            <textarea
              id="emergency-description"
              rows="6"
              placeholder={t('a11y_modal_placeholder')}
              className={styles.textarea}
            />
          </div>
          <div className={styles.actions}>
            <button type="button" className={styles.voiceButton}>
              <FaMicrophone /> {t('a11y_voice_button')}
            </button>
            <button type="submit" className={styles.submitButton}>
              {t('submit_button')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default A11yModal;


