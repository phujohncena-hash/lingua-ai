"use client";

import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  CheckCircle2,
  Headphones,
  HelpCircle,
  Keyboard,
  PenTool,
  RotateCcw,
  Shuffle,
  Volume2,
  XCircle,
} from "lucide-react";
import { LanguageCode, VocabPracticeDrillItem } from "@/types";
import { speakNativeAudio } from "@/lib/utils";

type ListenMode = "choice" | "dictation";

interface VocabListeningTabProps {
  language: LanguageCode;
  levelLabel: string;
  drills: VocabPracticeDrillItem[];
  loading: boolean;
  onCompleteSession: (results: Array<{ vocabulary_id: string; known: boolean }>) => Promise<void>;
  onSwitchToWriting: () => void;
  onRefreshBatch: () => void;
}

function normalizeAnswer(input: string): string {
  return input
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9\u4e00-\u9fff]/g, "");
}

export function VocabListeningTab({
  language,
  levelLabel,
  drills,
  loading,
  onCompleteSession,
  onSwitchToWriting,
  onRefreshBatch,
}: VocabListeningTabProps) {
  const [listenMode, setListenMode] = useState<ListenMode>("choice");
  const [rate, setRate] = useState<number>(1.0);
  const [queue, setQueue] = useState<VocabPracticeDrillItem[]>(drills);
  const [index, setIndex] = useState<number>(0);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [typedInput, setTypedInput] = useState<string>("");
  const [checked, setChecked] = useState<boolean>(false);
  const [isCorrect, setIsCorrect] = useState<boolean>(false);
  const [showHint, setShowHint] = useState<boolean>(false);
  const [correctCount, setCorrectCount] = useState<number>(0);
  const [wrongQueue, setWrongQueue] = useState<VocabPracticeDrillItem[]>([]);
  const [resultsLog, setResultsLog] = useState<Array<{ vocabulary_id: string; known: boolean }>>(
    []
  );
  const [done, setDone] = useState<boolean>(false);

  useEffect(() => {
    setQueue(drills);
    setIndex(0);
    setSelectedOption(null);
    setTypedInput("");
    setChecked(false);
    setIsCorrect(false);
    setShowHint(false);
    setCorrectCount(0);
    setWrongQueue([]);
    setResultsLog([]);
    setDone(false);
  }, [drills]);

  const current = queue[index] || null;

  const playCurrentAudio = (customRate?: number, textOverride?: string) => {
    const target = textOverride || current?.audio_text || current?.term;
    if (!target) return;
    speakNativeAudio(target, language, { rate: customRate ?? rate });
  };

  // Auto-play pronunciation softly when advancing to a new listening card
  useEffect(() => {
    if (loading || done || !current) return;
    const t = window.setTimeout(() => {
      playCurrentAudio();
    }, 180);
    return () => window.clearTimeout(t);
  }, [index, listenMode, queue, loading, done]); // eslint-disable-line react-hooks/exhaustive-deps

  const submitAnswer = (value: string) => {
    if (!current || checked) return;
    let right = false;
    if (listenMode === "dictation") {
      const norm = normalizeAnswer(value);
      right =
        norm.length > 0 &&
        current.acceptable_answers.some((acc) => normalizeAnswer(acc) === norm);
    } else {
      right = value === current.correct_answer;
    }

    setSelectedOption(value);
    setChecked(true);
    setIsCorrect(right);
    if (right) {
      setCorrectCount((c) => c + 1);
    } else {
      setWrongQueue((prev) => [...prev, current]);
    }
    setResultsLog((prev) => [...prev, { vocabulary_id: current.vocabulary_id, known: right }]);
  };

  const handleNext = async () => {
    if (index + 1 >= queue.length) {
      setDone(true);
      if (resultsLog.length > 0) {
        await onCompleteSession(resultsLog);
      }
      return;
    }
    setIndex((i) => i + 1);
    setSelectedOption(null);
    setTypedInput("");
    setChecked(false);
    setIsCorrect(false);
    setShowHint(false);
  };

  const restartWith = (items: VocabPracticeDrillItem[]) => {
    setQueue(items);
    setIndex(0);
    setSelectedOption(null);
    setTypedInput("");
    setChecked(false);
    setIsCorrect(false);
    setShowHint(false);
    setCorrectCount(0);
    setWrongQueue([]);
    setResultsLog([]);
    setDone(false);
  };

  if (loading) {
    return (
      <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
    );
  }

  if (queue.length === 0) {
    return (
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-stone-500">
        Chưa có từ vựng nào để luyện nghe trong mục này. Hãy chọn nhóm từ khác!
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Sub-mode & Speed Controls */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3.5 flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => {
              setListenMode("choice");
              restartWith(drills);
            }}
            className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold transition ${
              listenMode === "choice"
                ? "bg-[#0F766E] border-[#0F766E] text-white"
                : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
            }`}
          >
            <Headphones className="w-3.5 h-3.5" />
            <span>Nghe & Chọn đáp án</span>
          </button>
          <button
            type="button"
            onClick={() => {
              setListenMode("dictation");
              restartWith(drills);
            }}
            className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold transition ${
              listenMode === "dictation"
                ? "bg-[#0F766E] border-[#0F766E] text-white"
                : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
            }`}
          >
            <Keyboard className="w-3.5 h-3.5" />
            <span>Nghe & Chép chính tả (Pinyin / Chữ Hán)</span>
          </button>
        </div>

        <div className="flex items-center gap-1.5 text-xs">
          <span className="text-stone-500 dark:text-slate-400 font-semibold">Tốc độ:</span>
          {[
            { val: 0.75, label: "0.75x Chậm" },
            { val: 1.0, label: "1.0x Chuẩn" },
          ].map((s) => (
            <button
              key={s.val}
              type="button"
              onClick={() => {
                setRate(s.val);
                playCurrentAudio(s.val);
              }}
              className={`rounded-md border px-2.5 py-1 text-[11px] font-bold transition ${
                rate === s.val
                  ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300"
                  : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>

      {done ? (
        <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center space-y-5 max-w-2xl mx-auto">
          <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-400">
            <Headphones className="w-7 h-7" />
          </div>
          <div className="space-y-1">
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">
              Hoàn thành Luyện nghe ({levelLabel})!
            </h2>
            <p className="text-sm text-stone-600 dark:text-slate-300">
              Bạn nghe đúng{" "}
              <strong className="text-[#0F766E] dark:text-teal-400">
                {correctCount}/{queue.length}
              </strong>{" "}
              từ ({Math.round((correctCount / Math.max(1, queue.length)) * 100)}%).
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
            {wrongQueue.length > 0 && (
              <button
                type="button"
                onClick={() => restartWith(wrongQueue)}
                className="inline-flex items-center gap-1.5 rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-4 py-2 text-xs font-bold text-amber-800 dark:text-amber-300"
              >
                <RotateCcw className="w-4 h-4" />
                Nghe lại {wrongQueue.length} từ chưa đúng
              </button>
            )}
            <button
              type="button"
              onClick={onSwitchToWriting}
              className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white"
            >
              <PenTool className="w-4 h-4" />
              Luyện viết {drills.length} từ này
            </button>
            <button
              type="button"
              onClick={onRefreshBatch}
              className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
            >
              <Shuffle className="w-4 h-4" />
              Đổi lượt từ mới
            </button>
          </div>
        </div>
      ) : current ? (
        <div className="max-w-2xl mx-auto space-y-4">
          {/* Progress */}
          <div className="flex items-center justify-between text-xs font-semibold">
            <span className="text-[#0F766E] dark:text-teal-400 font-bold">
              Câu nghe {index + 1} / {queue.length}
            </span>
            <span className="text-emerald-700 dark:text-emerald-400">
              Đúng: {correctCount}
            </span>
          </div>
          <div className="h-2 w-full rounded-full bg-stone-200 dark:bg-slate-800 overflow-hidden">
            <div
              className="h-full bg-[#0F766E] transition-all duration-300"
              style={{ width: `${Math.round(((index + 1) / Math.max(1, queue.length)) * 100)}%` }}
            />
          </div>

          <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 space-y-5">
            {/* Prompt Header */}
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="px-2.5 py-1 rounded bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 text-xs font-bold">
                {listenMode === "dictation"
                  ? "Nghe phát âm → Gõ lại từ (Chữ Hán hoặc Pinyin không dấu)"
                  : current.prompt_label_vi}
              </span>
              {!checked && (
                <button
                  type="button"
                  onClick={() => setShowHint((v) => !v)}
                  className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-2.5 py-1 text-xs font-medium text-stone-600 dark:text-slate-300"
                >
                  <HelpCircle className="w-3.5 h-3.5" />
                  <span>{showHint ? "Ẩn gợi ý" : "Gợi ý"}</span>
                </button>
              )}
            </div>

            {/* Audio Stage — Hides Hanzi & Pinyin until answered */}
            <div className="rounded-xl bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-6 flex flex-col items-center justify-center text-center space-y-3">
              <div className="flex flex-wrap items-center justify-center gap-2.5">
                <button
                  type="button"
                  onClick={() => playCurrentAudio()}
                  className="inline-flex items-center gap-2 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-5 py-3 text-sm font-bold text-white transition"
                >
                  <Volume2 className="w-5 h-5" />
                  <span>Nghe phát âm từ ({rate}x)</span>
                </button>
                {current.full_sentence && (
                  <button
                    type="button"
                    onClick={() => playCurrentAudio(rate, current.full_sentence || undefined)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-[#0F766E] px-3.5 py-3 text-xs font-bold text-slate-700 dark:text-slate-200 transition"
                  >
                    <Headphones className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
                    <span>Nghe trong câu ví dụ</span>
                  </button>
                )}
              </div>

              {current.prompt_sub && (
                <p className="text-xs text-stone-500 dark:text-slate-400">{current.prompt_sub}</p>
              )}

              {showHint && !checked && (
                <p className="text-xs font-semibold text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 border border-amber-400/40 rounded-md px-3 py-1.5">
                  Gợi ý: {listenMode === "dictation" ? current.meaning_vi : current.hint_vi}
                </p>
              )}

              {checked && (
                <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 w-full space-y-1">
                  <div className="text-2xl font-bold font-hanzi text-slate-900 dark:text-white">
                    {current.term}{" "}
                    <span className="text-base font-mono text-[#0F766E] dark:text-teal-400">
                      ({current.phonetic})
                    </span>
                  </div>
                  <div className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                    {current.meaning_vi}
                    {current.sino_vietnamese ? ` • Hán-Việt: ${current.sino_vietnamese}` : ""}
                  </div>
                </div>
              )}
            </div>

            {/* Answer Input: Dictation vs 4-Option Multiple Choice */}
            {listenMode === "dictation" ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (checked) {
                    void handleNext();
                  } else if (typedInput.trim()) {
                    submitAnswer(typedInput);
                  }
                }}
                className="flex flex-col sm:flex-row gap-2"
              >
                <input
                  type="text"
                  value={typedInput}
                  disabled={checked}
                  onChange={(e) => setTypedInput(e.target.value)}
                  placeholder={
                    language === "zh"
                      ? "Gõ chữ Hán hoặc Pinyin không dấu (vd: chifan / 吃饭)..."
                      : "Gõ từ tiếng Anh bạn vừa nghe..."
                  }
                  className="flex-1 rounded-md border-2 border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-950 px-3.5 py-2.5 text-sm font-semibold text-slate-900 dark:text-white focus:border-[#0F766E] focus:outline-none"
                />
                {!checked && (
                  <button
                    type="submit"
                    disabled={!typedInput.trim()}
                    className="rounded-md bg-[#0F766E] hover:bg-teal-800 disabled:opacity-40 px-5 py-2.5 text-xs font-bold text-white transition"
                  >
                    Kiểm tra
                  </button>
                )}
              </form>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {current.options.map((opt, oIdx) => {
                  const isPicked = selectedOption === opt;
                  const isRightOpt = opt === current.correct_answer;
                  let cls =
                    "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-700 text-slate-900 dark:text-white hover:border-[#0F766E]";
                  if (checked) {
                    if (isRightOpt) {
                      cls =
                        "bg-emerald-50 dark:bg-emerald-950/50 border-emerald-600 text-emerald-900 dark:text-emerald-200 font-bold";
                    } else if (isPicked) {
                      cls =
                        "bg-rose-50 dark:bg-rose-950/50 border-rose-500 text-rose-900 dark:text-rose-200";
                    } else {
                      cls =
                        "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-stone-400 opacity-65";
                    }
                  }
                  return (
                    <button
                      key={`${current.drill_id}_${oIdx}`}
                      type="button"
                      disabled={checked}
                      onClick={() => submitAnswer(opt)}
                      className={`rounded-lg border-2 p-3.5 text-left transition flex items-center justify-between gap-2 ${cls}`}
                    >
                      <span
                        className={
                          current.drill_type === "listening_hanzi" && language === "zh"
                            ? "text-xl font-hanzi font-bold"
                            : "text-sm font-semibold"
                        }
                      >
                        {opt}
                      </span>
                      {checked && isRightOpt && (
                        <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                      )}
                      {checked && isPicked && !isRightOpt && (
                        <XCircle className="w-4 h-4 text-rose-600 shrink-0" />
                      )}
                    </button>
                  );
                })}
              </div>
            )}

            {/* Post-check Feedback + Example */}
            {checked && (
              <div
                className={`rounded-xl border p-4 space-y-2.5 ${
                  isCorrect
                    ? "bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-500/40"
                    : "bg-rose-50/70 dark:bg-rose-950/30 border-rose-500/40"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span
                    className={`text-sm font-bold flex items-center gap-1.5 ${
                      isCorrect
                        ? "text-emerald-800 dark:text-emerald-300"
                        : "text-rose-800 dark:text-rose-300"
                    }`}
                  >
                    {isCorrect ? (
                      <>
                        <CheckCircle2 className="w-4 h-4" /> Nghe chuẩn xác!
                      </>
                    ) : (
                      <>
                        <XCircle className="w-4 h-4" /> Chưa chính xác — Đáp án:{" "}
                        <span className="font-hanzi">{current.term}</span> ({current.phonetic})
                      </>
                    )}
                  </span>
                  <button
                    type="button"
                    onClick={() => void handleNext()}
                    className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                  >
                    <span>
                      {index + 1 >= queue.length ? "Xem kết quả" : "Câu nghe tiếp theo"}
                    </span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
                <p className="text-xs text-slate-700 dark:text-slate-300">
                  {current.explanation_vi}
                </p>
                {current.full_sentence && (
                  <div className="rounded-lg bg-white/80 dark:bg-slate-900/70 border border-stone-200/80 dark:border-slate-800 p-2.5 text-xs flex items-start justify-between gap-2">
                    <div className="space-y-0.5">
                      <div className="font-hanzi font-semibold text-slate-900 dark:text-white">
                        {current.full_sentence}
                      </div>
                      {current.full_sentence_vi && (
                        <div className="text-stone-600 dark:text-slate-400">
                          → {current.full_sentence_vi}
                        </div>
                      )}
                    </div>
                    <button
                      type="button"
                      onClick={() => playCurrentAudio(rate, current.full_sentence || undefined)}
                      className="p-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 shrink-0"
                      title="Nghe câu ví dụ"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
}
