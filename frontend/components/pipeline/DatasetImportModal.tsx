"use client";

import React, { useRef, useState } from "react";
import { Download, FileJson, Loader2, Upload, X } from "lucide-react";
import { apiFetch } from "@/services/api";

interface DatasetImportModalProps {
  open: boolean;
  busy: boolean;
  onClose: () => void;
  onImport: (payload: Record<string, any>) => Promise<void>;
}

export default function DatasetImportModal({
  open,
  busy,
  onClose,
  onImport,
}: DatasetImportModalProps) {
  const [jsonText, setJsonText] = useState<string>("");
  const [loadingTemplate, setLoadingTemplate] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement | null>(null);

  if (!open) return null;

  const loadTemplate = async () => {
    setLoadingTemplate(true);
    setErrorMsg(null);
    try {
      const data = await apiFetch("/api/planner/input-dataset");
      setJsonText(JSON.stringify(data, null, 2));
    } catch (e: any) {
      setErrorMsg(e.message || "Failed to fetch current dataset template.");
    } finally {
      setLoadingTemplate(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setErrorMsg(null);
    const reader = new FileReader();
    reader.onload = () => {
      setJsonText(String(reader.result || ""));
    };
    reader.onerror = () => setErrorMsg("Unable to read selected file.");
    reader.readAsText(file);
  };

  const handleDownloadTemplate = async () => {
    try {
      const data = jsonText.trim() ? JSON.parse(jsonText) : await apiFetch("/api/planner/input-dataset");
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "festivalos-input-dataset.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setErrorMsg(e.message || "Invalid JSON cannot be downloaded.");
    }
  };

  const handleSubmit = async () => {
    setErrorMsg(null);
    if (!jsonText.trim()) {
      setErrorMsg("Paste a dataset JSON, upload a .json file, or click 'Load Current 30-Event JSON' first.");
      return;
    }
    let parsed: Record<string, any>;
    try {
      parsed = JSON.parse(jsonText);
    } catch (e: any) {
      setErrorMsg(`Invalid JSON syntax: ${e.message}`);
      return;
    }
    try {
      await onImport(parsed);
      onClose();
    } catch (e: any) {
      setErrorMsg(e.message || "Dataset import failed.");
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white border border-slate-200 rounded-3xl shadow-2xl w-full max-w-3xl max-h-[90vh] flex flex-col overflow-hidden">
        <div className="px-6 py-4 bg-gradient-to-r from-indigo-950 to-indigo-800 text-white flex items-center justify-between">
          <div>
            <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-cyan-300 flex items-center gap-1.5">
              <FileJson className="w-3.5 h-3.5" /> CUSTOM TIMETABLE · CAPACITIES · SHIFTS · BUDGET READER
            </div>
            <h2 className="text-base sm:text-lg font-extrabold mt-0.5">
              Import Custom Festival Dataset JSON
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-white"
            aria-label="Close modal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-5 space-y-4 overflow-y-auto flex-1 text-xs">
          <p className="text-slate-600 leading-relaxed">
            Provide any custom festival JSON containing <code className="font-mono font-bold text-indigo-700">venues</code>,{" "}
            <code className="font-mono font-bold text-indigo-700">volunteers</code>,{" "}
            <code className="font-mono font-bold text-indigo-700">events</code>,{" "}
            <code className="font-mono font-bold text-indigo-700">available_budget_inr</code>, and optional ordered{" "}
            <code className="font-mono font-bold text-indigo-700">updates</code>. Google OR-Tools CP-SAT will solve a fresh feasible Starting Plan (v1) and process any included updates in order.
          </p>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={loadingTemplate}
              onClick={loadTemplate}
              className="px-3.5 py-2 rounded-xl bg-indigo-50 hover:bg-indigo-100 border border-indigo-200 text-indigo-800 font-bold flex items-center gap-1.5"
            >
              {loadingTemplate ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <FileJson className="w-3.5 h-3.5" />}
              Load Current 30-Event JSON
            </button>

            <input
              ref={fileRef}
              type="file"
              accept=".json,application/json"
              onChange={handleFileChange}
              className="hidden"
            />
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              className="px-3.5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 border border-slate-300 text-slate-800 font-bold flex items-center gap-1.5"
            >
              <Upload className="w-3.5 h-3.5 text-indigo-600" /> Upload .JSON File
            </button>

            <button
              type="button"
              onClick={handleDownloadTemplate}
              className="px-3.5 py-2 rounded-xl bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 font-bold flex items-center gap-1.5"
            >
              <Download className="w-3.5 h-3.5 text-slate-500" /> Download Template
            </button>
          </div>

          <textarea
            value={jsonText}
            onChange={(e) => setJsonText(e.target.value)}
            rows={14}
            placeholder='Click "Load Current 30-Event JSON" or paste custom { "available_budget_inr": 500000, "venues": [...], "volunteers": [...], "events": [...] }'
            className="w-full rounded-2xl border border-slate-300 bg-slate-50 p-3.5 font-mono text-[11px] text-slate-900 focus:outline-none focus:border-indigo-500 leading-relaxed"
          />

          {errorMsg && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-300 text-rose-800 font-semibold">
              {errorMsg}
            </div>
          )}
        </div>

        <div className="px-6 py-4 bg-slate-50 border-t border-slate-200 flex items-center justify-end gap-2.5 text-xs">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-white hover:bg-slate-100 border border-slate-300 text-slate-700 font-bold"
          >
            Cancel
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={handleSubmit}
            className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-extrabold flex items-center gap-1.5 shadow-md"
          >
            {busy ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Upload className="w-3.5 h-3.5" />}
            {busy ? "Solving via CP-SAT..." : "Import & Solve Starting Plan (CP-SAT)"}
          </button>
        </div>
      </div>
    </div>
  );
}
