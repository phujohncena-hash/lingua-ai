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
  GitBranch,
  GraduationCap,
  Headphones,
  Layers,
  Lock,
  Mic,
  PenTool,
  Play,
  ShieldCheck,
  Target,
  Trophy,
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
      "Cấu trúc nhấn mạnh 是…的 & Khoảng cách 离",
      "Bổ ngữ kết quả & Diễn đạt sắp xảy ra 快要…了 / 就要…了",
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
      "Câu chữ 把, Câu bị động 被 & Trạng thái tiếp diễn 着",
      "Phân biệt 才 vs 就, 又 vs 再, So sánh 比 & Bổ ngữ 得",
      "Bổ ngữ kết quả, xu hướng kép & thời lượng",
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
      "Bổ ngữ khả năng (看得懂/来不及/买不起) & Từ dễ nhầm",
      "Xếp đoạn ABC, Câu hỏi tu từ & Mô tả tranh 4W HSKK",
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
      "Thành ngữ 4 chữ (成语) & Văn viết báo chí 书面语",
      "Đọc hiểu suy luận & Viết đoạn văn 80 chữ",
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
      "Đọc nhanh văn bản dài & Tóm tắt 1000 → 400 chữ (缩写)",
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
  "HSK3-L7-L9": { level: "HSK3-L7", label: "HSK 7–9" },
};

interface ZhStageTab {
  id: string;
  label: string;
  subLabel: string;
  levelCode: string;
  courseOrders?: number[];
  overrideBadge?: string;
  overrideTitle?: string;
  overrideSubtitle?: string;
  practiceLevel?: string;
  practiceLabel?: string;
}

const ZH_STAGE_TABS: ZhStageTab[] = [
  {
    id: "PINYIN",
    label: "Pinyin",
    subLabel: "Nhập môn",
    levelCode: "PINYIN",
    overrideBadge: "Pinyin",
    practiceLevel: "HSK2-1",
    practiceLabel: "HSK 1",
  },
  {
    id: "HSK1",
    label: "HSK 1",
    subLabel: "Chặng 2–3",
    levelCode: "HSK3-L1",
    courseOrders: [1, 2],
    overrideBadge: "HSK 1",
    overrideTitle: "HSK 1 — Giao tiếp & Ngữ pháp Cốt lõi (HSK 3.0 Cấp 1 • Phần 1)",
    overrideSubtitle: "150–300 từ vựng cơ bản • Chào hỏi, Gia đình, Số đếm, Mua sắm & Trợ từ thời thái",
    practiceLevel: "HSK2-1",
    practiceLabel: "HSK 1",
  },
  {
    id: "HSK2",
    label: "HSK 2",
    subLabel: "Chặng 4",
    levelCode: "HSK3-L1",
    courseOrders: [3],
    overrideBadge: "HSK 2",
    overrideTitle: "HSK 2 — Đời sống, Du lịch & Tốt nghiệp Sơ cấp 1 (HSK 3.0 Cấp 1 • Phần 2)",
    overrideSubtitle: "300–500 từ vựng • Cấu trúc nhấn mạnh 是…的, Khoảng cách 离, 快要…了 & Tổng ôn HSK 1–2",
    practiceLevel: "HSK2-2",
    practiceLabel: "HSK 2",
  },
  {
    id: "HSK3",
    label: "HSK 3",
    subLabel: "Chặng 5–6",
    levelCode: "HSK3-L2",
    overrideBadge: "HSK 3",
    overrideTitle: "HSK 3 — Ngữ pháp Xương sống & Hệ thống Bổ ngữ (Quy chiếu HSK 3.0 Cấp 2)",
    practiceLevel: "HSK2-3",
    practiceLabel: "HSK 3",
  },
  {
    id: "HSK4",
    label: "HSK 4",
    subLabel: "Chặng 7–8",
    levelCode: "HSK3-L3",
    overrideBadge: "HSK 4",
    overrideTitle: "HSK 4 & HSKK Sơ cấp — Liên từ Logic, Từ dễ nhầm & Dịch thuật (Quy chiếu HSK 3.0 Cấp 3)",
    practiceLevel: "HSK2-4",
    practiceLabel: "HSK 4",
  },
  {
    id: "HSK5-6",
    label: "HSK 5–6",
    subLabel: "Chặng 9–10",
    levelCode: "HSK3-L4-L6",
    overrideBadge: "HSK 5–6",
    overrideTitle: "HSK 5–6 & HSKK Trung cấp — Văn viết, Thành ngữ & Phá bẫy 病句 (HSK 3.0 Cấp 4–6)",
    practiceLevel: "HSK2-5",
    practiceLabel: "HSK 5–6",
  },
  {
    id: "HSK7-9",
    label: "HSK 7–9",
    subLabel: "Chặng 11–12",
    levelCode: "HSK3-L7-L9",
    overrideBadge: "HSK 7–9",
    overrideTitle: "HSK 7–9 Cao cấp — Học thuật, Văn ngôn hiện đại & Thương mại BCT",
    practiceLevel: "HSK3-L7",
    practiceLabel: "HSK 7–9",
  },
];

const ZH_FRIENDLY_LEVEL_BADGE: Record<string, string> = {
  PINYIN: "Pinyin",
  "HSK3-L1": "HSK 1 & HSK 2",
  "HSK3-L2": "HSK 3",
  "HSK3-L3": "HSK 4",
  "HSK3-L4-L6": "HSK 5–6",
  "HSK3-L7-L9": "HSK 7–9",
};

const ZH_UNIT_HSK_TAG: Record<number, string> = {
  1: "Pinyin",
  2: "HSK 1",
  3: "HSK 1",
  4: "HSK 2",
  5: "HSK 3",
  6: "HSK 3",
  7: "HSK 4",
  8: "HSK 4",
  9: "HSK 5–6",
  10: "HSK 5–6",
  11: "HSK 7–9",
  12: "HSK 7–9",
};

const LESSON_TYPE_LABEL: Record<string, { label: string; icon: React.ComponentType<{ className?: string }> }> = {
  speaking: { label: "Phát âm & Nói", icon: Mic },
  vocabulary: { label: "Từ vựng & Hội thoại", icon: Layers },
  grammar: { label: "Ngữ pháp", icon: BookOpen },
  reading: { label: "Đọc hiểu", icon: BookOpen },
  writing: { label: "Viết & Dịch", icon: PenTool },
  listening: { label: "Luyện nghe", icon: Headphones },
  unit_assessment: { label: "Kiểm tra Chặng", icon: Trophy },
};

const HSK30_BAND1_5_GRADUATION_PACKS = [
  {
    band: "B1",
    label: "HSK 3.0 Cấp 1",
    words: "500 từ • 300 chữ Hán",
    unitsHint: "Sau Chặng 1–4",
    examCode: "HSK30_GRAD_BAND1_2026",
    focus: "SVO, 二/两, 正在/了/过, 是…的, 离",
  },
  {
    band: "B2",
    label: "HSK 3.0 Cấp 2",
    words: "1.272 từ • 600 chữ Hán",
    unitsHint: "Sau Chặng 5–6",
    examCode: "HSK30_GRAD_BAND2_2026",
    focus: "比/得/着/把/被, Bổ ngữ & 越来越",
  },
  {
    band: "B3",
    label: "HSK 3.0 Cấp 3",
    words: "2.245 từ • 900 chữ Hán",
    unitsHint: "Sau Chặng 7–8",
    examCode: "HSK30_GRAD_BAND3_2026",
    focus: "Liên từ logic, Bổ ngữ khả năng & ABC",
  },
  {
    band: "B4",
    label: "HSK 3.0 Cấp 4",
    words: "3.245 từ • 1.200 chữ Hán",
    unitsHint: "Sau Chặng 9",
    examCode: "HSK30_GRAD_BAND4_2026",
    focus: "Cận nghĩa, Văn viết 书面语 & Đọc suy luận",
  },
  {
    band: "B5",
    label: "HSK 3.0 Cấp 5",
    words: "4.316 từ • 1.500 chữ Hán",
    unitsHint: "Sau Chặng 10",
    examCode: "HSK30_GRAD_BAND5_2026",
    focus: "Thành ngữ 4 chữ, 病句 & Tóm tắt 缩写",
  },
];

const GITHUB_CURRICULUM_SOURCES = [
  {
    name: "HSK 3.0 Graded Sentences & Audio Scripts",
    repo: "no7z/hsk-sentences-audio",
    note: "Kho câu mẫu & audio chuẩn tốc độ thường/chậm gắn nhãn đúng mã ngữ pháp HSK 3.0 (GF0025-2021) từ Cấp 1–5.",
  },
  {
    name: "HSK 3.0 Official 9-Band, Grammar & Syllabus",
    repo: "krmanik/HSK-3.0 & moss-archive/HSK-3.0-explorer",
    note: "Hệ thống HSK 3.0 chuẩn chính thức: bảng từ vựng, chữ Hán, danh mục điểm ngữ pháp và chủ đề từng cấp.",
  },
  {
    name: "HSK 3.0 Corpus & Difficulty Parser",
    repo: "harukicoder/hsk30 & hhhpraise/hsk-quiz",
    note: "Ngữ liệu phân cấp theo chuẩn HSK 3.0 (GF0025-2021) và bộ câu hỏi luyện trắc nghiệm theo cấp độ.",
  },
  {
    name: "Complete HSK Vocabulary & MakeMeAHanzi",
    repo: "drkameleon/complete-hsk-vocabulary & skishore/makemeahanzi",
    note: "Kho 12.200+ từ đối chiếu HSK 2.0/3.0 cùng dữ liệu bộ thủ và thứ tự nét chữ Hán.",
  },
];

export default function LearningRoadmapPage() {
  const { activeLanguage, isLoadingAuth } = useApp();
  const [roadmap, setRoadmap] = useState<RoadmapData | null>(null);
  const [selectedStage, setSelectedStage] = useState<string>("ALL");
  const [selectedUnitFilter, setSelectedUnitFilter] = useState<number | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const [showPlanner, setShowPlanner] = useState<boolean>(false);
  const [showSources, setShowSources] = useState<boolean>(false);
  const [expandedUnitGrammar, setExpandedUnitGrammar] = useState<
    Record<string, boolean>
  >({});
  const [targetGoalId, setTargetGoalId] = useState<string>("HSK2-4");
  const [dailyMinutes, setDailyMinutes] = useState<number>(45);
  const [unlockingCode, setUnlockingCode] = useState<string | null>(null);
  const [modeToast, setModeToast] = useState<string | null>(null);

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
    setSelectedUnitFilter(null);
    void loadRoadmapData();
  }, [loadRoadmapData]);

  const handleUnlockLevel = async (levelCode: string) => {
    setUnlockingCode(levelCode);
    setModeToast(null);
    try {
      const res = await apiClient.unlockRoadmapLevel({
        language_code: activeLanguage,
        level_code: levelCode,
      });
      setModeToast(res.message_vi);
      await loadRoadmapData();
    } finally {
      setUnlockingCode(null);
    }
  };

  const handleLockSequential = async () => {
    setUnlockingCode("LOCK");
    setModeToast(null);
    try {
      const res = await apiClient.lockSequentialRoadmap({
        language_code: activeLanguage,
      });
      setModeToast(res.message_vi);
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
        <div className="h-36 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        <div className="h-96 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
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

  const plan = roadmap.today_plan;
  const primaryLessonId = plan?.primary_lesson?.lesson_id;

  const totalLessons = roadmap.levels.reduce(
    (acc, lv) => acc + lv.courses.reduce((cAcc, c) => cAcc + c.lessons.length, 0),
    0
  );
  const completedLessons = roadmap.levels.reduce(
    (acc, lv) =>
      acc +
      lv.courses.reduce(
        (cAcc, c) => cAcc + c.lessons.filter((l) => l.status === "completed").length,
        0
      ),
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
  const totalCheckpoints = roadmap.levels.reduce(
    (acc, lv) =>
      acc +
      lv.courses.reduce(
        (cAcc, c) => cAcc + c.lessons.filter((l) => l.is_gatekeeper).length,
        0
      ),
    0
  );
  const passedCheckpoints = roadmap.levels.reduce(
    (acc, lv) =>
      acc +
      lv.courses.reduce(
        (cAcc, c) =>
          cAcc +
          c.lessons.filter((l) => l.is_gatekeeper && l.status === "completed").length,
        0
      ),
    0
  );

  // Build global unit number map & ordered flat list of all Chặng across ALL levels
  const globalUnitNoByCourseId: Record<string, number> = {};
  const allFlatUnits: Array<{
    unitNo: number;
    courseId: string;
    title: string;
    hskTag: string;
    completed: number;
    total: number;
    levelCode: string;
  }> = [];
  let unitCounter = 0;
  roadmap.levels.forEach((lv) => {
    lv.courses.forEach((c) => {
      unitCounter += 1;
      globalUnitNoByCourseId[c.id] = unitCounter;
      allFlatUnits.push({
        unitNo: unitCounter,
        courseId: c.id,
        title: c.title.replace(/^Chặng\s+\d+(\s*\([^)]*\))?:\s*/i, ""),
        hskTag:
          roadmap.language_code === "zh"
            ? ZH_UNIT_HSK_TAG[unitCounter] || lv.code
            : lv.code,
        completed: c.completed_lessons,
        total: c.total_lessons,
        levelCode: lv.code,
      });
    });
  });

  const activeZhTab =
    roadmap.language_code === "zh"
      ? ZH_STAGE_TABS.find((t) => t.id === selectedStage) || null
      : null;

  const stageFilteredLevels =
    selectedStage === "ALL"
      ? roadmap.levels
      : activeZhTab
      ? roadmap.levels
          .filter((lv) => lv.code === activeZhTab.levelCode)
          .map((lv) => ({
            ...lv,
            courses: activeZhTab.courseOrders
              ? lv.courses.filter((c) =>
                  activeZhTab.courseOrders!.includes(c.order_index)
                )
              : lv.courses,
          }))
      : roadmap.levels.filter((lv) => lv.code === selectedStage);

  const stageFilteredCourseIds = new Set(
    stageFilteredLevels.flatMap((lv) => lv.courses.map((c) => c.id))
  );
  const stageFilteredUnits = allFlatUnits.filter((u) =>
    stageFilteredCourseIds.has(u.courseId)
  );

  const visibleLevels =
    selectedUnitFilter !== null
      ? stageFilteredLevels
          .map((lv) => ({
            ...lv,
            courses: lv.courses.filter(
              (c) => globalUnitNoByCourseId[c.id] === selectedUnitFilter
            ),
          }))
          .filter((lv) => lv.courses.length > 0)
      : stageFilteredLevels;

  const overallPct =
    totalLessons > 0 ? Math.round((completedLessons / totalLessons) * 100) : 0;

  const renderLessonStatusPill = (lesson: RoadmapLessonNode, isTodayTarget: boolean) => {
    if (isTodayTarget) {
      return (
        <span
          className={cn(
            "inline-flex items-center gap-1 rounded px-2 py-0.5 text-[10px] font-bold text-white",
            lesson.is_gatekeeper ? "bg-amber-600" : "bg-[#0F766E]"
          )}
        >
          <Play className="h-2.5 w-2.5 fill-current" />
          Hôm nay
        </span>
      );
    }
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
            Sẵn sàng
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 rounded bg-stone-100 dark:bg-slate-800 px-2 py-0.5 text-[10px] font-semibold text-stone-500 dark:text-slate-400">
            <Lock className="h-3 w-3" />
            Chờ mở
          </span>
        );
    }
  };

  return (
    <div className="space-y-5 pb-12">
      {/* HERO: Today's Guided Spotlight + Overall Progress & Cadence Controls */}
      <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
        <div className="h-1.5 w-full bg-[#0F766E]" />
        <div className="p-5 space-y-4">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2 text-xs font-bold text-[#0F766E] dark:text-teal-400">
                <span className="rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5">
                  Chu kỳ: Chuyên đề chuẩn HSK → 1 Kiểm tra Chặng
                </span>
                <span className="text-stone-500 dark:text-slate-400 font-semibold">
                  {completedLessons}/{totalLessons} bài ({overallPct}%) •{" "}
                  {passedCheckpoints}/{totalCheckpoints} bài kiểm tra chặng
                </span>
              </div>
              <h1 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
                {roadmap.language_code === "zh"
                  ? `Lộ trình Tiếng Trung Chuẩn HSK (${unitCounter} Chặng • ${totalLessons} Bài)`
                  : `Lộ trình Tiếng Anh CEFR A1 → C2 (${totalLessons} Bài)`}
              </h1>
              <p className="text-xs sm:text-sm text-stone-500 dark:text-slate-400 max-w-3xl">
                {roadmap.language_code === "zh"
                  ? "Thiết kế chi tiết theo Giáo trình Chuẩn HSK (Standard Course 1–6) & HSK 3.0 Official Syllabus: hoàn thành các bài chuyên đề của từng chặng sẽ mở 1 Bài Kiểm Tra Tổng Hợp Chặng (>= 80% để nhận huy hiệu & sang chặng mới)."
                  : "Học từng bước theo lộ trình tuần tự kèm bài kiểm tra tổng hợp cuối mỗi chặng để giữ động lực rõ ràng."}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 shrink-0">
              {lockedLessons > 0 ? (
                <button
                  type="button"
                  disabled={unlockingCode !== null}
                  onClick={() => void handleUnlockLevel("ALL")}
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-300 dark:border-slate-700 bg-stone-50 dark:bg-slate-800 hover:border-[#0F766E] px-3 py-2 text-xs font-semibold text-slate-700 dark:text-slate-200 transition"
                >
                  <Unlock className="h-3.5 w-3.5 text-amber-600" />
                  <span>
                    {unlockingCode === "ALL" ? "Đang mở..." : "Mở khóa học tự do"}
                  </span>
                </button>
              ) : (
                <button
                  type="button"
                  disabled={unlockingCode !== null}
                  onClick={() => void handleLockSequential()}
                  className="inline-flex items-center gap-1.5 rounded-md border border-amber-400/50 bg-amber-50 dark:bg-amber-950/30 hover:bg-amber-100 px-3 py-2 text-xs font-semibold text-amber-800 dark:text-amber-300 transition"
                >
                  <Lock className="h-3.5 w-3.5" />
                  <span>
                    {unlockingCode === "LOCK"
                      ? "Đang bật..."
                      : "Bật khóa tuần tự theo kiểm tra"}
                  </span>
                </button>
              )}

              {plan?.primary_lesson && (
                <Link
                  href={`/lesson?id=${plan.primary_lesson.lesson_id}`}
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                >
                  <Play className="h-3.5 w-3.5 fill-current" />
                  <span>
                    {plan.primary_lesson.is_gatekeeper
                      ? `Thi ${plan.primary_lesson.short_label}`
                      : `Học tiếp: ${plan.primary_lesson.short_label}`}
                  </span>
                </Link>
              )}
            </div>
          </div>

          {/* Today's Lesson + Next Checkpoint Live Strip (shown on default ALL view so stage tabs focus cleanly on selected HSK level) */}
          {plan?.primary_lesson &&
            selectedStage === "ALL" &&
            selectedUnitFilter === null && (
            <div className="rounded-xl border border-teal-600/25 bg-[#FAF9F5] dark:bg-slate-950/70 p-3.5 sm:p-4 flex flex-col md:flex-row md:items-center md:justify-between gap-3">
              <div className="flex items-start gap-3 min-w-0">
                <div
                  className={cn(
                    "flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-white",
                    plan.primary_lesson.is_gatekeeper ? "bg-amber-600" : "bg-[#0F766E]"
                  )}
                >
                  {plan.primary_lesson.is_gatekeeper ? (
                    <Trophy className="h-4 w-4" />
                  ) : (
                    <Play className="h-4 w-4 fill-current" />
                  )}
                </div>
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2 text-[11px] font-bold">
                    <span className="text-[#0F766E] dark:text-teal-400 uppercase tracking-wider">
                      Bài học hôm nay • Chặng {plan.current_unit_number}/{plan.total_units}
                    </span>
                    {plan.next_checkpoint && (
                      <span className="rounded bg-amber-100 dark:bg-amber-950/50 border border-amber-400/40 px-1.5 py-0.5 text-amber-800 dark:text-amber-300">
                        {plan.next_checkpoint.is_ready
                          ? `Đến mốc Kiểm tra Chặng ${plan.next_checkpoint.checkpoint_number}!`
                          : `Còn ${plan.next_checkpoint.lessons_remaining} bài nữa → Kiểm tra Chặng ${plan.next_checkpoint.checkpoint_number}`}
                      </span>
                    )}
                  </div>
                  <div className="text-sm font-bold text-slate-900 dark:text-white mt-0.5 truncate">
                    {plan.primary_lesson.title}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <span className="text-xs font-semibold text-stone-500 dark:text-slate-400">
                  {plan.primary_lesson.estimated_minutes}p • +{plan.primary_lesson.xp_reward} XP
                </span>
                <Link
                  href={`/lesson?id=${plan.primary_lesson.lesson_id}`}
                  className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3.5 py-1.5 text-xs font-bold text-white transition"
                >
                  <span>Vào học ngay</span>
                </Link>
              </div>
            </div>
          )}

          {/* Stage Filter Tabs (Crystal-clear Pinyin, HSK 1, HSK 2, HSK 3, HSK 4, HSK 5-6, HSK 7-9!) */}
          <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-stone-200/80 dark:border-slate-800">
            <button
              type="button"
              onClick={() => {
                setSelectedStage("ALL");
                setSelectedUnitFilter(null);
              }}
              className={cn(
                "px-3 py-1.5 rounded-md text-xs font-semibold border transition",
                selectedStage === "ALL" && selectedUnitFilter === null
                  ? "bg-[#0F766E] text-white border-[#0F766E]"
                  : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
              )}
            >
              Tất cả ({unitCounter} Chặng)
            </button>
            {roadmap.language_code === "zh"
              ? ZH_STAGE_TABS.map((tab) => {
                  const matchedLevel = roadmap.levels.find(
                    (lv) => lv.code === tab.levelCode
                  );
                  const tabCourses = matchedLevel
                    ? tab.courseOrders
                      ? matchedLevel.courses.filter((c) =>
                          tab.courseOrders!.includes(c.order_index)
                        )
                      : matchedLevel.courses
                    : [];
                  const tabTotal = tabCourses.reduce((a, c) => a + c.total_lessons, 0);
                  const tabDone = tabCourses.reduce(
                    (a, c) => a + c.completed_lessons,
                    0
                  );
                  const tabPct =
                    tabTotal > 0 ? Math.round((tabDone / tabTotal) * 100) : 0;

                  return (
                    <button
                      key={tab.id}
                      type="button"
                      onClick={() => {
                        setSelectedStage(tab.id);
                        setSelectedUnitFilter(null);
                      }}
                      className={cn(
                        "px-3 py-1.5 rounded-md text-xs font-semibold border transition inline-flex items-center gap-1.5",
                        selectedStage === tab.id
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
                      )}
                    >
                      <span>{tab.label}</span>
                      {tabPct > 0 && (
                        <span
                          className={cn(
                            "text-[10px] font-bold px-1 rounded",
                            selectedStage === tab.id
                              ? "bg-white/20 text-white"
                              : "bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300"
                          )}
                        >
                          {tabPct}%
                        </span>
                      )}
                    </button>
                  );
                })
              : roadmap.levels.map((lv) => (
                  <button
                    key={lv.code}
                    type="button"
                    onClick={() => {
                      setSelectedStage(lv.code);
                      setSelectedUnitFilter(null);
                    }}
                    className={cn(
                      "px-3 py-1.5 rounded-md text-xs font-semibold border transition inline-flex items-center gap-1.5",
                      selectedStage === lv.code
                        ? "bg-[#0F766E] text-white border-[#0F766E]"
                        : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
                    )}
                  >
                    <span>{lv.code}</span>
                    {lv.completion_percent > 0 && (
                      <span
                        className={cn(
                          "text-[10px] font-bold px-1 rounded",
                          selectedStage === lv.code
                            ? "bg-white/20 text-white"
                            : "bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300"
                        )}
                      >
                        {Math.round(lv.completion_percent)}%
                      </span>
                    )}
                  </button>
                ))}
          </div>

          {/* Quick Jump Bar for Units inside the Selected Stage (or ALL 12 Units when ALL is selected) */}
          {stageFilteredUnits.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5 pt-2 border-t border-stone-200/70 dark:border-slate-800/70">
              <span className="text-[11px] font-bold text-stone-500 dark:text-slate-400 mr-1">
                {activeZhTab
                  ? `Chặng thuộc ${activeZhTab.label}:`
                  : selectedStage !== "ALL"
                  ? `Chặng thuộc ${selectedStage}:`
                  : "Chọn nhanh Chặng:"}
              </span>
              {stageFilteredUnits.length > 1 && selectedUnitFilter !== null && (
                <button
                  type="button"
                  onClick={() => setSelectedUnitFilter(null)}
                  className="inline-flex items-center gap-1 rounded-md border border-stone-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2 py-1 text-[11px] font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition"
                >
                  Tất cả ({stageFilteredUnits.length} Chặng)
                </button>
              )}
              {stageFilteredUnits.map((u) => {
                const isUnitSelected = selectedUnitFilter === u.unitNo;
                const isUnitDone = u.total > 0 && u.completed === u.total;
                return (
                  <button
                    key={u.courseId}
                    type="button"
                    title={`Chặng ${u.unitNo} (${u.hskTag}): ${u.title}`}
                    onClick={() => {
                      if (isUnitSelected) {
                        setSelectedUnitFilter(null);
                      } else {
                        setSelectedUnitFilter(u.unitNo);
                      }
                    }}
                    className={cn(
                      "inline-flex items-center gap-1 rounded-md border px-2 py-1 text-[11px] font-bold transition",
                      isUnitSelected
                        ? "bg-[#0F766E] text-white border-[#0F766E]"
                        : isUnitDone
                        ? "bg-emerald-50 dark:bg-emerald-950/35 border-emerald-500/40 text-emerald-800 dark:text-emerald-300 hover:border-[#0F766E]"
                        : "bg-[#FAF9F5] dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]"
                    )}
                  >
                    {isUnitDone && (
                      <CheckCircle2 className="h-3 w-3 shrink-0" />
                    )}
                    <span>
                      Chặng {u.unitNo}
                      {selectedStage === "ALL" && roadmap.language_code === "zh"
                        ? ` • ${u.hskTag}`
                        : ""}
                    </span>
                    <span className="opacity-70 font-normal">({u.completed}/{u.total})</span>
                  </button>
                );
              })}
            </div>
          )}

          {modeToast && (
            <div className="rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 px-3.5 py-2.5 text-xs font-semibold text-emerald-800 dark:text-emerald-200 flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
              <span>{modeToast}</span>
            </div>
          )}
        </div>
      </section>

      {/* VISUAL MILESTONE ROADMAP BY STAGE & UNIT (CHẶNG) — Immediately below filter tabs! */}
      <div className="space-y-6">
        {visibleLevels.map((level) => {
          const basePrac = LEVEL_TO_PRACTICE[level.code];
          const prac =
            activeZhTab?.practiceLevel && activeZhTab?.practiceLabel
              ? { level: activeZhTab.practiceLevel, label: activeZhTab.practiceLabel }
              : basePrac;
          const displayBadge =
            roadmap.language_code === "zh"
              ? activeZhTab?.overrideBadge ||
                ZH_FRIENDLY_LEVEL_BADGE[level.code] ||
                level.code
              : level.code;
          const displayTitle =
            roadmap.language_code === "zh" && activeZhTab?.overrideTitle
              ? activeZhTab.overrideTitle
              : roadmap.language_code === "zh" && level.code === "HSK3-L1"
              ? "HSK 1 & HSK 2 — Giao tiếp, Đời sống & Ngữ pháp Sơ cấp (HSK 3.0 Cấp 1)"
              : roadmap.language_code === "zh" && level.code === "HSK3-L2"
              ? "HSK 3 — Ngữ pháp Xương sống & Hệ thống Bổ ngữ (HSK 3.0 Cấp 2)"
              : roadmap.language_code === "zh" && level.code === "HSK3-L3"
              ? "HSK 4 & HSKK Sơ cấp — Liên từ Logic, Từ dễ nhầm & Dịch thuật (HSK 3.0 Cấp 3)"
              : roadmap.language_code === "zh" && level.code === "HSK3-L4-L6"
              ? "HSK 5–6 & HSKK Trung cấp — Văn viết, Thành ngữ & 病句 (HSK 3.0 Cấp 4–6)"
              : roadmap.language_code === "zh" && level.code === "HSK3-L7-L9"
              ? "HSK 7–9 Cao cấp — Học thuật, Văn ngôn & Thương mại BCT"
              : level.title;
          const displaySubtitle =
            roadmap.language_code === "zh" && activeZhTab?.overrideSubtitle
              ? activeZhTab.overrideSubtitle
              : `${level.subtitle}${level.hsk2_equivalent ? ` • ${level.hsk2_equivalent}` : ""}`;
          const visibleTotal = level.courses.reduce((a, c) => a + c.total_lessons, 0);
          const visibleDone = level.courses.reduce((a, c) => a + c.completed_lessons, 0);
          const visiblePct =
            visibleTotal > 0 ? Math.round((visibleDone / visibleTotal) * 100) : 0;

          return (
            <section
              key={level.id}
              className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 space-y-5 shadow-none"
            >
              {/* Stage Header */}
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-stone-200/80 dark:border-slate-800 pb-4">
                <div className="flex items-start gap-3">
                  <span className="rounded-md bg-[#0F766E] px-2.5 py-1 text-xs font-bold text-white shrink-0">
                    {displayBadge}
                  </span>
                  <div>
                    <h2 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                      {displayTitle}
                    </h2>
                    <p className="text-xs text-stone-500 dark:text-slate-400 mt-0.5">
                      {displaySubtitle}
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <div className="flex items-center gap-2 text-xs font-semibold text-stone-600 dark:text-slate-300 mr-1">
                    <div className="w-20 h-1.5 rounded bg-stone-200 dark:bg-slate-800 overflow-hidden">
                      <div
                        className="h-full bg-[#0F766E]"
                        style={{ width: `${visiblePct}%` }}
                      />
                    </div>
                    <span>{visiblePct}%</span>
                  </div>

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
                      {unlockingCode === level.code ? "Đang mở..." : "Mở khóa giai đoạn"}
                    </button>
                  )}
                </div>
              </div>

              {/* Units (Chặng) inside this Stage */}
              {level.courses.length === 0 ? (
                <div className="text-xs text-stone-500 dark:text-slate-400 flex items-center gap-2">
                  <GraduationCap className="w-4 h-4 text-[#0F766E]" />
                  <span>Đang cập nhật bài học cho chặng này.</span>
                </div>
              ) : (
                <div className="space-y-5">
                  {level.courses.map((course) => {
                    const unitNo = globalUnitNoByCourseId[course.id] || course.order_index;
                    const unitPct =
                      course.total_lessons > 0
                        ? Math.round((course.completed_lessons / course.total_lessons) * 100)
                        : 0;
                    const regularCount = course.lessons.filter((l) => !l.is_gatekeeper).length;
                    const regularCompleted = course.lessons.filter(
                      (l) => !l.is_gatekeeper && l.status === "completed"
                    ).length;
                    const unitFinished =
                      course.total_lessons > 0 &&
                      course.completed_lessons === course.total_lessons;

                    return (
                      <div
                        key={course.id}
                        className="rounded-xl border border-stone-200/90 dark:border-slate-800 bg-[#FAF9F5]/65 dark:bg-slate-950/50 p-4 space-y-4"
                      >
                        {/* Unit Header */}
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="space-y-0.5">
                            <div className="flex flex-wrap items-center gap-2">
                              <span
                                className={cn(
                                  "rounded px-2 py-0.5 text-[11px] font-bold",
                                  unitFinished
                                    ? "bg-emerald-600 text-white"
                                    : "bg-slate-900 dark:bg-slate-700 text-white"
                                )}
                              >
                                Chặng {unitNo}
                                {roadmap.language_code === "zh" && ZH_UNIT_HSK_TAG[unitNo]
                                  ? ` • ${ZH_UNIT_HSK_TAG[unitNo]}`
                                  : ""}
                              </span>
                              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                                {course.title.replace(/^Chặng\s+\d+(\s*\([^)]*\))?:\s*/i, "")}
                              </h3>
                            </div>
                            <p className="text-xs text-stone-500 dark:text-slate-400">
                              {course.description}
                            </p>
                          </div>

                          <div className="flex flex-wrap items-center gap-2.5 shrink-0">
                            <Link
                              href={`/?unit=${unitNo}`}
                              className="inline-flex items-center gap-1 rounded-md border border-teal-600/35 bg-teal-50/80 dark:bg-teal-950/40 px-2.5 py-1 text-[11px] font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 transition"
                            >
                              <BookOpen className="h-3 w-3" />
                              <span>Ôn Ngữ pháp Chặng {unitNo}</span>
                            </Link>
                            <span className="text-[11px] font-semibold text-stone-600 dark:text-slate-400">
                              {course.completed_lessons}/{course.total_lessons} bước ({unitPct}%)
                            </span>
                            <div className="w-20 h-1.5 rounded bg-stone-200 dark:bg-slate-800 overflow-hidden">
                              <div
                                className={cn(
                                  "h-full transition-all",
                                  unitFinished ? "bg-emerald-600" : "bg-[#0F766E]"
                                )}
                                style={{ width: `${unitPct}%` }}
                              />
                            </div>
                          </div>
                        </div>

                        {/* Core Grammar Structures Matrix Strip for this Unit */}
                        {course.grammar_formulas && course.grammar_formulas.length > 0 && (
                          <div className="rounded-lg border border-teal-600/20 bg-white dark:bg-slate-900/90 px-3.5 py-2.5 space-y-2.5">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <div className="flex flex-wrap items-center gap-1.5 min-w-0">
                                <span className="inline-flex items-center gap-1 rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5 text-[10px] font-bold text-[#0F766E] dark:text-teal-300 shrink-0">
                                  <BookOpen className="h-3 w-3" />
                                  {course.grammar_formulas.length} Cấu trúc Ngữ pháp Chặng {unitNo}
                                </span>
                                {!expandedUnitGrammar[course.id] && (
                                  <div className="flex flex-wrap items-center gap-1">
                                    {course.grammar_formulas.map((gf, gIdx) => (
                                      <span
                                        key={gIdx}
                                        className="rounded border border-stone-200 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-950 px-2 py-0.5 text-[10px] font-medium text-stone-700 dark:text-slate-300 font-hanzi max-w-[240px] truncate"
                                        title={gf.title}
                                      >
                                        {gf.title.replace(/^\d+\.\s*/, "")}
                                      </span>
                                    ))}
                                  </div>
                                )}
                              </div>
                              <button
                                type="button"
                                onClick={() =>
                                  setExpandedUnitGrammar((prev) => ({
                                    ...prev,
                                    [course.id]: !prev[course.id],
                                  }))
                                }
                                className="inline-flex items-center gap-1 text-[11px] font-bold text-[#0F766E] dark:text-teal-400 hover:underline shrink-0"
                              >
                                <span>
                                  {expandedUnitGrammar[course.id]
                                    ? "Thu gọn công thức"
                                    : "Xem chi tiết công thức"}
                                </span>
                                {expandedUnitGrammar[course.id] ? (
                                  <ChevronUp className="h-3.5 w-3.5" />
                                ) : (
                                  <ChevronDown className="h-3.5 w-3.5" />
                                )}
                              </button>
                            </div>

                            {expandedUnitGrammar[course.id] && (
                              <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 pt-1 border-t border-stone-200/80 dark:border-slate-800">
                                {course.grammar_formulas.map((gf, gIdx) => (
                                  <div
                                    key={gIdx}
                                    className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/70 p-2.5 space-y-1"
                                  >
                                    <div className="text-xs font-bold text-slate-900 dark:text-white leading-snug">
                                      {gf.title}
                                    </div>
                                    <div className="rounded border border-teal-600/25 bg-teal-50/80 dark:bg-teal-950/40 px-2 py-1 text-xs font-bold font-hanzi text-[#0F766E] dark:text-teal-300">
                                      {gf.formula}
                                    </div>
                                    {gf.right_example && (
                                      <div className="text-xs font-semibold font-hanzi text-slate-800 dark:text-slate-200">
                                        {gf.right_example}
                                      </div>
                                    )}
                                    {gf.right_meaning_vi && (
                                      <div className="text-[11px] text-stone-500 dark:text-slate-400">
                                        → {gf.right_meaning_vi}
                                      </div>
                                    )}
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        )}

                        {/* Connected 4-Step Track: 3 Lessons -> 1 Milestone Checkpoint */}
                        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 relative">
                          {course.lessons.map((lesson, idx) => {
                            const isLocked = lesson.status === "locked";
                            const isCompleted = lesson.status === "completed";
                            const isToday = lesson.id === primaryLessonId;
                            const isCheckpoint = lesson.is_gatekeeper;
                            const typeInfo =
                              LESSON_TYPE_LABEL[lesson.lesson_type] ||
                              LESSON_TYPE_LABEL.grammar;
                            const TypeIcon = typeInfo.icon;
                            const remainingBeforeThisCheckpoint = Math.max(
                              0,
                              regularCount - regularCompleted
                            );

                            return (
                              <div
                                key={lesson.id}
                                className={cn(
                                  "flex flex-col justify-between rounded-xl border p-4 transition relative",
                                  isCheckpoint
                                    ? isCompleted
                                      ? "border-emerald-500/50 bg-emerald-50/70 dark:bg-emerald-950/25"
                                      : isToday || !isLocked
                                      ? "border-amber-500 bg-amber-50/80 dark:bg-amber-950/30 ring-1 ring-amber-500/30"
                                      : "border-amber-400/50 border-dashed bg-amber-50/35 dark:bg-amber-950/15"
                                    : isToday
                                    ? "border-[#0F766E] bg-white dark:bg-slate-900 ring-2 ring-[#0F766E]/25"
                                    : isCompleted
                                    ? "border-emerald-500/35 bg-white dark:bg-slate-900"
                                    : isLocked
                                    ? "border-stone-200/80 dark:border-slate-800/70 bg-stone-50/80 dark:bg-slate-900/40"
                                    : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-[#0F766E]"
                                )}
                              >
                                <div className="space-y-2.5">
                                  {/* Top Row: Step Number/Trophy + Status Pill */}
                                  <div className="flex items-center justify-between gap-2">
                                    <div className="flex items-center gap-2">
                                      <span
                                        className={cn(
                                          "flex h-6 w-6 items-center justify-center rounded-md text-xs font-bold shrink-0",
                                          isCompleted
                                            ? "bg-emerald-600 text-white"
                                            : isCheckpoint
                                            ? isLocked
                                              ? "bg-amber-200/80 dark:bg-amber-950 text-amber-800 dark:text-amber-300"
                                              : "bg-amber-600 text-white"
                                            : isToday
                                            ? "bg-[#0F766E] text-white"
                                            : "bg-stone-200 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                                        )}
                                      >
                                        {isCompleted ? (
                                          <CheckCircle2 className="h-3.5 w-3.5" />
                                        ) : isCheckpoint ? (
                                          <Trophy className="h-3.5 w-3.5" />
                                        ) : (
                                          idx + 1
                                        )}
                                      </span>

                                      <span
                                        className={cn(
                                          "inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider",
                                          isCheckpoint
                                            ? "text-amber-800 dark:text-amber-300"
                                            : "text-stone-500 dark:text-slate-400"
                                        )}
                                      >
                                        <TypeIcon className="h-3 w-3" />
                                        {isCheckpoint
                                          ? `Kiểm tra • >= ${lesson.passing_threshold}%`
                                          : typeInfo.label}
                                      </span>
                                    </div>

                                    {renderLessonStatusPill(lesson, isToday)}
                                  </div>

                                  {/* Lesson / Checkpoint Title & Summary */}
                                  <h4 className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white leading-snug">
                                    {lesson.title}
                                  </h4>
                                  <p className="text-xs text-stone-500 dark:text-slate-400 line-clamp-2 leading-relaxed">
                                    {lesson.summary}
                                  </p>

                                  {/* Checkpoint countdown hint when locked */}
                                  {isCheckpoint && isLocked && remainingBeforeThisCheckpoint > 0 && (
                                    <div className="rounded-md bg-amber-100/70 dark:bg-amber-950/40 border border-amber-300/60 dark:border-amber-600/30 px-2.5 py-1.5 text-[11px] font-semibold text-amber-900 dark:text-amber-200">
                                      Hoàn thành {remainingBeforeThisCheckpoint} bài phía trước để mở bài kiểm tra này.
                                    </div>
                                  )}
                                </div>

                                {/* Footer: Time/Questions/XP + Action CTA */}
                                <div className="mt-3.5 flex items-center justify-between border-t border-stone-200/80 dark:border-slate-800 pt-2.5 gap-2">
                                  <span className="text-[11px] font-semibold text-stone-500 dark:text-slate-400">
                                    {lesson.question_count && lesson.question_count > 0
                                      ? `${lesson.question_count} câu • `
                                      : ""}
                                    {lesson.estimated_minutes}p •{" "}
                                    <strong className="text-amber-700 dark:text-amber-300">
                                      +{lesson.xp_reward} XP
                                    </strong>
                                  </span>

                                  {isLocked ? (
                                    <button
                                      type="button"
                                      onClick={() => void handleUnlockLevel(level.code)}
                                      className="inline-flex items-center gap-1 text-[11px] font-bold text-stone-500 dark:text-slate-400 hover:text-[#0F766E] transition"
                                      title="Mở khóa học tự do giai đoạn này"
                                    >
                                      <Lock className="h-3 w-3" />
                                      <span>Mở khóa</span>
                                    </button>
                                  ) : (
                                    <Link
                                      href={`/lesson?id=${lesson.id}`}
                                      className={cn(
                                        "inline-flex items-center gap-1 rounded-md px-3 py-1.5 text-xs font-bold transition",
                                        isCheckpoint && !isCompleted
                                          ? "bg-amber-600 hover:bg-amber-700 text-white"
                                          : isCompleted
                                          ? "border border-emerald-500/40 bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 hover:bg-emerald-100"
                                          : "bg-[#0F766E] hover:bg-teal-800 text-white"
                                      )}
                                    >
                                      {isCompleted ? (
                                        <>
                                          <BookOpen className="h-3.5 w-3.5" />
                                          <span>Ôn lại</span>
                                        </>
                                      ) : isCheckpoint ? (
                                        <>
                                          <ShieldCheck className="h-3.5 w-3.5" />
                                          <span>Làm kiểm tra</span>
                                        </>
                                      ) : (
                                        <>
                                          <Play className="h-3.5 w-3.5 fill-current" />
                                          <span>{isToday ? "Học ngay" : "Vào học"}</span>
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
                    );
                  })}
                </div>
              )}
            </section>
          );
        })}
      </div>

      {/* HSK 3.0 BAND 1 -> BAND 5 END-OF-LEVEL PRACTICE & SCRIPTED LISTENING HUB */}
      {roadmap.language_code === "zh" && (
        <section className="rounded-xl border border-teal-600/25 bg-white dark:bg-slate-900 p-5 space-y-4 shadow-none">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-200 dark:border-slate-800 pb-3">
            <div>
              <div className="inline-flex items-center gap-1.5 rounded bg-teal-50 dark:bg-teal-950/50 border border-teal-600/25 px-2 py-0.5 text-[11px] font-bold text-[#0F766E] dark:text-teal-300">
                <Trophy className="h-3.5 w-3.5" />
                LUYỆN TẬP KẾT THÚC TỪNG CẤP HSK 3.0 (CẤP 1 → CẤP 5)
              </div>
              <h2 className="mt-1 text-base sm:text-lg font-bold text-slate-900 dark:text-white">
                Kho Đề Tổng kết & Kho Nghe có Script chuẩn HSK 3.0 (Cấp 1 đến Cấp 5)
              </h2>
              <p className="text-xs text-stone-500 dark:text-slate-400">
                Mỗi khi học xong một cấp HSK 3.0, làm ngay Đề Tổng kết 14 câu (có Nghe ẩn/hiện Script & chữa chi tiết 4 lớp) và luyện thêm trong Kho 35 bài Nghe có Script.
              </p>
            </div>
            <Link
              href="/exams"
              className="inline-flex items-center gap-1.5 rounded-md border border-stone-300 dark:border-slate-700 bg-[#FAF9F5] dark:bg-slate-800 px-3 py-1.5 text-xs font-bold text-slate-700 dark:text-slate-200 hover:border-[#0F766E] transition shrink-0"
            >
              <GraduationCap className="h-3.5 w-3.5 text-[#0F766E]" />
              <span>Xem tất cả phòng thi</span>
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {HSK30_BAND1_5_GRADUATION_PACKS.map((pack) => {
              const isHighlightedPack =
                (selectedStage === "PINYIN" || selectedStage === "HSK1" || selectedStage === "HSK2")
                  ? pack.band === "B1"
                  : selectedStage === "HSK3"
                  ? pack.band === "B2"
                  : selectedStage === "HSK4"
                  ? pack.band === "B3"
                  : selectedStage === "HSK5-6"
                  ? pack.band === "B4" || pack.band === "B5"
                  : false;

              return (
                <div
                  key={pack.band}
                  className={cn(
                    "rounded-xl border p-3.5 flex flex-col justify-between gap-3 transition",
                    isHighlightedPack
                      ? "border-[#0F766E] bg-teal-50/70 dark:bg-teal-950/35 ring-1 ring-[#0F766E]/30"
                      : "border-stone-200 dark:border-slate-800 bg-[#FAF9F5]/80 dark:bg-slate-950/70"
                  )}
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-1">
                      <span className="rounded bg-[#0F766E] px-2 py-0.5 text-[11px] font-bold text-white">
                        {pack.label}
                      </span>
                      <span className="text-[10px] font-semibold text-amber-700 dark:text-amber-300">
                        {pack.unitsHint}
                      </span>
                    </div>
                    <div className="text-[11px] font-bold text-slate-800 dark:text-slate-200">
                      {pack.words}
                    </div>
                    <p className="text-[11px] text-stone-600 dark:text-slate-400 leading-snug font-hanzi">
                      {pack.focus}
                    </p>
                  </div>

                  <div className="space-y-1.5 pt-2 border-t border-stone-200/80 dark:border-slate-800">
                    <Link
                      href={`/exams?code=${pack.examCode}`}
                      className="w-full inline-flex items-center justify-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-2.5 py-1.5 text-[11px] font-bold text-white transition"
                    >
                      <ClipboardCheck className="h-3.5 w-3.5" />
                      <span>Đề Tổng kết (14 câu)</span>
                    </Link>
                    <Link
                      href={`/listening?band=${pack.band}`}
                      className="w-full inline-flex items-center justify-center gap-1.5 rounded-md border border-teal-600/35 bg-white dark:bg-slate-900 hover:bg-teal-50 dark:hover:bg-teal-950/40 px-2.5 py-1.5 text-[11px] font-bold text-[#0F766E] dark:text-teal-300 transition"
                    >
                      <Headphones className="h-3.5 w-3.5" />
                      <span>Nghe có Script</span>
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {/* Collapsible HSK Timeline Estimator */}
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
                  Ước tính thời gian thi đỗ mục tiêu HSK 1–6 theo quỹ thời gian hằng ngày
                </div>
                <div className="text-xs text-stone-500 dark:text-slate-400">
                  Xem số từ/ngày, trọng tâm ngữ pháp và mốc HSKK cần chuẩn bị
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
                  {HSK_GOAL_PLANS.map((planItem) => (
                    <button
                      key={planItem.id}
                      type="button"
                      onClick={() => setTargetGoalId(planItem.id)}
                      className={cn(
                        "px-3 py-1.5 rounded-md text-xs font-bold border transition",
                        targetGoalId === planItem.id
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300"
                      )}
                    >
                      {planItem.label}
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
                      className={cn(
                        "px-2.5 py-1 rounded-md font-bold border",
                        dailyMinutes === mins
                          ? "bg-[#0F766E] text-white border-[#0F766E]"
                          : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-300"
                      )}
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
                    {selectedPlan.vocabTarget.toLocaleString()} từ •{" "}
                    {selectedPlan.hanziTarget.toLocaleString()} chữ Hán
                  </div>
                  <div className="text-[11px] text-stone-500 mt-1">
                    {selectedPlan.passingRuleVi}
                  </div>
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
                  <div className="font-bold text-slate-900 dark:text-white">
                    Trọng tâm ngữ pháp:
                  </div>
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
                  className="inline-flex items-center gap-1.5 rounded-md bg-[#0F766E] hover:bg-teal-800 px-3.5 py-2 text-xs font-bold text-white"
                >
                  <Layers className="w-3.5 h-3.5" />
                  Ôn Flashcard 20 từ {selectedPlan.label}
                </Link>
                <Link
                  href="/speaking"
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 px-3.5 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
                >
                  <Mic className="w-3.5 h-3.5 text-[#0F766E]" />
                  Luyện nói HSKK
                </Link>
                <Link
                  href="/exams"
                  className="inline-flex items-center gap-1.5 rounded-md border border-stone-200 dark:border-slate-700 px-3.5 py-2 text-xs font-bold text-slate-700 dark:text-slate-200"
                >
                  <FileCheck className="w-3.5 h-3.5 text-[#0F766E]" />
                  Làm đề thi thử
                </Link>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Collapsible Open-Source GitHub Curriculum & Dataset References */}
      {roadmap.language_code === "zh" && (
        <section className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 overflow-hidden shadow-none">
          <button
            type="button"
            onClick={() => setShowSources((v) => !v)}
            className="w-full px-5 py-4 flex items-center justify-between text-left hover:bg-stone-50 dark:hover:bg-slate-800/50 transition"
          >
            <div className="flex items-center gap-2.5">
              <GitBranch className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
              <div>
                <div className="text-sm font-bold text-slate-900 dark:text-white">
                  Nguồn giáo trình & Kho dữ liệu Tiếng Trung chuẩn hóa (GitHub Open Resources)
                </div>
                <div className="text-xs text-stone-500 dark:text-slate-400">
                  Hệ thống bài học đối chiếu theo HSK Standard Course, HSK 3.0 Official & MakeMeAHanzi
                </div>
              </div>
            </div>
            {showSources ? (
              <ChevronUp className="w-4 h-4 text-stone-500" />
            ) : (
              <ChevronDown className="w-4 h-4 text-stone-500" />
            )}
          </button>

          {showSources && (
            <div className="px-5 pb-5 pt-3 border-t border-stone-200 dark:border-slate-800 grid grid-cols-1 md:grid-cols-2 gap-3">
              {GITHUB_CURRICULUM_SOURCES.map((src) => (
                <div
                  key={src.repo}
                  className="rounded-lg border border-stone-200 dark:border-slate-800 bg-[#FAF9F5] dark:bg-slate-950 p-3.5 space-y-1"
                >
                  <div className="text-xs font-bold text-slate-900 dark:text-white">
                    {src.name}
                  </div>
                  <div className="text-[11px] font-mono text-[#0F766E] dark:text-teal-400">
                    github.com/{src.repo}
                  </div>
                  <p className="text-[11px] text-stone-600 dark:text-slate-400 leading-relaxed">
                    {src.note}
                  </p>
                </div>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
