import React from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { Topbar } from "@/components/layout/topbar";
import { SettingsModal } from "@/components/layout/settings-modal";
import { MobileBottomBar, MobileDrawer } from "@/components/layout/mobile-nav";

export default function AppShellLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="relative flex h-[100dvh] overflow-hidden bg-[#FAF9F5] text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-y-auto">
        <Topbar />
        <main className="mx-auto w-full max-w-7xl flex-1 px-3.5 pt-4 pb-20 sm:px-5 md:p-6 lg:p-8">
          {children}
        </main>
      </div>

      <MobileBottomBar />
      <MobileDrawer />
      <SettingsModal />
    </div>
  );
}
