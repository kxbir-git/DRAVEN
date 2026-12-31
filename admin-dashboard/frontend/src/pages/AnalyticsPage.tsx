import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../lib/api";
import type { Category, OrderStatusCount, RevenueSeries, TrafficResponse } from "../types";
import { RevenueChart } from "../components/dashboard/RevenueChart";
import { OrdersByStatusChart } from "../components/dashboard/OrdersByStatusChart";
import { TrafficDonutChart } from "../components/dashboard/TrafficDonutChart";
import { TopCategories } from "../components/dashboard/TopCategories";

export const AnalyticsPage: React.FC = () => {
  const [range, setRange] = useState("30d");

  const { data: revenue } = useQuery({
    queryKey: ["dashboard-revenue", range],
    queryFn: () => apiFetch<RevenueSeries>(`/dashboard/revenue?range=${range}`),
  });
  const { data: orderStatus } = useQuery({
    queryKey: ["dashboard-orders-status"],
    queryFn: () => apiFetch<OrderStatusCount[]>("/dashboard/orders-by-status"),
  });
  const { data: traffic } = useQuery({
    queryKey: ["dashboard-traffic"],
    queryFn: () => apiFetch<TrafficResponse>("/dashboard/traffic-by-source"),
  });
  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: () => apiFetch<Category[]>("/categories"),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Analytics</h1>
        <p className="mt-1 text-sm text-slate-400">Deep dive into revenue, order status, and traffic attribution</p>
      </div>
      <RevenueChart points={revenue?.points || []} range={range} onRangeChange={setRange} />
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <OrdersByStatusChart data={orderStatus || []} />
        <TrafficDonutChart totalVisits={traffic?.total_visits || 0} sources={traffic?.sources || []} />
        <TopCategories categories={categories || []} />
      </div>
    </div>
  );
};
