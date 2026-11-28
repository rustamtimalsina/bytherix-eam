"use client";

import React, { useEffect, useState, useCallback } from "react";
import {
  ShieldCheck,
  FileText,
  Layers,
  Cpu,
  Database,
  CheckCircle2,
  Loader2,
  Sparkles,
  Play,
  RotateCcw,
} from "lucide-react";

export interface PipelineStage {
  id: number;
  label: string;
  technicalDetail: string;
  icon: React.ElementType;
}

export const INGESTION_STAGES: PipelineStage[] = [
  {
    id: 1,
    label: "Header & SHA-256 Validation",
    technicalDetail: "Strict %PDF- magic bytes & cryptographic duplicate check",
    icon: ShieldCheck,
  },
  {
    id: 2,
    label: "PII Sanitization & Extraction",
    technicalDetail: "Local redaction compliant with enterprise data protection",
    icon: FileText,
  },
  {
    id: 3,
    label: "Semantic Boundary Chunking",
    technicalDetail: "Recursive chunking with 200-token contextual overlap",
    icon: Layers,
  },
  {
    id: 4,
    label: "1536-dim Vector Embeddings",
    technicalDetail: "Generating dense vector embeddings via OpenAI model",
    icon: Cpu,
  },
  {
    id: 5,
    label: "pgvector HNSW Partitioning",
    technicalDetail: "Partitioned vector indexing with cosine distance metrics",
    icon: Database,
  },
];

interface IngestionPipelineTrackerProps {
  fileName?: string;
  isUploading: boolean;
  onSimulationComplete?: () => void;
  className?: string;
}

export function IngestionPipelineTracker({
  fileName = "Enterprise Document.pdf",
  isUploading,
  onSimulationComplete,
  className = "",
}: IngestionPipelineTrackerProps) {
  // If isUploading is true, run automatic progression; if false, allow manual test simulation
  const [isSimulating, setIsSimulating] = useState(false);
  const [activeStage, setActiveStage] = useState(isUploading ? 1 : 5);
  const [progress, setProgress] = useState(isUploading ? 10 : 100);

  const runSimulation = useCallback(() => {
    setIsSimulating(true);
    setActiveStage(1);
    setProgress(15);

    const timers: NodeJS.Timeout[] = [];

    timers.push(
      setTimeout(() => {
        setActiveStage(2);
        setProgress(35);
      }, 700)
    );

    timers.push(
      setTimeout(() => {
        setActiveStage(3);
        setProgress(60);
      }, 1500)
    );

    timers.push(
      setTimeout(() => {
        setActiveStage(4);
        setProgress(85);
      }, 2400)
    );

    timers.push(
      setTimeout(() => {
        setActiveStage(5);
        setProgress(96);
      }, 3300)
    );

    timers.push(
      setTimeout(() => {
        setProgress(100);
        setIsSimulating(false);
        if (onSimulationComplete) onSimulationComplete();
      }, 4200)
    );

    return timers;
  }, [onSimulationComplete]);

  useEffect(() => {
    if (isUploading) {
      const timers = runSimulation();
      return () => timers.forEach(clearTimeout);
    } else if (!isSimulating) {
      // In spec mode (not uploading and not running manual sim), show all 5 verified stages
      setActiveStage(5);
      setProgress(100);
    }
  }, [isUploading, isSimulating, runSimulation]);

  const isLive = isUploading || isSimulating;

  return (
    <div
      className={`w-full rounded-2xl bg-white/95 dark:bg-slate-950/90 border border-slate-200 dark:border-indigo-500/30 p-4 sm:p-5 shadow-xl dark:shadow-2xl backdrop-blur-md space-y-4 select-none transition-colors duration-200 ${className}`}
    >
      {/* Top Header: File info, badge, simulation button & live progress */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200/80 dark:border-white/10">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-8 h-8 rounded-lg bg-indigo-50 dark:bg-indigo-500/20 border border-indigo-200 dark:border-indigo-500/30 flex items-center justify-center shrink-0">
            <Sparkles className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded font-bold bg-indigo-50 dark:bg-indigo-500/20 text-indigo-700 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-500/30">
                {isLive ? "Live Ingestion Telemetry" : "Ingestion Pipeline Spec"}
              </span>
              <span className="text-[11px] font-mono font-semibold text-blue-600 dark:text-cyan-400">
                {isLive ? `Stage ${activeStage}/5` : "5 Verified Stages Ready"}
              </span>
            </div>
            <p className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white truncate max-w-[220px] xs:max-w-xs sm:max-w-sm md:max-w-md mt-0.5" title={fileName}>
              {fileName}
            </p>
          </div>
        </div>

        {/* Right Action: Simulation Replay Button + Progress Bar */}
        <div className="flex items-center gap-3 shrink-0 self-start sm:self-center">
          {!isUploading && (
            <button
              type="button"
              onClick={runSimulation}
              disabled={isSimulating}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[11px] font-semibold text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-500/20 hover:bg-indigo-100 dark:hover:bg-indigo-500/30 border border-indigo-200 dark:border-indigo-500/40 transition-all cursor-pointer disabled:opacity-50"
              title="Run interactive progression walkthrough"
            >
              {isSimulating ? (
                <>
                  <Loader2 className="w-3 h-3 animate-spin text-indigo-600 dark:text-indigo-400" />
                  <span>Simulating...</span>
                </>
              ) : (
                <>
                  <Play className="w-3 h-3 fill-indigo-600 dark:fill-indigo-400 text-indigo-600 dark:text-indigo-400" />
                  <span>Test Run</span>
                </>
              )}
            </button>
          )}

          <div className="flex items-center gap-2">
            <div className="w-20 sm:w-28 h-2 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden border border-slate-200 dark:border-white/5">
              <div
                className="h-full bg-gradient-to-r from-blue-600 via-indigo-500 to-cyan-500 transition-all duration-500 ease-out"
                style={{ width: `${progress}%` }}
              />
            </div>
            <span className="text-xs font-mono font-bold text-slate-700 dark:text-slate-300 w-9 text-right">
              {progress}%
            </span>
          </div>
        </div>
      </div>

      {/* DESKTOP VIEW: Horizontal 5-Stage Stepper (hidden on mobile) */}
      <div className="hidden md:grid grid-cols-5 gap-2 relative pt-1">
        {INGESTION_STAGES.map((stage) => {
          const Icon = stage.icon;
          const isDone = stage.id < activeStage || (!isLive && stage.id <= activeStage);
          const isCurrent = isLive && stage.id === activeStage;
          const isPending = isLive && stage.id > activeStage;

          return (
            <div
              key={stage.id}
              className={`relative flex flex-col items-center text-center p-3 rounded-xl border transition-all duration-300 ${
                isCurrent
                  ? "bg-indigo-50/90 dark:bg-indigo-500/15 border-indigo-400 dark:border-indigo-500/50 shadow-md dark:shadow-[0_0_15px_rgba(99,102,241,0.25)] scale-[1.02]"
                  : isDone
                  ? "bg-emerald-50/70 dark:bg-emerald-500/10 border-emerald-300 dark:border-emerald-500/30"
                  : "bg-slate-50/60 dark:bg-slate-900/40 border-slate-200/80 dark:border-slate-800/80 opacity-60"
              }`}
            >
              {/* Step indicator node */}
              <div
                className={`w-7 h-7 rounded-lg flex items-center justify-center mb-2 transition-colors ${
                  isDone
                    ? "bg-emerald-100 dark:bg-emerald-500/20 text-emerald-600 dark:text-emerald-400"
                    : isCurrent
                    ? "bg-indigo-100 dark:bg-indigo-500/30 text-indigo-700 dark:text-cyan-300 animate-pulse"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-400 dark:text-slate-500"
                }`}
              >
                {isDone ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                ) : isCurrent ? (
                  <Loader2 className="w-4 h-4 animate-spin text-indigo-600 dark:text-cyan-300" />
                ) : (
                  <Icon className="w-4 h-4" />
                )}
              </div>

              {/* Title */}
              <p
                className={`text-[11px] font-bold leading-tight mb-1 ${
                  isCurrent
                    ? "text-indigo-900 dark:text-white"
                    : isDone
                    ? "text-emerald-900 dark:text-emerald-300"
                    : "text-slate-600 dark:text-slate-400"
                }`}
              >
                {stage.label}
              </p>

              {/* Subtitle */}
              <p className="text-[10px] text-slate-500 dark:text-slate-400 leading-snug line-clamp-2">
                {stage.technicalDetail}
              </p>
            </div>
          );
        })}
      </div>

      {/* MOBILE VIEW: Vertical Compact Step List (fits < 768px screens without overflow) */}
      <div className="flex md:hidden flex-col gap-2 relative pt-1">
        {INGESTION_STAGES.map((stage) => {
          const Icon = stage.icon;
          const isDone = stage.id < activeStage || (!isLive && stage.id <= activeStage);
          const isCurrent = isLive && stage.id === activeStage;
          const isPending = isLive && stage.id > activeStage;

          return (
            <div
              key={stage.id}
              className={`flex items-start gap-2.5 p-2.5 rounded-xl border transition-all ${
                isCurrent
                  ? "bg-indigo-50/90 dark:bg-indigo-500/15 border-indigo-400 dark:border-indigo-500/40 shadow-xs"
                  : isDone
                  ? "bg-emerald-50/70 dark:bg-emerald-500/10 border-emerald-300/80 dark:border-emerald-500/25"
                  : "bg-slate-50/60 dark:bg-slate-900/30 border-slate-200/80 dark:border-slate-800/60 opacity-60"
              }`}
            >
              <div
                className={`w-6 h-6 rounded-md flex items-center justify-center shrink-0 mt-0.5 ${
                  isDone
                    ? "bg-emerald-100 dark:bg-emerald-500/20 text-emerald-600 dark:text-emerald-400"
                    : isCurrent
                    ? "bg-indigo-100 dark:bg-indigo-500/30 text-indigo-700 dark:text-cyan-300"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-400 dark:text-slate-500"
                }`}
              >
                {isDone ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
                ) : isCurrent ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-indigo-600 dark:text-cyan-300" />
                ) : (
                  <Icon className="w-3.5 h-3.5" />
                )}
              </div>

              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-1.5">
                  <p
                    className={`text-xs font-bold truncate ${
                      isCurrent
                        ? "text-indigo-900 dark:text-white"
                        : isDone
                        ? "text-emerald-900 dark:text-emerald-300"
                        : "text-slate-700 dark:text-slate-400"
                    }`}
                  >
                    {stage.label}
                  </p>
                  <span
                    className={`text-[9px] font-mono px-1.5 py-0.5 rounded font-semibold shrink-0 ${
                      isDone
                        ? "text-emerald-700 dark:text-emerald-400 bg-emerald-100 dark:bg-emerald-500/15"
                        : isCurrent
                        ? "text-indigo-700 dark:text-cyan-300 bg-indigo-100 dark:bg-cyan-500/20 animate-pulse"
                        : "text-slate-500 dark:text-slate-400 bg-slate-100 dark:bg-slate-800"
                    }`}
                  >
                    {isDone ? "Verified" : isCurrent ? "Processing..." : "Queued"}
                  </span>
                </div>
                <p className="text-[10px] text-slate-500 dark:text-slate-400 truncate mt-0.5">
                  {stage.technicalDetail}
                </p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Micro Telemetry Footer */}
      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-200/80 dark:border-slate-800/80 text-[10px] font-mono text-slate-500 dark:text-slate-400">
        <div className="flex items-center gap-1.5">
          <span className="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500 dark:bg-cyan-400 animate-ping" />
          <span>Vector Partition: pgvector_1536</span>
        </div>
        <div className="flex items-center gap-2">
          <span>Worker: Background Task</span>
        </div>
      </div>
    </div>
  );
}
