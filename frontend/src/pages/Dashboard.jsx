import React, { useState, useEffect, useCallback } from "react";
import { toast } from "react-toastify";
import { FaMapMarkerAlt } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { useAuth } from "../context/useAuth";
import DigitalIdCard from "../components/DigitalIdCard";
import PanicButton from "../components/PanicButton";
import MapView from "../components/MapView";
import A11yModal from "../components/A11yModal";
import Spinner from "../components/common/Spinner";
import { getTouristById, updateLocation, WS_BASE_URL } from "../services/api";
import { formatLocationCoords } from "../utils/formatters";
import styles from "./Dashboard.module.css";

const DEFAULT_POSITION = [25.5788, 91.8933];

const AlertModal = ({ message, onClose }) => (
  <div className={styles.alertOverlay} role="alertdialog" aria-modal="true">
    <div className={styles.alertDialog}>
      <h2 className={styles.alertHeading}>Urgent Safety Alert</h2>
      <p className={styles.alertMessage}>{message}</p>
      <button type="button" onClick={onClose} className={styles.alertCloseButton}>
        I Understand
      </button>
    </div>
  </div>
);

const Dashboard = () => {
  const { t } = useTranslation();
  const { user } = useAuth();
  const touristId = user?.id;

  const [isA11yModalOpen, setIsA11yModalOpen] = useState(false);
  const [touristData, setTouristData] = useState(null);
  const [loadError, setLoadError] = useState(null);
  const [safetyAlert, setSafetyAlert] = useState(null);
  const [currentCoords, setCurrentCoords] = useState(null);
  const [isUpdatingLocation, setIsUpdatingLocation] = useState(false);

  const loadTouristData = useCallback(async () => {
    if (!touristId || touristId === "authority") return;
    try {
      setLoadError(null);
      const response = await getTouristById(touristId);
      setTouristData(response.data);
      if (response.data?.latest_location) {
        setCurrentCoords({
          latitude: response.data.latest_location.latitude,
          longitude: response.data.latest_location.longitude,
        });
      }
    } catch (error) {
      console.error("Failed to fetch tourist dashboard", error);
      setLoadError("Could not load your Digital Tourist ID and live safety status.");
    }
  }, [touristId]);

  useEffect(() => {
    loadTouristData();
  }, [loadTouristData]);

  useEffect(() => {
    if (!touristId || touristId === "authority") return undefined;

    const sendPosition = (latitude, longitude) => {
      setCurrentCoords({ latitude, longitude });
      updateLocation(touristId, { latitude, longitude }).catch((err) =>
        console.error("Location update failed:", err)
      );
    };

    const intervalId = setInterval(() => {
      if (!navigator.geolocation) return;
      navigator.geolocation.getCurrentPosition(
        (pos) => sendPosition(pos.coords.latitude, pos.coords.longitude),
        (err) => console.warn("Geolocation unavailable:", err.message),
        { enableHighAccuracy: true, timeout: 6000 }
      );
    }, 60000);

    return () => clearInterval(intervalId);
  }, [touristId]);

  useEffect(() => {
    if (!touristId || touristId === "authority") return undefined;

    const ws = new WebSocket(`${WS_BASE_URL}/ws/updates/${touristId}`);
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (typeof data.safetyScore === "number") {
          setTouristData((prev) =>
            prev ? { ...prev, safety_score: data.safetyScore } : prev
          );
        }
        if (data.type === "SAFETY_ALERT" || data.type === "GEO_FENCE_ALERT") {
          setSafetyAlert(data.message);
        } else if (data.type === "PANIC_CONFIRMATION") {
          toast.info(data.message);
        }
      } catch (err) {
        console.error("Malformed WebSocket update:", err);
      }
    };

    return () => ws.close();
  }, [touristId]);

  const handleManualCheckIn = () => {
    if (!touristId) return;
    setIsUpdatingLocation(true);
    const submitCoords = async (latitude, longitude) => {
      try {
        await updateLocation(touristId, { latitude, longitude });
        setCurrentCoords({ latitude, longitude });
        toast.success("Location checked in successfully.");
        await loadTouristData();
      } catch {
        toast.error("Failed to update location check-in.");
      } finally {
        setIsUpdatingLocation(false);
      }
    };

    const fallback = currentCoords || {
      latitude: DEFAULT_POSITION[0],
      longitude: DEFAULT_POSITION[1],
    };

    if (!navigator.geolocation) {
      submitCoords(fallback.latitude, fallback.longitude);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => submitCoords(pos.coords.latitude, pos.coords.longitude),
      () => submitCoords(fallback.latitude, fallback.longitude),
      { enableHighAccuracy: true, timeout: 5000 }
    );
  };

  const handleEmergencyUpdate = (newScore, coords) => {
    if (typeof newScore === "number") {
      setTouristData((prev) => (prev ? { ...prev, safety_score: newScore } : prev));
    }
    if (coords) {
      setCurrentCoords(coords);
    }
  };

  if (loadError) {
    return (
      <div className={`${styles.dashboardContainer} container`}>
        <div className={styles.errorBox}>
          <p>{loadError}</p>
          <button type="button" onClick={loadTouristData} className={styles.retryButton}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!touristData) {
    return <Spinner />;
  }

  const mapPosition = currentCoords
    ? [currentCoords.latitude, currentCoords.longitude]
    : DEFAULT_POSITION;

  return (
    <>
      {safetyAlert && (
        <AlertModal message={safetyAlert} onClose={() => setSafetyAlert(null)} />
      )}
      <div className={`${styles.dashboardContainer} container`}>
        <div className={styles.headerRow}>
          <div className={styles.titleGroup}>
            <h1 className={styles.title}>{t("dashboard_title")}</h1>
            <p className={styles.subtitle}>
              {touristData.itinerary?.plan || "Active verified travel itinerary"}
            </p>
          </div>
          <button
            type="button"
            onClick={handleManualCheckIn}
            disabled={isUpdatingLocation}
            className={styles.checkInButton}
          >
            <FaMapMarkerAlt aria-hidden="true" />
            {isUpdatingLocation ? "Syncing..." : "Check In Location"}
          </button>
        </div>

        <div className={styles.grid}>
          <section className={styles.leftColumn} aria-label="Digital Tourist ID and emergency actions">
            <DigitalIdCard touristData={touristData} />
            <div className={styles.emergencySection}>
              <PanicButton
                touristId={touristId}
                fallbackCoords={currentCoords}
                onPanicSent={handleEmergencyUpdate}
              />
              <button
                type="button"
                onClick={() => setIsA11yModalOpen(true)}
                className={styles.a11yLink}
              >
                {t("a11y_access_link")}
              </button>
            </div>
          </section>

          <section className={styles.rightColumn} aria-label="Live location map">
            <div className={styles.mapCard}>
              <div className={styles.mapMeta}>
                <strong>Live Position</strong>
                <span className="mono tabular">
                  {formatLocationCoords(currentCoords || {
                    latitude: DEFAULT_POSITION[0],
                    longitude: DEFAULT_POSITION[1],
                  })}
                </span>
              </div>
              <div className={styles.mapContainer}>
                <MapView position={mapPosition} />
              </div>
            </div>
          </section>
        </div>
      </div>

      <A11yModal
        isOpen={isA11yModalOpen}
        onClose={() => setIsA11yModalOpen(false)}
        touristId={touristId}
        fallbackCoords={currentCoords}
        onSubmitted={handleEmergencyUpdate}
      />
    </>
  );
};

export default Dashboard;
