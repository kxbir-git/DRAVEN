import React from "react";
import { motion } from "framer-motion";
import type { Category } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

export const TopCategories: React.FC<{ categories: Category[] }> = ({ categories }) => {
  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4">
        <h3 className="text-base font-semibold text-white">Top Categories</h3>
        <p className="text-xs text-slate-400">Revenue share by product category</p>
      </div>

      <div className="space-y-4">
        {categories.map((cat, idx) => (
          <div key={cat.id} className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-slate-200">{cat.name}</span>
              <span className="text-slate-400">
                <strong className="text-white">${cat.revenue.toLocaleString()}</strong>{" "}
                <span className="ml-1 text-[11px]">({cat.percentage}%)</span>
              </span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-white/[0.06]">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${cat.percentage}%` }}
                transition={{ duration: 0.85, delay: idx * 0.08, ease: [0.22, 1, 0.36, 1] }}
                className="h-full rounded-full"
                style={{ backgroundColor: cat.color }}
              />
            </div>
          </div>
        ))}
      </div>
    </motion.div>
  );
};
