import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "../lib/api";
import { useAuth } from "../lib/auth";
import type { AuditLogItem, StoreSetting, User } from "../types";

export const SettingsPage: React.FC = () => {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const isAdmin = user?.role === "Admin";

  const { data: settings } = useQuery({
    queryKey: ["store-settings"],
    queryFn: () => apiFetch<StoreSetting>("/settings"),
  });

  const { data: users } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => apiFetch<User[]>("/users"),
    enabled: user?.role === "Admin" || user?.role === "Manager",
  });

  const { data: auditLogs } = useQuery({
    queryKey: ["audit-logs"],
    queryFn: () => apiFetch<AuditLogItem[]>("/audit-logs"),
    enabled: isAdmin,
  });

  const [storeName, setStoreName] = useState("");
  const [supportEmail, setSupportEmail] = useState("");
  const [savedMsg, setSavedMsg] = useState("");

  useEffect(() => {
    if (settings) {
      setStoreName(settings.store_name);
      setSupportEmail(settings.support_email);
    }
  }, [settings]);

  const saveMutation = useMutation({
    mutationFn: () =>
      apiFetch<StoreSetting>("/settings", {
        method: "PATCH",
        body: JSON.stringify({ store_name: storeName, support_email: supportEmail }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["store-settings"] });
      setSavedMsg("Settings saved.");
      setTimeout(() => setSavedMsg(""), 3000);
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Settings</h1>
        <p className="mt-1 text-sm text-slate-400">Store configuration, team roles, and audit log</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="nexora-card p-6 space-y-4">
          <h3 className="text-base font-semibold text-white">Store Settings</h3>
          <div className="space-y-3">
            <div>
              <label className="mb-1 block text-xs text-slate-400">Store Name</label>
              <input
                disabled={!isAdmin}
                value={storeName}
                onChange={(e) => setStoreName(e.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white disabled:opacity-60"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-slate-400">Support Email</label>
              <input
                disabled={!isAdmin}
                value={supportEmail}
                onChange={(e) => setSupportEmail(e.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white disabled:opacity-60"
              />
            </div>
          </div>
          {isAdmin && (
            <div className="flex items-center gap-3">
              <button
                onClick={() => saveMutation.mutate()}
                className="rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 px-4 py-2 text-xs font-semibold text-white"
              >
                Save Changes
              </button>
              {savedMsg && <span className="text-xs text-emerald-400">{savedMsg}</span>}
            </div>
          )}
        </div>

        <div className="nexora-card p-6 space-y-4">
          <h3 className="text-base font-semibold text-white">Team & Roles</h3>
          <div className="space-y-2.5">
            {users?.map((u) => (
              <div
                key={u.id}
                className="flex items-center justify-between rounded-xl border border-white/[0.06] bg-[#0B0F19] px-3.5 py-2.5 text-xs"
              >
                <div>
                  <p className="font-semibold text-white">{u.name}</p>
                  <p className="text-slate-400">{u.email}</p>
                </div>
                <span className="rounded-full bg-purple-500/15 px-2.5 py-0.5 font-medium text-purple-300">
                  {u.role}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {isAdmin && auditLogs && (
        <div className="nexora-card p-6">
          <h3 className="mb-4 text-base font-semibold text-white">Audit Log</h3>
          <div className="max-h-64 overflow-y-auto space-y-2 text-xs">
            {auditLogs.map((log) => (
              <div
                key={log.id}
                className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-white/[0.04] bg-[#0B0F19] px-3.5 py-2"
              >
                <span className="text-slate-200">
                  <strong className="text-blue-400">{log.action}</strong> on {log.target} by{" "}
                  {log.actor_email}
                </span>
                <span className="text-slate-500">{new Date(log.created_at).toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
