import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Eye, Search, X } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useAuth } from "../lib/auth";
import { modalSpring } from "../lib/motion";
import type { OrderDetail, PaginatedOrders } from "../types";

const STATUSES = ["All", "Completed", "Processing", "Shipped", "Cancelled", "Refunded"];

export const OrdersPage: React.FC = () => {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("All");
  const [page, setPage] = useState(1);
  const [selectedOrderId, setSelectedOrderId] = useState<number | null>(null);

  const canEdit = user?.role === "Admin" || user?.role === "Manager";

  const { data, isLoading } = useQuery({
    queryKey: ["orders", search, status, page],
    queryFn: () =>
      apiFetch<PaginatedOrders>(
        `/orders?search=${encodeURIComponent(search)}&status=${encodeURIComponent(status)}&page=${page}&page_size=8`
      ),
  });

  const { data: orderDetail } = useQuery({
    queryKey: ["order-detail", selectedOrderId],
    queryFn: () => apiFetch<OrderDetail>(`/orders/${selectedOrderId}`),
    enabled: selectedOrderId !== null,
  });

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, nextStatus }: { id: number; nextStatus: string }) =>
      apiFetch(`/orders/${id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: nextStatus }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["orders"] });
      queryClient.invalidateQueries({ queryKey: ["order-detail", selectedOrderId] });
      queryClient.invalidateQueries({ queryKey: ["recent-orders"] });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Orders</h1>
        <p className="mt-1 text-sm text-slate-400">Search, filter, and manage store orders</p>
      </div>

      <div className="nexora-card p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="relative w-full sm:w-72">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
            <input
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Search order # or customer..."
              className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
            />
          </div>

          <div className="flex flex-wrap gap-1.5">
            {STATUSES.map((st) => (
              <button
                key={st}
                onClick={() => {
                  setStatus(st);
                  setPage(1);
                }}
                className={`rounded-xl px-3 py-1.5 text-xs font-medium transition ${
                  status === st
                    ? "bg-blue-500/20 text-blue-300 ring-1 ring-blue-500/40"
                    : "bg-[#0B0F19] text-slate-400 hover:text-white"
                }`}
              >
                {st}
              </button>
            ))}
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-white/[0.06] text-slate-400">
                <th className="pb-3 font-medium">Order ID</th>
                <th className="pb-3 font-medium">Customer</th>
                <th className="pb-3 font-medium">Date</th>
                <th className="pb-3 font-medium">Amount</th>
                <th className="pb-3 font-medium">Status</th>
                <th className="pb-3 text-right font-medium">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.04]">
              {isLoading ? (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    Loading orders...
                  </td>
                </tr>
              ) : (
                data?.items.map((o) => (
                  <tr key={o.id} className="hover:bg-white/[0.03]">
                    <td className="py-3 font-semibold text-white">{o.order_number}</td>
                    <td className="py-3 text-slate-200">{o.customer_name}</td>
                    <td className="py-3 text-slate-400">
                      {new Date(o.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3 font-semibold text-white">${o.amount.toFixed(2)}</td>
                    <td className="py-3">
                      {canEdit ? (
                        <select
                          value={o.status}
                          onChange={(e) =>
                            updateStatusMutation.mutate({ id: o.id, nextStatus: e.target.value })
                          }
                          className="rounded-lg border border-white/10 bg-[#0B0F19] px-2 py-1 text-xs text-slate-200 focus:border-blue-500 focus:outline-none"
                        >
                          {STATUSES.filter((s) => s !== "All").map((s) => (
                            <option key={s} value={s}>
                              {s}
                            </option>
                          ))}
                        </select>
                      ) : (
                        <span className="text-slate-300">{o.status}</span>
                      )}
                    </td>
                    <td className="py-3 text-right">
                      <button
                        onClick={() => setSelectedOrderId(o.id)}
                        className="inline-flex rounded-lg p-1.5 text-slate-400 hover:bg-blue-500/15 hover:text-blue-400"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {data && (
          <div className="flex items-center justify-between pt-2 text-xs text-slate-400">
            <span>
              Showing {data.items.length} of {data.total} orders
            </span>
            <div className="flex gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
                className="rounded-lg border border-white/10 px-3 py-1 disabled:opacity-40"
              >
                Prev
              </button>
              <button
                disabled={page * data.page_size >= data.total}
                onClick={() => setPage((p) => p + 1)}
                className="rounded-lg border border-white/10 px-3 py-1 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Order Detail Modal */}
      <AnimatePresence>
        {selectedOrderId !== null && orderDetail && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
            <motion.div
              variants={modalSpring}
              initial="hidden"
              animate="show"
              exit="exit"
              className="nexora-card w-full max-w-lg p-6"
            >
              <div className="flex items-center justify-between border-b border-white/[0.06] pb-3">
                <h3 className="text-lg font-bold text-white">{orderDetail.order_number}</h3>
                <button
                  onClick={() => setSelectedOrderId(null)}
                  className="rounded-lg p-1 text-slate-400 hover:text-white"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
              <div className="mt-4 space-y-3 text-sm">
                <p className="text-slate-300">
                  Customer: <strong className="text-white">{orderDetail.customer_name}</strong> (
                  {orderDetail.customer_email})
                </p>
                <p className="text-slate-300">
                  Status: <strong className="text-blue-400">{orderDetail.status}</strong>
                </p>
                <div className="rounded-xl border border-white/[0.06] bg-[#0B0F19] p-3">
                  <p className="mb-2 text-xs font-semibold uppercase text-slate-400">Items</p>
                  {orderDetail.items.map((item) => (
                    <div key={item.id} className="flex justify-between py-1 text-xs">
                      <span className="text-slate-200">
                        {item.product_name} × {item.quantity}
                      </span>
                      <span className="font-semibold text-white">${item.price.toFixed(2)}</span>
                    </div>
                  ))}
                </div>
                <div className="flex justify-between border-t border-white/[0.06] pt-3 text-base font-bold text-white">
                  <span>Total</span>
                  <span>${orderDetail.amount.toFixed(2)}</span>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};
