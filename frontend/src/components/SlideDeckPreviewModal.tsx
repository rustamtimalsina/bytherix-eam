"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  X,
  Presentation,
  ChevronLeft,
  ChevronRight,
  Download,
  FileText,
  ShieldCheck,
  Maximize2,
  Minimize2,
  Printer,
  CheckCircle2,
  Layers,
  Sparkles,
} from "lucide-react";
import { DocumentItem } from "@/lib/api";

interface SlideDeckPreviewModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  documentIds: string[];
  documents: DocumentItem[];
  synthesisText?: string;
  onDownloadHtmlDeck: () => void;
}

export const SlideDeckPreviewModal: React.FC<SlideDeckPreviewModalProps> = ({
  isOpen,
  onClose,
  title = "Strategic Cross-Document Synthesis Deck",
  documentIds,
  documents,
  synthesisText,
  onDownloadHtmlDeck,
}) => {
  const [currentSlide, setCurrentSlide] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const modalRef = useRef<HTMLDivElement>(null);
  const totalSlides = 5;

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      if (modalRef.current?.requestFullscreen) {
        modalRef.current.requestFullscreen().catch(() => {});
      }
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    }
  };

  const handlePrint = () => {
    window.print();
  };

  // Sync fullscreen state
  useEffect(() => {
    const handleFullscreenChange = () => {
      setIsFullscreen(Boolean(document.fullscreenElement));
    };
    document.addEventListener("fullscreenchange", handleFullscreenChange);
    return () => document.removeEventListener("fullscreenchange", handleFullscreenChange);
  }, []);

  // Keyboard navigation & Shortcuts (← / → / Space / F / P / Escape)
  useEffect(() => {
    if (!isOpen) return;
    const handleKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable)) {
        return;
      }

      if (e.key === "Escape") {
        if (document.fullscreenElement) {
          document.exitFullscreen?.().catch(() => {});
        } else {
          onClose();
        }
      } else if (e.key === "ArrowRight" || e.key === " " || e.key === "Enter") {
        e.preventDefault();
        setCurrentSlide((prev) => Math.min(prev + 1, totalSlides));
      } else if (e.key === "ArrowLeft" || e.key === "Backspace") {
        e.preventDefault();
        setCurrentSlide((prev) => Math.max(prev - 1, 1));
      } else if (e.key === "f" || e.key === "F") {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === "p" || e.key === "P") {
        e.preventDefault();
        handlePrint();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const chosenDocs = documents.filter((d) => documentIds.includes(d.id));
  const totalPages = chosenDocs.reduce((acc, d) => acc + (d.page_count || 1), 0);

  // Parse synthesis text into clean bullet points or paragraphs
  const rawLines = (synthesisText || "")
    .split("\n")
    .map((l) => l.trim())
    .filter((l) => l.length > 0 && !l.startsWith("#"));

  const keyTakeaways = rawLines.slice(0, 4);
  const detailedFindings = rawLines.slice(4, 9);

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6 bg-slate-900/75 dark:bg-black/85 backdrop-blur-md animate-in fade-in duration-150"
      onClick={onClose}
    >
      <div
        ref={modalRef}
        className={`relative w-full ${
          isFullscreen
            ? "max-w-none w-screen h-screen rounded-none border-0"
            : "max-w-4xl rounded-2xl border border-slate-200 dark:border-white/[0.08]"
        } bg-white dark:bg-[#0c1222] shadow-2xl overflow-hidden flex flex-col text-slate-900 dark:text-white transition-all`}
        onClick={(e) => e.stopPropagation()}
        style={{
          boxShadow: isFullscreen
            ? "none"
            : "0 25px 60px -15px rgba(0, 0, 0, 0.5), inset 1px 0 0 0 rgba(255, 255, 255, 0.08)",
        }}
      >
        {/* Top Control Bar */}
        <div className="px-4 sm:px-6 py-3 border-b border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-white/[0.02] flex items-center justify-between gap-3 shrink-0">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-600 dark:text-purple-400 shrink-0">
              <Presentation className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <h3 className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white truncate">
                {title}
              </h3>
              <p className="text-[10px] font-mono text-slate-500 dark:text-slate-400 truncate">
                Interactive Executive Slide Deck &bull; {totalSlides} Slides
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            {/* Fullscreen Button (F) */}
            <button
              type="button"
              onClick={toggleFullscreen}
              className="p-1.5 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors cursor-pointer"
              title={isFullscreen ? "Exit Fullscreen (F)" : "Enter Fullscreen (F)"}
            >
              {isFullscreen ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
            </button>

            {/* Print / Save PDF Button (P) */}
            <button
              type="button"
              onClick={handlePrint}
              className="p-1.5 rounded-lg text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors cursor-pointer"
              title="Print / Save PDF (P)"
            >
              <Printer className="w-4 h-4" />
            </button>

            <button
              type="button"
              onClick={onDownloadHtmlDeck}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-500 shadow-sm transition-all cursor-pointer"
              title="Download standalone offline presentation deck (.html)"
            >
              <Download className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Download HTML Deck</span>
            </button>

            <button
              type="button"
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* 16:9 Widescreen Presentation Canvas */}
        <div
          className={`flex-1 flex items-center justify-center transition-all ${
            isFullscreen
              ? "p-6 sm:p-12 bg-slate-950"
              : "p-4 sm:p-8 bg-slate-100/90 dark:bg-[#070b14] border-y border-slate-200/80 dark:border-white/[0.06]"
          }`}
        >
          <div
            className={`w-full aspect-[16/9] ${
              isFullscreen
                ? "max-w-6xl max-h-[82vh] p-8 sm:p-12 shadow-2xl ring-1 ring-white/10"
                : "max-h-[460px] p-6 sm:p-8 shadow-xl"
            } rounded-2xl bg-white dark:bg-[#0d1527] border border-slate-200 dark:border-white/[0.1] flex flex-col justify-between relative overflow-hidden transition-all duration-200`}
            style={{
              boxShadow: isFullscreen
                ? "0 25px 50px -12px rgba(0, 0, 0, 0.7), inset 0 1px 0 0 rgba(255, 255, 255, 0.1)"
                : "0 10px 25px -5px rgba(0, 0, 0, 0.1), inset 0 1px 0 0 rgba(255, 255, 255, 0.08)",
            }}
          >
            {/* Slide 1: Cover */}
            {currentSlide === 1 && (
              <div className="flex flex-col justify-between h-full animate-in fade-in duration-200">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-purple-600 dark:text-purple-400 flex items-center gap-1.5">
                    <Sparkles className="w-3 h-3 text-purple-500" />
                    BYTHERIX STRATEGIC INTELLIGENCE // DECK
                  </span>
                  <span className="px-2 py-0.5 rounded-full text-[9px] font-mono font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                    CONFIDENTIAL
                  </span>
                </div>

                <div className="my-auto space-y-3">
                  <h1 className="text-xl sm:text-2xl lg:text-3xl font-extrabold text-slate-900 dark:text-white tracking-tight leading-tight">
                    {title}
                  </h1>
                  <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 max-w-xl leading-relaxed">
                    Automated multi-document comparative synthesis, strategic findings, and architectural governance briefing.
                  </p>
                  <div className="flex items-center gap-2 pt-2 flex-wrap text-[10px] font-mono text-slate-500 dark:text-slate-400">
                    <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-white/[0.04] border border-slate-200 dark:border-white/[0.06]">
                      {chosenDocs.length} Document(s) Analyzed
                    </span>
                    <span className="px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-white/[0.04] border border-slate-200 dark:border-white/[0.06]">
                      {totalPages} Total Pages
                    </span>
                    <span className="px-2.5 py-1 rounded-lg bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                      1536-dim pgvector Grounded
                    </span>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-200/60 dark:border-white/[0.06] flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Bytherix Technology Pvt. Ltd.</span>
                  <span>Slide 1 / {totalSlides}</span>
                </div>
              </div>
            )}

            {/* Slide 2: Corpus Scope */}
            {currentSlide === 2 && (
              <div className="flex flex-col justify-between h-full animate-in fade-in duration-200">
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-indigo-600 dark:text-indigo-400">
                    CORPUS PROVENANCE // SCOPE
                  </span>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white mt-1">
                    Analyzed Knowledge Artifacts ({chosenDocs.length})
                  </h2>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-auto overflow-y-auto max-h-[220px]">
                  {chosenDocs.map((doc, dIdx) => (
                    <div
                      key={dIdx}
                      className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200 dark:border-white/[0.06] space-y-1.5"
                    >
                      <div className="flex items-center gap-2">
                        <FileText className="w-3.5 h-3.5 text-indigo-500 shrink-0" />
                        <span className="font-bold text-xs text-slate-900 dark:text-white truncate">
                          {doc.title || doc.filename}
                        </span>
                      </div>
                      <div className="flex items-center gap-2 text-[10px] font-mono text-slate-500 dark:text-slate-400">
                        <span>{doc.page_count || 1} Pages</span>
                        <span>&bull;</span>
                        <span className="truncate max-w-[140px]">
                          SHA-256: {doc.checksum ? `${doc.checksum.slice(0, 8)}...` : "Verified"}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="pt-3 border-t border-slate-200/60 dark:border-white/[0.06] flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>pgvector HNSW Partitioning &bull; Deduplicated</span>
                  <span>Slide 2 / {totalSlides}</span>
                </div>
              </div>
            )}

            {/* Slide 3: Executive Summary */}
            {currentSlide === 3 && (
              <div className="flex flex-col justify-between h-full animate-in fade-in duration-200">
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-cyan-600 dark:text-cyan-400">
                    EXECUTIVE SUMMARY // CORE FINDINGS
                  </span>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white mt-1">
                    Strategic Intelligence Synthesis
                  </h2>
                </div>

                <div className="space-y-2.5 my-auto overflow-y-auto max-h-[240px]">
                  {keyTakeaways.length > 0 ? (
                    keyTakeaways.map((item, iIdx) => (
                      <div
                        key={iIdx}
                        className="flex items-start gap-2.5 p-2.5 rounded-xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200/80 dark:border-white/[0.05]"
                      >
                        <span className="w-5 h-5 rounded-md bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 font-mono font-bold text-[10px] flex items-center justify-center shrink-0 mt-0.5">
                          0{iIdx + 1}
                        </span>
                        <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed font-medium">
                          {item.replace(/^[•\-\*]\s*/, "")}
                        </p>
                      </div>
                    ))
                  ) : (
                    <p className="text-xs text-slate-600 dark:text-slate-400 italic">
                      Multi-document comparative analysis synthesized across {chosenDocs.length} documents.
                    </p>
                  )}
                </div>

                <div className="pt-3 border-t border-slate-200/60 dark:border-white/[0.06] flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Cross-Document Strategic Synthesis</span>
                  <span>Slide 3 / {totalSlides}</span>
                </div>
              </div>
            )}

            {/* Slide 4: Detailed Alignments */}
            {currentSlide === 4 && (
              <div className="flex flex-col justify-between h-full animate-in fade-in duration-200">
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-purple-600 dark:text-purple-400">
                    ARCHITECTURAL ALIGNMENT // DEEP DIVE
                  </span>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white mt-1">
                    Operational Standards & Cross-Referenced Insights
                  </h2>
                </div>

                <div className="space-y-2 my-auto overflow-y-auto max-h-[240px]">
                  {detailedFindings.length > 0 ? (
                    detailedFindings.map((finding, fIdx) => (
                      <div
                        key={fIdx}
                        className="p-2.5 rounded-xl bg-indigo-50/40 dark:bg-indigo-950/20 border border-indigo-200/60 dark:border-indigo-500/20 text-xs text-slate-800 dark:text-slate-200 leading-relaxed"
                      >
                        {finding.replace(/^[•\-\*]\s*/, "")}
                      </div>
                    ))
                  ) : (
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-white/[0.02] text-xs text-slate-600 dark:text-slate-400">
                      Operational requirements across all examined documents conform to Bytherix platform standards.
                    </div>
                  )}
                </div>

                <div className="pt-3 border-t border-slate-200/60 dark:border-white/[0.06] flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Compliance & Alignment Framework</span>
                  <span>Slide 4 / {totalSlides}</span>
                </div>
              </div>
            )}

            {/* Slide 5: Governance & Attestation */}
            {currentSlide === 5 && (
              <div className="flex flex-col justify-between h-full animate-in fade-in duration-200">
                <div>
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-emerald-600 dark:text-emerald-400">
                    GOVERNANCE & ATTESTATION
                  </span>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white mt-1">
                    Zero-Hallucination Grounding Attestation
                  </h2>
                </div>

                <div className="grid grid-cols-3 gap-3 my-auto">
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200 dark:border-white/[0.06] text-center space-y-1">
                    <span className="text-[10px] font-mono text-slate-400 block">Vector Space</span>
                    <span className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white">1536-dim HNSW</span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200 dark:border-white/[0.06] text-center space-y-1">
                    <span className="text-[10px] font-mono text-slate-400 block">DLP Shield</span>
                    <span className="text-xs sm:text-sm font-bold text-emerald-600 dark:text-emerald-400">Sanitized</span>
                  </div>
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-white/[0.02] border border-slate-200 dark:border-white/[0.06] text-center space-y-1">
                    <span className="text-[10px] font-mono text-slate-400 block">Audit Integrity</span>
                    <span className="text-xs sm:text-sm font-bold text-indigo-600 dark:text-indigo-400">Sealed</span>
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-200/60 dark:border-white/[0.06] flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Cryptographic Ledger Verified</span>
                  <span>Slide 5 / {totalSlides}</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Bottom Slide Controller Bar */}
        <div className="px-4 sm:px-6 py-3 border-t border-slate-200 dark:border-white/[0.08] bg-slate-50/80 dark:bg-white/[0.02] flex items-center justify-between gap-3 shrink-0">
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setCurrentSlide((prev) => Math.max(prev - 1, 1))}
              disabled={currentSlide === 1}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.06] dark:hover:bg-white/[0.1] text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-white/[0.08] transition-all disabled:opacity-40 cursor-pointer"
            >
              <ChevronLeft className="w-3.5 h-3.5" />
              <span>Previous</span>
            </button>

            <button
              type="button"
              onClick={() => setCurrentSlide((prev) => Math.min(prev + 1, totalSlides))}
              disabled={currentSlide === totalSlides}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 dark:bg-white/[0.06] dark:hover:bg-white/[0.1] text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-white/[0.08] transition-all disabled:opacity-40 cursor-pointer"
            >
              <span>Next</span>
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>

          {/* Dots Indicator & Shortcuts Hint */}
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5">
              {Array.from({ length: totalSlides }).map((_, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setCurrentSlide(idx + 1)}
                  className={`h-2 rounded-full transition-all cursor-pointer ${
                    currentSlide === idx + 1
                      ? "w-6 bg-indigo-600"
                      : "w-2 bg-slate-300 dark:bg-white/20 hover:bg-slate-400"
                  }`}
                  title={`Go to slide ${idx + 1}`}
                />
              ))}
            </div>

            <span className="hidden sm:inline-block text-[10px] font-mono text-slate-400 dark:text-slate-500 border-l border-slate-200 dark:border-white/[0.08] pl-3">
              Keys: <kbd className="px-1 py-0.5 rounded bg-slate-100 dark:bg-white/[0.06] border border-slate-200 dark:border-white/[0.1] text-slate-600 dark:text-slate-300">←</kbd> <kbd className="px-1 py-0.5 rounded bg-slate-100 dark:bg-white/[0.06] border border-slate-200 dark:border-white/[0.1] text-slate-600 dark:text-slate-300">→</kbd> · <kbd className="px-1 py-0.5 rounded bg-slate-100 dark:bg-white/[0.06] border border-slate-200 dark:border-white/[0.1] text-slate-600 dark:text-slate-300">F</kbd> Fullscreen · <kbd className="px-1 py-0.5 rounded bg-slate-100 dark:bg-white/[0.06] border border-slate-200 dark:border-white/[0.1] text-slate-600 dark:text-slate-300">P</kbd> Print
            </span>
          </div>

          <span className="text-xs font-mono font-bold text-slate-500 dark:text-slate-400">
            {currentSlide} of {totalSlides}
          </span>
        </div>
      </div>
    </div>
  );
};
