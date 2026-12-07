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
  ShieldCheck,
  Trophy,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import { DashboardOverview, UnitStepNode } from "@/types";
import { cn } from "@/lib/utils";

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

  const loadDashboard = useCallback(async () => {
    if (isLoadingAuth) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.getDashboardOverview(activeLanguage);
      setData(res);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }, [activeLanguage, isLoadingAuth]);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const handleUpdateDailyGoal = async (minutes: number) => {
    setSavingGoal(minutes);
    try {
      await apiClient.updatePreferences({ daily_goal_minutes: minutes });
      await refreshUser();
      const res = await apiClient.getDashboardOverview(activeLanguage);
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
      href: "/listening",
      icon: Headphones,
      title: "Luyện nghe",
      sub: isZh ? "Nghe hiểu HSK 1–6 & chép chính tả" : "Nghe hiểu & chép chính tả",
    },
    {
      href: "/reading",
      icon: BookOpen,
      title: "Đọc hiểu",
      sub: isZh ? "Chạm từng từ tra Pinyin & Hán-Việt" : "Đọc hiểu chạm từ tra nghĩa",
    },
    {
      href: "/writing",
      icon: PenTool,
      title: isZh ? "Viết & Chữ Hán" : "Luyện viết",
      sub: isZh ? "Tập thứ tự nét & xếp câu HSK" : "Chấm luận AI & xếp câu",
    },
    {
      href: "/speaking",
      icon: Mic,
      title: "Luyện nói AI",
      sub: isZh ? "Hội thoại tình huống & HSKK" : "Hội thoại AI & IELTS Speaking",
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
            {plan && (
              <span className="text-stone-500 dark:text-slate-400">
                Chặng {plan.current_unit_number}/{plan.total_units} • {plan.current_stage_code}
              </span>
            )}
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
            Chào {cleanName}, lộ trình hôm nay đã sẵn sàng
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-slate-400">
            {plan?.motivation_message_vi ||
              (isZh
                ? "Học đều 3 bài chuyên đề rồi làm 1 Bài Kiểm Tra Chặng để giữ đà tiến bộ rõ ràng."
                : "Hoàn thành bài học hôm nay để tiến gần hơn tới bài kiểm tra chặng tiếp theo.")}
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

      {/* HERO: Today's Lesson Spotlight (7 cols) + Daily Missions Checklist (5 cols) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* LEFT: Today's Lesson & Current Unit Milestone Track */}
        <section className="lg:col-span-7 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none flex flex-col justify-between">
          <div>
            {/* Accent Top Bar */}
            <div
              className={cn(
                "h-1.5 w-full",
                isCheckpointToday ? "bg-amber-500" : "bg-[#0F766E]"
              )}
            />

            <div className="p-5 sm:p-6 space-y-5">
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
                        BÀI HỌC HÔM NAY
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

              {/* Active Lesson Info */}
              {primaryLesson ? (
                <div className="space-y-2">
                  <div className="text-xs font-semibold text-stone-500 dark:text-slate-400">
                    {plan?.current_unit_title}
                  </div>
                  <h2 className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white leading-snug">
                    {primaryLesson.title}
                  </h2>
                  {data.recommended_next_lesson?.summary && (
                    <p className="text-xs sm:text-sm text-stone-600 dark:text-slate-400 leading-relaxed">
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
                    {plan.next_checkpoint && (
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
                    )}
                  </div>

                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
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
                              <span className="text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
                                {step.best_score}%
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
                <span>Xem toàn bộ lộ trình</span>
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
                      : "Bắt đầu Bài học hôm nay"}
                  </span>
                </Link>
              )}
            </div>
          </div>
        </section>

        {/* RIGHT: Daily Missions Checklist & Pace Selector */}
        <section className="lg:col-span-5 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 flex flex-col justify-between gap-4 shadow-none">
          <div className="space-y-4">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white">
                  Nhiệm vụ hôm nay
                </h2>
                <p className="text-xs text-stone-500 dark:text-slate-400">
                  Hoàn thành đủ 3 bước mỗi ngày để duy trì động lực
                </p>
              </div>
              <span className="rounded-md border border-teal-600/25 bg-teal-50 dark:bg-teal-950/50 px-2.5 py-1 text-xs font-bold text-[#0F766E] dark:text-teal-300">
                {plan?.completed_missions_count ?? 0}/{plan?.daily_missions.length ?? 3} xong
              </span>
            </div>

            {/* Thin Daily Mission Bar */}
            <div className="h-2 w-full rounded bg-stone-100 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-[#0F766E] transition-all duration-300"
                style={{ width: `${missionProgressPct}%` }}
              />
            </div>

            {/* 3 Concrete Clickable Missions */}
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
                Nhịp học sắp tới (Cứ 3 bài học → 1 Bài Kiểm Tra Chặng)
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
              href={`/vocabulary?tab=quiz&level=${encodeURIComponent(practiceLevel)}`}
              className="group rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 hover:border-[#0F766E] p-3.5 flex flex-col justify-between gap-2.5 transition"
            >
              <div className="space-y-1.5">
                <ClipboardCheck className="h-4 w-4 text-[#0F766E] dark:text-teal-400" />
                <div className="text-xs font-bold text-slate-900 dark:text-white">
                  Bài tập Điền từ
                </div>
                <p className="text-[11px] text-stone-500 dark:text-slate-400 leading-snug">
                  Điền từ vào câu, chọn nghĩa và ghép cặp theo cấp độ.
                </p>
              </div>
              <span className="text-[11px] font-bold text-[#0F766E] dark:text-teal-400 group-hover:underline">
                Làm bài tập →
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
                  Thi thử tổng hợp có chấm điểm & giải thích chi tiết.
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
