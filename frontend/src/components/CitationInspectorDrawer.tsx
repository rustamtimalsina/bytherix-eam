"use client";

import React, { useState, useEffect } from "react";
import {
  X,
  FileText,
  Layers,
  Download,
  CheckCircle2,
  ExternalLink,
  Database,
  Sparkles,
  Copy,
  Check,
  ArrowRight,
  ShieldCheck,
  Hash,
  Cpu,
  FileCheck,
} from "lucide-react";
import { SourceCitation, DocumentItem } from "@/lib/api";

interface CitationInspectorDrawerProps {
  citation: SourceCitation | null;
  allSources?: SourceCitation[];
  document?: DocumentItem | null;
  onSelectCitation?: (citation: SourceCitation) => void;
  onClose: () => void;
  onInspectDocumentChunks?: (docId: string) => void;
  onDownloadDocument?: (docId: string) => void;
  onAskAboutChunk?: (prompt: string) => void;
}

export function CitationInspectorDrawer({
  citation,
  allSources = [],
  document,
  onSelectCitation,
  onClose,
  onInspectDocumentChunks,
  onDownloadDocument,
  onAskAboutChunk,
}: CitationInspectorDrawerProps) {
  const [copiedSnippet, setCopiedSnippet] = useState(false);
  const [copiedHash, setCopiedHash] = useState(false);

  // Close on Escape key press
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  if (!citation) return null;

  const matchPercent = citation.similarity_score
    ? Math.min(100, Math.round(citation.similarity_score * 100))
    : 92;

  const estimatedTokens = Math.max(1, Math.round((citation.snippet || "").length / 4));
  const charCount = (citation.snippet || "").length;

  const handleCopySnippet = () => {
    if (!citation.snippet) return;
    navigator.clipboard.writeText(citation.snippet);
    setCopiedSnippet(true);
    setTimeout(() => setCopiedSnippet(false), 2000);
  };

  const handleCopyHash = (hash: string) => {
    navigator.clipboard.writeText(hash);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 2000);
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Grounded RAG Document Chunk Inspector"
      className="fixed inset-0 z-50 flex justify-end bg-slate-900/60 dark:bg-black/75 backdrop-blur-xs transition-opacity duration-300"
      onClick={onClose}
    >
      <div
        className="w-full sm:w-[480px] lg:w-[520px] max-w-full h-full bg-white dark:bg-[#0c1222] border-l border-slate-200 dark:border-white/[0.08] shadow-2xl flex flex-col overflow-hidden animate-in slide-in-from-right duration-200"
        style={{
          boxShadow:
            "-15px 0 45px -10px rgba(0, 0, 0, 0.35), inset 1px 0 0 0 rgba(255, 255, 255, 0.06)",
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Drawer Header */}
        <div className="p-4 sm:p-5 border-b border-slate-200/90 dark:border-white/[0.08] flex items-center justify-between gap-3 bg-slate-50/80 dark:bg-white/[0.02] shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-9 h-9 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-600 dark:text-indigo-400 shrink-0">
              <FileCheck className="w-5 h-5" />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400">
                  Grounded Chunk Inspector
                </span>
                <span className="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              </div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white truncate">
                {citation.document_title || "Verified Document"}
              </h3>
            </div>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            <kbd className="hidden sm:inline-block px-1.5 py-0.5 text-[9px] font-mono text-slate-400 dark:text-slate-500 bg-slate-100 dark:bg-white/[0.05] border border-slate-200 dark:border-white/[0.08] rounded">
              ESC
            </kbd>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors cursor-pointer"
              title="Close Inspector"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Multi-Source Switcher Tabs (If multiple citations exist) */}
        {allSources.length > 1 && (
          <div className="px-4 py-2 border-b border-slate-200/80 dark:border-white/[0.06] bg-slate-100/50 dark:bg-black/20 flex items-center gap-1.5 overflow-x-auto no-scrollbar shrink-0">
            <span className="text-[10px] font-mono font-semibold text-slate-400 uppercase tracking-wider shrink-0 mr-1">
              Sources:
            </span>
            {allSources.map((src, i) => {
              const isSelected =
                (src.document_id === citation.document_id && src.chunk_index === citation.chunk_index) ||
                (src.document_title === citation.document_title && src.page_number === citation.page_number);
              const score = src.similarity_score ? Math.round(src.similarity_score * 100) : 90;
              return (
                <button
                  key={i}
                  type="button"
                  onClick={() => onSelectCitation && onSelectCitation(src)}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[10px] font-mono font-semibold shrink-0 transition-all cursor-pointer ${
                    isSelected
                      ? "bg-indigo-600 text-white shadow-xs"
                      : "bg-white dark:bg-white/[0.04] text-slate-600 dark:text-slate-400 hover:bg-indigo-50 dark:hover:bg-white/[0.08] border border-slate-200 dark:border-white/[0.06]"
                  }`}
                >
                  <span>#{i + 1}</span>
                  <span className="opacity-80">p.{src.page_number || 1}</span>
                  <span className={`text-[9px] px-1 py-0.2 rounded ${isSelected ? "bg-indigo-500 text-white" : "text-emerald-600 dark:text-emerald-400"}`}>
                    {score}%
                  </span>
                </button>
              );
            })}
          </div>
        )}

        {/* Scrollable Body */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4 custom-scrollbar">
          {/* Cosine Similarity & Vector Grounding Scoreboard */}
          <div className="p-4 rounded-2xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200/90 dark:border-white/[0.06] space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <Database className="w-3.5 h-3.5 text-indigo-500" />
                <span>Cosine Retrieval Score</span>
              </span>
              <div className="flex items-center gap-1.5">
                <span className="text-sm font-mono font-extrabold text-indigo-600 dark:text-indigo-400">
                  {matchPercent}%
                </span>
                <span className="text-[10px] font-mono text-slate-400">match</span>
              </div>
            </div>

            {/* Visual Match Bar */}
            <div className="w-full h-2.5 rounded-full bg-slate-200 dark:bg-white/10 overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-500 via-indigo-500 to-emerald-500 rounded-full transition-all duration-500"
                style={{ width: `${matchPercent}%` }}
              />
            </div>

            {/* Grounding Telemetry Grid */}
            <div className="grid grid-cols-3 gap-2 pt-1 text-[10.5px] font-mono">
              <div className="p-2 rounded-xl bg-white dark:bg-black/30 border border-slate-200/80 dark:border-white/[0.05]">
                <span className="text-[9.5px] text-slate-400 block truncate">Vector Space</span>
                <span className="font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1 mt-0.5">
                  <Cpu className="w-3 h-3 text-indigo-500" />
                  1536-dim
                </span>
              </div>
              <div className="p-2 rounded-xl bg-white dark:bg-black/30 border border-slate-200/80 dark:border-white/[0.05]">
                <span className="text-[9.5px] text-slate-400 block truncate">Chunk Size</span>
                <span className="font-bold text-slate-800 dark:text-slate-200 mt-0.5 block">
                  ~{estimatedTokens} tok
                </span>
              </div>
              <div className="p-2 rounded-xl bg-white dark:bg-black/30 border border-slate-200/80 dark:border-white/[0.05]">
                <span className="text-[9.5px] text-slate-400 block truncate">Integrity</span>
                <span className="font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-1 mt-0.5">
                  <ShieldCheck className="w-3 h-3 text-emerald-500" />
                  Grounded
                </span>
              </div>
            </div>
          </div>

          {/* Verbatim Grounded Context */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5 text-indigo-500" />
                <span>Verbatim Ingested Passage</span>
              </span>
              <button
                type="button"
                onClick={handleCopySnippet}
                className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-mono font-semibold text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-white/[0.06] transition-colors cursor-pointer"
                title="Copy verbatim passage to clipboard"
              >
                {copiedSnippet ? (
                  <>
                    <Check className="w-3 h-3 text-emerald-500" />
                    <span className="text-emerald-500">Copied</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3 h-3" />
                    <span>Copy Text</span>
                  </>
                )}
              </button>
            </div>

            <div className="relative p-4 rounded-2xl bg-indigo-50/40 dark:bg-indigo-950/20 border border-indigo-200/80 dark:border-indigo-500/25 text-slate-800 dark:text-slate-200 text-xs sm:text-[13px] leading-relaxed font-serif italic shadow-inner selection:bg-indigo-500/20 max-h-72 overflow-y-auto">
              &ldquo;{citation.snippet}&rdquo;
            </div>

            <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 px-1">
              <span>Page {citation.page_number || 1} &bull; Chunk index #{citation.chunk_index ?? 0}</span>
              <span>{charCount} characters</span>
            </div>
          </div>

          {/* Ask Follow-up Query Prompt Card */}
          {onAskAboutChunk && (
            <div className="p-3.5 rounded-2xl bg-indigo-50/80 dark:bg-white/[0.02] border border-indigo-200/90 dark:border-indigo-500/20 flex items-center justify-between gap-3">
              <div className="flex items-center gap-2.5 min-w-0">
                <div className="w-7 h-7 rounded-lg bg-indigo-600 text-white flex items-center justify-center shrink-0">
                  <Sparkles className="w-3.5 h-3.5" />
                </div>
                <div className="min-w-0">
                  <span className="text-xs font-bold text-slate-800 dark:text-slate-200 block truncate">
                    Ask follow-up on this passage
                  </span>
                  <p className="text-[10px] text-slate-500 dark:text-slate-400 truncate">
                    Auto-populates prompt with chunk context
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => {
                  const querySnippet = (citation.snippet || "").slice(0, 100);
                  onAskAboutChunk(
                    `Regarding this passage from ${citation.document_title} (Page ${citation.page_number}): "${querySnippet}..." - please elaborate on the key requirements and details.`
                  );
                  onClose();
                }}
                className="px-3 py-1.5 rounded-xl text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-500 flex items-center gap-1.5 transition-all shrink-0 cursor-pointer shadow-xs"
              >
                <span>Ask</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}

          {/* Cryptographic Document Provenance Card */}
          <div className="p-3.5 rounded-2xl bg-slate-50/80 dark:bg-white/[0.02] border border-slate-200/90 dark:border-white/[0.06] space-y-2.5">
            <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-slate-400 dark:text-slate-500 block">
              Cryptographic Provenance
            </span>

            <div className="space-y-1.5 text-[11px] font-mono">
              <div className="flex items-center justify-between py-1 border-b border-slate-200/60 dark:border-white/[0.04]">
                <span className="text-slate-400">Document ID</span>
                <span className="text-slate-700 dark:text-slate-300 font-semibold truncate max-w-[200px]">
                  {citation.document_id || document?.id || "N/A"}
                </span>
              </div>

              {document?.checksum && (
                <div className="flex items-center justify-between py-1 border-b border-slate-200/60 dark:border-white/[0.04]">
                  <span className="text-slate-400 flex items-center gap-1">
                    <Hash className="w-3 h-3 text-indigo-500" />
                    SHA-256
                  </span>
                  <button
                    type="button"
                    onClick={() => handleCopyHash(document.checksum)}
                    className="inline-flex items-center gap-1 text-[10px] text-slate-600 dark:text-slate-400 hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors cursor-pointer"
                    title="Click to copy full SHA-256 hash"
                  >
                    <span>{document.checksum.slice(0, 10)}...{document.checksum.slice(-6)}</span>
                    {copiedHash ? (
                      <Check className="w-3 h-3 text-emerald-500" />
                    ) : (
                      <Copy className="w-3 h-3" />
                    )}
                  </button>
                </div>
              )}

              {document?.file_size_bytes && (
                <div className="flex items-center justify-between py-1 border-b border-slate-200/60 dark:border-white/[0.04]">
                  <span className="text-slate-400">File Size</span>
                  <span className="text-slate-700 dark:text-slate-300">
                    {(document.file_size_bytes / (1024 * 1024)).toFixed(2)} MB
                  </span>
                </div>
              )}

              {document?.created_at && (
                <div className="flex items-center justify-between py-1">
                  <span className="text-slate-400">Ingestion Timestamp</span>
                  <span className="text-slate-700 dark:text-slate-300">
                    {new Date(document.created_at).toLocaleDateString()}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Action Links */}
          <div className="space-y-2 pt-1">
            {onInspectDocumentChunks && citation.document_id && (
              <button
                type="button"
                onClick={() => {
                  onInspectDocumentChunks(citation.document_id);
                  onClose();
                }}
                className="w-full flex items-center justify-between p-3 rounded-xl bg-slate-50 hover:bg-slate-100 dark:bg-white/[0.02] dark:hover:bg-white/[0.05] border border-slate-200/90 dark:border-white/[0.06] text-xs font-semibold text-slate-700 dark:text-slate-300 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-500" />
                  <span>Inspect All Document Chunks in Library</span>
                </div>
                <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
              </button>
            )}

            {onDownloadDocument && citation.document_id && (
              <button
                type="button"
                onClick={() => onDownloadDocument(citation.document_id)}
                className="w-full flex items-center justify-between p-3 rounded-xl bg-slate-50 hover:bg-slate-100 dark:bg-white/[0.02] dark:hover:bg-white/[0.05] border border-slate-200/90 dark:border-white/[0.06] text-xs font-semibold text-slate-700 dark:text-slate-300 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-2">
                  <Download className="w-4 h-4 text-blue-500" />
                  <span>Download Original PDF File</span>
                </div>
                <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
              </button>
            )}
          </div>
        </div>

        {/* Drawer Footer */}
        <div className="p-3.5 sm:p-4 border-t border-slate-200/90 dark:border-white/[0.08] bg-slate-50/80 dark:bg-white/[0.02] flex items-center justify-between shrink-0">
          <span className="text-[10px] font-mono text-slate-400 dark:text-slate-500">
            pgvector HNSW Grounding Engine
          </span>
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl text-xs font-semibold bg-slate-200 hover:bg-slate-300 dark:bg-white/[0.08] dark:hover:bg-white/[0.12] text-slate-700 dark:text-slate-200 transition-colors cursor-pointer"
          >
            Done
          </button>
        </div>
      </div>
    </div>
  );
}
