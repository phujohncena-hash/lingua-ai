"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Eye,
  EyeOff,
  Headphones,
  RotateCcw,
  Volume2,
  XCircle,
} from "lucide-react";
import { LanguageCode, TodayGrammarDrill } from "@/types";
import { cn, shuffleQuizOptions, speakNativeAudio, stopNativeAudio } from "@/lib/utils";

interface GrammarQuickDrillsPanelProps {
  drills: TodayGrammarDrill[];
  languageCode: LanguageCode;
  eyebrow?: string;
  title?: string;
  footerCtaHref?: string;
  footerCtaLabel?: string;
}

export function GrammarQuickDrillsPanel({
  drills,
  languageCode,
  eyebrow = "Luyện nhanh Ngữ pháp & Nghe tại chỗ",
  title,
  footerCtaHref,
  footerCtaLabel,
}: GrammarQuickDrillsPanelProps) {
  const [localDrills, setLocalDrills] = useState<TodayGrammarDrill[]>(drills);
  const [activeIdx, setActiveIdx] = useState<number>(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [revealedAudio, setRevealedAudio] = useState<Record<string, boolean>>(
    {}
  );

  const drillsSignature = drills.map((d) => d.drill_id).join("|");
  useEffect(() => {
    setLocalDrills(drills);
    setActiveIdx(0);
    setAnswers({});
    setRevealedAudio({});
    return () => {
      stopNativeAudio();
    };
  }, [drillsSignature, languageCode]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!localDrills || localDrills.length === 0) return null;

  const safeIdx = Math.min(activeIdx, localDrills.length - 1);
  const activeDrill = localDrills[safeIdx];
  const chosen = answers[activeDrill.drill_id];
  const answered = Boolean(chosen);
  const hasAudio = Boolean(activeDrill.audio_text && activeDrill.audio_text.trim());
  const audioCount = localDrills.filter(
    (d) => d.audio_text && d.audio_text.trim().length > 0
  ).length;

  const correctCount = localDrills.filter(
    (d) => answers[d.drill_id] === d.correct_answer
  ).length;
  const answeredCount = localDrills.filter((d) => Boolean(answers[d.drill_id])).length;
  const showTranscript = Boolean(revealedAudio[activeDrill.drill_id] || answered);

  return (
    <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/85 dark:bg-slate-950/70 p-4 sm:p-5 flex flex-col justify-between gap-4">
      <div className="space-y-3.5">
        {/* Top Row */}
        <div className="space-y-2.5">
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-[#0F766E] dark:text-teal-400">
                {eyebrow}
              </span>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                {title || `Thực hành ngay (${correctCount}/${localDrills.length} đúng)`}
              </h3>
            </div>
            {audioCount > 0 && (
              <span className="inline-flex items-center gap-1 rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5 text-[10px] font-bold text-[#0F766E] dark:text-teal-300">
                <Headphones className="h-3 w-3" />
                {audioCount} câu nghe
              </span>
            )}
          </div>

          {/* Numbered Question Switcher */}
          <div className="flex flex-wrap items-center gap-1.5">
            {localDrills.map((d, dIdx) => {
              const ans = answers[d.drill_id];
              const isRight = ans === d.correct_answer;
              const isAudioQ = Boolean(d.audio_text && d.audio_text.trim());
              return (
                <button
                  key={d.drill_id}
                  type="button"
                  onClick={() => {
                    stopNativeAudio();
                    setActiveIdx(dIdx);
                  }}
                  title={
                    isAudioQ
                      ? `Câu ${dIdx + 1} (Câu luyện nghe)`
                      : `Câu ${dIdx + 1}: ${d.pattern_tag}`
                  }
                  className={cn(
                    "inline-flex items-center justify-center gap-0.5 h-7 min-w-[28px] px-1.5 rounded-md text-xs font-bold border transition",
                    safeIdx === dIdx
                      ? "bg-[#0F766E] border-[#0F766E] text-white"
                      : ans
                      ? isRight
                        ? "bg-emerald-100 dark:bg-emerald-950/60 border-emerald-500/40 text-emerald-800 dark:text-emerald-300"
                        : "bg-rose-100 dark:bg-rose-950/60 border-rose-500/40 text-rose-800 dark:text-rose-300"
                      : "bg-white dark:bg-slate-900 border-stone-300 dark:border-slate-700 text-stone-700 dark:text-slate-300 hover:border-[#0F766E]"
                  )}
                >
                  <span>{dIdx + 1}</span>
                  {isAudioQ && <Volume2 className="h-2.5 w-2.5 opacity-80" />}
                </button>
              );
            })}
          </div>
        </div>

        {/* Pattern Tag */}
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="inline-flex rounded bg-amber-50 dark:bg-amber-950/40 border border-amber-400/40 px-2 py-0.5 text-[11px] font-bold text-amber-800 dark:text-amber-300">
            Câu {safeIdx + 1}/{localDrills.length} • {activeDrill.pattern_tag}
          </span>
        </div>

        {/* Audio Listening Prompt Bar (when audio_text is provided) */}
        {hasAudio && activeDrill.audio_text && (
          <div className="rounded-lg border border-teal-600/30 bg-teal-50/75 dark:bg-teal-950/35 p-3 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  onClick={() =>
                    speakNativeAudio(activeDrill.audio_text!, languageCode, {
                      rate: 1.0,
                    })
                  }
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
                >
                  <Volume2 className="h-3.5 w-3.5" />
                  <span>Nghe chuẩn (1.0x)</span>
                </button>
                <button
                  type="button"
                  onClick={() =>
                    speakNativeAudio(activeDrill.audio_text!, languageCode, {
                      rate: 0.75,
                    })
                  }
                  className="inline-flex items-center gap-1 rounded-md border border-teal-600/35 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-50 transition"
                >
                  <Headphones className="h-3.5 w-3.5" />
                  <span>Nghe chậm (0.75x)</span>
                </button>
              </div>

              <button
                type="button"
                onClick={() =>
                  setRevealedAudio((prev) => ({
                    ...prev,
                    [activeDrill.drill_id]: !prev[activeDrill.drill_id],
                  }))
                }
                className="inline-flex items-center gap-1 text-[11px] font-semibold text-stone-600 dark:text-slate-300 hover:text-[#0F766E]"
              >
                {showTranscript ? (
                  <>
                    <EyeOff className="h-3.5 w-3.5" />
                    <span>Ẩn lời</span>
                  </>
                ) : (
                  <>
                    <Eye className="h-3.5 w-3.5" />
                    <span>Xem lời nghe</span>
                  </>
                )}
              </button>
            </div>

            {showTranscript && (
              <div className="rounded border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2 text-sm font-bold font-hanzi text-slate-900 dark:text-white">
                {activeDrill.audio_text}
              </div>
            )}
          </div>
        )}

        {/* Question Text */}
        <p className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white font-hanzi leading-relaxed">
          {activeDrill.question}
        </p>

        {/* Options */}
        <div className="space-y-2">
          {activeDrill.options.map((opt, optIdx) => {
            const letter = String.fromCharCode(65 + optIdx);
            const isChosen = chosen === opt;
            const isCorrectOpt = opt === activeDrill.correct_answer;

            return (
              <button
                key={`${activeDrill.drill_id}-${opt}`}
                type="button"
                onClick={() =>
                  setAnswers((prev) => ({
                    ...prev,
                    [activeDrill.drill_id]: opt,
                  }))
                }
                className={cn(
                  "w-full rounded-md border px-3 py-2.5 text-left text-xs sm:text-sm font-semibold font-hanzi transition flex items-center justify-between gap-2",
                  answered && isCorrectOpt
                    ? "border-emerald-500 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-900 dark:text-emerald-200"
                    : answered && isChosen && !isCorrectOpt
                    ? "border-rose-500 bg-rose-50 dark:bg-rose-950/40 text-rose-900 dark:text-rose-200"
                    : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]"
                )}
              >
                <span className="flex items-start gap-2 min-w-0">
                  <span
                    className={cn(
                      "inline-flex h-5 w-5 shrink-0 items-center justify-center rounded border text-[11px] font-sans font-bold mt-0.5",
                      answered && isCorrectOpt
                        ? "border-emerald-500 bg-emerald-600 text-white"
                        : answered && isChosen && !isCorrectOpt
                        ? "border-rose-500 bg-rose-600 text-white"
                        : "border-stone-300 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300"
                    )}
                  >
                    {letter}
                  </span>
                  <span className="min-w-0 break-words">{opt}</span>
                </span>
                {answered && isCorrectOpt && (
                  <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
                )}
                {answered && isChosen && !isCorrectOpt && (
                  <XCircle className="h-4 w-4 text-rose-600 shrink-0" />
                )}
              </button>
            );
          })}
        </div>

        {/* Instant Explanation */}
        {answered && (
          <div
            className={cn(
              "rounded-lg border p-3 text-xs leading-relaxed",
              chosen === activeDrill.correct_answer
                ? "border-emerald-500/35 bg-emerald-50 dark:bg-emerald-950/30 text-emerald-900 dark:text-emerald-200"
                : "border-rose-400/40 bg-rose-50 dark:bg-rose-950/30 text-rose-900 dark:text-rose-200"
            )}
          >
            <strong>
              {chosen === activeDrill.correct_answer
                ? "Chính xác! "
                : "Chưa đúng. "}
            </strong>
            {activeDrill.explanation_vi}
          </div>
        )}
      </div>

      {/* Footer Controls */}
      <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-stone-200 dark:border-slate-800">
        {answeredCount > 0 ? (
          <button
            type="button"
            onClick={() => {
              stopNativeAudio();
              setLocalDrills((prev) =>
                prev.map((d) => ({
                  ...d,
                  options: shuffleQuizOptions(d.options),
                }))
              );
              setAnswers({});
              setRevealedAudio({});
              setActiveIdx(0);
            }}
            className="inline-flex items-center gap-1 text-xs font-semibold text-stone-600 dark:text-slate-400 hover:text-[#0F766E]"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Làm lại {localDrills.length} câu (xáo trộn đáp án)</span>
          </button>
        ) : (
          <span className="text-[11px] text-stone-500 dark:text-slate-400">
            Chọn đáp án để chấm ngay
          </span>
        )}

        <div className="flex items-center gap-1.5">
          {safeIdx > 0 && (
            <button
              type="button"
              onClick={() => {
                stopNativeAudio();
                setActiveIdx((i) => Math.max(0, i - 1));
              }}
              className="inline-flex items-center gap-1 rounded-md border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs font-bold text-slate-700 dark:text-slate-300 hover:border-[#0F766E] transition"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              <span>Trước</span>
            </button>
          )}

          {safeIdx < localDrills.length - 1 ? (
            <button
              type="button"
              onClick={() => {
                stopNativeAudio();
                setActiveIdx((i) => Math.min(localDrills.length - 1, i + 1));
              }}
              className="inline-flex items-center gap-1 rounded-md border border-[#0F766E] bg-white dark:bg-slate-900 px-3 py-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-50 transition"
            >
              <span>Câu tiếp theo</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          ) : footerCtaHref && footerCtaLabel ? (
            <Link
              href={footerCtaHref}
              className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
            >
              <span>{footerCtaLabel}</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          ) : null}
        </div>
      </div>
    </div>
  );
}
