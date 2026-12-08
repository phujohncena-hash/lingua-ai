"use client";

import React, { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Award,
  BookMarked,
  BookOpen,
  CheckCircle2,
  Clock,
  Eye,
  EyeOff,
  FileCheck,
  Filter,
  GraduationCap,
  Headphones,
  History,
  Lightbulb,
  Mic,
  Play,
  RotateCcw,
  Table,
  Volume2,
  XCircle,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import {
  ExamCenterOverviewResponse,
  ExamQuestionItem,
  MockTestSpec,
  SubmitMockTestResponse,
} from "@/types";
import { speakNativeAudio, stopNativeAudio } from "@/lib/utils";

type StudyMode = "exam" | "coaching";
type ReviewFilter = "all" | "wrong" | "correct";

export default function ExamPreparationCenterPage() {
  const { activeLanguage, isLoadingAuth, refreshUser } = useApp();
  const [overview, setOverview] = useState<ExamCenterOverviewResponse | null>(
    null
  );
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");
  const [selectedTest, setSelectedTest] = useState<MockTestSpec | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  // Study Mode: Timed Exam vs Instant Question-by-Question Coaching
  const [studyMode, setStudyMode] = useState<StudyMode>("coaching");
  const [revealedQuestions, setRevealedQuestions] = useState<
    Record<string, boolean>
  >({});
  const [shownScripts, setShownScripts] = useState<Record<string, boolean>>({});
  const [reviewFilter, setReviewFilter] = useState<ReviewFilter>("all");

  // Timed Mock Test Simulator State
  const [timerRunning, setTimerRunning] = useState<boolean>(false);
  const [elapsedSeconds, setElapsedSeconds] = useState<number>(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [examResult, setExamResult] = useState<SubmitMockTestResponse | null>(
    null
  );
  const [showHskMapping, setShowHskMapping] = useState<boolean>(false);

  const loadOverview = async (
    keepSelectedCode?: string,
    preserveCurrentTestOptions = false
  ) => {
    if (!preserveCurrentTestOptions) {
      setLoading(true);
    }
    try {
      const res = await apiClient.getExamCenterOverview(activeLanguage);
      setOverview(res);
      if (preserveCurrentTestOptions) {
        return;
      }
      if (res.mock_tests.length > 0) {
        const params =
          typeof window !== "undefined"
            ? new URLSearchParams(window.location.search)
            : null;
        const urlCode = params?.get("code") || "";
        const targetCode = keepSelectedCode || urlCode;
        const matched = targetCode
          ? res.mock_tests.find((t) => t.exam_code === targetCode)
          : null;
        if (matched) {
          setSelectedTest(matched);
          if (matched.exam_category) {
            setSelectedCategory(matched.exam_category);
          }
        } else {
          setSelectedTest(res.mock_tests[0]);
        }
      } else {
        setSelectedTest(null);
      }
    } finally {
      if (!preserveCurrentTestOptions) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    if (isLoadingAuth) return;
    stopNativeAudio();
    setSelectedCategory("ALL");
    setExamResult(null);
    setAnswers({});
    setRevealedQuestions({});
    setReviewFilter("all");
    setElapsedSeconds(0);
    setTimerRunning(false);
    void loadOverview();
    return () => {
      stopNativeAudio();
    };
  }, [activeLanguage, isLoadingAuth]); // eslint-disable-line react-hooks/exhaustive-deps

  // Countdown / Elapsed Timer for Timed Mock Test
  useEffect(() => {
    if (!timerRunning) return;
    const id = window.setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => window.clearInterval(id);
  }, [timerRunning]);

  const categories = useMemo(() => {
    if (!overview) return ["ALL"];
    const unique = Array.from(
      new Set(
        overview.mock_tests
          .map((m) => m.exam_category)
          .filter((c): c is string => Boolean(c))
      )
    );
    return ["ALL", ...unique];
  }, [overview]);

  const filteredTests = useMemo(() => {
    if (!overview) return [];
    if (selectedCategory === "ALL") return overview.mock_tests;
    return overview.mock_tests.filter(
      (m) => m.exam_category === selectedCategory
    );
  }, [overview, selectedCategory]);

  const formatTimer = (totalSec: number) => {
    const mins = Math.floor(totalSec / 60);
    const secs = totalSec % 60;
    return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  };

  const speakTranscript = (text: string, rate = 1.0) => {
    speakNativeAudio(text, activeLanguage, { rate });
  };

  const resetCurrentTestState = (nextTest: MockTestSpec) => {
    stopNativeAudio();
    setSelectedTest(nextTest);
    setAnswers({});
    setExamResult(null);
    setRevealedQuestions({});
    setShownScripts({});
    setReviewFilter("all");
    setElapsedSeconds(0);
    setTimerRunning(false);
  };

  const handleAutoFillMock = () => {
    if (!selectedTest) return;
    const autoAns: Record<string, string> = {};
    selectedTest.sections.forEach((sec) => {
      sec.questions.forEach((q) => {
        autoAns[q.question_id] = q.correct_answer;
      });
    });
    setAnswers(autoAns);
    if (!timerRunning) setTimerRunning(true);
  };

  const handleRevealAllKeys = () => {
    if (!selectedTest) return;
    const all: Record<string, boolean> = {};
    selectedTest.sections.forEach((sec) => {
      sec.questions.forEach((q) => {
        all[q.question_id] = true;
      });
    });
    setRevealedQuestions(all);
  };

  const handleRetryWrongQuestions = () => {
    if (!selectedTest) return;
    const kept: Record<string, string> = {};
    const keptReveal: Record<string, boolean> = {};
    selectedTest.sections.forEach((sec) => {
      sec.questions.forEach((q) => {
        if (answers[q.question_id] === q.correct_answer) {
          kept[q.question_id] = answers[q.question_id];
          keptReveal[q.question_id] = true;
        }
      });
    });
    setAnswers(kept);
    setRevealedQuestions(keptReveal);
    setExamResult(null);
    setReviewFilter("all");
  };

  const handleSubmitMockTest = async () => {
    if (!selectedTest) return;
    setSubmitting(true);
    setTimerRunning(false);
    try {
      const res = await apiClient.submitMockTest({
        mock_test_id: selectedTest.mock_test_id,
        duration_seconds: Math.max(60, elapsedSeconds || 320),
        answers,
      });
      setExamResult(res);
      // Automatically reveal all inline detailed answer keys upon submission
      handleRevealAllKeys();
      // Refresh attempt history without re-shuffling the currently displayed options
      await loadOverview(selectedTest.exam_code, true);
      await refreshUser();
    } finally {
      setSubmitting(false);
    }
  };

  const isQuestionRevealed = (qId: string) =>
    Boolean(examResult) || Boolean(revealedQuestions[qId]);

  const shouldShowQuestion = (q: ExamQuestionItem) => {
    if (reviewFilter === "all") return true;
    const userAns = answers[q.question_id];
    const isCorrect = userAns === q.correct_answer;
    if (reviewFilter === "wrong") return !isCorrect;
    return isCorrect;
  };

  if (loading || !overview) {
    return (
      <div className="p-5 sm:p-8 space-y-5">
        <div className="h-28 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
        <div className="h-96 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
      </div>
    );
  }

  const remainingSeconds = selectedTest
    ? Math.max(0, selectedTest.duration_minutes * 60 - elapsedSeconds)
    : 0;

  const answeredCount = selectedTest
    ? selectedTest.sections.reduce(
        (acc, sec) =>
          acc + sec.questions.filter((q) => Boolean(answers[q.question_id])).length,
        0
      )
    : 0;

  const wrongCount = selectedTest
    ? selectedTest.sections.reduce(
        (acc, sec) =>
          acc +
          sec.questions.filter(
            (q) => answers[q.question_id] !== q.correct_answer
          ).length,
        0
      )
    : 0;

  return (
    <div className="p-5 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 sm:p-6 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 shadow-none">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-md bg-teal-50 dark:bg-teal-950/40 border border-teal-600/25 text-[#0F766E] dark:text-teal-400 text-xs font-semibold">
            <GraduationCap className="w-3.5 h-3.5" />
            Kho đề chuẩn quốc tế & Chữa bài 4 lớp chi tiết
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
            {activeLanguage === "zh"
              ? "Trung Tâm Luyện Đề & Chữa Bài Tiếng Trung (HSK 2.0 / 3.0 / 4–6 & HSKK)"
              : "Trung Tâm Luyện Đề & Chữa Bài Tiếng Anh (ETS TOEIC, Cambridge IELTS & Murphy)"}
          </h1>
          <p className="text-xs sm:text-sm text-stone-600 dark:text-slate-400 max-w-3xl">
            {activeLanguage === "zh"
              ? "Biên soạn từ khung đề Hanban/CTI, Giáo trình chuẩn HSK (Jiang Liping) và AllSet Chinese Grammar Wiki. Mỗi câu có giải thích, công thức ngữ pháp, phân tích bẫy đáp án nhiễu và mẹo phòng thi."
              : "Biên soạn theo chuẩn ETS TOEIC 2024–2025, Cambridge IELTS 18–19, Raymond Murphy (English Grammar in Use), Oxford Usage & BBC Learning English kèm chữa chi tiết từng đáp án."}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          {activeLanguage === "zh" && (
            <button
              onClick={() => setShowHskMapping(!showHskMapping)}
              className="px-3.5 py-2 rounded-lg bg-stone-50 hover:bg-stone-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 border border-stone-200 dark:border-slate-700 text-xs font-semibold transition flex items-center gap-2"
            >
              <Table className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
              {showHskMapping
                ? "Ẩn bảng đối chiếu HSK 3.0 ↔ 2.0"
                : "Xem đối chiếu HSK 3.0 ↔ 2.0"}
            </button>
          )}
          <Link
            href="/speaking"
            className="px-3.5 py-2 rounded-lg bg-[#0F766E] hover:bg-teal-800 text-white text-xs font-bold transition flex items-center gap-1.5"
          >
            <Mic className="w-3.5 h-3.5" />
            Sang Phòng Luyện Nói AI
          </Link>
        </div>
      </div>

      {/* HSK 3.0 vs HSK 2.0 Cross-Reference Mapping Table */}
      {activeLanguage === "zh" && showHskMapping && (
        <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-3 overflow-x-auto shadow-none">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-sm font-bold text-[#0F766E] dark:text-teal-400 uppercase tracking-wider flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              Bảng Quy Chiếu Chuẩn HSK 3.0 (3 Giai Đoạn – 9 Cấp) ↔ HSK 2.0 (6 Cấp) & HSKK
            </h2>
            <span className="text-xs text-stone-500 dark:text-slate-400">
              Nguồn: Chuẩn Quốc tế GF0025-2021 (Hanban/CTI)
            </span>
          </div>

          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-stone-200 dark:border-slate-800 text-stone-500 dark:text-slate-400">
                <th className="py-2.5 px-3">Giai đoạn HSK 3.0</th>
                <th className="py-2.5 px-3">Cấp độ HSK 3.0</th>
                <th className="py-2.5 px-3">Quy chiếu HSK 2.0</th>
                <th className="py-2.5 px-3">HSKK Speaking</th>
                <th className="py-2.5 px-3">Âm tiết / Chữ Hán</th>
                <th className="py-2.5 px-3">Từ vựng HSK 3.0 vs 2.0</th>
                <th className="py-2.5 px-3">Điểm khác biệt cốt lõi</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-200/60 dark:divide-slate-800/70 text-slate-700 dark:text-slate-200">
              {overview.hsk_cross_reference_table.map((row) => (
                <tr
                  key={row.hsk3_band}
                  className="hover:bg-stone-50 dark:hover:bg-slate-800/40"
                >
                  <td className="py-2.5 px-3 font-semibold text-[#0F766E] dark:text-teal-300">
                    {row.hsk3_stage}
                  </td>
                  <td className="py-2.5 px-3 font-bold text-slate-900 dark:text-white">
                    {row.hsk3_band}
                  </td>
                  <td className="py-2.5 px-3 text-amber-700 dark:text-amber-300 font-semibold">
                    {row.hsk2_equivalent}
                  </td>
                  <td className="py-2.5 px-3 text-emerald-700 dark:text-emerald-300">
                    {row.hskk_speaking}
                  </td>
                  <td className="py-2.5 px-3 font-mono">
                    {row.hsk3_syllables} âm • {row.hsk3_hanzi_chars} chữ
                  </td>
                  <td className="py-2.5 px-3">
                    <span className="font-bold text-teal-800 dark:text-sky-300">
                      {row.hsk3_vocab_words} từ
                    </span>
                    <span className="text-stone-500 dark:text-slate-400 block text-[11px]">
                      (HSK 2.0: {row.hsk2_vocab_words})
                    </span>
                  </td>
                  <td className="py-2.5 px-3 text-stone-600 dark:text-slate-300 max-w-xs leading-relaxed">
                    {row.key_differences_vi}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Category Filter Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1 text-xs font-bold text-stone-500 dark:text-slate-400 mr-1">
            <Filter className="w-3.5 h-3.5" />
            Lọc dạng đề:
          </span>
          {categories.map((cat) => {
            const count =
              cat === "ALL"
                ? overview.mock_tests.length
                : overview.mock_tests.filter((m) => m.exam_category === cat)
                    .length;
            const active = selectedCategory === cat;
            return (
              <button
                key={cat}
                onClick={() => {
                  setSelectedCategory(cat);
                  const nextList =
                    cat === "ALL"
                      ? overview.mock_tests
                      : overview.mock_tests.filter(
                          (m) => m.exam_category === cat
                        );
                  if (
                    nextList.length > 0 &&
                    (!selectedTest ||
                      !nextList.some(
                        (t) => t.mock_test_id === selectedTest.mock_test_id
                      ))
                  ) {
                    resetCurrentTestState(nextList[0]);
                  }
                }}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold border transition ${
                  active
                    ? "bg-[#0F766E] text-white border-[#0F766E]"
                    : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-stone-300"
                }`}
              >
                {cat === "ALL" ? "Tất cả bộ đề" : cat} ({count})
              </button>
            );
          })}
        </div>

        {/* Mode Selector: Coaching vs Timed Exam */}
        <div className="inline-flex rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-1">
          <button
            type="button"
            onClick={() => setStudyMode("coaching")}
            className={`px-3 py-1.5 rounded-md text-xs font-bold transition flex items-center gap-1.5 ${
              studyMode === "coaching"
                ? "bg-[#0F766E] text-white"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" />
            Luyện & Chữa từng câu
          </button>
          <button
            type="button"
            onClick={() => setStudyMode("exam")}
            className={`px-3 py-1.5 rounded-md text-xs font-bold transition flex items-center gap-1.5 ${
              studyMode === "exam"
                ? "bg-amber-600 text-white"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            Thi thật bấm giờ
          </button>
        </div>
      </div>

      {/* Mock Test Selector Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {filteredTests.map((mt) => {
          const isChosen = selectedTest?.mock_test_id === mt.mock_test_id;
          return (
            <button
              key={mt.mock_test_id}
              onClick={() => resetCurrentTestState(mt)}
              className={`text-left p-4 rounded-xl border transition space-y-2 flex flex-col justify-between ${
                isChosen
                  ? "bg-teal-50/70 dark:bg-teal-950/40 border-[#0F766E] ring-1 ring-[#0F766E]/40"
                  : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 hover:border-stone-300 dark:hover:border-slate-700"
              }`}
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="px-2 py-0.5 rounded-md bg-teal-50 dark:bg-teal-950/60 border border-teal-600/25 text-[#0F766E] dark:text-teal-300 text-[11px] font-bold">
                    {mt.exam_category || mt.exam_system}
                  </span>
                  <span className="text-[11px] font-mono text-amber-700 dark:text-amber-300 flex items-center gap-1 shrink-0">
                    <Clock className="w-3 h-3" />
                    {mt.duration_minutes}p • {mt.total_questions} câu
                  </span>
                </div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-white leading-snug">
                  {mt.title}
                </h3>
                <p className="text-xs text-stone-600 dark:text-slate-400 leading-relaxed line-clamp-2">
                  {mt.subtitle_vi}
                </p>
              </div>

              {mt.reference_source && (
                <div className="pt-1.5 border-t border-stone-200/70 dark:border-slate-800/80 flex items-center gap-1.5 text-[11px] font-semibold text-teal-800 dark:text-teal-300">
                  <BookMarked className="w-3.5 h-3.5 shrink-0" />
                  <span className="truncate">Nguồn: {mt.reference_source}</span>
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Main Simulator & Attempt History Grid */}
      {selectedTest && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left 8 Columns: Interactive Simulator + Inline 4-Layer Coaching */}
          <div className="lg:col-span-8 space-y-5">
            {/* Simulator Sticky Control Bar */}
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-3 shadow-none">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-bold text-[#0F766E] dark:text-teal-400">
                      {selectedTest.score_scale_label}
                    </span>
                    <span className="text-xs text-stone-500 dark:text-slate-400">
                      • Đã làm {answeredCount}/{selectedTest.total_questions} câu
                    </span>
                  </div>
                  <h2 className="text-lg font-bold text-slate-900 dark:text-white">
                    {selectedTest.title}
                  </h2>
                  {selectedTest.reference_source && (
                    <div className="inline-flex items-center gap-1.5 text-xs text-stone-600 dark:text-slate-300">
                      <BookMarked className="w-3.5 h-3.5 text-[#0F766E] dark:text-teal-400" />
                      <span>
                        <strong>Tài liệu tham chiếu:</strong>{" "}
                        {selectedTest.reference_source}
                      </span>
                    </div>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <div className="px-3 py-2 rounded-lg bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 font-mono text-xs font-bold text-amber-700 dark:text-amber-400 flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5" />
                    {formatTimer(remainingSeconds)}
                  </div>

                  {!timerRunning && (
                    <button
                      onClick={() => setTimerRunning(true)}
                      className="px-3 py-2 rounded-lg bg-[#0F766E] hover:bg-teal-800 text-white text-xs font-bold flex items-center gap-1.5 transition"
                    >
                      <Play className="w-3.5 h-3.5 fill-current" />
                      Bấm giờ
                    </button>
                  )}

                  {studyMode === "coaching" && (
                    <button
                      onClick={handleRevealAllKeys}
                      className="px-3 py-2 rounded-lg bg-amber-50 hover:bg-amber-100 dark:bg-amber-950/50 dark:hover:bg-amber-950 text-amber-800 dark:text-amber-300 border border-amber-500/30 text-xs font-bold flex items-center gap-1.5 transition"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      Chữa toàn bộ đề
                    </button>
                  )}

                  <button
                    onClick={handleAutoFillMock}
                    className="px-3 py-2 rounded-lg bg-stone-50 hover:bg-stone-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 border border-stone-200 dark:border-slate-700 text-xs font-semibold transition"
                  >
                    Điền nhanh đáp án mẫu
                  </button>
                </div>
              </div>

              {/* Post-Submission Review Filter Bar */}
              {examResult && (
                <div className="pt-3 border-t border-stone-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span className="text-xs font-bold text-slate-700 dark:text-slate-300 mr-1">
                      Lọc chữa đề:
                    </span>
                    {(
                      [
                        { id: "all", label: `Tất cả (${selectedTest.total_questions})` },
                        { id: "wrong", label: `Câu sai / Bỏ trống (${wrongCount})` },
                        {
                          id: "correct",
                          label: `Câu đúng (${selectedTest.total_questions - wrongCount})`,
                        },
                      ] as const
                    ).map((f) => (
                      <button
                        key={f.id}
                        type="button"
                        onClick={() => setReviewFilter(f.id)}
                        className={`px-2.5 py-1 rounded-md text-xs font-bold border transition ${
                          reviewFilter === f.id
                            ? "bg-[#0F766E] text-white border-[#0F766E]"
                            : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400"
                        }`}
                      >
                        {f.label}
                      </button>
                    ))}
                  </div>

                  {wrongCount > 0 && (
                    <button
                      type="button"
                      onClick={handleRetryWrongQuestions}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold transition"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      Làm lại {wrongCount} câu sai
                    </button>
                  )}
                </div>
              )}
            </div>

            {/* Sections & Questions */}
            {selectedTest.sections.map((sec) => {
              const visibleQuestions = sec.questions.filter(shouldShowQuestion);
              if (visibleQuestions.length === 0) return null;

              return (
                <div
                  key={sec.section_id}
                  className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 sm:p-6 space-y-4 shadow-none"
                >
                  <div className="border-b border-stone-200 dark:border-slate-800 pb-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-base font-bold text-slate-900 dark:text-white">
                        {sec.title}
                      </h3>
                      <span className="text-xs text-stone-500 dark:text-slate-400">
                        Thời lượng khuyến nghị: {sec.time_minutes} phút
                      </span>
                    </div>
                    <p className="text-xs text-stone-500 dark:text-slate-400 mt-1">
                      {sec.instructions_vi}
                    </p>
                  </div>

                  <div className="space-y-4">
                    {visibleQuestions.map((q, qIdx) => {
                      const revealed = isQuestionRevealed(q.question_id);
                      const userChoice = answers[q.question_id];
                      const isCorrect = userChoice === q.correct_answer;

                      return (
                        <div
                          key={q.question_id}
                          className={`p-4 rounded-xl border space-y-3 transition ${
                            revealed
                              ? isCorrect
                                ? "bg-emerald-50/40 dark:bg-emerald-950/15 border-emerald-500/40"
                                : "bg-rose-50/40 dark:bg-rose-950/15 border-rose-500/40"
                              : "bg-stone-50/60 dark:bg-slate-950/85 border-stone-200 dark:border-slate-800"
                          }`}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                            <span className="px-2.5 py-0.5 rounded-md bg-teal-50 dark:bg-teal-950/40 border border-teal-600/25 text-[#0F766E] dark:text-teal-300 font-semibold">
                              Câu {qIdx + 1} • {q.part_or_section}
                            </span>
                            <div className="flex items-center gap-2">
                              {q.source_reference && (
                                <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-900 border border-stone-200 dark:border-slate-800 text-[11px] font-medium text-stone-600 dark:text-slate-400">
                                  📚 {q.source_reference}
                                </span>
                              )}
                              {revealed && (
                                <span
                                  className={`inline-flex items-center gap-1 px-2 py-0.5 rounded font-bold text-[11px] ${
                                    isCorrect
                                      ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                                      : "bg-rose-500/15 text-rose-700 dark:text-rose-300"
                                  }`}
                                >
                                  {isCorrect ? (
                                    <>
                                      <CheckCircle2 className="w-3.5 h-3.5" />
                                      Đúng
                                    </>
                                  ) : (
                                    <>
                                      <XCircle className="w-3.5 h-3.5" />
                                      Cần chữa
                                    </>
                                  )}
                                </span>
                              )}
                            </div>
                          </div>

                          {q.audio_transcript && (
                            <div className="p-3 rounded-lg bg-teal-50/60 dark:bg-slate-900 border border-teal-600/25 dark:border-slate-800 space-y-2.5">
                              <div className="flex flex-wrap items-center justify-between gap-2">
                                <div className="flex flex-wrap items-center gap-1.5">
                                  <button
                                    type="button"
                                    onClick={() =>
                                      speakTranscript(q.audio_transcript || "", 1.0)
                                    }
                                    className="px-3 py-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 text-white text-xs font-bold flex items-center gap-1.5 transition"
                                  >
                                    <Volume2 className="w-3.5 h-3.5" />
                                    Nghe chuẩn (1.0x)
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() =>
                                      speakTranscript(q.audio_transcript || "", 0.75)
                                    }
                                    className="px-2.5 py-1.5 rounded-md border border-teal-600/35 bg-white hover:bg-teal-50 dark:bg-slate-800 text-[#0F766E] dark:text-teal-300 text-xs font-bold flex items-center gap-1 transition"
                                  >
                                    <Headphones className="w-3.5 h-3.5" />
                                    Nghe chậm (0.75x)
                                  </button>
                                </div>

                                <button
                                  type="button"
                                  onClick={() =>
                                    setShownScripts((prev) => ({
                                      ...prev,
                                      [q.question_id]: !prev[q.question_id],
                                    }))
                                  }
                                  className="inline-flex items-center gap-1 rounded-md border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-2.5 py-1 text-[11px] font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                                >
                                  {shownScripts[q.question_id] || revealed ? (
                                    <>
                                      <EyeOff className="w-3.5 h-3.5" />
                                      <span>Ẩn Script</span>
                                    </>
                                  ) : (
                                    <>
                                      <Eye className="w-3.5 h-3.5" />
                                      <span>Hiện Script hội thoại</span>
                                    </>
                                  )}
                                </button>
                              </div>

                              {shownScripts[q.question_id] || revealed ? (
                                <div className="rounded-md bg-white dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3 text-xs sm:text-sm text-slate-900 dark:text-slate-100 whitespace-pre-line leading-relaxed font-hanzi">
                                  <strong className="text-[#0F766E] dark:text-teal-400 font-sans text-[11px] block mb-1">
                                    Audio Script / Hội thoại đối chiếu:
                                  </strong>
                                  {q.audio_transcript}
                                </div>
                              ) : (
                                <div className="text-[11px] text-stone-600 dark:text-slate-400 italic">
                                  Đang ẩn Script để luyện nghe phản xạ — bấm &ldquo;Hiện Script hội thoại&rdquo; bất cứ lúc nào để đối chiếu chữ Hán.
                                </div>
                              )}
                            </div>
                          )}

                          {q.stimulus_text && (
                            <div className="p-3.5 rounded-lg bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 text-xs text-slate-800 dark:text-slate-200 whitespace-pre-line leading-relaxed font-hanzi">
                              {q.stimulus_text}
                            </div>
                          )}

                          <div className="text-sm font-semibold text-slate-900 dark:text-white leading-relaxed">
                            {q.prompt}
                          </div>

                          <div className="space-y-1.5">
                            {q.options.map((opt, optIdx) => {
                              const letter = String.fromCharCode(65 + optIdx);
                              const chosen = userChoice === opt;
                              const isRightOpt = opt === q.correct_answer;

                              let optStyle =
                                "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 text-slate-800 dark:text-slate-300 hover:border-stone-300";
                              if (revealed) {
                                if (isRightOpt) {
                                  optStyle =
                                    "bg-emerald-500/15 border-emerald-500 text-emerald-900 dark:text-emerald-200 font-bold";
                                } else if (chosen && !isRightOpt) {
                                  optStyle =
                                    "bg-rose-500/15 border-rose-500 text-rose-900 dark:text-rose-200 font-semibold line-through";
                                } else {
                                  optStyle =
                                    "bg-white/60 dark:bg-slate-900/50 border-stone-200/70 dark:border-slate-800/70 text-stone-500 dark:text-slate-500";
                                }
                              } else if (chosen) {
                                optStyle =
                                  "bg-[#0F766E] text-white border-[#0F766E] font-semibold";
                              }

                              return (
                                <button
                                  key={opt}
                                  type="button"
                                  onClick={() =>
                                    setAnswers((prev) => ({
                                      ...prev,
                                      [q.question_id]: opt,
                                    }))
                                  }
                                  className={`w-full text-left px-3.5 py-2.5 rounded-lg text-xs transition border flex items-center justify-between gap-2 ${optStyle}`}
                                >
                                  <span>
                                    <strong className="mr-2">{letter}.</strong>
                                    {opt}
                                  </span>
                                  {revealed && isRightOpt && (
                                    <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
                                  )}
                                  {revealed && chosen && !isRightOpt && (
                                    <XCircle className="w-4 h-4 text-rose-600 dark:text-rose-400 shrink-0" />
                                  )}
                                </button>
                              );
                            })}
                          </div>

                          {/* Instant Coaching Button (in Coaching Mode before Reveal) */}
                          {studyMode === "coaching" && !revealed && (
                            <div className="flex justify-end pt-1">
                              <button
                                type="button"
                                onClick={() =>
                                  setRevealedQuestions((prev) => ({
                                    ...prev,
                                    [q.question_id]: true,
                                  }))
                                }
                                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-teal-600/30 bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 dark:hover:bg-teal-950 text-xs font-bold transition"
                              >
                                <Eye className="w-3.5 h-3.5" />
                                {userChoice
                                  ? "Chữa câu này ngay"
                                  : "Xem đáp án & giải thích chi tiết"}
                              </button>
                            </div>
                          )}

                          {/* 4-Layer Detailed Answer Key & Grammar Coaching Box */}
                          {revealed && (
                            <div className="mt-2 rounded-xl border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900/95 p-4 space-y-2.5 text-xs">
                              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 dark:border-slate-800 pb-2">
                                <span className="font-extrabold text-[#0F766E] dark:text-teal-400 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
                                  <BookOpen className="w-3.5 h-3.5" />
                                  Chữa bài chi tiết từ Gia sư AI
                                </span>
                                <span className="font-mono text-[10px] text-stone-500 dark:text-slate-400">
                                  #{q.skill_tag}
                                </span>
                              </div>

                              {/* Layer 1: Direct Explanation */}
                              <div className="text-slate-800 dark:text-slate-200 leading-relaxed">
                                <strong className="text-emerald-700 dark:text-emerald-400">
                                  ✅ Giải thích đáp án:
                                </strong>{" "}
                                {q.explanation_vi}
                              </div>

                              {/* Layer 2: Grammar Formula / Rule */}
                              {q.grammar_formula_vi && (
                                <div className="rounded-lg border border-teal-600/25 bg-teal-50/70 dark:bg-teal-950/40 p-2.5 text-slate-800 dark:text-teal-100">
                                  <strong className="text-[#0F766E] dark:text-teal-300">
                                    📐 Công thức & Quy tắc cốt lõi:
                                  </strong>{" "}
                                  {q.grammar_formula_vi}
                                </div>
                              )}

                              {/* Layer 3: Distractor / Trap Analysis */}
                              {q.distractor_analysis_vi && (
                                <div className="rounded-lg border border-amber-500/25 bg-amber-50/70 dark:bg-amber-950/30 p-2.5 text-slate-800 dark:text-amber-100 flex items-start gap-2">
                                  <AlertTriangle className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                                  <div>
                                    <strong className="text-amber-800 dark:text-amber-300">
                                      Phân tích bẫy & Đáp án nhiễu:
                                    </strong>{" "}
                                    {q.distractor_analysis_vi}
                                  </div>
                                </div>
                              )}

                              {/* Layer 4: Exam Room Tip */}
                              {q.exam_tip_vi && (
                                <div className="rounded-lg border border-sky-500/25 bg-sky-50/70 dark:bg-sky-950/30 p-2.5 text-slate-800 dark:text-sky-100 flex items-start gap-2">
                                  <Lightbulb className="w-3.5 h-3.5 text-sky-600 dark:text-sky-400 shrink-0 mt-0.5" />
                                  <div>
                                    <strong className="text-sky-800 dark:text-sky-300">
                                      Mẹo phòng thi:
                                    </strong>{" "}
                                    {q.exam_tip_vi}
                                  </div>
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}

            <button
              onClick={handleSubmitMockTest}
              disabled={submitting}
              className="w-full py-3.5 rounded-xl bg-[#0F766E] hover:bg-teal-800 text-white font-bold text-sm flex items-center justify-center gap-2 transition shadow-none"
            >
              <FileCheck className="w-4 h-4" />
              {submitting
                ? "Đang chấm điểm, chữa chi tiết & lưu lỗi sai..."
                : "Nộp Bài Thi & Xem Bảng Quy Đổi Điểm + Chữa Toàn Bộ Đề"}
            </button>
          </div>

          {/* Right 4 Columns: Converted Score Report & Attempt History */}
          <div className="lg:col-span-4 space-y-6">
            {examResult && (
              <div className="rounded-xl bg-white dark:bg-slate-900 border border-emerald-500/40 p-5 space-y-4 shadow-none">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold uppercase text-emerald-700 dark:text-emerald-400">
                    Báo Cáo Chấm Điểm Chuẩn
                  </span>
                  <span className="px-2.5 py-0.5 rounded-md bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 text-xs font-bold">
                    +{examResult.xp_awarded} XP
                  </span>
                </div>

                <div className="p-4 rounded-lg bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 space-y-1">
                  <div className="text-xs text-stone-500 dark:text-slate-400">
                    Điểm quy đổi ước tính:
                  </div>
                  <div className="text-lg font-extrabold text-amber-700 dark:text-amber-300">
                    {examResult.converted_score_display}
                  </div>
                  <div className="text-xs text-emerald-700 dark:text-emerald-300 font-semibold">
                    Tỷ lệ chính xác: {examResult.raw_score_percent}%
                  </div>
                </div>

                {/* Section Breakdown */}
                <div className="space-y-1.5 text-xs">
                  <div className="font-bold text-slate-800 dark:text-slate-300">
                    Kết quả từng phần:
                  </div>
                  {Object.entries(examResult.section_breakdown).map(
                    ([secName, val]) => (
                      <div
                        key={secName}
                        className="p-2.5 rounded-lg bg-stone-50 dark:bg-slate-950/80 border border-stone-200 dark:border-slate-800 flex items-center justify-between gap-2"
                      >
                        <span className="text-slate-700 dark:text-slate-300 truncate">
                          {secName}
                        </span>
                        <span className="font-bold text-[#0F766E] dark:text-teal-400 shrink-0">
                          {val}
                        </span>
                      </div>
                    )
                  )}
                </div>

                <p className="text-xs text-slate-700 dark:text-slate-200 leading-relaxed bg-stone-50 dark:bg-slate-950 p-3 rounded-xl border border-stone-200 dark:border-slate-800">
                  {examResult.ai_diagnostic_summary_vi}
                </p>

                {/* Quick Summary List of Question Feedbacks */}
                <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                  {examResult.question_feedbacks.map((fb, idx) => (
                    <div
                      key={fb.question_id}
                      className={`p-3 rounded-xl border text-xs space-y-1 ${
                        fb.is_correct
                          ? "bg-emerald-50/70 dark:bg-emerald-950/25 border-emerald-500/30"
                          : "bg-rose-50/70 dark:bg-rose-950/25 border-rose-500/30"
                      }`}
                    >
                      <div className="flex items-center gap-1.5 font-bold text-slate-900 dark:text-white">
                        {fb.is_correct ? (
                          <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 shrink-0" />
                        ) : (
                          <XCircle className="w-3.5 h-3.5 text-rose-600 dark:text-rose-400 shrink-0" />
                        )}
                        <span>
                          Câu {idx + 1}: {fb.part_or_section}
                        </span>
                      </div>
                      {!fb.is_correct && (
                        <div className="text-[11px] text-rose-700 dark:text-rose-300 font-semibold">
                          Đáp án đúng: {fb.correct_answer}
                        </div>
                      )}
                      <div className="text-stone-700 dark:text-slate-300 leading-relaxed">
                        {fb.explanation_vi}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Reputable Reference Sources Card */}
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-3">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#0F766E] dark:text-teal-400 flex items-center gap-1.5">
                <BookMarked className="w-4 h-4" />
                Hệ Thống & Tài Liệu Chuẩn ({overview.mock_tests.length} bộ đề)
              </h3>
              <div className="space-y-2.5">
                {overview.exam_systems_summary.map((sys) => (
                  <div
                    key={sys.system}
                    className="p-3 rounded-lg bg-stone-50 dark:bg-slate-950/80 border border-stone-200 dark:border-slate-800 space-y-1 text-xs"
                  >
                    <div className="font-bold text-slate-900 dark:text-white">
                      {sys.system}
                    </div>
                    <div className="text-[11px] font-semibold text-amber-700 dark:text-amber-300">
                      {sys.scale}
                    </div>
                    <p className="text-[11px] text-stone-600 dark:text-slate-400 leading-relaxed">
                      {sys.highlights_vi}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Recent Exam Attempts History */}
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-3">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <History className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                Lịch Sử Thi Thử Gần Đây ({overview.recent_attempts.length})
              </h3>
              {overview.recent_attempts.length === 0 ? (
                <p className="text-xs text-stone-500 dark:text-slate-400">
                  Chưa có lượt thi thử nào. Hãy hoàn thành một bộ đề bên trái để nhận bảng quy đổi điểm và chữa chi tiết!
                </p>
              ) : (
                <div className="space-y-2.5">
                  {overview.recent_attempts.map((att) => (
                    <div
                      key={att.attempt_id}
                      className="p-3 rounded-xl bg-stone-50 dark:bg-slate-950/80 border border-stone-200 dark:border-slate-800 space-y-1 text-xs"
                    >
                      <div className="font-bold text-amber-700 dark:text-amber-300 flex items-center gap-1.5">
                        <Award className="w-3.5 h-3.5" />
                        {att.converted_score_display}
                      </div>
                      <div className="text-slate-700 dark:text-slate-300 truncate">
                        {att.test_title}
                      </div>
                      <div className="text-[11px] text-stone-500 dark:text-slate-500">
                        Độ chính xác: {att.raw_score_percent}% • Thời gian:{" "}
                        {Math.round(att.duration_seconds / 60)} phút
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
