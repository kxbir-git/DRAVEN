import React from "react";
import { motion } from "framer-motion";
import type { KpiCardData } from "../../types";
import { fadeSlideUp } from "../../lib/motion";
import { AnimatedCounter } from "../ui/AnimatedCounter";

const GRADIENT_THEMES: Record<
  string,
  { gradient: string; prefix?: string; suffix?: string; decimals: number }
> = {
  revenue: {
    gradient: "bg-gradient-to-br from-[#A78BFA] via-[#8B5CF6] to-[#7C3AED]",
    prefix: "$",
    decimals: 2,
  },
  orders: {
    gradient: "bg-gradient-to-br from-[#FF8585] via-[#FF6B6B] to-[#EE5253]",
    decimals: 0,
  },
  users: {
    gradient: "bg-gradient-to-br from-[#4FACFE] via-[#3B82F6] to-[#1D63ED]",
    decimals: 0,
  },
  conversion_rate: {
    gradient: "bg-gradient-to-br from-[#FFB169] via-[#FF9F43] to-[#F97316]",
    suffix: "%",
    decimals: 2,
  },
};

function buildSparklinePath(values: number[]): string {
  if (values.length < 2) return "M 0 28 L 100 10";
  const min = Math.min(...values);
  const max = Math.max(...values);
  const range = max - min || 1;
  return values
    .map((v, idx) => {
      const x = (idx / (values.length - 1)) * 100;
      const y = 30 - ((v - min) / range) * 24;
      return `${idx === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`;
    })
    .join(" ");
}

export const KpiCards: React.FC<{ kpis: KpiCardData[] }> = ({ kpis }) => {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {kpis.map((kpi) => {
        const cfg = GRADIENT_THEMES[kpi.key] || GRADIENT_THEMES.revenue;
        const path = buildSparklinePath(kpi.sparkline);

        return (
          <motion.div
            key={kpi.key}
            variants={fadeSlideUp}
            whileHover={{ y: -4, scale: 1.01, transition: { duration: 0.2 } }}
            className={`${cfg.gradient} rounded-2xl p-5 text-white shadow-lg`}
          >
            <div className="flex items-start justify-between gap-2">
              <p className="text-sm font-semibold text-white/95">{kpi.label}</p>
              <div className="text-right text-[11px] leading-tight text-white/85">
                <p>Growth</p>
                <p className="font-bold text-white">+{kpi.change_percent}%</p>
              </div>
            </div>

            <div className="mt-5 flex items-end justify-between gap-3">
              <div>
                <p className="text-[11px] text-white/80">Current Value</p>
                <h3 className="mt-0.5 text-xl font-bold tracking-tight text-white sm:text-2xl">
                  <AnimatedCounter
                    value={kpi.value}
                    prefix={cfg.prefix}
                    suffix={cfg.suffix}
                    decimals={cfg.decimals}
                  />
                </h3>
              </div>

              <svg viewBox="0 0 100 34" className="h-9 w-24 shrink-0 overflow-visible">
                <motion.path
                  d={path}
                  fill="none"
                  stroke="#FFFFFF"
                  strokeWidth="2.4"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeDasharray="300"
                  initial={{ strokeDashoffset: 300, opacity: 0.4 }}
                  animate={{ strokeDashoffset: 0, opacity: 1 }}
                  transition={{ duration: 1.0, ease: "easeOut" }}
                />
              </svg>
            </div>
          </motion.div>
        );
      })}
    </div>
  );
};
