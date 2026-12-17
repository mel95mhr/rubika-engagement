import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { api, getToken, setToken, clearToken } from "./api";

const Ctx = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const t = getToken();
    if (!t) { setLoading(false); return; }
    api("/api/me").then(setUser).catch(() => clearToken()).finally(() => setLoading(false));
  }, []);
  const login = async (phone, code) => {
    const data = await api("/api/auth/verify-otp", { method: "POST", body: JSON.stringify({ phone, code }) });
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };
  const adminLogin = async (username, password) => {
    const data = await api("/api/auth/admin-login", { method: "POST", body: JSON.stringify({ username, password }) });
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };
  const requestOtp = (phone) => api("/api/auth/request-otp", { method: "POST", body: JSON.stringify({ phone }) });
  const logout = () => { clearToken(); setUser(null); };
  const refresh = useCallback(() => api("/api/me").then(setUser), []);
  return <Ctx.Provider value={{ user, loading, login, requestOtp, logout, refresh, adminLogin }}>{children}</Ctx.Provider>;
}
export const useAuth = () => useContext(Ctx);
