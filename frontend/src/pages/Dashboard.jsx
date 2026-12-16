import React, { useState, useEffect } from 'react';
import { jwtDecode } from 'jwt-decode';
import { toast } from 'react-toastify';
import DigitalIdCard from '../components/DigitalIdCard'
import PanicButton from '../components/PanicButton'
import MapView from '../components/MapView'
import styles from './Dashboard.module.css'
import { getTouristById, updateLocation } from '../services/api'
import { useTranslation } from 'react-i18next'
import A11yModal from '../components/A11yModal'

// A simple, prominent alert modal
const AlertModal = ({ message, onClose }) => (
    <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
        <div className="bg-red-100 border-l-4 border-red-500 text-red-700 p-8 rounded-lg shadow-lg max-w-lg text-center">
            <h2 className="font-bold text-2xl mb-4">Urgent Safety Alert!</h2>
            <p className="text-lg">{message}</p>
            {/* This is a non-dismissible alert for safety, but for dev we add a close button */}
            <button onClick={onClose} className="mt-6 bg-red-500 text-white font-bold py-2 px-6 rounded">
                I Understand
            </button>
        </div>
    </div>
);

const TOURIST_ID = 1

const Dashboard = () => {
  const { t } = useTranslation()
  const [isA11yModalOpen, setIsA11yModalOpen] = useState(false)
  const [touristData, setTouristData] = useState(null)
  const [safetyAlert, setSafetyAlert] = useState(null)

  useEffect(() => {
    getTouristById(TOURIST_ID)
      .then((response) => setTouristData(response.data))
      .catch(console.error)
  }, [])

  useEffect(() => {
    const intervalId = setInterval(() => {
      if (!navigator.geolocation) return
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords
          updateLocation(TOURIST_ID, { latitude, longitude }).catch(console.error)
        },
        (error) => console.error('Geolocation error:', error),
        { enableHighAccuracy: true }
      )
    }, 60000)

    return () => clearInterval(intervalId)
  }, [])

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;

    // Assuming tourist ID is stored in the JWT `sub`  or another claim
    const decodedToken = jwtDecode(token);
    const touristId = decodedToken.sub_id; // Change this to match your JWT payload
    if (!touristId) return;

    const ws = new WebSocket(`ws://127.0.0.1:8000/ws/updates/${touristId}` );

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'GEO_FENCE_ALERT') {
            setSafetyAlert(data.message);
        }
    };

    // Cleanup on unmount
    return () => {
        ws.close();
    };
}, []);

  if (!touristData) return <div>Loading...</div>

  return (
    <>
      {safetyAlert && <AlertModal message={safetyAlert} onClose={() => setSafetyAlert(null)} />}
      <div className="container mx-auto px-6 py-8">
        <h1 className={styles.title}>{t('dashboard_title')}</h1>
        <div className={styles.grid}>
          <section className={styles.leftColumn} aria-labelledby="digital-id-heading">
            <DigitalIdCard touristData={touristData} />
          </section>
          <section className={styles.rightColumn} aria-label="Emergency and location services">
            <div className={styles.emergencySection}>
              <PanicButton />
              <a
                href="#"
                onClick={(e) => {
                  e.preventDefault()
                  setIsA11yModalOpen(true)
                }}
                className={styles.a11yLink}
              >
                {t('a11y_access_link')}
              </a>
            </div>
            <div className={styles.mapContainer}>
              <MapView position={[13.0827, 80.2707]} />
            </div>
          </section>
        </div>
      </div>
      <A11yModal isOpen={isA11yModalOpen} onClose={() => setIsA11yModalOpen(false)} />
    </>
  )
}

export default Dashboard