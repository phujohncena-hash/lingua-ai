"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Compass,
  Flame,
  GraduationCap,
  Headphones,
  Layers,
  Mic,
  PenTool,
  Play,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import { DashboardOverview } from "@/types";

export default function MainDashboardPage() {
  const { activeLanguage, isLoadingAuth } = useApp();
  const [data, setData] = useState<DashboardOverview | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isLoadingAuth) return;
    let isMounted = true;
    setLoading(true);
    setError(null);

    apiClient
      .getDashboardOverview(activeLanguage)
      .then((res) => {
        if (isMounted) setData(res);
      })
      .catch((err: Error) => {
        if (isMounted) setError(err.message);
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [activeLanguage, isLoadingAuth]);

  if (loading || isLoadingAuth) {
    return (
      <div className="space-y-5 animate-pulse">
        <div className="h-24 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div
              key={i}
              className="h-36 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800"
            />
          ))}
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
  const dailyGoalPct = Math.min(
    100,
    Math.round((data.today_studied_minutes / Math.max(1, data.daily_goal_minutes)) * 100)
  );
  const cleanName = (data.user_full_name || "bạn").replace(/\s*\(.*?\)\s*/g, "").trim();

  const MAIN_START_CARDS = [
    {
      href: "/vocabulary?tab=flashcard",
      icon: Layers,
      badge: "Phổ biến nhất",
      title: "Flashcard 20 từ ngẫu nhiên",
      desc: isZh
        ? "Lật thẻ học nhanh 20 từ ngẫu nhiên theo HSK 1–6, có loa đọc chuẩn & câu ví dụ."
        : "Lật thẻ học nhanh 20 từ tiếng Anh ngẫu nhiên kèm phát âm IPA & ví dụ.",
      cta: "Học 20 thẻ ngay",
      primary: true,
    },
    {
      href: "/vocabulary?tab=quiz",
      icon: ClipboardCheck,
      badge: "Ôn luyện thực chiến",
      title: "Bài tập Điền câu & Điền từ",
      desc: isZh
        ? "Điền từ vào chỗ trống trong câu, chọn nghĩa, nghe gõ từ/Pinyin và ghép cặp."
        : "Điền từ vào câu, chọn nghĩa đúng, nghe gõ từ và ghép cặp ôn tập.",
      cta: "Làm bài tập ngay",
      primary: false,
    },
    {
      href: "/roadmap",
      icon: Compass,
      badge: `${data.completed_lessons_count}/${data.total_lessons_count} bài`,
      title: "Lộ trình bài học",
      desc: isZh
        ? "Học bài bản từng bước từ Pinyin, HSK 1 đến HSK 6–9 với lý thuyết & bài tập ngắn."
        : "Học tiếng Anh theo lộ trình CEFR A1 → C2 với bài tập ngữ pháp & từ vựng.",
      cta: "Mở lộ trình học",
      primary: false,
    },
    {
      href: "/exams",
      icon: GraduationCap,
      badge: isZh ? "12 đề HSK" : "TOEIC & IELTS",
      title: "Luyện đề thi thử",
      desc: isZh
        ? "Làm đề HSK 1–6, HSK 3.0 & HSKK có chấm điểm ngay và giải thích chi tiết từng câu."
        : "Đề mô phỏng TOEIC & IELTS có giải thích chi tiết ngữ pháp và mẹo làm bài.",
      cta: "Vào phòng thi",
      primary: false,
    },
  ];

  const FOUR_SKILLS_LINKS = [
    {
      href: "/listening",
      icon: Headphones,
      title: "Luyện nghe",
      sub: isZh ? "13 bài nghe HSK 1–6 & chép chính tả" : "Nghe hiểu & chép chính tả",
    },
    {
      href: "/reading",
      icon: BookOpen,
      title: "Đọc hiểu",
      sub: isZh ? "11 bài đọc chạm từng từ tra nghĩa" : "Đọc hiểu chạm từ tra nghĩa",
    },
    {
      href: "/writing",
      icon: PenTool,
      title: isZh ? "Viết & Chữ Hán" : "Luyện viết",
      sub: isZh ? "80 chữ Hán tập nét • 30 câu xếp từ" : "Chấm luận AI & xếp câu",
    },
    {
      href: "/speaking",
      icon: Mic,
      title: "Luyện nói AI",
      sub: isZh ? "12 tình huống giao tiếp & HSKK" : "Hội thoại AI & IELTS Speaking",
    },
  ];

  return (
    <div className="space-y-6 pb-8">
      {/* Compact Friendly Welcome Row */}
      <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-5 py-4 shadow-none flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
            Chào {cleanName}, hôm nay bạn muốn ôn gì?
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-slate-400 mt-0.5">
            {isZh
              ? "Chọn ngay 1 mục bên dưới để bắt đầu học Tiếng Trung thật gọn gàng."
              : "Chọn ngay 1 mục bên dưới để bắt đầu học Tiếng Anh."}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 shrink-0">
          <div className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 px-3 py-2 min-w-[155px]">
            <div className="flex items-center justify-between text-[11px] text-stone-600 dark:text-slate-400">
              <span className="inline-flex items-center gap-1 font-medium">
                <Clock className="h-3.5 w-3.5 text-[#0F766E]" />
                Hôm nay
              </span>
              <span className="font-bold text-slate-900 dark:text-white">
                {data.today_studied_minutes}/{data.daily_goal_minutes}p
              </span>
            </div>
            <div className="mt-1.5 h-1.5 w-full rounded-full bg-stone-200 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full bg-[#0F766E] rounded-full transition-all"
                style={{ width: `${dailyGoalPct}%` }}
              />
            </div>
          </div>

          <div className="inline-flex items-center gap-2 rounded-lg border border-amber-300/80 dark:border-amber-500/30 bg-amber-50 dark:bg-amber-950/30 px-3 py-2">
            <Flame className="h-4 w-4 fill-amber-500 text-amber-500" />
            <div className="text-xs font-bold text-amber-800 dark:text-amber-300">
              {data.current_streak_days} ngày liên tiếp
            </div>
          </div>
        </div>
      </section>

      {/* 4 Big Crystal-Clear Entry Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {MAIN_START_CARDS.map((card) => {
          const Icon = card.icon;
          return (
            <Link
              key={card.href}
              href={card.href}
              className={`group rounded-xl border p-5 flex flex-col justify-between gap-4 transition ${
                card.primary
                  ? "bg-[#0F766E] border-[#0F766E] text-white hover:bg-teal-800"
                  : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 hover:border-[#0F766E] text-slate-900 dark:text-white"
              }`}
            >
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <div
                    className={`flex h-9 w-9 items-center justify-center rounded-lg ${
                      card.primary
                        ? "bg-white/15 text-white"
                        : "bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-400"
                    }`}
                  >
                    <Icon className="h-5 w-5" />
                  </div>
                  <span
                    className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                      card.primary
                        ? "bg-white/15 text-white"
                        : "bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300"
                    }`}
                  >
                    {card.badge}
                  </span>
                </div>

                <h2 className="text-base font-bold leading-snug">{card.title}</h2>
                <p
                  className={`text-xs leading-relaxed ${
                    card.primary
                      ? "text-teal-50/90"
                      : "text-stone-600 dark:text-slate-400"
                  }`}
                >
                  {card.desc}
                </p>
              </div>

              <div
                className={`inline-flex items-center gap-1.5 text-xs font-bold ${
                  card.primary
                    ? "text-white"
                    : "text-[#0F766E] dark:text-teal-400 group-hover:underline"
                }`}
              >
                <span>{card.cta}</span>
                <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
              </div>
            </Link>
          );
        })}
      </section>

      {/* Middle Row: Continue Next Lesson + 4 Skills Shortcuts */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Continue Next Lesson */}
        <section className="lg:col-span-7 rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-3.5 shadow-none">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-[#0F766E] dark:text-teal-400">
              Tiếp tục bài học theo lộ trình
            </span>
            <span className="text-xs text-stone-500 dark:text-slate-400">
              Đã học {data.completed_lessons_count}/{data.total_lessons_count} bài
            </span>
          </div>

          {data.recommended_next_lesson ? (
            <div className="space-y-3">
              <h3 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white leading-snug">
                {data.recommended_next_lesson.title}
              </h3>
              <p className="text-xs text-stone-600 dark:text-slate-400 leading-relaxed line-clamp-2">
                {data.recommended_next_lesson.summary}
              </p>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-stone-200/80 dark:border-slate-800">
                <span className="text-xs text-stone-500 dark:text-slate-400">
                  Khoảng {data.recommended_next_lesson.estimated_minutes} phút • +{data.recommended_next_lesson.xp_reward} XP
                </span>
                <div className="flex items-center gap-2">
                  <Link
                    href="/roadmap"
                    className="rounded-lg border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-3 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                  >
                    Xem tất cả bài học
                  </Link>
                  <Link
                    href={`/lesson?id=${data.recommended_next_lesson.lesson_id}`}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                  >
                    <Play className="h-3.5 w-3.5 fill-current" />
                    <span>Học bài này</span>
                  </Link>
                </div>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between gap-3 rounded-lg bg-teal-50 dark:bg-teal-950/30 border border-teal-600/25 p-4 text-xs text-[#0F766E] dark:text-teal-300">
              <div className="flex items-center gap-2 font-semibold">
                <CheckCircle2 className="h-4 w-4" />
                <span>Bạn đã hoàn thành toàn bộ lộ trình hiện tại!</span>
              </div>
              <Link href="/roadmap" className="font-bold underline shrink-0">
                Xem lại
              </Link>
            </div>
          )}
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
              <span>Xem biểu đồ</span>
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
