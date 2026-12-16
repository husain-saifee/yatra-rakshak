import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

export const WS_BASE_URL =
  import.meta.env.VITE_WS_BASE_URL || "ws://127.0.0.1:8000";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers["Authorization"] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// --- Auth & Registration APIs ---
export const loginTourist = async (email, password) => {
  const params = new URLSearchParams();
  params.append("username", email);
  params.append("password", password);
  const response = await apiClient.post("/token", params, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return response.data;
};

export const loginAuthority = async (username, password) => {
  const params = new URLSearchParams();
  params.append("username", username);
  params.append("password", password);
  const response = await apiClient.post("/authorities/token", params, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return response.data;
};

export const demoLogin = async (role, email = null) => {
  const response = await apiClient.post("/demo-login", { role, email });
  return response.data;
};

export const registerTourist = (registrationData) => {
  return apiClient.post("/register-tourist", registrationData);
};

// --- Tourist Portal APIs ---
export const getTouristById = (touristId) => {
  return apiClient.get(`/tourists/${touristId}`);
};

export const getMyProfile = () => {
  return apiClient.get("/tourists/me");
};

export const updateLocation = (touristId, locationData) => {
  return apiClient.post(`/update-location/${touristId}`, locationData);
};

export const triggerPanic = (touristId, locationData) => {
  return apiClient.post(`/panic/${touristId}`, locationData);
};

// --- Authority Dashboard APIs ---
export const getDashboardStats = () => {
  return apiClient.get("/stats");
};

export const getActiveTouristLocations = () => {
  return apiClient.get("/active-tourists/locations");
};

export const getRecentAlerts = () => {
  return apiClient.get("/alerts/recent");
};

export const getHighRiskZones = () => {
  return apiClient.get("/high-risk-zones");
};

export const searchTourists = (name) => {
  return apiClient.get(`/authorities/search?name=${encodeURIComponent(name)}`);
};

export const logFir = (firData) => {
  return apiClient.post("/authorities/log-fir", firData);
};

export const resolveAlert = (alertId) => {
  return apiClient.post(`/authorities/alerts/${alertId}/resolve`);
};
