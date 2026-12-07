"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  BookOpen,
  Calendar,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ClipboardCheck,
  Clock,
  FileCheck,
  GraduationCap,
  Layers,
  Lock,
  Mic,
  Play,
  Target,
  Unlock,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import { RoadmapData, RoadmapLessonNode } from "@/types";
import { cn } from "@/lib/utils";

interface HSKGoalPlan {
  id: string;
  label: string;
  vocabTarget: number;
  hanziTarget: number;
  hskkPair: string;
  practiceLevel: string;
  coreGrammarVi: string[];
  recommendedDailyNewWords: number;
  passingRuleVi: string;
}

const HSK_GOAL_PLANS: HSKGoalPlan[] = [
  {
    id: "HSK2-1",
    label: "HSK 1",
    vocabTarget: 150,
    hanziTarget: 174,
    hskkPair: "Chưa bắt buộc (tập trung Pinyin & 4 thanh điệu)",
    practiceLevel: "HSK2-1",
    coreGrammarVi: [
      "4 thanh điệu + Biến điệu Thanh 3, 一 và 不",
      "Trật tự câu SVO: Thời gian + Địa điểm + Động từ",
      "Lượng từ cơ bản (个, 本, 口, 杯) & Vị ngữ tính từ (bỏ 是)",
    ],
    recommendedDailyNewWords: 15,
    passingRuleVi: "Đạt >= 120/200 điểm (Nghe + Đọc).",
  },
  {
    id: "HSK2-2",
    label: "HSK 2",
    vocabTarget: 300,
    hanziTarget: 347,
    hskkPair: "Chuẩn bị HSKK Sơ cấp",
    practiceLevel: "HSK2-2",
    coreGrammarVi: [
      "Trợ từ thời thái 正在, 了, 过 & phủ định 没",
      "Câu so sánh chữ 比 cơ bản & Phân biệt 二 vs 两",
      "Bổ ngữ kết quả & Bổ ngữ trình độ 得",
    ],
    recommendedDailyNewWords: 15,
    passingRuleVi: "Đạt >= 120/200 điểm (Nghe + Đọc).",
  },
  {
    id: "HSK2-3",
    label: "HSK 3",
    vocabTarget: 600,
    hanziTarget: 617,
    hskkPair: "Thi kèm HSKK Sơ cấp (>= 60/100)",
    practiceLevel: "HSK2-3",
    coreGrammarVi: [
      "Câu chữ 把 & Câu bị động chữ 被",
      "Phân biệt 才 vs 就, 又 vs 再, 除了…以外",
      "Bổ ngữ xu hướng & Sắp xếp câu (连词成句)",
    ],
    recommendedDailyNewWords: 20,
    passingRuleVi: "Đạt >= 180/300 điểm & HSKK Sơ cấp >= 60.",
  },
  {
    id: "HSK2-4",
    label: "HSK 4",
    vocabTarget: 1200,
    hanziTarget: 1064,
    hskkPair: "Thi kèm HSKK Trung cấp (>= 60/100)",
    practiceLevel: "HSK2-4",
    coreGrammarVi: [
      "Bộ liên từ cặp HSK 4: 既然…就, 尽管…但是, 连…都, 不是…而是",
      "Bổ ngữ khả năng (看得懂/来得及) & Từ dễ nhầm",
      "Xếp đoạn ABC & Mô tả tranh 4W HSKK Trung cấp",
    ],
    recommendedDailyNewWords: 20,
    passingRuleVi: "Đạt >= 180/300 điểm & HSKK Trung cấp >= 60.",
  },
  {
    id: "HSK2-5",
    label: "HSK 5",
    vocabTarget: 2500,
    hanziTarget: 1685,
    hskkPair: "Thi kèm HSKK Cao cấp (>= 60/100)",
    practiceLevel: "HSK2-5",
    coreGrammarVi: [
      "Từ cận nghĩa (偶尔/偶然, 体现/表现, 从而/于是)",
      "Thành ngữ 4 chữ (成语) & Viết đoạn văn 80 chữ",
      "Đọc hiểu báo chí & suy luận thái độ tác giả",
    ],
    recommendedDailyNewWords: 25,
    passingRuleVi: "Đạt >= 180/300 điểm & HSKK Cao cấp >= 60.",
  },
  {
    id: "HSK2-6",
    label: "HSK 6",
    vocabTarget: 5000,
    hanziTarget: 2663,
    hskkPair: "Thi kèm HSKK Cao cấp",
    practiceLevel: "HSK2-6",
    coreGrammarVi: [
      "Nhận diện lỗi câu sai 病句 (通过…使…, 两面对一面, 句式杂糅)",
      "Đọc nhanh văn bản dài & Tóm tắt 400 chữ",
      "Văn viết học thuật & Tiếng Trung thương mại BCT",
    ],
    recommendedDailyNewWords: 30,
    passingRuleVi: "Đạt >= 180/300 điểm (mức giỏi >= 220/300).",
  },
];

const LEVEL_TO_PRACTICE: Record<string, { level: string; label: string }> = {
  PINYIN: { level: "HSK2-1", label: "HSK 1" },
  "HSK3-L1": { level: "HSK2-1", label: "HSK 1–2" },
  "HSK3-L2": { level: "HSK2-3", label: "HSK 3" },
  "HSK3-L3": { level: "HSK2-4", label: "HSK 4" },
  "HSK3-L4-L6": { level: "HSK2-5", label: "HSK 5–6" },
  "HSK3-L7-L9": { level: "HSK3-L7-L9", label: "HSK 7–9" },
};

export default function LearningRoadmapPage() {
  const { activeLanguage, isLoadingAuth } = useApp();
  const [roadmap, setRoadmap] = useState<RoadmapData | null>(null);
  const [selectedStage, setSelectedStage] = useState<string>("ALL");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Optional Collapsible Study Planner (closed by default so lessons appear immediately!)
  const [showPlanner, setShowPlanner] = useState<boolean>(false);
  const [targetGoalId, setTargetGoalId] = useState<string>("HSK2-4");
  const [dailyMinutes, setDailyMinutes] = useState<number>(45);
  const [unlockingCode, setUnlockingCode] = useState<string | null>(null);
  const [unlockToast, setUnlockToast] = useState<string | null>(null);

  const loadRoadmapData = useCallback(async () => {
    if (isLoadingAuth) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.getRoadmap(activeLanguage);
      setRoadmap(res);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }, [activeLanguage, isLoadingAuth]);

  useEffect(() => {
    setSelectedStage("ALL");
    void loadRoadmapData();
  }, [loadRoadmapData]);

  const handleUnlockLevel = async (levelCode: string) => {
    setUnlockingCode(levelCode);
    setUnlockToast(null);
    try {
      const res = await apiClient.unlockRoadmapLevel({
        language_code: activeLanguage,
        level_code: levelCode,
      });
      setUnlockToast(res.message_vi);
      await loadRoadmapData();
    } finally {
      setUnlockingCode(null);
    }
  };

  const selectedPlan = useMemo(
    () => HSK_GOAL_PLANS.find((p) => p.id === targetGoalId) || HSK_GOAL_PLANS[3],
    [targetGoalId]
  );

  const planMetrics = useMemo(() => {
    const dailyWords = Math.max(
      10,
      Math.round(selectedPlan.recommendedDailyNewWords * (dailyMinutes / 60))
    );
    const studyDays = Math.max(14, Math.ceil(selectedPlan.vocabTarget / dailyWords) + 10);
    return {
      dailyWords,
      weeks: Math.max(2, Math.ceil(studyDays / 7)),
      months: (studyDays / 30).toFixed(1),
    };
  }, [dailyMinutes, selectedPlan]);

  if (loading || isLoadingAuth) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-24 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
      </div>
    );
  }

  if (error || !roadmap) {
    return (
      <div className="rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/30 p-6 text-rose-800 dark:text-rose-200">
        <h2 className="text-base font-bold">Không thể tải Lộ trình học</h2>
        <p className="mt-1 text-xs">{error}</p>
      </div>
    );
  }

  const totalLessons = roadmap.levels.reduce(
    (acc, lv) => acc + lv.courses.reduce((cAcc, c) => cAcc + c.lessons.length, 0),
    0
  );
  const lockedLessons = roadmap.levels.reduce(
    (acc, lv) =>
      acc +
      lv.courses.reduce(
        (cAcc, c) => cAcc + c.lessons.filter((l) => l.status === "locked").length,
        0
      ),
    0
  );

  const visibleLevels =
    selectedStage === "ALL"
      ? roadmap.levels
      : roadmap.levels.filter((lv) => lv.code === selectedStage);

  const renderLessonStatusBadge = (lesson: RoadmapLessonNode) => {
    switch (lesson.status) {
      case "completed":
        return (
          <span className="inline-flex items-center gap-1 rounded bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-500/30 px-2 py-0.5 text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
            <CheckCircle2 className="h-3 w-3" />
            Đã xong ({lesson.best_score}%)
          </span>
        );
      case "needs_remediation":
        return (
          <span className="inline-flex items-center gap-1 rounded bg-rose-50 dark:bg-rose-950/40 border border-rose-500/30 px-2 py-0.5 text-[10px] font-bold text-rose-700 dark:text-rose-300">
            <AlertCircle className="h-3 w-3" />
            Cần ôn lại
          </span>
        );
      case "unlocked":
      case "in_progress":
        return (
          <span className="inline-flex items-center gap-1 rounded bg-teal-50 dark:bg-teal-950/40 border border-teal-600/25 px-2 py-0.5 text-[10px] font-bold text-[#0F766E] dark:text-teal-300">
            <Unlock className="h-3 w-3" />
            Sẵn sàng học
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 rounded bg-stone-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-semibold text-stone-500 dark:text-slate-400">
            <Lock className="h-3 w-3" />
            Đang khóa
          </span>
        );
    }
  };

  return (
    <div className="space-y-5 pb-12">
      {/* Compact Header & Direct Actions */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-none space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
              {roadmap.language_code === "zh"
                ? `Lộ trình bài học Tiếng Trung (${totalLessons} bài từ Pinyin → HSK 9)`
                : `Lộ trình bài học Tiếng Anh (${totalLessons} bài CEFR A1 → C2)`}
            </h1>
            <p className="text-xs sm:text-sm text-stone-500 dark:text-slate-400 mt-0.5">
              Chọn bất kỳ chặng nào bên dưới để học lý thuyết ngắn gọn, nghe từ vựng và làm bài tập củng cố.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {lockedLessons > 0 && (
              <button
                type="button"
                disabled={unlockingCode === "ALL"}
                onClick={() => void handleUnlockLevel("ALL")}
                className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-50 hover:bg-amber-100 dark:bg-amber-950/40 px-3.5 py-2 text-xs font-bold text-amber-800 dark:text-amber-300 transition"
              >
                <Unlock className="h-3.5 w-3.5" />
                {unlockingCode === "ALL"
                  ? "Đang mở khóa..."
                  : "Mở khóa học tự do tất cả bài"}
              </button>
            )}
            <Link
              href="/vocabulary?tab=flashcard"
              className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-3.5 py-2 text-xs font-bold text-white transition"
            >
              <Layers className="h-3.5 w-3.5" />
              Flashcard 20 từ ngẫu nhiên
            </Link>
          </div>
        </div>

        {/* Simple Stage Filter Tabs */}
        <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-stone-200/80 dark:border-slate-800">
          <button
            type="button"
            onClick={() => setSelectedStage("ALL")}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
              selectedStage === "ALL"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
            }`}
          >
            Tất cả chặng ({roadmap.levels.length})
          </button>
          {roadmap.levels.map((lv) => (
            <button
              key={lv.code}
              type="button"
              onClick={() => setSelectedStage(lv.code)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
                selectedStage === lv.code
                  ? "bg-[#0F766E] text-white border-[#0F766E]"
                  : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
              }`}
            >
              {lv.code}
            </button>
          ))}
        </div>

        {unlockToast && (
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 px-3.5 py-2.5 text-xs font-semibold text-emerald-800 dark:text-emerald-200 flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
            <span>{unlockToast}</span>
          </div>
        )}
      </div>

      {/* ACTUAL LESSONS FIRST — Immediately visible without scrolling! */}
      <div className="space-y-5">
        {visibleLevels.map((level) => {
          const prac = LEVEL_TO_PRACTICE[level.code];
          return (
            <section
              key={level.id}
              className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-4 shadow-none"
            >
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-stone-200/80 dark:border-slate-800 pb-3">
                <div className="flex items-start gap-3">
                  <span className="rounded-md bg-[#0F766E] px-2.5 py-1 text-xs font-bold text-white shrink-0">
                    {level.code}
                  </span>
                  <div>
                    <h2 className="text-base font-bold text-slate-900 dark:text-white">
                      {level.title}
                    </h2>
                    <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
                      {level.subtitle}
                      {level.hsk2_equivalent ? ` • ${level.hsk2_equivalent}` : ""}
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {roadmap.language_code === "zh" && prac && (
                    <>
                      <Link
                        href={`/vocabulary?tab=flashcard&level=${encodeURIComponent(prac.level)}`}
                        className="inline-flex items-center gap-1 rounded-md border border-teal-600/30 bg-teal-50 dark:bg-teal-950/40 px-2.5 py-1 text-[11px] font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 transition"
                      >
                        <Layers className="h-3 w-3" />
                        Flashcard {prac.label}
                      </Link>
                      <Link
                        href={`/vocabulary?tab=quiz&level=${encodeURIComponent(prac.level)}`}
                        className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-2.5 py-1 text-[11px] font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                      >
                        <ClipboardCheck className="h-3 w-3 text-[#0F766E]" />
                        Điền từ {prac.label}
                      </Link>
                    </>
                  )}
                  {!level.is_unlocked && (
                    <button
                      type="button"
                      disabled={unlockingCode === level.code}
                      onClick={() => void handleUnlockLevel(level.code)}
                      className="inline-flex items-center gap-1 rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-2.5 py-1 text-[11px] font-bold text-amber-800 dark:text-amber-300 hover:bg-amber-100 transition"
                    >
                      <Unlock className="h-3 w-3" />
                      {unlockingCode === level.code ? "Đang mở..." : "Mở khóa chặng"}
                    </button>
                  )}
                </div>
              </div>

              {level.courses.length === 0 ? (
                <div className="text-xs text-stone-500 dark:text-slate-400 flex items-center gap-2">
                  <GraduationCap className="w-4 h-4 text-[#0F766E]" />
                  <span>Đang cập nhật bài học cho chặng này.</span>
                </div>
              ) : (
                level.courses.map((course) => (
                  <div key={course.id} className="space-y-3">
                    <div className="text-xs font-bold text-slate-700 dark:text-slate-300">
                      {course.title} ({course.completed_lessons}/{course.total_lessons} bài xong)
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                      {course.lessons.map((lesson) => {
                        const isLocked = lesson.status === "locked";
                        return (
                          <div
                            key={lesson.id}
                            className={cn(
                              "flex flex-col justify-between rounded-xl border p-4 transition",
                              isLocked
                                ? "border-stone-200/80 dark:border-slate-800/70 bg-stone-50/70 dark:bg-slate-950/60"
                                : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/60 dark:bg-slate-950/80 hover:border-[#0F766E]"
                            )}
                          >
                            <div className="space-y-2">
                              <div className="flex items-center justify-between gap-2">
                                {renderLessonStatusBadge(lesson)}
                                <span className="text-[11px] text-stone-500 dark:text-slate-400">
                                  {lesson.estimated_minutes} phút
                                </span>
                              </div>
                              <h3 className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white leading-snug">
                                {lesson.title}
                              </h3>
                              <p className="text-xs text-stone-500 dark:text-slate-400 line-clamp-2 leading-relaxed">
                                {lesson.summary}
                              </p>
                            </div>

                            <div className="mt-3 flex items-center justify-between border-t border-stone-200/80 dark:border-slate-800 pt-2.5">
                              <span className="text-[11px] font-semibold text-amber-700 dark:text-amber-300">
                                +{lesson.xp_reward} XP
                              </span>
                              {isLocked ? (
                                <button
                                  type="button"
                                  onClick={() => void handleUnlockLevel(level.code)}
                                  className="inline-flex items-center gap-1 text-xs font-bold text-amber-700 dark:text-amber-300 hover:underline"
                                >
                                  <Unlock className="h-3.5 w-3.5" />
                                  Mở khóa học ngay
                                </button>
                              ) : (
                                <Link
                                  href={`/lesson?id=${lesson.id}`}
                                  className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
                                >
                                  {lesson.status === "completed" ? (
                                    <>
                                      <BookOpen className="h-3.5 w-3.5" />
                                      <span>Ôn lại</span>
                                    </>
                                  ) : (
                                    <>
                                      <Play className="h-3.5 w-3.5 fill-current" />
                                      <span>Vào học</span>
                                    </>
                                  )}
                                </Link>
                              )}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))
              )}
            </section>
          );
        })}
      </div>

      {/* Optional Collapsible Study Planner (Tucked cleanly at bottom) */}
      {roadmap.language_code === "zh" && (
        <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
          <button
            type="button"
            onClick={() => setShowPlanner((v) => !v)}
            className="w-full px-5 py-4 flex items-center justify-between text-left hover:bg-stone-50 dark:hover:bg-slate-800/50 transition"
          >
            <div className="flex items-center gap-2.5">
              <Target className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
              <div>
                <div className="text-sm font-bold text-slate-900 dark:text-white">
                  Tùy chọn: Ước tính thời gian thi đỗ mục tiêu HSK 1–6
                </div>
                <div className="text-xs text-stone-500 dark:text-slate-400">
                  Mở để xem số từ/ngày và trọng tâm ngữ pháp theo quỹ thời gian của bạn
                </div>
              </div>
            </div>
            {showPlanner ? (
              <ChevronUp className="w-4 h-4 text-stone-500" />
            ) : (
              <ChevronDown className="w-4 h-4 text-stone-500" />
            )}
          </button>

          {showPlanner && (
            <div className="px-5 pb-5 pt-2 border-t border-stone-200 dark:border-slate-800 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex flex-wrap gap-1.5">
                  {HSK_GOAL_PLANS.map((plan) => (
                    <button
                      key={plan.id}
                      type="button"
                      onClick={() => setTargetGoalId(plan.id)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-bold border transition ${
                        targetGoalId === plan.id
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300"
                      }`}
                    >
                      {plan.label}
                    </button>
                  ))}
                </div>

                <div className="flex items-center gap-1.5 text-xs">
                  <Clock className="w-3.5 h-3.5 text-stone-500" />
                  {[30, 45, 60, 90].map((mins) => (
                    <button
                      key={mins}
                      type="button"
                      onClick={() => setDailyMinutes(mins)}
                      className={`px-2.5 py-1 rounded-md font-bold border ${
                        dailyMinutes === mins
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      {mins}p/ngày
                    </button>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
                <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3.5">
                  <div className="text-stone-500">Mục tiêu {selectedPlan.label}</div>
                  <div className="text-lg font-bold text-[#0F766E] dark:text-teal-400 mt-0.5">
                    {selectedPlan.vocabTarget.toLocaleString()} từ • {selectedPlan.hanziTarget.toLocaleString()} chữ Hán
                  </div>
                  <div className="text-[11px] text-stone-500 mt-1">{selectedPlan.passingRuleVi}</div>
                </div>
                <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3.5">
                  <div className="text-stone-500 flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5" />
                    Thời gian dự kiến
                  </div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    ~{planMetrics.months} tháng ({planMetrics.weeks} tuần)
                  </div>
                  <div className="text-[11px] text-stone-500 mt-1">
                    Học ~{planMetrics.dailyWords} từ mới/ngày • {selectedPlan.hskkPair}
                  </div>
                </div>
                <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3.5 space-y-1">
                  <div className="font-bold text-slate-900 dark:text-white">Trọng tâm ngữ pháp:</div>
                  <ul className="list-disc pl-4 space-y-0.5 text-[11px] text-stone-600 dark:text-slate-300">
                    {selectedPlan.coreGrammarVi.map((g, i) => (
                      <li key={i}>{g}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="flex flex-wrap gap-2">
                <Link
                  href={`/vocabulary?tab=flashcard&level=${selectedPlan.practiceLevel}`}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-3.5 py-2 text-xs font-bold text-white"
                >
                  <Layers className="w-3.5 h-3.5" />
                  Ôn Flashcard 20 từ {selectedPlan.label}
                </Link>
                <Link
                  href="/speaking"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 dark:border-slate-700 px-3.5 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
                >
                  <Mic className="w-3.5 h-3.5 text-[#0F766E]" />
                  Luyện nói HSKK
                </Link>
                <Link
                  href="/exams"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 dark:border-slate-700 px-3.5 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
                >
                  <FileCheck className="w-3.5 h-3.5 text-[#0F766E]" />
                  Làm đề thi thử
                </Link>
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
