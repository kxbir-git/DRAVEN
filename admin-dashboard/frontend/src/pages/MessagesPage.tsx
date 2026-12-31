import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Mail, MailOpen } from "lucide-react";
import { apiFetch } from "../lib/api";
import type { MessageItem } from "../types";

export const MessagesPage: React.FC = () => {
  const queryClient = useQueryClient();
  const { data: messages } = useQuery({
    queryKey: ["messages"],
    queryFn: () => apiFetch<MessageItem[]>("/messages"),
  });

  const markReadMutation = useMutation({
    mutationFn: (id: number) => apiFetch(`/messages/${id}/read`, { method: "PATCH" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["messages"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-summary"] });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Messages</h1>
        <p className="mt-1 text-sm text-slate-400">Customer inquiries and support threads</p>
      </div>

      <div className="nexora-card divide-y divide-white/[0.06]">
        {messages?.map((m) => (
          <div key={m.id} className="flex flex-wrap items-start justify-between gap-4 p-5">
            <div className="flex items-start gap-3">
              <div
                className={`mt-0.5 flex h-9 w-9 items-center justify-center rounded-xl ${
                  m.is_read ? "bg-slate-800 text-slate-400" : "bg-pink-500/15 text-pink-400"
                }`}
              >
                {m.is_read ? <MailOpen className="h-4 w-4" /> : <Mail className="h-4 w-4" />}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h4 className="text-sm font-semibold text-white">{m.subject}</h4>
                  {!m.is_read && (
                    <span className="rounded-full bg-pink-500/20 px-2 py-0.5 text-[10px] font-semibold text-pink-300">
                      Unread
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-400">
                  {m.sender_name} ({m.sender_email})
                </p>
                <p className="mt-2 text-xs text-slate-300">{m.body}</p>
              </div>
            </div>

            {!m.is_read && (
              <button
                onClick={() => markReadMutation.mutate(m.id)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-blue-500/40"
              >
                <Check className="h-3.5 w-3.5 text-emerald-400" />
                Mark Read
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
