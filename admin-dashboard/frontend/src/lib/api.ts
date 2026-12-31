const API_BASE = import.meta.env.VITE_API_URL || "/api/v1";

export const TOKEN_KEYS = {
  access: "nexora_access_token",
  refresh: "nexora_refresh_token",
};

async function refreshAccessToken(): Promise<string | null> {
  const refresh = localStorage.getItem(TOKEN_KEYS.refresh);
  if (!refresh) return null;

  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  });

  if (!res.ok) {
    localStorage.removeItem(TOKEN_KEYS.access);
    localStorage.removeItem(TOKEN_KEYS.refresh);
    return null;
  }

  const data = await res.json();
  localStorage.setItem(TOKEN_KEYS.access, data.access_token);
  localStorage.setItem(TOKEN_KEYS.refresh, data.refresh_token);
  return data.access_token;
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem(TOKEN_KEYS.access);
  const headers = new Headers(options.headers || {});
  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401 && path !== "/auth/login" && path !== "/auth/refresh") {
    const newToken = await refreshAccessToken();
    if (newToken) {
      headers.set("Authorization", `Bearer ${newToken}`);
      res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    }
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json();
}

export function getApiBase(): string {
  return API_BASE;
}
