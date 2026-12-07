"use client";

import React, { useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  BookOpen,
  BrainCircuit,
  Compass,
  GraduationCap,
  Headphones,
  Home,
  Menu,
  Mic,
  PenTool,
  Settings,
  User,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useApp } from "@/context/app-context";

const BOTTOM_NAV_ITEMS = [
  { label: "Hôm nay", href: "/", icon: Home },
  { label: "Lộ trình", href: "/roadmap", icon: Compass },
  { label: "Từ vựng", href: "/vocabulary", icon: BrainCircuit },
  { label: "Luyện đề", href: "/exams", icon: GraduationCap },
  { label: "Nói AI", href: "/speaking", icon: Mic },
];

const ALL_NAV_ITEMS = [
  { label: "Hôm nay", href: "/", icon: Home },
  { label: "Lộ trình & Kiểm tra Chặng", href: "/roadmap", icon: Compass },
  { label: "Ôn từ & Flashcard 20 từ", href: "/vocabulary", icon: BrainCircuit },
  { label: "Luyện đề thi thử", href: "/exams", icon: GraduationCap },
  { label: "Luyện nghe", href: "/listening", icon: Headphones },
  { label: "Đọc hiểu", href: "/reading", icon: BookOpen },
  { label: "Viết & Chữ Hán", href: "/writing", icon: PenTool },
  { label: "Luyện nói AI", href: "/speaking", icon: Mic },
  { label: "Tiến độ học", href: "/analytics", icon: BarChart3 },
];

function isPathActive(pathname: string, href: string): boolean {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  if (href === "/") return normalized === "/";
  return normalized === href || normalized.startsWith(`${href}/`);
}

export function MobileBottomBar() {
  const pathname = usePathname() || "/";
  const { setIsMobileNavOpen } = useApp();

  return (
    <nav
      aria-label="Điều hướng di động"
      className="fixed inset-x-0 bottom-0 z-30 border-t border-stone-200 dark:border-slate-800 bg-white/95 dark:bg-slate-950/95 backdrop-blur-md md:hidden"
      style={{ paddingBottom: "env(safe-area-inset-bottom)" }}
    >
      <div className="grid grid-cols-6 h-14">
        {BOTTOM_NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = isPathActive(pathname, item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex flex-col items-center justify-center gap-0.5 text-[10px] font-medium transition-colors",
                active
                  ? "text-[#0F766E] dark:text-teal-400 font-bold"
                  : "text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              )}
            >
              <Icon
                className={cn(
                  "h-4 w-4",
                  active && "stroke-[2.4]"
                )}
              />
              <span className="truncate max-w-[56px]">{item.label}</span>
            </Link>
          );
        })}

        <button
          type="button"
          onClick={() => setIsMobileNavOpen(true)}
          className="flex flex-col items-center justify-center gap-0.5 text-[10px] font-medium text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors"
          aria-label="Mở toàn bộ danh mục"
        >
          <Menu className="h-4 w-4" />
          <span>Thêm</span>
        </button>
      </div>
    </nav>
  );
}

export function MobileDrawer() {
  const pathname = usePathname() || "/";
  const {
    user,
    activeLanguage,
    switchLanguage,
    isMobileNavOpen,
    setIsMobileNavOpen,
    setIsSettingsOpen,
  } = useApp();

  useEffect(() => {
    setIsMobileNavOpen(false);
  }, [pathname, setIsMobileNavOpen]);

  useEffect(() => {
    if (!isMobileNavOpen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsMobileNavOpen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isMobileNavOpen, setIsMobileNavOpen]);

  if (!isMobileNavOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex md:hidden">
      <div
        className="fixed inset-0 bg-black/55 backdrop-blur-sm"
        onClick={() => setIsMobileNavOpen(false)}
      />

      <aside className="relative z-10 flex h-full w-72 max-w-[84vw] flex-col border-r border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-950 shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-stone-200 dark:border-slate-800 px-4 py-3.5">
          <Link
            href="/"
            onClick={() => setIsMobileNavOpen(false)}
            className="flex items-center gap-2.5"
          >
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#0F766E] text-white">
              <BookOpen className="h-5 w-5" />
            </div>
            <div>
              <div className="text-sm font-bold text-slate-900 dark:text-white leading-tight">
                LinguaAI
              </div>
              <div className="text-[11px] text-stone-500 dark:text-slate-400">
                Gia sư HSK & Tiếng Anh
              </div>
            </div>
          </Link>

          <button
            type="button"
            onClick={() => setIsMobileNavOpen(false)}
            className="flex h-8 w-8 items-center justify-center rounded-lg border border-stone-200 dark:border-slate-800 text-stone-500 hover:text-slate-900 dark:hover:text-white"
            aria-label="Đóng menu"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Language Quick Switch */}
        <div className="px-4 pt-3 pb-2">
          <div className="grid grid-cols-2 gap-1.5 rounded-lg border border-stone-200 dark:border-slate-800 bg-stone-100 dark:bg-slate-900 p-1">
            <button
              type="button"
              onClick={() => void switchLanguage("zh")}
              className={cn(
                "rounded-md py-1.5 text-xs font-semibold transition",
                activeLanguage === "zh"
                  ? "bg-white dark:bg-slate-800 text-[#0F766E] dark:text-teal-300 shadow-sm"
                  : "text-slate-600 dark:text-slate-400"
              )}
            >
              CN Tiếng Trung
            </button>
            <button
              type="button"
              onClick={() => void switchLanguage("en")}
              className={cn(
                "rounded-md py-1.5 text-xs font-semibold transition",
                activeLanguage === "en"
                  ? "bg-white dark:bg-slate-800 text-[#0F766E] dark:text-teal-300 shadow-sm"
                  : "text-slate-600 dark:text-slate-400"
              )}
            >
              GB Tiếng Anh
            </button>
          </div>
        </div>

        {/* Navigation Links */}
        <div className="flex-1 overflow-y-auto px-3 py-2 space-y-1">
          {ALL_NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = isPathActive(pathname, item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setIsMobileNavOpen(false)}
                className={cn(
                  "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition",
                  active
                    ? "bg-[#0F766E]/10 dark:bg-teal-500/15 text-[#0F766E] dark:text-teal-300 font-bold"
                    : "text-slate-700 dark:text-slate-300 hover:bg-stone-100 dark:hover:bg-slate-900"
                )}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </div>

        {/* Footer Actions */}
        <div className="border-t border-stone-200 dark:border-slate-800 p-3 space-y-2">
          <div className="flex items-center justify-between rounded-lg bg-stone-50 dark:bg-slate-900 px-3 py-2">
            <div className="min-w-0">
              <div className="truncate text-xs font-bold text-slate-800 dark:text-slate-200">
                {user?.full_name || "Người học LinguaAI"}
              </div>
              <div className="truncate text-[10px] text-stone-500 dark:text-slate-400">
                {user?.email || "learner@lingua.ai"}
              </div>
            </div>
            <Link
              href="/login"
              onClick={() => setIsMobileNavOpen(false)}
              className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-2 py-1 text-[11px] font-semibold text-slate-700 dark:text-slate-200"
            >
              <User className="h-3 w-3" />
              <span>Tài khoản</span>
            </Link>
          </div>

          <button
            type="button"
            onClick={() => {
              setIsMobileNavOpen(false);
              setIsSettingsOpen(true);
            }}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-stone-200 dark:border-slate-800 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:bg-stone-50 dark:hover:bg-slate-900"
          >
            <Settings className="h-3.5 w-3.5" />
            <span>Cài đặt giao diện & cỡ chữ</span>
          </button>
        </div>
      </aside>
    </div>
  );
}
