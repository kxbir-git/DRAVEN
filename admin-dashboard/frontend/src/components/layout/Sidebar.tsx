import React from "react";
import { NavLink, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import {
  BarChart3,
  DollarSign,
  FileText,
  LayoutDashboard,
  LogOut,
  MessageSquare,
  Package,
  Settings,
  ShoppingCart,
  Users,
  X,
  Zap,
} from "lucide-react";
import { useAuth } from "../../lib/auth";

interface SidebarProps {
  unreadMessages?: number;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

const navItems = [
  { label: "Dashboard", path: "/", icon: LayoutDashboard },
  { label: "Analytics", path: "/analytics", icon: BarChart3 },
  { label: "Orders", path: "/orders", icon: ShoppingCart },
  { label: "Customers", path: "/customers", icon: Users },
  { label: "Products", path: "/products", icon: Package },
  { label: "Messages", path: "/messages", icon: MessageSquare, badgeKey: "messages" as const },
  { label: "Finance", path: "/finance", icon: DollarSign },
  { label: "Reports", path: "/reports", icon: FileText },
  { label: "Settings", path: "/settings", icon: Settings },
];

export const Sidebar: React.FC<SidebarProps> = ({
  unreadMessages = 8,
  mobileOpen,
  onCloseMobile,
}) => {
  const location = useLocation();
  const { logout } = useAuth();

  const content = (
    <div className="flex h-full w-64 flex-col justify-between border-r border-white/[0.05] bg-[#141620] px-4 py-6">
      <div>
        {/* Brand Logo */}
        <div className="mb-8 flex items-center justify-between px-2">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#A3E635] text-[#0E1017] shadow-[0_0_16px_rgba(163,230,53,0.4)]">
              <Zap className="h-5 w-5 fill-current" />
            </div>
            <span className="text-xl font-bold tracking-tight text-white">DRAVEN</span>
          </div>
          <button
            onClick={onCloseMobile}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-white/5 hover:text-white lg:hidden"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <p className="mb-3 px-3 text-[11px] font-medium uppercase tracking-wider text-slate-500">
          Menu
        </p>

        {/* Navigation */}
        <nav className="space-y-1.5">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive =
              item.path === "/"
                ? location.pathname === "/"
                : location.pathname.startsWith(item.path);

            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onCloseMobile}
                className={`relative flex items-center justify-between rounded-full px-4 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? "text-[#11131D] font-semibold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                {isActive && (
                  <motion.div
                    layoutId="sidebar-active-pill"
                    transition={{ type: "spring", stiffness: 380, damping: 30 }}
                    className="absolute inset-0 rounded-full bg-white shadow-lg"
                  />
                )}
                <span className="relative z-10 flex items-center gap-3">
                  <Icon
                    className={`h-4 w-4 ${
                      isActive ? "text-[#11131D]" : "text-slate-400"
                    }`}
                  />
                  {item.label}
                </span>
                {item.badgeKey === "messages" && unreadMessages > 0 && (
                  <span
                    className={`relative z-10 rounded-full px-2 py-0.5 text-[11px] font-bold ${
                      isActive
                        ? "bg-[#11131D] text-white"
                        : "bg-pink-500/20 text-pink-400"
                    }`}
                  >
                    {unreadMessages}
                  </span>
                )}
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* Bottom Logout */}
      <button
        type="button"
        onClick={logout}
        className="flex items-center gap-3 rounded-full px-4 py-2.5 text-sm font-medium text-slate-400 transition hover:bg-white/5 hover:text-white"
      >
        <LogOut className="h-4 w-4" />
        <span>Logout</span>
      </button>
    </div>
  );

  return (
    <>
      <aside className="hidden lg:block lg:shrink-0">{content}</aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-black/70 backdrop-blur-sm"
            onClick={onCloseMobile}
          />
          <motion.aside
            initial={{ x: -260 }}
            animate={{ x: 0 }}
            exit={{ x: -260 }}
            transition={{ type: "spring", damping: 28, stiffness: 320 }}
            className="relative z-10 h-full"
          >
            {content}
          </motion.aside>
        </div>
      )}
    </>
  );
};
