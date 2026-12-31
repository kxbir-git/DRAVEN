import React from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../lib/api";
import { useAuth } from "../lib/auth";

interface FinanceSummary {
  gross_revenue: number;
  refunded_amount: number;
  net_revenue: number;
  payout_balance: number;
  currency: string;
}

interface Transaction {
  id: number;
  reference: string;
  customer: string;
  amount: number;
  type: string;
  status: string;
  date: string;
}

export const FinancePage: React.FC = () => {
  const { user } = useAuth();
  const allowed = user?.role === "Admin" || user?.role === "Manager";

  const { data: summary } = useQuery({
    queryKey: ["finance-summary"],
    queryFn: () => apiFetch<FinanceSummary>("/finance/summary"),
    enabled: allowed,
  });

  const { data: transactions } = useQuery({
    queryKey: ["finance-transactions"],
    queryFn: () => apiFetch<Transaction[]>("/finance/transactions"),
    enabled: allowed,
  });

  if (!allowed) {
    return (
      <div className="nexora-card p-8 text-center">
        <h2 className="text-lg font-bold text-white">Restricted Area</h2>
        <p className="mt-1 text-sm text-slate-400">
          Finance records require Admin or Manager permissions.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Finance</h1>
        <p className="mt-1 text-sm text-slate-400">Revenue ledger, refunds, and payout balance</p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "Gross Revenue", val: summary?.gross_revenue ?? 0, color: "text-blue-400" },
          { label: "Refunded", val: summary?.refunded_amount ?? 0, color: "text-pink-400" },
          { label: "Net Revenue", val: summary?.net_revenue ?? 0, color: "text-emerald-400" },
          { label: "Available Payout", val: summary?.payout_balance ?? 0, color: "text-purple-400" },
        ].map((card) => (
          <div key={card.label} className="nexora-card p-5">
            <p className="text-xs text-slate-400">{card.label}</p>
            <p className={`mt-2 text-2xl font-bold ${card.color}`}>
              ${card.val.toLocaleString("en-US", { minimumFractionDigits: 2 })}
            </p>
          </div>
        ))}
      </div>

      <div className="nexora-card p-5 overflow-x-auto">
        <h3 className="mb-4 text-base font-semibold text-white">Recent Transactions</h3>
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-white/[0.06] text-slate-400">
              <th className="pb-3 font-medium">Reference</th>
              <th className="pb-3 font-medium">Customer</th>
              <th className="pb-3 font-medium">Type</th>
              <th className="pb-3 font-medium">Status</th>
              <th className="pb-3 text-right font-medium">Amount</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.04]">
            {transactions?.map((t) => (
              <tr key={t.id} className="hover:bg-white/[0.03]">
                <td className="py-3 font-semibold text-white">{t.reference}</td>
                <td className="py-3 text-slate-300">{t.customer}</td>
                <td className="py-3 text-slate-400">{t.type}</td>
                <td className="py-3 text-slate-300">{t.status}</td>
                <td className="py-3 text-right font-semibold text-white">${t.amount.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
