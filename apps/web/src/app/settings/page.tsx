"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { AppShell, StatusBadge } from "@/components/black-wings-design";
import {
  getCurrentStaffPermissions,
  getSettingsPreferences,
  updateSettingsPreferences,
} from "@/lib/api/context";
import type { SettingsPreferences, StaffPermissionMap } from "@/lib/api/types";
import { getCurrentAccessToken } from "@/lib/auth/auth-client";
import { readWorkspacePreference } from "@/lib/dashboard/workspace-preference";
import { canManage, canView } from "@/lib/permissions";

type LoadState = "loading" | "ready" | "login_required" | "restricted" | "error";
type SaveState = "idle" | "saving" | "success" | "error";

type SettingsSection = {
  title: string;
  text: string;
  href?: string;
  action?: string;
  status: "Active" | "Coming soon";
  items?: string[];
};

const defaultPreferences: SettingsPreferences = {
  user: {
    language: "english",
    theme: "dark",
    date_format: "dd_mmm_yyyy",
    default_dashboard_view: "overview",
  },
  workspace: {
    currency: "INR",
  },
};

const activeSections: SettingsSection[] = [
  {
    title: "Business Details",
    text: "View and update your business information.",
    action: "Open Business Details",
    href: "/business-profile",
    status: "Active",
  },
  {
    title: "Staff & Permissions",
    text: "Manage staff members and what they can access.",
    action: "Open Staff",
    href: "/modules/team",
    status: "Active",
  },
];

const comingSoonSections: SettingsSection[] = [
  {
    title: "Account",
    text: "Manage your login and account safety.",
    status: "Coming soon",
  },
  {
    title: "Notifications",
    text: "Choose which business alerts you want to receive.",
    status: "Coming soon",
    items: ["Payment reminders", "Low stock alerts", "Staff updates", "Daily summary"],
  },
  {
    title: "Data & Privacy",
    text: "Control your business data and privacy options.",
    status: "Coming soon",
    items: ["Export business data", "Download reports", "Privacy options", "Backup options"],
  },
  {
    title: "Help / Support",
    text: "Get help, setup guidance, and support.",
    status: "Coming soon",
    items: ["Setup guide", "How to use Black Wings", "Contact support", "Report issue"],
  },
];

const languageOptions = [
  { label: "English", value: "english" },
  { label: "Hinglish", value: "hinglish" },
  { label: "Hindi", value: "hindi" },
  { label: "Urdu", value: "urdu" },
] as const;

const dateFormatOptions = [
  { label: "05 Jul 2026", value: "dd_mmm_yyyy" },
  { label: "05/07/2026", value: "dd_mm_yyyy" },
  { label: "07/05/2026", value: "mm_dd_yyyy" },
  { label: "2026/07/05", value: "yyyy_mm_dd" },
] as const;

const dashboardViewOptions = [
  { label: "Overview", value: "overview" },
  { label: "Modules", value: "modules" },
  { label: "Reports", value: "reports" },
] as const;

const currencyOptions = ["INR", "USD", "AED", "SAR"];

export default function SettingsPage() {
  const [loadState, setLoadState] = useState<LoadState>("loading");
  const [saveState, setSaveState] = useState<SaveState>("idle");
  const [permissions, setPermissions] = useState<StaffPermissionMap | null>(null);
  const [preferences, setPreferences] = useState<SettingsPreferences>(defaultPreferences);
  const canManageSettings = canManage(permissions, "settings");

  useEffect(() => {
    let active = true;

    async function loadSettingsAccess() {
      const accessToken = await getCurrentAccessToken();
      if (!active) {
        return;
      }
      if (!accessToken) {
        setLoadState("login_required");
        return;
      }

      const workspaceId = readWorkspacePreference() ?? undefined;
      const permissionsResult = await getCurrentStaffPermissions({
        token: accessToken,
        workspaceId,
      });
      if (!active) {
        return;
      }
      if (!permissionsResult.ok) {
        setLoadState("error");
        return;
      }
      if (!canView(permissionsResult.data.permissions, "settings")) {
        setPermissions(permissionsResult.data.permissions);
        setLoadState("restricted");
        return;
      }

      const preferencesResult = await getSettingsPreferences({
        token: accessToken,
        workspaceId,
      });
      if (!active) {
        return;
      }
      if (!preferencesResult.ok) {
        setLoadState("error");
        return;
      }

      setPermissions(permissionsResult.data.permissions);
      setPreferences(preferencesResult.data);
      setLoadState("ready");
    }

    void loadSettingsAccess();
    return () => {
      active = false;
    };
  }, []);

  async function handleSavePreferences() {
    setSaveState("saving");
    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setSaveState("error");
      return;
    }

    const result = await updateSettingsPreferences({
      token: accessToken,
      workspaceId: readWorkspacePreference() ?? undefined,
      preferences: {
        user: preferences.user,
        workspace: canManageSettings ? preferences.workspace : undefined,
      },
    });

    if (!result.ok) {
      setSaveState("error");
      return;
    }

    setPreferences(result.data);
    setSaveState("success");
  }

  return (
    <AppShell
      mode="app"
      permissions={permissions}
      status={
        <StatusBadge tone={loadState === "ready" ? "good" : "neutral"}>
          Settings
        </StatusBadge>
      }
    >
      <main className="min-h-screen bg-black px-4 py-6 text-white lg:px-8">
        <div className="mx-auto max-w-7xl space-y-5">
          <section className="relative overflow-hidden rounded-[1.5rem] border border-white/[0.08] bg-black/70 p-5 shadow-[0_24px_90px_rgba(0,0,0,0.28)]">
            <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_82%_20%,rgba(143,92,255,0.16),transparent_28%),linear-gradient(180deg,rgba(255,255,255,0.035),transparent)]" />
            <div className="relative">
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                Settings
              </p>
              <h1 className="mt-2 text-2xl font-semibold text-[#fff5dc] sm:text-3xl">
                Settings
              </h1>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-400">
                Manage your business details, team access, and app preferences.
              </p>
            </div>
          </section>

          {loadState === "loading" ? (
            <section className="grid gap-4 lg:grid-cols-2">
              {[0, 1, 2, 3].map((item) => (
                <div
                  className="h-36 animate-pulse rounded-[1.25rem] border border-white/[0.08] bg-white/[0.035]"
                  key={item}
                />
              ))}
            </section>
          ) : loadState === "login_required" ? (
            <SettingsNotice
              actionHref="/login"
              actionLabel="Sign in"
              message="Sign in to open workspace settings."
              title="Sign in required"
            />
          ) : loadState === "restricted" ? (
            <SettingsNotice
              actionHref="/"
              actionLabel="Back to Dashboard"
              message="You do not have access to this area. Ask the business owner to update your access."
              title="Access restricted"
            />
          ) : loadState === "error" ? (
            <SettingsNotice
              actionHref="/"
              actionLabel="Back to Dashboard"
              message="Could not load settings. Refresh and try again."
              title="Settings unavailable"
            />
          ) : (
            <>
              <section className="grid gap-4 lg:grid-cols-2">
                {activeSections.map((section) => (
                  <SettingsCard key={section.title} section={section} />
                ))}
              </section>

              <AppPreferencesCard
                canManageCurrency={canManageSettings}
                onChange={setPreferences}
                onSave={handleSavePreferences}
                preferences={preferences}
                saveState={saveState}
              />

              <section className="grid gap-4 lg:grid-cols-2">
                {comingSoonSections.map((section) => (
                  <SettingsCard key={section.title} section={section} />
                ))}
              </section>
            </>
          )}
        </div>
      </main>
    </AppShell>
  );
}

function SettingsCard({ section }: { section: SettingsSection }) {
  return (
    <article
      className={`rounded-[1.25rem] border p-5 shadow-[0_20px_70px_rgba(0,0,0,0.22)] ${
        section.status === "Coming soon"
          ? "border-white/[0.06] bg-white/[0.025] opacity-80"
          : "border-white/[0.09] bg-white/[0.045]"
      }`}
    >
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-[#fff5dc]">{section.title}</h2>
          <p className="mt-2 text-sm leading-6 text-zinc-400">{section.text}</p>
        </div>
        <StatusPill status={section.status} />
      </div>

      {section.items && (
        <div className="mt-4 grid gap-2 sm:grid-cols-2">
          {section.items.map((item) => (
            <div
              className="rounded-2xl border border-white/[0.07] bg-black/35 px-4 py-3 text-xs text-zinc-400"
              key={item}
            >
              {item}
            </div>
          ))}
        </div>
      )}

      {section.href && section.action && (
        <Link
          className="mt-5 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
          href={section.href}
        >
          {section.action}
        </Link>
      )}
    </article>
  );
}

function AppPreferencesCard({
  canManageCurrency,
  onChange,
  onSave,
  preferences,
  saveState,
}: {
  canManageCurrency: boolean;
  onChange: (preferences: SettingsPreferences) => void;
  onSave: () => void;
  preferences: SettingsPreferences;
  saveState: SaveState;
}) {
  return (
    <section className="rounded-[1.25rem] border border-white/[0.09] bg-white/[0.045] p-5 shadow-[0_20px_70px_rgba(0,0,0,0.22)]">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-[#fff5dc]">App Preferences</h2>
          <p className="mt-2 text-sm leading-6 text-zinc-400">
            Set your language, display, currency, and working style.
          </p>
        </div>
        <StatusPill status="Active" />
      </div>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <SettingsSelect
          label="Language"
          onChange={(value) =>
            onChange({
              ...preferences,
              user: { ...preferences.user, language: value as SettingsPreferences["user"]["language"] },
            })
          }
          options={languageOptions}
          value={preferences.user.language}
        />
        <SettingsSelect
          label="Theme"
          onChange={(value) =>
            onChange({
              ...preferences,
              user: { ...preferences.user, theme: value as SettingsPreferences["user"]["theme"] },
            })
          }
          options={[{ label: "Dark", value: "dark" }]}
          value={preferences.user.theme}
        />
        <SettingsSelect
          label="Date format"
          onChange={(value) =>
            onChange({
              ...preferences,
              user: { ...preferences.user, date_format: value as SettingsPreferences["user"]["date_format"] },
            })
          }
          options={dateFormatOptions}
          value={preferences.user.date_format}
        />
        <SettingsSelect
          label="Default dashboard view"
          onChange={(value) =>
            onChange({
              ...preferences,
              user: {
                ...preferences.user,
                default_dashboard_view: value as SettingsPreferences["user"]["default_dashboard_view"],
              },
            })
          }
          options={dashboardViewOptions}
          value={preferences.user.default_dashboard_view}
        />
        {canManageCurrency ? (
          <SettingsSelect
            label="Currency"
            onChange={(value) =>
              onChange({
                ...preferences,
                workspace: { ...preferences.workspace, currency: value },
              })
            }
            options={currencyOptions.map((currency) => ({ label: currency, value: currency }))}
            value={preferences.workspace.currency}
          />
        ) : (
          <div className="rounded-2xl border border-white/[0.07] bg-black/35 p-4">
            <p className="text-xs text-zinc-400">Currency</p>
            <p className="mt-2 text-sm font-semibold text-[#fff5dc]">
              {preferences.workspace.currency}
            </p>
            <p className="mt-2 text-xs leading-5 text-zinc-500">
              Ask the business owner to change currency.
            </p>
          </div>
        )}
      </div>

      <p className="mt-4 text-xs leading-5 text-zinc-500">
        Language changes will apply step by step as we improve the app.
      </p>

      {saveState === "success" && (
        <p className="mt-4 rounded-2xl border border-emerald-300/20 bg-emerald-400/10 px-4 py-3 text-xs text-emerald-100">
          Preferences saved.
        </p>
      )}
      {saveState === "error" && (
        <p className="mt-4 rounded-2xl border border-rose-300/20 bg-rose-400/10 px-4 py-3 text-xs text-rose-100">
          Could not save preferences. Please try again.
        </p>
      )}

      <button
        className="mt-5 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
        disabled={saveState === "saving"}
        onClick={onSave}
        type="button"
      >
        {saveState === "saving" ? "Saving..." : "Save Preferences"}
      </button>
    </section>
  );
}

function SettingsSelect({
  label,
  onChange,
  options,
  value,
}: {
  label: string;
  onChange: (value: string) => void;
  options: ReadonlyArray<{ label: string; value: string }>;
  value: string;
}) {
  return (
    <label className="block space-y-2 text-xs text-zinc-400">
      <span>{label}</span>
      <select
        className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function StatusPill({ status }: { status: SettingsSection["status"] }) {
  return (
    <span
      className={`inline-flex w-fit rounded-full border px-3 py-1 text-[11px] font-semibold ${
        status === "Active"
          ? "border-emerald-300/20 bg-emerald-400/10 text-emerald-100"
          : "border-white/10 bg-white/[0.04] text-zinc-500"
      }`}
    >
      {status}
    </span>
  );
}

function SettingsNotice({
  actionHref,
  actionLabel,
  message,
  title,
}: {
  actionHref: string;
  actionLabel: string;
  message: string;
  title: string;
}) {
  return (
    <section className="rounded-[1.25rem] border border-white/[0.08] bg-white/[0.035] p-5">
      <h2 className="text-lg font-semibold text-[#fff5dc]">{title}</h2>
      <p className="mt-2 max-w-xl text-sm leading-6 text-zinc-400">{message}</p>
      <Link
        className="mt-5 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
        href={actionHref}
      >
        {actionLabel}
      </Link>
    </section>
  );
}
