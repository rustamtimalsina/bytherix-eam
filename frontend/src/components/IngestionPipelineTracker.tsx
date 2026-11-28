"use client";

import React, { useEffect, useState } from "react";
import {
  ShieldCheck,
  FileText,
  Layers,
  Cpu,
  Database,
  CheckCircle2,
  Loader2,
  Sparkles,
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
  const [activeStage, setActiveStage] = useState(1);
  const [progress, setProgress] = useState(10);

  useEffect(() => {
    if (!isUploading) {
      setActiveStage(1);
      setProgress(10);
      return;
    }

    // Realistic progressive pipeline progression across 5 stages
    const intervals: NodeJS.Timeout[] = [];

    // Stage 1 -> 2
    intervals.push(
      setTimeout(() => {
        setActiveStage(2);
        setProgress(30);
      }, 700)
    );

    // Stage 2 -> 3
    intervals.push(
      setTimeout(() => {
        setActiveStage(3);
        setProgress(55);
      }, 1600)
    );

    // Stage 3 -> 4
    intervals.push(
      setTimeout(() => {
        setActiveStage(4);
        setProgress(80);
      }, 2600)
    );

    // Stage 4 -> 5
    intervals.push(
      setTimeout(() => {
        setActiveStage(5);
        setProgress(96);
      }, 3700)
    );

    // Complete
    intervals.push(
      setTimeout(() => {
        setProgress(100);
        if (onSimulationComplete) onSimulationComplete();
      }, 4800)
    );

    return () => {
      intervals.forEach((t) => clearTimeout(t));
    };
  }, [isUploading, onSimulationComplete]);

  return (
    <div
      className={`w-full rounded-2xl bg-slate-900/90 dark:bg-slate-950/90 border border-indigo-500/30 p-4 sm:p-5 shadow-2xl backdrop-blur-md space-y-4 select-none ${className}`}
    >
      {/* Top Header: File info & live telemetry */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-800 dark:border-white/10">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-8 h-8 rounded-lg bg-indigo-500/20 border border-indigo-500/30 flex items-center justify-center shrink-0">
            <Sparkles className="w-4 h-4 text-indigo-400 animate-spin" style={{ animationDuration: "6s" }} />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="text-[10px] font-mono uppercase tracking-wider px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Live Ingestion Pipeline
              </span>
              <span className="text-[11px] font-mono text-cyan-400">
                Stage {activeStage}/5
              </span>
            </div>
            <p className="text-xs sm:text-sm font-bold text-white truncate max-w-[240px] sm:max-w-md mt-0.5">
              {fileName}
            </p>
          </div>
        </div>

        {/* Global Progress Bar Metric */}
        <div className="flex items-center gap-3 shrink-0 self-end sm:self-center">
          <div className="w-24 sm:w-36 h-2 rounded-full bg-slate-800 overflow-hidden border border-white/5">
            <div
              className="h-full bg-gradient-to-r from-blue-500 via-indigo-500 to-cyan-400 transition-all duration-500 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <span className="text-xs font-mono font-bold text-slate-300 w-10 text-right">
            {progress}%
          </span>
        </div>
      </div>

      {/* DESKTOP VIEW: Horizontal 5-Stage Stepper (hidden on mobile) */}
      <div className="hidden md:grid grid-cols-5 gap-2 relative pt-2">
        {INGESTION_STAGES.map((stage) => {
          const Icon = stage.icon;
          const isDone = stage.id < activeStage;
          const isCurrent = stage.id === activeStage;
          const isPending = stage.id > activeStage;

          return (
            <div
              key={stage.id}
              className={`relative flex flex-col items-center text-center p-2.5 rounded-xl border transition-all duration-300 ${
                isCurrent
                  ? "bg-indigo-500/15 border-indigo-500/50 shadow-[0_0_15px_rgba(99,102,241,0.25)] scale-[1.02]"
                  : isDone
                  ? "bg-emerald-500/10 border-emerald-500/30"
                  : "bg-slate-900/40 border-slate-800/80 opacity-50"
              }`}
            >
              {/* Step indicator node */}
              <div
                className={`w-7 h-7 rounded-lg flex items-center justify-center mb-2 transition-colors ${
                  isDone
                    ? "bg-emerald-500/20 text-emerald-400"
                    : isCurrent
                    ? "bg-indigo-500/30 text-cyan-300 animate-pulse"
                    : "bg-slate-800 text-slate-500"
                }`}
              >
                {isDone ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                ) : isCurrent ? (
                  <Loader2 className="w-4 h-4 animate-spin text-cyan-300" />
                ) : (
                  <Icon className="w-4 h-4" />
                )}
              </div>

              {/* Title */}
              <p
                className={`text-[11px] font-bold leading-tight mb-1 ${
                  isCurrent
                    ? "text-white"
                    : isDone
                    ? "text-emerald-300"
                    : "text-slate-400"
                }`}
              >
                {stage.label}
              </p>

              {/* Subtitle */}
              <p className="text-[10px] text-slate-400 dark:text-slate-500 leading-snug line-clamp-2">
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
          const isDone = stage.id < activeStage;
          const isCurrent = stage.id === activeStage;
          const isPending = stage.id > activeStage;

          return (
            <div
              key={stage.id}
              className={`flex items-start gap-2.5 p-2 rounded-lg border transition-all ${
                isCurrent
                  ? "bg-indigo-500/15 border-indigo-500/40"
                  : isDone
                  ? "bg-emerald-500/10 border-emerald-500/25"
                  : "bg-slate-900/30 border-slate-800/60 opacity-60"
              }`}
            >
              <div
                className={`w-6 h-6 rounded-md flex items-center justify-center shrink-0 mt-0.5 ${
                  isDone
                    ? "bg-emerald-500/20 text-emerald-400"
                    : isCurrent
                    ? "bg-indigo-500/30 text-cyan-300"
                    : "bg-slate-800 text-slate-500"
                }`}
              >
                {isDone ? (
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                ) : isCurrent ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin text-cyan-300" />
                ) : (
                  <Icon className="w-3.5 h-3.5" />
                )}
              </div>

              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-1">
                  <p
                    className={`text-xs font-bold truncate ${
                      isCurrent
                        ? "text-white"
                        : isDone
                        ? "text-emerald-300"
                        : "text-slate-400"
                    }`}
                  >
                    {stage.label}
                  </p>
                  <span
                    className={`text-[9px] font-mono px-1 py-0.2 rounded shrink-0 ${
                      isDone
                        ? "text-emerald-400 bg-emerald-500/10"
                        : isCurrent
                        ? "text-cyan-300 bg-cyan-500/15 animate-pulse"
                        : "text-slate-500"
                    }`}
                  >
                    {isDone ? "Done" : isCurrent ? "Ingesting..." : "Queued"}
                  </span>
                </div>
                <p className="text-[10px] text-slate-400 dark:text-slate-500 truncate mt-0.5">
                  {stage.technicalDetail}
                </p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Micro Telemetry Footer */}
      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800/80 text-[10px] font-mono text-slate-400">
        <div className="flex items-center gap-2">
          <span className="inline-block w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
          <span>Vector Partition: pgvector_1536</span>
        </div>
        <div className="flex items-center gap-2">
          <span>Worker: Background Ingestion Task</span>
        </div>
      </div>
    </div>
  );
}
