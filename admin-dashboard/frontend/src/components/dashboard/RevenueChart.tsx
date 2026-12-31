import React from "react";
import { motion } from "framer-motion";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { RevenuePoint } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

interface RevenueChartProps {
  points: RevenuePoint[];
  range: string;
  onRangeChange: (r: string) => void;
}

const RANGE_PILLS = [
  { label: "7D", value: "7d" },
  { label: "14D", value: "14d" },
  { label: "1M", value: "30d" },
];

export const RevenueChart: React.FC<RevenueChartProps> = ({
  points,
  range,
  onRangeChange,
}) => {
  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-base font-semibold text-white">Revenue Analytics</h3>
        <div className="flex items-center gap-1.5">
          {RANGE_PILLS.map((r) => (
            <button
              key={r.value}
              type="button"
              onClick={() => onRangeChange(r.value)}
              className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                range === r.value
                  ? "bg-[#A3E635]/15 text-[#A3E635]"
                  : "text-slate-400 hover:text-white"
              }`}
            >
              {r.label}
            </button>
          ))}
        </div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={points} margin={{ top: 10, right: 10, left: -12, bottom: 0 }}>
            <defs>
              <linearGradient id="limeRevGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#A3E635" stopOpacity={0.28} />
                <stop offset="95%" stopColor="#161822" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis
              dataKey="label"
              tick={{ fill: "#6B7280", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              minTickGap={28}
            />
            <YAxis
              orientation="right"
              tick={{ fill: "#6B7280", fontSize: 11 }}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const item = payload[0].payload as RevenuePoint;
                return (
                  <div className="rounded-lg bg-[#A3E635] px-3 py-1.5 text-xs font-bold text-[#0E1017] shadow-lg">
                    ${item.revenue.toLocaleString("en-US", { minimumFractionDigits: 0 })}
                    <span className="ml-1.5 font-medium opacity-75">{item.label}</span>
                  </div>
                );
              }}
            />
            <Area
              type="linear"
              dataKey="revenue"
              stroke="#A3E635"
              strokeWidth={2.2}
              fill="url(#limeRevGrad)"
              animationDuration={950}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  );
};
