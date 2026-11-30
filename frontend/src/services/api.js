/**
 * Centralized REST API client for Flask backend communication.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

export function getStoredToken() {
  return localStorage.getItem("tax_assistant_token");
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem("tax_assistant_token", token);
  } else {
    localStorage.removeItem("tax_assistant_token");
  }
}

async function request(path, options = {}) {
  const token = getStoredToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (options.rawResponse) {
    if (!response.ok) {
      let errMsg = "Request failed";
      try {
        const json = await response.json();
        errMsg = json.notice || json.error || errMsg;
      } catch {
        // ignore parse errors on binary response
      }
      const err = new Error(errMsg);
      err.status = response.status;
      throw err;
    }
    return response;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const err = new Error(data.notice || data.error || "An error occurred.");
    err.status = response.status;
    err.payload = data;
    throw err;
  }
  return data;
}

export const api = {
  // Auth
  register: (body) => request("/auth/register", { method: "POST", body: JSON.stringify(body) }),
  login: (body) => request("/auth/login", { method: "POST", body: JSON.stringify(body) }),
  logout: () => request("/auth/logout", { method: "POST" }),
  me: () => request("/auth/me"),

  // Profile
  getProfile: () => request("/profile"),
  updateProfile: (body) => request("/profile", { method: "PUT", body: JSON.stringify(body) }),

  // Tax Data & Engine
  getFinancialYears: () => request("/tax/financial-years"),
  getRules: (fy) => request(`/tax/rules${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  getDashboard: (fy) => request(`/tax/dashboard${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  getIncome: (fy) => request(`/tax/income${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  saveIncome: (body) => request("/tax/income", { method: "PUT", body: JSON.stringify(body) }),
  getDeductions: (fy) => request(`/tax/deductions${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  saveDeductions: (body) => request("/tax/deductions", { method: "PUT", body: JSON.stringify(body) }),
  calculateTax: (body) => request("/tax/calculate", { method: "POST", body: JSON.stringify(body) }),
  compareTax: (fy) => request(`/tax/compare${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  getOpportunities: (fy) => request(`/tax/opportunities${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  getHistory: () => request("/tax/history"),
  deleteHistory: (id) => request(`/tax/history/${id}`, { method: "DELETE" }),

  // AI Advisor (Isolated Mock Service)
  askAdvisor: (body) => request("/advisor/ask", { method: "POST", body: JSON.stringify(body) }),

  // Reports
  getReportSummary: (fy) =>
    request(`/reports/summary-data${fy ? `?financial_year=${encodeURIComponent(fy)}` : ""}`),
  downloadReportPdf: async (fy, historyId = null) => {
    const query = historyId
      ? `?history_id=${historyId}`
      : fy
        ? `?financial_year=${encodeURIComponent(fy)}`
        : "";
    const resp = await request(`/reports/pdf${query}`, { rawResponse: true });
    return resp.blob();
  },
};
