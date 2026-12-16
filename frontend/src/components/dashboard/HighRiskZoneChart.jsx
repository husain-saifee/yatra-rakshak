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
          <BarChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
            <XAxis dataKey="name" tick={{ fill: "var(--ink-secondary)", fontSize: 12 }} />
            <YAxis allowDecimals={false} tick={{ fill: "var(--ink-secondary)", fontSize: 12 }} />
            <Tooltip
              contentStyle={{
                backgroundColor: "var(--bg-surface)",
                border: "1px solid var(--border-subtle)",
                borderRadius: "8px",
                color: "var(--ink-primary)",
              }}
            />
            <Legend />
            <Bar dataKey="tourists" name="Tourists in Zone" fill="#0F5C6E" radius={[4, 4, 0, 0]} />
            <Bar dataKey="alerts" name="Active Alerts" fill="#D97706" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default HighRiskZoneChart;
