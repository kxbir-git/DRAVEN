import React from "react";
import { motion } from "framer-motion";
import { CheckCircle2, Circle } from "lucide-react";
import type { TaskItem } from "../../types";
import { fadeSlideUp } from "../../lib/motion";

interface TasksWidgetProps {
  tasks: TaskItem[];
  onToggleTask?: (task: TaskItem) => void;
}

export const TasksWidget: React.FC<TasksWidgetProps> = ({ tasks, onToggleTask }) => {
  return (
    <motion.div variants={fadeSlideUp} className="nexora-card p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h3 className="text-base font-semibold text-white">Tasks</h3>
          <p className="text-xs text-slate-400">Team operational checklist</p>
        </div>
        <span className="rounded-full bg-blue-500/15 px-2.5 py-0.5 text-xs font-medium text-blue-400">
          {tasks.length} Active
        </span>
      </div>

      <div className="space-y-4">
        {tasks.map((task) => {
          const done = task.progress >= 100 || task.status === "Completed";
          return (
            <div
              key={task.id}
              className="rounded-xl border border-white/[0.05] bg-[#0B0F19]/60 p-3 transition hover:border-white/10"
            >
              <div className="flex items-center justify-between gap-2">
                <button
                  type="button"
                  onClick={() => onToggleTask?.(task)}
                  className="flex items-center gap-2.5 text-left"
                >
                  {done ? (
                    <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                  ) : (
                    <Circle className="h-4 w-4 shrink-0 text-slate-500 hover:text-blue-400" />
                  )}
                  <span
                    className={`text-xs font-medium ${
                      done ? "text-slate-400 line-through" : "text-slate-200"
                    }`}
                  >
                    {task.title}
                  </span>
                </button>
                <span className="text-xs font-semibold text-white">{task.progress}%</span>
              </div>

              <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-white/[0.06]">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${task.progress}%` }}
                  transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
                  className={`h-full rounded-full ${
                    done
                      ? "bg-emerald-500"
                      : task.progress >= 60
                      ? "bg-blue-500"
                      : task.progress >= 40
                      ? "bg-purple-500"
                      : "bg-pink-500"
                  }`}
                />
              </div>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
};
