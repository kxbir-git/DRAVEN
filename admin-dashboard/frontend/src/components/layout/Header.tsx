import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { Bell, Menu, Search } from "lucide-react";
import { useAuth } from "../../lib/auth";
import { modalSpring } from "../../lib/motion";

interface HeaderProps {
  onOpenMobileMenu: () => void;
  notificationsCount?: number;
  unreadMessages?: number;
  dateRange: string;
  onDateRangeChange: (range: string) => void;
}

const QUICK_ROUTES = [
  { label: "Dashboard Overview", path: "/" },
  { label: "Orders Management", path: "/orders" },
  { label: "Customers Directory", path: "/customers" },
  { label: "Products Catalog", path: "/products" },
  { label: "Analytics & Traffic", path: "/analytics" },
  { label: "Finance & Payouts", path: "/finance" },
  { label: "Reports & CSV Export", path: "/reports" },
  { label: "Settings & Roles", path: "/settings" },
];

export const Header: React.FC<HeaderProps> = ({
  onOpenMobileMenu,
  notificationsCount = 12,
}) => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((prev) => !prev);
      }
      if (e.key === "Escape") {
        setSearchOpen(false);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  const filteredRoutes = QUICK_ROUTES.filter((r) =>
    r.label.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const firstName = user?.name?.split(" ")[0] || "John";

  return (
    <>
      <header className="sticky top-0 z-30 flex h-20 items-center justify-between bg-[#0E1017]/90 px-4 backdrop-blur-md lg:px-7">
        <div className="flex items-center gap-3">
          <button
            onClick={onOpenMobileMenu}
            className="rounded-xl border border-white/10 bg-[#161822] p-2 text-slate-300 hover:text-white lg:hidden"
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" />
          </button>

          <h1 className="text-xl font-bold tracking-tight text-white sm:text-2xl">
            Welcome {firstName}!
          </h1>
        </div>

        <div className="flex items-center gap-3 sm:gap-4">
          {/* Pill Search Bar */}
          <button
            type="button"
            onClick={() => setSearchOpen(true)}
            className="hidden sm:flex w-64 md:w-72 items-center gap-2.5 rounded-full border border-white/[0.08] bg-[#161822] px-4 py-2 text-left text-xs text-slate-400 transition hover:border-white/20"
          >
            <Search className="h-4 w-4 text-slate-400" />
            <span className="truncate">Search your items...</span>
          </button>

          <button
            type="button"
            onClick={() => setSearchOpen(true)}
            className="rounded-full border border-white/[0.08] bg-[#161822] p-2.5 text-slate-300 sm:hidden"
            aria-label="Search"
          >
            <Search className="h-4 w-4" />
          </button>

          {/* Notification Bell */}
          <button
            type="button"
            onClick={() => navigate("/")}
            className="relative rounded-full border border-white/[0.08] bg-[#161822] p-2.5 text-slate-300 transition hover:text-white"
            aria-label="Notifications"
          >
            <Bell className="h-4 w-4" />
            {notificationsCount > 0 && (
              <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-[#FF6B6B]" />
            )}
          </button>

          {/* Avatar */}
          <img
            src={user?.avatar || "https://api.dicebear.com/9.x/avataaars/svg?seed=JohnDoe"}
            alt={user?.name || "Admin"}
            className="h-10 w-10 rounded-full border-2 border-white/15 bg-[#161822] object-cover"
          />
        </div>
      </header>

      {/* Search Modal */}
      <AnimatePresence>
        {searchOpen && (
          <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/70 pt-24 px-4 backdrop-blur-sm">
            <motion.div
              variants={modalSpring}
              initial="hidden"
              animate="show"
              exit="exit"
              className="w-full max-w-lg overflow-hidden rounded-2xl border border-white/10 bg-[#161822] shadow-2xl"
            >
              <div className="flex items-center gap-3 border-b border-white/[0.06] px-4 py-3">
                <Search className="h-4 w-4 text-[#A3E635]" />
                <input
                  autoFocus
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Jump to page or search orders, products..."
                  className="w-full bg-transparent text-sm text-white placeholder-slate-500 focus:outline-none"
                />
                <button
                  onClick={() => setSearchOpen(false)}
                  className="rounded-md border border-white/10 px-2 py-0.5 text-xs text-slate-400"
                >
                  ESC
                </button>
              </div>
              <div className="max-h-72 overflow-y-auto p-2">
                {filteredRoutes.map((route) => (
                  <button
                    key={route.path}
                    onClick={() => {
                      navigate(route.path);
                      setSearchOpen(false);
                      setSearchQuery("");
                    }}
                    className="flex w-full items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm text-slate-300 transition hover:bg-white/10 hover:text-white"
                  >
                    <span>{route.label}</span>
                    <span className="text-xs text-slate-500">{route.path}</span>
                  </button>
                ))}
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
};
