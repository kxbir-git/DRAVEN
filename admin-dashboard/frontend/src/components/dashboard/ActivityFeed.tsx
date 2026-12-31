import React from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  RotateCcw,
  ShoppingBag,
  Star,
  Truck,
  UserPlus,
} from "lucide-react";
import type { ActivityItem } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

const ICON_MAP: Record<string, { icon: React.ElementType; bg: string; title: string }> = {
  new_order: { icon: ShoppingBag, bg: "bg-[#EC4899] text-white", title: "New Order Placed" },
  new_account: { icon: UserPlus, bg: "bg-[#8B5CF6] text-white", title: "Account Created" },
  order_shipped: { icon: Truck, bg: "bg-[#38BDF8] text-[#0E1017]", title: "Order Shipped" },
  refund_issued: { icon: RotateCcw, bg: "bg-[#FF6B6B] text-white", title: "Refund Issued" },
  new_review: { icon: Star, bg: "bg-[#A3E635] text-[#0E1017]", title: "New Review" },
};

export const ActivityFeed: React.FC<{ items: ActivityItem[]; liveConnected?: boolean }> = ({
  items,
}) => {
  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-5">
        <h3 className="text-base font-semibold text-white">Recent Activities</h3>
      </div>

      <div className="space-y-4">
        <AnimatePresence initial={false}>
          {items.slice(0, 4).map((item) => {
            const cfg = ICON_MAP[item.type] || ICON_MAP.new_order;
            const Icon = cfg.icon;
            const timeLabel = new Date(item.created_at).toLocaleTimeString("en-US", {
              hour: "2-digit",
              minute: "2-digit",
            });
            return (
              <motion.div
                key={item.id}
                initial={{ opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 12 }}
                transition={{ duration: 0.28 }}
                className="flex items-center gap-3.5"
              >
                <span className="w-14 shrink-0 text-[11px] text-slate-400">{timeLabel}</span>
                <div className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full ${cfg.bg}`}>
                  <Icon className="h-4 w-4" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-xs font-semibold text-white">{cfg.title}</p>
                  <p className="truncate text-[11px] text-slate-400">{item.message}</p>
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </motion.div>
  );
};
