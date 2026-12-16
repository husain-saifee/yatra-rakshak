import React, { useEffect, useState, useContext } from 'react';
import { FaUsers, FaExclamationCircle, FaBullhorn } from 'react-icons/fa';
import styles from './AuthorityDashboard.module.css';

// Import all the new components
import StatCard from '../components/dashboard/StatCard';
import AlertList from '../components/dashboard/AlertList';
import TouristSearch from '../components/dashboard/TouristSearch';
import HighRiskZoneChart from '../components/dashboard/HighRiskZoneChart';
import TouristMap from '../components/dashboard/TouristMap';
import { AlertContext } from '../context/AlertContext';
import { getDashboardStats, getActiveTouristLocations } from '../services/api';

const AuthorityDashboard = () => {
  const [stats, setStats] = useState(null);
  const [locations, setLocations] = useState([]);
  const [liveLocations, setLiveLocations] = useState({}); // { touristId: {lat, lng} }
  const { addAlert } = useContext(AlertContext);

  useEffect(() => {
    // Fetch initial locations
    getActiveTouristLocations().then(res => {
        const initialLocs = res.data.reduce((acc, loc) => {
            acc[loc.tourist_id] = { lat: loc.latitude, lng: loc.longitude };
            return acc;
        }, {});
        setLiveLocations(initialLocs);
    }).catch(console.error);

    // WebSocket for real-time updates
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/alerts');
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'LOCATION_UPDATE') {
            setLiveLocations(prev => ({
                ...prev,
                [data.touristId]: data.location
            }));
        } else {
            // Handle other alerts like ZONE_BREACH, PANIC_SIGNAL, etc.
            addAlert({
              id: new Date().getTime(),
              type: data.type,
              name: data.touristName,
              time: 'Just now',
              level: 'critical',
              lastLocation: data.location ? `${data.location.lat.toFixed(4)}, ${data.location.lng.toFixed(4)}` : null,
            });
        }
    };
    return () => ws.close();
}, [addAlert]);

  useEffect(() => {
    getDashboardStats().then((res) => setStats(res.data)).catch(console.error);
  }, []);

  return (
    <div className={`${styles.dashboardContainer} container`}>
      <h1 className={styles.title}>Authority Monitoring Dashboard</h1>
      
      {/* Top Section: Stat Cards */}
      <div className={styles.statsGrid}>
        <StatCard title="Total Active Tourists" value={stats?.totalActiveTourists ?? '...'} icon={<FaUsers />} color="blue" />
        <StatCard title="High-Risk Zone Alerts" value={stats?.highRiskZoneAlerts ?? '...'} icon={<FaExclamationCircle />} color="orange" />
        <StatCard title="Active Panic Signals" value={stats?.activePanicSignals ?? '...'} icon={<FaBullhorn />} color="red" />
      </div>

      {/* Main Section: Map and Alerts */}
      <div className={styles.mainGrid}>
        <div className={styles.mapSection}>
          <TouristMap touristLocations={Object.values(liveLocations)} />
        </div>
        <div className={styles.sidebarSection}>
          <AlertList />
          <TouristSearch />
        </div>
      </div>

      {/* Bottom Section: Chart */}
      <div className={styles.bottomSection}>
        <HighRiskZoneChart />
      </div>
    </div>
  );
};

export default AuthorityDashboard;