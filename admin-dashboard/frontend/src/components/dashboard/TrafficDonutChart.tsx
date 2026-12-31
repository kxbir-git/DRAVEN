import React from "react";
import { motion } from "framer-motion";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import type { TrafficSource } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

interface TrafficDonutChartProps {
  totalVisits: number;
  sources: TrafficSource[];
}

const REFERENCE_COLORS = ["#3B82F6", "#FBBF24", "#FF5E5E", "#A78BFA", "#10B981"];

export const TrafficDonutChart: React.FC<TrafficDonutChartProps> = ({
  sources,
}) => {
  const topThree = sources.slice(0, 3);

  return (
    <motion.div variants={fadeSlideUp} className="nexora-card flex flex-col justify-between p-5">
      <div className="mb-2">
        <h3 className="text-base font-semibold text-white">Traffic</h3>
      </div>

      <div className="relative h-56 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={sources}
              dataKey="percentage"
              nameKey="source"
              cx="50%"
              cy="50%"
              innerRadius={56}
              outerRadius={86}
              paddingAngle={2}
              stroke="none"
              animationDuration={950}
            >
              {sources.map((s, idx) => (
                <Cell
                  key={s.source}
                  fill={REFERENCE_COLORS[idx % REFERENCE_COLORS.length]}
                />
              ))}
            </Pie>
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const item = payload[0].payload as TrafficSource;
                return (
                  <div className="rounded-xl border border-white/10 bg-[#0E1017] px-3 py-2 text-xs shadow-xl">
                    <p className="font-semibold text-white">{item.source}</p>
                    <p className="text-slate-300">
                      {item.percentage}% ({item.visits.toLocaleString()} visits)
                    </p>
                  </div>
                );
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-3 grid grid-cols-3 gap-2 pt-2">
        {topThree.map((s, idx) => (
          <div key={s.source} className="text-center">
            <p className="text-lg font-bold text-white">{Math.round(s.percentage)}%</p>
            <p className="mt-1 flex items-center justify-center gap-1.5 text-[11px] text-slate-400">
              <span
                className="h-2 w-2 rounded-full shrink-0"
                style={{ backgroundColor: REFERENCE_COLORS[idx % REFERENCE_COLORS.length] }}
              />
              <span className="truncate">{s.source}</span>
            </p>
          </div>
        ))}
      </div>
    </motion.div>
  );
};
