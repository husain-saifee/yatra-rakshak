import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import styles from './HighRiskZoneChart.module.css';

const data = [
  { name: 'Zone A', tourists: 45, alerts: 5 },
  { name: 'Zone B', tourists: 89, alerts: 12 },
  { name: 'Zone C', tourists: 32, alerts: 2 },
  { name: 'Zone D', tourists: 67, alerts: 8 },
];

const HighRiskZoneChart = () => {
  return (
    <div className={styles.card}>
      <h3 className={styles.title}>Tourist Distribution in High-Risk Zones</h3>
      <div className={styles.chartContainer}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="tourists" fill="#3B82F6" />
            <Bar dataKey="alerts" fill="#F97316" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default HighRiskZoneChart;