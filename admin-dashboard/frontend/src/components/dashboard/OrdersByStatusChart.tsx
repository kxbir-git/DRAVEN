import React from "react";
import { motion } from "framer-motion";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { OrderStatusCount } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

export const OrdersByStatusChart: React.FC<{ data: OrderStatusCount[] }> = ({ data }) => {
  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-white">Orders by Status</h3>
        <p className="text-xs text-slate-400">Fulfillment breakdown across all orders</p>
      </div>

      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
            <XAxis
              dataKey="status"
              tick={{ fill: "#94A3B8", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              tick={{ fill: "#64748B", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              cursor={{ fill: "rgba(255,255,255,0.03)" }}
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const item = payload[0].payload as OrderStatusCount;
                return (
                  <div className="rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-xs shadow-xl">
                    <p className="font-semibold text-white">{item.status}</p>
                    <p className="text-slate-300">{item.count.toLocaleString()} orders</p>
                  </div>
                );
              }}
            />
            <Bar dataKey="count" radius={[8, 8, 0, 0]} animationDuration={900}>
              {data.map((entry) => (
                <Cell key={entry.status} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  );
};
