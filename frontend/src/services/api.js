import axios from "axios";

const apiClient = axios.create({
  baseURL: "http://127.0.0.1:8000/api/v1",
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach token to all requests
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

// --- Tourist Portal APIs ---
export const getTouristById = (touristId) => {
  // Note: Backend endpoint not yet implemented; return mock for now
  return Promise.resolve({
    data: {
      id: touristId,
      name: "Priya Sharma",
      kyc: { type: "Aadhaar", number: "XXXX XXXX 1234" },
      validity: { from: "15-Sep-2025", to: "25-Sep-2025" },
      emergencyContacts: [
        { name: "Rohan (Brother)", phone: "+91 98765 43210" },
        { name: "Tourism Helpline", phone: "1363" },
      ],
      safetyScore: 85,
    },
  });
  // return apiClient.get(`/tourist/${touristId}`);
};

export const loginTourist = async (email, password) => {
  const params = new URLSearchParams();
  params.append("username", email);
  params.append("password", password);
  const response = await apiClient.post("/token", params);
  if (response.data.access_token) {
    localStorage.setItem("token", response.data.access_token);
  }
  return response.data;
};

export const loginAuthority = async (username, password) => {
  const params = new URLSearchParams();
  params.append("username", username);
  params.append("password", password);

  // Note the different endpoint for authority login
  const response = await apiClient.post("/authorities/token", params);
  if (response.data.access_token) {
    localStorage.setItem("token", response.data.access_token);
  }
  return response.data;
};

export const registerTourist = (registrationData) => {
  return apiClient.post("/register-tourist", registrationData);
};

export const updateLocation = (_touristId, locationData) => {
  return apiClient.post(`/update-location`, locationData);
};

export const triggerPanic = (touristId, locationData) => {
  return apiClient.post(`/panic/${touristId}`, locationData);
};

// --- Tourist Profile APIs ---
export const getMyProfile = () => {
  return apiClient.get("/tourists/me");
};

// --- Authority Dashboard APIs ---
export const getDashboardStats = () => {
  return apiClient.get("/stats");
};

export const getActiveTouristLocations = () => {
  return apiClient.get("/active-tourists/locations");
};

export const searchTourists = (name) => {
  return apiClient.get(`/authorities/search?name=${encodeURIComponent(name)}`);
};

export const logFir = (firData) => {
  return apiClient.post("/authorities/log-fir", firData);
};
