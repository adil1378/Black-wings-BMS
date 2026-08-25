"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import Link from "next/link";

import {
  AppShell,
  CommandCoreVisual,
  StatusBadge,
  SurfaceCard,
} from "@/components/black-wings-design";
import {
  getCurrentWorkspaceContext,
  updateCurrentWorkspaceSetup,
} from "@/lib/api/context";
import { getCurrentAccessToken } from "@/lib/auth/auth-client";
import { readWorkspacePreference } from "@/lib/dashboard/workspace-preference";

const initialForm = {
  businessName: "",
  businessType: "service",
  industry: "",
  teamSize: "1-5",
  location: "",
};

export default function OnboardingPage() {
  const [form, setForm] = useState(initialForm);
  const [message, setMessage] = useState<{
    tone: "success" | "error";
    text: string;
  } | null>(null);
  const [isLoadingSetup, setIsLoadingSetup] = useState(true);
  const [isLoginRequired, setIsLoginRequired] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  const loadExistingSetup = useCallback(async () => {
    setIsLoadingSetup(true);
    setIsLoginRequired(false);

    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setIsLoginRequired(true);
      setIsLoadingSetup(false);
      return;
    }

    const result = await getCurrentWorkspaceContext({
      token: accessToken,
      workspaceId: readWorkspacePreference() ?? undefined,
    });

    if (result.ok) {
      setForm({
        businessName: result.data.setup.name ?? "",
        businessType: result.data.setup.business_type ?? "service",
        industry: result.data.setup.industry ?? "",
        teamSize: result.data.setup.team_size ?? "1-5",
        location: result.data.setup.location ?? "",
      });
    }

    setIsLoadingSetup(false);
  }, []);

  useEffect(() => {
    void loadExistingSetup();
  }, [loadExistingSetup]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage(null);

    const businessName = form.businessName.trim();
    if (!businessName) {
      setMessage({
        tone: "error",
        text: "Business name is required before saving setup.",
      });
      return;
    }

    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setMessage({
        tone: "error",
        text: "Sign in before saving business setup.",
      });
      return;
    }

    setIsSaving(true);
    const result = await updateCurrentWorkspaceSetup({
      token: accessToken,
      workspaceId: readWorkspacePreference() ?? undefined,
      setup: {
        name: businessName,
        business_type: form.businessType.trim() || null,
        industry: form.industry.trim() || null,
        team_size: form.teamSize.trim() || null,
        location: form.location.trim() || null,
      },
    });
    setIsSaving(false);

    if (!result.ok) {
      setMessage({
        tone: "error",
        text:
          result.code === "network_error"
            ? "Workspace service is unavailable right now."
            : result.message,
      });
      return;
    }

    setMessage({
      tone: "success",
      text: "Business setup saved.",
    });
  }

  return (
    <AppShell
      mode="setup"
      status={<StatusBadge tone="neutral">Business setup</StatusBadge>}
    >
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_30%,rgba(143,92,255,0.22),transparent_25%),linear-gradient(180deg,#020202_0%,#000_100%)]" />
        <div className="relative mx-auto grid max-w-7xl items-center gap-10 px-5 py-16 lg:grid-cols-[0.9fr_1.1fr] lg:px-8">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.28em] text-[#b79cff]">
              Business Profile
            </p>
            <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-[-0.045em] sm:text-6xl">
              Set up your business command center.
            </h1>
            <p className="mt-5 max-w-xl text-sm leading-6 text-zinc-400">
              Capture the basics for your current verified workspace.
            </p>
          </div>
          <CommandCoreVisual compact />
        </div>
      </section>
      <section className="border-t border-white/10 bg-black px-5 py-12 lg:px-8">
        <div className="mx-auto max-w-3xl">
          <SurfaceCard>
            {isLoginRequired ? (
              <div className="space-y-4">
                <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#b79cff]">
                  Sign in required
                </p>
                <h2 className="text-2xl font-semibold tracking-[-0.03em] text-white">
                  Sign in to continue setup.
                </h2>
                <p className="text-sm leading-6 text-zinc-400">
                  Business details are saved only for a verified workspace.
                </p>
                <Link
                  className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                  href="/login"
                >
                  Sign in
                </Link>
              </div>
            ) : (
            <form className="grid gap-4" onSubmit={handleSubmit}>
              {isLoadingSetup && (
                <div className="rounded-2xl border border-white/10 bg-white/[0.04] px-4 py-3 text-xs text-zinc-300">
                  Loading saved setup...
                </div>
              )}
              <label className="space-y-2 text-xs text-zinc-400">
                <span>Business name</span>
                <input
                  className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                  onChange={(event) =>
                    setForm({ ...form, businessName: event.target.value })
                  }
                  value={form.businessName}
                />
              </label>
              <div className="grid gap-4 md:grid-cols-2">
                <label className="space-y-2 text-xs text-zinc-400">
                  <span>Business type</span>
                  <select
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) =>
                      setForm({ ...form, businessType: event.target.value })
                    }
                    value={form.businessType}
                  >
                    <option value="service">Service</option>
                    <option value="product">Product</option>
                    <option value="hybrid">Hybrid</option>
                    <option value="agency">Agency</option>
                  </select>
                </label>
                <label className="space-y-2 text-xs text-zinc-400">
                  <span>Industry</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) =>
                      setForm({ ...form, industry: event.target.value })
                    }
                    value={form.industry}
                  />
                </label>
                <label className="space-y-2 text-xs text-zinc-400">
                  <span>Team size</span>
                  <select
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) =>
                      setForm({ ...form, teamSize: event.target.value })
                    }
                    value={form.teamSize}
                  >
                    <option value="1-5">1-5</option>
                    <option value="6-20">6-20</option>
                    <option value="21-100">21-100</option>
                    <option value="100+">100+</option>
                  </select>
                </label>
                <label className="space-y-2 text-xs text-zinc-400">
                  <span>Location</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) =>
                      setForm({ ...form, location: event.target.value })
                    }
                    value={form.location}
                  />
                </label>
              </div>
              <button
                className="mt-2 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={isSaving || isLoadingSetup}
                type="submit"
              >
                {isSaving ? "Saving..." : "Save setup draft"}
              </button>
              {message && (
                <div
                  className={`rounded-2xl border px-4 py-3 text-xs ${
                    message.tone === "success"
                      ? "border-[#8f5cff]/35 bg-[#8f5cff]/10 text-[#f1eaff]"
                      : "border-rose-300/30 bg-rose-500/10 text-rose-100"
                  }`}
                >
                  <p>{message.text}</p>
                  {message.tone === "success" && (
                    <div className="mt-3 flex flex-wrap gap-2">
                      <Link
                        className="inline-flex rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                        href="/business-documents"
                      >
                        Continue to Business Documents
                      </Link>
                      <Link
                        className="inline-flex rounded-full border border-white/15 bg-white/[0.06] px-4 py-2 text-xs font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/[0.1]"
                        href="/"
                      >
                        Go to dashboard
                      </Link>
                    </div>
                  )}
                </div>
              )}
            </form>
            )}
          </SurfaceCard>
        </div>
      </section>
    </AppShell>
  );
}
