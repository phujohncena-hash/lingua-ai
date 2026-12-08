"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Calendar,
  CheckCircle2,
  Circle,
  ClipboardCheck,
  Clock,
  Compass,
  Flame,
  GraduationCap,
  Headphones,
  Layers,
  Lock,
  Mic,
  PenTool,
  Play,
  RotateCcw,
  ShieldCheck,
  Trophy,
  Unlock,
  Volume2,
  XCircle,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import { DashboardOverview, UnitStepNode } from "@/types";
import { cn, speakNativeAudio, stopNativeAudio } from "@/lib/utils";
import { GrammarListeningPlayer } from "@/components/lessons/GrammarListeningPlayer";
import { GrammarQuickDrillsPanel } from "@/components/lessons/GrammarQuickDrillsPanel";

const FRIENDLY_STAGE_LABEL: Record<string, string> = {
  PINYIN: "Pinyin (Nhập môn)",
  "HSK3-L1": "HSK 1 & HSK 2",
  "HSK3-L2": "HSK 3",
  "HSK3-L3": "HSK 4",
  "HSK3-L4-L6": "HSK 5–6",
  "HSK3-L7-L9": "HSK 7–9",
};

const DAILY_PACE_OPTIONS = [
  { minutes: 15, label: "15p", hint: "1 bài" },
  { minutes: 30, label: "30p", hint: "1 bài" },
  { minutes: 45, label: "45p", hint: "2 bài" },
  { minutes: 60, label: "60p", hint: "2 bài" },
];

export default function MainDashboardPage() {
  const { activeLanguage, isLoadingAuth, refreshUser } = useApp();
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [savingGoal, setSavingGoal] = useState<number | null>(null);
  const [selectedUnit, setSelectedUnit] = useState<number | null>(null);
  const [switchingUnit, setSwitchingUnit] = useState<boolean>(false);
  const [unlockingStage, setUnlockingStage] = useState<boolean>(false);

  // Interactive Today's Grammar Studio state
  const [activeGrammarIdx, setActiveGrammarIdx] = useState<number>(0);

  const loadDashboard = useCallback(
    async (unitOverride?: number | null, silent = false) => {
      if (isLoadingAuth) return;
      if (silent) {
        setSwitchingUnit(true);
      } else {
        setLoading(true);
      }
      setError(null);
      setActiveGrammarIdx(0);
      stopNativeAudio();
      try {
        const res = await apiClient.getDashboardOverview(
          activeLanguage,
          unitOverride
        );
        setData(res);
      } catch (err) {
        setError((err as Error).message);
      } finally {
        setLoading(false);
        setSwitchingUnit(false);
      }
    },
    [activeLanguage, isLoadingAuth]
  );

  useEffect(() => {
    if (isLoadingAuth) return;
    let initialUnit: number | null = null;
    if (typeof window !== "undefined") {
      const rawUnit = new URLSearchParams(window.location.search).get("unit");
      const parsed = rawUnit ? parseInt(rawUnit, 10) : NaN;
      if (!Number.isNaN(parsed) && parsed >= 1 && parsed <= 50) {
        initialUnit = parsed;
      }
    }
    setSelectedUnit(initialUnit);
    void loadDashboard(initialUnit, false);
    return () => {
      stopNativeAudio();
    };
  }, [activeLanguage, isLoadingAuth, loadDashboard]);

  const handleSelectUnit = async (unitNum: number | null) => {
    setSelectedUnit(unitNum);
    if (typeof window !== "undefined") {
      const url = new URL(window.location.href);
      if (unitNum && unitNum > 0) {
        url.searchParams.set("unit", String(unitNum));
      } else {
        url.searchParams.delete("unit");
      }
      window.history.replaceState({}, "", url.toString());
    }
    await loadDashboard(unitNum, true);
  };

  const handleUnlockDisplayedStage = async (stageCode: string) => {
    setUnlockingStage(true);
    try {
      await apiClient.unlockRoadmapLevel({
        language_code: activeLanguage,
        level_code: stageCode,
      });
      await loadDashboard(selectedUnit, true);
    } catch {
      // ignore transient error
    } finally {
      setUnlockingStage(false);
    }
  };

  const handleUpdateDailyGoal = async (minutes: number) => {
    setSavingGoal(minutes);
    try {
      await apiClient.updatePreferences({ daily_goal_minutes: minutes });
      await refreshUser();
      const res = await apiClient.getDashboardOverview(
        activeLanguage,
        selectedUnit
      );
      setData(res);
    } catch {
      // ignore transient error
    } finally {
      setSavingGoal(null);
    }
  };

  if (loading || isLoadingAuth) {
    return (
      <div className="space-y-5 animate-pulse">
        <div className="h-24 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          <div className="lg:col-span-7 h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
          <div className="lg:col-span-5 h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-rose-300 bg-rose-50 dark:bg-rose-950/30 p-6 text-rose-800 dark:text-rose-200">
        <h2 className="text-base font-bold">Không thể tải trang chủ</h2>
        <p className="mt-1 text-xs">{error}</p>
      </div>
    );
  }

  const isZh = activeLanguage === "zh";
  const plan = data.today_plan;
  const allUnits = plan?.all_units || [];
  const activeUnitNumber = plan?.active_unit_number ?? plan?.current_unit_number ?? 1;
  const isViewingOtherUnit = Boolean(plan?.is_viewing_other_unit);
  const displayedUnitInfo =
    allUnits.find((u) => u.unit_number === plan?.current_unit_number) || null;
  const grammarFocus = plan?.grammar_focus;
  const grammarPoints = grammarFocus?.grammar_points || [];
  const listeningExamples = grammarFocus?.listening_examples || [];
  const quickDrills = grammarFocus?.quick_drills || [];
  const activeGrammar =
    grammarPoints[Math.min(activeGrammarIdx, Math.max(0, grammarPoints.length - 1))];

  const dailyGoalMinutes = plan?.daily_goal_minutes ?? data.daily_goal_minutes;
  const todayStudiedMinutes = plan?.today_studied_minutes ?? data.today_studied_minutes;
  const dailyGoalPct = Math.min(
    100,
    Math.round((todayStudiedMinutes / Math.max(1, dailyGoalMinutes)) * 100)
  );
  const cleanName = (data.user_full_name || "bạn").replace(/\s*\(.*?\)\s*/g, "").trim();

  const primaryLesson = plan?.primary_lesson;
  const isCheckpointToday = Boolean(primaryLesson?.is_gatekeeper);
  const practiceLevel = plan?.practice_level_code || (isZh ? "HSK2-1" : "A1");
  const practiceLevelLabel = practiceLevel
    .replace("HSK2-", "HSK ")
    .replace("HSK3-L", "HSK 3.0 Cấp ");

  const missionProgressPct = plan
    ? Math.round(
        (plan.completed_missions_count / Math.max(1, plan.daily_missions.length)) * 100
      )
    : 0;

  const FOUR_SKILLS_LINKS = [
    {
      href: "/writing#sentence-reorder",
      icon: PenTool,
      title: isZh ? "Xếp câu & Chữ Hán" : "Luyện viết & Xếp câu",
      sub: isZh ? "Luyện xếp trật tự câu ngữ pháp & tập nét" : "Chấm luận AI & xếp câu",
    },
    {
      href: "/reading",
      icon: BookOpen,
      title: "Đọc hiểu ngữ cảnh",
      sub: isZh ? "Chạm từng từ tra Pinyin & cấu trúc câu" : "Đọc hiểu chạm từ tra nghĩa",
    },
    {
      href: "/listening",
      icon: Headphones,
      title: "Luyện nghe",
      sub: isZh ? "35 bài nghe HSK 1–6 & chép chính tả" : "Nghe hiểu & chép chính tả",
    },
    {
      href: "/speaking",
      icon: Mic,
      title: "Luyện nói AI",
      sub: isZh ? "Áp dụng ngữ pháp vào hội thoại & HSKK" : "Hội thoại AI & IELTS Speaking",
    },
  ];

  const renderStepNodeIcon = (step: UnitStepNode) => {
    if (step.status === "completed") {
      return <CheckCircle2 className="h-4 w-4 text-emerald-600 dark:text-emerald-400" />;
    }
    if (step.is_gatekeeper) {
      return (
        <Trophy
          className={cn(
            "h-4 w-4",
            step.status === "locked"
              ? "text-stone-400 dark:text-slate-500"
              : "text-amber-600 dark:text-amber-400"
          )}
        />
      );
    }
    if (step.is_today_target) {
      return <Play className="h-3.5 w-3.5 fill-current text-[#0F766E] dark:text-teal-300" />;
    }
    if (step.status === "locked") {
      return <Lock className="h-3.5 w-3.5 text-stone-400 dark:text-slate-500" />;
    }
    return <Circle className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />;
  };

  return (
    <div className="space-y-6 pb-10">
      {/* Top Welcome & Momentum Header */}
      <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-5 py-4 shadow-none flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold text-[#0F766E] dark:text-teal-400">
            <span className="inline-flex items-center gap-1 rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5">
              <Calendar className="h-3.5 w-3.5" />
              Ngày học thứ {plan?.day_number ?? 1}
            </span>
            <span className="inline-flex items-center gap-1 rounded bg-amber-50 dark:bg-amber-950/40 border border-amber-400/40 px-2 py-0.5 text-amber-800 dark:text-amber-300 font-bold">
              <BookOpen className="h-3.5 w-3.5" />
              Trọng tâm: Ngữ pháp
            </span>
            {plan && (
              <span className="text-stone-500 dark:text-slate-400">
                Chặng {plan.current_unit_number}/{plan.total_units} •{" "}
                {FRIENDLY_STAGE_LABEL[plan.current_stage_code] || plan.current_stage_code}
              </span>
            )}
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
            Chào {cleanName}, bài học Ngữ pháp hôm nay đã sẵn sàng
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-slate-400">
            {plan?.motivation_message_vi ||
              "Nắm chắc công thức ngữ pháp hôm nay, luyện đặt câu rồi vượt mốc Kiểm tra Chặng."}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 shrink-0">
          {/* Today's study minutes */}
          <div className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 px-3 py-2 min-w-[152px]">
            <div className="flex items-center justify-between text-[11px] text-stone-600 dark:text-slate-400">
              <span className="inline-flex items-center gap-1 font-medium">
                <Clock className="h-3.5 w-3.5 text-[#0F766E]" />
                Hôm nay
              </span>
              <span className="font-bold text-slate-900 dark:text-white">
                {todayStudiedMinutes}/{dailyGoalMinutes}p
              </span>
            </div>
            <div className="mt-1.5 h-1.5 w-full rounded bg-stone-200 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-[#0F766E] transition-all"
                style={{ width: `${dailyGoalPct}%` }}
              />
            </div>
          </div>

          {/* Checkpoints Conquered */}
          <div className="inline-flex items-center gap-2 rounded-lg border border-teal-600/25 bg-teal-50/70 dark:bg-teal-950/30 px-3 py-2">
            <Trophy className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
            <div>
              <div className="text-[10px] font-medium text-stone-500 dark:text-slate-400 leading-none">
                Kiểm tra chặng
              </div>
              <div className="text-xs font-bold text-slate-900 dark:text-white mt-0.5">
                {plan?.checkpoints_passed ?? 0}/{plan?.total_checkpoints ?? 12} mốc
              </div>
            </div>
          </div>

          {/* Streak */}
          <div className="inline-flex items-center gap-2 rounded-lg border border-amber-300/80 dark:border-amber-500/30 bg-amber-50 dark:bg-amber-950/30 px-3 py-2">
            <Flame className="h-4 w-4 fill-amber-500 text-amber-500" />
            <div>
              <div className="text-[10px] font-medium text-amber-700/80 dark:text-amber-300/80 leading-none">
                Chuỗi học
              </div>
              <div className="text-xs font-bold text-amber-900 dark:text-amber-200 mt-0.5">
                {data.current_streak_days} ngày
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* =====================================================================
          ALL STAGES SWITCHER: Hiển thị toàn bộ các Chặng để học lại / xem trước
         ===================================================================== */}
      {plan && allUnits.length > 0 && (
        <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 sm:p-5 space-y-3.5 shadow-none">
          <div className="flex flex-wrap items-center justify-between gap-2.5">
            <div className="space-y-0.5">
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                  <Compass className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
                  <span>
                    Toàn bộ {allUnits.length} Chặng học ({isZh ? "Pinyin → HSK 7–9" : "CEFR A1 → C2"})
                  </span>
                </h2>
                {switchingUnit && (
                  <span className="text-[11px] font-semibold text-[#0F766E] dark:text-teal-400">
                    Đang tải chặng...
                  </span>
                )}
              </div>
              <p className="text-xs text-stone-500 dark:text-slate-400">
                Bấm vào bất kỳ Chặng nào (như Chặng 1 đã hoàn thành) để ôn lại toàn bộ công thức Ngữ pháp, Hội thoại nghe, Bài tập nhanh và vào lại từng bài học.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {isViewingOtherUnit && (
                <button
                  type="button"
                  onClick={() => void handleSelectUnit(null)}
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  <span>Về Chặng đang học (Chặng {activeUnitNumber})</span>
                </button>
              )}
              <Link
                href="/roadmap"
                className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
              >
                <span>Bản đồ chi tiết</span>
                <ArrowRight className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />
              </Link>
            </div>
          </div>

          {/* All Units Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-6 gap-2">
            {allUnits.map((u) => {
              const isSelected = plan.current_unit_number === u.unit_number;
              const isDone = u.status === "completed";
              const isActiveFrontier = u.is_current_active;
              const isLockedUnit = u.status === "locked";
              const pct =
                u.total_lessons > 0
                  ? Math.round((u.completed_lessons / u.total_lessons) * 100)
                  : 0;

              return (
                <button
                  key={u.course_id}
                  type="button"
                  disabled={switchingUnit}
                  onClick={() =>
                    void handleSelectUnit(
                      u.unit_number === activeUnitNumber ? null : u.unit_number
                    )
                  }
                  title={`Chặng ${u.unit_number} (${u.hsk_tag}): ${u.short_title} — ${u.completed_lessons}/${u.total_lessons} bước`}
                  className={cn(
                    "group rounded-lg border p-2.5 text-left transition flex flex-col justify-between gap-2",
                    isSelected
                      ? "border-[#0F766E] bg-teal-50/90 dark:bg-teal-950/55 ring-1 ring-[#0F766E]/40"
                      : isDone
                      ? "border-emerald-500/35 bg-emerald-50/55 dark:bg-emerald-950/20 hover:border-[#0F766E]"
                      : isActiveFrontier
                      ? "border-amber-400/70 bg-amber-50/55 dark:bg-amber-950/20 hover:border-[#0F766E]"
                      : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/75 dark:bg-slate-950/60 hover:border-[#0F766E]/70"
                  )}
                >
                  <div className="space-y-1">
                    <div className="flex items-center justify-between gap-1">
                      <span
                        className={cn(
                          "inline-flex items-center gap-1 text-[11px] font-extrabold",
                          isSelected
                            ? "text-[#0F766E] dark:text-teal-300"
                            : isDone
                            ? "text-emerald-800 dark:text-emerald-300"
                            : "text-slate-900 dark:text-white"
                        )}
                      >
                        {isDone ? (
                          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400 shrink-0" />
                        ) : isActiveFrontier ? (
                          <Play className="h-3 w-3 fill-current text-[#0F766E] dark:text-teal-400 shrink-0" />
                        ) : isLockedUnit ? (
                          <Lock className="h-3 w-3 text-stone-400 dark:text-slate-500 shrink-0" />
                        ) : (
                          <Circle className="h-3 w-3 text-[#0F766E] shrink-0" />
                        )}
                        <span>Chặng {u.unit_number}</span>
                      </span>

                      <span
                        className={cn(
                          "rounded px-1.5 py-0.5 text-[9px] font-bold shrink-0",
                          isSelected
                            ? "bg-[#0F766E] text-white"
                            : isDone
                            ? "bg-emerald-600/15 text-emerald-800 dark:text-emerald-300"
                            : isActiveFrontier
                            ? "bg-amber-500/20 text-amber-800 dark:text-amber-300"
                            : "bg-stone-200/80 dark:bg-slate-800 text-stone-600 dark:text-slate-400"
                        )}
                      >
                        {u.hsk_tag}
                      </span>
                    </div>

                    <div className="text-[11px] font-semibold text-slate-800 dark:text-slate-200 leading-snug line-clamp-2 min-h-[2rem]">
                      {u.short_title}
                    </div>
                  </div>

                  <div className="space-y-1">
                    <div className="flex items-center justify-between text-[10px] font-semibold">
                      <span
                        className={cn(
                          isDone
                            ? "text-emerald-700 dark:text-emerald-300"
                            : isActiveFrontier
                            ? "text-[#0F766E] dark:text-teal-300"
                            : "text-stone-500 dark:text-slate-400"
                        )}
                      >
                        {isDone
                          ? "Đã xong • Ôn lại"
                          : isActiveFrontier
                          ? "Đang học"
                          : isLockedUnit
                          ? "Xem trước"
                          : "Đã mở"}
                      </span>
                      <span className="font-mono text-stone-600 dark:text-slate-400">
                        {u.completed_lessons}/{u.total_lessons}
                      </span>
                    </div>
                    <div className="h-1 w-full rounded bg-stone-200 dark:bg-slate-800 overflow-hidden">
                      <div
                        className={cn(
                          "h-full transition-all",
                          isDone ? "bg-emerald-600" : "bg-[#0F766E]"
                        )}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        </section>
      )}

      {/* =====================================================================
          STAR SECTION: TRỌNG TÂM NGỮ PHÁP HÔM NAY (Interactive Grammar Studio)
         ===================================================================== */}
      {grammarFocus && grammarPoints.length > 0 && activeGrammar && (
        <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
          <div className="h-1.5 w-full bg-[#0F766E]" />
          <div className="p-5 sm:p-6 space-y-5">
            {/* Banner when reviewing an earlier stage (like Chặng 1) or previewing a future stage */}
            {isViewingOtherUnit && displayedUnitInfo && (
              <div
                className={cn(
                  "rounded-lg border px-4 py-3 flex flex-wrap items-center justify-between gap-3 text-xs",
                  displayedUnitInfo.status === "completed"
                    ? "border-emerald-500/35 bg-emerald-50/80 dark:bg-emerald-950/30 text-emerald-900 dark:text-emerald-200"
                    : "border-amber-400/50 bg-amber-50/80 dark:bg-amber-950/30 text-amber-900 dark:text-amber-200"
                )}
              >
                <div className="space-y-0.5">
                  <div className="font-bold">
                    {displayedUnitInfo.status === "completed"
                      ? `Đang ôn lại Chặng ${displayedUnitInfo.unit_number} (${displayedUnitInfo.hsk_tag}) — bạn có thể xem lại toàn bộ công thức, nghe mẫu câu và làm lại cả ${displayedUnitInfo.total_lessons} bài!`
                      : `Đang xem trước Ngữ pháp & Bài tập nhanh Chặng ${displayedUnitInfo.unit_number} (${displayedUnitInfo.hsk_tag})`}
                  </div>
                  <div className="text-[11px] opacity-85">
                    Tiến độ lộ trình chính của bạn hiện đang ở Chặng {activeUnitNumber}.
                  </div>
                </div>
                <div className="flex flex-wrap items-center gap-2 shrink-0">
                  {displayedUnitInfo.status === "locked" && (
                    <button
                      type="button"
                      disabled={unlockingStage}
                      onClick={() =>
                        void handleUnlockDisplayedStage(displayedUnitInfo.stage_code)
                      }
                      className="inline-flex items-center gap-1.5 rounded-md bg-amber-600 hover:bg-amber-700 px-3 py-1.5 text-xs font-bold text-white transition"
                    >
                      <Unlock className="h-3.5 w-3.5" />
                      <span>
                        {unlockingStage
                          ? "Đang mở..."
                          : `Mở khóa học tự do (${displayedUnitInfo.hsk_tag})`}
                      </span>
                    </button>
                  )}
                  {displayedUnitInfo.status !== "locked" &&
                    displayedUnitInfo.first_lesson_id && (
                      <Link
                        href={`/lesson?id=${displayedUnitInfo.first_lesson_id}`}
                        className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3 py-1.5 text-xs font-bold text-white transition"
                      >
                        <BookOpen className="h-3.5 w-3.5" />
                        <span>
                          {displayedUnitInfo.status === "completed"
                            ? `Học lại từ Bài 1 (Chặng ${displayedUnitInfo.unit_number})`
                            : `Vào học Chặng ${displayedUnitInfo.unit_number}`}
                        </span>
                      </Link>
                    )}
                </div>
              </div>
            )}

            {/* Grammar Studio Header */}
            <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-3 border-b border-stone-200 dark:border-slate-800 pb-4">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] px-2.5 py-1 text-xs font-bold text-white">
                    <BookOpen className="h-3.5 w-3.5" />
                    {isViewingOtherUnit
                      ? `NGỮ PHÁP CHẶNG ${plan?.current_unit_number ?? 1}`
                      : "NGỮ PHÁP HÔM NAY"}
                  </span>
                  <span className="rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 px-2.5 py-1 text-xs font-semibold text-stone-600 dark:text-slate-300">
                    {grammarFocus.stage_label}
                  </span>
                </div>
                <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-snug pt-0.5">
                  {grammarFocus.focus_title_vi}
                </h2>
                {grammarFocus.tip_vi && (
                  <p className="text-xs text-stone-600 dark:text-slate-400 leading-relaxed">
                    {grammarFocus.tip_vi}
                  </p>
                )}
              </div>

              {grammarFocus.linked_grammar_lesson_id && (
                <Link
                  href={`/lesson?id=${grammarFocus.linked_grammar_lesson_id}`}
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3.5 py-2 text-xs font-bold text-white shrink-0 transition"
                >
                  <Play className="h-3.5 w-3.5 fill-current" />
                  <span>
                    {isViewingOtherUnit && displayedUnitInfo?.status === "completed"
                      ? `Ôn bài Chặng ${plan?.current_unit_number} đầy đủ`
                      : "Học bài đầy đủ"}
                  </span>
                </Link>
              )}
            </div>

            {/* 12-Col Split: Left 7 cols = Formula + Sai/Đúng + Audio Examples | Right 5 cols = 3-Question Quick Grammar Drill */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
              {/* LEFT: Grammar Points Tabs & Deep Dive */}
              <div className="lg:col-span-7 space-y-4">
                {/* Grammar Point Tabs */}
                <div className="flex flex-wrap items-center gap-1.5">
                  {grammarPoints.map((gp, idx) => (
                    <button
                      key={gp.id}
                      type="button"
                      onClick={() => setActiveGrammarIdx(idx)}
                      className={cn(
                        "rounded-md border px-3 py-1.5 text-xs font-bold transition",
                        activeGrammarIdx === idx
                          ? "bg-[#0F766E] border-[#0F766E] text-white"
                          : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                      )}
                    >
                      Công thức {idx + 1}/{grammarPoints.length}
                    </button>
                  ))}
                </div>

                {/* Active Grammar Card */}
                <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/85 dark:bg-slate-950/70 p-4 sm:p-5 space-y-4">
                  <div className="space-y-2">
                    <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                      {activeGrammar.title}
                    </h3>
                    <div className="rounded-lg border border-teal-600/30 bg-teal-50/90 dark:bg-teal-950/40 px-3.5 py-2.5 text-sm sm:text-base font-bold font-hanzi text-[#0F766E] dark:text-teal-300">
                      {activeGrammar.formula}
                    </div>
                    <p className="text-xs sm:text-sm text-stone-700 dark:text-slate-300 leading-relaxed">
                      {activeGrammar.explanation_vi}
                    </p>
                  </div>

                  {/* Sai vs Đúng Comparison Box */}
                  {(activeGrammar.wrong_example || activeGrammar.right_example) && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                      {activeGrammar.wrong_example && (
                        <div className="rounded-lg border border-rose-300/70 dark:border-rose-500/30 bg-rose-50/80 dark:bg-rose-950/25 p-3 space-y-1">
                          <div className="inline-flex items-center gap-1 text-[11px] font-bold text-rose-700 dark:text-rose-300">
                            <XCircle className="h-3.5 w-3.5" />
                            <span>Lỗi thường gặp (Tránh nói)</span>
                          </div>
                          <div className="text-sm font-semibold font-hanzi text-rose-900 dark:text-rose-200 line-through decoration-rose-500/70">
                            {activeGrammar.wrong_example}
                          </div>
                        </div>
                      )}

                      {activeGrammar.right_example && (
                        <div className="rounded-lg border border-emerald-400/60 dark:border-emerald-500/35 bg-emerald-50/80 dark:bg-emerald-950/25 p-3 space-y-1">
                          <div className="flex items-center justify-between gap-2">
                            <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-700 dark:text-emerald-300">
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              <span>Cách nói chuẩn bản xứ</span>
                            </span>
                            <button
                              type="button"
                              onClick={() =>
                                speakNativeAudio(
                                  activeGrammar.right_example,
                                  activeLanguage
                                )
                              }
                              className="inline-flex h-6 w-6 items-center justify-center rounded border border-emerald-500/30 bg-white dark:bg-slate-900 text-[#0F766E] dark:text-teal-300 hover:bg-teal-50 transition"
                              title="Nghe câu chuẩn"
                            >
                              <Volume2 className="h-3.5 w-3.5" />
                            </button>
                          </div>
                          <div className="text-base font-bold font-hanzi text-slate-900 dark:text-white">
                            {activeGrammar.right_example}
                          </div>
                          {activeGrammar.right_pinyin && (
                            <div className="text-[11px] font-mono text-[#0F766E] dark:text-teal-400">
                              {activeGrammar.right_pinyin}
                            </div>
                          )}
                          {activeGrammar.right_meaning_vi && (
                            <div className="text-[11px] text-stone-600 dark:text-slate-300">
                              → {activeGrammar.right_meaning_vi}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Application Example Sentences */}
                  {activeGrammar.examples.length > 0 && (
                    <div className="space-y-2 pt-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-[11px] font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
                          Ví dụ áp dụng thực tế ({activeGrammar.examples.length} câu — bấm loa để nghe)
                        </span>
                      </div>
                      <div
                        className={cn(
                          "grid gap-2",
                          activeGrammar.examples.length >= 3
                            ? "grid-cols-1 sm:grid-cols-2"
                            : "grid-cols-1"
                        )}
                      >
                        {activeGrammar.examples.map((ex, eIdx) => (
                          <div
                            key={eIdx}
                            className="flex items-start justify-between gap-2.5 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3"
                          >
                            <div className="space-y-0.5 min-w-0">
                              <div className="text-base font-bold font-hanzi text-slate-900 dark:text-white leading-snug">
                                {ex.hanzi}
                              </div>
                              {ex.pinyin && (
                                <div className="text-xs font-mono text-[#0F766E] dark:text-teal-400">
                                  {ex.pinyin}
                                </div>
                              )}
                              {ex.meaning_vi && (
                                <div className="text-xs text-stone-600 dark:text-slate-400">
                                  → {ex.meaning_vi}
                                </div>
                              )}
                            </div>
                            <button
                              type="button"
                              onClick={() => speakNativeAudio(ex.hanzi, activeLanguage)}
                              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50 transition"
                              title="Nghe phát âm ví dụ"
                            >
                              <Volume2 className="h-4 w-4" />
                            </button>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* RIGHT: Interactive Grammar & Listening Quick Drills (10 questions incl. audio drills) */}
              {quickDrills.length > 0 && (
                <div className="lg:col-span-5 flex flex-col">
                  <GrammarQuickDrillsPanel
                    drills={quickDrills}
                    languageCode={activeLanguage}
                    eyebrow={
                      isViewingOtherUnit
                        ? `Luyện nhanh Ngữ pháp & Nghe Chặng ${plan?.current_unit_number ?? 1}`
                        : "Luyện nhanh Ngữ pháp & Nghe tại chỗ"
                    }
                    footerCtaHref={
                      isViewingOtherUnit
                        ? grammarFocus.linked_grammar_lesson_id
                          ? `/lesson?id=${grammarFocus.linked_grammar_lesson_id}`
                          : "/roadmap"
                        : primaryLesson
                        ? `/lesson?id=${primaryLesson.lesson_id}`
                        : undefined
                    }
                    footerCtaLabel={
                      isViewingOtherUnit
                        ? grammarFocus.linked_grammar_lesson_id
                          ? `Vào bài Chặng ${plan?.current_unit_number}`
                          : "Mở lộ trình để mở khóa"
                        : primaryLesson
                        ? `Làm trọn bài (+${primaryLesson.xp_reward} XP)`
                        : undefined
                    }
                  />
                </div>
              )}
            </div>

            {/* Integrated Listening Dialogue Examples for Today's Grammar */}
            {listeningExamples.length > 0 && (
              <GrammarListeningPlayer
                examples={listeningExamples}
                languageCode={activeLanguage}
                title={
                  isZh
                    ? `Ví dụ Nghe hội thoại ứng dụng Ngữ pháp Chặng ${plan?.current_unit_number ?? 1}`
                    : "Listening Dialogue Examples for Today's Grammar"
                }
                subtitle="Bấm Nghe toàn bộ hoặc nghe từng câu ở tốc độ 0.75x / 1.0x — thử bật chế độ Ẩn chữ Hán để luyện phản xạ tai!"
                showListeningLabLink
              />
            )}
          </div>
        </section>
      )}

      {/* MIDDLE ROW: Today's Lesson Roadmap Track (7 cols) + Grammar-First Daily Missions (5 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* LEFT: Today's Lesson & Current Unit Milestone Track */}
        <section className="lg:col-span-7 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none flex flex-col justify-between">
          <div>
            <div
              className={cn(
                "h-1 w-full",
                isCheckpointToday ? "bg-amber-500" : "bg-[#0F766E]"
              )}
            />

            <div className="p-5 sm:p-6 space-y-4">
              {/* Top Meta Badges */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-bold border",
                      isCheckpointToday
                        ? "bg-amber-50 dark:bg-amber-950/50 border-amber-400/50 text-amber-800 dark:text-amber-300"
                        : "bg-teal-50 dark:bg-teal-950/50 border-teal-600/30 text-[#0F766E] dark:text-teal-300"
                    )}
                  >
                    {isCheckpointToday ? (
                      <>
                        <ShieldCheck className="h-3.5 w-3.5" />
                        BÀI KIỂM TRA CHẶNG HÔM NAY
                      </>
                    ) : (
                      <>
                        <Compass className="h-3.5 w-3.5" />
                        BÀI HỌC TRÊN LỘ TRÌNH
                      </>
                    )}
                  </span>

                  {plan && (
                    <span className="text-xs font-semibold text-stone-500 dark:text-slate-400">
                      Đã xong {plan.completed_lessons_count}/{plan.total_lessons_count} bài ({plan.roadmap_completion_percent}%)
                    </span>
                  )}
                </div>

                {primaryLesson && (
                  <span className="text-xs font-bold text-amber-700 dark:text-amber-300">
                    {primaryLesson.estimated_minutes} phút • +{primaryLesson.xp_reward} XP
                  </span>
                )}
              </div>

              {/* Active Lesson Info (reflects selected Chặng when browsing/reviewing another stage!) */}
              {isViewingOtherUnit && displayedUnitInfo ? (
                <div className="space-y-1.5">
                  <div className="text-xs font-semibold text-[#0F766E] dark:text-teal-400">
                    Chặng {displayedUnitInfo.unit_number}/{plan?.total_units} • {displayedUnitInfo.hsk_tag}
                  </div>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-snug">
                    {displayedUnitInfo.short_title}
                  </h2>
                  <p className="text-xs text-stone-600 dark:text-slate-400 leading-relaxed">
                    {displayedUnitInfo.status === "completed"
                      ? `Bạn đã hoàn thành ${displayedUnitInfo.completed_lessons}/${displayedUnitInfo.total_lessons} bước của Chặng ${displayedUnitInfo.unit_number}. Bấm vào bất kỳ bài nào bên dưới để học lại.`
                      : displayedUnitInfo.status === "locked"
                      ? `Chặng ${displayedUnitInfo.unit_number} đang chờ mở theo lộ trình tuần tự — bạn có thể xem trước Ngữ pháp ở trên hoặc bấm mở khóa học tự do.`
                      : `Chọn một bước bên dưới để tiếp tục học Chặng ${displayedUnitInfo.unit_number}.`}
                  </p>
                </div>
              ) : primaryLesson ? (
                <div className="space-y-1.5">
                  <div className="text-xs font-semibold text-stone-500 dark:text-slate-400">
                    {plan?.current_unit_title}
                  </div>
                  <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-snug">
                    {primaryLesson.title}
                  </h2>
                  {data.recommended_next_lesson?.summary && (
                    <p className="text-xs text-stone-600 dark:text-slate-400 leading-relaxed">
                      {data.recommended_next_lesson.summary}
                    </p>
                  )}
                </div>
              ) : (
                <div className="rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/30 p-4 text-sm font-semibold text-emerald-800 dark:text-emerald-200 flex items-center gap-2.5">
                  <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
                  <span>
                    Xuất sắc! Bạn đã hoàn thành toàn bộ {data.total_lessons_count} bài trên lộ trình này!
                  </span>
                </div>
              )}

              {/* Visual 4-Step Unit Milestone Stepper (3 Lessons -> 1 Checkpoint) */}
              {plan && plan.current_unit_steps.length > 0 && (
                <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950/70 p-4 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                    <span className="font-bold text-slate-800 dark:text-slate-200">
                      Tiến độ Chặng {plan.current_unit_number} ({plan.current_unit_completed}/{plan.current_unit_total} bước)
                    </span>
                    {!isViewingOtherUnit && plan.next_checkpoint ? (
                      <span
                        className={cn(
                          "font-semibold",
                          plan.next_checkpoint.is_ready
                            ? "text-amber-700 dark:text-amber-300"
                            : "text-[#0F766E] dark:text-teal-400"
                        )}
                      >
                        {plan.next_checkpoint.is_ready
                          ? `Đã mở khóa Kiểm tra Chặng ${plan.next_checkpoint.checkpoint_number}!`
                          : `Còn ${plan.next_checkpoint.lessons_remaining} bài nữa → Kiểm tra Chặng ${plan.next_checkpoint.checkpoint_number}`}
                      </span>
                    ) : isViewingOtherUnit && displayedUnitInfo?.status === "locked" ? (
                      <button
                        type="button"
                        disabled={unlockingStage}
                        onClick={() =>
                          void handleUnlockDisplayedStage(displayedUnitInfo.stage_code)
                        }
                        className="font-bold text-amber-700 dark:text-amber-300 hover:underline"
                      >
                        {unlockingStage
                          ? "Đang mở khóa..."
                          : `Mở khóa ${displayedUnitInfo.hsk_tag} để học ngay →`}
                      </button>
                    ) : null}
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-2">
                    {plan.current_unit_steps.map((step) => {
                      const canOpen = step.status !== "locked";
                      const cardContent = (
                        <div
                          className={cn(
                            "rounded-lg border p-2.5 transition h-full flex flex-col justify-between gap-1.5",
                            step.is_today_target
                              ? step.is_gatekeeper
                                ? "border-amber-500 bg-amber-50/90 dark:bg-amber-950/40 ring-1 ring-amber-500/40"
                                : "border-[#0F766E] bg-teal-50/80 dark:bg-teal-950/40 ring-1 ring-[#0F766E]/30"
                              : step.status === "completed"
                              ? "border-emerald-500/35 bg-emerald-50/60 dark:bg-emerald-950/20"
                              : step.is_gatekeeper
                              ? "border-amber-400/40 bg-amber-50/40 dark:bg-amber-950/15 border-dashed"
                              : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900/70 opacity-85"
                          )}
                        >
                          <div className="flex items-center justify-between gap-1">
                            {renderStepNodeIcon(step)}
                            {step.is_today_target && (
                              <span
                                className={cn(
                                  "rounded px-1.5 py-0.5 text-[10px] font-bold",
                                  step.is_gatekeeper
                                    ? "bg-amber-600 text-white"
                                    : "bg-[#0F766E] text-white"
                                )}
                              >
                                Hôm nay
                              </span>
                            )}
                            {!step.is_today_target && step.status === "completed" && (
                              <span className="rounded bg-emerald-100 dark:bg-emerald-950/60 px-1.5 py-0.5 text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
                                Ôn lại • {step.best_score}%
                              </span>
                            )}
                          </div>
                          <div>
                            <div
                              className={cn(
                                "text-xs font-bold leading-tight",
                                step.is_gatekeeper
                                  ? "text-amber-900 dark:text-amber-200"
                                  : "text-slate-900 dark:text-white"
                              )}
                            >
                              {step.short_label}
                            </div>
                            <div className="text-[10px] text-stone-500 dark:text-slate-400 mt-0.5 line-clamp-1">
                              {step.is_gatekeeper
                                ? `Đạt >= 80% • +${step.xp_reward} XP`
                                : `${step.estimated_minutes} phút • +${step.xp_reward} XP`}
                            </div>
                          </div>
                        </div>
                      );

                      return canOpen ? (
                        <Link
                          key={step.lesson_id}
                          href={`/lesson?id=${step.lesson_id}`}
                          className="block hover:opacity-95"
                        >
                          {cardContent}
                        </Link>
                      ) : (
                        <div key={step.lesson_id}>{cardContent}</div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Primary Action Footer */}
          <div className="px-5 sm:px-6 py-4 bg-[#FAF9F5]/80 dark:bg-slate-950/60 border-t border-stone-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-3">
            <div className="text-xs text-stone-600 dark:text-slate-400">
              {plan && plan.completed_today_count > 0 ? (
                <span className="font-semibold text-emerald-700 dark:text-emerald-400">
                  Hôm nay bạn đã hoàn thành {plan.completed_today_count} bài — tiếp tục giữ đà nhé!
                </span>
              ) : (
                <span>
                  Mục tiêu hôm nay: hoàn thành{" "}
                  <strong className="text-slate-900 dark:text-white">
                    {plan?.daily_lesson_target ?? 1} bài
                  </strong>{" "}
                  ({dailyGoalMinutes} phút)
                </span>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <Link
                href="/roadmap"
                className="inline-flex items-center gap-1.5 rounded-md border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-3.5 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
              >
                <Compass className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />
                <span>Xem bản đồ 12 Chặng</span>
              </Link>
              {primaryLesson && (
                <Link
                  href={`/lesson?id=${primaryLesson.lesson_id}`}
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                >
                  <Play className="h-3.5 w-3.5 fill-current" />
                  <span>
                    {isCheckpointToday
                      ? "Làm Bài Kiểm Tra Chặng ngay"
                      : "Vào Bài học Ngữ pháp hôm nay"}
                  </span>
                </Link>
              )}
            </div>
          </div>
        </section>

        {/* RIGHT: Grammar-Focused Daily Missions Checklist & Pace Selector */}
        <section className="lg:col-span-5 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 flex flex-col justify-between gap-4 shadow-none">
          <div className="space-y-4">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white">
                  Nhiệm vụ Ngữ pháp hôm nay
                </h2>
                <p className="text-xs text-stone-500 dark:text-slate-400">
                  Học công thức → Luyện xếp câu → Chốt kiểm tra chặng
                </p>
              </div>
              <span className="rounded-md border border-teal-600/25 bg-teal-50 dark:bg-teal-950/50 px-2.5 py-1 text-xs font-bold text-[#0F766E] dark:text-teal-300">
                {plan?.completed_missions_count ?? 0}/{plan?.daily_missions.length ?? 3} xong
              </span>
            </div>

            <div className="h-2 w-full rounded bg-stone-100 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-[#0F766E] transition-all duration-300"
                style={{ width: `${missionProgressPct}%` }}
              />
            </div>

            <div className="space-y-2.5">
              {(plan?.daily_missions || []).map((mission, idx) => (
                <Link
                  key={mission.mission_id}
                  href={mission.action_href}
                  className={cn(
                    "group flex items-start justify-between gap-3 rounded-lg border p-3.5 transition",
                    mission.completed
                      ? "border-emerald-500/30 bg-emerald-50/50 dark:bg-emerald-950/20"
                      : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E]"
                  )}
                >
                  <div className="flex items-start gap-2.5 min-w-0">
                    <div
                      className={cn(
                        "mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md text-[11px] font-bold",
                        mission.completed
                          ? "bg-emerald-600 text-white"
                          : mission.category === "checkpoint"
                          ? "bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border border-amber-400/50"
                          : "bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border border-stone-300 dark:border-slate-700"
                      )}
                    >
                      {mission.completed ? (
                        <CheckCircle2 className="h-3.5 w-3.5" />
                      ) : (
                        idx + 1
                      )}
                    </div>
                    <div className="min-w-0">
                      <div
                        className={cn(
                          "text-xs font-bold leading-snug",
                          mission.completed
                            ? "text-emerald-800 dark:text-emerald-200 line-through"
                            : "text-slate-900 dark:text-white"
                        )}
                      >
                        {mission.title_vi}
                      </div>
                      <p className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5 line-clamp-2">
                        {mission.subtitle_vi}
                      </p>
                    </div>
                  </div>

                  <div className="shrink-0 flex flex-col items-end gap-1">
                    <span className="text-[10px] font-bold text-amber-700 dark:text-amber-300">
                      +{mission.xp_reward} XP
                    </span>
                    <span className="inline-flex items-center gap-0.5 text-[11px] font-bold text-[#0F766E] dark:text-teal-400 group-hover:underline">
                      {mission.completed ? "Làm thêm" : mission.action_label_vi}
                      <ArrowRight className="h-3 w-3" />
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          </div>

          {/* Daily Commitment Pace Selector */}
          <div className="pt-3 border-t border-stone-200 dark:border-slate-800 space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-stone-600 dark:text-slate-400">
                Mục tiêu mỗi ngày của bạn:
              </span>
              <span className="text-[11px] text-stone-500 dark:text-slate-400">
                {dailyGoalMinutes} phút/ngày
              </span>
            </div>
            <div className="grid grid-cols-4 gap-1.5">
              {DAILY_PACE_OPTIONS.map((opt) => {
                const active = dailyGoalMinutes === opt.minutes;
                return (
                  <button
                    key={opt.minutes}
                    type="button"
                    disabled={savingGoal !== null}
                    onClick={() => void handleUpdateDailyGoal(opt.minutes)}
                    className={cn(
                      "rounded-md border px-2 py-1.5 text-center transition",
                      active
                        ? "bg-[#0F766E] border-[#0F766E] text-white"
                        : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                    )}
                  >
                    <div className="text-xs font-bold leading-none">{opt.label}</div>
                    <div
                      className={cn(
                        "text-[10px] mt-0.5",
                        active ? "text-teal-100" : "text-stone-500 dark:text-slate-400"
                      )}
                    >
                      {opt.hint}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </section>
      </div>

      {/* UPCOMING TRAIL PREVIEW: Next Steps Leading Into & Beyond Next Checkpoint */}
      {plan && plan.upcoming_nodes.length > 0 && (
        <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3.5 shadow-none">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm sm:text-base font-bold text-slate-900 dark:text-white">
                Nhịp học sắp tới (Hoàn thành bài chuyên đề → Kiểm tra Chặng)
              </h2>
              <p className="text-xs text-stone-500 dark:text-slate-400">
                Hoàn thành lần lượt từng bước để mở khóa bài kiểm tra tổng hợp và nâng cấp độ.
              </p>
            </div>
            <Link
              href="/roadmap"
              className="inline-flex items-center gap-1 text-xs font-bold text-[#0F766E] dark:text-teal-400 hover:underline"
            >
              <span>Mở bản đồ đầy đủ ({plan.total_lessons_count} bài)</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5">
            {plan.upcoming_nodes.map((node, i) => {
              const isUnlocked = node.status !== "locked";
              const body = (
                <div
                  className={cn(
                    "rounded-lg border p-3 h-full flex flex-col justify-between gap-2 transition",
                    node.is_today_target
                      ? "border-[#0F766E] bg-teal-50/70 dark:bg-teal-950/35"
                      : node.is_gatekeeper
                      ? "border-amber-400/60 bg-amber-50/60 dark:bg-amber-950/25"
                      : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/60 dark:bg-slate-950/50"
                  )}
                >
                  <div className="flex items-center justify-between gap-1.5">
                    <span
                      className={cn(
                        "rounded px-1.5 py-0.5 text-[10px] font-bold",
                        node.is_today_target
                          ? "bg-[#0F766E] text-white"
                          : node.is_gatekeeper
                          ? "bg-amber-600 text-white"
                          : "bg-stone-200/80 dark:bg-slate-800 text-stone-600 dark:text-slate-300"
                      )}
                    >
                      {node.is_today_target
                        ? "Hôm nay"
                        : node.is_gatekeeper
                        ? "Kiểm tra"
                        : `Bước +${i}`}
                    </span>
                    <span className="text-[10px] font-semibold text-stone-500 dark:text-slate-400">
                      +{node.xp_reward} XP
                    </span>
                  </div>

                  <div className="space-y-0.5">
                    <div className="text-xs font-bold text-slate-900 dark:text-white leading-snug line-clamp-2">
                      {node.title}
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-[11px] pt-1 border-t border-stone-200/70 dark:border-slate-800">
                    <span className="text-stone-500 dark:text-slate-400">
                      {node.estimated_minutes} phút
                    </span>
                    {isUnlocked ? (
                      <span className="font-bold text-[#0F766E] dark:text-teal-400">
                        Học ngay →
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-stone-400 dark:text-slate-500">
                        <Lock className="h-3 w-3" /> Chờ mở
                      </span>
                    )}
                  </div>
                </div>
              );

              return isUnlocked ? (
                <Link key={node.lesson_id} href={`/lesson?id=${node.lesson_id}`}>
                  {body}
                </Link>
              ) : (
                <div key={node.lesson_id}>{body}</div>
              );
            })}
          </div>
        </section>
      )}

      {/* SECONDARY DOCK: Practice Tools Aligned With Current Stage + 4 Skills */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Practice aligned to current stage */}
        <section className="lg:col-span-7 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3 shadow-none">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
              Ôn tập bổ trợ cho chặng hiện tại ({practiceLevelLabel})
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <Link
              href={`/vocabulary?tab=quiz&level=${encodeURIComponent(practiceLevel)}`}
              className="group rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E] p-3.5 flex flex-col justify-between gap-2.5 transition"
            >
              <div className="space-y-1.5">
                <ClipboardCheck className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
                <div className="text-xs font-bold text-slate-900 dark:text-white">
                  Điền từ vào câu
                </div>
                <p className="text-[11px] text-stone-500 dark:text-slate-400 leading-snug">
                  Áp dụng cấu trúc ngữ pháp vào ngữ cảnh thực tế {practiceLevelLabel}.
                </p>
              </div>
              <span className="text-[11px] font-bold text-[#0F766E] dark:text-teal-400 group-hover:underline">
                Làm bài tập →
              </span>
            </Link>

            <Link
              href={`/vocabulary?tab=flashcard&level=${encodeURIComponent(practiceLevel)}`}
              className="group rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E] p-3.5 flex flex-col justify-between gap-2.5 transition"
            >
              <div className="space-y-1.5">
                <Layers className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
                <div className="text-xs font-bold text-slate-900 dark:text-white">
                  Flashcard {practiceLevelLabel}
                </div>
                <p className="text-[11px] text-stone-500 dark:text-slate-400 leading-snug">
                  Lật thẻ 20 từ kèm Pinyin, Hán-Việt & loa đọc chuẩn.
                </p>
              </div>
              <span className="text-[11px] font-bold text-[#0F766E] dark:text-teal-400 group-hover:underline">
                Học thẻ ngay →
              </span>
            </Link>

            <Link
              href="/exams"
              className="group rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E] p-3.5 flex flex-col justify-between gap-2.5 transition"
            >
              <div className="space-y-1.5">
                <GraduationCap className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
                <div className="text-xs font-bold text-slate-900 dark:text-white">
                  {isZh ? "Đề thi thử HSK" : "Đề TOEIC / IELTS"}
                </div>
                <p className="text-[11px] text-stone-500 dark:text-slate-400 leading-snug">
                  Thi thử tổng hợp có chấm điểm & giải thích chi tiết ngữ pháp.
                </p>
              </div>
              <span className="text-[11px] font-bold text-[#0F766E] dark:text-teal-400 group-hover:underline">
                Vào phòng thi →
              </span>
            </Link>
          </div>
        </section>

        {/* 4 Skills Compact Grid */}
        <section className="lg:col-span-5 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3 shadow-none">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
              Luyện 4 kỹ năng chuyên sâu
            </span>
            <Link
              href="/analytics"
              className="inline-flex items-center gap-1 text-xs font-semibold text-[#0F766E] dark:text-teal-400 hover:underline"
            >
              <BarChart3 className="h-3.5 w-3.5" />
              <span>Tiến độ 6 trục</span>
            </Link>
          </div>

          <div className="grid grid-cols-2 gap-2.5">
            {FOUR_SKILLS_LINKS.map((sk) => {
              const Icon = sk.icon;
              return (
                <Link
                  key={sk.href}
                  href={sk.href}
                  className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E] p-3 space-y-1 transition"
                >
                  <div className="flex items-center gap-1.5 text-xs font-bold text-slate-900 dark:text-white">
                    <Icon className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400 shrink-0" />
                    <span>{sk.title}</span>
                  </div>
                  <p className="text-[11px] text-stone-500 dark:text-slate-400 leading-snug">
                    {sk.sub}
                  </p>
                </Link>
              );
            })}
          </div>
        </section>
      </div>
    </div>
  );
}
