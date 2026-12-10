"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowRight,
  Brush,
  CheckCircle2,
  Eye,
  EyeOff,
  Keyboard,
  PenTool,
  RotateCcw,
  Shuffle,
  Undo2,
  Volume2,
  XCircle,
} from "lucide-react";
import { LanguageCode, VocabPracticeWordItem } from "@/types";
import { speakNativeAudio } from "@/lib/utils";

type WriteSubMode = "canvas" | "typing";

interface StrokePath {
  points: Array<{ x: number; y: number }>;
}

interface VocabWritingTabProps {
  language: LanguageCode;
  levelLabel: string;
  words: VocabPracticeWordItem[];
  loading: boolean;
  onCompleteSession: (results: Array<{ vocabulary_id: string; known: boolean }>) => Promise<void>;
  onRefreshBatch: () => void;
}

function extractHanziChars(term: string): string[] {
  const chars = Array.from(term || "").filter((ch) => /[\u4e00-\u9fff]/.test(ch));
  return chars.length > 0 ? chars : Array.from(term || "").slice(0, 1);
}

function normalizeAnswer(input: string): string {
  return input
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9\u4e00-\u9fff]/g, "");
}

export function VocabWritingTab({
  language,
  levelLabel,
  words,
  loading,
  onCompleteSession,
  onRefreshBatch,
}: VocabWritingTabProps) {
  const [writeMode, setWriteMode] = useState<WriteSubMode>(
    language === "zh" ? "canvas" : "typing"
  );
  const [wordIndex, setWordIndex] = useState<number>(0);
  const [charIndex, setCharIndex] = useState<number>(0);
  const [showGuide, setShowGuide] = useState<boolean>(true);
  const [strokes, setStrokes] = useState<StrokePath[]>([]);
  const [isDrawing, setIsDrawing] = useState<boolean>(false);
  const [practicedWordIds, setPracticedWordIds] = useState<string[]>([]);
  const [done, setDone] = useState<boolean>(false);

  // Recall Typing mode state (See Vietnamese meaning -> type Hanzi / Pinyin / English)
  const [typedInput, setTypedInput] = useState<string>("");
  const [typingChecked, setTypingChecked] = useState<boolean>(false);
  const [typingCorrect, setTypingCorrect] = useState<boolean>(false);
  const [typingCorrectCount, setTypingCorrectCount] = useState<number>(0);
  const [typingResults, setTypingResults] = useState<
    Array<{ vocabulary_id: string; known: boolean }>
  >([]);

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const activeStrokeRef = useRef<StrokePath | null>(null);

  useEffect(() => {
    setWriteMode(language === "zh" ? "canvas" : "typing");
  }, [language]);

  useEffect(() => {
    setWordIndex(0);
    setCharIndex(0);
    setStrokes([]);
    setPracticedWordIds([]);
    setDone(false);
    setTypedInput("");
    setTypingChecked(false);
    setTypingCorrect(false);
    setTypingCorrectCount(0);
    setTypingResults([]);
  }, [words]);

  const currentWord = words[wordIndex] || null;
  const hanziChars = useMemo(
    () => (currentWord ? extractHanziChars(currentWord.term) : []),
    [currentWord]
  );
  const activeChar = hanziChars[charIndex] || hanziChars[0] || "";
  const expectedCharStrokes =
    (currentWord?.char_strokes && currentWord.char_strokes[activeChar]) ||
    (hanziChars.length === 1 && currentWord?.strokes ? currentWord.strokes : null);

  // Redraw Mizige (米字格) grid + optional watermark + recorded strokes
  const redrawCanvas = useCallback(
    (strokeList: StrokePath[]) => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      const w = canvas.width;
      const h = canvas.height;
      ctx.clearRect(0, 0, w, h);

      // Warm paper background
      ctx.fillStyle = "#FAF9F5";
      ctx.fillRect(0, 0, w, h);

      // Outer border
      ctx.strokeStyle = "#0F766E";
      ctx.lineWidth = 2;
      ctx.strokeRect(2, 2, w - 4, h - 4);

      // Dashed Mizige (米字格) guide lines
      ctx.save();
      ctx.setLineDash([6, 6]);
      ctx.strokeStyle = "#CBD5E1";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(w / 2, 0);
      ctx.lineTo(w / 2, h);
      ctx.moveTo(0, h / 2);
      ctx.lineTo(w, h / 2);
      ctx.moveTo(0, 0);
      ctx.lineTo(w, h);
      ctx.moveTo(w, 0);
      ctx.lineTo(0, h);
      ctx.stroke();
      ctx.restore();

      // Faint trace guide character
      if (showGuide && activeChar) {
        ctx.save();
        ctx.font = '185px "Noto Serif SC", "KaiTi", "STKaiti", serif';
        ctx.fillStyle = "rgba(15, 23, 42, 0.13)";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(activeChar, w / 2, h / 2 + 10);
        ctx.restore();
      }

      // Draw all user ink strokes in crisp Slate/Teal calligraphy brush
      ctx.save();
      ctx.strokeStyle = "#0F172A";
      ctx.lineWidth = 9;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      for (const st of strokeList) {
        if (st.points.length < 2) continue;
        ctx.beginPath();
        ctx.moveTo(st.points[0].x, st.points[0].y);
        for (let i = 1; i < st.points.length; i += 1) {
          ctx.lineTo(st.points[i].x, st.points[i].y);
        }
        ctx.stroke();
      }
      ctx.restore();
    },
    [activeChar, showGuide]
  );

  useEffect(() => {
    if (writeMode === "canvas") {
      redrawCanvas(strokes);
    }
  }, [redrawCanvas, strokes, writeMode, wordIndex, charIndex]);

  const getCanvasPoint = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / Math.max(1, rect.width);
    const scaleY = canvas.height / Math.max(1, rect.height);
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    try {
      canvas.setPointerCapture(e.pointerId);
    } catch {
      // ignore
    }
    const pt = getCanvasPoint(e);
    activeStrokeRef.current = { points: [pt] };
    setIsDrawing(true);

    const ctx = canvas.getContext("2d");
    if (ctx) {
      ctx.strokeStyle = "#0F172A";
      ctx.lineWidth = 9;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(pt.x, pt.y);
    }
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!isDrawing || !activeStrokeRef.current) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const pt = getCanvasPoint(e);
    activeStrokeRef.current.points.push(pt);
    const ctx = canvas.getContext("2d");
    if (ctx) {
      ctx.lineTo(pt.x, pt.y);
      ctx.stroke();
    }
  };

  const handlePointerUp = () => {
    if (!isDrawing || !activeStrokeRef.current) return;
    const finished = activeStrokeRef.current;
    activeStrokeRef.current = null;
    setIsDrawing(false);
    if (finished.points.length >= 2) {
      setStrokes((prev) => [...prev, finished]);
    }
  };

  const handleUndoStroke = () => {
    setStrokes((prev) => prev.slice(0, -1));
  };

  const handleClearCanvas = () => {
    setStrokes([]);
  };

  const handleMarkWordWritten = async () => {
    if (!currentWord) return;
    // If multi-character word and not on last char yet, move to next char first
    if (writeMode === "canvas" && charIndex + 1 < hanziChars.length) {
      setCharIndex((c) => c + 1);
      setStrokes([]);
      return;
    }

    const updatedIds = Array.from(new Set([...practicedWordIds, currentWord.vocabulary_id]));
    setPracticedWordIds(updatedIds);

    if (wordIndex + 1 >= words.length) {
      setDone(true);
      await onCompleteSession(
        updatedIds.map((vid) => ({ vocabulary_id: vid, known: true }))
      );
      return;
    }
    setWordIndex((w) => w + 1);
    setCharIndex(0);
    setStrokes([]);
  };

  const handleCheckTyping = () => {
    if (!currentWord || typingChecked) return;
    const userNorm = normalizeAnswer(typedInput);
    const acceptable = [
      currentWord.term,
      currentWord.phonetic,
      normalizeAnswer(currentWord.phonetic),
    ];
    const ok =
      userNorm.length > 0 && acceptable.some((acc) => normalizeAnswer(acc) === userNorm);
    setTypingChecked(true);
    setTypingCorrect(ok);
    if (ok) {
      setTypingCorrectCount((c) => c + 1);
    }
    setTypingResults((prev) => [
      ...prev,
      { vocabulary_id: currentWord.vocabulary_id, known: ok },
    ]);
    speakNativeAudio(currentWord.term, language);
  };

  const handleNextTyping = async () => {
    if (wordIndex + 1 >= words.length) {
      setDone(true);
      if (typingResults.length > 0) {
        await onCompleteSession(typingResults);
      }
      return;
    }
    setWordIndex((w) => w + 1);
    setTypedInput("");
    setTypingChecked(false);
    setTypingCorrect(false);
  };

  if (loading) {
    return (
      <div className="h-96 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
    );
  }

  if (words.length === 0) {
    return (
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-stone-500">
        Chưa có từ vựng nào để luyện viết trong mục này. Hãy chọn nhóm từ khác!
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Sub-mode Toggle */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3.5 flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-1.5">
          {language === "zh" && (
            <button
              type="button"
              onClick={() => {
                setWriteMode("canvas");
                setDone(false);
                setCharIndex(0);
                setStrokes([]);
              }}
              className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold transition ${
                writeMode === "canvas"
                  ? "bg-[#0F766E] border-[#0F766E] text-white"
                  : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
              }`}
            >
              <Brush className="w-3.5 h-3.5" />
              <span>Tập viết Chữ Hán (Ô Mễ 米字格)</span>
            </button>
          )}
          <button
            type="button"
            onClick={() => {
              setWriteMode("typing");
              setDone(false);
              setTypedInput("");
              setTypingChecked(false);
            }}
            className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold transition ${
              writeMode === "typing"
                ? "bg-[#0F766E] border-[#0F766E] text-white"
                : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
            }`}
          >
            <Keyboard className="w-3.5 h-3.5" />
            <span>Nhìn nghĩa Việt → Gõ nhớ từ</span>
          </button>
        </div>

        <span className="text-xs font-semibold text-stone-500 dark:text-slate-400">
          Từ {wordIndex + 1} / {words.length}
        </span>
      </div>

      {done ? (
        <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center space-y-5 max-w-2xl mx-auto">
          <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-400">
            <PenTool className="w-7 h-7" />
          </div>
          <div className="space-y-1">
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">
              Hoàn thành Luyện viết ({levelLabel})!
            </h2>
            <p className="text-sm text-stone-600 dark:text-slate-300">
              {writeMode === "canvas"
                ? `Bạn đã tập viết xong toàn bộ ${practicedWordIds.length}/${words.length} từ trong lượt này.`
                : `Bạn gõ đúng ${typingCorrectCount}/${words.length} từ từ trí nhớ.`}
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
            <button
              type="button"
              onClick={() => {
                setWordIndex(0);
                setCharIndex(0);
                setStrokes([]);
                setDone(false);
                setTypedInput("");
                setTypingChecked(false);
                setTypingCorrectCount(0);
                setTypingResults([]);
              }}
              className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
            >
              <RotateCcw className="w-4 h-4" />
              Luyện viết lại lượt này
            </button>
            <button
              type="button"
              onClick={onRefreshBatch}
              className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white"
            >
              <Shuffle className="w-4 h-4" />
              Đổi lượt từ mới
            </button>
          </div>
        </div>
      ) : currentWord ? (
        <>
          {/* Quick Word Selector Strip */}
          <div className="flex flex-wrap gap-1.5">
            {words.map((w, idx) => {
              const isCurrent = idx === wordIndex;
              const isDoneWord = practicedWordIds.includes(w.vocabulary_id);
              return (
                <button
                  key={w.vocabulary_id}
                  type="button"
                  onClick={() => {
                    setWordIndex(idx);
                    setCharIndex(0);
                    setStrokes([]);
                    setTypedInput("");
                    setTypingChecked(false);
                  }}
                  className={`rounded-md border px-2.5 py-1 text-xs font-semibold transition ${
                    isCurrent
                      ? "bg-[#0F766E] border-[#0F766E] text-white font-bold"
                      : isDoneWord
                      ? "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-500/40 text-emerald-800 dark:text-emerald-300"
                      : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                  }`}
                >
                  <span className={language === "zh" ? "font-hanzi" : ""}>
                    {writeMode === "typing" && !isDoneWord ? `#${idx + 1}` : w.term}
                  </span>
                </button>
              );
            })}
          </div>

          {writeMode === "canvas" && language === "zh" ? (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
              {/* Left: Mizige Calligraphy Canvas */}
              <div className="lg:col-span-6 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 flex flex-col items-center space-y-4">
                {/* Character Tabs for multi-char words */}
                <div className="w-full flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-1.5">
                    {hanziChars.map((ch, cIdx) => (
                      <button
                        key={`${currentWord.vocabulary_id}_${cIdx}`}
                        type="button"
                        onClick={() => {
                          setCharIndex(cIdx);
                          setStrokes([]);
                        }}
                        className={`h-10 w-10 rounded-md border font-hanzi text-xl font-bold transition ${
                          charIndex === cIdx
                            ? "bg-[#0F766E] border-[#0F766E] text-white"
                            : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]"
                        }`}
                      >
                        {ch}
                      </button>
                    ))}
                  </div>

                  <button
                    type="button"
                    onClick={() => setShowGuide((v) => !v)}
                    className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-2.5 py-1.5 text-xs font-semibold text-slate-700 dark:text-slate-300"
                  >
                    {showGuide ? (
                      <>
                        <Eye className="w-3.5 h-3.5 text-[#0F766E]" />
                        <span>Đang hiện chữ mẫu</span>
                      </>
                    ) : (
                      <>
                        <EyeOff className="w-3.5 h-3.5 text-amber-600" />
                        <span>Tự nhớ viết (Ẩn mẫu)</span>
                      </>
                    )}
                  </button>
                </div>

                {/* Drawing Canvas */}
                <div className="relative">
                  <canvas
                    ref={canvasRef}
                    width={280}
                    height={280}
                    onPointerDown={handlePointerDown}
                    onPointerMove={handlePointerMove}
                    onPointerUp={handlePointerUp}
                    onPointerCancel={handlePointerUp}
                    className="w-[260px] h-[260px] sm:w-[280px] sm:h-[280px] rounded-lg touch-none cursor-crosshair select-none"
                  />
                </div>

                {/* Stroke count indicator & Canvas tools */}
                <div className="w-full flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="font-semibold text-slate-700 dark:text-slate-300">
                    Số nét đã vẽ:{" "}
                    <strong className="text-[#0F766E] dark:text-teal-400">
                      {strokes.length}
                    </strong>
                    {expectedCharStrokes ? ` / ${expectedCharStrokes} nét chuẩn` : " nét"}
                  </span>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="button"
                      disabled={strokes.length === 0}
                      onClick={handleUndoStroke}
                      className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 disabled:opacity-40 px-2.5 py-1 font-semibold text-slate-700 dark:text-slate-300"
                    >
                      <Undo2 className="w-3.5 h-3.5" />
                      Hoàn tác
                    </button>
                    <button
                      type="button"
                      onClick={handleClearCanvas}
                      className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-2.5 py-1 font-semibold text-slate-700 dark:text-slate-300"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      Xóa
                    </button>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => void handleMarkWordWritten()}
                  className="w-full inline-flex items-center justify-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 py-2.5 px-4 text-xs font-bold text-white transition"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  <span>
                    {charIndex + 1 < hanziChars.length
                      ? `Xong chữ "${activeChar}" → Viết tiếp chữ "${hanziChars[charIndex + 1]}"`
                      : wordIndex + 1 < words.length
                      ? `Đã viết xong "${currentWord.term}" → Sang từ tiếp theo`
                      : `Hoàn thành lượt luyện viết (${words.length} từ)`}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* Right: Word Anatomy, Mnemonic, Stroke Hints & Audio */}
              <div className="lg:col-span-6 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4 flex flex-col justify-between">
                <div className="space-y-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-3xl font-hanzi font-bold text-slate-900 dark:text-white">
                          {currentWord.term}
                        </span>
                        <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 text-[11px] font-bold">
                          {currentWord.hsk2_level_tag || currentWord.level_tag}
                        </span>
                      </div>
                      <div className="text-base font-mono font-semibold text-[#0F766E] dark:text-teal-400 mt-0.5">
                        {currentWord.phonetic}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => speakNativeAudio(currentWord.term, language)}
                      className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 hover:border-[#0F766E] px-3 py-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-300"
                    >
                      <Volume2 className="w-4 h-4" />
                      <span>Nghe từ</span>
                    </button>
                  </div>

                  <div className="text-base font-bold text-slate-900 dark:text-white">
                    {currentWord.meaning_vi}
                  </div>

                  <div className="flex flex-wrap gap-1.5 text-xs">
                    {currentWord.sino_vietnamese && (
                      <span className="px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/50 border border-amber-500/30 text-amber-800 dark:text-amber-300 font-bold">
                        Hán-Việt: {currentWord.sino_vietnamese}
                      </span>
                    )}
                    {currentWord.radical && (
                      <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-300 font-hanzi font-bold">
                        Bộ thủ: {currentWord.radical}
                      </span>
                    )}
                    {currentWord.decomposition && (
                      <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 font-hanzi">
                        Cấu tạo: {currentWord.decomposition}
                      </span>
                    )}
                    {currentWord.strokes && currentWord.strokes > 0 && (
                      <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300">
                        Tổng {currentWord.strokes} nét
                      </span>
                    )}
                  </div>

                  {currentWord.stroke_hint_vi && (
                    <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3 text-xs space-y-1">
                      <div className="font-bold text-[#0F766E] dark:text-teal-400">
                        Quy tắc bút thuận & Thứ tự nét:
                      </div>
                      <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
                        {currentWord.stroke_hint_vi}
                      </p>
                    </div>
                  )}

                  {currentWord.mnemonic_vi && (
                    <div className="rounded-lg bg-amber-50/70 dark:bg-amber-950/25 border border-amber-400/30 p-3 text-xs space-y-1">
                      <div className="font-bold text-amber-900 dark:text-amber-300">
                        Mẹo nhớ mặt chữ Hán:
                      </div>
                      <p className="text-slate-700 dark:text-slate-300 leading-relaxed">
                        {currentWord.mnemonic_vi}
                      </p>
                    </div>
                  )}
                </div>

                {currentWord.example_target && (
                  <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3 text-xs space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <div className="font-hanzi font-semibold text-sm text-slate-900 dark:text-white">
                        {currentWord.example_target}
                      </div>
                      <button
                        type="button"
                        onClick={() => speakNativeAudio(currentWord.example_target, language)}
                        className="p-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 shrink-0"
                        title="Nghe câu ví dụ"
                      >
                        <Volume2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    {currentWord.example_vi && (
                      <div className="text-stone-600 dark:text-slate-400">
                        → {currentWord.example_vi.replace("[EN] ", "")}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          ) : (
            /* Recall Typing Mode: See Vietnamese meaning -> Write/Type target word from memory */
            <div className="max-w-2xl mx-auto rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 space-y-5">
              <div className="rounded-xl bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-6 text-center space-y-3">
                <span className="inline-block px-2.5 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 text-xs font-bold">
                  {currentWord.hsk2_level_tag || currentWord.level_tag} • {currentWord.part_of_speech}
                </span>
                <div className="text-2xl font-bold text-slate-900 dark:text-white">
                  {currentWord.meaning_vi}
                </div>
                {currentWord.sino_vietnamese && (
                  <div className="text-xs font-bold text-amber-800 dark:text-amber-300">
                    Gợi ý Hán-Việt: {currentWord.sino_vietnamese}
                  </div>
                )}
                <button
                  type="button"
                  onClick={() => speakNativeAudio(currentWord.term, language)}
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-[#0F766E] px-3 py-1.5 text-xs font-semibold text-[#0F766E] dark:text-teal-300"
                >
                  <Volume2 className="w-3.5 h-3.5" />
                  <span>Nghe gợi ý phát âm</span>
                </button>
              </div>

              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (typingChecked) {
                    void handleNextTyping();
                  } else if (typedInput.trim()) {
                    handleCheckTyping();
                  }
                }}
                className="flex flex-col sm:flex-row gap-2"
              >
                <input
                  type="text"
                  value={typedInput}
                  disabled={typingChecked}
                  onChange={(e) => setTypedInput(e.target.value)}
                  placeholder={
                    language === "zh"
                      ? "Gõ chữ Hán hoặc Pinyin không dấu..."
                      : "Gõ từ tiếng Anh tương ứng..."
                  }
                  className="flex-1 rounded-md border-2 border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-950 px-3.5 py-2.5 text-sm font-semibold text-slate-900 dark:text-white focus:border-[#0F766E] focus:outline-none"
                />
                {!typingChecked && (
                  <button
                    type="submit"
                    disabled={!typedInput.trim()}
                    className="rounded-md bg-[#0F766E] hover:bg-teal-800 disabled:opacity-40 px-5 py-2.5 text-xs font-bold text-white transition"
                  >
                    Kiểm tra
                  </button>
                )}
              </form>

              {typingChecked && (
                <div
                  className={`rounded-xl border p-4 space-y-2 ${
                    typingCorrect
                      ? "bg-emerald-50/70 dark:bg-emerald-950/30 border-emerald-500/40"
                      : "bg-rose-50/70 dark:bg-rose-950/30 border-rose-500/40"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span
                      className={`text-sm font-bold flex items-center gap-1.5 ${
                        typingCorrect
                          ? "text-emerald-800 dark:text-emerald-300"
                          : "text-rose-800 dark:text-rose-300"
                      }`}
                    >
                      {typingCorrect ? (
                        <>
                          <CheckCircle2 className="w-4 h-4" /> Chính xác!
                        </>
                      ) : (
                        <>
                          <XCircle className="w-4 h-4" /> Đáp án chuẩn:{" "}
                          <span className="font-hanzi">{currentWord.term}</span> (
                          {currentWord.phonetic})
                        </>
                      )}
                    </span>
                    <button
                      type="button"
                      onClick={() => void handleNextTyping()}
                      className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white"
                    >
                      <span>
                        {wordIndex + 1 >= words.length ? "Xem kết quả" : "Từ tiếp theo"}
                      </span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  {currentWord.example_target && (
                    <div className="text-xs text-slate-700 dark:text-slate-300">
                      Ví dụ: <strong className="font-hanzi">{currentWord.example_target}</strong>{" "}
                      — {currentWord.example_vi.replace("[EN] ", "")}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}
