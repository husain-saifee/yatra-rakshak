import { createContext, useContext } from "react";

export const AlertContext = createContext({
  alerts: [],
  setAlerts: () => {},
  addAlert: () => {},
  removeAlert: () => {},
});

export const useAlerts = () => useContext(AlertContext);
