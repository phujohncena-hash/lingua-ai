import React, { Suspense } from "react";
import { LessonDetailClient } from "@/components/lessons/LessonDetailClient";

export function generateStaticParams() {
  return [{ id: "index" }];
}

export default function DynamicLessonPage({
  params,
}: {
  params: { id: string };
}) {
  return (
    <Suspense
      fallback={
        <div className="space-y-5 animate-pulse">
          <div className="h-32 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
          <div className="h-80 rounded-xl bg-white dark:bg-slate-900 border border-stone-200 dark:border-slate-800" />
        </div>
      }
    >
      <LessonDetailClient paramId={params.id} />
    </Suspense>
  );
}
