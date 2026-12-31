import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { apiFetch, getApiBase, TOKEN_KEYS } from "../lib/api";

interface ReportSummary {
  orders_count: number;
  total_revenue: number;
  average_order_value: number;
  top_categories_count: number;
  active_products_count: number;
}

export const ReportsPage: React.FC = () => {
  const { data } = useQuery({
    queryKey: ["reports-summary"],
    queryFn: () => apiFetch<ReportSummary>("/reports/summary"),
  });

  const downloadCsv = async (type: "orders" | "products") => {
    const token = localStorage.getItem(TOKEN_KEYS.access);
    const res = await fetch(`${getApiBase()}/reports/export?type=${type}&format=csv`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `nexora-${type}-report.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Reports</h1>
        <p className="mt-1 text-sm text-slate-400">Export store datasets and performance summaries</p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="nexora-card p-5">
          <p className="text-xs text-slate-400">Total Orders</p>
          <p className="mt-2 text-2xl font-bold text-white">{data?.orders_count ?? 0}</p>
        </div>
        <div className="nexora-card p-5">
          <p className="text-xs text-slate-400">Total Revenue</p>
          <p className="mt-2 text-2xl font-bold text-emerald-400">
            ${(data?.total_revenue ?? 0).toLocaleString("en-US", { minimumFractionDigits: 2 })}
          </p>
        </div>
        <div className="nexora-card p-5">
          <p className="text-xs text-slate-400">Average Order Value</p>
          <p className="mt-2 text-2xl font-bold text-blue-400">
            ${(data?.average_order_value ?? 0).toFixed(2)}
          </p>
        </div>
      </div>

      <div className="nexora-card p-6 flex flex-wrap gap-4">
        <button
          onClick={() => downloadCsv("orders")}
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 px-4 py-2.5 text-xs font-semibold text-white shadow-glowBlue"
        >
          <Download className="h-4 w-4" />
          Export Orders CSV
        </button>
        <button
          onClick={() => downloadCsv("products")}
          className="inline-flex items-center gap-2 rounded-xl border border-white/10 bg-[#0B0F19] px-4 py-2.5 text-xs font-semibold text-slate-200 hover:border-purple-500/40"
        >
          <Download className="h-4 w-4" />
          Export Products CSV
        </button>
      </div>
    </div>
  );
};
