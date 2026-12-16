import React from "react";
import {
  FaUserCircle,
  FaPassport,
  FaClock,
  FaPhoneAlt,
  FaCheckCircle,
} from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { formatShortDate, getScoreTone } from "../utils/formatters";
import styles from "./DigitalIdCard.module.css";

const DigitalIdCard = ({ touristData }) => {
  const { t } = useTranslation();
  const {
    name = "Tourist",
    kyc_type = "ID",
    kyc_masked = "Verified",
    valid_from,
    valid_until,
    emergency_contacts = [],
    safety_score = 100,
    chain_valid = true,
  } = touristData;

  const tone = getScoreTone(safety_score);
  const fillClass =
    tone === "safe"
      ? styles.scoreFillGreen
      : tone === "caution"
      ? styles.scoreFillYellow
      : styles.scoreFillRed;
  const textClass =
    tone === "safe"
      ? styles.scoreTextGreen
      : tone === "caution"
      ? styles.scoreTextYellow
      : styles.scoreTextRed;

  return (
    <div className={styles.card}>
      <div className={styles.cardHeader}>
        <h2 className={styles.title}>{t("digital_id_card_title")}</h2>
        <span className={styles.verifiedBadge}>
          <FaCheckCircle aria-hidden="true" />
          {chain_valid ? "Ledger Verified" : "Pending Verification"}
        </span>
      </div>

      <div className={styles.infoSection}>
        <div className={styles.infoItem}>
          <FaUserCircle className={styles.icon} aria-hidden="true" />
          <div>
            <p className={styles.infoMainText}>{name}</p>
            <p className={styles.infoSubText}>Registered Traveller</p>
          </div>
        </div>

        <div className={styles.infoItem}>
          <FaPassport className={styles.icon} aria-hidden="true" />
          <div>
            <p className={styles.infoLabel}>{kyc_type} Verification</p>
            <p className={styles.infoValue}>{kyc_masked}</p>
          </div>
        </div>

        <div className={styles.infoItem}>
          <FaClock className={styles.icon} aria-hidden="true" />
          <div>
            <p className={styles.infoLabel}>{t("id_validity")}</p>
            <p className={styles.infoValue}>
              {formatShortDate(valid_from)} — {formatShortDate(valid_until)}
            </p>
          </div>
        </div>

        <div className={styles.contactsSection}>
          <h3 className={styles.infoLabel}>
            <FaPhoneAlt className={styles.icon} aria-hidden="true" />
            {t("emergency_contacts")}
          </h3>
          <ul className={styles.contactList}>
            {emergency_contacts.map((contact, index) => (
              <li key={index}>
                <strong>{contact.name}</strong>
                {contact.relation ? ` (${contact.relation})` : ""}: {contact.phone}
              </li>
            ))}
          </ul>
        </div>

        <div className={styles.safetyScoreSection}>
          <h3 className={styles.infoLabel}>{t("safety_score")}</h3>
          <div className={styles.scoreBarContainer}>
            <div className={styles.scoreBarBackground}>
              <div
                className={`${styles.scoreBarFill} ${fillClass}`}
                style={{ width: `${Math.max(0, Math.min(100, safety_score))}%` }}
              />
            </div>
            <span className={`${styles.scoreText} ${textClass}`}>
              {safety_score}/100
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DigitalIdCard;
