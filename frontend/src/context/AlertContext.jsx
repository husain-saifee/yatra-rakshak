import React, { useState, useCallback } from "react";
import { AlertContext } from "./useAlerts";

export const AlertProvider = ({ children }) => {
  const [alerts, setAlertsState] = useState([]);

  const setAlerts = useCallback((items) => {
    setAlertsState(Array.isArray(items) ? items : []);
  }, []);

  const addAlert = useCallback((newAlert) => {
    setAlertsState((prevAlerts) => {
      const deduped = prevAlerts.filter((a) => a.id !== newAlert.id);
      return [newAlert, ...deduped];
    });
  }, []);

  const removeAlert = useCallback((alertId) => {
    setAlertsState((prevAlerts) => prevAlerts.filter((a) => a.id !== alertId));
  }, []);

  return (
    <AlertContext.Provider value={{ alerts, setAlerts, addAlert, removeAlert }}>
      {children}
    </AlertContext.Provider>
  );
};
