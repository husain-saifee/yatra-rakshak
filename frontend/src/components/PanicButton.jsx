import React, { useState } from 'react'
import { FaExclamationTriangle } from 'react-icons/fa'
import { useTranslation } from 'react-i18next'
import styles from './PanicButton.module.css'
import { triggerPanic } from '../services/api'

const TOURIST_ID = 1

const PanicButton = () => {
  const { t } = useTranslation()
  const [isLocating, setIsLocating] = useState(false)

  const handlePanicClick = () => {
    if (!navigator.geolocation) {
      alert('Geolocation is not supported by your browser.')
      return
    }

    setIsLocating(true)

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords
        try {
          await triggerPanic(TOURIST_ID, { latitude, longitude })
          alert(`Panic Alert Sent!\nYour location: ${latitude}, ${longitude}`)
        } catch (error) {
          console.error('Failed to send panic signal', error)
          alert('Could not send panic signal. Please try again.')
        } finally {
          setIsLocating(false)
        }
      },
      (error) => {
        console.error('Error getting location:', error.message)
        alert('Could not get your location. Please ensure location services are enabled.')
        setIsLocating(false)
      },
      { enableHighAccuracy: true }
    )
  }

  return (
    <button
      onClick={handlePanicClick}
      disabled={isLocating}
      className={styles.panicButton}
      aria-label={t('panic_button_aria')}
    >
      <FaExclamationTriangle className={styles.panicIcon} aria-hidden="true" />
      {isLocating ? t('getting_location') : t('panic_button_label')}
    </button>
  )
}

export default PanicButton