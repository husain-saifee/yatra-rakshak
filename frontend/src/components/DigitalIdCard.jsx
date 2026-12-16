import React from 'react';
import { FaUserCircle, FaPassport, FaClock, FaPhoneAlt } from 'react-icons/fa';
import styles from './DigitalIdCard.module.css';
import { useTranslation } from 'react-i18next';

const DigitalIdCard = ({ touristData }) => {
  const { name, kyc, validity, emergencyContacts, safetyScore } = touristData;
  const { t } = useTranslation();

  const getScoreColor = (score) => {
    if (score > 75) return styles.scoreGreen;
    if (score > 50) return styles.scoreYellow;
    return styles.scoreRed;
  };

  return (
    <div className={styles.card}>
      <h2 className={styles.title}>Digital Tourist ID</h2>
      
      <div className={styles.infoSection}>
        <div className={styles.infoItem}>
          <FaUserCircle className={styles.icon} />
          <div>
            <p className={styles.infoMainText}>{name}</p>
            <p className={styles.infoSubText}>Tourist</p>
          </div>
        </div>
        <div className={styles.infoItem}>
          <FaPassport className={styles.icon} />
          <div>
            <p className={styles.infoLabel}>{kyc.type} No.</p>
            <p className={styles.infoValue}>{kyc.number}</p>
          </div>
        </div>
        <div className={styles.infoItem}>
          <FaClock className={styles.icon} />
          <div>
            <p className={styles.infoLabel}>ID Validity</p>
            <p className={styles.infoValue}>{validity.from} - {validity.to}</p>
          </div>
        </div>
        
        <div className={styles.contactsSection}>
          <h3 className={styles.infoLabel}>
            <FaPhoneAlt className={styles.icon} />
            Emergency Contacts
          </h3>
          <ul className={styles.contactList}>
            {emergencyContacts.map((contact, index) => (
              <li key={index}>
                <strong>{contact.name}:</strong> {contact.phone}
              </li>
            ))}
          </ul>
        </div>

        <div className={styles.safetyScoreSection}>
           <h3 className={styles.infoLabel}>{t('safety_score')}</h3>
           <div className={styles.scoreBarContainer}>
             <div className={styles.scoreBarBackground}>
                <div 
                  className={`${styles.scoreBarFill} ${getScoreColor(touristData.safetyScore)}` }
                  style={{ width: `${touristData.safetyScore}%`  }}
                ></div>
             </div>
             <span className={`${styles.scoreText} ${getScoreColor(touristData.safetyScore)}` }>
                {touristData.safetyScore}/100
             </span>
           </div>
        </div>
      </div>
    </div>
  );
};

export default DigitalIdCard;