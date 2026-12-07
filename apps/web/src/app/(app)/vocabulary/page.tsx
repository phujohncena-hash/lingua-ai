"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  BookOpen,
  Brain,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Flame,
  Layers,
  Map,
  Plus,
  RotateCw,
  Search,
  Volume2,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import {
  FSRSCardItem,
  FSRSDeckOverviewResponse,
  SubmitFSRSReviewResponse,
  VocabularyCatalogItem,
  VocabularyCatalogResponse,
} from "@/types";
import { speakNativeAudio } from "@/lib/utils";
import { IpaBadge } from "@/components/IpaBadge";

type VocabTab = "catalog" | "flashcard";

export default function FSRSVocabularyPage() {
  const { activeLanguage, isLoadingAuth, refreshUser } = useApp();

  // Active tab: Full HSK Catalog vs FSRS Flashcard Review
  const [activeTab, setActiveTab] = useState<VocabTab>("catalog");

  // FSRS Review State
  const [deck, setDeck] = useState<FSRSDeckOverviewResponse | null>(null);
  const [deckLevelFilter, setDeckLevelFilter] = useState<string>("ALL");
  const [loadingDeck, setLoadingDeck] = useState<boolean>(true);
  const [currentIndex, setCurrentIndex] = useState<number>(0);
  const [isFlipped, setIsFlipped] = useState<boolean>(false);
  const [submittingRating, setSubmittingRating] = useState<boolean>(false);
  const [lastReviewFeedback, setLastReviewFeedback] =
    useState<SubmitFSRSReviewResponse | null>(null);

  // Full HSK 1-9 / HSK 2.0 1-6 + Thematic Packs Catalog State
  const [hskSystem, setHskSystem] = useState<"hsk3" | "hsk2">("hsk3");
  const [selectedLevel, setSelectedLevel] = useState<string>("HSK3-L1");
  const [selectedPack, setSelectedPack] = useState<string>("ALL");
  const [searchInput, setSearchInput] = useState<string>("");
  const [searchApplied, setSearchApplied] = useState<string>("");
  const [onlyInFsrs, setOnlyInFsrs] = useState<boolean>(false);
  const [page, setPage] = useState<number>(1);
  const [catalog, setCatalog] = useState<VocabularyCatalogResponse | null>(null);
  const [loadingCatalog, setLoadingCatalog] = useState<boolean>(false);
  const [enrolling, setEnrolling] = useState<boolean>(false);
  const [enrollToast, setEnrollToast] = useState<string | null>(null);

  // Parse optional URL query params (?system=hsk2&level=HSK2-4&tab=catalog) when linked from /roadmap
  useEffect(() => {
    if (typeof window === "undefined") return;
    const sp = new URLSearchParams(window.location.search);
    const qSys = sp.get("system");
    const qLvl = sp.get("level");
    const qTab = sp.get("tab");
    if (qSys === "hsk2" || qSys === "hsk3") {
      setHskSystem(qSys);
    }
    if (qLvl) {
      setSelectedLevel(qLvl);
      if (qLvl.startsWith("HSK2-")) setHskSystem("hsk2");
      if (qLvl.startsWith("HSK3-")) setHskSystem("hsk3");
    }
    if (qTab === "flashcard" || qTab === "catalog") {
      setActiveTab(qTab);
    }
  }, []);

  const loadDeck = useCallback(
    async (levelOverride?: string) => {
      if (isLoadingAuth) return;
      setLoadingDeck(true);
      try {
        const res = await apiClient.getFSRSDeck(
          activeLanguage,
          levelOverride ?? deckLevelFilter
        );
        setDeck(res);
        setCurrentIndex(0);
        setIsFlipped(false);
      } finally {
        setLoadingDeck(false);
      }
    },
    [activeLanguage, deckLevelFilter, isLoadingAuth]
  );

  const loadCatalog = useCallback(async () => {
    if (isLoadingAuth) return;
    setLoadingCatalog(true);
    try {
      const res = await apiClient.getVocabularyCatalog({
        lang: activeLanguage,
        system: hskSystem,
        level:
          activeLanguage === "zh"
            ? selectedPack !== "ALL"
              ? "ALL"
              : selectedLevel
            : "ALL",
        pack: activeLanguage === "zh" ? selectedPack : "ALL",
        search: searchApplied,
        only_in_fsrs: onlyInFsrs,
        page,
        page_size: 36,
      });
      setCatalog(res);
    } finally {
      setLoadingCatalog(false);
    }
  }, [
    activeLanguage,
    hskSystem,
    isLoadingAuth,
    onlyInFsrs,
    page,
    searchApplied,
    selectedLevel,
    selectedPack,
  ]);

  useEffect(() => {
    if (isLoadingAuth) return;
    setLastReviewFeedback(null);
    setEnrollToast(null);
    if (activeLanguage === "en") {
      setActiveTab("flashcard");
    }
    void loadDeck();
  }, [activeLanguage, deckLevelFilter, isLoadingAuth, loadDeck]);

  useEffect(() => {
    if (isLoadingAuth) return;
    void loadCatalog();
  }, [isLoadingAuth, loadCatalog]);

  // Debounce search input smoothly
  useEffect(() => {
    const t = window.setTimeout(() => {
      setPage(1);
      setSearchApplied(searchInput.trim());
    }, 260);
    return () => window.clearTimeout(t);
  }, [searchInput]);

  const speakText = (text: string) => {
    speakNativeAudio(text, activeLanguage);
  };

  const activeCard: FSRSCardItem | null =
    deck && deck.cards.length > 0
      ? deck.cards[currentIndex % deck.cards.length]
      : null;

  const handleRateCard = async (rating: 1 | 2 | 3 | 4) => {
    if (!activeCard) return;
    setSubmittingRating(true);
    try {
      const res = await apiClient.submitFSRSReview({
        user_vocabulary_id: activeCard.user_vocabulary_id,
        rating,
        review_duration_ms: 2600,
      });
      setLastReviewFeedback(res);
      await loadDeck();
      await loadCatalog();
      await refreshUser();
    } finally {
      setSubmittingRating(false);
    }
  };

  const handleEnrollBatch = async (count: number, levelOverride?: string) => {
    setEnrolling(true);
    setEnrollToast(null);
    try {
      const targetLevel =
        levelOverride ??
        (selectedPack !== "ALL" ? `PACK:${selectedPack}` : selectedLevel);
      const res = await apiClient.enrollVocabularyBatch({
        language_code: activeLanguage,
        system: hskSystem,
        level: targetLevel,
        count,
      });
      setEnrollToast(res.status_message_vi);
      await loadCatalog();
      await loadDeck();
      await refreshUser();
    } finally {
      setEnrolling(false);
    }
  };

  const handleEnrollSingleWord = async (item: VocabularyCatalogItem) => {
    setEnrolling(true);
    try {
      const res = await apiClient.enrollVocabularyBatch({
        language_code: activeLanguage,
        vocabulary_ids: [item.vocabulary_id],
      });
      setEnrollToast(res.status_message_vi);
      await loadCatalog();
      await loadDeck();
    } finally {
      setEnrolling(false);
    }
  };

  // Keyboard shortcuts for Flashcard mode (Space = Flip, 1-4 = Rate)
  useEffect(() => {
    if (activeTab !== "flashcard" || !activeCard || submittingRating) return;
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.code === "Space") {
        e.preventDefault();
        setIsFlipped((v) => !v);
      } else if (e.key === "1") {
        void handleRateCard(1);
      } else if (e.key === "2") {
        void handleRateCard(2);
      } else if (e.key === "3") {
        void handleRateCard(3);
      } else if (e.key === "4") {
        void handleRateCard(4);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [activeTab, activeCard, submittingRating]); // eslint-disable-line react-hooks/exhaustive-deps

  const activeLevelStats =
    hskSystem === "hsk3"
      ? catalog?.hsk3_level_stats || []
      : catalog?.hsk2_level_stats || [];

  if (loadingDeck && !deck && !catalog) {
    return (
      <div className="p-8 space-y-6">
        <div className="h-28 rounded-2xl bg-slate-900/60 border border-slate-800 animate-pulse" />
        <div className="h-96 rounded-2xl bg-slate-900/60 border border-slate-800 animate-pulse" />
      </div>
    );
  }

  return (
    <div className="p-5 sm:p-6 lg:p-8 max-w-7xl mx-auto space-y-6">
      {/* Header Banner */}
      <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 sm:p-6 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 shadow-none">
        <div className="space-y-1.5">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 text-[#0F766E] dark:text-teal-400 text-xs font-semibold">
            <Brain className="w-3.5 h-3.5" />
            {activeLanguage === "zh"
              ? `Kho Trọn Bộ ${(catalog?.total_catalog_words || 12406).toLocaleString()} Từ Vựng HSK 1–9, Thành ngữ & BCT • FSRS v4.5`
              : "Ghi nhớ ngắt quãng thông minh FSRS v4.5"}
          </div>
          <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
            {activeLanguage === "zh"
              ? "Kho Từ Vựng HSK Đầy Đủ (HSK 3.0 & HSK 2.0) + Chuyên Đề & Flashcard FSRS"
              : "Sổ từ vựng & Flashcard Tiếng Anh"}
          </h1>
          <p className="text-xs sm:text-sm text-stone-600 dark:text-slate-400 max-w-2xl">
            {activeLanguage === "zh"
              ? `Tổng hợp trọn bộ ${(catalog?.total_catalog_words || 12406).toLocaleString()} từ chuẩn HSK 3.0 (Cấp 1–9), HSK 2.0 (Cấp 1–6) & 5 bộ chuyên đề (Thành ngữ, Thương mại BCT, Khẩu ngữ, Du lịch, Lượng từ) đầy đủ 100% Hán-Việt, số nét chữ Hán, phồn thể và câu ví dụ thực tế.`
              : "Ôn tập từ vựng chuẩn Cambridge/Oxford theo chu kỳ ghi nhớ khoa học FSRS v4.5."}
          </p>
        </div>

        {/* Summary Metrics */}
        <div className="grid grid-cols-3 gap-2.5 shrink-0">
          <div className="px-3.5 py-2.5 rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 text-center">
            <div className="text-[11px] font-medium text-stone-500 dark:text-slate-400 whitespace-nowrap">
              Tổng kho HSK
            </div>
            <div className="text-lg sm:text-xl font-extrabold text-[#0F766E] dark:text-teal-400 whitespace-nowrap">
              {(catalog?.total_catalog_words ?? deck?.total_cards ?? 0).toLocaleString()}
            </div>
          </div>
          <div className="px-3.5 py-2.5 rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 text-center">
            <div className="text-[11px] font-medium text-stone-500 dark:text-slate-400 whitespace-nowrap">
              Đang ôn FSRS
            </div>
            <div className="text-lg sm:text-xl font-extrabold text-amber-600 dark:text-amber-400 whitespace-nowrap">
              {deck?.total_cards ?? catalog?.enrolled_fsrs_total ?? 0}
            </div>
          </div>
          <div className="px-3.5 py-2.5 rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 text-center">
            <div className="text-[11px] font-medium text-stone-500 dark:text-slate-400 whitespace-nowrap">
              Đến hạn hôm nay
            </div>
            <div className="text-lg sm:text-xl font-extrabold text-emerald-600 dark:text-emerald-400 whitespace-nowrap">
              {deck?.due_now_count ?? 0}
            </div>
          </div>
        </div>
      </div>

      {/* Main Mode Tabs + Shortcut to Roadmap */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-1">
          {activeLanguage === "zh" && (
            <button
              type="button"
              onClick={() => setActiveTab("catalog")}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
                activeTab === "catalog"
                  ? "bg-[#0F766E] text-white"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              }`}
            >
              <BookOpen className="w-3.5 h-3.5" />
              Kho Trọn Bộ HSK ({(catalog?.total_catalog_words || 12406).toLocaleString()} từ)
            </button>
          )}
          <button
            type="button"
            onClick={() => setActiveTab("flashcard")}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeTab === "flashcard"
                ? "bg-[#0F766E] text-white"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            }`}
          >
            <Brain className="w-3.5 h-3.5" />
            Ôn Flashcard FSRS ({deck?.due_now_count ?? 0} thẻ đến hạn)
          </button>
        </div>

        {activeLanguage === "zh" && (
          <Link
            href="/roadmap"
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
          >
            <Map className="w-3.5 h-3.5 text-[#0F766E] dark:text-teal-400" />
            Xem Lộ Trình Đạt Cấp HSK →
          </Link>
        )}
      </div>

      {/* Feedback Toasts */}
      {enrollToast && (
        <div className="rounded-xl bg-teal-50 dark:bg-teal-950/50 border border-teal-500/40 p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-teal-900 dark:text-teal-200">
            <CheckCircle2 className="w-4 h-4 text-teal-600 dark:text-teal-400 shrink-0" />
            <span>{enrollToast}</span>
          </div>
          <button
            type="button"
            onClick={() => setActiveTab("flashcard")}
            className="px-3 py-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 text-white text-xs font-bold transition"
          >
            Ôn Flashcard ngay →
          </button>
        </div>
      )}

      {lastReviewFeedback && activeTab === "flashcard" && (
        <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-500/40 p-4 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2.5 text-xs text-emerald-900 dark:text-emerald-200">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
            <span>{lastReviewFeedback.scheduler_message_vi}</span>
          </div>
          <span className="px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 text-xs font-bold shrink-0">
            +{lastReviewFeedback.xp_awarded} XP
          </span>
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 1: FULL HSK 1-9 / HSK 2.0 1-6 VOCABULARY CATALOG                 */}
      {/* ==================================================================== */}
      {activeTab === "catalog" && activeLanguage === "zh" && (
        <div className="space-y-5">
          {/* System Switcher (HSK 3.0 vs HSK 2.0) + Level Progress Cards */}
          <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    setHskSystem("hsk3");
                    setSelectedPack("ALL");
                    setSelectedLevel("HSK3-L1");
                    setPage(1);
                  }}
                  className={`px-3.5 py-1.5 rounded-lg text-xs font-bold border transition ${
                    hskSystem === "hsk3" && selectedPack === "ALL"
                      ? "bg-[#0F766E] text-white border-[#0F766E]"
                      : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400"
                  }`}
                >
                  Hệ HSK 3.0 Chuẩn Mới (9 Cấp • {(catalog?.total_catalog_words || 12406).toLocaleString()} từ)
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setHskSystem("hsk2");
                    setSelectedPack("ALL");
                    setSelectedLevel("HSK2-1");
                    setPage(1);
                  }}
                  className={`px-3.5 py-1.5 rounded-lg text-xs font-bold border transition ${
                    hskSystem === "hsk2" && selectedPack === "ALL"
                      ? "bg-amber-600 text-white border-amber-600"
                      : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400"
                  }`}
                >
                  Hệ HSK 2.0 Hiện Hành (6 Cấp • ~5.000 từ)
                </button>
              </div>

              {/* Batch Enroll Action Buttons for Selected Level or Pack */}
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-[11px] font-bold text-stone-500 dark:text-slate-400 mr-1">
                  Nạp nhanh vào FSRS:
                </span>
                {[20, 50, 100].map((cnt) => (
                  <button
                    key={cnt}
                    type="button"
                    disabled={enrolling}
                    onClick={() => void handleEnrollBatch(cnt)}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 disabled:opacity-50 text-white text-xs font-bold transition"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    +{cnt} từ {selectedPack !== "ALL" ? "bộ chuyên đề" : selectedLevel === "ALL" ? "HSK" : selectedLevel}
                  </button>
                ))}
              </div>
            </div>

            {/* Thematic Enriched Vocabulary Packs Bar */}
            {catalog?.thematic_pack_stats && catalog.thematic_pack_stats.length > 0 && (
              <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
                    Bộ từ vựng Chuyên đề Mở rộng (Thành ngữ • BCT • Khẩu ngữ • Du lịch • Lượng từ)
                  </span>
                  {selectedPack !== "ALL" && (
                    <button
                      type="button"
                      disabled={enrolling}
                      onClick={() => void handleEnrollBatch(60, `PACK:${selectedPack}`)}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-amber-600 hover:bg-amber-700 text-white text-[11px] font-bold transition"
                    >
                      <Plus className="w-3 h-3" />
                      Nạp toàn bộ chuyên đề này vào FSRS
                    </button>
                  )}
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedPack("ALL");
                      setPage(1);
                    }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition ${
                      selectedPack === "ALL"
                        ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300"
                        : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:border-stone-300"
                    }`}
                  >
                    Tất cả theo cấp HSK
                  </button>
                  {catalog.thematic_pack_stats.map((pk) => {
                    const active = selectedPack === pk.level_code;
                    return (
                      <button
                        key={pk.level_code}
                        type="button"
                        onClick={() => {
                          setSelectedPack(pk.level_code);
                          setSelectedLevel("ALL");
                          setPage(1);
                        }}
                        className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition inline-flex items-center gap-1.5 ${
                          active
                            ? "bg-[#0F766E] text-white border-[#0F766E]"
                            : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
                        }`}
                      >
                        <span>{pk.label_vi}</span>
                        <span
                          className={`text-[10px] font-mono px-1.5 py-0.5 rounded ${
                            active
                              ? "bg-white/20 text-white"
                              : "bg-stone-200/80 dark:bg-slate-800 text-stone-600 dark:text-slate-400"
                          }`}
                        >
                          {pk.total_words}
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Level Selector Grid with Progress Bars */}
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-2.5">
              <button
                type="button"
                onClick={() => {
                  setSelectedPack("ALL");
                  setSelectedLevel("ALL");
                  setPage(1);
                }}
                className={`p-3 rounded-xl border text-left transition ${
                  selectedLevel === "ALL" && selectedPack === "ALL"
                    ? "bg-teal-50/80 dark:bg-teal-950/50 border-[#0F766E]"
                    : "bg-stone-50 dark:bg-slate-950/70 border-stone-200 dark:border-slate-800 hover:border-stone-300"
                }`}
              >
                <div className="text-xs font-extrabold text-slate-900 dark:text-white">
                  Tất cả cấp độ
                </div>
                <div className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                  {hskSystem === "hsk3"
                    ? `${(catalog?.total_catalog_words || 12406).toLocaleString()} từ`
                    : `${activeLevelStats.reduce((a, b) => a + b.total_words, 0).toLocaleString()} từ`}
                </div>
              </button>

              {activeLevelStats.map((st) => {
                const isSelected = selectedLevel === st.level_code && selectedPack === "ALL";
                const pct =
                  st.total_words > 0
                    ? Math.min(100, Math.round((st.enrolled_in_fsrs / st.total_words) * 100))
                    : 0;
                return (
                  <button
                    key={st.level_code}
                    type="button"
                    onClick={() => {
                      setSelectedPack("ALL");
                      setSelectedLevel(st.level_code);
                      setPage(1);
                    }}
                    className={`p-3 rounded-xl border text-left transition space-y-1.5 ${
                      isSelected
                        ? "bg-teal-50/80 dark:bg-teal-950/50 border-[#0F766E] ring-1 ring-[#0F766E]/30"
                        : "bg-stone-50 dark:bg-slate-950/70 border-stone-200 dark:border-slate-800 hover:border-stone-300"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="text-xs font-extrabold text-slate-900 dark:text-white">
                        {st.label_vi}
                      </span>
                      <span className="text-[10px] font-mono font-bold text-[#0F766E] dark:text-teal-400">
                        {st.total_words.toLocaleString()}
                      </span>
                    </div>
                    <div className="h-1.5 w-full rounded-full bg-stone-200 dark:bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-[#0F766E] dark:bg-teal-400 rounded-full transition-all"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <div className="text-[10px] text-stone-500 dark:text-slate-400">
                      FSRS: {st.enrolled_in_fsrs}/{st.total_words} ({pct}%)
                    </div>
                  </button>
                );
              })}
            </div>

            {/* Search & Filter Row */}
            <div className="flex flex-col sm:flex-row sm:items-center gap-3 pt-2 border-t border-stone-200 dark:border-slate-800">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-stone-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                  placeholder={`Tìm kiếm trong ${(catalog?.total_catalog_words || 12406).toLocaleString()} từ HSK & chuyên đề theo Chữ Hán (学习), Pinyin (xuexi), Nghĩa Việt hoặc Hán-Việt...`}
                  className="w-full rounded-lg border border-stone-200 dark:border-slate-800 bg-stone-50 dark:bg-slate-950 pl-9 pr-3.5 py-2 text-xs text-slate-900 dark:text-white placeholder:text-stone-400 focus:border-[#0F766E] focus:outline-none"
                />
              </div>
              <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 dark:text-slate-300 cursor-pointer shrink-0">
                <input
                  type="checkbox"
                  checked={onlyInFsrs}
                  onChange={(e) => {
                    setOnlyInFsrs(e.target.checked);
                    setPage(1);
                  }}
                  className="rounded border-stone-300 text-[#0F766E] focus:ring-[#0F766E]"
                />
                Chỉ xem từ đã nạp FSRS
              </label>
              <div className="text-xs font-mono text-stone-500 dark:text-slate-400 shrink-0">
                Hiển thị{" "}
                <strong className="text-slate-900 dark:text-white">
                  {(catalog?.filtered_count ?? 0).toLocaleString()}
                </strong>{" "}
                từ • Trang {catalog?.page ?? 1}/{catalog?.total_pages ?? 1}
              </div>
            </div>
          </div>

          {/* Vocabulary Cards Grid */}
          {loadingCatalog ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {Array.from({ length: 9 }).map((_, idx) => (
                <div
                  key={idx}
                  className="h-44 rounded-xl bg-slate-900/40 border border-slate-800 animate-pulse"
                />
              ))}
            </div>
          ) : catalog && catalog.items.length > 0 ? (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {catalog.items.map((item) => {
                  const topic =
                    typeof item.metadata_json?.topic === "string"
                      ? item.metadata_json.topic
                      : null;
                  const mnemonic =
                    typeof item.metadata_json?.mnemonic_vi === "string"
                      ? item.metadata_json.mnemonic_vi
                      : null;
                  const strokes =
                    typeof item.metadata_json?.strokes === "number"
                      ? item.metadata_json.strokes
                      : null;
                  const traditional =
                    typeof item.metadata_json?.traditional === "string" &&
                    item.metadata_json.traditional !== item.term
                      ? item.metadata_json.traditional
                      : null;

                  return (
                    <div
                      key={item.vocabulary_id}
                      className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-4 flex flex-col justify-between gap-3 hover:border-[#0F766E]/50 transition"
                    >
                      <div className="space-y-2">
                        {/* Top row: Hanzi + Audio + Badges */}
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="text-2xl font-bold font-hanzi text-slate-900 dark:text-white">
                                {item.term}
                              </span>
                              <button
                                type="button"
                                onClick={() => speakText(item.term)}
                                className="p-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 hover:bg-teal-50 dark:hover:bg-teal-950/50 transition"
                                title="Nghe phát âm"
                              >
                                <Volume2 className="w-3.5 h-3.5" />
                              </button>
                            </div>
                            <div className="flex flex-wrap items-center gap-1.5 mt-0.5">
                              <span className="text-xs font-mono font-semibold text-[#0F766E] dark:text-teal-400">
                                {item.phonetic}
                              </span>
                              {item.sino_vietnamese && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-700 dark:text-amber-300 font-bold">
                                  {item.sino_vietnamese}
                                </span>
                              )}
                              {strokes && strokes > 0 && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300 font-medium">
                                  {strokes} nét
                                </span>
                              )}
                              {traditional && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300 font-hanzi">
                                  Phồn: {traditional}
                                </span>
                              )}
                            </div>
                          </div>

                          <div className="flex flex-col items-end gap-1 shrink-0">
                            <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 border border-teal-600/25 text-[10px] font-bold text-[#0F766E] dark:text-teal-300">
                              {item.level_tag}
                            </span>
                            {item.hsk2_level_tag && (
                              <span className="px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/50 border border-amber-500/30 text-[10px] font-bold text-amber-800 dark:text-amber-300">
                                {item.hsk2_level_tag}
                              </span>
                            )}
                          </div>
                        </div>

                        {/* Meaning */}
                        <div className="text-xs text-slate-800 dark:text-slate-200 leading-relaxed">
                          <span className="text-[11px] font-semibold text-stone-500 dark:text-slate-400 mr-1">
                            [{item.part_of_speech}]
                          </span>
                          <span className="font-semibold">{item.meaning_vi}</span>
                          {item.meaning_en && item.meaning_en !== item.meaning_vi && (
                            <span className="block text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                              EN: {item.meaning_en}
                            </span>
                          )}
                        </div>

                        {/* Example sentence */}
                        {item.example_target && (
                          <div className="rounded-lg bg-stone-50 dark:bg-slate-950/90 border border-stone-200/80 dark:border-slate-800 p-2.5 space-y-0.5 text-[11px]">
                            <div className="flex items-start justify-between gap-2">
                              <span className="font-hanzi font-semibold text-slate-900 dark:text-white">
                                {item.example_target}
                              </span>
                              <button
                                type="button"
                                onClick={() => speakText(item.example_target)}
                                className="text-[#0F766E] dark:text-teal-400 shrink-0 hover:underline font-semibold"
                              >
                                Nghe
                              </button>
                            </div>
                            {item.example_phonetic && (
                              <div className="font-mono text-[10px] text-stone-500 dark:text-slate-400">
                                {item.example_phonetic}
                              </div>
                            )}
                            {item.example_vi && (
                              <div className="text-stone-600 dark:text-slate-300">
                                → {item.example_vi}
                              </div>
                            )}
                          </div>
                        )}

                        {mnemonic && (
                          <div className="text-[10px] text-amber-800 dark:text-amber-200/90 bg-amber-50/70 dark:bg-amber-950/30 border border-amber-500/20 rounded-md px-2 py-1.5 line-clamp-2">
                            💡 {mnemonic}
                          </div>
                        )}
                      </div>

                      {/* Bottom Footer: Topic & Add to FSRS button */}
                      <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 flex items-center justify-between gap-2">
                        <span className="text-[10px] text-stone-500 dark:text-slate-500 truncate">
                          {topic || "HSK Chuẩn"}
                        </span>
                        {item.in_fsrs ? (
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 text-[11px] font-bold shrink-0">
                            <CheckCircle2 className="w-3 h-3" />
                            Đang ôn FSRS
                          </span>
                        ) : (
                          <button
                            type="button"
                            disabled={enrolling}
                            onClick={() => void handleEnrollSingleWord(item)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-[#0F766E] hover:bg-teal-800 text-white text-[11px] font-bold transition shrink-0"
                          >
                            <Plus className="w-3 h-3" />
                            Thêm FSRS
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Pagination Controls */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
                <button
                  type="button"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="inline-flex items-center gap-1 px-3.5 py-2 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-bold text-slate-700 dark:text-slate-200 disabled:opacity-40 hover:border-[#0F766E]"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Trang trước
                </button>
                <span className="text-xs font-mono text-stone-600 dark:text-slate-400">
                  Trang <strong className="text-slate-900 dark:text-white">{catalog.page}</strong> /{" "}
                  {catalog.total_pages} ({catalog.filtered_count.toLocaleString()} từ phù hợp)
                </span>
                <button
                  type="button"
                  disabled={page >= catalog.total_pages}
                  onClick={() => setPage((p) => Math.min(catalog.total_pages, p + 1))}
                  className="inline-flex items-center gap-1 px-3.5 py-2 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-bold text-slate-700 dark:text-slate-200 disabled:opacity-40 hover:border-[#0F766E]"
                >
                  Trang sau
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </>
          ) : (
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-10 text-center text-sm text-stone-500 dark:text-slate-400">
              Không tìm thấy từ vựng phù hợp với bộ lọc hiện tại.
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 2: INTERACTIVE FSRS v4.5 FLASHCARD REVIEW DECK                   */}
      {/* ==================================================================== */}
      {(activeTab === "flashcard" || activeLanguage === "en") && deck && (
        <div className="space-y-4">
          {activeLanguage === "zh" && (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 px-4 py-3 text-xs">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="font-bold text-stone-500 dark:text-slate-400 mr-1">
                  Lọc thẻ FSRS theo cấp:
                </span>
                {[
                  "ALL",
                  "HSK3-L1",
                  "HSK3-L2",
                  "HSK3-L3",
                  "HSK3-L4",
                  "HSK3-L5",
                  "HSK3-L6",
                  "HSK3-L7",
                  "HSK3-L8",
                  "HSK3-L9",
                  "HSK2-1",
                  "HSK2-2",
                  "HSK2-3",
                  "HSK2-4",
                  "HSK2-5",
                  "HSK2-6",
                ].map(
                  (lv) => (
                    <button
                      key={lv}
                      type="button"
                      onClick={() => setDeckLevelFilter(lv)}
                      className={`px-2.5 py-1 rounded-md font-bold border transition ${
                        deckLevelFilter === lv
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400"
                      }`}
                    >
                      {lv === "ALL" ? "Tất cả" : lv}
                    </button>
                  )
                )}
              </div>
              <span className="text-[11px] text-stone-500 dark:text-slate-400">
                Phím tắt: <strong>Space</strong> lật thẻ • <strong>1–4</strong> chấm FSRS
              </span>
            </div>
          )}

          {activeCard ? (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              {/* Left 7 Columns: Interactive FSRS Flashcard & 4 Rating Buttons */}
              <div className="lg:col-span-7 space-y-5">
                <div className="rounded-2xl bg-slate-900/95 border border-teal-500/30 p-6 space-y-6 shadow-none">
                  {/* Top Card Metadata */}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="px-2.5 py-1 rounded-lg bg-teal-500/15 text-teal-300 border border-teal-500/30 font-semibold">
                        {activeCard.level_tag}
                      </span>
                      {activeCard.hsk2_level_tag && (
                        <span className="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 font-semibold">
                          Quy chiếu: {activeCard.hsk2_level_tag}
                        </span>
                      )}
                      <span className="px-2.5 py-1 rounded-lg bg-slate-800 text-slate-300">
                        {activeCard.state_label}
                      </span>
                    </div>
                    <div className="flex items-center gap-3 text-slate-400 font-mono">
                      <span>S: {activeCard.stability}d</span>
                      <span>D: {activeCard.difficulty}/10</span>
                      <span className="text-emerald-400">
                        R: {activeCard.retrievability_percent}%
                      </span>
                    </div>
                  </div>

                  {/* Flashcard Body */}
                  <div
                    onClick={() => setIsFlipped(!isFlipped)}
                    className="cursor-pointer rounded-xl bg-white dark:bg-slate-950 border border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60 p-8 min-h-[260px] flex flex-col items-center justify-center text-center transition space-y-4"
                  >
                    <div className="flex items-center gap-3">
                      <h2
                        className={`${
                          activeLanguage === "zh" ? "text-5xl font-hanzi" : "text-4xl"
                        } font-bold text-slate-900 dark:text-white tracking-wide`}
                      >
                        {activeCard.term}
                      </h2>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          speakText(activeCard.term);
                        }}
                        className="p-2.5 rounded-lg border border-stone-200 dark:border-slate-700 bg-stone-50 hover:bg-stone-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-[#0F766E] dark:text-teal-400 transition"
                      >
                        <Volume2 className="w-5 h-5" />
                      </button>
                    </div>

                    {activeLanguage === "en" ? (
                      <IpaBadge phonetic={activeCard.phonetic} language="en" size="lg" />
                    ) : (
                      <div className="text-base font-mono font-medium text-[#0F766E] dark:text-teal-400">
                        {activeCard.phonetic}
                      </div>
                    )}

                    {activeCard.sino_vietnamese && (
                      <div className="text-xs px-3 py-1 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 border border-amber-500/30">
                        Âm Hán-Việt: <strong>{activeCard.sino_vietnamese}</strong>
                      </div>
                    )}

                    {!isFlipped ? (
                      <div className="pt-4 flex items-center gap-1.5 text-xs text-stone-500 dark:text-slate-400">
                        <RotateCw className="w-3.5 h-3.5" />
                        Nhấn vào thẻ (hoặc phím Space) để lật xem nghĩa tiếng Việt & ví dụ
                      </div>
                    ) : (
                      <div className="w-full pt-4 border-t border-stone-200 dark:border-slate-800 space-y-3 text-left">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-sm font-bold text-emerald-700 dark:text-emerald-300">
                            {activeCard.part_of_speech}: {activeCard.meaning_vi}
                          </span>
                          {activeCard.meaning_en && (
                            <span className="text-xs text-stone-500 dark:text-slate-400">
                              ({activeCard.meaning_en})
                            </span>
                          )}
                        </div>
                        {activeCard.example_target && (
                          <div className="p-3.5 rounded-xl bg-stone-50 dark:bg-slate-900 border border-stone-200 dark:border-slate-800 space-y-1">
                            <div className="flex items-center justify-between gap-2">
                              <span className="text-xs font-semibold text-slate-900 dark:text-white font-hanzi">
                                Ví dụ: {activeCard.example_target}
                              </span>
                              <button
                                type="button"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  speakText(activeCard.example_target);
                                }}
                                className="text-xs text-[#0F766E] dark:text-teal-400 hover:underline shrink-0"
                              >
                                Nghe câu
                              </button>
                            </div>
                            {activeCard.example_phonetic && (
                              <div className="text-[11px] font-mono text-stone-500 dark:text-slate-400">
                                {activeCard.example_phonetic}
                              </div>
                            )}
                            {activeCard.example_vi && (
                              <div className="text-xs text-stone-600 dark:text-slate-300">
                                → {activeCard.example_vi}
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {/* 4 FSRS Rating Buttons */}
                  <div className="space-y-2">
                    <div className="text-xs text-slate-400 text-center">
                      Đánh giá mức độ nhớ để thuật toán FSRS v4.5 lên lịch ôn tối ưu:
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                      <button
                        onClick={() => void handleRateCard(1)}
                        disabled={submittingRating}
                        className="p-3 rounded-xl bg-rose-950/50 hover:bg-rose-900/60 border border-rose-500/40 text-center transition"
                      >
                        <div className="text-xs font-bold text-rose-300">
                          1. Again (Quên)
                        </div>
                        <div className="text-[11px] text-rose-200/80 mt-0.5">
                          {activeCard.interval_preview.again_label}
                        </div>
                      </button>
                      <button
                        onClick={() => void handleRateCard(2)}
                        disabled={submittingRating}
                        className="p-3 rounded-xl bg-amber-950/50 hover:bg-amber-900/60 border border-amber-500/40 text-center transition"
                      >
                        <div className="text-xs font-bold text-amber-300">
                          2. Hard (Khó)
                        </div>
                        <div className="text-[11px] text-amber-200/80 mt-0.5">
                          {activeCard.interval_preview.hard_label}
                        </div>
                      </button>
                      <button
                        onClick={() => void handleRateCard(3)}
                        disabled={submittingRating}
                        className="p-3 rounded-xl bg-emerald-950/50 hover:bg-emerald-900/60 border border-emerald-500/40 text-center transition"
                      >
                        <div className="text-xs font-bold text-emerald-300">
                          3. Good (Nhớ tốt)
                        </div>
                        <div className="text-[11px] text-emerald-200/80 mt-0.5">
                          {activeCard.interval_preview.good_label}
                        </div>
                      </button>
                      <button
                        onClick={() => void handleRateCard(4)}
                        disabled={submittingRating}
                        className="p-3 rounded-xl bg-sky-950/50 hover:bg-sky-900/60 border border-sky-500/40 text-center transition"
                      >
                        <div className="text-xs font-bold text-sky-300">
                          4. Easy (Rất dễ)
                        </div>
                        <div className="text-[11px] text-sky-200/80 mt-0.5">
                          {activeCard.interval_preview.easy_label}
                        </div>
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              {/* Right 5 Columns: Active FSRS Queue */}
              <div className="lg:col-span-5 space-y-4">
                <div className="rounded-2xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-5 space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                      <Layers className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
                      Hàng đợi FSRS ({deck.total_cards} thẻ)
                    </h3>
                    {activeLanguage === "zh" && (
                      <button
                        type="button"
                        onClick={() => setActiveTab("catalog")}
                        className="text-xs font-bold text-[#0F766E] dark:text-teal-400 hover:underline flex items-center gap-1"
                      >
                        <Plus className="w-3.5 h-3.5" />
                        Nạp thêm từ HSK
                      </button>
                    )}
                  </div>

                  <div className="space-y-2.5 max-h-[460px] overflow-y-auto pr-1">
                    {deck.cards.map((card, idx) => {
                      const isCurrent =
                        card.user_vocabulary_id === activeCard.user_vocabulary_id;
                      return (
                        <button
                          key={card.user_vocabulary_id}
                          onClick={() => {
                            setCurrentIndex(idx);
                            setIsFlipped(false);
                          }}
                          className={`w-full text-left p-3.5 rounded-xl border transition flex items-center justify-between gap-3 ${
                            isCurrent
                              ? "bg-teal-50/70 dark:bg-teal-950/50 border-[#0F766E]"
                              : "bg-stone-50 dark:bg-slate-950/70 border-stone-200 dark:border-slate-800 hover:border-stone-300"
                          }`}
                        >
                          <div className="space-y-0.5 min-w-0">
                            <div className="flex items-center gap-2 flex-wrap">
                              <span className="text-sm font-bold font-hanzi text-slate-900 dark:text-white">
                                {card.term}
                              </span>
                              {activeLanguage === "en" ? (
                                <IpaBadge phonetic={card.phonetic} language="en" size="sm" />
                              ) : (
                                <span className="text-xs font-mono text-[#0F766E] dark:text-teal-400">
                                  {card.phonetic}
                                </span>
                              )}
                              {card.sino_vietnamese && (
                                <span className="text-[11px] text-amber-700 dark:text-amber-300">
                                  [{card.sino_vietnamese}]
                                </span>
                              )}
                            </div>
                            <div className="text-xs text-stone-600 dark:text-slate-300 truncate">
                              {card.meaning_vi}
                            </div>
                          </div>

                          <div className="text-right shrink-0 space-y-1">
                            <div
                              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-bold ${
                                card.is_due_now
                                  ? "bg-amber-500/15 text-amber-700 dark:text-amber-300 border border-amber-500/30"
                                  : "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                              }`}
                            >
                              {card.is_due_now ? (
                                <>
                                  <Flame className="w-3 h-3" /> Đến hạn
                                </>
                              ) : (
                                <>
                                  <Clock className="w-3 h-3" /> S={card.stability}d
                                </>
                              )}
                            </div>
                            <div className="text-[10px] font-mono text-stone-500 dark:text-slate-400">
                              {card.level_tag} • R:{card.retrievability_percent}%
                            </div>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 p-8 text-center space-y-3">
              <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">
                Chưa có thẻ FSRS nào thuộc bộ lọc <strong>{deckLevelFilter}</strong>.
              </p>
              <button
                type="button"
                onClick={() => setActiveTab("catalog")}
                className="px-4 py-2 rounded-lg bg-[#0F766E] hover:bg-teal-800 text-white text-xs font-bold"
              >
                Chuyển sang Kho HSK để nạp thêm từ vào FSRS →
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
