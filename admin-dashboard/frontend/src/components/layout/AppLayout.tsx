import React, { useState } from "react";
import { Outlet } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../../lib/api";
import type { DashboardSummary } from "../../types";
import { Sidebar } from "./Sidebar";
import { Header } from "./Header";

export const AppLayout: React.FC = () => {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dateRange, setDateRange] = useState("May 12 – Jun 10, 2024");

  const { data: summary } = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => apiFetch<DashboardSummary>("/dashboard/summary"),
    staleTime: 15_000,
  });

  return (
    <div className="flex min-h-screen bg-[#0E1017] text-slate-100">
      <Sidebar
        unreadMessages={summary?.unread_messages ?? 8}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />
      <div className="flex min-w-0 flex-1 flex-col">
        <Header
          onOpenMobileMenu={() => setMobileOpen(true)}
          notificationsCount={summary?.notifications_count ?? 12}
          unreadMessages={summary?.unread_messages ?? 8}
          dateRange={dateRange}
          onDateRangeChange={setDateRange}
        />
        <main className="flex-1 p-4 lg:p-6">
          <Outlet context={{ dateRange }} />
        </main>
      </div>
    </div>
  );
};
