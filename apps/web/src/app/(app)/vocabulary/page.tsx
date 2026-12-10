"use client";

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  ClipboardCheck,
  Eye,
  EyeOff,
  FolderTree,
  Grid3X3,
  Headphones,
  HelpCircle,
  Keyboard,
  Layers,
  ListFilter,
  PenTool,
  Plus,
  RotateCcw,
  Search,
  Shuffle,
  Type,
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
  VocabularyCollectionsResponse,
} from "@/types";
import { speakNativeAudio } from "@/lib/utils";
import { IpaBadge } from "@/components/IpaBadge";
import { VocabListeningTab } from "@/components/vocabulary/VocabListeningTab";
import { VocabWritingTab } from "@/components/vocabulary/VocabWritingTab";

type MainTab = "flashcard" | "listening" | "writing" | "quiz" | "dictionary";
type QuizSubMode = "mixed" | "fill_blank" | "meaning_mc" | "typing" | "match";
type BrowseMode = "topic" | "pinyin" | "radical" | "hsk";
type PinyinSubMode = "letter" | "initial";
type SortOrderMode = "random" | "level_asc" | "pinyin_asc";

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
  { id: "SAVED", label: "Sổ đã lưu", level: "SAVED", pack: "ALL" },
  { id: "ALL", label: "Ngẫu nhiên tất cả", level: "ALL", pack: "ALL" },
];

const HSK_SUB_FILTERS: Array<{ id: string; label: string }> = [
  { id: "ALL", label: "Tất cả HSK" },
  { id: "HSK1-2", label: "HSK 1–2 (Cơ bản)" },
  { id: "HSK3-4", label: "HSK 3–4 (Trung cấp)" },
  { id: "HSK5-6", label: "HSK 5–6 (Cao cấp)" },
  { id: "HSK3-L7-L9", label: "HSK 7–9" },
];

const PINYIN_INITIAL_GROUPS: Array<{ title: string; codes: string[] }> = [
  { title: "Âm môi", codes: ["b", "p", "m", "f"] },
  { title: "Đầu lưỡi", codes: ["d", "t", "n", "l"] },
  { title: "Cuống lưỡi", codes: ["g", "k", "h"] },
  { title: "Mặt lưỡi", codes: ["j", "q", "x"] },
  { title: "Cong lưỡi", codes: ["zh", "ch", "sh", "r"] },
  { title: "Đầu lưỡi phẳng", codes: ["z", "c", "s"] },
  { title: "Bán nguyên âm & Nguyên âm", codes: ["y", "w", "a", "e", "o"] },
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
  const [browseMode, setBrowseMode] = useState<BrowseMode>("topic");
  const [selectedPresetId, setSelectedPresetId] = useState<string>("HSK2-1");
  const [selectedTopic, setSelectedTopic] = useState<string>("Ăn uống & ẩm thực");
  const [selectedPack, setSelectedPack] = useState<string>("ALL");
  const [pinyinSubMode, setPinyinSubMode] = useState<PinyinSubMode>("letter");
  const [selectedPinyinLetter, setSelectedPinyinLetter] = useState<string>("A");
  const [selectedPinyinInitial, setSelectedPinyinInitial] = useState<string>("zh");
  const [selectedRadical, setSelectedRadical] = useState<string>("氵");
  const [subHskFilter, setSubHskFilter] = useState<string>("ALL");
  const [sortOrder, setSortOrder] = useState<SortOrderMode>("level_asc");
  const [batchSize, setBatchSize] = useState<number>(20);
  const [batchOffset, setBatchOffset] = useState<number>(0);
  const [showFilterPanel, setShowFilterPanel] = useState<boolean>(true);
  const [quizSubMode, setQuizSubMode] = useState<QuizSubMode>("mixed");

  // Topic / Pinyin A-Z / Initials / Radicals live metadata
  const [collections, setCollections] = useState<VocabularyCollectionsResponse | null>(null);
  const [enrollingBatch, setEnrollingBatch] = useState<boolean>(false);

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

  // Unified active filter query powering Flashcard, Quiz/Match, Dictionary & Batch Save
  const activeQuery = useMemo(() => {
    if (activeLanguage !== "zh") {
      return {
        level: "ALL",
        pack: "ALL",
        topic: "ALL",
        pinyin_initial: "ALL",
        radical: "ALL",
        sort_order: sortOrder,
      };
    }
    if (browseMode === "topic") {
      return {
        level: subHskFilter,
        pack: selectedPack,
        topic: selectedPack === "ALL" ? selectedTopic : "ALL",
        pinyin_initial: "ALL",
        radical: "ALL",
        sort_order: sortOrder,
      };
    }
    if (browseMode === "pinyin") {
      return {
        level: subHskFilter,
        pack: "ALL",
        topic: "ALL",
        pinyin_initial: pinyinSubMode === "letter" ? selectedPinyinLetter : selectedPinyinInitial,
        radical: "ALL",
        sort_order: sortOrder,
      };
    }
    if (browseMode === "radical") {
      return {
        level: subHskFilter,
        pack: "ALL",
        topic: "ALL",
        pinyin_initial: "ALL",
        radical: selectedRadical,
        sort_order: sortOrder,
      };
    }
    return {
      level: activePreset.level,
      pack: activePreset.pack,
      topic: "ALL",
      pinyin_initial: "ALL",
      radical: "ALL",
      sort_order: sortOrder,
    };
  }, [
    activeLanguage,
    activePreset.level,
    activePreset.pack,
    browseMode,
    pinyinSubMode,
    selectedPack,
    selectedPinyinInitial,
    selectedPinyinLetter,
    selectedRadical,
    selectedTopic,
    sortOrder,
    subHskFilter,
  ]);

  // Read optional URL params (?tab=quiz&level=HSK2-2&browse=pinyin)
  useEffect(() => {
    if (typeof window === "undefined") return;
    const sp = new URLSearchParams(window.location.search);
    const qTab = sp.get("tab") || sp.get("mode");
    const qLvl = sp.get("level");
    const qBrowse = sp.get("browse");
    if (
      qTab === "quiz" ||
      qTab === "flashcard" ||
      qTab === "listening" ||
      qTab === "writing" ||
      qTab === "dictionary"
    ) {
      setActiveTab(qTab);
    } else if (qTab === "catalog") {
      setActiveTab("dictionary");
    }
    if (
      qBrowse === "topic" ||
      qBrowse === "pinyin" ||
      qBrowse === "radical" ||
      qBrowse === "hsk"
    ) {
      setBrowseMode(qBrowse);
    }
    if (qLvl) {
      const matched = ZH_LEVEL_PRESETS.find(
        (p) => p.id === qLvl || p.level === qLvl
      );
      if (matched) {
        setSelectedPresetId(matched.id);
        if (!qBrowse) setBrowseMode("hsk");
      }
    }
  }, []);

  // Load Topic / Pinyin A-Z / Initial / Radical metadata counts once for ZH
  useEffect(() => {
    if (isLoadingAuth || activeLanguage !== "zh") return;
    apiClient
      .getVocabularyCollections("zh")
      .then((res) => setCollections(res))
      .catch(() => {});
  }, [activeLanguage, isLoadingAuth]);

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
    async (
      modeOverride?: QuizSubMode,
      sortOverride?: SortOrderMode,
      offsetOverride?: number,
      countOverride?: number
    ) => {
      if (isLoadingAuth) return;
      const effectiveMode = modeOverride ?? quizSubMode;
      const apiMode = effectiveMode === "match" ? "mixed" : effectiveMode;
      const effSort = sortOverride ?? activeQuery.sort_order;
      const effOffset = offsetOverride ?? batchOffset;
      const effCount = countOverride ?? batchSize;
      setLoadingPractice(true);
      setToastMessage(null);
      try {
        const res = await apiClient.getVocabPracticeSet({
          lang: activeLanguage,
          level: activeQuery.level,
          pack: activeQuery.pack,
          topic: activeQuery.topic,
          pinyin_initial: activeQuery.pinyin_initial,
          radical: activeQuery.radical,
          sort_order: effSort,
          offset: effSort === "random" ? 0 : effOffset,
          count: effCount,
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
    [activeLanguage, activeQuery, batchOffset, batchSize, isLoadingAuth, quizSubMode]
  );

  // Track filter scope key to reset sequential batchOffset cleanly without double-fetching
  const prevScopeKeyRef = useRef<string>("");
  const scopeKey = `${activeLanguage}|${activeQuery.level}|${activeQuery.pack}|${activeQuery.topic}|${activeQuery.pinyin_initial}|${activeQuery.radical}|${activeQuery.sort_order}|${batchSize}`;

  // Reload words whenever active language, filter scope, batchSize or batchOffset changes
  useEffect(() => {
    if (isLoadingAuth) return;
    if (prevScopeKeyRef.current !== scopeKey) {
      prevScopeKeyRef.current = scopeKey;
      if (batchOffset !== 0) {
        setBatchOffset(0);
        return;
      }
    }
    void loadRandomPracticeSet();
  }, [scopeKey, batchOffset, isLoadingAuth]); // eslint-disable-line react-hooks/exhaustive-deps

  // Load dictionary catalog only when Tab 3 is active
  const loadDictionary = useCallback(async () => {
    if (isLoadingAuth || activeTab !== "dictionary") return;
    setLoadingCatalog(true);
    try {
      const isHsk2 = activeQuery.level.startsWith("HSK2-");
      const dictLevel =
        activeQuery.level === "SAVED" ? "ALL" : activeQuery.level;
      const res = await apiClient.getVocabularyCatalog({
        lang: activeLanguage,
        system: isHsk2 ? "hsk2" : "hsk3",
        level: activeLanguage === "zh" ? dictLevel : "ALL",
        pack: activeLanguage === "zh" ? activeQuery.pack : "ALL",
        topic: activeLanguage === "zh" ? activeQuery.topic : "ALL",
        pinyin_initial: activeLanguage === "zh" ? activeQuery.pinyin_initial : "ALL",
        radical: activeLanguage === "zh" ? activeQuery.radical : "ALL",
        search: searchApplied,
        only_in_fsrs: onlySaved || activeQuery.level === "SAVED",
        page: dictPage,
        page_size: 24,
      });
      setCatalog(res);
    } finally {
      setLoadingCatalog(false);
    }
  }, [
    activeLanguage,
    activeQuery,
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

  // Batch-enroll 20 words from the currently selected Topic / Pinyin / Radical / HSK group
  const handleBatchEnrollCurrentScope = async () => {
    setEnrollingBatch(true);
    try {
      const batchLevel =
        activeQuery.pack !== "ALL"
          ? `PACK:${activeQuery.pack}`
          : activeQuery.level === "SAVED"
          ? "ALL"
          : activeQuery.level;
      const res = await apiClient.enrollVocabularyBatch({
        language_code: activeLanguage,
        system: batchLevel.startsWith("HSK2-") ? "hsk2" : "hsk3",
        level: batchLevel,
        topic: activeQuery.topic !== "ALL" ? activeQuery.topic : undefined,
        pinyin_initial:
          activeQuery.pinyin_initial !== "ALL" ? activeQuery.pinyin_initial : undefined,
        radical: activeQuery.radical !== "ALL" ? activeQuery.radical : undefined,
        count: 20,
      });
      setToastMessage(res.status_message_vi);
      await loadDictionary();
    } finally {
      setEnrollingBatch(false);
    }
  };

  const pinyinInitialMap = useMemo(() => {
    const map = new Map<string, { total_words: number; hsk1_2_words: number; sub_label: string }>();
    for (const item of collections?.pinyin_initials || []) {
      map.set(item.code, {
        total_words: item.total_words,
        hsk1_2_words: item.hsk1_2_words,
        sub_label: item.sub_label,
      });
    }
    return map;
  }, [collections]);

  const handleCompleteSkillSession = async (
    sessionType: "listening" | "writing",
    items: Array<{ vocabulary_id: string; known: boolean }>
  ) => {
    if (items.length === 0) return;
    try {
      const res = await apiClient.recordVocabPractice({
        language_code: activeLanguage,
        session_type: sessionType,
        items,
      });
      setToastMessage(res.message_vi);
      await refreshUser();
    } catch {
      // ignore network error
    }
  };

  const poolSize = practiceSet?.total_pool_size ?? 0;
  const actualWordCount = flashQueue.length;
  const effectiveTargetCount =
    poolSize > 0 ? Math.min(batchSize, poolSize) : batchSize;
  const listeningDrills = practiceSet?.listening_drills || [];
  const totalBatches = Math.max(1, Math.ceil(Math.max(1, poolSize) / batchSize));
  const currentBatchNumber = Math.floor(batchOffset / batchSize) + 1;

  return (
    <div className="max-w-5xl mx-auto space-y-5 pb-12">
      {/* 1. CLEAN HEADER + 5-SKILL STUDIO TABS */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 sm:p-5 space-y-4 shadow-none">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-lg sm:text-xl font-bold text-slate-900 dark:text-white">
              {activeLanguage === "zh"
                ? "Ôn tập Từ vựng Toàn diện (Flashcard • Nghe • Viết • Điền câu)"
                : "Ôn tập Từ vựng Toàn diện Tiếng Anh"}
            </h1>
            <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
              {activeLanguage === "zh"
                ? "Chọn Chủ đề, Pinyin A–Z, Bộ thủ hoặc cấp HSK — luyện trọn bộ Flashcard, Luyện nghe, Tập viết chữ Hán & Điền câu."
                : "Học Flashcard, luyện nghe, luyện viết nhớ từ và làm bài tập điền câu."}
            </p>
          </div>

          <button
            type="button"
            disabled={loadingPractice}
            onClick={() => void loadRandomPracticeSet(undefined, "random", 0)}
            className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 disabled:opacity-50 px-3.5 py-2 text-xs font-bold text-white transition"
          >
            <Shuffle className="w-3.5 h-3.5" />
            <span>
              {loadingPractice
                ? "Đang tải..."
                : poolSize > 0 && poolSize <= batchSize
                ? `Xáo trộn ${actualWordCount || poolSize} từ này`
                : `Trộn ${effectiveTargetCount} từ ngẫu nhiên`}
            </span>
          </button>
        </div>

        {/* 5 Main Clear Study Tabs — Exact synchronized counts */}
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
          <button
            type="button"
            onClick={() => setActiveTab("flashcard")}
            className={`flex items-center justify-center gap-1.5 rounded-md border px-2.5 py-2.5 text-xs font-bold transition ${
              activeTab === "flashcard"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <Layers className="w-3.5 h-3.5 shrink-0" />
            <span>Flashcard ({actualWordCount})</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("listening")}
            className={`flex items-center justify-center gap-1.5 rounded-md border px-2.5 py-2.5 text-xs font-bold transition ${
              activeTab === "listening"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <Headphones className="w-3.5 h-3.5 shrink-0" />
            <span>Luyện nghe ({listeningDrills.length || actualWordCount})</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("writing")}
            className={`flex items-center justify-center gap-1.5 rounded-md border px-2.5 py-2.5 text-xs font-bold transition ${
              activeTab === "writing"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <PenTool className="w-3.5 h-3.5 shrink-0" />
            <span>Luyện viết ({actualWordCount})</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("quiz")}
            className={`flex items-center justify-center gap-1.5 rounded-md border px-2.5 py-2.5 text-xs font-bold transition ${
              activeTab === "quiz"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <ClipboardCheck className="w-3.5 h-3.5 shrink-0" />
            <span>Điền câu ({quizDrills.length})</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("dictionary")}
            className={`col-span-2 sm:col-span-1 flex items-center justify-center gap-1.5 rounded-md border px-2.5 py-2.5 text-xs font-bold transition ${
              activeTab === "dictionary"
                ? "bg-[#0F766E] text-white border-[#0F766E]"
                : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]/60"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5 shrink-0" />
            <span>Tra kho từ</span>
          </button>
        </div>

        {/* 4-WAY CHINESE VOCABULARY LEARNING PICKER (Collapsible for focus!) */}
        {activeLanguage === "zh" && (
          <div className="pt-3 border-t border-stone-200/80 dark:border-slate-800 space-y-3">
            {showFilterPanel && (
              <>
                {/* Mode Switcher + Batch Size & Sort Order */}
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5">
                    {(
                      [
                        { id: "topic", label: "Theo Chủ đề", icon: FolderTree },
                        { id: "pinyin", label: "Theo Pinyin A–Z", icon: Type },
                        { id: "radical", label: "Theo Bộ thủ", icon: Grid3X3 },
                        { id: "hsk", label: "Theo Cấp HSK", icon: ListFilter },
                      ] as const
                    ).map((m) => {
                      const Icon = m.icon;
                      const active = browseMode === m.id;
                      return (
                        <button
                          key={m.id}
                          type="button"
                          onClick={() => {
                            setBrowseMode(m.id);
                            setDictPage(1);
                          }}
                          className={`inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold transition ${
                            active
                              ? "bg-slate-900 dark:bg-teal-600 text-white border-slate-900 dark:border-teal-600"
                              : "bg-[#FAF9F5] dark:bg-slate-950 text-slate-700 dark:text-slate-300 border-stone-200 dark:border-slate-800 hover:border-[#0F766E]"
                          }`}
                        >
                          <Icon className="w-3.5 h-3.5" />
                          <span>{m.label}</span>
                        </button>
                      );
                    })}
                  </div>

                  {/* Batch Size + Sort Order Controls */}
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <div className="flex items-center gap-1">
                      <span className="text-stone-500 dark:text-slate-400 font-semibold">
                        Số từ/lượt:
                      </span>
                      {[10, 20, 30].map((sz) => (
                        <button
                          key={sz}
                          type="button"
                          onClick={() => setBatchSize(sz)}
                          className={`rounded-md px-2 py-1 font-bold border transition ${
                            batchSize === sz
                              ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300"
                              : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-stone-600 dark:text-slate-400"
                          }`}
                        >
                          {sz}
                        </button>
                      ))}
                    </div>

                    <div className="flex items-center gap-1">
                      <span className="text-stone-500 dark:text-slate-400 font-semibold">
                        Thứ tự:
                      </span>
                      {(
                        [
                          { id: "level_asc", label: "Dễ → Khó" },
                          { id: "pinyin_asc", label: "Pinyin A–Z" },
                          { id: "random", label: "Ngẫu nhiên" },
                        ] as const
                      ).map((s) => (
                        <button
                          key={s.id}
                          type="button"
                          onClick={() => setSortOrder(s.id)}
                          className={`rounded-md px-2 py-1 font-semibold border transition ${
                            sortOrder === s.id
                              ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300"
                              : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-stone-600 dark:text-slate-400 hover:border-stone-300"
                          }`}
                        >
                          {s.label}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

            {/* Optional HSK Difficulty Filter for Topic / Pinyin / Radical modes */}
            {browseMode !== "hsk" && (
              <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                <span className="font-bold text-stone-500 dark:text-slate-400 mr-1">
                  Độ khó HSK trong nhóm:
                </span>
                {HSK_SUB_FILTERS.map((hf) => (
                  <button
                    key={hf.id}
                    type="button"
                    onClick={() => {
                      setSubHskFilter(hf.id);
                      setDictPage(1);
                    }}
                    className={`rounded-md px-2.5 py-1 font-semibold border transition ${
                      subHskFilter === hf.id
                        ? "bg-amber-50 dark:bg-amber-950/50 border-amber-500 text-amber-900 dark:text-amber-300 font-bold"
                        : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:border-amber-400"
                    }`}
                  >
                    {hf.label}
                  </button>
                ))}
              </div>
            )}

            {/* MODE 1: THEMATIC TOPICS + CURATED PACKS */}
            {browseMode === "topic" && (
              <div className="space-y-2.5">
                <div className="flex flex-wrap gap-1.5">
                  {(collections?.topics || []).map((t) => {
                    const active = selectedPack === "ALL" && selectedTopic === t.code;
                    const displayCount =
                      subHskFilter === "HSK1-2" ? t.hsk1_2_words : t.total_words;
                    return (
                      <button
                        key={t.code}
                        type="button"
                        onClick={() => {
                          setSelectedPack("ALL");
                          setSelectedTopic(t.code);
                          setDictPage(1);
                        }}
                        title={t.sub_label}
                        className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs transition ${
                          active
                            ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-300 font-bold"
                            : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/60 font-medium"
                        }`}
                      >
                        <span>{t.label_vi}</span>
                        <span className="text-[10px] opacity-75">
                          ({displayCount.toLocaleString()})
                        </span>
                      </button>
                    );
                  })}
                </div>

                {/* 5 Curated Thematic Packs */}
                {(collections?.packs || []).length > 0 && (
                  <div className="flex flex-wrap items-center gap-1.5 pt-1 border-t border-dashed border-stone-200 dark:border-slate-800">
                    <span className="text-[11px] font-bold text-stone-500 dark:text-slate-400 mr-1">
                      Bộ tuyển chọn:
                    </span>
                    {(collections?.packs || []).map((pk) => {
                      const active = selectedPack === pk.code;
                      return (
                        <button
                          key={pk.code}
                          type="button"
                          onClick={() => {
                            setSelectedPack(pk.code);
                            setDictPage(1);
                          }}
                          className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-xs transition ${
                            active
                              ? "bg-amber-50 dark:bg-amber-950/60 border-amber-600 text-amber-900 dark:text-amber-300 font-bold"
                              : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-amber-500 font-medium"
                          }`}
                        >
                          <span>{pk.label_vi}</span>
                          <span className="text-[10px] opacity-75">({pk.total_words})</span>
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
            )}

            {/* MODE 2: PINYIN ALPHABET A–Z & 23 PINYIN INITIALS */}
            {browseMode === "pinyin" && (
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="inline-flex rounded-md border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 p-0.5 text-xs">
                    <button
                      type="button"
                      onClick={() => {
                        setPinyinSubMode("letter");
                        setDictPage(1);
                      }}
                      className={`rounded px-3 py-1 font-bold transition ${
                        pinyinSubMode === "letter"
                          ? "bg-[#0F766E] text-white"
                          : "text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      Bảng chữ cái Pinyin (A → Z)
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setPinyinSubMode("initial");
                        setDictPage(1);
                      }}
                      className={`rounded px-3 py-1 font-bold transition ${
                        pinyinSubMode === "initial"
                          ? "bg-[#0F766E] text-white"
                          : "text-slate-600 dark:text-slate-300"
                      }`}
                    >
                      Nhóm Thanh mẫu (zh/ch/sh vs z/c/s)
                    </button>
                  </div>
                  <span className="text-[11px] text-stone-500 dark:text-slate-400">
                    {pinyinSubMode === "letter"
                      ? "Ghi chú: I, U, V không đứng đầu âm tiết Pinyin chuẩn."
                      : "Chọn thanh mẫu riêng biệt: z- không lẫn zh-, c- không lẫn ch-, s- không lẫn sh-."}
                  </span>
                </div>

                {pinyinSubMode === "letter" ? (
                  <div className="grid grid-cols-6 sm:grid-cols-8 md:grid-cols-12 gap-1.5">
                    {(collections?.pinyin_letters || []).map((ltr) => {
                      const active = selectedPinyinLetter === ltr.code;
                      const cnt =
                        subHskFilter === "HSK1-2" ? ltr.hsk1_2_words : ltr.total_words;
                      return (
                        <button
                          key={ltr.code}
                          type="button"
                          onClick={() => {
                            setSelectedPinyinLetter(ltr.code);
                            setDictPage(1);
                          }}
                          className={`rounded-md border py-1.5 px-1 text-center transition flex flex-col items-center justify-center ${
                            active
                              ? "bg-[#0F766E] border-[#0F766E] text-white shadow-none"
                              : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]"
                          }`}
                        >
                          <span className="text-sm font-mono font-extrabold leading-tight">
                            {ltr.code}
                          </span>
                          <span
                            className={`text-[10px] leading-tight ${
                              active ? "text-teal-100" : "text-stone-500 dark:text-slate-400"
                            }`}
                          >
                            {cnt}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                ) : (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
                    {PINYIN_INITIAL_GROUPS.map((grp) => (
                      <div
                        key={grp.title}
                        className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/70 dark:bg-slate-950/60 p-2 space-y-1.5"
                      >
                        <div className="text-[10px] font-bold uppercase tracking-wider text-stone-500 dark:text-slate-400">
                          {grp.title}
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {grp.codes.map((code) => {
                            const info = pinyinInitialMap.get(code);
                            const active = selectedPinyinInitial === code;
                            const cnt =
                              subHskFilter === "HSK1-2"
                                ? info?.hsk1_2_words ?? 0
                                : info?.total_words ?? 0;
                            return (
                              <button
                                key={code}
                                type="button"
                                onClick={() => {
                                  setSelectedPinyinInitial(code);
                                  setDictPage(1);
                                }}
                                className={`rounded-md border px-2.5 py-1 text-xs font-mono font-bold transition inline-flex items-center gap-1 ${
                                  active
                                    ? "bg-[#0F766E] border-[#0F766E] text-white"
                                    : "bg-white dark:bg-slate-900 border-stone-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]"
                                }`}
                              >
                                <span>{code}</span>
                                <span
                                  className={`text-[10px] font-sans font-normal ${
                                    active ? "text-teal-100" : "text-stone-400"
                                  }`}
                                >
                                  {cnt}
                                </span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* MODE 3: 20 CORE HANZI RADICALS (部首) */}
            {browseMode === "radical" && (
              <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-5 gap-2">
                {(collections?.radicals || []).map((rad) => {
                  const active = selectedRadical === rad.code;
                  const cnt =
                    subHskFilter === "HSK1-2" ? rad.hsk1_2_words : rad.total_words;
                  return (
                    <button
                      key={rad.code}
                      type="button"
                      onClick={() => {
                        setSelectedRadical(rad.code);
                        setDictPage(1);
                      }}
                      title={rad.sub_label}
                      className={`rounded-lg border p-2 text-left transition flex items-center gap-2.5 ${
                        active
                          ? "bg-teal-50 dark:bg-teal-950/60 border-[#0F766E] text-[#0F766E] dark:text-teal-200"
                          : "bg-white dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 hover:border-[#0F766E]/60"
                      }`}
                    >
                      <span
                        className={`h-9 w-9 rounded-md flex items-center justify-center font-hanzi text-xl font-bold shrink-0 ${
                          active
                            ? "bg-[#0F766E] text-white"
                            : "bg-[#FAF9F5] dark:bg-slate-900 border border-stone-200 dark:border-slate-700 text-slate-900 dark:text-white"
                        }`}
                      >
                        {rad.code}
                      </span>
                      <div className="min-w-0">
                        <div className="text-xs font-bold truncate">{rad.label_vi}</div>
                        <div className="text-[10px] text-stone-500 dark:text-slate-400 truncate">
                          {cnt.toLocaleString()} từ
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            )}

            {/* MODE 4: CLASSIC HSK LEVELS */}
            {browseMode === "hsk" && (
              <div className="flex flex-wrap items-center gap-1.5">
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
                      className={`px-2.5 py-1.5 rounded-md text-xs font-semibold border transition ${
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

            {/* Active Scope Summary Strip + Sequential Batch Pager + Collapse Toggle */}
            </>
            )}

            {practiceSet && (
              <div className="rounded-lg bg-[#FAF9F5] dark:bg-slate-950 border border-stone-200/80 dark:border-slate-800 px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-bold text-[#0F766E] dark:text-teal-400">
                    Đang học:
                  </span>
                  <span className="font-semibold text-slate-900 dark:text-white">
                    {practiceSet.level_label}
                  </span>
                  <span className="text-stone-500 dark:text-slate-400">
                    • Lượt này:{" "}
                    <strong className="text-slate-800 dark:text-slate-200">
                      {actualWordCount} từ
                    </strong>{" "}
                    / {poolSize.toLocaleString()} từ trong kho
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {sortOrder !== "random" && poolSize > batchSize && (
                    <div className="inline-flex items-center gap-1">
                      <button
                        type="button"
                        disabled={batchOffset <= 0 || loadingPractice}
                        onClick={() => setBatchOffset((o) => Math.max(0, o - batchSize))}
                        className="rounded border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 disabled:opacity-40 px-2 py-0.5 text-[11px] font-bold text-slate-700 dark:text-slate-300"
                      >
                        ← Lô trước
                      </button>
                      <span className="text-[11px] font-semibold text-stone-500 dark:text-slate-400 px-1">
                        Lô {currentBatchNumber}/{totalBatches}
                      </span>
                      <button
                        type="button"
                        disabled={batchOffset + batchSize >= poolSize || loadingPractice}
                        onClick={() => setBatchOffset((o) => o + batchSize)}
                        className="rounded border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 disabled:opacity-40 px-2 py-0.5 text-[11px] font-bold text-[#0F766E] dark:text-teal-400"
                      >
                        Lô tiếp →
                      </button>
                    </div>
                  )}

                  {poolSize === 0 && subHskFilter !== "ALL" && (
                    <button
                      type="button"
                      onClick={() => setSubHskFilter("ALL")}
                      className="font-bold text-amber-700 dark:text-amber-300 hover:underline"
                    >
                      Bỏ lọc HSK →
                    </button>
                  )}

                  <button
                    type="button"
                    onClick={() => setShowFilterPanel((v) => !v)}
                    className="inline-flex items-center gap-1 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1 text-[11px] font-bold text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                  >
                    {showFilterPanel ? (
                      <>
                        <span>Thu gọn bộ lọc</span>
                        <ChevronUp className="w-3.5 h-3.5" />
                      </>
                    ) : (
                      <>
                        <span>Đổi chủ đề / bộ lọc</span>
                        <ChevronDown className="w-3.5 h-3.5" />
                      </>
                    )}
                  </button>
                </div>
              </div>
            )}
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
                  onClick={() => setActiveTab("listening")}
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                >
                  <Headphones className="w-4 h-4" />
                  Luyện nghe {actualWordCount} từ này
                </button>

                <button
                  type="button"
                  onClick={() => setActiveTab("writing")}
                  className="inline-flex items-center gap-1.5 rounded-md border border-[#0F766E]/40 bg-teal-50 dark:bg-teal-950/50 px-4 py-2 text-xs font-bold text-[#0F766E] dark:text-teal-300 transition"
                >
                  <PenTool className="w-4 h-4" />
                  Luyện viết {actualWordCount} từ này
                </button>

                <button
                  type="button"
                  onClick={() => {
                    setActiveTab("quiz");
                    setQuizSubMode("mixed");
                    if (practiceSet) resetQuizState(practiceSet.drills);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-2 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                >
                  <ClipboardCheck className="w-4 h-4" />
                  Điền câu ({quizDrills.length} câu)
                </button>

                {retryWords.length > 0 && (
                  <button
                    type="button"
                    onClick={() => resetFlashState(retryWords)}
                    className="inline-flex items-center gap-1.5 rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-4 py-2 text-xs font-bold text-amber-800 dark:text-amber-300 transition"
                  >
                    <RotateCcw className="w-4 h-4" />
                    Ôn lại {retryWords.length} từ chưa nhớ
                  </button>
                )}

                <button
                  type="button"
                  onClick={() => void loadRandomPracticeSet(undefined, "random", 0)}
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-2 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                >
                  <Shuffle className="w-4 h-4" />
                  {poolSize <= batchSize
                    ? `Xáo trộn ${actualWordCount} từ này`
                    : `Đổi ${effectiveTargetCount} từ ngẫu nhiên`}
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
                        {currentCard.radical && (
                          <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-300 font-semibold font-hanzi">
                            Bộ: {currentCard.radical}
                          </span>
                        )}
                        {currentCard.topic && (
                          <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-slate-800 text-stone-600 dark:text-slate-300">
                            {currentCard.topic}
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
      {/* TAB 2: DEDICATED LISTENING STUDIO (NGHE CHỌN ĐÁP ÁN & CHÉP CHÍNH TẢ) */}
      {/* ==================================================================== */}
      {activeTab === "listening" && (
        <VocabListeningTab
          language={activeLanguage}
          levelLabel={practiceSet?.level_label || ""}
          drills={listeningDrills}
          loading={loadingPractice}
          onCompleteSession={(items) => handleCompleteSkillSession("listening", items)}
          onSwitchToWriting={() => setActiveTab("writing")}
          onRefreshBatch={() => void loadRandomPracticeSet(undefined, "random", 0)}
        />
      )}

      {/* ==================================================================== */}
      {/* TAB 3: DEDICATED WRITING & HANZI STROKE CANVAS STUDIO                */}
      {/* ==================================================================== */}
      {activeTab === "writing" && (
        <VocabWritingTab
          language={activeLanguage}
          levelLabel={practiceSet?.level_label || ""}
          words={flashQueue}
          loading={loadingPractice}
          onCompleteSession={(items) => handleCompleteSkillSession("writing", items)}
          onRefreshBatch={() => void loadRandomPracticeSet(undefined, "random", 0)}
        />
      )}

      {/* ==================================================================== */}
      {/* TAB 4: INTERACTIVE FILL-IN-THE-BLANK, QUIZ, TYPING & MATCHING        */}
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
                      <span>
                        {poolSize <= batchSize
                          ? `Chơi lại ${actualWordCount} từ này`
                          : `Chơi bộ ${effectiveTargetCount} từ mới`}
                      </span>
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
                  {poolSize <= batchSize
                    ? `Làm lại ${quizDrills.length} câu này`
                    : `Làm bộ ${effectiveTargetCount} câu mới`}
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

            {activeLanguage === "zh" && (catalog?.filtered_count ?? 0) > 0 && (
              <button
                type="button"
                disabled={enrollingBatch}
                onClick={() => void handleBatchEnrollCurrentScope()}
                className="inline-flex items-center gap-1 rounded-md border border-[#0F766E]/40 bg-teal-50 dark:bg-teal-950/50 hover:bg-teal-100 dark:hover:bg-teal-950 px-2.5 py-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-300 transition shrink-0"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>
                  {enrollingBatch
                    ? "Đang lưu..."
                    : `Lưu ${Math.min(20, catalog?.filtered_count ?? 20)} từ mục này`}
                </span>
              </button>
            )}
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
                  const topicTag =
                    typeof item.metadata_json?.topic === "string"
                      ? item.metadata_json.topic
                      : null;
                  const radicalTag =
                    typeof item.metadata_json?.radical === "string"
                      ? item.metadata_json.radical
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

                      <div className="pt-2 border-t border-stone-200/80 dark:border-slate-800 flex items-center justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-1 min-w-0">
                          {radicalTag && (
                            <button
                              type="button"
                              onClick={() => {
                                setBrowseMode("radical");
                                setSelectedRadical(radicalTag);
                                setDictPage(1);
                              }}
                              title="Xem các từ cùng bộ thủ này"
                              className="px-1.5 py-0.5 rounded bg-stone-100 dark:bg-slate-800 hover:bg-teal-50 dark:hover:bg-teal-950/60 text-[10px] font-hanzi font-bold text-slate-700 dark:text-slate-300"
                            >
                              Bộ {radicalTag}
                            </button>
                          )}
                          {topicTag && (
                            <button
                              type="button"
                              onClick={() => {
                                setBrowseMode("topic");
                                setSelectedPack("ALL");
                                setSelectedTopic(topicTag);
                                setDictPage(1);
                              }}
                              title="Học toàn bộ chủ đề này"
                              className="px-1.5 py-0.5 rounded bg-stone-100 dark:bg-slate-800 hover:bg-teal-50 dark:hover:bg-teal-950/60 text-[10px] font-medium text-stone-600 dark:text-slate-400 truncate max-w-[140px]"
                            >
                              {topicTag}
                            </button>
                          )}
                        </div>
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
