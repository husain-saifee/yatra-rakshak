import React, { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { jwtDecode } from "jwt-decode";
import { AuthContext } from "./useAuth";
import { demoLogin, loginAuthority, loginTourist } from "../services/api";

function parseSessionFromStorage() {
  const token = localStorage.getItem("token");
  if (!token) return null;

  try {
    const decoded = jwtDecode(token);
    if (decoded.exp && decoded.exp * 1000 < Date.now()) {
      localStorage.removeItem("token");
      localStorage.removeItem("userRole");
      localStorage.removeItem("userId");
      localStorage.removeItem("userName");
      return null;
    }
    const role = decoded.role || localStorage.getItem("userRole");
    const id = decoded.sub_id || (role === "authority" ? "authority" : Number(localStorage.getItem("userId")));
    const name = localStorage.getItem("userName") || decoded.sub || role;
    if (!role) return null;
    return { role, id, name, token };
  } catch {
    localStorage.removeItem("token");
    return null;
  }
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => parseSessionFromStorage());
  const navigate = useNavigate();

  useEffect(() => {
    setUser(parseSessionFromStorage());
  }, []);

  const persistAuthSession = useCallback((authPayload) => {
    localStorage.setItem("token", authPayload.access_token);
    localStorage.setItem("userRole", authPayload.role);
    localStorage.setItem("userId", String(authPayload.user_id));
    localStorage.setItem("userName", authPayload.name || authPayload.role);
    setUser({
      role: authPayload.role,
      id: authPayload.user_id,
      name: authPayload.name || authPayload.role,
      token: authPayload.access_token,
    });
  }, []);

  const signInTourist = useCallback(
    async (email, password) => {
      const data = await loginTourist(email, password);
      persistAuthSession(data);
      return data;
    },
    [persistAuthSession]
  );

  const signInAuthority = useCallback(
    async (username, password) => {
      const data = await loginAuthority(username, password);
      persistAuthSession(data);
      return data;
    },
    [persistAuthSession]
  );

  const signInDemo = useCallback(
    async (role) => {
      const data = await demoLogin(role);
      persistAuthSession(data);
      return data;
    },
    [persistAuthSession]
  );

  const onLogout = useCallback(() => {
    setUser(null);
    localStorage.removeItem("token");
    localStorage.removeItem("userRole");
    localStorage.removeItem("userId");
    localStorage.removeItem("userName");
    navigate("/login");
  }, [navigate]);

  const isAuthenticated = useCallback(() => Boolean(user?.token), [user]);
  const isAuthority = useCallback(() => user?.role === "authority", [user]);
  const isTourist = useCallback(() => user?.role === "tourist", [user]);

  return (
    <AuthContext.Provider
      value={{
        user,
        loading: false,
        signInTourist,
        signInAuthority,
        signInDemo,
        onLogout,
        isAuthenticated,
        isAuthority,
        isTourist,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};
