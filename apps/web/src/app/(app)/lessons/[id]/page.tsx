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
        <div className="space-y-6 animate-pulse">
          <div className="h-28 rounded-2xl bg-slate-900/80 border border-slate-800" />
          <div className="h-96 rounded-2xl bg-slate-900/80 border border-slate-800" />
        </div>
      }
    >
      <LessonDetailClient paramId={params.id} />
    </Suspense>
  );
}
