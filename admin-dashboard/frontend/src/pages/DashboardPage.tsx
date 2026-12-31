import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch, getApiBase } from "../lib/api";
import { staggerContainer } from "../lib/motion";
import type {
  ActivityItem,
  Category,
  DashboardSummary,
  OrderStatusCount,
  PaginatedOrders,
  RevenueSeries,
  ScheduleEvent,
  TaskItem,
  TrafficResponse,
} from "../types";
import { CardSkeleton } from "../components/ui/Skeleton";
import { KpiCards } from "../components/dashboard/KpiCards";
import { RevenueChart } from "../components/dashboard/RevenueChart";
import { OrdersByStatusChart } from "../components/dashboard/OrdersByStatusChart";
import { TrafficDonutChart } from "../components/dashboard/TrafficDonutChart";
import { RecentOrdersTable } from "../components/dashboard/RecentOrdersTable";
import { TopCategories } from "../components/dashboard/TopCategories";
import { ActivityFeed } from "../components/dashboard/ActivityFeed";
import { UpcomingSchedule } from "../components/dashboard/UpcomingSchedule";
import { TasksWidget } from "../components/dashboard/TasksWidget";

export const DashboardPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [revRange, setRevRange] = useState("30d");
  const [liveConnected, setLiveConnected] = useState(false);

  const { data: summary, isLoading: loadingSummary } = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: () => apiFetch<DashboardSummary>("/dashboard/summary"),
  });

  const { data: revenue } = useQuery({
    queryKey: ["dashboard-revenue", revRange],
    queryFn: () => apiFetch<RevenueSeries>(`/dashboard/revenue?range=${revRange}`),
  });

  const { data: orderStatus } = useQuery({
    queryKey: ["dashboard-orders-status"],
    queryFn: () => apiFetch<OrderStatusCount[]>("/dashboard/orders-by-status"),
  });

  const { data: traffic } = useQuery({
    queryKey: ["dashboard-traffic"],
    queryFn: () => apiFetch<TrafficResponse>("/dashboard/traffic-by-source"),
  });

  const { data: ordersData } = useQuery({
    queryKey: ["recent-orders"],
    queryFn: () => apiFetch<PaginatedOrders>("/orders?page=1&page_size=6"),
  });

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: () => apiFetch<Category[]>("/categories"),
  });

  const { data: activities } = useQuery({
    queryKey: ["activity-feed"],
    queryFn: () => apiFetch<ActivityItem[]>("/activity?page=1&page_size=6"),
  });

  const { data: schedule } = useQuery({
    queryKey: ["schedule-events"],
    queryFn: () => apiFetch<ScheduleEvent[]>("/schedule"),
  });

  const { data: tasks } = useQuery({
    queryKey: ["tasks"],
    queryFn: () => apiFetch<TaskItem[]>("/tasks"),
  });

  const toggleTaskMutation = useMutation({
    mutationFn: (task: TaskItem) => {
      const nextProgress = task.progress >= 100 ? 50 : 100;
      return apiFetch<TaskItem>(`/tasks/${task.id}`, {
        method: "PATCH",
        body: JSON.stringify({ progress: nextProgress }),
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    },
  });

  // Real-time SSE listener for live activity & order updates
  useEffect(() => {
    const sse = new EventSource(`${getApiBase()}/events/activity`);
    sse.addEventListener("connected", () => setLiveConnected(true));
    sse.addEventListener("order_status", () => {
      queryClient.invalidateQueries({ queryKey: ["activity-feed"] });
      queryClient.invalidateQueries({ queryKey: ["recent-orders"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-summary"] });
    });
    sse.addEventListener("task_updated", () => {
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    });
    sse.onerror = () => setLiveConnected(false);
    return () => sse.close();
  }, [queryClient]);

  return (
    <motion.div
      variants={staggerContainer}
      initial="hidden"
      animate="show"
      className="space-y-6"
    >
      {/* 4 Vibrant Gradient KPI Cards */}
      {loadingSummary || !summary ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
        </div>
      ) : (
        <KpiCards kpis={summary.kpis} />
      )}

      {/* Middle Row: 8-col Revenue Analytics + 4-col Traffic Donut */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="xl:col-span-8">
          <RevenueChart
            points={revenue?.points || []}
            range={revRange}
            onRangeChange={setRevRange}
          />
        </div>
        <div className="xl:col-span-4">
          <TrafficDonutChart
            totalVisits={traffic?.total_visits || 0}
            sources={traffic?.sources || []}
          />
        </div>
      </div>

      {/* Bottom Primary Row: 4-col Recent Activities + 8-col Order Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, amount: 0.15 }}
        transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
        className="grid grid-cols-1 gap-6 xl:grid-cols-12"
      >
        <div className="xl:col-span-4">
          <ActivityFeed items={activities || []} liveConnected={liveConnected} />
        </div>
        <div className="xl:col-span-8">
          <RecentOrdersTable orders={ordersData?.items || []} />
        </div>
      </motion.div>

      {/* Secondary Analytics & Operations Row */}
      <motion.div
        initial={{ opacity: 0, y: 22 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, amount: 0.15 }}
        transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
        className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-4"
      >
        <OrdersByStatusChart data={orderStatus || []} />
        <TopCategories categories={categories || []} />
        <UpcomingSchedule events={schedule || []} />
        <TasksWidget
          tasks={tasks || []}
          onToggleTask={(t) => toggleTaskMutation.mutate(t)}
        />
      </motion.div>
    </motion.div>
  );
};
