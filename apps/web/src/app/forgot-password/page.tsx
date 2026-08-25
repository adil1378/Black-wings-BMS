"use client";

import Link from "next/link";
import { FormEvent, useMemo, useState } from "react";

import {
  getAuthConfigurationMessage,
  requestPasswordReset,
} from "@/lib/auth/auth-client";
import type { AuthActionResult } from "@/lib/auth/types";
import { AuthShell } from "@/components/black-wings-design";

export default function ForgotPasswordPage() {
  const authConfigMessage = useMemo(() => getAuthConfigurationMessage(), []);
  const [email, setEmail] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [result, setResult] = useState<AuthActionResult | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setResult(null);

    if (authConfigMessage) {
      setResult({ ok: false, message: authConfigMessage });
      return;
    }

    setIsSubmitting(true);
    const resetResult = await requestPasswordReset(email);
    setResult(resetResult);
    setIsSubmitting(false);
  }

  return (
    <AuthShell
      eyebrow="Account recovery"
      title="Reset your workspace access."
      subtitle="Request a secure reset link and return to your Black Wings command center."
    >
        <form className="space-y-4" onSubmit={handleSubmit}>
          {authConfigMessage && (
            <div className="rounded-2xl border border-[#8f5cff]/35 bg-[#8f5cff]/10 px-3 py-2 text-sm text-[#f1eaff]">
              {authConfigMessage}
            </div>
          )}

          <label className="block space-y-2 text-sm">
            <span className="text-zinc-300">Email</span>
            <input
              className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-zinc-100 outline-none transition focus:border-[#8f5cff]/70"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              required
            />
          </label>

          <button
            className="w-full rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
            type="submit"
            disabled={isSubmitting}
          >
            {isSubmitting ? "Sending..." : "Send reset link"}
          </button>

          {result && (
            <p className={`text-sm ${result.ok ? "text-emerald-200" : "text-rose-200"}`}>
              {result.message}
            </p>
          )}

          <div className="text-sm text-zinc-400">
            <Link className="hover:text-white" href="/login">
              Back to sign in
            </Link>
          </div>
        </form>
    </AuthShell>
  );
}

