import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion } from "framer-motion";
import { Lock, Mail, ShieldCheck, Zap } from "lucide-react";
import { useAuth } from "../lib/auth";

const loginSchema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z.string().min(6, "Password must be at least 6 characters"),
  totp_code: z.string().optional(),
});

type LoginForm = z.infer<typeof loginSchema>;

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const [show2fa, setShow2fa] = useState(false);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "", totp_code: "" },
  });

  const onSubmit = async (values: LoginForm) => {
    setError("");
    try {
      await login(values.email, values.password, values.totp_code);
      navigate("/");
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Login failed";
      if (msg.toLowerCase().includes("2fa")) setShow2fa(true);
      setError(msg);
    }
  };

  const fillDemo = (email: string, password: string) => {
    setValue("email", email);
    setValue("password", password);
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#0B0F19] px-4">
      <div className="pointer-events-none absolute -left-32 -top-32 h-96 w-96 rounded-full bg-blue-600/15 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-32 -right-32 h-96 w-96 rounded-full bg-purple-600/15 blur-3xl" />

      <motion.div
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="nexora-card relative z-10 w-full max-w-md p-8"
      >
        <div className="mb-7 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 shadow-glowBlue">
            <Zap className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white">DRAVEN Admin</h1>
            <p className="text-xs text-slate-400">Sign in to manage your clothing brand</p>
          </div>
        </div>

        {error && (
          <div className="mb-4 rounded-xl border border-pink-500/30 bg-pink-500/10 px-3.5 py-2.5 text-xs text-pink-300">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">Email</label>
            <div className="relative">
              <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
              <input
                type="email"
                {...register("email")}
                placeholder="admin@nexora.io"
                className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
              />
            </div>
            {errors.email && <p className="mt-1 text-xs text-pink-400">{errors.email.message}</p>}
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">Password</label>
            <div className="relative">
              <Lock className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
              <input
                type="password"
                {...register("password")}
                placeholder="••••••••"
                className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
              />
            </div>
            {errors.password && <p className="mt-1 text-xs text-pink-400">{errors.password.message}</p>}
          </div>

          {show2fa && (
            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">2FA Code</label>
              <div className="relative">
                <ShieldCheck className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                <input
                  type="text"
                  {...register("totp_code")}
                  placeholder="6-digit code"
                  className="w-full rounded-xl border border-white/10 bg-[#0B0F19] py-2 pl-9 pr-3 text-sm text-white placeholder-slate-500 focus:border-blue-500 focus:outline-none"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full rounded-xl bg-gradient-to-r from-blue-500 to-purple-600 py-2.5 text-sm font-semibold text-white shadow-glowBlue transition hover:opacity-95 disabled:opacity-60"
          >
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-6 border-t border-white/[0.06] pt-4">
          <p className="mb-2 text-[11px] font-medium uppercase tracking-wider text-slate-500">
            Demo Credentials
          </p>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => fillDemo("admin@nexora.io", "Admin@1234")}
              className="rounded-lg border border-blue-500/30 bg-blue-500/10 py-1.5 text-xs font-medium text-blue-300 hover:bg-blue-500/20"
            >
              Admin
            </button>
            <button
              type="button"
              onClick={() => fillDemo("manager@nexora.io", "Manager@1234")}
              className="rounded-lg border border-purple-500/30 bg-purple-500/10 py-1.5 text-xs font-medium text-purple-300 hover:bg-purple-500/20"
            >
              Manager
            </button>
            <button
              type="button"
              onClick={() => fillDemo("support@nexora.io", "Support@1234")}
              className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 py-1.5 text-xs font-medium text-emerald-300 hover:bg-emerald-500/20"
            >
              Support
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  );
};
