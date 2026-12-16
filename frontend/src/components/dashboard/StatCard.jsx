import React from 'react';
import styles from './StatCard.module.css';

const StatCard = ({ title, value, icon, color = 'blue' }) => {
  const colorMap = {
    blue: styles.blue,
    orange: styles.orange,
    red: styles.red,
  };
  
  return (
    <div className={styles.card}>
      <div className={`${styles.iconWrapper} ${colorMap[color]}`}>
        {icon}
      </div>
      <div className={styles.textWrapper}>
        <p className={styles.title}>{title}</p>
        <p className={styles.value}>{value}</p>
      </div>
    </div>
  );
};

export default StatCard;