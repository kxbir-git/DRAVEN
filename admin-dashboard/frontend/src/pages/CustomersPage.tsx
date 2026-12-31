import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useQuery } from "@tanstack/react-query";
import { Search, X } from "lucide-react";
import { apiFetch } from "../lib/api";
import { modalSpring } from "../lib/motion";
import type { Customer, CustomerDetail } from "../types";

export const CustomersPage: React.FC = () => {
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const { data: customers } = useQuery({
    queryKey: ["customers", search],
    queryFn: () => apiFetch<Customer[]>(`/customers?search=${encodeURIComponent(search)}`),
  });

  const { data: detail } = useQuery({
    queryKey: ["customer-detail", selectedId],
    queryFn: () => apiFetch<CustomerDetail>(`/customers/${selectedId}`),
    enabled: selectedId !== null,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Customers</h1>
        <p className="mt-1 text-sm text-slate-400">Customer directory and lifetime order history</p>
      </div>

      <div className="nexora-card p-5 space-y-4">
        <div className="relative w-full sm:w-72">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search customers..."
            className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
          />
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {customers?.map((c) => (
            <motion.button
              key={c.id}
              whileHover={{ y: -3 }}
              onClick={() => setSelectedId(c.id)}
              className="rounded-2xl border border-white/[0.06] bg-[#0B0F19]/80 p-4 text-left transition hover:border-blue-500/40"
            >
              <div className="flex items-center gap-3">
                <img
                  src={c.avatar || `https://api.dicebear.com/9.x/avataaars/svg?seed=${c.name}`}
                  alt={c.name}
                  className="h-10 w-10 rounded-xl bg-slate-800"
                />
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-white">{c.name}</p>
                  <p className="truncate text-xs text-slate-400">{c.email}</p>
                </div>
              </div>
              <div className="mt-4 flex items-center justify-between border-t border-white/[0.06] pt-3 text-xs">
                <span className="text-slate-400">{c.orders_count} orders</span>
                <span className="font-semibold text-emerald-400">${c.total_spent.toFixed(2)}</span>
              </div>
            </motion.button>
          ))}
        </div>
      </div>

      <AnimatePresence>
        {selectedId !== null && detail && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
            <motion.div
              variants={modalSpring}
              initial="hidden"
              animate="show"
              exit="exit"
              className="nexora-card w-full max-w-lg p-6"
            >
              <div className="flex items-center justify-between border-b border-white/[0.06] pb-3">
                <div>
                  <h3 className="text-lg font-bold text-white">{detail.name}</h3>
                  <p className="text-xs text-slate-400">{detail.email}</p>
                </div>
                <button onClick={() => setSelectedId(null)} className="text-slate-400 hover:text-white">
                  <X className="h-5 w-5" />
                </button>
              </div>
              <div className="mt-4 max-h-72 space-y-2 overflow-y-auto">
                {detail.orders.map((o) => (
                  <div
                    key={o.id}
                    className="flex items-center justify-between rounded-xl border border-white/[0.05] bg-[#0B0F19] px-3 py-2.5 text-xs"
                  >
                    <div>
                      <p className="font-semibold text-white">{o.order_number}</p>
                      <p className="text-slate-400">{new Date(o.created_at).toLocaleDateString()}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-white">${o.amount.toFixed(2)}</p>
                      <p className="text-blue-400">{o.status}</p>
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};
