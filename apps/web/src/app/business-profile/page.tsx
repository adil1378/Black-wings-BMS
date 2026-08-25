"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useState } from "react";

import { AppShell, StatusBadge, SurfaceCard } from "@/components/black-wings-design";
import { isBusinessProfileComplete } from "@/components/workflow/workflow-state";
import {
  getCurrentStaffPermissions,
  getCurrentWorkspaceContext,
  updateCurrentWorkspaceSetup,
} from "@/lib/api/context";
import type { StaffPermissionMap, WorkspaceSetupSummary } from "@/lib/api/types";
import { getCurrentAccessToken } from "@/lib/auth/auth-client";
import { readWorkspacePreference } from "@/lib/dashboard/workspace-preference";
import { canManage } from "@/lib/permissions";

type BusinessProfileForm = {
  businessName: string;
  businessType: string;
  industry: string;
  teamSize: string;
  location: string;
};

type LoadState = "loading" | "ready" | "login_required" | "error";

const initialForm: BusinessProfileForm = {
  businessName: "",
  businessType: "service",
  industry: "",
  teamSize: "1-5",
  location: "",
};

const businessTypeOptions = [
  { label: "Service", value: "service" },
  { label: "Product", value: "product" },
  { label: "Hybrid", value: "hybrid" },
  { label: "Agency", value: "agency" },
];

const teamSizeOptions = ["1-5", "6-20", "21-100", "100+"];

function toForm(setup: WorkspaceSetupSummary | null): BusinessProfileForm {
  return {
    businessName: setup?.name ?? "",
    businessType: setup?.business_type ?? "service",
    industry: setup?.industry ?? "",
    teamSize: setup?.team_size ?? "1-5",
    location: setup?.location ?? "",
  };
}

function displayValue(value: string | null | undefined) {
  return value?.trim() ? value : "Not added yet";
}

function FieldCard({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <div className="rounded-3xl border border-white/10 bg-white/[0.035] p-5 shadow-[0_24px_80px_rgba(0,0,0,0.22)]">
      <p className="text-[11px] font-semibold uppercase tracking-[0.22em] text-zinc-500">{label}</p>
      <p className="mt-3 text-base font-semibold text-white">{displayValue(value)}</p>
    </div>
  );
}

function inputClass() {
  return "w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70";
}

export default function BusinessProfilePage() {
  const router = useRouter();
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [permissions, setPermissions] = useState<StaffPermissionMap | null>(null);
  const [setup, setSetup] = useState<WorkspaceSetupSummary | null>(null);
  const [form, setForm] = useState<BusinessProfileForm>(initialForm);
  const [savedForm, setSavedForm] = useState<BusinessProfileForm>(initialForm);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [message, setMessage] = useState<{
    tone: "success" | "error";
    text: string;
  } | null>(null);

  const loadBusinessProfile = useCallback(async () => {
    setLoadState("loading");
    setMessage(null);

    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setLoadState("login_required");
      return;
    }

    const result = await getCurrentWorkspaceContext({
      token: accessToken,
      workspaceId: readWorkspacePreference() ?? undefined,
    });

    if (!result.ok) {
      setLoadState("error");
      return;
    }

    const nextSetup = result.data.setup;
    const permissionsResult = await getCurrentStaffPermissions({
      token: accessToken,
      workspaceId: result.data.workspace.id,
    });
    setPermissions(permissionsResult.ok ? permissionsResult.data.permissions : null);
    const nextForm = toForm(nextSetup);
    const complete = isBusinessProfileComplete(nextSetup);
    setSetup(nextSetup);
    setForm(nextForm);
    setSavedForm(nextForm);
    setIsEditing(!complete);
    setLoadState("ready");
  }, []);

  useEffect(() => {
    void loadBusinessProfile();
  }, [loadBusinessProfile]);

  const businessTypeChanged = form.businessType !== savedForm.businessType;
  const profileComplete = isBusinessProfileComplete(setup);
  const canManageSettings = canManage(permissions, "settings");
  const canEditBusinessProfile = !profileComplete || canManageSettings;

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage(null);

    if (!canEditBusinessProfile) {
      setMessage({
        tone: "error",
        text: "You do not have access to edit business details. Ask the business owner to update your access.",
      });
      return;
    }

    const businessName = form.businessName.trim();
    if (!businessName) {
      setMessage({
        tone: "error",
        text: "Business name add karo before saving.",
      });
      return;
    }

    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setMessage({
        tone: "error",
        text: "Sign in karke business details save karo.",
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
        text: "Business details update nahi ho paayi. Dobara try karo.",
      });
      return;
    }

    const nextSetup = result.data.workspace;
    const nextForm = toForm(nextSetup);
    const shouldContinueOnboarding =
      !profileComplete &&
      isBusinessProfileComplete(nextSetup) &&
      !nextSetup.documents_setup_complete;
    setSetup(nextSetup);
    setForm(nextForm);
    setSavedForm(nextForm);
    setIsEditing(!isBusinessProfileComplete(nextSetup));
    setMessage({
      tone: "success",
      text: shouldContinueOnboarding
        ? "Business profile saved successfully. Redirecting to Documents..."
        : "Business profile saved successfully.",
    });

    if (shouldContinueOnboarding) {
      router.push("/business-documents");
    }
  }

  function handleCancel() {
    setForm(savedForm);
    setMessage(null);
    setIsEditing(!profileComplete);
  }

  return (
    <AppShell
      mode={profileComplete ? "app" : "setup"}
      permissions={permissions}
      status={
        <>
          <StatusBadge tone={profileComplete ? "good" : "warn"}>
            {profileComplete ? "Business profile ready" : "Profile needs details"}
          </StatusBadge>
          <StatusBadge tone="neutral">Safe edit</StatusBadge>
        </>
      }
    >
      <main className="min-h-screen bg-black text-white">
        <section className="relative overflow-hidden border-b border-white/10">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_25%_10%,rgba(143,92,255,0.22),transparent_28%),radial-gradient(circle_at_90%_0%,rgba(255,255,255,0.08),transparent_24%),linear-gradient(180deg,#050505_0%,#000_100%)]" />
          <div className="relative mx-auto max-w-7xl px-5 py-14 lg:px-8">
            <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
              <div className="max-w-3xl">
                <p className="text-xs font-semibold uppercase tracking-[0.3em] text-[#b79cff]">
                  Business Setup
                </p>
                <h1 className="mt-5 text-4xl font-semibold tracking-[-0.045em] sm:text-6xl">
                  Business Profile
                </h1>
                <p className="mt-5 max-w-2xl text-sm leading-6 text-zinc-400">
                  Business name, type, industry, team size, aur location update karo. Customers,
                  products, payments, documents, aur AI data safe rahenge.
                </p>
              </div>
              {loadState === "ready" && !isEditing && canEditBusinessProfile && (
                <button
                  className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                  onClick={() => {
                    setMessage(null);
                    setIsEditing(true);
                  }}
                  type="button"
                >
                  Business Details Edit Karo
                </button>
              )}
            </div>
          </div>
        </section>

        <section className="px-5 py-10 lg:px-8">
          <div className="mx-auto max-w-7xl">
            {loadState === "loading" && (
              <SurfaceCard>
                <div className="space-y-4">
                  <div className="h-4 w-40 animate-pulse rounded-full bg-white/10" />
                  <div className="h-8 w-full max-w-xl animate-pulse rounded-full bg-white/10" />
                  <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                    {Array.from({ length: 4 }).map((_, index) => (
                      <div
                        className="h-28 animate-pulse rounded-3xl border border-white/10 bg-white/[0.04]"
                        key={index}
                      />
                    ))}
                  </div>
                </div>
              </SurfaceCard>
            )}

            {loadState === "login_required" && (
              <SurfaceCard>
                <div className="max-w-xl space-y-4">
                  <p className="text-xs font-semibold uppercase tracking-[0.24em] text-[#b79cff]">
                    Sign in required
                  </p>
                  <h2 className="text-2xl font-semibold tracking-[-0.03em]">
                    Sign in to edit business details.
                  </h2>
                  <p className="text-sm leading-6 text-zinc-400">
                    Business profile changes are saved only for your verified workspace.
                  </p>
                  <Link
                    className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                    href="/login"
                  >
                    Login
                  </Link>
                </div>
              </SurfaceCard>
            )}

            {loadState === "error" && (
              <SurfaceCard>
                <div className="max-w-xl space-y-4">
                  <p className="text-xs font-semibold uppercase tracking-[0.24em] text-[#ffb4b4]">
                    Could not load profile
                  </p>
                  <h2 className="text-2xl font-semibold tracking-[-0.03em]">
                    Business details could not be loaded.
                  </h2>
                  <p className="text-sm leading-6 text-zinc-400">Please try again.</p>
                  <button
                    className="rounded-full border border-white/15 bg-white/[0.06] px-5 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/[0.1]"
                    onClick={() => void loadBusinessProfile()}
                    type="button"
                  >
                    Retry
                  </button>
                </div>
              </SurfaceCard>
            )}

            {loadState === "ready" && (
              <div className="grid gap-6 lg:grid-cols-[0.75fr_1.25fr]">
                <SurfaceCard>
                  <div className="space-y-5">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-[0.24em] text-[#e7d28f]">
                        Current profile
                      </p>
                      <h2 className="mt-3 text-2xl font-semibold tracking-[-0.03em]">
                        {displayValue(setup?.name)}
                      </h2>
                    </div>
                    <p className="text-sm leading-6 text-zinc-400">
                      Setup is for onboarding. After setup, you can edit details anytime without
                      deleting account or business data.
                    </p>
                    <div className="rounded-3xl border border-[#8f5cff]/25 bg-[#8f5cff]/10 p-4 text-sm leading-6 text-zinc-200">
                      Business type change karne se customers, products, payments, ya documents
                      delete nahi honge.
                    </div>
                    {!profileComplete && (
                      <Link
                        className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                        href="/business-documents"
                      >
                        Continue to Business Documents
                      </Link>
                    )}
                  </div>
                </SurfaceCard>

                <SurfaceCard>
                  {!isEditing ? (
                    <div className="space-y-6">
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                        <div>
                          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-[#b79cff]">
                            Saved details
                          </p>
                          <h2 className="mt-2 text-2xl font-semibold tracking-[-0.03em]">
                            Business details are editable.
                          </h2>
                        </div>
                        {canEditBusinessProfile && (
                        <button
                          className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                          onClick={() => setIsEditing(true)}
                          type="button"
                        >
                          Business Details Edit Karo
                        </button>
                        )}
                      </div>
                      <div className="grid gap-4 md:grid-cols-2">
                        <FieldCard label="Business type" value={setup?.business_type} />
                        <FieldCard label="Industry" value={setup?.industry} />
                        <FieldCard label="Team size" value={setup?.team_size} />
                        <FieldCard label="Location" value={setup?.location} />
                      </div>
                      {message && (
                        <div
                          className={`rounded-2xl border px-4 py-3 text-sm ${
                            message.tone === "success"
                              ? "border-[#8f5cff]/30 bg-[#8f5cff]/10 text-white"
                              : "border-[#ffb4b4]/30 bg-[#ffb4b4]/10 text-[#ffd6d6]"
                          }`}
                        >
                          {message.text}
                        </div>
                      )}
                    </div>
                  ) : (
                    <form className="space-y-5" onSubmit={handleSubmit}>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-[0.24em] text-[#b79cff]">
                          Edit details
                        </p>
                        <h2 className="mt-2 text-2xl font-semibold tracking-[-0.03em]">
                          Update business profile.
                        </h2>
                      </div>

                      <label className="block space-y-2 text-xs font-medium text-zinc-400">
                        <span>Business name</span>
                        <input
                          className={inputClass()}
                          onChange={(event) =>
                            setForm({ ...form, businessName: event.target.value })
                          }
                          placeholder="Example: Adils Products"
                          value={form.businessName}
                        />
                      </label>

                      <div className="grid gap-4 md:grid-cols-2">
                        <label className="block space-y-2 text-xs font-medium text-zinc-400">
                          <span>Business type</span>
                          <select
                            className={inputClass()}
                            onChange={(event) =>
                              setForm({ ...form, businessType: event.target.value })
                            }
                            value={form.businessType}
                          >
                            {businessTypeOptions.map((option) => (
                              <option key={option.value} value={option.value}>
                                {option.label}
                              </option>
                            ))}
                          </select>
                        </label>
                        <label className="block space-y-2 text-xs font-medium text-zinc-400">
                          <span>Industry</span>
                          <input
                            className={inputClass()}
                            onChange={(event) =>
                              setForm({ ...form, industry: event.target.value })
                            }
                            placeholder="Food supply, retail, service..."
                            value={form.industry}
                          />
                        </label>
                        <label className="block space-y-2 text-xs font-medium text-zinc-400">
                          <span>Team size</span>
                          <select
                            className={inputClass()}
                            onChange={(event) =>
                              setForm({ ...form, teamSize: event.target.value })
                            }
                            value={form.teamSize}
                          >
                            {teamSizeOptions.map((option) => (
                              <option key={option} value={option}>
                                {option}
                              </option>
                            ))}
                          </select>
                        </label>
                        <label className="block space-y-2 text-xs font-medium text-zinc-400">
                          <span>Location</span>
                          <input
                            className={inputClass()}
                            onChange={(event) =>
                              setForm({ ...form, location: event.target.value })
                            }
                            placeholder="City or area"
                            value={form.location}
                          />
                        </label>
                      </div>

                      {businessTypeChanged && (
                        <div className="rounded-2xl border border-[#e7d28f]/25 bg-[#e7d28f]/10 px-4 py-3 text-sm leading-6 text-[#fff0bd]">
                          Business type change karne se customers, products, payments, ya
                          documents delete nahi honge.
                        </div>
                      )}

                      {message && (
                        <div
                          className={`rounded-2xl border px-4 py-3 text-sm ${
                            message.tone === "success"
                              ? "border-[#8f5cff]/30 bg-[#8f5cff]/10 text-white"
                              : "border-[#ffb4b4]/30 bg-[#ffb4b4]/10 text-[#ffd6d6]"
                          }`}
                        >
                          {message.text}
                        </div>
                      )}

                      <div className="flex flex-wrap gap-3">
                        <button
                          className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
                          disabled={isSaving}
                          type="submit"
                        >
                          {isSaving ? "Saving..." : "Changes Save Karo"}
                        </button>
                        <button
                          className="rounded-full border border-white/15 bg-white/[0.06] px-5 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/[0.1]"
                          onClick={handleCancel}
                          type="button"
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  )}
                </SurfaceCard>
              </div>
            )}
          </div>
        </section>
      </main>
    </AppShell>
  );
}
