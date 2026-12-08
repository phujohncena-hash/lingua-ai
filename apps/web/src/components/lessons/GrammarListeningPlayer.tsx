"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Eye,
  EyeOff,
  Headphones,
  Play,
  Square,
  Volume2,
} from "lucide-react";
import { GrammarListeningExample, LanguageCode } from "@/types";
import { cn, speakNativeAudio, stopNativeAudio } from "@/lib/utils";

interface GrammarListeningPlayerProps {
  examples: GrammarListeningExample[];
  languageCode: LanguageCode;
  title?: string;
  subtitle?: string;
  showListeningLabLink?: boolean;
}

export function GrammarListeningPlayer({
  examples,
  languageCode,
  title,
  subtitle,
  showListeningLabLink = true,
}: GrammarListeningPlayerProps) {
  const [playbackSpeed, setPlaybackSpeed] = useState<0.75 | 1.0>(1.0);
  const [hideTargetText, setHideTargetText] = useState<boolean>(false);
  const [playingIdx, setPlayingIdx] = useState<number | null>(null);
  const [isPlayingAll, setIsPlayingAll] = useState<boolean>(false);

  const playAllRef = useRef<boolean>(false);
  const sessionIdRef = useRef<number>(0);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const clearPendingTimer = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }
  };

  const stopPlayback = () => {
    sessionIdRef.current += 1;
    playAllRef.current = false;
    clearPendingTimer();
    stopNativeAudio();
    setIsPlayingAll(false);
    setPlayingIdx(null);
  };

  useEffect(() => {
    return () => {
      sessionIdRef.current += 1;
      playAllRef.current = false;
      clearPendingTimer();
      stopNativeAudio();
    };
  }, [examples, languageCode]);

  if (!examples || examples.length === 0) return null;

  const isZh = languageCode === "zh";

  const playSingle = (idx: number) => {
    sessionIdRef.current += 1;
    const mySession = sessionIdRef.current;
    playAllRef.current = false;
    clearPendingTimer();
    setIsPlayingAll(false);
    const item = examples[idx];
    if (!item) return;

    speakNativeAudio(item.hanzi, languageCode, {
      rate: playbackSpeed,
      onStart: () => {
        if (sessionIdRef.current === mySession) setPlayingIdx(idx);
      },
      onEnd: () => {
        if (sessionIdRef.current === mySession) setPlayingIdx(null);
      },
      onError: () => {
        if (sessionIdRef.current === mySession) setPlayingIdx(null);
      },
    });
  };

  const playSequenceFrom = (idx: number, mySession: number) => {
    if (sessionIdRef.current !== mySession || !playAllRef.current || idx >= examples.length) {
      if (sessionIdRef.current === mySession) {
        playAllRef.current = false;
        setIsPlayingAll(false);
        setPlayingIdx(null);
      }
      return;
    }
    const item = examples[idx];
    speakNativeAudio(item.hanzi, languageCode, {
      rate: playbackSpeed,
      onStart: () => {
        if (sessionIdRef.current === mySession) setPlayingIdx(idx);
      },
      onEnd: () => {
        if (sessionIdRef.current !== mySession) return;
        if (playAllRef.current) {
          timeoutRef.current = setTimeout(() => {
            playSequenceFrom(idx + 1, mySession);
          }, 360);
        } else {
          setPlayingIdx(null);
        }
      },
      onError: () => {
        if (sessionIdRef.current !== mySession) return;
        playAllRef.current = false;
        setIsPlayingAll(false);
        setPlayingIdx(null);
      },
    });
  };

  const handlePlayAll = () => {
    stopPlayback();
    const mySession = sessionIdRef.current;
    playAllRef.current = true;
    setIsPlayingAll(true);
    playSequenceFrom(0, mySession);
  };

  return (
    <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/90 dark:bg-slate-950/75 p-4 sm:p-5 space-y-4">
      {/* Header + Controls */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-stone-200 dark:border-slate-800 pb-3">
        <div className="space-y-0.5">
          <div className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-[#0F766E] dark:text-teal-400">
            <Headphones className="h-3.5 w-3.5" />
            <span>
              Ví dụ Nghe hội thoại thực tế ({examples.length} lượt thoại)
            </span>
          </div>
          <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
            {title ||
              (isZh
                ? "Nghe mẫu câu ngữ pháp trong hội thoại bản xứ"
                : "Listen to Grammar Patterns in Context")}
          </h3>
          {subtitle && (
            <p className="text-xs text-stone-500 dark:text-slate-400">
              {subtitle}
            </p>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-1.5 shrink-0">
          {/* Speed Selector */}
          <div className="inline-flex items-center rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-0.5">
            {([0.75, 1.0] as const).map((spd) => (
              <button
                key={spd}
                type="button"
                onClick={() => setPlaybackSpeed(spd)}
                className={cn(
                  "rounded px-2 py-1 text-[11px] font-bold transition",
                  playbackSpeed === spd
                    ? "bg-[#0F766E] text-white"
                    : "text-stone-600 dark:text-slate-300 hover:text-slate-900"
                )}
              >
                {spd === 0.75 ? "0.75x Chậm" : "1.0x Chuẩn"}
              </button>
            ))}
          </div>

          {/* Ear-Training Toggle */}
          <button
            type="button"
            onClick={() => setHideTargetText((v) => !v)}
            className={cn(
              "inline-flex items-center gap-1 rounded-md border px-2.5 py-1.5 text-[11px] font-bold transition",
              hideTargetText
                ? "border-amber-500/60 bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300"
                : "border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
            )}
          >
            {hideTargetText ? (
              <>
                <Eye className="h-3.5 w-3.5" />
                <span>Hiện {isZh ? "chữ Hán" : "văn bản"}</span>
              </>
            ) : (
              <>
                <EyeOff className="h-3.5 w-3.5" />
                <span>Ẩn {isZh ? "chữ Hán" : "chữ"} (Luyện tai)</span>
              </>
            )}
          </button>

          {/* Play All / Stop */}
          {isPlayingAll || playingIdx !== null ? (
            <button
              type="button"
              onClick={stopPlayback}
              className="inline-flex items-center gap-1.5 rounded-md border border-rose-300 bg-rose-50 dark:bg-rose-950/40 px-3 py-1.5 text-xs font-bold text-rose-700 dark:text-rose-300 hover:bg-rose-100 transition"
            >
              <Square className="h-3.5 w-3.5 fill-current" />
              <span>Dừng phát</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={handlePlayAll}
              className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
            >
              <Play className="h-3.5 w-3.5 fill-current" />
              <span>Nghe toàn bộ</span>
            </button>
          )}
        </div>
      </div>

      {/* Dialogue Lines Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
        {examples.map((line, idx) => {
          const isActive = playingIdx === idx;
          return (
            <div
              key={`${line.speaker}-${idx}`}
              className={cn(
                "rounded-lg border p-3.5 flex items-start justify-between gap-3 transition",
                isActive
                  ? "border-[#0F766E] bg-teal-50/70 dark:bg-teal-950/35 ring-1 ring-[#0F766E]/30"
                  : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900"
              )}
            >
              <div className="space-y-1 min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded bg-stone-100 dark:bg-slate-800 px-1.5 py-0.5 text-[10px] font-bold text-stone-700 dark:text-slate-300">
                    {line.speaker}
                  </span>
                  {isActive && (
                    <span className="text-[10px] font-bold text-[#0F766E] dark:text-teal-400">
                      Đang phát ({playbackSpeed}x)...
                    </span>
                  )}
                </div>

                {hideTargetText ? (
                  <div className="rounded border border-dashed border-amber-400/60 bg-amber-50/60 dark:bg-amber-950/20 px-2.5 py-1.5 text-xs font-medium text-amber-900 dark:text-amber-200">
                    Đang ẩn {isZh ? "chữ Hán & Pinyin" : "lời thoại"} — bấm loa để nghe trước, rồi bấm nút Hiện chữ để kiểm tra!
                  </div>
                ) : (
                  <>
                    <div className="text-base sm:text-lg font-bold font-hanzi text-slate-900 dark:text-white leading-snug">
                      {line.hanzi}
                    </div>
                    {line.pinyin && (
                      <div className="text-xs font-mono text-[#0F766E] dark:text-teal-400">
                        {line.pinyin}
                      </div>
                    )}
                  </>
                )}

                {line.meaning_vi && (
                  <div className="text-xs text-stone-600 dark:text-slate-400">
                    → {line.meaning_vi}
                  </div>
                )}

                {line.grammar_note_vi && (
                  <div className="pt-1 text-[11px] font-semibold text-amber-800 dark:text-amber-300 bg-amber-50/70 dark:bg-amber-950/25 border border-amber-300/50 dark:border-amber-500/25 rounded px-2 py-1 leading-snug">
                    Điểm ngữ pháp: {line.grammar_note_vi}
                  </div>
                )}
              </div>

              <button
                type="button"
                onClick={() => playSingle(idx)}
                className={cn(
                  "flex h-9 w-9 shrink-0 items-center justify-center rounded-md border transition",
                  isActive
                    ? "bg-[#0F766E] border-[#0F766E] text-white"
                    : "border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50"
                )}
                title={`Nghe câu thoại (${playbackSpeed}x)`}
              >
                <Volume2 className="h-4 w-4" />
              </button>
            </div>
          );
        })}
      </div>

      {/* Footer link to Smart Listening Lab */}
      {showListeningLabLink && (
        <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs">
          <span className="text-stone-500 dark:text-slate-400">
            Mẹo: Bật chế độ <strong>Ẩn chữ Hán</strong> và nghe ở <strong>0.75x</strong> trước, sau đó chuyển <strong>1.0x</strong>.
          </span>
          <Link
            href="/listening"
            className="inline-flex items-center gap-1 font-bold text-[#0F766E] dark:text-teal-400 hover:underline"
          >
            <span>
              {isZh
                ? "Mở kho 35 bài Luyện nghe HSK 1–6"
                : "Mở Phòng Luyện nghe chuyên sâu"}
            </span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      )}
    </div>
  );
}
