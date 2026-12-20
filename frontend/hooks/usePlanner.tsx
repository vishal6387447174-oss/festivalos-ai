"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, getWsUrl } from "@/services/api";

export type DemoBranch = "room_220" | "shift_slot" | "cancel";

interface PlannerContextValue {
  state: any;
  loading: boolean;
  busy: boolean;
  activeLabel: string | null;
  selectedStepVersion: number | null;
  setSelectedStepVersion: (v: number | null) => void;
  toast: { type: "ok" | "err"; text: string } | null;
  clearToast: () => void;
  refresh: () => Promise<void>;
  applyUpdate: (updateType: string, parameters?: Record<string, any>) => Promise<void>;
  runOrderedSequence: () => Promise<void>;
  runDemoCase: (branch?: DemoBranch) => Promise<void>;
  importDataset: (payload: Record<string, any>) => Promise<void>;
  resetPlan: () => Promise<void>;
  addEvent: (payload: Record<string, any>) => Promise<void>;
  deleteEvent: (eventId: number) => Promise<void>;
}

const PlannerContext = createContext<PlannerContextValue | null>(null);

export function PlannerProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [busy, setBusy] = useState<boolean>(false);
  const [activeLabel, setActiveLabel] = useState<string | null>(null);
  const [selectedStepVersion, setSelectedStepVersion] = useState<number | null>(null);
  const [toast, setToast] = useState<{ type: "ok" | "err"; text: string } | null>(null);

  const notify = (type: "ok" | "err", text: string) => {
    setToast({ type, text });
  };

  const refresh = useCallback(async () => {
    try {
      const data = await apiFetch("/api/planner/state");
      setState(data);
    } catch (e: any) {
      notify("err", e.message || "Unable to load planner state.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(getWsUrl());
      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data);
          if (msg.event === "state_updated") refresh();
        } catch {
          // ignore
        }
      };
    } catch {
      // WebSocket optional on serverless
    }
    return () => {
      try {
        ws?.close();
      } catch {
        // ignore
      }
    };
  }, [refresh]);

  const applyUpdate = async (updateType: string, parameters: Record<string, any> = {}) => {
    setBusy(true);
    setActiveLabel(updateType);
    try {
      const priorUpdates = Array.isArray(state?.applied_update_specs) ? state.applied_update_specs : [];
      const res = await apiFetch("/api/planner/updates/apply", {
        method: "POST",
        body: JSON.stringify({
          update_type: updateType,
          parameters,
          prior_updates: priorUpdates,
        }),
      });
      setState(res.state);
      setSelectedStepVersion(res.step_output?.version ?? null);
      notify(
        "ok",
        `${res.step_output?.update_applied?.title || "Update applied"} — ${res.step_output?.solver?.status} (${res.step_output?.solver?.runtime_ms}ms)`
      );
    } catch (e: any) {
      notify("err", e.message || "Failed to process update.");
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const runOrderedSequence = async () => {
    setBusy(true);
    setActiveLabel("ordered_sequence");
    try {
      const res = await apiFetch("/api/planner/updates/run-ordered-sequence", { method: "POST" });
      setState(res.final_state);
      setSelectedStepVersion(res.final_state?.festival?.schedule_version ?? null);
      notify("ok", "Processed all 3 updates in order (Speaker Cancels → 2 Venues Close → Sponsor Withdraws).");
    } catch (e: any) {
      notify("err", e.message || "Failed to run ordered sequence.");
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const runDemoCase = async (branch: DemoBranch = "room_220") => {
    setBusy(true);
    setActiveLabel(`demo_case_${branch}`);
    try {
      const res = await apiFetch(`/api/planner/demo-case?branch=${branch}`, {
        method: "POST",
        body: JSON.stringify({ branch }),
      });
      setState(res.final_state);
      setSelectedStepVersion(res.demo_step?.version ?? null);
      const msgs: Record<DemoBranch, string> = {
        room_220: "Demo Branch A: Budget -30% to ₹3.5L; 200-seat workshop relocated to 220-seat VEN-09 (120-seat rejected).",
        shift_slot: "Demo Branch B: 220-seat VEN-09 busy at original slot; workshop shifted to feasible open slot in VEN-09.",
        cancel: "Demo Branch C: 220-seat VEN-09 unavailable (only 120-seat VEN-10 open); workshop cleanly cancelled (0 infeasible credit).",
      };
      notify("ok", msgs[branch]);
    } catch (e: any) {
      notify("err", e.message || "Failed to run Demo Case.");
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const importDataset = async (payload: Record<string, any>) => {
    setBusy(true);
    setActiveLabel("import_dataset");
    try {
      const res = await apiFetch("/api/planner/import", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setState(res.state);
      setSelectedStepVersion(res.state?.festival?.schedule_version ?? 1);
      const c = res.imported_counts || {};
      notify(
        "ok",
        `Imported ${c.events || 0} events, ${c.venues || 0} rooms, ${c.volunteers || 0} volunteers — solved via OR-Tools CP-SAT.`
      );
    } catch (e: any) {
      notify("err", e.message || "Custom dataset import failed.");
      throw e;
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const resetPlan = async () => {
    setBusy(true);
    setActiveLabel("reset");
    try {
      const res = await apiFetch("/api/planner/reset", { method: "POST" });
      setState(res);
      setSelectedStepVersion(1);
      notify("ok", "Reset to Starting Plan v1 (30/30 events, ₹5,00,000 remaining budget).");
    } catch (e: any) {
      notify("err", e.message || "Failed to reset plan.");
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const addEvent = async (payload: Record<string, any>) => {
    setBusy(true);
    setActiveLabel("add_event");
    try {
      const priorUpdates = Array.isArray(state?.applied_update_specs) ? state.applied_update_specs : [];
      const res = await apiFetch("/api/planner/events", {
        method: "POST",
        body: JSON.stringify({ ...payload, prior_updates: priorUpdates }),
      });
      setState(res.state);
      setSelectedStepVersion(res.step_output?.version ?? null);
      notify("ok", `Added ${res.created_event_id} and re-optimized upcoming timetable via CP-SAT.`);
    } catch (e: any) {
      notify("err", e.message || "Failed to add event.");
      throw e;
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  const deleteEvent = async (eventId: number) => {
    setBusy(true);
    setActiveLabel("delete_event");
    try {
      const res = await apiFetch(`/api/planner/events/${eventId}`, { method: "DELETE" });
      setState(res.state);
      setSelectedStepVersion(res.step_output?.version ?? null);
      notify("ok", "Removed upcoming event and re-optimized timetable.");
    } catch (e: any) {
      notify("err", e.message || "Cannot delete event.");
    } finally {
      setBusy(false);
      setActiveLabel(null);
    }
  };

  return (
    <PlannerContext.Provider
      value={{
        state,
        loading,
        busy,
        activeLabel,
        selectedStepVersion,
        setSelectedStepVersion,
        toast,
        clearToast: () => setToast(null),
        refresh,
        applyUpdate,
        runOrderedSequence,
        runDemoCase,
        importDataset,
        resetPlan,
        addEvent,
        deleteEvent,
      }}
    >
      {children}
    </PlannerContext.Provider>
  );
}

export function usePlanner() {
  const ctx = useContext(PlannerContext);
  if (!ctx) throw new Error("usePlanner must be used inside PlannerProvider");
  return ctx;
}
