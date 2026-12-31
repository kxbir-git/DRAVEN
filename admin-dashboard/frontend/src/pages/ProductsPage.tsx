import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Search, Trash2, X } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useAuth } from "../lib/auth";
import { modalSpring } from "../lib/motion";
import type { Category, Product } from "../types";

export const ProductsPage: React.FC = () => {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [name, setName] = useState("");
  const [price, setPrice] = useState("99");
  const [stock, setStock] = useState("25");
  const [categoryId, setCategoryId] = useState<string>("");

  const canManage = user?.role === "Admin" || user?.role === "Manager";
  const isAdmin = user?.role === "Admin";

  const { data: products } = useQuery({
    queryKey: ["products", search],
    queryFn: () => apiFetch<Product[]>(`/products?search=${encodeURIComponent(search)}`),
  });

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: () => apiFetch<Category[]>("/categories"),
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiFetch("/products", {
        method: "POST",
        body: JSON.stringify({
          name,
          price: Number(price),
          stock: Number(stock),
          category_id: categoryId ? Number(categoryId) : null,
          status: Number(stock) > 0 ? "Active" : "Out of Stock",
        }),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
      setModalOpen(false);
      setName("");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiFetch(`/products/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["products"] }),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-white">Products</h1>
          <p className="mt-1 text-sm text-slate-400">Manage catalog inventory, pricing, and stock</p>
        </div>
        {canManage && (
          <button
            onClick={() => setModalOpen(true)}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 px-4 py-2 text-xs font-semibold text-white shadow-glowBlue"
          >
            <Plus className="h-4 w-4" />
            Add Product
          </button>
        )}
      </div>

      <div className="nexora-card p-5 space-y-4">
        <div className="relative w-full sm:w-72">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search products..."
            className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
          />
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {products?.map((p) => (
            <motion.div
              key={p.id}
              whileHover={{ y: -3 }}
              className="rounded-2xl border border-white/[0.06] bg-[#0B0F19]/80 p-4"
            >
              <img
                src={p.image_url || "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=200"}
                alt={p.name}
                className="mb-3 h-36 w-full rounded-xl object-cover bg-slate-900"
              />
              <p className="text-[11px] font-medium text-purple-400">{p.category_name || "General"}</p>
              <h4 className="mt-0.5 truncate text-sm font-semibold text-white">{p.name}</h4>
              <div className="mt-3 flex items-center justify-between text-xs">
                <span className="font-bold text-white">${p.price.toFixed(2)}</span>
                <span className={p.stock > 0 ? "text-emerald-400" : "text-pink-400"}>
                  {p.stock > 0 ? `${p.stock} in stock` : "Out of Stock"}
                </span>
              </div>
              {isAdmin && (
                <button
                  onClick={() => deleteMutation.mutate(p.id)}
                  className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-lg border border-pink-500/20 py-1.5 text-xs text-pink-400 hover:bg-pink-500/10"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Remove
                </button>
              )}
            </motion.div>
          ))}
        </div>
      </div>

      <AnimatePresence>
        {modalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
            <motion.div
              variants={modalSpring}
              initial="hidden"
              animate="show"
              exit="exit"
              className="nexora-card w-full max-w-md p-6"
            >
              <div className="flex items-center justify-between border-b border-white/[0.06] pb-3">
                <h3 className="text-base font-bold text-white">New Product</h3>
                <button onClick={() => setModalOpen(false)} className="text-slate-400 hover:text-white">
                  <X className="h-5 w-5" />
                </button>
              </div>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  createMutation.mutate();
                }}
                className="mt-4 space-y-3"
              >
                <input
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Product Name"
                  className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white"
                />
                <select
                  value={categoryId}
                  onChange={(e) => setCategoryId(e.target.value)}
                  className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white"
                >
                  <option value="">Select Category</option>
                  {categories?.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
                <div className="grid grid-cols-2 gap-3">
                  <input
                    required
                    type="number"
                    step="0.01"
                    value={price}
                    onChange={(e) => setPrice(e.target.value)}
                    placeholder="Price"
                    className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white"
                  />
                  <input
                    required
                    type="number"
                    value={stock}
                    onChange={(e) => setStock(e.target.value)}
                    placeholder="Stock"
                    className="w-full rounded-xl border border-white/10 bg-[#0B0F19] px-3 py-2 text-sm text-white"
                  />
                </div>
                <button
                  type="submit"
                  className="w-full rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 py-2.5 text-sm font-semibold text-white"
                >
                  Create Product
                </button>
              </form>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};
