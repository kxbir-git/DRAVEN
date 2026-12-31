import React from "react";
import { motion } from "framer-motion";
import { Calendar as CalendarIcon, Clock } from "lucide-react";
import type { ScheduleEvent } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

const DAYS = ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"];
// June 2024 starts on Saturday (offset 6) and has 30 days
const JUNE_2024_OFFSET = 6;
const JUNE_2024_DAYS = Array.from({ length: 30 }, (_, i) => i + 1);

export const UpcomingSchedule: React.FC<{ events: ScheduleEvent[] }> = ({ events }) => {
  const eventDays = new Set(
    events.map((e) => new Date(e.start_time).getUTCDate())
  );

  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">Upcoming Schedule</h3>
          <p className="text-xs text-slate-400">June 2024</p>
        </div>
        <CalendarIcon className="h-4 w-4 text-purple-400" />
      </div>

      {/* Mini Calendar */}
      <div className="mb-4 rounded-xl border border-white/[0.06] bg-[#0B0F19] p-3">
        <div className="grid grid-cols-7 gap-1 text-center text-[10px] font-medium text-slate-500">
          {DAYS.map((d) => (
            <span key={d} className="py-1">
              {d}
            </span>
          ))}
        </div>
        <div className="mt-1 grid grid-cols-7 gap-1 text-center text-xs">
          {Array.from({ length: JUNE_2024_OFFSET }).map((_, i) => (
            <span key={`empty-${i}`} />
          ))}
          {JUNE_2024_DAYS.map((day) => {
            const hasEvent = eventDays.has(day);
            const isToday = day === 10;
            return (
              <div
                key={day}
                className={`relative flex h-7 items-center justify-center rounded-lg text-[11px] font-medium transition ${
                  isToday
                    ? "bg-blue-500 text-white shadow-glowBlue"
                    : hasEvent
                    ? "bg-purple-500/20 text-purple-300 ring-1 ring-purple-500/40"
                    : "text-slate-400 hover:bg-white/5"
                }`}
              >
                {day}
              </div>
            );
          })}
        </div>
      </div>

      {/* Events List */}
      <div className="space-y-2.5">
        {events.slice(0, 4).map((ev) => (
          <div
            key={ev.id}
            className="flex items-center justify-between rounded-xl border border-white/[0.05] bg-[#0B0F19]/60 px-3 py-2.5"
          >
            <div className="flex items-center gap-2.5">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: ev.color }}
              />
              <div>
                <p className="text-xs font-medium text-white">{ev.title}</p>
                <p className="text-[11px] text-slate-400">
                  {new Date(ev.start_time).toLocaleDateString("en-US", {
                    month: "short",
                    day: "numeric",
                    timeZone: "UTC",
                  })}
                </p>
              </div>
            </div>
            <span className="flex items-center gap-1 text-[11px] text-slate-400">
              <Clock className="h-3 w-3" />
              {new Date(ev.start_time).toLocaleTimeString("en-US", {
                hour: "2-digit",
                minute: "2-digit",
                timeZone: "UTC",
              })}
            </span>
          </div>
        ))}
      </div>
    </motion.div>
  );
};
