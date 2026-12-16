import React, { useState } from "react";
import { FaMicrophone, FaTimes } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { toast } from "react-toastify";
import { triggerPanic } from "../services/api";
import styles from "./A11yModal.module.css";

const DEFAULT_FALLBACK_COORDS = { latitude: 25.5788, longitude: 91.8933 };

const A11yModal = ({ isOpen, onClose, touristId, fallbackCoords, onSubmitted }) => {
  const { t } = useTranslation();
  const [description, setDescription] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleVoiceInput = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      toast.info("Voice dictation is unavailable in this browser. Type your emergency details above.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = "en-IN";
    recognition.interimResults = false;
    setIsListening(true);

    recognition.onresult = (event) => {
      const transcript = event.results[0]?.[0]?.transcript || "";
      if (transcript) {
        setDescription((prev) => (prev ? `${prev} ${transcript}` : transcript));
      }
    };
    recognition.onerror = () => {
      toast.warn("Could not capture voice input. Please type your message.");
    };
    recognition.onend = () => {
      setIsListening(false);
    };
    recognition.start();
  };

  const dispatchEmergency = async (coords) => {
    try {
      const res = await triggerPanic(touristId, {
        latitude: coords.latitude,
        longitude: coords.longitude,
        notes: description.trim(),
      });
      toast.success("Accessible emergency request dispatched to authorities.");
      if (onSubmitted) {
        onSubmitted(res.data?.safetyScore, coords);
      }
      setDescription("");
      onClose();
    } catch (error) {
      console.error("Failed to dispatch accessible alert", error);
      toast.error("Failed to send emergency report.");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!description.trim()) {
      toast.warn("Please enter a brief description of your situation.");
      return;
    }
    if (!touristId) {
      toast.error("Tourist session not found.");
      return;
    }

    setIsSubmitting(true);
    const fallback = fallbackCoords || DEFAULT_FALLBACK_COORDS;
    if (!navigator.geolocation) {
      dispatchEmergency(fallback);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) =>
        dispatchEmergency({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
        }),
      () => dispatchEmergency(fallback),
      { enableHighAccuracy: true, timeout: 5000 }
    );
  };

  return (
    <div
      className={styles.modalOverlay}
      role="dialog"
      aria-modal="true"
      aria-labelledby="a11y-modal-title"
    >
      <div className={styles.modalContent}>
        <button
          type="button"
          onClick={onClose}
          className={styles.closeButton}
          aria-label="Close dialog"
        >
          <FaTimes />
        </button>
        <h2 id="a11y-modal-title" className={styles.modalTitle}>
          {t("a11y_modal_title")}
        </h2>
        <form onSubmit={handleSubmit} className={styles.modalForm}>
          <div className={styles.formGroup}>
            <label htmlFor="emergency-description" className={styles.srOnly}>
              {t("a11y_modal_title")}
            </label>
            <textarea
              id="emergency-description"
              rows={5}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder={t("a11y_modal_placeholder")}
              className={styles.textarea}
              required
            />
          </div>
          <div className={styles.actions}>
            <button
              type="button"
              onClick={handleVoiceInput}
              disabled={isListening || isSubmitting}
              className={styles.voiceButton}
            >
              <FaMicrophone aria-hidden="true" />
              {isListening ? "Listening..." : t("a11y_voice_button")}
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className={styles.submitButton}
            >
              {isSubmitting ? "Sending..." : t("submit_button")}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default A11yModal;
