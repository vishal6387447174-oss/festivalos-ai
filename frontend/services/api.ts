export function getApiBase(): string {
  if (process.env.NEXT_PUBLIC_API_URL) return process.env.NEXT_PUBLIC_API_URL;
  if (typeof window !== "undefined") {
    const h = window.location.hostname;
    if (h === "localhost" || h === "127.0.0.1") return "http://localhost:8000";
    return "";
  }
  return "http://localhost:8000";
}

export function getWsUrl(): string {
  if (process.env.NEXT_PUBLIC_WS_URL) return process.env.NEXT_PUBLIC_WS_URL;
  if (typeof window !== "undefined") {
    const base = getApiBase();
    if (base) return base.replace(/^http/, "ws") + "/ws/live";
    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${proto}//${window.location.host}/ws/live`;
  }
  return "ws://localhost:8000/ws/live";
}

export const API_BASE = getApiBase();
export const WS_URL = getWsUrl();

const AUTH_STORAGE_KEY = "festivalos_auth_v1";
const OFFLINE_STORAGE_KEY = "festivalos_offline_bundle_v1";

export interface AuthUser {
  id: number;
  username: string;
  full_name: string;
  email: string;
  role: "admin" | "organizer" | "finance" | "volunteer" | "judge";
  permissions: string[];
}

export interface StoredSession {
  access_token: string;
  user: AuthUser;
}

export function getStoredSession(): StoredSession | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(AUTH_STORAGE_KEY);
    return raw ? (JSON.parse(raw) as StoredSession) : null;
  } catch {
    return null;
  }
}

export function setStoredSession(session: StoredSession | null): void {
  if (typeof window === "undefined") return;
  if (!session) {
    window.localStorage.removeItem(AUTH_STORAGE_KEY);
  } else {
    window.localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(session));
  }
}

export async function ensureAuthSession(defaultRole: string = "organizer"): Promise<StoredSession> {
  const existing = getStoredSession();
  if (existing?.access_token) return existing;
  const resp = await fetch(`${getApiBase()}/api/auth/quick-role`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ role_name: defaultRole }),
  });
  if (!resp.ok) {
    throw new Error("Unable to initialize authentication session with backend.");
  }
  const data = await resp.json();
  const sess: StoredSession = { access_token: data.access_token, user: data.user };
  setStoredSession(sess);
  return sess;
}

export async function switchRolePersona(roleName: string): Promise<StoredSession> {
  const resp = await fetch(`${getApiBase()}/api/auth/quick-role`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ role_name: roleName }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to switch role.");
  }
  const data = await resp.json();
  const sess: StoredSession = { access_token: data.access_token, user: data.user };
  setStoredSession(sess);
  return sess;
}

export async function loginWithPassword(username: string, password: string): Promise<StoredSession> {
  const resp = await fetch(`${getApiBase()}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || "Invalid credentials.");
  }
  const data = await resp.json();
  const sess: StoredSession = { access_token: data.access_token, user: data.user };
  setStoredSession(sess);
  return sess;
}

export async function apiFetch<T = any>(path: string, options: RequestInit = {}): Promise<T> {
  let sess = await ensureAuthSession();
  const makeHeaders = (token: string): Record<string, string> => ({
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
    ...((options.headers as Record<string, string>) || {}),
  });

  let resp = await fetch(`${getApiBase()}${path}`, {
    ...options,
    headers: makeHeaders(sess.access_token),
  });

  if (resp.status === 401) {
    const prevRole = sess.user?.role || "organizer";
    setStoredSession(null);
    try {
      sess = await ensureAuthSession(prevRole);
      resp = await fetch(`${getApiBase()}${path}`, {
        ...options,
        headers: makeHeaders(sess.access_token),
      });
    } catch {
      // Fall through to standard error handling if re-auth fails
    }
  }

  if (!resp.ok) {
    const errBody = await resp.json().catch(() => ({ detail: resp.statusText }));
    const msg =
      typeof errBody.detail === "string"
        ? errBody.detail
        : JSON.stringify(errBody.detail || errBody);
    throw new Error(msg);
  }
  return resp.json() as Promise<T>;
}

export async function downloadAuthenticatedFile(path: string, filename: string): Promise<void> {
  const sess = await ensureAuthSession();
  const resp = await fetch(`${getApiBase()}${path}`, {
    headers: { Authorization: `Bearer ${sess.access_token}` },
  });
  if (!resp.ok) throw new Error("Failed to download report.");
  const blob = await resp.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export function saveOfflineBundle(bundle: any): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(
    OFFLINE_STORAGE_KEY,
    JSON.stringify({ ...bundle, cached_client_ts: new Date().toISOString() })
  );
}

export function loadOfflineBundle(): any | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(OFFLINE_STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}