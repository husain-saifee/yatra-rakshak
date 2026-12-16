import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import styles from "./HighRiskZoneChart.module.css";

const HighRiskZoneChart = ({ zones = [] }) => {
  const chartData = zones.map((zone) => ({
    name: zone.name,
    tourists: zone.tourists_in_zone ?? 0,
    alerts: zone.recent_incidents ?? 0,
  }));

  return (
    <div className={styles.card}>
      <h3 className={styles.title}>Monitored High-Risk Zone Activity</h3>
      <div className={styles.chartContainer}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Bar dataKey="tourists" name="Tourists in Zone" fill="#3B82F6" />
            <Bar dataKey="alerts" name="Active Alerts" fill="#F97316" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default HighRiskZoneChart;
