import React, { useState } from "react";
import { motion } from "framer-motion";
import { FileText, Plus, Search, Trash2, AlertCircle } from "lucide-react";
import { Link } from "react-router-dom";
import type { Order } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

const BADGE_STYLES: Record<string, string> = {
  Completed: "bg-[#10B981] text-white",
  Processing: "bg-[#EC4899] text-white",
  Shipped: "bg-[#8B5CF6] text-white",
  Cancelled: "bg-[#FF5E5E] text-white",
  Refunded: "bg-[#F59E0B] text-white",
};

export const RecentOrdersTable: React.FC<{ orders: Order[] }> = ({ orders }) => {
  const [filterText, setFilterText] = useState("");

  const filtered = orders.filter(
    (o) =>
      o.order_number.toLowerCase().includes(filterText.toLowerCase()) ||
      o.customer_name.toLowerCase().includes(filterText.toLowerCase())
  );

  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-base font-semibold text-white">Order Status</h3>
        <span className="text-xs text-slate-400">Overview of latest month</span>
      </div>

      {/* Action Toolbar */}
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Link
            to="/orders"
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#FF6B6B] px-3.5 py-1.5 text-xs font-semibold text-white transition hover:opacity-90"
          >
            <Plus className="h-3.5 w-3.5" />
            <span>Add</span>
          </Link>
          <Link
            to="/orders"
            className="rounded-lg bg-[#222533] p-2 text-slate-300 hover:text-white"
            title="Manage orders"
          >
            <Trash2 className="h-3.5 w-3.5" />
          </Link>
          <Link
            to="/orders"
            className="rounded-lg bg-[#222533] p-2 text-slate-300 hover:text-white"
            title="Order details"
          >
            <AlertCircle className="h-3.5 w-3.5" />
          </Link>
          <Link
            to="/reports"
            className="rounded-lg bg-[#222533] p-2 text-slate-300 hover:text-white"
            title="Export CSV"
          >
            <FileText className="h-3.5 w-3.5" />
          </Link>
        </div>

        <div className="relative">
          <Search className="absolute left-3 top-2 h-3.5 w-3.5 text-slate-400" />
          <input
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
            placeholder="Search"
            className="w-40 rounded-lg border border-white/[0.06] bg-[#222533] py-1.5 pl-8 pr-3 text-xs text-white placeholder-slate-400 focus:border-white/20 focus:outline-none sm:w-48"
          />
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-white/[0.06] text-[11px] uppercase tracking-wider text-slate-400">
              <th className="pb-3 font-medium">Invoice</th>
              <th className="pb-3 font-medium">Customers</th>
              <th className="pb-3 font-medium">Date</th>
              <th className="pb-3 font-medium">Price</th>
              <th className="pb-3 text-right font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.04]">
            {filtered.slice(0, 5).map((order) => (
              <tr key={order.id} className="transition-colors hover:bg-white/[0.03]">
                <td className="py-3 font-semibold text-white">{order.order_number}</td>
                <td className="py-3 text-slate-200">{order.customer_name}</td>
                <td className="py-3 text-slate-400">
                  {new Date(order.created_at).toLocaleDateString("en-US", {
                    month: "short",
                    day: "numeric",
                  })}
                </td>
                <td className="py-3 font-semibold text-white">
                  ${order.amount.toLocaleString("en-US", { minimumFractionDigits: 0 })}
                </td>
                <td className="py-3 text-right">
                  <Link
                    to={`/orders?highlight=${order.id}`}
                    className={`inline-flex min-w-[76px] justify-center rounded-md px-2.5 py-1 text-[11px] font-semibold ${
                      BADGE_STYLES[order.status] || BADGE_STYLES.Processing
                    }`}
                  >
                    {order.status}
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
};
