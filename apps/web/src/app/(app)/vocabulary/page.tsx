"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  ClipboardCheck,
  Eye,
  EyeOff,
  HelpCircle,
  Keyboard,
  Layers,
  Plus,
  RotateCcw,
  Search,
  Shuffle,
  Volume2,
  XCircle,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import {
  VocabPracticeDrillItem,
  VocabPracticeSetResponse,
  VocabPracticeWordItem,
  VocabularyCatalogItem,
  VocabularyCatalogResponse,
} from "@/types";
import { speakNativeAudio } from "@/lib/utils";
import { IpaBadge } from "@/components/IpaBadge";

type MainTab = "flashcard" | "quiz" | "dictionary";
type QuizSubMode = "mixed" | "fill_blank" | "meaning_mc" | "typing" | "match";

interface LevelPreset {
  id: string;
  label: string;
  level: string;
  pack: string;
}

const ZH_LEVEL_PRESETS: LevelPreset[] = [
  { id: "HSK2-1", label: "HSK 1", level: "HSK2-1", pack: "ALL" },
  { id: "HSK2-2", label: "HSK 2", level: "HSK2-2", pack: "ALL" },
  { id: "HSK2-3", label: "HSK 3", level: "HSK2-3", pack: "ALL" },
  { id: "HSK2-4", label: "HSK 4", level: "HSK2-4", pack: "ALL" },
  { id: "HSK2-5", label: "HSK 5", level: "HSK2-5", pack: "ALL" },
  { id: "HSK2-6", label: "HSK 6", level: "HSK2-6", pack: "ALL" },
  { id: "HSK3-L7-L9", label: "HSK 7–9", level: "HSK3-L7-L9", pack: "ALL" },
  { id: "PACK:chengyu", label: "Thành ngữ", level: "ALL", pack: "chengyu" },
  { id: "PACK:daily_spoken", label: "Khẩu ngữ", level: "ALL", pack: "daily_spoken" },
  { id: "PACK:bct_business", label: "Thương mại", level: "ALL", pack: "bct_business" },
  { id: "PACK:travel_cuisine", label: "Du lịch", level: "ALL", pack: "travel_cuisine" },
  { id: "PACK:measure_words", label: "Lượng từ", level: "ALL", pack: "measure_words" },
  { id: "SAVED", label: "Sổ đã lưu", level: "SAVED", pack: "ALL" },
  { id: "ALL", label: "Ngẫu nhiên tất cả", level: "ALL", pack: "ALL" },
];

function normalizeAnswer(input: string): string {
  return input
    .trim()
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9\u4e00-\u9fff]/g, "");
}

function shortMeaning(meaning: string): string {
  const clean = (meaning || "").trim();
  if (clean.length <= 56) return clean;
  const first = clean.split(/[;；]/)[0]?.trim() || clean;
  return first.length <= 56 ? first : `${first.slice(0, 55)}…`;
}

export default function VocabularyStudioPage() {
  const { activeLanguage, isLoadingAuth, refreshUser } = useApp();

  // Main clean 3-tab structure
  const [activeTab, setActiveTab] = useState<MainTab>("flashcard");
  const [selectedPresetId, setSelectedPresetId] = useState<string>("HSK2-1");
  const [quizSubMode, setQuizSubMode] = useState<QuizSubMode>("mixed");

  // Shared 20-word random practice set (powers BOTH Flashcard & Fill-in-Blank Quiz!)
  const [practiceSet, setPracticeSet] = useState<VocabPracticeSetResponse | null>(null);
  const [loadingPractice, setLoadingPractice] = useState<boolean>(true);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  // Flashcard state (20 random cards)
  const [flashQueue, setFlashQueue] = useState<VocabPracticeWordItem[]>([]);
  const [cardIndex, setCardIndex] = useState<number>(0);
  const [isFlipped, setIsFlipped] = useState<boolean>(false);
  const [showPinyinFront, setShowPinyinFront] = useState<boolean>(true);
  const [knownWordIds, setKnownWordIds] = useState<string[]>([]);
  const [retryWords, setRetryWords] = useState<VocabPracticeWordItem[]>([]);
  const [flashDone, setFlashDone] = useState<boolean>(false);

  // Quiz / Fill-in-the-Blank state
  const [quizDrills, setQuizDrills] = useState<VocabPracticeDrillItem[]>([]);
  const [quizIndex, setQuizIndex] = useState<number>(0);
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [typedAnswer, setTypedAnswer] = useState<string>("");
  const [answerChecked, setAnswerChecked] = useState<boolean>(false);
  const [answerIsCorrect, setAnswerIsCorrect] = useState<boolean>(false);
  const [showQuizHint, setShowQuizHint] = useState<boolean>(false);
  const [quizCorrectCount, setQuizCorrectCount] = useState<number>(0);
  const [quizWrongDrills, setQuizWrongDrills] = useState<VocabPracticeDrillItem[]>([]);
  const [quizResultsLog, setQuizResultsLog] = useState<
    Array<{ vocabulary_id: string; known: boolean }>
  >([]);
  const [quizDone, setQuizDone] = useState<boolean>(false);

  // Match Pairs (5-pair mini-game) state
  const [matchRound, setMatchRound] = useState<number>(0);
  const [selectedLeftId, setSelectedLeftId] = useState<string | null>(null);
  const [matchedIds, setMatchedIds] = useState<string[]>([]);
  const [wrongPairFlash, setWrongPairFlash] = useState<{ left: string; right: string } | null>(
    null
  );

  // Dictionary (Tab 3) state
  const [searchInput, setSearchInput] = useState<string>("");
  const [searchApplied, setSearchApplied] = useState<string>("");
  const [onlySaved, setOnlySaved] = useState<boolean>(false);
  const [dictPage, setDictPage] = useState<number>(1);
  const [catalog, setCatalog] = useState<VocabularyCatalogResponse | null>(null);
  const [loadingCatalog, setLoadingCatalog] = useState<boolean>(false);
  const [savingWordId, setSavingWordId] = useState<string | null>(null);

  const activePreset = useMemo(
    () =>
      ZH_LEVEL_PRESETS.find((p) => p.id === selectedPresetId) || ZH_LEVEL_PRESETS[0],
    [selectedPresetId]
  );

  // Read optional URL params (?tab=quiz&level=HSK2-2)
  useEffect(() => {
    if (typeof window === "undefined") return;
    const sp = new URLSearchParams(window.location.search);
    const qTab = sp.get("tab") || sp.get("mode");
    const qLvl = sp.get("level");
    if (qTab === "quiz" || qTab === "flashcard" || qTab === "dictionary") {
      setActiveTab(qTab);
    } else if (qTab === "catalog") {
      setActiveTab("dictionary");
    }
    if (qLvl) {
      const matched = ZH_LEVEL_PRESETS.find(
        (p) => p.id === qLvl || p.level === qLvl
      );
      if (matched) setSelectedPresetId(matched.id);
    }
  }, []);

  const resetFlashState = (words: VocabPracticeWordItem[]) => {
    setFlashQueue(words);
    setCardIndex(0);
    setIsFlipped(false);
    setKnownWordIds([]);
    setRetryWords([]);
    setFlashDone(false);
  };

  const resetQuizState = (drills: VocabPracticeDrillItem[]) => {
    setQuizDrills(drills);
    setQuizIndex(0);
    setSelectedOption(null);
    setTypedAnswer("");
    setAnswerChecked(false);
    setAnswerIsCorrect(false);
    setShowQuizHint(false);
    setQuizCorrectCount(0);
    setQuizWrongDrills([]);
    setQuizResultsLog([]);
    setQuizDone(false);
  };

  const loadRandomPracticeSet = useCallback(
    async (modeOverride?: QuizSubMode) => {
      if (isLoadingAuth) return;
      const effectiveMode = modeOverride ?? quizSubMode;
      const apiMode = effectiveMode === "match" ? "mixed" : effectiveMode;
      setLoadingPractice(true);
      setToastMessage(null);
      try {
        const res = await apiClient.getVocabPracticeSet({
          lang: activeLanguage,
          level: activeLanguage === "zh" ? activePreset.level : "ALL",
          pack: activeLanguage === "zh" ? activePreset.pack : "ALL",
          count: 20,
          mode: apiMode,
        });
        setPracticeSet(res);
        resetFlashState(res.words);
        resetQuizState(res.drills);
        setMatchRound(0);
        setSelectedLeftId(null);
        setMatchedIds([]);
      } finally {
        setLoadingPractice(false);
      }
    },
    [activeLanguage, activePreset.level, activePreset.pack, isLoadingAuth, quizSubMode]
  );

  // Load 20 random words whenever language or preset changes
  useEffect(() => {
    if (isLoadingAuth) return;
    void loadRandomPracticeSet();
  }, [activeLanguage, selectedPresetId, isLoadingAuth]); // eslint-disable-line react-hooks/exhaustive-deps

  // Load dictionary catalog only when Tab 3 is active
  const loadDictionary = useCallback(async () => {
    if (isLoadingAuth || activeTab !== "dictionary") return;
    setLoadingCatalog(true);
    try {
      const isHsk2 = activePreset.level.startsWith("HSK2-");
      const dictLevel =
        activePreset.level === "SAVED" || activePreset.level === "HSK3-L7-L9"
          ? activePreset.level === "HSK3-L7-L9"
            ? "HSK3-L7"
            : "ALL"
          : activePreset.level;
      const res = await apiClient.getVocabularyCatalog({
        lang: activeLanguage,
        system: isHsk2 ? "hsk2" : "hsk3",
        level: activeLanguage === "zh" ? dictLevel : "ALL",
        pack: activeLanguage === "zh" ? activePreset.pack : "ALL",
        search: searchApplied,
        only_in_fsrs: onlySaved || activePreset.level === "SAVED",
        page: dictPage,
        page_size: 24,
      });
      setCatalog(res);
    } finally {
      setLoadingCatalog(false);
    }
  }, [
    activeLanguage,
    activePreset.level,
    activePreset.pack,
    activeTab,
    dictPage,
    isLoadingAuth,
    onlySaved,
    searchApplied,
  ]);

  useEffect(() => {
    void loadDictionary();
  }, [loadDictionary]);

  // Debounce dictionary search
  useEffect(() => {
    const t = window.setTimeout(() => {
      setDictPage(1);
      setSearchApplied(searchInput.trim());
    }, 250);
    return () => window.clearTimeout(t);
  }, [searchInput]);

  const speakText = (text: string) => {
    if (!text) return;
    speakNativeAudio(text, activeLanguage);
  };

  // ============================================================================
  // FLASHCARD HANDLERS
  // ============================================================================
  const currentCard = flashQueue[cardIndex] || null;

  const handleFlashChoice = async (known: boolean) => {
    if (!currentCard) return;

    const nextKnown = known
      ? Array.from(new Set([...knownWordIds, currentCard.vocabulary_id]))
      : knownWordIds;
    const nextRetry = !known
      ? [...retryWords.filter((w) => w.vocabulary_id !== currentCard.vocabulary_id), currentCard]
      : retryWords;

    setKnownWordIds(nextKnown);
    setRetryWords(nextRetry);

    // Save silently in background
    void apiClient
      .recordVocabPractice({
        language_code: activeLanguage,
        session_type: "flashcard",
        items: [{ vocabulary_id: currentCard.vocabulary_id, known }],
      })
      .then(() => refreshUser())
      .catch(() => {});

    if (cardIndex + 1 >= flashQueue.length) {
      setFlashDone(true);
      setIsFlipped(false);
    } else {
      setCardIndex((prev) => prev + 1);
      setIsFlipped(false);
    }
  };

  // Keyboard shortcuts for Flashcards (Space = flip, Left = Chưa nhớ, Right = Đã nhớ)
  useEffect(() => {
    if (activeTab !== "flashcard" || flashDone || !currentCard) return;
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.code === "Space") {
        e.preventDefault();
        setIsFlipped((v) => !v);
      } else if (e.key === "ArrowRight" || e.key === "2") {
        void handleFlashChoice(true);
      } else if (e.key === "ArrowLeft" || e.key === "1") {
        void handleFlashChoice(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [activeTab, flashDone, currentCard, cardIndex, knownWordIds, retryWords]); // eslint-disable-line react-hooks/exhaustive-deps

  // ============================================================================
  // QUIZ / FILL-IN-BLANK HANDLERS
  // ============================================================================
  const currentDrill = quizDrills[quizIndex] || null;

  const submitDrillCheck = (chosenValue: string) => {
    if (!currentDrill || answerChecked) return;
    let isRight = false;
    if (currentDrill.drill_type === "typing") {
      const normUser = normalizeAnswer(chosenValue);
      isRight =
        normUser.length > 0 &&
        currentDrill.acceptable_answers.some(
          (acc) => normalizeAnswer(acc) === normUser
        );
    } else {
      isRight = chosenValue === currentDrill.correct_answer;
    }

    setSelectedOption(chosenValue);
    setAnswerChecked(true);
    setAnswerIsCorrect(isRight);
    if (isRight) {
      setQuizCorrectCount((c) => c + 1);
    } else {
      setQuizWrongDrills((prev) => [...prev, currentDrill]);
    }
    setQuizResultsLog((prev) => [
      ...prev,
      { vocabulary_id: currentDrill.vocabulary_id, known: isRight },
    ]);

    if (currentDrill.audio_text) {
      speakText(currentDrill.audio_text);
    }
  };

  const handleNextDrill = async () => {
    if (quizIndex + 1 >= quizDrills.length) {
      setQuizDone(true);
      if (quizResultsLog.length > 0) {
        try {
          const res = await apiClient.recordVocabPractice({
            language_code: activeLanguage,
            session_type: "quiz",
            items: quizResultsLog,
          });
          setToastMessage(res.message_vi);
          await refreshUser();
        } catch {
          // ignore network error
        }
      }
      return;
    }
    setQuizIndex((i) => i + 1);
    setSelectedOption(null);
    setTypedAnswer("");
    setAnswerChecked(false);
    setAnswerIsCorrect(false);
    setShowQuizHint(false);
  };

  // ============================================================================
  // MATCH PAIRS (5 PAIRS / ROUND) DERIVED DATA
  // ============================================================================
  const matchWords = practiceSet?.words || [];
  const totalMatchRounds = Math.max(1, Math.ceil(matchWords.length / 5));
  const roundWords = useMemo(
    () => matchWords.slice(matchRound * 5, matchRound * 5 + 5),
    [matchWords, matchRound]
  );
  const shuffledRightWords = useMemo(() => {
    const arr = [...roundWords];
    // Deterministic shuffle per round so cards don't jump on clicks
    for (let i = arr.length - 1; i > 0; i -= 1) {
      const seed = (arr[i].term.charCodeAt(0) + matchRound * 7 + i * 13) % (i + 1);
      [arr[i], arr[seed]] = [arr[seed], arr[i]];
    }
    return arr;
  }, [roundWords, matchRound]);

  const handleMatchRightClick = (rightWord: VocabPracticeWordItem) => {
    if (!selectedLeftId || matchedIds.includes(rightWord.vocabulary_id)) return;
    if (selectedLeftId === rightWord.vocabulary_id) {
      const nextMatched = [...matchedIds, rightWord.vocabulary_id];
      setMatchedIds(nextMatched);
      setSelectedLeftId(null);
      if (nextMatched.length === roundWords.length) {
        void apiClient
          .recordVocabPractice({
            language_code: activeLanguage,
            session_type: "match",
            items: roundWords.map((w) => ({
              vocabulary_id: w.vocabulary_id,
              known: true,
            })),
          })
          .then((res) => {
            setToastMessage(res.message_vi);
            return refreshUser();
          })
          .catch(() => {});
      }
    } else {
      setWrongPairFlash({ left: selectedLeftId, right: rightWord.vocabulary_id });
      window.setTimeout(() => setWrongPairFlash(null), 500);
    }
  };

  // Dictionary save handler
  const handleSaveWord = async (item: VocabularyCatalogItem) => {
    setSavingWordId(item.vocabulary_id);
    try {
      await apiClient.enrollVocabularyBatch({
        language_code: activeLanguage,
        vocabulary_ids: [item.vocabulary_id],
      });
      setToastMessage(`Đã lưu từ "${item.term}" vào sổ ôn tập của bạn.`);
      await loadDictionary();
    } finally {
      setSavingWordId(null);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-5 pb-12">
      {/* 1. CLEAN HEADER + 3 BIG FRIENDLY TABS */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 sm:p-5 space-y-4 shadow-none">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
              {activeLanguage === "zh"
                ? "Ôn tập Từ vựng & Bài tập Tiếng Trung"
                : "Ôn tập Từ vựng & Bài tập Tiếng Anh"}
            </h1>
            <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
              {activeLanguage === "zh"
                ? "Học 20 thẻ Flashcard ngẫu nhiên rồi làm ngay bài tập điền từ vào câu, chọn nghĩa, nghe gõ từ & ghép cặp."
                : "Học 20 thẻ Flashcard ngẫu nhiên và làm bài tập điền từ vào câu."}
            </p>
          </div>

          <button
            type="button"
            disabled={loadingPractice}
            onClick={() => void loadRandomPracticeSet()}
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 disabled:opacity-50 px-3.5 py-2 text-xs font-bold text-white transition"
          >
            <Shuffle className="w-3.5 h-3.5" />
            <span>{loadingPractice ? "Đang trộn..." : "Đổi 20 từ ngẫu nhiên mới"}</span>
          </button>
        </div>

        {/* 3 Main Clear Tabs */}
        <div className="grid grid-cols-3 gap-2">
          <button
            type="button"
            onClick={() => setActiveTab("flashcard")}
            className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-xs sm:text-sm font-bold transition ${
              activeTab === "flashcard"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <Layers className="w-4 h-4 shrink-0" />
            <span>Flashcard ({flashQueue.length || 20} từ)</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("quiz")}
            className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-xs sm:text-sm font-bold transition ${
              activeTab === "quiz"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <ClipboardCheck className="w-4 h-4 shrink-0" />
            <span>Bài tập Điền câu</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("dictionary")}
            className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-xs sm:text-sm font-bold transition ${
              activeTab === "dictionary"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <BookOpen className="w-4 h-4 shrink-0" />
            <span>Tra kho từ</span>
          </button>
        </div>

        {/* Simple 1-Row Level / Topic Picker (ZH) */}
        {activeLanguage === "zh" && (
          <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-bold text-stone-500 dark:text-slate-400 mr-1">
              Chọn cấp / chủ đề:
            </span>
            {ZH_LEVEL_PRESETS.map((preset) => {
              const active = selectedPresetId === preset.id;
              return (
                <button
                  key={preset.id}
                  type="button"
                  onClick={() => {
                    setSelectedPresetId(preset.id);
                    setDictPage(1);
                  }}
                  className={`px-2.5 py-1 rounded-md text-xs font-semibold border transition ${
                    active
                      ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300 font-bold"
                      : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-300 hover:border-stone-300"
                  }`}
                >
                  {preset.label}
                </button>
              );
            })}
          </div>
        )}
      </div>

      {toastMessage && (
        <div className="rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 px-4 py-2.5 text-xs font-semibold text-emerald-800 dark:text-emerald-200 flex items-center justify-between gap-2">
          <span className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            {toastMessage}
          </span>
          <button
            type="button"
            onClick={() => setToastMessage(null)}
            className="text-[11px] underline"
          >
            Đóng
          </button>
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 1: CLEAN 20-WORD RANDOM FLASHCARDS                               */}
      {/* ==================================================================== */}
      {activeTab === "flashcard" && (
        <div className="space-y-4">
          {loadingPractice ? (
            <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
          ) : flashDone ? (
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center space-y-5 max-w-2xl mx-auto">
              <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-emerald-50 dark:bg-emerald-950/50 text-emerald-600 dark:text-emerald-400">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <div className="space-y-1">
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  Hoàn thành lượt Flashcard ({practiceSet?.level_label})!
                </h2>
                <p className="text-sm text-stone-600 dark:text-slate-300">
                  Bạn đã nhớ{" "}
                  <strong className="text-[#0F766E] dark:text-teal-400">
                    {knownWordIds.length}/{flashQueue.length}
                  </strong>{" "}
                  từ. {retryWords.length > 0 ? `Còn ${retryWords.length} từ cần xem lại.` : "Xuất sắc!"}
                </p>
              </div>

              <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => {
                    setActiveTab("quiz");
                    setQuizSubMode("mixed");
                    if (practiceSet) resetQuizState(practiceSet.drills);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2.5 text-xs font-bold text-white transition"
                >
                  <ClipboardCheck className="w-4 h-4" />
                  Làm bài tập Điền câu cho 20 từ này
                </button>

                {retryWords.length > 0 && (
                  <button
                    type="button"
                    onClick={() => resetFlashState(retryWords)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-4 py-2.5 text-xs font-bold text-amber-800 dark:text-amber-300 transition"
                  >
                    <RotateCcw className="w-4 h-4" />
                    Ôn lại {retryWords.length} từ chưa nhớ
                  </button>
                )}

                <button
                  type="button"
                  onClick={() => void loadRandomPracticeSet()}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-2.5 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                >
                  <Shuffle className="w-4 h-4" />
                  Đổi 20 từ ngẫu nhiên mới
                </button>
              </div>
            </div>
          ) : currentCard ? (
            <div className="max-w-2xl mx-auto space-y-4">
              {/* Progress Bar & Pinyin Toggle */}
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex items-center gap-3 font-semibold text-slate-700 dark:text-slate-300">
                  <span className="font-bold text-[#0F766E] dark:text-teal-400">
                    Thẻ {cardIndex + 1} / {flashQueue.length}
                  </span>
                  <span className="text-emerald-700 dark:text-emerald-400">
                    Đã nhớ: {knownWordIds.length}
                  </span>
                  {retryWords.length > 0 && (
                    <span className="text-amber-700 dark:text-amber-400">
                      Ôn lại: {retryWords.length}
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setShowPinyinFront((v) => !v)}
                    className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1 text-xs font-medium text-slate-700 dark:text-slate-300"
                  >
                    {showPinyinFront ? (
                      <Eye className="w-3.5 h-3.5 text-[#0F766E]" />
                    ) : (
                      <EyeOff className="w-3.5 h-3.5 text-stone-400" />
                    )}
                    <span>{activeLanguage === "zh" ? "Hiện Pinyin mặt trước" : "Hiện IPA"}</span>
                  </button>
                </div>
              </div>

              <div className="h-2 w-full rounded-full bg-stone-200 dark:bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-[#0F766E] transition-all duration-300"
                  style={{
                    width: `${Math.round(((cardIndex + 1) / Math.max(1, flashQueue.length)) * 100)}%`,
                  }}
                />
              </div>

              {/* Main Flashcard */}
              <div
                onClick={() => setIsFlipped((v) => !v)}
                className="cursor-pointer select-none rounded-xl border-2 border-stone-200 dark:border-slate-800 hover:border-[#0F766E] bg-white dark:bg-slate-900 p-6 sm:p-8 min-h-[320px] flex flex-col items-center justify-center text-center transition space-y-5"
              >
                {/* Level tag + Audio button */}
                <div className="flex items-center justify-between w-full text-xs">
                  <span className="px-2.5 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 font-bold">
                    {currentCard.hsk2_level_tag || currentCard.level_tag}
                  </span>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      speakText(currentCard.term);
                    }}
                    className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 hover:border-[#0F766E] px-3 py-1.5 text-xs font-semibold text-[#0F766E] dark:text-teal-300 transition"
                  >
                    <Volume2 className="w-4 h-4" />
                    <span>Nghe phát âm</span>
                  </button>
                </div>

                {/* Main Big Word */}
                <div className="space-y-2 py-2">
                  <div
                    className={`${
                      activeLanguage === "zh"
                        ? "text-5xl sm:text-6xl font-hanzi"
                        : "text-4xl sm:text-5xl"
                    } font-bold text-slate-900 dark:text-white tracking-wide`}
                  >
                    {currentCard.term}
                  </div>

                  {(showPinyinFront || isFlipped) && currentCard.phonetic && (
                    <div className="pt-1">
                      {activeLanguage === "en" ? (
                        <IpaBadge phonetic={currentCard.phonetic} language="en" size="md" />
                      ) : (
                        <span className="text-lg font-mono font-semibold text-[#0F766E] dark:text-teal-400">
                          {currentCard.phonetic}
                        </span>
                      )}
                    </div>
                  )}
                </div>

                {/* Flipped Back Side: Meaning + Example */}
                {isFlipped ? (
                  <div className="w-full space-y-4 pt-4 border-t border-stone-200 dark:border-slate-800">
                    <div className="space-y-1.5">
                      <div className="text-xl sm:text-2xl font-bold text-[#0F766E] dark:text-teal-300">
                        {currentCard.meaning_vi}
                      </div>
                      <div className="flex flex-wrap items-center justify-center gap-2 text-xs">
                        {currentCard.sino_vietnamese && (
                          <span className="px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/50 border border-amber-500/30 text-amber-800 dark:text-amber-300 font-bold">
                            Hán-Việt: {currentCard.sino_vietnamese}
                          </span>
                        )}
                        <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300 font-medium">
                          {currentCard.part_of_speech}
                        </span>
                        {currentCard.strokes && currentCard.strokes > 0 && (
                          <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300">
                            {currentCard.strokes} nét
                          </span>
                        )}
                        {currentCard.traditional && (
                          <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300 font-hanzi">
                            Phồn thể: {currentCard.traditional}
                          </span>
                        )}
                      </div>
                    </div>

                    {currentCard.example_target && (
                      <div
                        onClick={(e) => e.stopPropagation()}
                        className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 p-3.5 text-left space-y-1"
                      >
                        <div className="flex items-start justify-between gap-2">
                          <div className="text-base font-hanzi font-semibold text-slate-900 dark:text-white leading-relaxed">
                            {currentCard.example_target}
                          </div>
                          <button
                            type="button"
                            onClick={() => speakText(currentCard.example_target)}
                            className="p-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-[#0F766E] dark:text-teal-400 shrink-0"
                            title="Nghe câu ví dụ"
                          >
                            <Volume2 className="w-3.5 h-3.5" />
                          </button>
                        </div>
                        {currentCard.example_phonetic && (
                          <div className="text-xs font-mono text-stone-500 dark:text-slate-400">
                            {currentCard.example_phonetic}
                          </div>
                        )}
                        {currentCard.example_vi && (
                          <div className="text-xs text-slate-700 dark:text-slate-300">
                            → {currentCard.example_vi.replace("[EN] ", "")}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ) : (
                  <p className="text-xs text-stone-400 dark:text-slate-500 pt-2">
                    Chạm vào thẻ (hoặc bấm phím <strong>Space</strong>) để lật xem nghĩa & câu ví dụ
                  </p>
                )}
              </div>

              {/* 2 Simple Clear Action Buttons */}
              <div className="grid grid-cols-2 gap-3">
                <button
                  type="button"
                  onClick={() => void handleFlashChoice(false)}
                  className="py-3.5 px-4 rounded-xl border-2 border-amber-400/70 bg-amber-50 hover:bg-amber-100 dark:bg-amber-950/30 dark:hover:bg-amber-950/50 text-amber-900 dark:text-amber-200 font-bold text-sm flex items-center justify-center gap-2 transition"
                >
                  <RotateCcw className="w-4 h-4" />
                  <span>Chưa nhớ (Ôn lại)</span>
                </button>
                <button
                  type="button"
                  onClick={() => void handleFlashChoice(true)}
                  className="py-3.5 px-4 rounded-xl bg-[#0F766E] hover:bg-teal-800 text-white font-bold text-sm flex items-center justify-center gap-2 transition"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Đã nhớ ✓</span>
                </button>
              </div>

              {/* Quick jump to Quiz anytime */}
              <div className="flex items-center justify-between text-xs text-stone-500 dark:text-slate-400 pt-1">
                <span>Phím tắt: Space lật thẻ • ← Chưa nhớ • → Đã nhớ</span>
                <button
                  type="button"
                  onClick={() => setActiveTab("quiz")}
                  className="font-bold text-[#0F766E] dark:text-teal-400 hover:underline"
                >
                  Chuyển sang Bài tập Điền câu →
                </button>
              </div>
            </div>
          ) : (
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-stone-500">
              Chưa có từ vựng trong mục này. Hãy chọn cấp HSK khác!
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 2: INTERACTIVE FILL-IN-THE-BLANK, QUIZ, TYPING & MATCHING        */}
      {/* ==================================================================== */}
      {activeTab === "quiz" && (
        <div className="space-y-4">
          {/* Sub-mode Selector Bar */}
          <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-3.5 flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-1.5">
              {(
                [
                  { id: "mixed", label: "Trộn đủ dạng (Khuyên dùng)" },
                  { id: "fill_blank", label: "Điền từ vào câu (填空)" },
                  { id: "meaning_mc", label: "Chọn nghĩa đúng" },
                  { id: "typing", label: "Nghe & Gõ từ" },
                  { id: "match", label: "Ghép cặp 5 từ" },
                ] as Array<{ id: QuizSubMode; label: string }>
              ).map((m) => (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => {
                    setQuizSubMode(m.id);
                    if (m.id === "match") {
                      setMatchRound(0);
                      setSelectedLeftId(null);
                      setMatchedIds([]);
                    } else {
                      void loadRandomPracticeSet(m.id);
                    }
                  }}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold border transition ${
                    quizSubMode === m.id
                      ? "bg-[#0F766E] text-white border-[#0F766E]"
                      : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
                  }`}
                >
                  {m.label}
                </button>
              ))}
            </div>
          </div>

          {loadingPractice ? (
            <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse" />
          ) : quizSubMode === "match" ? (
            /* -------- MATCH PAIRS GAME (5 PAIRS / ROUND) -------- */
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-slate-900 dark:text-white">
                    Ghép cặp Từ tiếng Trung ↔ Nghĩa tiếng Việt (Vòng {matchRound + 1}/{totalMatchRounds})
                  </h2>
                  <p className="text-xs text-stone-500 dark:text-slate-400">
                    Bấm 1 từ ở cột trái rồi bấm nghĩa tương ứng ở cột phải.
                  </p>
                </div>
                <span className="text-xs font-bold text-[#0F766E] dark:text-teal-400">
                  Đã ghép: {matchedIds.length}/{roundWords.length}
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {/* Left Column: Hanzi + Pinyin */}
                <div className="space-y-2.5">
                  {roundWords.map((w) => {
                    const done = matchedIds.includes(w.vocabulary_id);
                    const picked = selectedLeftId === w.vocabulary_id;
                    const isWrong = wrongPairFlash?.left === w.vocabulary_id;
                    return (
                      <button
                        key={w.vocabulary_id}
                        type="button"
                        disabled={done}
                        onClick={() => {
                          setSelectedLeftId(w.vocabulary_id);
                          speakText(w.term);
                        }}
                        className={`w-full text-left p-3.5 rounded-lg border-2 transition flex items-center justify-between ${
                          done
                            ? "bg-emerald-50 dark:bg-emerald-950/30 border-emerald-400 text-emerald-800 dark:text-emerald-300 opacity-75"
                            : isWrong
                            ? "bg-rose-50 dark:bg-rose-950/40 border-rose-500 text-rose-800"
                            : picked
                            ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-200"
                            : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
                        }`}
                      >
                        <div>
                          <span className="text-xl font-bold font-hanzi text-slate-900 dark:text-white">
                            {w.term}
                          </span>
                          <span className="ml-2 text-xs font-mono text-stone-500 dark:text-slate-400">
                            {w.phonetic}
                          </span>
                        </div>
                        {done ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                        ) : (
                          <Volume2 className="w-4 h-4 text-stone-400" />
                        )}
                      </button>
                    );
                  })}
                </div>

                {/* Right Column: Shuffled Vietnamese Meanings */}
                <div className="space-y-2.5">
                  {shuffledRightWords.map((w) => {
                    const done = matchedIds.includes(w.vocabulary_id);
                    const isWrong = wrongPairFlash?.right === w.vocabulary_id;
                    return (
                      <button
                        key={`r_${w.vocabulary_id}`}
                        type="button"
                        disabled={done}
                        onClick={() => handleMatchRightClick(w)}
                        className={`w-full text-left p-3.5 rounded-lg border-2 text-sm font-semibold transition min-h-[60px] flex items-center justify-between ${
                          done
                            ? "bg-emerald-50 dark:bg-emerald-950/30 border-emerald-400 text-emerald-800 dark:text-emerald-300 opacity-75"
                            : isWrong
                            ? "bg-rose-50 dark:bg-rose-950/40 border-rose-500 text-rose-800"
                            : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]"
                        }`}
                      >
                        <span>{shortMeaning(w.meaning_vi)}</span>
                        {done && <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />}
                      </button>
                    );
                  })}
                </div>
              </div>

              {roundWords.length > 0 && matchedIds.length === roundWords.length && (
                <div className="pt-2 flex flex-wrap items-center justify-between gap-3 border-t border-stone-200 dark:border-slate-800">
                  <span className="text-sm font-bold text-emerald-700 dark:text-emerald-300">
                    Tuyệt vời! Bạn đã ghép đúng cả 5 cặp vòng {matchRound + 1}!
                  </span>
                  {matchRound + 1 < totalMatchRounds ? (
                    <button
                      type="button"
                      onClick={() => {
                        setMatchRound((r) => r + 1);
                        setSelectedLeftId(null);
                        setMatchedIds([]);
                      }}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white"
                    >
                      <span>Sang vòng {matchRound + 2}/{totalMatchRounds}</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() => void loadRandomPracticeSet()}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white"
                    >
                      <Shuffle className="w-4 h-4" />
                      <span>Chơi bộ 20 từ mới</span>
                    </button>
                  )}
                </div>
              )}
            </div>
          ) : quizDone ? (
            /* -------- END OF QUIZ SUMMARY -------- */
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center space-y-5 max-w-2xl mx-auto">
              <div className="inline-flex h-14 w-14 items-center justify-center rounded-xl bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-400">
                <CheckCircle2 className="w-8 h-8" />
              </div>
              <div className="space-y-1">
                <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                  Hoàn thành bài ôn luyện ({practiceSet?.level_label})!
                </h2>
                <p className="text-base font-bold text-[#0F766E] dark:text-teal-400">
                  Kết quả: {quizCorrectCount} / {quizDrills.length} câu đúng (
                  {Math.round((quizCorrectCount / Math.max(1, quizDrills.length)) * 100)}%)
                </p>
              </div>

              <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
                {quizWrongDrills.length > 0 && (
                  <button
                    type="button"
                    onClick={() => resetQuizState(quizWrongDrills)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-4 py-2.5 text-xs font-bold text-amber-800 dark:text-amber-300"
                  >
                    <RotateCcw className="w-4 h-4" />
                    Làm lại {quizWrongDrills.length} câu làm sai
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => void loadRandomPracticeSet()}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2.5 text-xs font-bold text-white"
                >
                  <Shuffle className="w-4 h-4" />
                  Làm bộ 20 câu mới
                </button>
              </div>
            </div>
          ) : currentDrill ? (
            /* -------- ACTIVE QUESTION CARD (FILL-BLANK / MC / TYPING) -------- */
            <div className="max-w-2xl mx-auto space-y-4">
              <div className="flex items-center justify-between text-xs font-semibold">
                <span className="text-[#0F766E] dark:text-teal-400 font-bold">
                  Câu {quizIndex + 1} / {quizDrills.length}
                </span>
                <span className="text-emerald-700 dark:text-emerald-400">
                  Đúng: {quizCorrectCount} câu
                </span>
              </div>

              <div className="h-2 w-full rounded-full bg-stone-200 dark:bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-[#0F766E] transition-all duration-300"
                  style={{
                    width: `${Math.round(((quizIndex + 1) / Math.max(1, quizDrills.length)) * 100)}%`,
                  }}
                />
              </div>

              <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 space-y-5">
                {/* Question type label + Audio + Hint toggle */}
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="px-2.5 py-1 rounded-md bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 text-xs font-bold">
                    {currentDrill.prompt_label_vi}
                  </span>
                  <div className="flex items-center gap-1.5">
                    {currentDrill.audio_text && (
                      <button
                        type="button"
                        onClick={() => speakText(currentDrill.audio_text || currentDrill.term)}
                        className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-2.5 py-1 text-xs font-semibold text-[#0F766E] dark:text-teal-300"
                      >
                        <Volume2 className="w-3.5 h-3.5" />
                        <span>Nghe</span>
                      </button>
                    )}
                    {currentDrill.hint_vi && (
                      <button
                        type="button"
                        onClick={() => setShowQuizHint((v) => !v)}
                        className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 px-2.5 py-1 text-xs font-medium text-stone-600 dark:text-slate-300"
                      >
                        <HelpCircle className="w-3.5 h-3.5" />
                        <span>Gợi ý</span>
                      </button>
                    )}
                  </div>
                </div>

                {/* Main Prompt (Big legible sentence with highlighted blank or big Hanzi) */}
                <div className="rounded-xl bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-5 space-y-2 text-center">
                  {currentDrill.drill_type === "fill_blank" ||
                  (currentDrill.drill_type === "typing" &&
                    currentDrill.prompt_main.includes("_____")) ? (
                    <div className="text-xl sm:text-2xl font-hanzi font-bold text-slate-900 dark:text-white leading-relaxed">
                      {currentDrill.prompt_main.split("_____").map((part, idx, arr) => (
                        <React.Fragment key={idx}>
                          {part}
                          {idx < arr.length - 1 && (
                            <span
                              className={`inline-block mx-1 px-3 py-0.5 rounded-md border-b-2 ${
                                answerChecked
                                  ? answerIsCorrect
                                    ? "bg-emerald-100 dark:bg-emerald-950/60 border-emerald-600 text-emerald-800 dark:text-emerald-300"
                                    : "bg-rose-100 dark:bg-rose-950/60 border-rose-600 text-rose-800 dark:text-rose-300"
                                  : "bg-teal-50 dark:bg-teal-950/50 border-[#0F766E] text-[#0F766E] dark:text-teal-300"
                              }`}
                            >
                              {answerChecked ? currentDrill.term : " _____ "}
                            </span>
                          )}
                        </React.Fragment>
                      ))}
                    </div>
                  ) : currentDrill.drill_type === "meaning_mc" ? (
                    <div className="text-4xl sm:text-5xl font-hanzi font-bold text-slate-900 dark:text-white py-2">
                      {currentDrill.prompt_main}
                    </div>
                  ) : (
                    <div className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white py-1">
                      {currentDrill.prompt_main}
                    </div>
                  )}

                  {currentDrill.prompt_sub && (
                    <p className="text-xs sm:text-sm text-stone-600 dark:text-slate-300">
                      {currentDrill.prompt_sub}
                    </p>
                  )}

                  {showQuizHint && currentDrill.hint_vi && (
                    <p className="text-xs text-amber-800 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/40 border border-amber-300/60 rounded-md px-3 py-1.5 inline-block mt-1">
                      {currentDrill.hint_vi}
                    </p>
                  )}
                </div>

                {/* Answer Area: Typing vs Multiple Choice */}
                {currentDrill.drill_type === "typing" ? (
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      if (answerChecked) {
                        void handleNextDrill();
                      } else if (typedAnswer.trim()) {
                        submitDrillCheck(typedAnswer);
                      }
                    }}
                    className="space-y-3"
                  >
                    <div className="relative">
                      <Keyboard className="w-4 h-4 text-stone-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                      <input
                        type="text"
                        autoFocus
                        disabled={answerChecked}
                        value={typedAnswer}
                        onChange={(e) => setTypedAnswer(e.target.value)}
                        placeholder={
                          activeLanguage === "zh"
                            ? "Gõ chữ Hán (VD: 学习) hoặc Pinyin (VD: xuexi)..."
                            : "Gõ từ tiếng Anh..."
                        }
                        className="w-full rounded-lg border-2 border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-950 pl-10 pr-4 py-3 text-base font-semibold text-slate-900 dark:text-white focus:border-[#0F766E] focus:outline-none"
                      />
                    </div>
                    {!answerChecked && (
                      <button
                        type="submit"
                        disabled={!typedAnswer.trim()}
                        className="w-full py-3 rounded-lg bg-[#0F766E] hover:bg-teal-800 disabled:opacity-40 text-white text-sm font-bold transition"
                      >
                        Kiểm tra đáp án
                      </button>
                    )}
                  </form>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {currentDrill.options.map((opt) => {
                      const isPicked = selectedOption === opt;
                      const isRightOpt = opt === currentDrill.correct_answer;
                      let styleCls =
                        "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-700 text-slate-900 dark:text-white hover:border-[#0F766E]";
                      if (answerChecked) {
                        if (isRightOpt) {
                          styleCls =
                            "bg-emerald-50 dark:bg-emerald-950/50 border-emerald-600 text-emerald-900 dark:text-emerald-200 font-bold";
                        } else if (isPicked) {
                          styleCls =
                            "bg-rose-50 dark:bg-rose-950/50 border-rose-500 text-rose-900 dark:text-rose-200";
                        } else {
                          styleCls =
                            "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-stone-400 opacity-65";
                        }
                      }
                      const isHanziOpt = currentDrill.drill_type !== "meaning_mc";
                      return (
                        <button
                          key={opt}
                          type="button"
                          disabled={answerChecked}
                          onClick={() => submitDrillCheck(opt)}
                          className={`p-3.5 rounded-lg border-2 text-left transition flex items-center justify-between gap-2 ${styleCls}`}
                        >
                          <span
                            className={
                              isHanziOpt
                                ? "text-lg font-hanzi font-bold"
                                : "text-sm font-semibold leading-snug"
                            }
                          >
                            {opt}
                          </span>
                          {answerChecked && isRightOpt && (
                            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                          )}
                          {answerChecked && isPicked && !isRightOpt && (
                            <XCircle className="w-4 h-4 text-rose-600 shrink-0" />
                          )}
                        </button>
                      );
                    })}
                  </div>
                )}

                {/* Instant Feedback Banner + Next Button */}
                {answerChecked && (
                  <div
                    className={`rounded-lg border p-4 space-y-2.5 ${
                      answerIsCorrect
                        ? "bg-emerald-50 dark:bg-emerald-950/30 border-emerald-300 dark:border-emerald-700"
                        : "bg-rose-50 dark:bg-rose-950/30 border-rose-300 dark:border-rose-700"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span
                        className={`text-sm font-bold flex items-center gap-1.5 ${
                          answerIsCorrect
                            ? "text-emerald-800 dark:text-emerald-300"
                            : "text-rose-800 dark:text-rose-300"
                        }`}
                      >
                        {answerIsCorrect ? (
                          <>
                            <CheckCircle2 className="w-4 h-4" /> Chính xác!
                          </>
                        ) : (
                          <>
                            <XCircle className="w-4 h-4" /> Chưa đúng — Đáp án:{" "}
                            <span className="font-hanzi">{currentDrill.correct_answer}</span>
                          </>
                        )}
                      </span>
                      <button
                        type="button"
                        onClick={() => void handleNextDrill()}
                        className="inline-flex items-center gap-1 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                      >
                        <span>
                          {quizIndex + 1 >= quizDrills.length ? "Xem kết quả" : "Câu tiếp theo"}
                        </span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
                      {currentDrill.explanation_vi}
                    </p>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-stone-500">
              Không có câu hỏi nào cho mục này. Hãy chọn cấp HSK khác!
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 3: CLEAN DICTIONARY SEARCH & PERSONAL WORDBOOK                   */}
      {/* ==================================================================== */}
      {activeTab === "dictionary" && (
        <div className="space-y-4">
          <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex flex-col sm:flex-row sm:items-center gap-3">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-stone-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                placeholder={`Tra cứu trong ${(catalog?.total_catalog_words || 12407).toLocaleString()} từ theo chữ Hán, Pinyin, nghĩa Việt hoặc Hán-Việt...`}
                className="w-full rounded-lg border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 pl-9 pr-3 py-2 text-xs text-slate-900 dark:text-white focus:border-[#0F766E] focus:outline-none"
              />
            </div>

            <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 dark:text-slate-300 cursor-pointer shrink-0">
              <input
                type="checkbox"
                checked={onlySaved}
                onChange={(e) => {
                  setOnlySaved(e.target.checked);
                  setDictPage(1);
                }}
                className="rounded border-stone-300 text-[#0F766E]"
              />
              Chỉ xem từ đã lưu
            </label>

            <span className="text-xs text-stone-500 dark:text-slate-400 shrink-0">
              {(catalog?.filtered_count ?? 0).toLocaleString()} từ
            </span>
          </div>

          {loadingCatalog ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <div
                  key={i}
                  className="h-36 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 animate-pulse"
                />
              ))}
            </div>
          ) : catalog && catalog.items.length > 0 ? (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
                {catalog.items.map((item) => {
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
                      className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 flex flex-col justify-between gap-2.5"
                    >
                      <div className="space-y-2">
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="text-2xl font-bold font-hanzi text-slate-900 dark:text-white">
                                {item.term}
                              </span>
                              <button
                                type="button"
                                onClick={() => speakText(item.term)}
                                className="p-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 text-[#0F766E] dark:text-teal-400"
                                title="Nghe phát âm"
                              >
                                <Volume2 className="w-3.5 h-3.5" />
                              </button>
                            </div>
                            <div className="flex flex-wrap items-center gap-1.5 mt-0.5 text-xs">
                              <span className="font-mono font-semibold text-[#0F766E] dark:text-teal-400">
                                {item.phonetic}
                              </span>
                              {item.sino_vietnamese && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded bg-amber-50 dark:bg-amber-950/50 text-amber-800 dark:text-amber-300 font-bold">
                                  {item.sino_vietnamese}
                                </span>
                              )}
                              {strokes && strokes > 0 && (
                                <span className="text-[10px] text-stone-500">
                                  {strokes} nét
                                </span>
                              )}
                              {traditional && (
                                <span className="text-[10px] text-stone-500 font-hanzi">
                                  Phồn: {traditional}
                                </span>
                              )}
                            </div>
                          </div>

                          <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-[10px] font-bold text-stone-600 dark:text-slate-300 shrink-0">
                            {item.hsk2_level_tag || item.level_tag}
                          </span>
                        </div>

                        <p className="text-xs font-semibold text-slate-800 dark:text-slate-200">
                          {item.meaning_vi}
                        </p>

                        {item.example_target && (
                          <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200/80 dark:border-slate-800 p-2.5 text-[11px] space-y-0.5">
                            <div className="font-hanzi font-semibold text-slate-900 dark:text-white">
                              {item.example_target}
                            </div>
                            {item.example_vi && (
                              <div className="text-stone-600 dark:text-slate-400">
                                → {item.example_vi.replace("[EN] ", "")}
                              </div>
                            )}
                          </div>
                        )}
                      </div>

                      <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 flex items-center justify-end">
                        {item.in_fsrs ? (
                          <span className="inline-flex items-center gap-1 text-[11px] font-bold text-emerald-700 dark:text-emerald-400">
                            <CheckCircle2 className="w-3.5 h-3.5" />
                            Đã lưu sổ ôn
                          </span>
                        ) : (
                          <button
                            type="button"
                            disabled={savingWordId === item.vocabulary_id}
                            onClick={() => void handleSaveWord(item)}
                            className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-2.5 py-1 text-[11px] font-bold text-white transition"
                          >
                            <Plus className="w-3 h-3" />
                            Lưu từ
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="flex items-center justify-between pt-2 text-xs">
                <button
                  type="button"
                  disabled={dictPage <= 1}
                  onClick={() => setDictPage((p) => Math.max(1, p - 1))}
                  className="inline-flex items-center gap-1 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 font-bold disabled:opacity-40"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Trang trước
                </button>
                <span className="text-stone-600 dark:text-slate-400">
                  Trang <strong>{catalog.page}</strong> / {catalog.total_pages}
                </span>
                <button
                  type="button"
                  disabled={dictPage >= catalog.total_pages}
                  onClick={() => setDictPage((p) => Math.min(catalog.total_pages, p + 1))}
                  className="inline-flex items-center gap-1 rounded-lg border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-1.5 font-bold disabled:opacity-40"
                >
                  Trang sau
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </>
          ) : (
            <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 text-center text-sm text-stone-500">
              Không tìm thấy từ vựng phù hợp.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
