"use client";

import React, { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  RefreshCw,
  X,
  TrendingDown,
} from "lucide-react";
import { api, RAGDriftBaselineOut, RAGDriftCheckResponse } from "@/lib/api";

interface RAGDriftModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function RAGDriftModal({ isOpen, onClose }: RAGDriftModalProps) {
  const [baselines, setBaselines] = useState<RAGDriftBaselineOut[]>([]);
  const [lastCheck, setLastCheck] = useState<RAGDriftCheckResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isChecking, setIsChecking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      loadBaselines();
    }
  }, [isOpen]);

  const loadBaselines = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.listRagDriftBaselines();
      setBaselines(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load RAG drift baselines");
    } finally {
      setIsLoading(false);
    }
  };

  const handleRunCheck = async () => {
    setIsChecking(true);
    setError(null);
    try {
      const res = await api.runRagDriftCheck();
      setLastCheck(res);
      setBaselines(res.results);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to run drift check");
    } finally {
      setIsChecking(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-slate-900/50 dark:bg-black/75 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-4xl max-h-[92vh] flex flex-col rounded-2xl bg-white dark:bg-[#0c1222] border border-slate-200 dark:border-white/[0.08] shadow-2xl overflow-hidden text-slate-900 dark:text-white">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-black/40 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-10 h-10 rounded-xl bg-amber-50 dark:bg-amber-500/15 border border-amber-200 dark:border-amber-500/30 flex items-center justify-center text-amber-600 dark:text-amber-400 shrink-0">
              <Activity className="w-5 h-5" />
            </div>
            <div className="min-w-0">
              <h2 className="text-base sm:text-lg font-bold tracking-tight truncate">
                RAG Drift &amp; Regression Monitor
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 truncate">
                Compare live RAG Triad scores against pinned baselines and trigger SSE/webhook alerts
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/[0.08] transition-colors shrink-0"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5 sm:p-6 overflow-y-auto space-y-4 flex-1">
          {error && (
            <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-500/30 text-xs font-medium text-rose-700 dark:text-rose-300 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              {error}
            </div>
          )}

          {lastCheck && (
            <div
              className={`p-3.5 rounded-xl border text-xs flex items-center gap-2.5 ${
                lastCheck.alerts_triggered > 0
                  ? "bg-amber-50 dark:bg-amber-500/10 border-amber-200 dark:border-amber-500/30 text-amber-900 dark:text-amber-200"
                  : "bg-emerald-50 dark:bg-emerald-500/10 border-emerald-200 dark:border-emerald-500/30 text-emerald-900 dark:text-emerald-200"
              }`}
            >
              {lastCheck.alerts_triggered > 0 ? (
                <TrendingDown className="w-4 h-4 shrink-0 text-amber-500" />
              ) : (
                <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-500" />
              )}
              <span>
                Checked <strong>{lastCheck.checked_count}</strong> pinned document(s) &bull;{" "}
                <strong>{lastCheck.alerts_triggered}</strong> regression alert(s) triggered.
              </span>
            </div>
          )}

          {isLoading ? (
            <div className="py-12 flex flex-col items-center justify-center gap-2 text-xs text-slate-500">
              <RefreshCw className="w-6 h-6 animate-spin text-cyan-500" />
              Loading pinned RAG baselines...
            </div>
          ) : baselines.length === 0 ? (
            <div className="p-8 text-center rounded-xl border border-dashed border-slate-300 dark:border-white/[0.12] space-y-2">
              <p className="text-sm font-semibold">No RAG Drift Baselines Pinned Yet</p>
              <p className="text-xs text-slate-500 dark:text-slate-400 max-w-md mx-auto">
                Open the RAG Triad Benchmark on any document and click &quot;Pin Drift Baseline&quot; to start monitoring it for grounding regressions.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-slate-200 dark:divide-white/[0.06] rounded-xl border border-slate-200 dark:border-white/[0.08] overflow-hidden">
              {baselines.map((b) => (
                <div
                  key={b.id}
                  className="p-3.5 bg-white dark:bg-white/[0.02] flex flex-col sm:flex-row sm:items-center justify-between gap-2.5"
                >
                  <div className="min-w-0">
                    <div className="text-xs font-bold text-slate-900 dark:text-white truncate">
                      {b.document_title}
                    </div>
                    <div className="text-[11px] font-mono text-slate-500 dark:text-slate-400">
                      Baseline {(b.baseline_composite_score * 100).toFixed(1)}% &bull; Latest{" "}
                      {(b.latest_composite_score * 100).toFixed(1)}% &bull; Threshold -
                      {(b.drift_threshold * 100).toFixed(0)}%
                    </div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    <span className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-white/[0.06] text-[11px] font-mono font-bold">
                      Delta {b.drift_delta >= 0 ? "+" : ""}
                      {(b.drift_delta * 100).toFixed(1)}%
                    </span>
                    {b.status === "drift_detected" ? (
                      <span className="px-2 py-0.5 rounded-md bg-rose-50 dark:bg-rose-500/15 border border-rose-200 dark:border-rose-500/30 text-rose-700 dark:text-rose-300 text-[11px] font-mono font-bold">
                        DRIFT DETECTED
                      </span>
                    ) : (
                      <span className="px-2 py-0.5 rounded-md bg-emerald-50 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-[11px] font-mono font-bold">
                        HEALTHY
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 border-t border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-black/40 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={handleRunCheck}
            disabled={isChecking || baselines.length === 0}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-500 text-xs font-semibold text-white shadow-sm transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isChecking ? "animate-spin" : ""}`} />
            {isChecking ? "Checking Baselines..." : "Run Drift Check Now"}
          </button>
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-slate-200 hover:bg-slate-300 dark:bg-white/[0.08] dark:hover:bg-white/[0.15] text-xs font-semibold text-slate-800 dark:text-slate-200 transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
