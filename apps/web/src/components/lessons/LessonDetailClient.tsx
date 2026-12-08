"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ClipboardCheck,
  Eye,
  Headphones,
  Lock,
  Play,
  RotateCcw,
  ShieldCheck,
  Trophy,
  Volume2,
  XCircle,
} from "lucide-react";
import { apiClient } from "@/lib/api";
import {
  LessonDetail,
  SubmitLessonExerciseResponse,
} from "@/types";
import { cn, shuffleQuizOptions, speakNativeAudio, stopNativeAudio } from "@/lib/utils";
import { useApp } from "@/context/app-context";
import { IpaBadge } from "@/components/IpaBadge";
import { GrammarListeningPlayer } from "@/components/lessons/GrammarListeningPlayer";
import { GrammarQuickDrillsPanel } from "@/components/lessons/GrammarQuickDrillsPanel";

const FRIENDLY_LEVEL_LABEL: Record<string, string> = {
  PINYIN: "Pinyin",
  "HSK3-L1": "HSK 1–2",
  "HSK3-L2": "HSK 3",
  "HSK3-L3": "HSK 4",
  "HSK3-L4-L6": "HSK 5–6",
  "HSK3-L7-L9": "HSK 7–9",
};

export function LessonDetailClient({ paramId }: { paramId?: string }) {
  const params = useParams<{ id?: string }>();
  const searchParams = useSearchParams();
  const queryId = searchParams.get("id") || "";

  const rawParam = paramId || params?.id || "";
  const lessonId = (rawParam && rawParam !== "index" ? rawParam : queryId) || "";
  const { isLoadingAuth, refreshUser } = useApp();

  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Layer toggles for Chinese & English
  const [showPhonetic, setShowPhonetic] = useState<boolean>(true);
  const [showSinoViet, setShowSinoViet] = useState<boolean>(true);
  const [showMeaningVi, setShowMeaningVi] = useState<boolean>(true);
  const [showStrokeOrder, setShowStrokeOrder] = useState<boolean>(true);

  // Grammar-first UI state
  const [activeSpotlightIdx, setActiveSpotlightIdx] = useState<number>(0);
  const [showVocabDrawer, setShowVocabDrawer] = useState<boolean>(false);

  // Quiz answers state
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, string>>(
    {}
  );
  const [reorderTileOrder, setReorderTileOrder] = useState<
    Record<string, number[]>
  >({});
  const [shownPinyinHints, setShownPinyinHints] = useState<
    Record<string, boolean>
  >({});
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [gradingResult, setGradingResult] =
    useState<SubmitLessonExerciseResponse | null>(null);

  // Remedial practice interactive state
  const [remedialAnswers, setRemedialAnswers] = useState<Record<string, string>>(
    {}
  );

  useEffect(() => {
    if (isLoadingAuth) return;
    if (!lessonId) {
      setLoading(false);
      setError("Không tìm thấy mã bài học. Hãy chọn một bài học từ Lộ trình.");
      return;
    }
    let isMounted = true;
    setLoading(true);
    setError(null);
    setGradingResult(null);
    setSelectedAnswers({});
    setReorderTileOrder({});
    setShownPinyinHints({});
    setRemedialAnswers({});
    setActiveSpotlightIdx(0);
    setShowVocabDrawer(false);

    apiClient
      .getLessonDetail(lessonId)
      .then((res) => {
        if (isMounted) setLesson(res);
      })
      .catch((err: Error) => {
        if (isMounted) setError(err.message);
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
      stopNativeAudio();
    };
  }, [lessonId, isLoadingAuth]);

  if (loading) {
    return (
      <div className="space-y-5 animate-pulse">
        <div className="h-32 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
      </div>
    );
  }

  if (error || !lesson) {
    return (
      <div className="space-y-4 rounded-xl border border-rose-300 dark:border-rose-500/30 bg-rose-50 dark:bg-rose-950/40 p-6 text-rose-900 dark:text-rose-200">
        <h2 className="text-lg font-bold">Không thể mở bài học</h2>
        <p className="text-sm text-rose-700 dark:text-rose-300/90">{error}</p>
        <Link
          href="/roadmap"
          className="inline-flex items-center gap-2 rounded-md bg-[#0F766E] px-4 py-2 text-xs font-bold text-white hover:bg-teal-800 transition"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Quay lại Lộ trình</span>
        </Link>
      </div>
    );
  }

  const activeExercise = lesson.exercises[0];
  const answeredCount = activeExercise
    ? activeExercise.questions.filter((q) => Boolean(selectedAnswers[q.id])).length
    : 0;
  const totalQuestions = activeExercise?.questions.length ?? 0;

  const handleSubmitQuiz = async () => {
    if (!activeExercise) return;
    setSubmitting(true);
    try {
      const formatted = activeExercise.questions.map((q) => ({
        question_id: q.id,
        user_answer: selectedAnswers[q.id] || "",
      }));
      const res = await apiClient.submitLessonExercise(
        lesson.id,
        activeExercise.id,
        formatted
      );
      setGradingResult(res);
      await refreshUser();
      // Refresh lesson detail to reflect updated unit_steps & best_score while keeping current option order stable
      const updated = await apiClient.getLessonDetail(lesson.id);
      setLesson((prev) =>
        prev
          ? {
              ...updated,
              exercises: prev.exercises,
              extra_drills: prev.extra_drills,
            }
          : updated
      );
    } catch (err) {
      alert((err as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleRetryQuiz = () => {
    stopNativeAudio();
    setLesson((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        exercises: prev.exercises.map((ex) => ({
          ...ex,
          questions: ex.questions.map((q) => {
            if (Array.isArray(q.prompt_json.options) && q.prompt_json.options.length > 1) {
              return {
                ...q,
                prompt_json: {
                  ...q.prompt_json,
                  options: shuffleQuizOptions(q.prompt_json.options),
                },
              };
            }
            return q;
          }),
        })),
      };
    });
    setGradingResult(null);
    setSelectedAnswers({});
    setReorderTileOrder({});
    setShownPinyinHints({});
    setRemedialAnswers({});
    setActiveSpotlightIdx(0);
    setShowVocabDrawer(false);
  };

  const getQuestionTypeBadge = (
    questionType: string,
    subtype?: string,
    hasWordBank?: boolean,
    hasAudio?: boolean
  ): string => {
    if (hasWordBank || questionType === "sentence_reorder") {
      return "Xếp câu (连词成句)";
    }
    if (subtype === "fill_blank" || questionType === "fill_blank") {
      return "Điền công thức ngữ pháp";
    }
    if (subtype === "error_fix") {
      return "Sửa lỗi câu sai";
    }
    if (hasAudio) {
      return "Nghe & Cấu trúc ngữ pháp";
    }
    if (questionType === "tone_discrimination" || questionType === "pinyin_matching") {
      return "Phát âm & Thanh điệu";
    }
    return "Trắc nghiệm vận dụng";
  };

  const practiceLevel = lesson.practice_level_code || "HSK2-1";
  const grammarSpotlight = lesson.grammar_spotlight || [];
  const listeningExamples = lesson.listening_examples || [];
  const extraDrills = lesson.extra_drills || [];
  const activeSpotlight =
    grammarSpotlight[
      Math.min(activeSpotlightIdx, Math.max(0, grammarSpotlight.length - 1))
    ];

  return (
    <div className="space-y-6 pb-16">
      {/* Top Header + Roadmap Momentum Strip */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
        <div
          className={cn(
            "h-1.5 w-full",
            lesson.is_gatekeeper ? "bg-amber-500" : "bg-[#0F766E]"
          )}
        />
        <div className="p-5 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <Link
                href="/roadmap"
                className="inline-flex items-center gap-1.5 font-semibold text-[#0F766E] dark:text-teal-400 hover:underline transition"
              >
                <ArrowLeft className="h-4 w-4" />
                <span>
                  Lộ trình ({FRIENDLY_LEVEL_LABEL[lesson.level_code] || lesson.level_code})
                </span>
              </Link>
              <span className="text-stone-300 dark:text-slate-700">•</span>
              <span className="font-semibold text-stone-600 dark:text-slate-400">
                Chặng {lesson.unit_number ?? 1}/{lesson.total_units ?? 1} • Bước{" "}
                {lesson.position_in_unit ?? 1}/{lesson.unit_total_lessons ?? 1}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {lesson.is_gatekeeper ? (
                <span className="inline-flex items-center gap-1.5 rounded-md border border-amber-400/50 bg-amber-50 dark:bg-amber-950/40 px-2.5 py-1 text-xs font-bold text-amber-800 dark:text-amber-300">
                  <Trophy className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
                  Bài Kiểm Tra Chặng • Đạt &ge; {lesson.passing_threshold}%
                </span>
              ) : (
                lesson.lessons_until_checkpoint !== null &&
                lesson.lessons_until_checkpoint !== undefined && (
                  <span className="inline-flex items-center gap-1.5 rounded-md border border-teal-600/25 bg-teal-50 dark:bg-teal-950/40 px-2.5 py-1 text-xs font-bold text-[#0F766E] dark:text-teal-300">
                    <ShieldCheck className="h-3.5 w-3.5" />
                    {lesson.lessons_until_checkpoint === 0
                      ? "Xong bài này → Mở Kiểm tra Chặng!"
                      : `Còn ${lesson.lessons_until_checkpoint} bài nữa → Kiểm tra Chặng`}
                  </span>
                )
              )}
              <span className="rounded-md border border-amber-300/70 dark:border-amber-500/30 bg-amber-50/70 dark:bg-amber-950/30 px-2.5 py-1 text-xs font-bold text-amber-800 dark:text-amber-300">
                +{lesson.xp_reward} XP
              </span>
            </div>
          </div>

          {/* Unit Mini-Stepper */}
          {lesson.unit_steps && lesson.unit_steps.length > 0 && (
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-2 pt-1">
              {lesson.unit_steps.map((step) => {
                const isCurrent = step.lesson_id === lesson.id;
                const isLocked = step.status === "locked";
                const stepPill = (
                  <div
                    className={cn(
                      "rounded-lg border px-3 py-2 flex items-center justify-between gap-2 text-xs transition",
                      isCurrent
                        ? step.is_gatekeeper
                          ? "border-amber-500 bg-amber-50 dark:bg-amber-950/40 font-bold text-amber-900 dark:text-amber-200"
                          : "border-[#0F766E] bg-teal-50 dark:bg-teal-950/40 font-bold text-[#0F766E] dark:text-teal-200"
                        : step.status === "completed"
                        ? "border-emerald-500/35 bg-emerald-50/50 dark:bg-emerald-950/20 text-emerald-800 dark:text-emerald-300 font-semibold"
                        : isLocked
                        ? "border-stone-200 dark:border-slate-800 bg-stone-50 dark:bg-slate-950/50 text-stone-400 dark:text-slate-500"
                        : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                    )}
                  >
                    <span className="truncate">{step.short_label}</span>
                    {step.status === "completed" ? (
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 shrink-0" />
                    ) : step.is_gatekeeper ? (
                      <Trophy className="h-3.5 w-3.5 text-amber-600 shrink-0" />
                    ) : isLocked ? (
                      <Lock className="h-3 w-3 shrink-0" />
                    ) : (
                      <Play className="h-3 w-3 shrink-0 fill-current" />
                    )}
                  </div>
                );

                return !isLocked && !isCurrent ? (
                  <Link key={step.lesson_id} href={`/lesson?id=${step.lesson_id}`}>
                    {stepPill}
                  </Link>
                ) : (
                  <div key={step.lesson_id}>{stepPill}</div>
                );
              })}
            </div>
          )}

          <div>
            <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900 dark:text-white leading-snug">
              {lesson.title}
            </h1>
            <p className="mt-1 text-xs sm:text-sm text-stone-600 dark:text-slate-400 max-w-3xl leading-relaxed">
              {lesson.summary}
            </p>
          </div>

          {lesson.hsk2_equivalent && (
            <div className="inline-flex flex-wrap items-center gap-2 rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950/60 px-3 py-1.5 text-xs font-medium text-slate-700 dark:text-slate-300">
              <span className="text-[#0F766E] dark:text-teal-400 font-bold">
                Đối chiếu chuẩn:
              </span>
              <span>
                {lesson.level_title} ↔ {lesson.hsk2_equivalent}
              </span>
            </div>
          )}

          {/* Interactive Layer Toggles & Quick Section Jump */}
          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-stone-200 dark:border-slate-800 pt-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="flex items-center gap-1.5 text-xs font-semibold text-stone-600 dark:text-slate-400">
                <Eye className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />
                Hiển thị:
              </span>
              <button
                type="button"
                onClick={() => setShowPhonetic((v) => !v)}
                className={cn(
                  "rounded-md px-2.5 py-1 text-xs font-semibold transition border",
                  showPhonetic
                    ? "bg-[#0F766E] text-white border-[#0F766E]"
                    : "bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300 border-stone-200 dark:border-slate-700 hover:border-[#0F766E]"
                )}
              >
                {lesson.language_code === "zh" ? "Pinyin" : "Phiên âm IPA"}
              </button>
              {lesson.language_code === "zh" && (
                <>
                  <button
                    type="button"
                    onClick={() => setShowSinoViet((v) => !v)}
                    className={cn(
                      "rounded-md px-2.5 py-1 text-xs font-semibold transition border",
                      showSinoViet
                        ? "bg-amber-600 text-white border-amber-600"
                        : "bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300 border-stone-200 dark:border-slate-700 hover:border-amber-500"
                    )}
                  >
                    Hán-Việt
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowStrokeOrder((v) => !v)}
                    className={cn(
                      "rounded-md px-2.5 py-1 text-xs font-semibold transition border",
                      showStrokeOrder
                        ? "bg-emerald-600 text-white border-emerald-600"
                        : "bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300 border-stone-200 dark:border-slate-700 hover:border-emerald-500"
                    )}
                  >
                    Thứ tự nét
                  </button>
                </>
              )}
              <button
                type="button"
                onClick={() => setShowMeaningVi((v) => !v)}
                className={cn(
                  "rounded-md px-2.5 py-1 text-xs font-semibold transition border",
                  showMeaningVi
                    ? "bg-slate-800 dark:bg-slate-700 text-white border-slate-800 dark:border-slate-600"
                    : "bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300 border-stone-200 dark:border-slate-700"
                )}
              >
                Nghĩa Việt
              </button>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              {listeningExamples.length > 0 && (
                <a
                  href="#lesson-listening-section"
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 px-2.5 py-1 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                >
                  <Headphones className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />
                  <span>Ví dụ Nghe ({listeningExamples.length} câu)</span>
                </a>
              )}
              {extraDrills.length > 0 && (
                <a
                  href="#lesson-extra-drills"
                  className="inline-flex items-center gap-1.5 rounded-md border border-amber-400/50 bg-amber-50 dark:bg-amber-950/40 px-2.5 py-1 text-xs font-bold text-amber-800 dark:text-amber-300 hover:border-amber-500 transition"
                >
                  <BookOpen className="h-3.5 w-3.5" />
                  <span>Luyện thêm (+{extraDrills.length} câu)</span>
                </a>
              )}
              {activeExercise && (
                <a
                  href="#lesson-quiz-section"
                  className="inline-flex items-center gap-1.5 rounded-md border border-teal-600/30 bg-teal-50 dark:bg-teal-950/40 px-3 py-1 text-xs font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 transition"
                >
                  <ClipboardCheck className="h-3.5 w-3.5" />
                  <span>
                    {lesson.is_gatekeeper
                      ? `Vào làm Bài Kiểm Tra (${totalQuestions} câu)`
                      : `Bài tập chính (${totalQuestions} câu)`}
                  </span>
                </a>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* GRAMMAR-FIRST SPOTLIGHT: Formula + Sai vs Đúng + Clickable Audio Examples */}
      {grammarSpotlight.length > 0 && activeSpotlight && (
        <section className="rounded-xl border border-teal-600/30 bg-white dark:bg-slate-900 p-5 sm:p-6 shadow-none space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 dark:border-slate-800 pb-3">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5 text-[11px] font-bold text-[#0F766E] dark:text-teal-300">
                <BookOpen className="h-3.5 w-3.5" />
                TRỌNG TÂM NGỮ PHÁP CHẶNG {lesson.unit_number ?? 1}
              </span>
              <h2 className="mt-1 text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                Công thức Cốt lõi & So sánh Lỗi hay gặp (Sai → Đúng)
              </h2>
            </div>

            <div className="flex flex-wrap items-center gap-1.5">
              {grammarSpotlight.map((gp, idx) => (
                <button
                  key={gp.id}
                  type="button"
                  onClick={() => setActiveSpotlightIdx(idx)}
                  className={cn(
                    "rounded-md border px-2.5 py-1 text-xs font-bold transition",
                    activeSpotlightIdx === idx
                      ? "bg-[#0F766E] border-[#0F766E] text-white"
                      : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                  )}
                >
                  Công thức {idx + 1}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/85 dark:bg-slate-950/70 p-4 sm:p-5 space-y-4">
            <div className="space-y-2">
              <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                {activeSpotlight.title}
              </h3>
              <div className="rounded-lg border border-teal-600/30 bg-teal-50/90 dark:bg-teal-950/40 px-3.5 py-2.5 text-sm sm:text-base font-bold font-hanzi text-[#0F766E] dark:text-teal-300">
                {activeSpotlight.formula}
              </div>
              <p className="text-xs sm:text-sm text-stone-700 dark:text-slate-300 leading-relaxed">
                {activeSpotlight.explanation_vi}
              </p>
            </div>

            {(activeSpotlight.wrong_example || activeSpotlight.right_example) && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {activeSpotlight.wrong_example && (
                  <div className="rounded-lg border border-rose-300/70 dark:border-rose-500/30 bg-rose-50/80 dark:bg-rose-950/25 p-3 space-y-1">
                    <div className="inline-flex items-center gap-1 text-[11px] font-bold text-rose-700 dark:text-rose-300">
                      <XCircle className="h-3.5 w-3.5" />
                      <span>Lỗi thường gặp (Tránh nói)</span>
                    </div>
                    <div className="text-sm font-semibold font-hanzi text-rose-900 dark:text-rose-200 line-through decoration-rose-500/70">
                      {activeSpotlight.wrong_example}
                    </div>
                  </div>
                )}

                {activeSpotlight.right_example && (
                  <div className="rounded-lg border border-emerald-400/60 dark:border-emerald-500/35 bg-emerald-50/80 dark:bg-emerald-950/25 p-3 space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-700 dark:text-emerald-300">
                        <CheckCircle2 className="h-3.5 w-3.5" />
                        <span>Câu chuẩn ngữ pháp</span>
                      </span>
                      <button
                        type="button"
                        onClick={() =>
                          speakNativeAudio(
                            activeSpotlight.right_example,
                            lesson.language_code
                          )
                        }
                        className="inline-flex h-6 w-6 items-center justify-center rounded border border-emerald-500/30 bg-white dark:bg-slate-900 text-[#0F766E] dark:text-teal-300 hover:bg-teal-50"
                        title="Nghe câu chuẩn"
                      >
                        <Volume2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                    <div className="text-base font-bold font-hanzi text-slate-900 dark:text-white">
                      {activeSpotlight.right_example}
                    </div>
                    {showPhonetic && activeSpotlight.right_pinyin && (
                      <div className="text-xs font-mono text-[#0F766E] dark:text-teal-400">
                        {activeSpotlight.right_pinyin}
                      </div>
                    )}
                    {showMeaningVi && activeSpotlight.right_meaning_vi && (
                      <div className="text-xs text-stone-600 dark:text-slate-300">
                        → {activeSpotlight.right_meaning_vi}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}

            {activeSpotlight.examples.length > 0 && (
              <div className="space-y-2">
                <div className="text-[11px] font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
                  Ví dụ áp dụng thực tế ({activeSpotlight.examples.length} câu — bấm loa để nghe)
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                  {activeSpotlight.examples.map((ex, eIdx) => (
                    <div
                      key={eIdx}
                      className="flex items-start justify-between gap-3 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3"
                    >
                      <div className="space-y-0.5 min-w-0">
                        <div className="text-base font-bold font-hanzi text-slate-900 dark:text-white">
                          {ex.hanzi}
                        </div>
                        {showPhonetic && ex.pinyin && (
                          <div className="text-xs font-mono text-[#0F766E] dark:text-teal-400">
                            {ex.pinyin}
                          </div>
                        )}
                        {showMeaningVi && ex.meaning_vi && (
                          <div className="text-xs text-stone-600 dark:text-slate-400">
                            → {ex.meaning_vi}
                          </div>
                        )}
                      </div>
                      <button
                        type="button"
                        onClick={() =>
                          speakNativeAudio(ex.hanzi, lesson.language_code)
                        }
                        className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50"
                        title="Nghe ví dụ"
                      >
                        <Volume2 className="h-4 w-4" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Listening Dialogue Examples right inside Grammar Spotlight */}
          {listeningExamples.length > 0 && (
            <div id="lesson-listening-section" className="pt-1">
              <GrammarListeningPlayer
                examples={listeningExamples}
                languageCode={lesson.language_code}
                title={`Ví dụ Nghe hội thoại ứng dụng Chặng ${lesson.unit_number ?? 1}`}
                subtitle="Luyện nghe phản xạ thực tế: hỗ trợ tốc độ 0.75x / 1.0x, Nghe toàn bộ và Ẩn chữ Hán để rèn tai."
                showListeningLabLink
              />
            </div>
          )}
        </section>
      )}

      {/* Lesson Content Blocks — Fixed Crisp Light & Dark Contrast */}
      <div className="space-y-5">
        {lesson.contents.map((block, blockIdx) => {
          const body = block.body_json as Record<string, unknown>;
          return (
            <section
              key={block.id}
              className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 shadow-none"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 dark:border-slate-800 pb-3">
                <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                  {blockIdx + 1}. {block.title}
                </h2>
                <span className="rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
                  {lesson.is_gatekeeper ? "Ôn nhanh trước khi thi" : "Kiến thức cốt lõi"}
                </span>
              </div>

              {/* Render Vocab Spotlight */}
              {Array.isArray(body.items) && (
                <div className="mt-4 space-y-4">
                  {typeof body.intro_vi === "string" && (
                    <p className="text-xs text-stone-600 dark:text-slate-400">
                      {body.intro_vi}
                    </p>
                  )}
                  <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                    {(body.items as Array<Record<string, unknown>>).map(
                      (item, idx) => (
                        <div
                          key={idx}
                          className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/75 dark:bg-slate-950/60 p-4 transition hover:border-[#0F766E]/50"
                        >
                          <div className="flex items-start justify-between gap-2">
                            <div>
                              <div className="flex flex-wrap items-center gap-2">
                                <span className="text-2xl font-bold font-hanzi text-slate-900 dark:text-white">
                                  {String(item.term)}
                                </span>
                                {showPhonetic && Boolean(item.phonetic) && (
                                  lesson.language_code === "en" ? (
                                    <IpaBadge phonetic={String(item.phonetic)} language="en" size="sm" />
                                  ) : (
                                    <span className="rounded-md border border-teal-600/25 bg-teal-50 dark:bg-teal-950/60 px-2 py-0.5 text-xs font-mono font-bold text-[#0F766E] dark:text-teal-300">
                                      {String(item.phonetic)}
                                    </span>
                                  )
                                )}
                                {showSinoViet && Boolean(item.sino_vietnamese) && (
                                  <span className="rounded-md border border-amber-500/30 bg-amber-50 dark:bg-amber-950/60 px-2 py-0.5 text-xs font-bold text-amber-800 dark:text-amber-300">
                                    Hán-Việt: {String(item.sino_vietnamese)}
                                  </span>
                                )}
                              </div>
                              <div className="mt-1 text-xs font-medium text-stone-500 dark:text-slate-400">
                                {String(item.part_of_speech)}
                                {Boolean(item.hsk3_band) &&
                                  ` • ${String(item.hsk3_band)}`}
                                {Boolean(item.hsk2_level) &&
                                  ` (${String(item.hsk2_level)})`}
                              </div>
                            </div>

                            <button
                              type="button"
                              onClick={() =>
                                speakNativeAudio(
                                  String(item.term),
                                  lesson.language_code
                                )
                              }
                              className="flex h-9 w-9 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-[#0F766E] dark:text-teal-400 transition hover:bg-teal-50"
                              title="Nghe phát âm"
                            >
                              <Volume2 className="h-4 w-4" />
                            </button>
                          </div>

                          {showMeaningVi && (
                            <p className="mt-3 text-sm font-semibold text-slate-800 dark:text-slate-200">
                              Nghĩa: {String(item.meaning_vi)}{" "}
                              <span className="font-normal text-stone-500 dark:text-slate-400">
                                ({String(item.meaning_en)})
                              </span>
                            </p>
                          )}

                          <div className="mt-2.5 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900/80 p-3 text-xs">
                            <div className="text-base font-medium text-slate-900 dark:text-slate-100 font-hanzi">
                              {String(item.example_target)}
                            </div>
                            {showPhonetic && Boolean(item.example_phonetic) && (
                              <div className="mt-1">
                                {lesson.language_code === "en" ? (
                                  <IpaBadge phonetic={String(item.example_phonetic)} language="en" size="sm" />
                                ) : (
                                  <div className="text-[#0F766E] dark:text-teal-400 font-mono text-xs">
                                    {String(item.example_phonetic)}
                                  </div>
                                )}
                              </div>
                            )}
                            {showMeaningVi && (
                              <div className="mt-0.5 text-stone-600 dark:text-slate-400">
                                → {String(item.example_vi)}
                              </div>
                            )}
                          </div>

                          {showStrokeOrder &&
                            Array.isArray(item.stroke_order_guide) && (
                              <div className="mt-2.5 rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/30 p-3 text-xs text-emerald-900 dark:text-emerald-200">
                                <div className="font-bold text-emerald-700 dark:text-emerald-300">
                                  Thứ tự nét & Gợi ý:
                                </div>
                                <ul className="mt-1 list-disc pl-4 space-y-0.5 text-emerald-800 dark:text-emerald-200/90">
                                  {(item.stroke_order_guide as string[]).map(
                                    (st, sIdx) => (
                                      <li key={sIdx}>{st}</li>
                                    )
                                  )}
                                </ul>
                              </div>
                            )}
                        </div>
                      )
                    )}
                  </div>
                </div>
              )}

              {/* Render Grammar Rules */}
              {Array.isArray(body.rules) && (
                <div className="mt-4 space-y-3.5">
                  {(body.rules as Array<Record<string, unknown>>).map(
                    (rule, rIdx) => (
                      <div
                        key={rIdx}
                        className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/60 p-4"
                      >
                        <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                          {String(rule.heading || rule.rule_name)}
                        </h3>
                        {Boolean(rule.formula) && (
                          <div className="mt-2 rounded-lg border border-teal-600/25 bg-teal-50/80 dark:bg-teal-950/30 px-3.5 py-2.5 text-sm font-semibold font-hanzi text-[#0F766E] dark:text-teal-300">
                            {String(rule.formula)}
                          </div>
                        )}
                        <p className="mt-2 text-xs sm:text-sm leading-relaxed text-stone-700 dark:text-slate-300">
                          {String(rule.explanation_vi)}
                        </p>
                        {Array.isArray(rule.examples) && (
                          <ul className="mt-2 space-y-1 text-xs font-medium text-stone-600 dark:text-slate-400">
                            {(rule.examples as string[]).map((ex, eIdx) => (
                              <li key={eIdx}>• {ex}</li>
                            ))}
                          </ul>
                        )}
                      </div>
                    )
                  )}
                </div>
              )}

              {/* Render Tone Drill Sections */}
              {Array.isArray(body.sections) && (
                <div className="mt-4 space-y-4">
                  {(body.sections as Array<Record<string, unknown>>).map(
                    (sec, sIdx) => (
                      <div
                        key={sIdx}
                        className="rounded-xl border border-teal-600/25 bg-teal-50/40 dark:bg-teal-950/20 p-4"
                      >
                        <h3 className="text-sm font-bold text-[#0F766E] dark:text-teal-200">
                          {String(sec.heading)}
                        </h3>
                        <p className="mt-1 whitespace-pre-line text-xs sm:text-sm leading-relaxed text-stone-700 dark:text-slate-300">
                          {String(sec.explanation_vi)}
                        </p>
                        {Array.isArray(sec.examples) && (
                          <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                            {(
                              sec.examples as Array<Record<string, string>>
                            ).map((ex, idx) => (
                              <div
                                key={idx}
                                className="flex items-center justify-between rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3 shadow-none"
                              >
                                <div className="text-xs">
                                  <div className="text-lg font-bold font-hanzi text-slate-900 dark:text-white">
                                    {ex.hanzi}
                                  </div>
                                  {showPhonetic && (
                                    <div className="font-semibold font-mono text-[#0F766E] dark:text-teal-400">
                                      {ex.pinyin}
                                    </div>
                                  )}
                                  {showSinoViet && (
                                    <div className="text-[11px] font-bold text-amber-700 dark:text-amber-400">
                                      Hán-Việt: {ex.sino_vietnamese}
                                    </div>
                                  )}
                                  {showMeaningVi && (
                                    <div className="text-stone-600 dark:text-slate-400">
                                      {ex.meaning_vi}
                                    </div>
                                  )}
                                </div>
                                <button
                                  type="button"
                                  onClick={() =>
                                    speakNativeAudio(
                                      ex.hanzi,
                                      lesson.language_code
                                    )
                                  }
                                  className="flex h-8 w-8 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50"
                                >
                                  <Volume2 className="h-4 w-4" />
                                </button>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )
                  )}
                </div>
              )}

              {/* Render Dialogue */}
              {Array.isArray(body.lines) && (
                <div className="mt-4 space-y-3">
                  {(body.lines as Array<Record<string, string>>).map(
                    (line, lIdx) => (
                      <div
                        key={lIdx}
                        className="flex items-start justify-between gap-4 rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/60 p-4"
                      >
                        <div className="space-y-1">
                          <div className="text-xs font-bold text-[#0F766E] dark:text-teal-400">
                            {line.speaker}
                          </div>
                          <div className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white font-hanzi leading-relaxed">
                            {line.text}
                          </div>
                          {showPhonetic && line.phonetic && (
                            <div className="mt-0.5">
                              {lesson.language_code === "en" ? (
                                <IpaBadge phonetic={line.phonetic} language="en" size="sm" />
                              ) : (
                                <div className="text-xs font-mono font-semibold text-[#0F766E] dark:text-teal-400">
                                  {line.phonetic}
                                </div>
                              )}
                            </div>
                          )}
                          {showMeaningVi && line.vi && (
                            <div className="text-xs sm:text-sm text-stone-600 dark:text-slate-400">
                              → {line.vi}
                            </div>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() =>
                            speakNativeAudio(line.text, lesson.language_code)
                          }
                          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50 transition"
                          title="Nghe câu thoại"
                        >
                          <Volume2 className="h-4 w-4" />
                        </button>
                      </div>
                    )
                  )}
                </div>
              )}

              {/* Render Theory Overview */}
              {typeof body.overview_vi === "string" && (
                <p className="mt-3 text-xs sm:text-sm leading-relaxed text-stone-700 dark:text-slate-300">
                  {body.overview_vi}
                </p>
              )}
            </section>
          );
        })}
      </div>

      {/* Interactive Practice or Milestone Checkpoint Quiz Section (Right After Grammar!) */}
      {activeExercise && (
        <section
          id="lesson-quiz-section"
          className={cn(
            "rounded-xl border bg-white dark:bg-slate-900 p-5 sm:p-7 shadow-none",
            lesson.is_gatekeeper
              ? "border-amber-400/70 dark:border-amber-500/40"
              : "border-stone-200 dark:border-slate-800"
          )}
        >
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-stone-200 dark:border-slate-800 pb-4">
            <div>
              <div
                className={cn(
                  "inline-flex items-center gap-2 rounded-md border px-2.5 py-1 text-xs font-bold",
                  lesson.is_gatekeeper
                    ? "border-amber-400/50 bg-amber-50 dark:bg-amber-950/50 text-amber-800 dark:text-amber-300"
                    : "border-teal-600/25 bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300"
                )}
              >
                {lesson.is_gatekeeper ? (
                  <Trophy className="h-4 w-4" />
                ) : (
                  <ShieldCheck className="h-4 w-4" />
                )}
                <span>
                  {lesson.is_gatekeeper
                    ? `BÀI KIỂM TRA CHẶNG • NGƯỠNG ĐẠT >= ${lesson.passing_threshold}%`
                    : `BÀI TẬP CỦNG CỐ • NGƯỠNG ĐẠT >= ${lesson.passing_threshold}%`}
                </span>
              </div>
              <h2 className="mt-2 text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
                {activeExercise.title}
              </h2>
              <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
                {activeExercise.instructions_vi}
              </p>
            </div>

            <div className="rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 px-3 py-1.5 text-xs font-bold text-slate-700 dark:text-slate-300">
              Đã chọn: {answeredCount}/{totalQuestions} câu
            </div>
          </div>

          {/* Quiz Progress Strip */}
          {totalQuestions > 0 && (
            <div className="mt-4 space-y-1.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-stone-600 dark:text-slate-400">
                <span className="font-semibold">
                  Tiến độ làm bài: {answeredCount}/{totalQuestions} câu (
                  {Math.round((answeredCount / Math.max(1, totalQuestions)) * 100)}%)
                </span>
                <span className="text-[11px]">
                  Bao gồm: Điền công thức • Xếp câu 连词成句 • Sửa lỗi • Nghe ngữ pháp
                </span>
              </div>
              <div className="h-1.5 w-full rounded bg-stone-200 dark:bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-[#0F766E] transition-all duration-300"
                  style={{
                    width: `${Math.round(
                      (answeredCount / Math.max(1, totalQuestions)) * 100
                    )}%`,
                  }}
                />
              </div>
            </div>
          )}

          {/* Questions List */}
          <div className="mt-5 space-y-4">
            {activeExercise.questions.map((q, idx) => {
              const options = q.prompt_json.options || [];
              const wordBank = Array.isArray(q.prompt_json.word_bank)
                ? q.prompt_json.word_bank
                : [];
              const hasWordBank = wordBank.length > 0;
              const grammarPattern =
                typeof q.prompt_json.grammar_pattern === "string"
                  ? q.prompt_json.grammar_pattern
                  : "";
              const sentenceTemplate =
                typeof q.prompt_json.sentence_template === "string"
                  ? q.prompt_json.sentence_template
                  : "";
              const audioText =
                typeof q.prompt_json.audio_text === "string"
                  ? q.prompt_json.audio_text
                  : "";
              const endingPunct =
                typeof q.prompt_json.ending_punct === "string"
                  ? q.prompt_json.ending_punct
                  : "。";
              const pinyinHint =
                typeof q.prompt_json.pinyin_hint === "string"
                  ? q.prompt_json.pinyin_hint
                  : "";
              const subtype =
                typeof q.prompt_json.exercise_subtype === "string"
                  ? q.prompt_json.exercise_subtype
                  : undefined;

              const currentVal = selectedAnswers[q.id] || "";
              const pickedIndices = reorderTileOrder[q.id] || [];
              const badgeLabel = getQuestionTypeBadge(
                q.question_type,
                subtype,
                hasWordBank,
                Boolean(audioText)
              );

              return (
                <div
                  key={q.id}
                  className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/75 dark:bg-slate-950/60 p-4 sm:p-5 space-y-3"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-xs font-bold uppercase tracking-wider text-[#0F766E] dark:text-teal-400">
                        Câu {idx + 1}/{totalQuestions}
                      </span>
                      <span
                        className={cn(
                          "rounded px-2 py-0.5 text-[10px] font-bold border",
                          hasWordBank
                            ? "border-teal-600/30 bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-300"
                            : subtype === "error_fix"
                            ? "border-rose-400/40 bg-rose-50 dark:bg-rose-950/30 text-rose-700 dark:text-rose-300"
                            : "border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-stone-600 dark:text-slate-300"
                        )}
                      >
                        {badgeLabel}
                      </span>
                      {grammarPattern && (
                        <span className="rounded bg-amber-50 dark:bg-amber-950/40 border border-amber-400/40 px-2 py-0.5 text-[10px] font-bold text-amber-800 dark:text-amber-300 font-hanzi">
                          Cấu trúc: {grammarPattern}
                        </span>
                      )}
                    </div>
                    <span className="text-xs font-semibold text-stone-500 dark:text-slate-400">
                      {q.points} điểm
                    </span>
                  </div>

                  {/* Inline Audio Bar when audio_text is present */}
                  {audioText && (
                    <div className="flex flex-wrap items-center gap-2 rounded-lg border border-teal-600/25 bg-teal-50/70 dark:bg-teal-950/30 px-3 py-2">
                      <button
                        type="button"
                        onClick={() =>
                          speakNativeAudio(audioText, lesson.language_code, {
                            rate: 1.0,
                          })
                        }
                        className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
                      >
                        <Volume2 className="h-3.5 w-3.5" />
                        <span>Nghe câu mẫu (1.0x)</span>
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          speakNativeAudio(audioText, lesson.language_code, {
                            rate: 0.75,
                          })
                        }
                        className="inline-flex items-center gap-1 rounded-md border border-teal-600/35 bg-white dark:bg-slate-900 px-2.5 py-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-50 transition"
                      >
                        <Headphones className="h-3.5 w-3.5" />
                        <span>Nghe chậm (0.75x)</span>
                      </button>
                    </div>
                  )}

                  <p className="text-sm sm:text-base font-semibold text-slate-900 dark:text-white whitespace-pre-line font-hanzi leading-relaxed">
                    {q.prompt_json.question || q.prompt_json.prompt}
                  </p>

                  {/* Live Fill-in-the-Blank Sentence Template */}
                  {sentenceTemplate && (
                    <div className="rounded-lg border border-teal-600/25 bg-white dark:bg-slate-900 px-4 py-3 text-base sm:text-lg font-bold font-hanzi text-slate-900 dark:text-white">
                      {currentVal
                        ? sentenceTemplate
                            .split("___")
                            .map((part, pIdx, arr) => {
                              const partsVal = currentVal.includes(" / ")
                                ? currentVal.split(" / ")
                                : [currentVal];
                              const fillText =
                                partsVal[pIdx] ?? partsVal[partsVal.length - 1];
                              return (
                                <React.Fragment key={pIdx}>
                                  {part}
                                  {pIdx < arr.length - 1 && (
                                    <span className="mx-1 inline-block rounded border border-[#0F766E] bg-teal-50 dark:bg-teal-950/60 px-2 py-0.5 text-[#0F766E] dark:text-teal-300">
                                      {fillText}
                                    </span>
                                  )}
                                </React.Fragment>
                              );
                            })
                        : sentenceTemplate}
                    </div>
                  )}

                  {/* Interactive Tap-to-Build Sentence Reorder (连词成句) */}
                  {hasWordBank ? (
                    <div className="space-y-3">
                      {/* Assembled Sentence Drop Box */}
                      <div className="rounded-lg border-2 border-dashed border-teal-600/40 bg-white dark:bg-slate-900 p-3.5 min-h-[58px] space-y-2">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-[11px] font-semibold text-stone-500 dark:text-slate-400">
                            Câu bạn đang ghép (bấm vào từ để bỏ chọn):
                          </span>
                          <div className="flex items-center gap-2">
                            {pinyinHint && (
                              <button
                                type="button"
                                onClick={() =>
                                  setShownPinyinHints((prev) => ({
                                    ...prev,
                                    [q.id]: !prev[q.id],
                                  }))
                                }
                                className="text-[11px] font-semibold text-[#0F766E] dark:text-teal-400 hover:underline"
                              >
                                {shownPinyinHints[q.id]
                                  ? "Ẩn Pinyin"
                                  : "Gợi ý Pinyin"}
                              </button>
                            )}
                            {pickedIndices.length > 0 && (
                              <button
                                type="button"
                                onClick={() => {
                                  setReorderTileOrder((prev) => ({
                                    ...prev,
                                    [q.id]: [],
                                  }));
                                  setSelectedAnswers((prev) => ({
                                    ...prev,
                                    [q.id]: "",
                                  }));
                                }}
                                className="inline-flex items-center gap-1 text-[11px] font-semibold text-rose-600 dark:text-rose-400 hover:underline"
                              >
                                <RotateCcw className="h-3 w-3" />
                                Xóa xếp lại
                              </button>
                            )}
                          </div>
                        </div>

                        {shownPinyinHints[q.id] && pinyinHint && (
                          <div className="text-xs font-mono text-[#0F766E] dark:text-teal-400 bg-teal-50/60 dark:bg-teal-950/30 rounded px-2.5 py-1">
                            {pinyinHint}
                          </div>
                        )}

                        {pickedIndices.length === 0 ? (
                          <div className="text-xs text-stone-400 dark:text-slate-500 italic py-1">
                            Bấm lần lượt từng mảnh từ bên dưới để xếp thành câu chuẩn...
                          </div>
                        ) : (
                          <div className="flex flex-wrap items-center gap-1.5">
                            {pickedIndices.map((tileIdx, pos) => (
                              <button
                                key={`${tileIdx}-${pos}`}
                                type="button"
                                onClick={() => {
                                  const nextOrder = pickedIndices.filter(
                                    (_, i) => i !== pos
                                  );
                                  setReorderTileOrder((prev) => ({
                                    ...prev,
                                    [q.id]: nextOrder,
                                  }));
                                  setSelectedAnswers((prev) => ({
                                    ...prev,
                                    [q.id]: nextOrder
                                      .map((i) => wordBank[i])
                                      .join(""),
                                  }));
                                }}
                                className="rounded-md border border-[#0F766E] bg-teal-50 dark:bg-teal-950/60 px-3 py-1.5 text-sm sm:text-base font-bold font-hanzi text-[#0F766E] dark:text-teal-200 hover:bg-rose-50 hover:border-rose-400 hover:text-rose-700 transition"
                                title="Bấm để bỏ từ này"
                              >
                                {wordBank[tileIdx]}
                              </button>
                            ))}
                            <span className="text-base font-bold font-hanzi text-stone-500 dark:text-slate-400 pl-0.5">
                              {endingPunct}
                            </span>
                          </div>
                        )}
                      </div>

                      {/* Word Tiles Bank */}
                      <div className="flex flex-wrap items-center gap-2">
                        {wordBank.map((chunk, tileIdx) => {
                          const isUsed = pickedIndices.includes(tileIdx);
                          return (
                            <button
                              key={`${chunk}-${tileIdx}`}
                              type="button"
                              disabled={isUsed}
                              onClick={() => {
                                const nextOrder = [...pickedIndices, tileIdx];
                                setReorderTileOrder((prev) => ({
                                  ...prev,
                                  [q.id]: nextOrder,
                                }));
                                setSelectedAnswers((prev) => ({
                                  ...prev,
                                  [q.id]: nextOrder
                                    .map((i) => wordBank[i])
                                    .join(""),
                                }));
                              }}
                              className={cn(
                                "rounded-md border px-3.5 py-2 text-sm sm:text-base font-bold font-hanzi transition",
                                isUsed
                                  ? "border-stone-200 dark:border-slate-800 bg-stone-100 dark:bg-slate-900/50 text-stone-400 dark:text-slate-600 cursor-not-allowed"
                                  : "border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-900 dark:text-white hover:border-[#0F766E] hover:bg-teal-50/70"
                              )}
                            >
                              {chunk}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  ) : (
                    <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                      {options.map((opt, optIdx) => {
                        const letter = String.fromCharCode(65 + optIdx);
                        const isSelected = currentVal === opt;
                        return (
                          <button
                            key={`${q.id}-${opt}`}
                            type="button"
                            onClick={() =>
                              setSelectedAnswers((prev) => ({
                                ...prev,
                                [q.id]: opt,
                              }))
                            }
                            className={cn(
                              "flex items-start gap-2 rounded-md border p-3.5 text-left text-xs sm:text-sm font-semibold font-hanzi transition-all",
                              isSelected
                                ? "border-[#0F766E] bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-200 ring-1 ring-[#0F766E]"
                                : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]/50"
                            )}
                          >
                            <span
                              className={cn(
                                "inline-flex h-5 w-5 shrink-0 items-center justify-center rounded border text-[11px] font-sans font-bold mt-0.5",
                                isSelected
                                  ? "border-[#0F766E] bg-[#0F766E] text-white"
                                  : "border-stone-300 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-stone-600 dark:text-slate-300"
                              )}
                            >
                              {letter}
                            </span>
                            <span className="min-w-0 break-words">{opt}</span>
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-stone-500 dark:text-slate-400">
              {answeredCount < totalQuestions
                ? `Còn ${totalQuestions - answeredCount} câu chưa chọn đáp án.`
                : "Bạn đã chọn đủ tất cả câu hỏi — sẵn sàng nộp bài!"}
            </span>
            <button
              type="button"
              disabled={submitting}
              onClick={() => void handleSubmitQuiz()}
              className="inline-flex items-center gap-2 rounded-md bg-[#0F766E] hover:bg-teal-800 px-6 py-2.5 text-sm font-bold text-white shadow-none transition disabled:opacity-50"
            >
              <ClipboardCheck className="h-4 w-4" />
              <span>
                {submitting
                  ? "Đang chấm điểm..."
                  : lesson.is_gatekeeper
                  ? "Nộp Bài Kiểm Tra Chặng"
                  : "Nộp bài & Hoàn thành"}
              </span>
            </button>
          </div>

          {/* Grading Result & Adaptive Remediation */}
          {gradingResult && (
            <div className="mt-7 space-y-5 border-t border-stone-200 dark:border-slate-800 pt-6">
              <div
                className={cn(
                  "rounded-xl border p-5 sm:p-6",
                  gradingResult.passed
                    ? "border-emerald-500/40 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-900 dark:text-emerald-200"
                    : "border-rose-400/50 bg-rose-50 dark:bg-rose-950/40 text-rose-900 dark:text-rose-200"
                )}
              >
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div className="flex items-start gap-3">
                    {gradingResult.passed ? (
                      lesson.is_gatekeeper ? (
                        <Trophy className="h-8 w-8 text-amber-600 dark:text-amber-400 shrink-0" />
                      ) : (
                        <CheckCircle2 className="h-8 w-8 text-emerald-600 dark:text-emerald-400 shrink-0" />
                      )
                    ) : (
                      <AlertTriangle className="h-8 w-8 text-rose-600 dark:text-rose-400 shrink-0" />
                    )}
                    <div>
                      <h3 className="text-lg font-extrabold text-slate-900 dark:text-white">
                        {gradingResult.passed
                          ? `${lesson.is_gatekeeper ? "VƯỢT MỐC CHẶNG" : "HOÀN THÀNH"}: ${gradingResult.score_percent}% (+${gradingResult.xp_awarded} XP)`
                          : `CHƯA ĐẠT: ${gradingResult.score_percent}% (Cần >= ${gradingResult.passing_threshold}%)`}
                      </h3>
                      <p className="mt-1 text-xs sm:text-sm text-stone-700 dark:text-slate-300 leading-relaxed">
                        {gradingResult.ai_diagnostic_summary_vi}
                      </p>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    {!gradingResult.passed && (
                      <button
                        type="button"
                        onClick={handleRetryQuiz}
                        className="inline-flex items-center gap-1.5 rounded-md border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-2 text-xs font-bold text-slate-800 dark:text-slate-200 hover:border-[#0F766E] transition"
                      >
                        <RotateCcw className="h-3.5 w-3.5" />
                        <span>Làm lại ngay</span>
                      </button>
                    )}

                    {gradingResult.passed &&
                      gradingResult.unlocked_next_lesson_id && (
                        <Link
                          href={`/lesson?id=${gradingResult.unlocked_next_lesson_id}`}
                          className="inline-flex items-center gap-2 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2.5 text-xs font-bold text-white transition"
                        >
                          <span>
                            Tiếp theo:{" "}
                            {gradingResult.unlocked_next_lesson_title ||
                              "Bước tiếp theo"}
                          </span>
                          <ArrowRight className="h-4 w-4" />
                        </Link>
                      )}
                  </div>
                </div>
              </div>

              {/* Per-question explanation */}
              <div className="space-y-2.5">
                <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                  Giải thích chi tiết từng câu:
                </h4>
                {gradingResult.question_feedbacks.map((fb) => (
                  <div
                    key={fb.question_id}
                    className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/70 p-4 text-xs"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="font-semibold text-slate-900 dark:text-slate-200 font-hanzi">
                        {fb.question_prompt}
                      </span>
                      <span
                        className={cn(
                          "inline-flex items-center gap-1 font-bold shrink-0",
                          fb.is_correct
                            ? "text-emerald-700 dark:text-emerald-400"
                            : "text-rose-600 dark:text-rose-400"
                        )}
                      >
                        {fb.is_correct ? (
                          <>
                            <CheckCircle2 className="h-4 w-4" /> Đúng
                          </>
                        ) : (
                          <>
                            <XCircle className="h-4 w-4" /> Sai
                          </>
                        )}
                      </span>
                    </div>
                    <div className="mt-1.5 text-stone-600 dark:text-slate-400">
                      • Bạn chọn:{" "}
                      <strong className="text-slate-900 dark:text-white">
                        {fb.user_answer}
                      </strong>{" "}
                      | Đáp án:{" "}
                      <strong className="text-emerald-700 dark:text-emerald-400">
                        {fb.correct_answer}
                      </strong>
                    </div>
                    <div className="mt-1 text-stone-700 dark:text-slate-300">
                      Giải thích: {fb.explanation_vi}
                    </div>
                  </div>
                ))}
              </div>

              {/* AI-Generated Remedial Drills when < 80% */}
              {!gradingResult.passed &&
                gradingResult.remedial_drills.length > 0 && (
                  <div className="rounded-xl border border-amber-400/50 bg-amber-50 dark:bg-amber-950/30 p-5 sm:p-6 shadow-none">
                    <div className="flex items-center gap-2 text-amber-800 dark:text-amber-300">
                      <BookOpen className="h-5 w-5 text-amber-600 dark:text-amber-400" />
                      <h4 className="text-base font-extrabold text-slate-900 dark:text-white">
                        Bài Bổ Trợ Tức Thì cho phần bạn vừa nhầm
                      </h4>
                    </div>
                    <p className="mt-1 text-xs text-amber-900/80 dark:text-amber-200/80">
                      Ôn nhanh quy tắc và làm thử các câu củng cố này trước khi thi lại:
                    </p>

                    <div className="mt-4 space-y-4">
                      {gradingResult.remedial_drills.map((drill) => {
                        const chosen = remedialAnswers[drill.skill_tag] || "";
                        const isRight = chosen === drill.correct_answer;
                        return (
                          <div
                            key={drill.skill_tag}
                            className="rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-none"
                          >
                            <h5 className="text-sm font-bold text-slate-900 dark:text-white">
                              {drill.title_vi}
                            </h5>
                            <p className="mt-1.5 rounded-md border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 p-3 text-xs leading-relaxed text-stone-700 dark:text-slate-300">
                              <strong>Quy tắc:</strong>{" "}
                              {drill.grammar_or_phonetic_rule_vi}
                            </p>

                            <p className="mt-3 text-xs font-bold text-slate-800 dark:text-slate-200">
                              Câu hỏi củng cố: {drill.practice_question}
                            </p>
                            <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
                              {drill.options.map((opt) => (
                                <button
                                  key={opt}
                                  type="button"
                                  onClick={() =>
                                    setRemedialAnswers((prev) => ({
                                      ...prev,
                                      [drill.skill_tag]: opt,
                                    }))
                                  }
                                  className={cn(
                                    "rounded-md border p-2.5 text-left text-xs font-semibold transition",
                                    chosen === opt
                                      ? isRight
                                        ? "border-emerald-500 bg-emerald-50 dark:bg-emerald-950/50 text-emerald-800 dark:text-emerald-200"
                                        : "border-rose-500 bg-rose-50 dark:bg-rose-950/50 text-rose-800 dark:text-rose-200"
                                      : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                                  )}
                                >
                                  {opt}
                                </button>
                              ))}
                            </div>
                            {chosen && (
                              <div
                                className={cn(
                                  "mt-2 rounded-md p-2.5 text-xs font-medium border",
                                  isRight
                                    ? "border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300"
                                    : "border-rose-500/30 bg-rose-50 dark:bg-rose-950/40 text-rose-800 dark:text-rose-300"
                                )}
                              >
                                {isRight ? "Chính xác! " : "Chưa đúng. "}
                                {drill.explanation_vi}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
            </div>
          )}
        </section>
      )}

      {/* Extra Interactive Grammar & Audio Listening Practice Bank (7 Instant-Graded Drills!) */}
      {extraDrills.length > 0 && (
        <section
          id="lesson-extra-drills"
          className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 shadow-none space-y-4"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 dark:border-slate-800 pb-3">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded bg-amber-50 dark:bg-amber-950/40 border border-amber-400/40 px-2 py-0.5 text-[11px] font-bold text-amber-800 dark:text-amber-300">
                <Headphones className="h-3.5 w-3.5" />
                LUYỆN TẬP THÊM NGỮ PHÁP & NGHE CHẶNG {lesson.unit_number ?? 1}
              </span>
              <h2 className="mt-1 text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                Kho bài tập thực hành nhanh ({extraDrills.length} câu chấm tức thì — gồm câu luyện nghe)
              </h2>
              <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
                Luyện thoải mái không giới hạn số lần để nhớ chắc mẫu câu trước hoặc sau khi nộp bài chính thức.
              </p>
            </div>
          </div>

          <GrammarQuickDrillsPanel
            drills={extraDrills}
            languageCode={lesson.language_code}
            eyebrow={`Bộ bài tập mở rộng Chặng ${lesson.unit_number ?? 1}`}
            footerCtaHref="/listening"
            footerCtaLabel="Luyện nghe thêm (35 bài HSK 1–6)"
          />
        </section>
      )}

      {/* Collapsible Supporting Vocabulary Drawer (Tucked cleanly below Grammar Practice!) */}
      {!lesson.is_gatekeeper &&
        lesson.vocabulary_items &&
        lesson.vocabulary_items.length > 0 && (
          <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
            <button
              type="button"
              onClick={() => setShowVocabDrawer((v) => !v)}
              className="w-full px-5 py-4 flex items-center justify-between gap-3 text-left hover:bg-stone-50 dark:hover:bg-slate-800/50 transition"
            >
              <div className="flex items-center gap-2.5">
                <BookOpen className="h-4 w-4 text-[#0F766E] dark:text-teal-400 shrink-0" />
                <div>
                  <div className="text-sm font-bold text-slate-900 dark:text-white">
                    Từ vựng bổ trợ để ghép mẫu câu ({lesson.vocabulary_items.length} từ)
                  </div>
                  <div className="text-xs text-stone-500 dark:text-slate-400">
                    Bấm để mở rộng danh sách từ vựng kèm Pinyin, Hán-Việt và ví dụ áp dụng
                  </div>
                </div>
              </div>
              {showVocabDrawer ? (
                <ChevronUp className="h-4 w-4 text-stone-500 shrink-0" />
              ) : (
                <ChevronDown className="h-4 w-4 text-stone-500 shrink-0" />
              )}
            </button>

            {showVocabDrawer && (
              <div className="px-5 pb-5 pt-3 border-t border-stone-200 dark:border-slate-800 space-y-4">
                <div className="flex justify-end">
                  <Link
                    href={`/vocabulary?tab=flashcard&level=${encodeURIComponent(practiceLevel)}`}
                    className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 px-3 py-1.5 text-xs font-semibold text-[#0F766E] dark:text-teal-300 hover:border-[#0F766E] transition"
                  >
                    <span>Ôn Flashcard chặng này</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                  {lesson.vocabulary_items.map((v) => {
                    const strokes =
                      typeof v.metadata?.strokes === "number" ? v.metadata.strokes : null;
                    return (
                      <div
                        key={v.id}
                        className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/60 p-3.5 space-y-1.5"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span className="text-xl font-bold font-hanzi text-slate-900 dark:text-white">
                                {v.term}
                              </span>
                              {strokes && strokes > 0 && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded bg-stone-200/70 dark:bg-slate-800 text-stone-600 dark:text-slate-300 font-medium">
                                  {strokes} nét
                                </span>
                              )}
                            </div>
                            {showPhonetic && v.phonetic && (
                              <div className="text-xs font-mono font-semibold text-[#0F766E] dark:text-teal-400">
                                {v.phonetic}
                              </div>
                            )}
                            {showSinoViet && v.sino_vietnamese && (
                              <div className="text-[11px] font-bold text-amber-700 dark:text-amber-300">
                                Hán-Việt: {v.sino_vietnamese}
                              </div>
                            )}
                          </div>
                          <button
                            type="button"
                            onClick={() =>
                              speakNativeAudio(v.term, lesson.language_code)
                            }
                            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50 transition"
                            title="Nghe phát âm"
                          >
                            <Volume2 className="h-3.5 w-3.5" />
                          </button>
                        </div>
                        {showMeaningVi && (
                          <div className="text-xs text-slate-800 dark:text-slate-200 font-medium">
                            {v.meaning_vi}
                          </div>
                        )}
                        {v.example_target && (
                          <div className="text-xs text-stone-600 dark:text-slate-400 border-t border-stone-200/70 dark:border-slate-800 pt-1.5 font-hanzi line-clamp-2">
                            {v.example_target}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </section>
        )}
    </div>
  );
}
