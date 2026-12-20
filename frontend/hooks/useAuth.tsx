"use client";

import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import {
  getWsUrl,
  AuthUser,
  apiFetch,
  ensureAuthSession,
  loadOfflineBundle,
  loginWithPassword,
  saveOfflineBundle,
  switchRolePersona,
} from "@/services/api";

interface AppContextValue {
  user: AuthUser | null;
  scheduleVersion: number;
  isOfflineFallback: boolean;
  lastSyncedAt: string | null;
  offlineBundle: any | null;
  unreadNotifications: number;
  refreshGlobalMeta: () => Promise<void>;
  changeRole: (role: string) => Promise<void>;
  signIn: (username: string, password: string) => Promise<void>;
  triggerSafeOfflineSync: () => Promise<string>;
}

const AppContext = createContext<AppContextValue>({
  user: null,
  scheduleVersion: 1,
  isOfflineFallback: false,
  lastSyncedAt: null,
  offlineBundle: null,
  unreadNotifications: 0,
  refreshGlobalMeta: async () => {},
  changeRole: async () => {},
  signIn: async () => {},
  triggerSafeOfflineSync: async () => "",
});

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [scheduleVersion, setScheduleVersion] = useState<number>(1);
  const [isOfflineFallback, setIsOfflineFallback] = useState<boolean>(false);
  const [lastSyncedAt, setLastSyncedAt] = useState<string | null>(null);
  const [offlineBundle, setOfflineBundle] = useState<any | null>(null);
  const [unreadNotifications, setUnreadNotifications] = useState<number>(0);

  const refreshGlobalMeta = useCallback(async () => {
    try {
      const sess = await ensureAuthSession();
      setUser(sess.user);
      const [bundle, notifs] = await Promise.all([
        apiFetch("/api/offline/bundle"),
        apiFetch<any[]>("/api/notifications"),
      ]);
      setScheduleVersion(bundle.schedule_version || 1);
      setLastSyncedAt(bundle.server_synced_at);
      saveOfflineBundle(bundle);
      setOfflineBundle(bundle);
      setUnreadNotifications(notifs.filter((n) => !n.is_read).length);
      setIsOfflineFallback(false);
    } catch {
      setIsOfflineFallback(true);
      const cached = loadOfflineBundle();
      if (cached) {
        setOfflineBundle(cached);
        setScheduleVersion(cached.schedule_version || 1);
        setLastSyncedAt(cached.server_synced_at || cached.cached_client_ts);
      }
    }
  }, []);

  useEffect(() => {
    refreshGlobalMeta();
  }, [refreshGlobalMeta]);

  useEffect(() => {
    let ws: WebSocket | null = null;
    try {
      const wsUrl = getWsUrl();
      ws = new WebSocket(wsUrl);
      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data);
          if (msg.event === "state_updated") {
            refreshGlobalMeta();
          }
        } catch {}
      };
    } catch {}
    return () => {
      if (ws) ws.close();
    };
  }, [refreshGlobalMeta]);

  const changeRole = async (role: string) => {
    const sess = await switchRolePersona(role);
    setUser(sess.user);
    await refreshGlobalMeta();
  };

  const signIn = async (username: string, password: string) => {
    const sess = await loginWithPassword(username, password);
    setUser(sess.user);
    await refreshGlobalMeta();
  };

  const triggerSafeOfflineSync = async (): Promise<string> => {
    const cached = loadOfflineBundle();
    const res = await apiFetch("/api/offline/sync", {
      method: "POST",
      body: JSON.stringify({
        client_schedule_version: cached?.schedule_version || scheduleVersion,
        client_synced_at: cached?.server_synced_at || new Date().toISOString(),
        queued_qr_tokens: [],
      }),
    });
    if (res.fresh_bundle) {
      saveOfflineBundle(res.fresh_bundle);
      setOfflineBundle(res.fresh_bundle);
      setScheduleVersion(res.server_schedule_version);
      setLastSyncedAt(res.fresh_bundle.server_synced_at);
    }
    setIsOfflineFallback(false);
    return res.sync_resolution;
  };

  return (
    <AppContext.Provider
      value={{
        user,
        scheduleVersion,
        isOfflineFallback,
        lastSyncedAt,
        offlineBundle,
        unreadNotifications,
        refreshGlobalMeta,
        changeRole,
        signIn,
        triggerSafeOfflineSync,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  return useContext(AppContext);
}