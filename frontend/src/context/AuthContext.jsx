import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, getStoredToken, setStoredToken } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [financialYears, setFinancialYears] = useState([]);
  const [loading, setLoading] = useState(true);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, type = "success") => {
    setToast({ id: Date.now(), message, type });
    setTimeout(() => {
      setToast((current) => (current && current.message === message ? null : current));
    }, 4200);
  }, []);

  const refreshSession = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      const [meRes, fyRes] = await Promise.all([api.me(), api.getFinancialYears()]);
      setUser(meRes.user);
      setProfile(meRes.profile);
      setFinancialYears(fyRes.financial_years || []);
    } catch {
      setStoredToken(null);
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshSession();
  }, [refreshSession]);

  const login = async (email, password) => {
    const res = await api.login({ email, password });
    setStoredToken(res.token);
    setUser(res.user);
    setProfile(res.profile);
    try {
      const fyRes = await api.getFinancialYears();
      setFinancialYears(fyRes.financial_years || []);
    } catch {
      // ignore
    }
    return res;
  };

  const register = async (name, email, password) => {
    const res = await api.register({ name, email, password });
    setStoredToken(res.token);
    setUser(res.user);
    setProfile(res.profile);
    try {
      const fyRes = await api.getFinancialYears();
      setFinancialYears(fyRes.financial_years || []);
    } catch {
      // ignore
    }
    return res;
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore network failure on stateless logout
    }
    setStoredToken(null);
    setUser(null);
    setProfile(null);
  };

  const updateActiveProfile = (updatedProfile) => {
    setProfile(updatedProfile);
    if (updatedProfile?.full_name) {
      setUser((prev) => (prev ? { ...prev, name: updatedProfile.full_name } : prev));
    }
  };

  const selectedFY = profile?.financial_year || "FY 2025-26";

  const changeFinancialYear = async (newFy) => {
    if (!profile) return;
    const res = await api.updateProfile({ ...profile, financial_year: newFy });
    setProfile(res.profile);
    showToast(`Switched active financial year to ${newFy}`);
    return res.profile;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        profile,
        selectedFY,
        financialYears,
        loading,
        toast,
        setToast,
        showToast,
        login,
        register,
        logout,
        refreshSession,
        updateActiveProfile,
        changeFinancialYear,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
