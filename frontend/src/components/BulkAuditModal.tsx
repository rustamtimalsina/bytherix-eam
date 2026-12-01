"use client";

import React, { useEffect, useState } from "react";
import {
  ShieldCheck,
  FileDown,
  RefreshCw,
  X,
  AlertTriangle,
  CheckCircle2,
  FileText,
  Lock,
} from "lucide-react";
import { api, BulkAuditResponse } from "@/lib/api";

interface BulkAuditModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export function BulkAuditModal({ isOpen, onClose }: BulkAuditModalProps) {
  const [report, setReport] = useState<BulkAuditResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isExportingPdf, setIsExportingPdf] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen) {
      runAudit();
    }
  }, [isOpen]);

  const runAudit = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const res = await api.runBulkAudit();
      setReport(res);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to run workspace bulk audit");
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    setIsExportingPdf(true);
    setError(null);
    try {
      const blob = await api.exportBulkAuditPdf();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "Bytherix_Workspace_Compliance_Audit.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to export compliance PDF");
    } finally {
      setIsExportingPdf(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-slate-900/50 dark:bg-black/75 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-4xl max-h-[92vh] flex flex-col rounded-2xl bg-white dark:bg-[#0c1222] border border-slate-200 dark:border-white/[0.08] shadow-2xl overflow-hidden text-slate-900 dark:text-white">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-black/40 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-500/15 border border-emerald-200 dark:border-emerald-500/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400 shrink-0">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-base sm:text-lg font-bold tracking-tight truncate">
                  Bulk Knowledge Base Compliance Audit
                </h2>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-cyan-50 dark:bg-cyan-500/15 text-cyan-700 dark:text-cyan-300 border border-cyan-200 dark:border-cyan-500/30">
                  SOC-2 / ISO 27001
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 truncate">
                Workspace-wide RAG Triad Grounding &amp; DLP PII Inspection Sweep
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
        <div className="p-5 sm:p-6 overflow-y-auto space-y-5 flex-1">
          {error && (
            <div className="p-3.5 rounded-xl bg-rose-50 dark:bg-rose-950/30 border border-rose-200 dark:border-rose-500/30 text-xs font-medium text-rose-700 dark:text-rose-300 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              {error}
            </div>
          )}

          {isLoading ? (
            <div className="py-14 flex flex-col items-center justify-center gap-3 text-center">
              <RefreshCw className="w-7 h-7 text-cyan-500 animate-spin" />
              <div className="text-sm font-semibold">Running workspace-wide RAG &amp; DLP compliance sweep...</div>
              <p className="text-xs text-slate-500 dark:text-slate-400 max-w-md">
                Benchmarking all indexed documents across 5 RAG Triad probes and scanning chunks against active DLP policies.
              </p>
            </div>
          ) : report ? (
            <>
              {/* Summary Metrics */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200 dark:border-white/[0.08]">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">Documents Audited</div>
                  <div className="text-xl font-bold mt-1 font-mono">{report.total_documents}</div>
                  <div className="text-[10.5px] text-slate-500 mt-0.5">{report.total_chunks_scanned} chunks scanned</div>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200 dark:border-white/[0.08]">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">Avg RAG Score</div>
                  <div className="text-xl font-bold mt-1 font-mono text-cyan-600 dark:text-cyan-400">
                    {(report.average_composite_score * 100).toFixed(1)}%
                  </div>
                  <div className="text-[10.5px] text-slate-500 mt-0.5">
                    Groundedness {(report.average_groundedness * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200 dark:border-white/[0.08]">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">Compliance Grade</div>
                  <div className="text-sm font-bold mt-1.5 text-emerald-600 dark:text-emerald-400">
                    {report.overall_grade}
                  </div>
                  <div className="text-[10.5px] text-slate-500 mt-0.5">Workspace-wide</div>
                </div>
                <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-white/[0.03] border border-slate-200 dark:border-white/[0.08]">
                  <div className="text-[11px] font-semibold text-slate-500 dark:text-slate-400">DLP Findings</div>
                  <div
                    className={`text-xl font-bold mt-1 font-mono ${
                      report.total_dlp_findings > 0
                        ? "text-amber-600 dark:text-amber-400"
                        : "text-emerald-600 dark:text-emerald-400"
                    }`}
                  >
                    {report.total_dlp_findings}
                  </div>
                  <div className="text-[10.5px] text-slate-500 mt-0.5">
                    {report.total_dlp_findings > 0 ? "Sensitive entities flagged" : "Clean corpus"}
                  </div>
                </div>
              </div>

              {/* Attestation Banner */}
              <div className="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/25 flex items-start gap-2.5 text-xs text-emerald-900 dark:text-emerald-200">
                <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0 mt-0.5" />
                <span className="leading-relaxed">{report.compliance_attestation}</span>
              </div>

              {/* Per-Document Matrix */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600 dark:text-slate-300">
                  Document Audit Breakdown ({report.documents.length})
                </h3>
                <div className="divide-y divide-slate-200 dark:divide-white/[0.06] rounded-xl border border-slate-200 dark:border-white/[0.08] overflow-hidden">
                  {report.documents.map((doc) => (
                    <div
                      key={doc.document_id}
                      className="p-3.5 bg-white dark:bg-white/[0.02] flex flex-col sm:flex-row sm:items-center justify-between gap-2.5"
                    >
                      <div className="flex items-start gap-2.5 min-w-0">
                        <FileText className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                        <div className="min-w-0">
                          <div className="text-xs font-bold text-slate-900 dark:text-white truncate">
                            {doc.document_title}
                          </div>
                          <div className="text-[11px] font-mono text-slate-500 dark:text-slate-400">
                            {doc.chunks_scanned} chunks &bull; Grounded {(doc.average_groundedness * 100).toFixed(1)}%
                          </div>
                        </div>
                      </div>

                      <div className="flex flex-wrap items-center gap-2 shrink-0">
                        <span className="px-2 py-0.5 rounded-md bg-cyan-50 dark:bg-cyan-500/15 text-cyan-700 dark:text-cyan-300 text-[11px] font-mono font-bold">
                          {(doc.composite_score * 100).toFixed(1)}%
                        </span>
                        <span className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-white/[0.06] text-slate-700 dark:text-slate-200 text-[11px] font-semibold">
                          {doc.grade}
                        </span>
                        {doc.dlp_findings_count > 0 ? (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-amber-50 dark:bg-amber-500/15 border border-amber-200 dark:border-amber-500/30 text-amber-700 dark:text-amber-300 text-[11px] font-mono font-bold">
                            <Lock className="w-3 h-3" />
                            {doc.dlp_findings_count} DLP
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded-md bg-emerald-50 dark:bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-[11px] font-mono font-bold">
                            DLP Clean
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : null}
        </div>

        {/* Footer */}
        <div className="px-6 py-3.5 border-t border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-black/40 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={runAudit}
            disabled={isLoading}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.06] dark:hover:bg-white/[0.12] text-xs font-semibold text-slate-700 dark:text-slate-200 transition-colors disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
            Re-run Sweep
          </button>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleDownloadPdf}
              disabled={isLoading || isExportingPdf || !report}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-semibold text-white shadow-sm transition-colors disabled:opacity-50"
            >
              <FileDown className="w-3.5 h-3.5" />
              {isExportingPdf ? "Generating PDF..." : "Export SOC-2 Compliance PDF"}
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
    </div>
  );
}
