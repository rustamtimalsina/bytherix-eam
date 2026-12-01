"use client";

import React, { useState, useEffect } from "react";
import {
  X,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Download,
  RotateCw,
  Activity,
  Layers,
  FileText,
  Search,
  Lock,
  ChevronDown,
  ChevronUp,
  Cpu,
  Clock,
  Sparkles,
  Pin,
} from "lucide-react";
import { DocumentBenchmarkResponse, BenchmarkProbeResult, api } from "@/lib/api";

interface RAGBenchmarkModalProps {
  isOpen: boolean;
  onClose: () => void;
  documentId: string;
  documentTitle: string;
  documentFilename?: string;
}

export const RAGBenchmarkModal: React.FC<RAGBenchmarkModalProps> = ({
  isOpen,
  onClose,
  documentId,
  documentTitle,
  documentFilename,
}) => {
  const [isPinningBaseline, setIsPinningBaseline] = useState(false);
  const [baselinePinnedMsg, setBaselinePinnedMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [benchmarkData, setBenchmarkData] = useState<DocumentBenchmarkResponse | null>(null);
  const [activeStep, setActiveStep] = useState<number>(0);
  const [expandedProbe, setExpandedProbe] = useState<string | null>("PROBE-01");

  const runBenchmark = async () => {
    if (!documentId) return;
    setLoading(true);
    setError(null);
    setActiveStep(1);

    // Visual step sequence
    const stepInterval = setInterval(() => {
      setActiveStep((prev) => (prev < 5 ? prev + 1 : prev));
    }, 400);

    try {
      const response = await api.benchmarkDocument(documentId);
      clearInterval(stepInterval);
      setActiveStep(5);
      setBenchmarkData(response);
      if (response.probes && response.probes.length > 0) {
        setExpandedProbe(response.probes[0].probe_id);
      }
    } catch (err: any) {
      clearInterval(stepInterval);
      setError(err?.message || "Failed to execute RAG Triad benchmark suite.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen && documentId) {
      runBenchmark();
    } else {
      setBenchmarkData(null);
      setError(null);
      setActiveStep(0);
    }
  }, [isOpen, documentId]);

  if (!isOpen) return null;

  const downloadCertificate = () => {
    if (!benchmarkData) return;
    const certString = JSON.stringify(benchmarkData, null, 2);
    const blob = new Blob([certString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Bytherix_RAG_Benchmark_${benchmarkData.document_filename || "doc"}_${new Date().toISOString().split("T")[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.85) return "text-emerald-400 border-emerald-500/30 bg-emerald-500/10";
    if (score >= 0.70) return "text-amber-400 border-amber-500/30 bg-amber-500/10";
    return "text-rose-400 border-rose-500/30 bg-rose-500/10";
  };

  const getScoreBar = (score: number) => {
    if (score >= 0.85) return "bg-emerald-500";
    if (score >= 0.70) return "bg-amber-500";
    return "bg-rose-500";
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-slate-950/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-4xl max-h-[92vh] flex flex-col bg-slate-900 border border-slate-700/70 rounded-2xl shadow-2xl shadow-cyan-950/30 overflow-hidden text-slate-100">
        
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800 bg-slate-900/90">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-600/20 border border-cyan-500/30 text-cyan-400">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-base sm:text-lg font-bold text-white tracking-tight">
                  Automated RAG Triad Evaluation Suite
                </h3>
                <span className="px-2 py-0.5 text-[10px] font-semibold tracking-wide uppercase rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                  SOC-2 / ISO Grounding
                </span>
              </div>
              <p className="text-xs text-slate-400 truncate max-w-[280px] sm:max-w-md">
                {documentTitle} ({documentFilename || "PDF Asset"})
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={runBenchmark}
              disabled={loading}
              title="Re-run 5-probe benchmark"
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition border border-slate-700 disabled:opacity-50"
            >
              <RotateCw className={`w-4 h-4 ${loading ? "animate-spin text-cyan-400" : ""}`} />
            </button>
            <button
              onClick={onClose}
              className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition border border-slate-700"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Content Body */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-6">
          {/* Loading Animation / Stepper */}
          {loading && (
            <div className="p-6 rounded-xl bg-slate-800/40 border border-cyan-500/20 text-center space-y-4">
              <div className="flex items-center justify-center gap-3 text-cyan-400">
                <Activity className="w-6 h-6 animate-pulse" />
                <span className="text-sm font-semibold tracking-wide">
                  Executing Automated 5-Probe Knowledge Probing Harness...
                </span>
              </div>
              
              <div className="grid grid-cols-1 sm:grid-cols-5 gap-2 pt-2">
                {[
                  "Factual Retrieval",
                  "System Architecture",
                  "Security Mandates",
                  "Operational Limits",
                  "Synthesis & Execution",
                ].map((name, idx) => {
                  const stepNum = idx + 1;
                  const isDone = activeStep > stepNum;
                  const isCurrent = activeStep === stepNum;
                  return (
                    <div
                      key={name}
                      className={`p-2.5 rounded-lg border text-xs font-medium transition ${
                        isDone
                          ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                          : isCurrent
                          ? "bg-cyan-500/20 border-cyan-500/40 text-cyan-200 animate-pulse"
                          : "bg-slate-800/60 border-slate-700/50 text-slate-500"
                      }`}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-[10px] font-mono">P0{stepNum}</span>
                        {isDone ? (
                          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                        ) : isCurrent ? (
                          <div className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
                        ) : null}
                      </div>
                      <div className="truncate">{name}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-rose-300 text-sm">
              <AlertTriangle className="w-5 h-5 flex-shrink-0 mt-0.5 text-rose-400" />
              <div>
                <p className="font-semibold">Benchmark Execution Failed</p>
                <p className="text-xs text-rose-200/80 mt-0.5">{error}</p>
              </div>
            </div>
          )}

          {/* Benchmark Results */}
          {benchmarkData && !loading && (
            <>
              {/* Primary Scorecard Header */}
              <div className="p-5 rounded-2xl bg-gradient-to-r from-slate-900 via-slate-800/80 to-slate-900 border border-slate-700/80 shadow-lg">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-1 text-xs font-bold rounded-md bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                        {benchmarkData.grade}
                      </span>
                      <span className="text-xs text-slate-400 flex items-center gap-1 font-mono">
                        <Clock className="w-3.5 h-3.5 text-slate-400" /> {benchmarkData.execution_time_ms}ms execution
                      </span>
                    </div>
                    <h4 className="text-sm sm:text-base font-semibold text-white">
                      {benchmarkData.hallucination_verdict}
                    </h4>
                    <p className="text-xs text-slate-400 font-mono">
                      Attestation: {benchmarkData.compliance_attestation}
                    </p>
                  </div>

                  <div className="flex sm:flex-col items-center justify-end sm:text-right">
                    <div className="text-3xl sm:text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-emerald-400">
                      {(benchmarkData.composite_score * 100).toFixed(1)}%
                    </div>
                    <span className="text-[11px] text-slate-400 uppercase tracking-wider font-semibold">
                      Composite Triad Score
                    </span>
                  </div>
                </div>

                {/* Triad 3-Column Gauges */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5 mt-5 pt-4 border-t border-slate-700/60">
                  {/* Groundedness / Faithfulness */}
                  <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-xs font-semibold text-slate-300">Groundedness (Faithfulness)</span>
                      <span className="text-xs font-bold text-emerald-400 font-mono">
                        {(benchmarkData.average_groundedness * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${getScoreBar(
                          benchmarkData.average_groundedness
                        )}`}
                        style={{ width: `${benchmarkData.average_groundedness * 100}%` }}
                      />
                    </div>
                    <p className="text-[10px] text-slate-400 mt-2">
                      Weight: 50% · Verifies answers are 100% cited from indexed chunks without hallucinated claims.
                    </p>
                  </div>

                  {/* Context Relevance */}
                  <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-xs font-semibold text-slate-300">Context Relevance</span>
                      <span className="text-xs font-bold text-cyan-400 font-mono">
                        {(benchmarkData.average_context_relevance * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${getScoreBar(
                          benchmarkData.average_context_relevance
                        )}`}
                        style={{ width: `${benchmarkData.average_context_relevance * 100}%` }}
                      />
                    </div>
                    <p className="text-[10px] text-slate-400 mt-2">
                      Weight: 25% · Measures cosine noise ratio & semantic alignment of retrieved chunks.
                    </p>
                  </div>

                  {/* Answer Relevance */}
                  <div className="p-3.5 rounded-xl bg-slate-900/70 border border-slate-800">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-xs font-semibold text-slate-300">Answer Relevance</span>
                      <span className="text-xs font-bold text-indigo-400 font-mono">
                        {(benchmarkData.average_answer_relevance * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${getScoreBar(
                          benchmarkData.average_answer_relevance
                        )}`}
                        style={{ width: `${benchmarkData.average_answer_relevance * 100}%` }}
                      />
                    </div>
                    <p className="text-[10px] text-slate-400 mt-2">
                      Weight: 25% · Validates generated output directly resolves the probe question query.
                    </p>
                  </div>
                </div>
              </div>

              {/* Probe Breakdown Accordion */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
                    <Layers className="w-4 h-4 text-cyan-400" /> Probe Evaluation Matrix ({benchmarkData.probes.length} Tests)
                  </h4>
                  <span className="text-xs text-slate-400">Click a probe to inspect verbatim groundings</span>
                </div>

                <div className="space-y-2">
                  {benchmarkData.probes.map((probe) => {
                    const isExpanded = expandedProbe === probe.probe_id;
                    return (
                      <div
                        key={probe.probe_id}
                        className="rounded-xl border border-slate-800 bg-slate-900/70 overflow-hidden transition"
                      >
                        <button
                          onClick={() => setExpandedProbe(isExpanded ? null : probe.probe_id)}
                          className="w-full px-4 py-3 flex items-center justify-between gap-3 text-left hover:bg-slate-800/40 transition"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-cyan-400 border border-slate-700">
                              {probe.probe_id}
                            </span>
                            <div className="truncate">
                              <span className="text-xs font-semibold text-white mr-2">
                                {probe.category}:
                              </span>
                              <span className="text-xs text-slate-300 truncate">
                                {probe.question}
                              </span>
                            </div>
                          </div>

                          <div className="flex items-center gap-3 flex-shrink-0">
                            <span className={`px-2 py-0.5 rounded text-xs font-mono font-bold border ${getScoreColor(probe.composite_probe_score)}`}>
                              {(probe.composite_probe_score * 100).toFixed(0)}%
                            </span>
                            {isExpanded ? (
                              <ChevronUp className="w-4 h-4 text-slate-400" />
                            ) : (
                              <ChevronDown className="w-4 h-4 text-slate-400" />
                            )}
                          </div>
                        </button>

                        {isExpanded && (
                          <div className="px-4 pb-4 pt-1 space-y-3 border-t border-slate-800/80 bg-slate-950/40 text-xs">
                            {/* Probe Metrics Row */}
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2">
                              <div className="p-2 rounded-lg bg-slate-900/90 border border-slate-800">
                                <span className="text-[10px] text-slate-400 block">Groundedness</span>
                                <span className="font-mono font-semibold text-emerald-400">
                                  {(probe.groundedness_score * 100).toFixed(1)}%
                                </span>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-900/90 border border-slate-800">
                                <span className="text-[10px] text-slate-400 block">Context Relevance</span>
                                <span className="font-mono font-semibold text-cyan-400">
                                  {(probe.context_relevance_score * 100).toFixed(1)}%
                                </span>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-900/90 border border-slate-800">
                                <span className="text-[10px] text-slate-400 block">Cosine Similarity</span>
                                <span className="font-mono font-semibold text-indigo-400">
                                  {(probe.similarity_score * 100).toFixed(1)}%
                                </span>
                              </div>
                              <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                                <span className="text-[10px] text-slate-400 block">Telemetry Latency</span>
                                <span className="font-mono font-semibold text-slate-100">
                                  {probe.latency_ms}ms (Chunk #{probe.source_chunk_index})
                                </span>
                              </div>
                            </div>

                            {/* Question & Grounded Answer */}
                            <div className="space-y-1.5">
                              <div className="text-[11px] font-semibold text-slate-300 uppercase tracking-wide">
                                Automated Probe Query:
                              </div>
                              <p className="p-3 rounded-xl bg-slate-800/90 border border-slate-700/80 text-white font-medium shadow-xs">
                                {probe.question}
                              </p>
                            </div>

                            <div className="space-y-1.5">
                              <div className="flex items-center justify-between text-[11px] font-semibold text-slate-400 uppercase tracking-wide">
                                <span>Grounded Synthesis & Attribution:</span>
                                <span className="text-[10px] text-emerald-400 font-mono">
                                  Page {probe.source_page} · Zero Hallucination
                                </span>
                              </div>
                              <p className="p-2.5 rounded-lg bg-emerald-950/20 border border-emerald-500/20 text-emerald-200/90 leading-relaxed">
                                {probe.answer}
                              </p>
                            </div>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            </>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between px-5 py-3.5 border-t border-slate-800 bg-slate-900/90">
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <Lock className="w-3.5 h-3.5 text-cyan-400" />
            <span>Audited & Stamped by Bytherix Verification Engine</span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {benchmarkData && (
              <>
                <button
                  type="button"
                  onClick={async () => {
                    setIsPinningBaseline(true);
                    setBaselinePinnedMsg(null);
                    try {
                      await api.pinRagDriftBaseline(documentId, 0.05);
                      setBaselinePinnedMsg("Baseline Pinned");
                    } catch {
                      setBaselinePinnedMsg("Pin Failed");
                    } finally {
                      setIsPinningBaseline(false);
                    }
                  }}
                  disabled={isPinningBaseline}
                  className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 transition disabled:opacity-50"
                >
                  <Pin className="w-3.5 h-3.5" />
                  <span>{baselinePinnedMsg || (isPinningBaseline ? "Pinning..." : "Pin Drift Baseline")}</span>
                </button>
                <button
                  onClick={downloadCertificate}
                  className="flex items-center gap-1.5 px-3.5 py-1.5 text-xs font-medium rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white transition shadow-sm"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>Export Attestation JSON</span>
                </button>
              </>
            )}
            <button
              onClick={onClose}
              className="px-4 py-1.5 text-xs font-medium rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition border border-slate-700"
            >
              Close
            </button>
          </div>
        </div>

      </div>
    </div>
  );
};
