import React, { useEffect, useState, useCallback } from "react";
import { FaUsers, FaExclamationCircle, FaBullhorn } from "react-icons/fa";
import StatCard from "../components/dashboard/StatCard";
import AlertList from "../components/dashboard/AlertList";
import TouristSearch from "../components/dashboard/TouristSearch";
import HighRiskZoneChart from "../components/dashboard/HighRiskZoneChart";
import TouristMap from "../components/dashboard/TouristMap";
import { useAlerts } from "../context/useAlerts";
import {
  getDashboardStats,
  getActiveTouristLocations,
  getRecentAlerts,
  getHighRiskZones,
  WS_BASE_URL,
} from "../services/api";
import {
  formatDateTime,
  formatLocationCoords,
  normalizeAlertType,
} from "../utils/formatters";
import styles from "./AuthorityDashboard.module.css";

const AuthorityDashboard = () => {
  const [stats, setStats] = useState(null);
  const [liveLocations, setLiveLocations] = useState({});
  const [zones, setZones] = useState([]);
  const [sidebarTab, setSidebarTab] = useState("alerts");
  const { alerts, setAlerts, addAlert } = useAlerts();

  const refreshDashboard = useCallback(async () => {
    try {
      const [statsRes, locsRes, alertsRes, zonesRes] = await Promise.all([
        getDashboardStats(),
        getActiveTouristLocations(),
        getRecentAlerts(),
        getHighRiskZones(),
      ]);

      setStats(statsRes.data);

      const mappedLocations = (locsRes.data || []).reduce((acc, loc) => {
        acc[loc.tourist_id] = {
          tourist_id: loc.tourist_id,
          tourist_name: loc.tourist_name,
          lat: loc.latitude,
          lng: loc.longitude,
          safety_score: loc.safety_score,
          status: loc.status,
        };
        return acc;
      }, {});
      setLiveLocations(mappedLocations);

      const formattedAlerts = (alertsRes.data?.alerts || []).map((a) => ({
        id: a.id,
        touristId: a.tourist_id,
        type: normalizeAlertType(a.type),
        rawType: a.type,
        name: a.tourist_name,
        details: a.details,
        time: formatDateTime(a.timestamp),
        level: a.level || "medium",
        lastLocation: formatLocationCoords(a.location),
      }));
      setAlerts(formattedAlerts);
      setZones(zonesRes.data?.zones || []);
    } catch (error) {
      console.error("Failed to load authority dashboard data", error);
    }
  }, [setAlerts]);

  useEffect(() => {
    refreshDashboard();

    const ws = new WebSocket(`${WS_BASE_URL}/ws/alerts`);
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "LOCATION_UPDATE" && data.location) {
          setLiveLocations((prev) => ({
            ...prev,
            [data.touristId]: {
              tourist_id: data.touristId,
              tourist_name: data.touristName || `Tourist #${data.touristId}`,
              lat: data.location.lat,
              lng: data.location.lng,
              safety_score:
                data.safetyScore ?? prev[data.touristId]?.safety_score ?? 100,
              status: prev[data.touristId]?.status || "safe",
            },
          }));
        } else {
          addAlert({
            id: data.alertId || Date.now(),
            touristId: data.touristId,
            type: normalizeAlertType(data.type),
            rawType: data.type,
            name: data.touristName || "Unknown Tourist",
            details: data.details || "",
            time: formatDateTime(data.timestamp),
            level:
              data.level || (data.type === "PANIC_SIGNAL" ? "critical" : "high"),
            lastLocation: formatLocationCoords(data.location),
          });
          refreshDashboard();
        }
      } catch (err) {
        console.error("Malformed alert event:", err);
      }
    };

    return () => ws.close();
  }, [addAlert, refreshDashboard]);

  return (
    <div className={`${styles.dashboardContainer} container`}>
      <div className={styles.headerRow}>
        <div className={styles.titleGroup}>
          <h1 className={styles.title}>Authority Monitoring Dashboard</h1>
          <p className={styles.subtitle}>
            Northeast India regional safety telemetry, geofence alerts, and rapid response
          </p>
        </div>
        <span className={styles.livePill}>
          <span className={styles.liveDot} aria-hidden="true" />
          Live Telemetry
        </span>
      </div>

      <div className={styles.statsGrid}>
        <StatCard
          title="Active Tourists"
          value={stats?.totalActiveTourists ?? "..."}
          icon={<FaUsers />}
          color="blue"
        />
        <StatCard
          title="High-Risk Zone Alerts"
          value={stats?.highRiskZoneAlerts ?? "..."}
          icon={<FaExclamationCircle />}
          color="orange"
        />
        <StatCard
          title="Active Panic Signals"
          value={stats?.activePanicSignals ?? "..."}
          icon={<FaBullhorn />}
          color="red"
        />
      </div>

      <div className={styles.mainGrid}>
        <div className={styles.mapSection}>
          <TouristMap
            touristLocations={Object.values(liveLocations)}
            highRiskZones={zones}
          />
        </div>
        <aside className={styles.sidebarSection} aria-label="Incident queue and tourist directory">
          <div className={styles.sidebarTabs} role="tablist">
            <button
              type="button"
              role="tab"
              aria-selected={sidebarTab === "alerts"}
              onClick={() => setSidebarTab("alerts")}
              className={`${styles.sidebarTab} ${
                sidebarTab === "alerts" ? styles.sidebarTabActive : ""
              }`}
            >
              Incidents ({alerts.length})
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={sidebarTab === "search"}
              onClick={() => setSidebarTab("search")}
              className={`${styles.sidebarTab} ${
                sidebarTab === "search" ? styles.sidebarTabActive : ""
              }`}
            >
              Search Tourist
            </button>
          </div>
          <div className={styles.sidebarBody}>
            {sidebarTab === "alerts" ? (
              <AlertList onAlertUpdated={refreshDashboard} />
            ) : (
              <TouristSearch />
            )}
          </div>
        </aside>
      </div>

      <div className={styles.bottomSection}>
        <HighRiskZoneChart zones={zones} />
      </div>
    </div>
  );
};

export default AuthorityDashboard;
