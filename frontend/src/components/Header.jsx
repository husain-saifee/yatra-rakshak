import React from 'react'
import { FaShieldAlt } from 'react-icons/fa'
import { useTranslation } from 'react-i18next'
import { useAuth } from '../context/AuthContext'
import { useNavigate, Link } from 'react-router-dom'
import { toast } from 'react-toastify'
import styles from './Header.module.css'

const Header = () => {
  const { t, i18n } = useTranslation()
  const { user, onLogout, isAuthority, isTourist } = useAuth()
  const navigate = useNavigate()
  
  const languages = [
    { code: 'en', lang: 'English' },
    { code: 'hi', lang: 'हिन्दी' },
    { code: 'bn', lang: 'বাংলা' },
  ]

  const changeLanguage = (lng) => {
    i18n.changeLanguage(lng)
  }

  const handleLogout = () => {
    onLogout()
    toast.success('Logged out successfully!')
    navigate('/login')
  }

  const handleDashboardClick = () => {
    if (isAuthority()) {
      navigate('/authority-dashboard')
    } else if (isTourist()) {
      navigate('/tourist-dashboard')
    } else {
      navigate('/')
    }
  }

  return (
    <header className={styles.header}>
      <nav className={`${styles.nav} container`}>
        <div className={styles.logoContainer}>
          <FaShieldAlt className={styles.logoIcon} aria-hidden="true" />
          <a href="/" className={styles.logoText}>
            {t('header_title')}
          </a>
        </div>
        <div className={styles.navLinks}>
          <button 
            onClick={handleDashboardClick}
            className={styles.navButton}
          >
            {t('nav_dashboard')}
          </button>
          {isTourist() && (
            <Link to="/profile" className={styles.navLink}>
              {t('nav_profile')}
            </Link>
          )}
          <span className={styles.userInfo}>
            {user?.role === 'tourist' ? 'Tourist User' : 'Authority User'} ({user?.role})
          </span>
          <button 
            onClick={handleLogout}
            className={styles.navButton}
          >
            {t('nav_logout')}
          </button>
          <div className={styles.languageSelector}>
            <select
              value={i18n.language}
              onChange={(e) => changeLanguage(e.target.value)}
              aria-label="Select language"
            >
              {languages.map((lng) => (
                <option key={lng.code} value={lng.code}>
                  {lng.lang}
                </option>
              ))}
            </select>
          </div>
        </div>
      </nav>
    </header>
  )
}

export default Header