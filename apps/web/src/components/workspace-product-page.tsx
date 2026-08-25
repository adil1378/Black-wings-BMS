
"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import {
  getCurrentStaffPermissions,
  getCurrentUserContext,
  getCurrentWorkspaceContext,
} from "@/lib/api/context";
import type {
  ApiResult,
  CurrentWorkspaceResponse,
  MeResponse,
  StaffPermissionKey,
  StaffPermissionMap,
  WorkspaceSetupSummary,
} from "@/lib/api/types";
import {
  getCurrentAccessToken,
  subscribeToAuthSessionChanges,
} from "@/lib/auth/auth-client";
import {
  mapMeResultToDashboardState,
  mapWorkspaceResultToDashboardState,
  type DashboardContextState,
} from "@/lib/dashboard/context-state";
import { readWorkspacePreference } from "@/lib/dashboard/workspace-preference";
import { canManage, canView } from "@/lib/permissions";

import { AppShell, CommandCoreVisual, StatusBadge, SurfaceCard } from "./black-wings-design";
import {
  getAppAccessState,
  getAppAccessTarget,
  isBusinessProfileComplete,
  readDocumentsSetupComplete,
  type AppAccessState,
} from "./workflow/workflow-state";

const initialState: DashboardContextState = { status: "loading" };

const unauthenticatedResult: ApiResult<MeResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const missingWorkspaceResult: ApiResult<CurrentWorkspaceResponse> = {
  ok: false,
  status: 400,
  code: "workspace_missing",
  message: "Workspace selection is required.",
};

function statusText(status: DashboardContextState["status"]): string {
  if (status === "authenticated_with_profile") return "Profile ready";
  if (status === "workspace_verified") return "Workspace verified";
  if (status === "workspace_selection_required") return "Select workspace";
  if (status === "loading") return "Checking";
  return "Needs attention";
}

function statusTone(status: DashboardContextState["status"]) {
  if (status === "authenticated_with_profile" || status === "workspace_verified") {
    return "good" as const;
  }
  if (status === "error") return "error" as const;
  if (status === "loading") return "neutral" as const;
  return "warn" as const;
}

function setupValue(value: string | null | undefined): string {
  return value?.trim() ? value : "Not added yet";
}

function AccessRequiredCard({ state }: { state: AppAccessState }) {
  const target = getAppAccessTarget(state);
  const copy = {
    login_required: {
      eyebrow: "Sign in required",
      title: "Sign in to continue.",
      body: "Black Wings protects workspace pages behind your verified session.",
    },
    business_profile_required: {
      eyebrow: "Business profile required",
      title: "Complete your business profile first.",
      body: "Your app opens after the workspace has a saved business profile.",
    },
    business_documents_required: {
      eyebrow: "Business documents required",
      title: "Prepare your knowledge setup next.",
      body: "Upload or review business documents before opening the full app workspace.",
    },
    app_ready: {
      eyebrow: "Ready",
      title: "Workspace ready.",
      body: "Continue to your dashboard.",
    },
  }[state];

  return (
    <SurfaceCard className="md:col-span-3">
      <div className="max-w-xl space-y-4">
        <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#b79cff]">
          {copy.eyebrow}
        </p>
        <h2 className="text-2xl font-semibold tracking-[-0.03em] text-white">
          {copy.title}
        </h2>
        <p className="text-sm leading-6 text-zinc-400">{copy.body}</p>
        <Link
          className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
          href={target.href}
        >
          {target.label}
        </Link>
      </div>
    </SurfaceCard>
  );
}

export function WorkspaceProductPage({
  cards,
  eyebrow,
  subtitle,
  title,
  showBusinessProfile = false,
  permissionKey = null,
}: {
  cards: Array<{ title: string; body: string }>;
  eyebrow: string;
  permissionKey?: StaffPermissionKey | null;
  showBusinessProfile?: boolean;
  subtitle: string;
  title: string;
}) {
  const [userState, setUserState] = useState<DashboardContextState>(initialState);
  const [workspaceState, setWorkspaceState] = useState<DashboardContextState>(initialState);
  const [businessSetup, setBusinessSetup] = useState<WorkspaceSetupSummary | null>(null);
  const [documentsSetupComplete, setDocumentsSetupComplete] = useState(false);
  const [permissions, setPermissions] = useState<StaffPermissionMap | null>(null);

  const loadContext = useCallback(async () => {
    const localDocumentsComplete = readDocumentsSetupComplete();
    setDocumentsSetupComplete(localDocumentsComplete);

    const accessToken = await getCurrentAccessToken();
    let meResult: ApiResult<MeResponse> = unauthenticatedResult;
    let workspaceResult: ApiResult<CurrentWorkspaceResponse> = missingWorkspaceResult;

    if (accessToken) {
      meResult = await getCurrentUserContext(accessToken);
      workspaceResult = await getCurrentWorkspaceContext({
        token: accessToken,
        workspaceId: readWorkspacePreference() ?? undefined,
      });
      if (workspaceResult.ok) {
        const permissionsResult = await getCurrentStaffPermissions({
          token: accessToken,
          workspaceId: workspaceResult.data.workspace.id,
        });
        setPermissions(permissionsResult.ok ? permissionsResult.data.permissions : null);
      } else {
        setPermissions(null);
      }
    }

    setUserState(mapMeResultToDashboardState(meResult, { tokenAvailable: Boolean(accessToken) }));
    setWorkspaceState(
      mapWorkspaceResultToDashboardState(workspaceResult, {
        tokenAvailable: Boolean(accessToken),
      }),
    );
    setBusinessSetup(workspaceResult.ok ? workspaceResult.data.setup : null);
    if (workspaceResult.ok && workspaceResult.data.setup.documents_setup_complete) {
      setDocumentsSetupComplete(true);
    }
  }, []);

  useEffect(() => {
    let isActive = true;
    function reloadIfActive() {
      if (isActive) void loadContext();
    }

    void loadContext();
    const unsubscribeAuth = subscribeToAuthSessionChanges(reloadIfActive);
    window.addEventListener("focus", reloadIfActive);

    return () => {
      isActive = false;
      unsubscribeAuth();
      window.removeEventListener("focus", reloadIfActive);
    };
  }, [loadContext]);

  const businessSetupComplete = isBusinessProfileComplete(businessSetup);
  const accessState = getAppAccessState({
    authenticated: userState.status !== "unauthenticated",
    businessProfileComplete: businessSetupComplete,
    documentsSetupComplete,
  });
  const appSetupComplete = accessState === "app_ready";
  const accessRestricted =
    appSetupComplete &&
    permissionKey !== null &&
    permissions !== null &&
    !canView(permissions, permissionKey);
  const canEditBusinessDetails = canManage(permissions, "settings");

  return (
    <AppShell
      mode={appSetupComplete ? "app" : "setup"}
      permissions={permissions}
      status={
        <>
          <StatusBadge tone={statusTone(userState.status)}>{statusText(userState.status)}</StatusBadge>
          <StatusBadge tone={statusTone(workspaceState.status)}>{statusText(workspaceState.status)}</StatusBadge>
        </>
      }
    >
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_30%,rgba(143,92,255,0.22),transparent_25%),linear-gradient(180deg,#020202_0%,#000_100%)]" />
        <div className="relative mx-auto grid max-w-7xl items-center gap-10 px-5 py-16 lg:grid-cols-[0.9fr_1.1fr] lg:px-8">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.28em] text-[#b79cff]">{eyebrow}</p>
            <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-[-0.045em] sm:text-6xl">{title}</h1>
            <p className="mt-5 max-w-xl text-sm leading-6 text-zinc-400">{subtitle}</p>
          </div>
          <CommandCoreVisual compact />
        </div>
      </section>
      <section className="border-t border-white/10 bg-black px-5 py-12 lg:px-8">
        <div className="mx-auto grid max-w-7xl gap-5 md:grid-cols-3">
          {!appSetupComplete ? (
            <AccessRequiredCard state={accessState} />
          ) : accessRestricted ? (
            <SurfaceCard className="md:col-span-3">
              <div className="max-w-xl space-y-4">
                <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                  Access restricted
                </p>
                <h2 className="text-2xl font-semibold tracking-[-0.03em] text-white">
                  You do not have access to this area.
                </h2>
                <p className="text-sm leading-6 text-zinc-400">
                  Ask the business owner to update your access.
                </p>
                <Link
                  className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                  href="/"
                >
                  Back to Dashboard
                </Link>
              </div>
            </SurfaceCard>
          ) : (
            <>
              {showBusinessProfile && (
                <SurfaceCard className="md:col-span-3">
                  <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
                    <div>
                      <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#b79cff]">Business profile</p>
                      <h2 className="mt-2 text-2xl font-semibold tracking-[-0.03em] text-white">{setupValue(businessSetup?.name)}</h2>
                    </div>
                    {canEditBusinessDetails && (
                    <Link
                      className="inline-flex rounded-full border border-white/15 bg-white/[0.05] px-4 py-2 text-xs font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/[0.09]"
                      href="/business-profile"
                    >
                      Edit business details
                    </Link>
                    )}
                  </div>
                  <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                    {[
                      ["Business type", businessSetup?.business_type],
                      ["Industry", businessSetup?.industry],
                      ["Team size", businessSetup?.team_size],
                      ["Location", businessSetup?.location],
                    ].map(([label, value]) => (
                      <div className="rounded-2xl border border-white/10 bg-black/30 p-4" key={label}>
                        <p className="text-[11px] uppercase tracking-[0.2em] text-zinc-500">{label}</p>
                        <p className="mt-2 text-sm font-medium text-white">{setupValue(value)}</p>
                      </div>
                    ))}
                  </div>
                </SurfaceCard>
              )}
              {cards.map((card) => (
                <SurfaceCard key={card.title}>
                  <p className="text-base font-semibold text-white">{card.title}</p>
                  <p className="mt-3 text-sm leading-6 text-zinc-400">{card.body}</p>
                </SurfaceCard>
              ))}
            </>
          )}
        </div>
      </section>
    </AppShell>
  );
}
