"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  BookOpen,
  Calendar,
  CheckCircle2,
  Clock,
  FileCheck,
  GraduationCap,
  Lock,
  Mic,
  Play,
  ShieldCheck,
  Sparkles,
  Target,
  Unlock,
} from "lucide-react";
import { useApp } from "@/context/app-context";
import { apiClient } from "@/lib/api";
import {
  HSKLevelStat,
  RoadmapData,
  RoadmapLessonNode,
} from "@/types";
import { cn } from "@/lib/utils";

interface HSKGoalPlan {
  id: string;
  label: string;
  system: "hsk2" | "hsk3";
  vocabTarget: number;
  hanziTarget: number;
  hskkPair: string;
  targetVocabQuery: string;
  coreGrammarVi: string[];
  recommendedMaterialsVi: string;
  recommendedDailyNewWords: number;
  passingRuleVi: string;
}

const HSK_GOAL_PLANS: HSKGoalPlan[] = [
  {
    id: "HSK2-1",
    label: "HSK 1 (Cơ bản)",
    system: "hsk2",
    vocabTarget: 150,
    hanziTarget: 174,
    hskkPair: "Chưa bắt buộc (Khuyên luyện Pinyin & Thanh điệu)",
    targetVocabQuery: "system=hsk2&level=HSK2-1&tab=catalog",
    coreGrammarVi: [
      "4 thanh điệu + Biến điệu Thanh 3 (3+3 → 2+3), 一 và 不",
      "Trật tự câu SVO: Chủ ngữ + Thời gian + Địa điểm + Động từ",
      "Lượng từ cơ bản (个, 本, 口, 杯) & Vị ngữ tính từ (bỏ 是)",
    ],
    recommendedMaterialsVi: "HSK Standard Course 1 (Jiang Liping) + AllSet Grammar Wiki A1",
    recommendedDailyNewWords: 12,
    passingRuleVi: "Đạt >= 120/200 điểm (Nghe + Đọc) trong ~4–6 tuần.",
  },
  {
    id: "HSK2-2",
    label: "HSK 2 (Sơ cấp)",
    system: "hsk2",
    vocabTarget: 300,
    hanziTarget: 347,
    hskkPair: "Chuẩn bị HSKK Sơ cấp",
    targetVocabQuery: "system=hsk2&level=HSK2-2&tab=catalog",
    coreGrammarVi: [
      "Trợ từ thời thái 正在 (đang), 了 (đã), 过 (đã từng) & phủ định 没",
      "Câu so sánh chữ 比 cơ bản & Phân biệt 二 vs 两",
      "Bổ ngữ kết quả & Bổ ngữ trình độ 得",
    ],
    recommendedMaterialsVi: "HSK Standard Course 2 + Kho 300 từ HSK 2.0",
    recommendedDailyNewWords: 15,
    passingRuleVi: "Đạt >= 120/200 điểm (Nghe + Đọc).",
  },
  {
    id: "HSK2-3",
    label: "HSK 3 + HSKK Sơ",
    system: "hsk2",
    vocabTarget: 600,
    hanziTarget: 617,
    hskkPair: "Bắt buộc thi kèm HSKK Sơ cấp (>= 60/100)",
    targetVocabQuery: "system=hsk2&level=HSK2-3&tab=catalog",
    coreGrammarVi: [
      "Câu chữ 把 (xử trí) & Câu bị động chữ 被",
      "Phân biệt cặp phó từ 才 vs 就, 又 vs 再, 除了…以外",
      "Cấu trúc 越…越… & Sắp xếp từ thành câu (连词成句)",
    ],
    recommendedMaterialsVi: "HSK Standard Course 3 + Đề mẫu Hanban HSKK Sơ cấp",
    recommendedDailyNewWords: 18,
    passingRuleVi: "Đạt >= 180/300 điểm (Nghe + Đọc + Viết) & HSKK Sơ cấp >= 60/100.",
  },
  {
    id: "HSK2-4",
    label: "HSK 4 + HSKK Trung",
    system: "hsk2",
    vocabTarget: 1200,
    hanziTarget: 1064,
    hskkPair: "Bắt buộc thi kèm HSKK Trung cấp (>= 60/100)",
    targetVocabQuery: "system=hsk2&level=HSK2-4&tab=catalog",
    coreGrammarVi: [
      "Bộ liên từ cặp HSK 4: 既然…就, 尽管…但是, 不仅…而且, 连…都, 不是…而是",
      "Bổ ngữ khả năng (看得懂/来得及) & Định ngữ dài + 的",
      "Chiến thuật xếp đoạn ABC (排列顺序) & Mô tả tranh 4W HSKK Trung cấp",
    ],
    recommendedMaterialsVi: "HSK Standard Course 4 (Tập Thượng & Hạ) + Đề thi thật CTI HSK 4",
    recommendedDailyNewWords: 20,
    passingRuleVi: "Đạt >= 180/300 điểm (đủ chuẩn học bổng ĐH/làm việc) & HSKK Trung cấp >= 60.",
  },
  {
    id: "HSK2-5",
    label: "HSK 5 + HSKK Cao",
    system: "hsk2",
    vocabTarget: 2500,
    hanziTarget: 1685,
    hskkPair: "Bắt buộc thi kèm HSKK Cao cấp (>= 60/100)",
    targetVocabQuery: "system=hsk2&level=HSK2-5&tab=catalog",
    coreGrammarVi: [
      "Phân biệt từ cận nghĩa tần suất cao (偶尔/偶然, 体现/表现, 从而/于是)",
      "Thành ngữ 4 chữ (成语) & Viết đoạn văn 80 chữ từ 5 từ cho sẵn",
      "Đọc hiểu báo chí, suy luận ý tác giả & Trả lời biện luận HSKK Cao cấp",
    ],
    recommendedMaterialsVi: "HSK Standard Course 5 + AllSet Grammar Wiki B2",
    recommendedDailyNewWords: 25,
    passingRuleVi: "Đạt >= 180/300 điểm (Nghe + Đọc + Viết) & HSKK Cao cấp >= 60.",
  },
  {
    id: "HSK2-6",
    label: "HSK 6 (Cao cấp)",
    system: "hsk2",
    vocabTarget: 5000,
    hanziTarget: 2663,
    hskkPair: "Thi kèm HSKK Cao cấp (Khuyên >= 75/100)",
    targetVocabQuery: "system=hsk2&level=HSK2-6&tab=catalog",
    coreGrammarVi: [
      "Phá đảo 病句 (Tìm câu sai ngữ pháp: thiếu chủ ngữ 通过…使…, phối hợp sai, phủ định thừa)",
      "Đọc nhanh văn bản 1.000 chữ trong 10 phút & Tóm tắt 400 chữ",
      "Ngôn ngữ học thuật, văn viết trang trọng & Tiếng Trung thương mại BCT",
    ],
    recommendedMaterialsVi: "HSK Standard Course 6 + Tổng hợp đề 病句 Hanban CTI",
    recommendedDailyNewWords: 30,
    passingRuleVi: "Đạt >= 180/300 điểm (mức giỏi >= 220/300).",
  },
  {
    id: "HSK3-L1-L3",
    label: "HSK 3.0 Sơ cấp (1–3)",
    system: "hsk3",
    vocabTarget: 2245,
    hanziTarget: 900,
    hskkPair: "Tích hợp nói HSKK Sơ cấp + Viết tay 900 chữ",
    targetVocabQuery: "system=hsk3&level=HSK3-L1&tab=catalog",
    coreGrammarVi: [
      "HSK 3.0 Cấp 1 (500 từ) → Cấp 2 (1.272 từ) → Cấp 3 (2.245 từ)",
      "Bắt buộc nhận diện & viết đúng thứ tự nét 900 chữ Hán chuẩn GF0025-2021",
      "Làm quen Dịch thuật Việt–Trung sơ cấp (Translation)",
    ],
    recommendedMaterialsVi: "Chuẩn HSK 3.0 GF0025-2021 + Kho 2.245 từ HSK 3.0 Cấp 1–3 đã import",
    recommendedDailyNewWords: 25,
    passingRuleVi: "Hoàn thành toàn bộ Giai đoạn Sơ cấp chuẩn HSK 3.0 mới.",
  },
  {
    id: "HSK3-L7-L9",
    label: "HSK 3.0 Cao cấp (7–9)",
    system: "hsk3",
    vocabTarget: 11092,
    hanziTarget: 3000,
    hskkPair: "Tích hợp đủ 5 kỹ năng: Nghe – Nói – Đọc – Viết – Biên phiên dịch",
    targetVocabQuery: "system=hsk3&level=HSK3-L7&tab=catalog",
    coreGrammarVi: [
      "Văn phong học thuật, nghiên cứu, truyền thông & Tiếng Trung thương mại BCT",
      "Kỹ năng Dịch nói & Dịch viết song ngữ chính xác",
      "Biện luận đa chiều 2,5 phút (固然…然而…总而言之…)",
    ],
    recommendedMaterialsVi: "Trọn bộ 12.275 từ HSK 3.0 (Cấp 1–9) + New Silk Road Business Chinese",
    recommendedDailyNewWords: 35,
    passingRuleVi: "1 đề thi tổng hợp phân hạng Cấp 7, 8 hoặc 9 theo tổng điểm 5 kỹ năng.",
  },
];

const LEVEL_TO_VOCAB_LINK: Record<string, { query: string; label: string }> = {
  PINYIN: { query: "system=hsk2&level=HSK2-1&tab=catalog", label: "Kho 150 từ HSK 1" },
  "HSK3-L1": { query: "system=hsk3&level=HSK3-L1&tab=catalog", label: "Kho 510 từ HSK 3.0 Cấp 1" },
  "HSK3-L2": { query: "system=hsk3&level=HSK3-L2&tab=catalog", label: "Kho 752 từ HSK 3.0 Cấp 2" },
  "HSK3-L3": { query: "system=hsk3&level=HSK3-L3&tab=catalog", label: "Kho 966 từ HSK 3.0 Cấp 3" },
  "HSK3-L4-L6": { query: "system=hsk3&level=HSK3-L4&tab=catalog", label: "Kho từ HSK 3.0 Cấp 4–6" },
  "HSK3-L7-L9": { query: "system=hsk3&level=HSK3-L7&tab=catalog", label: "Kho từ HSK 3.0 Cấp 7–9" },
};

export default function LearningRoadmapPage() {
  const { activeLanguage, isLoadingAuth } = useApp();
  const [roadmap, setRoadmap] = useState<RoadmapData | null>(null);
  const [hsk3Stats, setHsk3Stats] = useState<HSKLevelStat[]>([]);
  const [totalEnrolledZh, setTotalEnrolledZh] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Interactive HSK Study Planner State
  const [targetGoalId, setTargetGoalId] = useState<string>("HSK2-4");
  const [dailyMinutes, setDailyMinutes] = useState<number>(60);
  const [unlockingCode, setUnlockingCode] = useState<string | null>(null);
  const [unlockToast, setUnlockToast] = useState<string | null>(null);

  const loadRoadmapData = useCallback(async () => {
    if (isLoadingAuth) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.getRoadmap(activeLanguage);
      setRoadmap(res);
      if (activeLanguage === "zh") {
        const cat = await apiClient.getVocabularyCatalog({
          lang: "zh",
          system: "hsk3",
          level: "HSK3-L1",
          page: 1,
          page_size: 10,
        });
        setHsk3Stats(cat.hsk3_level_stats);
        setTotalEnrolledZh(cat.enrolled_fsrs_total);
      }
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  }, [activeLanguage, isLoadingAuth]);

  useEffect(() => {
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

  // Estimate study timeline based on daily minutes & target vocab
  const planMetrics = useMemo(() => {
    const speedFactor = dailyMinutes / 60;
    const dailyWords = Math.max(
      8,
      Math.round(selectedPlan.recommendedDailyNewWords * speedFactor)
    );
    const remainingWords = Math.max(0, selectedPlan.vocabTarget - totalEnrolledZh);
    const studyDays = Math.max(14, Math.ceil(remainingWords / dailyWords) + 14);
    const weeks = Math.max(2, Math.ceil(studyDays / 7));
    const months = (studyDays / 30).toFixed(1);
    return {
      dailyWords,
      remainingWords,
      weeks,
      months,
      vocabMin: Math.round(dailyMinutes * 0.25),
      grammarMin: Math.round(dailyMinutes * 0.25),
      speakingMin: Math.round(dailyMinutes * 0.3),
      examMin: Math.max(5, dailyMinutes - Math.round(dailyMinutes * 0.8)),
    };
  }, [dailyMinutes, selectedPlan, totalEnrolledZh]);

  if (loading || isLoadingAuth) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-32 rounded-2xl bg-slate-900/60 border border-slate-800" />
        <div className="h-96 rounded-2xl bg-slate-900/60 border border-slate-800" />
      </div>
    );
  }

  if (error || !roadmap) {
    return (
      <div className="rounded-2xl border border-rose-500/30 bg-rose-950/20 p-6 text-rose-300">
        <h2 className="text-base font-bold">Không thể tải Lộ trình học</h2>
        <p className="mt-1 text-xs text-rose-400">{error}</p>
      </div>
    );
  }

  const renderLessonStatusBadge = (lesson: RoadmapLessonNode) => {
    switch (lesson.status) {
      case "completed":
        return (
          <span className="inline-flex items-center gap-1 rounded-md bg-emerald-500/15 border border-emerald-500/30 px-2 py-0.5 text-[10px] font-bold text-emerald-700 dark:text-emerald-300">
            <CheckCircle2 className="h-3 w-3 text-emerald-500" />
            Đạt ({lesson.best_score}%)
          </span>
        );
      case "needs_remediation":
        return (
          <span className="inline-flex items-center gap-1 rounded-md bg-rose-500/15 border border-rose-500/30 px-2 py-0.5 text-[10px] font-bold text-rose-700 dark:text-rose-300">
            <AlertCircle className="h-3 w-3 text-rose-500" />
            Ôn bù ({lesson.best_score}%)
          </span>
        );
      case "unlocked":
      case "in_progress":
        return (
          <span className="inline-flex items-center gap-1 rounded-md bg-teal-50 dark:bg-teal-950/40 border border-teal-600/25 px-2 py-0.5 text-[10px] font-bold text-[#0F766E] dark:text-teal-300">
            <Unlock className="h-3 w-3 text-[#0F766E] dark:text-teal-400" />
            Mở khóa
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 rounded-md bg-stone-200 dark:bg-slate-800/80 px-2 py-0.5 text-[10px] font-semibold text-stone-600 dark:text-slate-400">
            <Lock className="h-3 w-3 text-stone-500" />
            Khóa
          </span>
        );
    }
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header Banner */}
      <div className="rounded-xl border border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 sm:p-6 shadow-none space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 rounded-md bg-teal-50 dark:bg-teal-950/40 border border-teal-600/25 px-2.5 py-0.5 text-xs font-semibold text-[#0F766E] dark:text-teal-400">
              <ShieldCheck className="h-3.5 w-3.5 text-[#0F766E] dark:text-teal-400" />
              <span>Lộ trình chinh phục HSK bài bản từ 0 → Cao cấp</span>
            </div>
            <h1 className="text-xl sm:text-2xl font-black text-slate-900 dark:text-white">
              {roadmap.path_title}
            </h1>
            <p className="text-xs sm:text-sm text-stone-600 dark:text-slate-400 max-w-3xl">
              {roadmap.path_description}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={unlockingCode === "ALL"}
              onClick={() => void handleUnlockLevel("ALL")}
              className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-50 hover:bg-amber-100 dark:bg-amber-950/40 dark:hover:bg-amber-950/70 px-3.5 py-2 text-xs font-bold text-amber-800 dark:text-amber-300 transition"
            >
              <Unlock className="h-3.5 w-3.5" />
              {unlockingCode === "ALL"
                ? "Đang mở khóa..."
                : "Mở khóa học tự do tất cả các cấp"}
            </button>
            {roadmap.language_code === "zh" && (
              <Link
                href="/vocabulary"
                className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-3.5 py-2 text-xs font-bold text-white transition"
              >
                <BookOpen className="h-3.5 w-3.5" />
                Kho 12.275 từ HSK
              </Link>
            )}
          </div>
        </div>

        {unlockToast && (
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-50 dark:bg-emerald-950/40 px-3.5 py-2.5 text-xs font-semibold text-emerald-800 dark:text-emerald-200 flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-500 shrink-0" />
            <span>{unlockToast}</span>
          </div>
        )}
      </div>

      {/* INTERACTIVE PERSONALIZED HSK STUDY PLANNER (ZH MODE) */}
      {roadmap.language_code === "zh" && (
        <section className="rounded-xl border border-teal-600/30 bg-white dark:bg-slate-900 p-5 sm:p-6 space-y-5 shadow-none">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-stone-200 dark:border-slate-800 pb-4">
            <div>
              <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#0F766E] dark:text-teal-400">
                <Target className="w-4 h-4" />
                THIẾT KẾ LỘ TRÌNH CÁ NHÂN HÓA ĐẠT CHỨNG CHỈ HSK
              </div>
              <h2 className="text-lg font-extrabold text-slate-900 dark:text-white mt-0.5">
                Chọn mục tiêu HSK & Quỹ thời gian học mỗi ngày
              </h2>
            </div>

            {/* Daily Study Time Pills */}
            <div className="flex items-center gap-1.5">
              <span className="text-xs font-bold text-stone-500 dark:text-slate-400 mr-1 flex items-center gap-1">
                <Clock className="w-3.5 h-3.5" />
                Mỗi ngày:
              </span>
              {[30, 60, 90, 120].map((mins) => (
                <button
                  key={mins}
                  type="button"
                  onClick={() => setDailyMinutes(mins)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold border transition ${
                    dailyMinutes === mins
                      ? "bg-[#0F766E] text-white border-[#0F766E]"
                      : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-600 dark:text-slate-400"
                  }`}
                >
                  {mins}p
                </button>
              ))}
            </div>
          </div>

          {/* Target HSK Level Selector Pills */}
          <div className="flex flex-wrap gap-2">
            {HSK_GOAL_PLANS.map((plan) => (
              <button
                key={plan.id}
                type="button"
                onClick={() => setTargetGoalId(plan.id)}
                className={`px-3 py-2 rounded-lg text-xs font-bold border transition ${
                  targetGoalId === plan.id
                    ? "bg-[#0F766E] text-white border-[#0F766E]"
                    : "bg-stone-50 dark:bg-slate-950 border-stone-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:border-[#0F766E]/50"
                }`}
              >
                {plan.label}
              </button>
            ))}
          </div>

          {/* Personalized Plan Dashboard */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            {/* Left 7 cols: Milestones, Grammar & Action Links */}
            <div className="lg:col-span-7 space-y-4">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3">
                  <div className="text-[11px] text-stone-500 dark:text-slate-400">
                    Mục tiêu Từ vựng
                  </div>
                  <div className="text-lg font-black text-[#0F766E] dark:text-teal-400">
                    {selectedPlan.vocabTarget.toLocaleString()} từ
                  </div>
                  <div className="text-[10px] text-stone-500">
                    {selectedPlan.hanziTarget.toLocaleString()} chữ Hán
                  </div>
                </div>
                <div className="rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3">
                  <div className="text-[11px] text-stone-500 dark:text-slate-400">
                    Tốc độ từ mới
                  </div>
                  <div className="text-lg font-black text-amber-600 dark:text-amber-400">
                    ~{planMetrics.dailyWords} từ/ngày
                  </div>
                  <div className="text-[10px] text-stone-500">
                    Kết hợp ôn FSRS v4.5
                  </div>
                </div>
                <div className="rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3">
                  <div className="text-[11px] text-stone-500 dark:text-slate-400">
                    Thời gian dự kiến
                  </div>
                  <div className="text-lg font-black text-emerald-600 dark:text-emerald-400">
                    ~{planMetrics.months} tháng
                  </div>
                  <div className="text-[10px] text-stone-500">
                    ({planMetrics.weeks} tuần • {dailyMinutes}p/ngày)
                  </div>
                </div>
                <div className="rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-3">
                  <div className="text-[11px] text-stone-500 dark:text-slate-400">
                    Đã nạp FSRS
                  </div>
                  <div className="text-lg font-black text-slate-900 dark:text-white">
                    {totalEnrolledZh.toLocaleString()} từ
                  </div>
                  <div className="text-[10px] text-stone-500">
                    Còn {planMetrics.remainingWords.toLocaleString()} từ
                  </div>
                </div>
              </div>

              <div className="rounded-xl bg-stone-50 dark:bg-slate-950/80 border border-stone-200 dark:border-slate-800 p-4 space-y-2 text-xs">
                <div className="font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4 text-[#0F766E] dark:text-teal-400" />
                  Trọng tâm Ngữ pháp & Kỹ năng để đỗ {selectedPlan.label}:
                </div>
                <ul className="list-disc pl-5 space-y-1 text-stone-600 dark:text-slate-300">
                  {selectedPlan.coreGrammarVi.map((g, i) => (
                    <li key={i}>{g}</li>
                  ))}
                </ul>
                <div className="pt-2 border-t border-stone-200 dark:border-slate-800 space-y-1 text-[11px]">
                  <div className="text-amber-800 dark:text-amber-300 font-semibold">
                    🎙️ Yêu cầu thi nói: {selectedPlan.hskkPair}
                  </div>
                  <div className="text-emerald-700 dark:text-emerald-400 font-semibold">
                    🎯 Chuẩn đầu ra: {selectedPlan.passingRuleVi}
                  </div>
                  <div className="text-stone-500 dark:text-slate-400">
                    📚 Giáo trình tham chiếu: {selectedPlan.recommendedMaterialsVi}
                  </div>
                </div>
              </div>

              {/* Direct Action Buttons */}
              <div className="flex flex-wrap items-center gap-2">
                <Link
                  href={`/vocabulary?${selectedPlan.targetVocabQuery}`}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-[#0F766E] hover:bg-teal-800 px-4 py-2 text-xs font-bold text-white transition"
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  Học & Nạp kho từ vựng {selectedPlan.label}
                </Link>
                <Link
                  href="/speaking"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-teal-600/30 bg-teal-50 dark:bg-teal-950/50 px-3.5 py-2 text-xs font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 dark:hover:bg-teal-950 transition"
                >
                  <Mic className="w-3.5 h-3.5" />
                  Luyện nói HSKK & Shadowing
                </Link>
                <Link
                  href="/exams"
                  className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/30 bg-amber-50 dark:bg-amber-950/40 px-3.5 py-2 text-xs font-bold text-amber-800 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-950 transition"
                >
                  <FileCheck className="w-3.5 h-3.5" />
                  Làm đề thi thử & Chữa bài
                </Link>
              </div>
            </div>

            {/* Right 5 cols: Recommended Daily Study Routine */}
            <div className="lg:col-span-5 rounded-xl bg-stone-50 dark:bg-slate-950 border border-stone-200 dark:border-slate-800 p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-[#0F766E] dark:text-teal-400 flex items-center gap-1.5">
                  <Calendar className="w-4 h-4" />
                  Lịch Học Hàng Ngày Chuẩn ({dailyMinutes} phút)
                </h3>
              </div>

              <div className="space-y-2.5 text-xs">
                <div className="p-3 rounded-lg bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">
                      1. Nạp & Ôn Từ Vựng FSRS
                    </div>
                    <p className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                      Ôn hết thẻ đến hạn + nạp thêm ~{planMetrics.dailyWords} từ mới thuộc{" "}
                      {selectedPlan.label}.
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-[#0F766E] dark:text-teal-300 font-mono font-bold shrink-0">
                    {planMetrics.vocabMin}p
                  </span>
                </div>

                <div className="p-3 rounded-lg bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">
                      2. Bài Học Ngữ Pháp & Cấu Trúc Câu
                    </div>
                    <p className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                      Học 1 bài ngữ pháp bên dưới và vượt qua bài kiểm tra đạt &ge; 80%.
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-sky-50 dark:bg-sky-950/60 text-sky-700 dark:text-sky-300 font-mono font-bold shrink-0">
                    {planMetrics.grammarMin}p
                  </span>
                </div>

                <div className="p-3 rounded-lg bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">
                      3. Luyện Nói AI & Đọc Nhại (Shadowing)
                    </div>
                    <p className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                      Đối thoại HSKK + bấm &ldquo;Đọc nhại&rdquo; để AI sửa thanh điệu & trật tự câu.
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 font-mono font-bold shrink-0">
                    {planMetrics.speakingMin}p
                  </span>
                </div>

                <div className="p-3 rounded-lg bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800 flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-slate-900 dark:text-white">
                      4. Giải Đề & Chữa Bẫy Đáp Án
                    </div>
                    <p className="text-[11px] text-stone-500 dark:text-slate-400 mt-0.5">
                      Làm 4–8 câu đề HSK/HSKK ở chế độ chữa từng câu và ôn Sổ lỗi sai.
                    </p>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-amber-50 dark:bg-amber-950/60 text-amber-700 dark:text-amber-300 font-mono font-bold shrink-0">
                    {planMetrics.examMin}p
                  </span>
                </div>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Sequential / Self-Paced Levels List (ALL 6 HSK STAGES POPULATED!) */}
      <div className="space-y-5">
        {roadmap.levels.map((level) => {
          const vocabLink = LEVEL_TO_VOCAB_LINK[level.code];
          const matchedStat = hsk3Stats.find((s) => s.level_code === level.code);

          return (
            <section
              key={level.id}
              className={cn(
                "rounded-xl border p-5 transition-all shadow-none",
                level.is_unlocked
                  ? "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-900"
                  : "border-stone-200/80 dark:border-slate-800/70 bg-stone-50/70 dark:bg-slate-950/70"
              )}
            >
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-stone-200 dark:border-slate-800/80 pb-3.5">
                <div className="flex items-start gap-3">
                  <span className="rounded-md bg-[#0F766E] px-2.5 py-1 text-xs font-black text-white shrink-0">
                    {level.code}
                  </span>
                  <div className="space-y-1">
                    <h2 className="text-base font-bold text-slate-900 dark:text-white">
                      {level.title}
                    </h2>
                    <div className="flex flex-wrap items-center gap-2 text-[11px]">
                      <span className="text-[#0F766E] dark:text-teal-300 font-semibold">
                        {level.subtitle}
                      </span>
                      {level.hsk2_equivalent && (
                        <span className="text-amber-700 dark:text-amber-300 font-medium">
                          • Quy chiếu: {level.hsk2_equivalent}
                        </span>
                      )}
                      {matchedStat && (
                        <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/50 text-[#0F766E] dark:text-teal-300 font-mono font-bold">
                          FSRS: {matchedStat.enrolled_in_fsrs}/{matchedStat.total_words} từ
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  {roadmap.language_code === "zh" && vocabLink && (
                    <Link
                      href={`/vocabulary?${vocabLink.query}`}
                      className="inline-flex items-center gap-1 rounded-md border border-teal-600/30 bg-teal-50 dark:bg-teal-950/40 px-2.5 py-1 text-[11px] font-bold text-[#0F766E] dark:text-teal-300 hover:bg-teal-100 dark:hover:bg-teal-950 transition"
                    >
                      <BookOpen className="h-3 w-3" />
                      {vocabLink.label}
                    </Link>
                  )}
                  {!level.is_unlocked && (
                    <button
                      type="button"
                      disabled={unlockingCode === level.code}
                      onClick={() => void handleUnlockLevel(level.code)}
                      className="inline-flex items-center gap-1 rounded-md border border-amber-500/40 bg-amber-50 dark:bg-amber-950/40 px-2.5 py-1 text-[11px] font-bold text-amber-800 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-950 transition"
                    >
                      <Unlock className="h-3 w-3" />
                      {unlockingCode === level.code ? "Đang mở..." : "Mở khóa chặng này"}
                    </button>
                  )}
                  <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400">
                    {level.completion_percent}% Hoàn thành
                  </span>
                </div>
              </div>

              {/* Courses / Lessons */}
              {level.courses.length === 0 ? (
                <div className="mt-3 text-xs text-stone-500 dark:text-slate-400 flex items-center gap-2">
                  <GraduationCap className="w-4 h-4 text-[#0F766E]" />
                  <span>Đang cập nhật thêm bài học chi tiết cho chặng này.</span>
                </div>
              ) : (
                level.courses.map((course) => (
                  <div key={course.id} className="mt-4 space-y-3">
                    <div className="text-xs font-bold text-stone-600 dark:text-slate-400">
                      {course.title} ({course.completed_lessons}/{course.total_lessons} bài hoàn thành)
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                      {course.lessons.map((lesson) => {
                        const isLocked = lesson.status === "locked";
                        return (
                          <div
                            key={lesson.id}
                            className={cn(
                              "flex flex-col justify-between rounded-xl border p-3.5 transition",
                              isLocked
                                ? "border-stone-200/70 dark:border-slate-800/70 bg-stone-100/60 dark:bg-slate-950/60 text-stone-500 dark:text-slate-400"
                                : "border-stone-200 dark:border-slate-800 bg-white dark:bg-slate-950/80 hover:border-[#0F766E]/60 shadow-none"
                            )}
                          >
                            <div className="space-y-2">
                              <div className="flex items-center justify-between">
                                {renderLessonStatusBadge(lesson)}
                                {lesson.is_gatekeeper && (
                                  <span className="rounded bg-amber-500/15 border border-amber-500/30 px-1.5 py-0.5 text-[9px] font-bold text-amber-700 dark:text-amber-300">
                                    Gatekeeper
                                  </span>
                                )}
                              </div>
                              <h4
                                className={cn(
                                  "text-xs font-bold leading-snug",
                                  isLocked
                                    ? "text-stone-600 dark:text-slate-300"
                                    : "text-slate-900 dark:text-white"
                                )}
                              >
                                {lesson.title}
                              </h4>
                              <p className="text-[11px] text-stone-500 dark:text-slate-400 line-clamp-2 leading-relaxed">
                                {lesson.summary}
                              </p>
                            </div>

                            <div className="mt-3 flex items-center justify-between border-t border-stone-200 dark:border-slate-800/80 pt-2.5 text-[11px]">
                              <span className="text-stone-500 dark:text-slate-500 font-mono">
                                {lesson.estimated_minutes}p • +{lesson.xp_reward}XP
                              </span>
                              {isLocked ? (
                                <button
                                  type="button"
                                  onClick={() => void handleUnlockLevel(level.code)}
                                  className="text-amber-700 dark:text-amber-300 hover:underline flex items-center gap-1 text-[10px] font-bold"
                                >
                                  <Unlock className="h-3 w-3" /> Mở khóa học ngay
                                </button>
                              ) : (
                                <Link
                                  href={`/lesson?id=${lesson.id}`}
                                  className="inline-flex items-center gap-1 rounded-md bg-[#0F766E] hover:bg-teal-800 px-2.5 py-1 text-[11px] font-bold text-white transition shadow-none"
                                >
                                  {lesson.status === "completed" ? (
                                    <>
                                      <BookOpen className="h-3 w-3" />
                                      <span>Ôn</span>
                                    </>
                                  ) : (
                                    <>
                                      <Play className="h-3 w-3 fill-white" />
                                      <span>Học</span>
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
    </div>
  );
}
