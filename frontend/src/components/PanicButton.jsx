import React, { useState } from "react";
import { FaExclamationTriangle } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { toast } from "react-toastify";
import { triggerPanic } from "../services/api";
import styles from "./PanicButton.module.css";

const DEFAULT_FALLBACK_COORDS = { latitude: 25.5788, longitude: 91.8933 };

const PanicButton = ({ touristId, fallbackCoords, onPanicSent }) => {
  const { t } = useTranslation();
  const [isLocating, setIsLocating] = useState(false);

  const sendPanicRequest = async (coords) => {
    try {
      const result = await triggerPanic(touristId, {
        latitude: coords.latitude,
        longitude: coords.longitude,
      });
      toast.error(
        `Emergency SOS sent (${coords.latitude.toFixed(4)}, ${coords.longitude.toFixed(4)}).`
      );
      if (onPanicSent) {
        onPanicSent(result.data?.safetyScore, coords);
      }
    } catch (error) {
      console.error("Failed to send panic signal", error);
      toast.error("Could not reach emergency service. Please try again.");
    } finally {
      setIsLocating(false);
    }
  };

  const handlePanicClick = () => {
    if (!touristId) {
      toast.error("No active tourist profile loaded.");
      return;
    }

    setIsLocating(true);
    const fallback = fallbackCoords || DEFAULT_FALLBACK_COORDS;

    if (!navigator.geolocation) {
      sendPanicRequest(fallback);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        sendPanicRequest({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        });
      },
      () => {
        toast.info("Using last verified GPS coordinates for emergency dispatch.");
        sendPanicRequest(fallback);
      },
      { enableHighAccuracy: true, timeout: 6000 }
    );
  };

  return (
    <button
      type="button"
      onClick={handlePanicClick}
      disabled={isLocating}
      className={styles.panicButton}
      aria-label={t("panic_button_aria")}
    >
      <FaExclamationTriangle className={styles.panicIcon} aria-hidden="true" />
      {isLocating ? t("getting_location") : t("panic_button_label")}
    </button>
  );
};

export default PanicButton;
