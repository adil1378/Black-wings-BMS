"use client";

import { useCallback, useEffect, useState, Suspense } from "react";
import { useSearchParams } from "next/navigation";

import { AppShell, StatusBadge } from "@/components/black-wings-design";
import { MainDashboard } from "@/components/workflow/MainDashboard";
import { PublicHomePage } from "@/components/workflow/PublicHomePage";
import { SetupGate } from "@/components/workflow/SetupGate";
import { isBusinessProfileComplete } from "@/components/workflow/workflow-state";
import {
  getCurrentStaffPermissions,
  getCurrentUserContext,
  getCurrentWorkspaceContext,
} from "@/lib/api/context";
import type {
  CurrentWorkspaceResponse,
  StaffPermissionMap,
} from "@/lib/api/types";
import {
  getCurrentSessionSummary,
  subscribeToAuthSessionChanges,
} from "@/lib/auth/auth-client";
import {
  clearWorkspacePreference,
  readWorkspacePreference,
} from "@/lib/dashboard/workspace-preference";

type HomeState =
  | { status: "checking" }
  | { status: "logged_out" }
  | { status: "error" }
  | {
      status: "logged_in";
      profileReady: boolean;
      workspaceContext: CurrentWorkspaceResponse | null;
      documentsSetupComplete: boolean;
      permissions: StaffPermissionMap | null;
      accessToken: string;
    };

function CheckingAccessSkeleton() {
  return (
    <AppShell
      mode="app"
      status={<StatusBadge tone="neutral">Checking access</StatusBadge>}
    >
      <section className="mx-auto max-w-5xl px-5 py-16 lg:px-8">
        <div className="animate-pulse rounded-[2rem] border border-white/10 bg-white/[0.035] p-8">
          <div className="h-3 w-32 rounded-full bg-[#8f5cff]/35" />
          <div className="mt-6 h-12 max-w-xl rounded-2xl bg-white/[0.08]" />
          <div className="mt-4 h-5 max-w-md rounded-xl bg-white/[0.05]" />
          <div className="mt-8 grid gap-3 sm:grid-cols-3">
            {[0, 1, 2].map((item) => (
              <div
                className="h-28 rounded-3xl border border-white/[0.07] bg-black/35"
                key={item}
              />
            ))}
          </div>
        </div>
      </section>
    </AppShell>
  );
}

function HomePageContent() {
  const searchParams = useSearchParams();
  const showPublic = searchParams?.get("public") === "true";
  const [homeState, setHomeState] = useState<HomeState>({ status: "checking" });

  const refreshHomeState = useCallback(async () => {
    const session = await getCurrentSessionSummary();

    if (!session.authenticated || !session.accessToken) {
      setHomeState({ status: "logged_out" });
      return;
    }

    let workspaceHint = readWorkspacePreference() ?? undefined;
    const [meResult, initialWorkspaceResult] = await Promise.all([
      getCurrentUserContext(session.accessToken),
      getCurrentWorkspaceContext({
        token: session.accessToken,
        workspaceId: workspaceHint,
      }),
    ]);

    let workspaceResult = initialWorkspaceResult;

    if (workspaceHint && !workspaceResult.ok) {
      clearWorkspacePreference();
      workspaceHint = undefined;
      workspaceResult = await getCurrentWorkspaceContext({
        token: session.accessToken,
      });
    } else if (
      workspaceHint &&
      workspaceResult.ok &&
      !isBusinessProfileComplete(workspaceResult.data.setup)
    ) {
      const defaultWorkspaceResult = await getCurrentWorkspaceContext({
        token: session.accessToken,
      });
      if (
        defaultWorkspaceResult.ok &&
        isBusinessProfileComplete(defaultWorkspaceResult.data.setup)
      ) {
        clearWorkspacePreference();
        workspaceHint = undefined;
        workspaceResult = defaultWorkspaceResult;
      }
    }

    if (!meResult.ok || !workspaceResult.ok) {
      setHomeState({ status: "error" });
      return;
    }

    const permissionsResult = await getCurrentStaffPermissions({
      token: session.accessToken,
      workspaceId: workspaceResult.data.workspace.id,
    });

    setHomeState({
      status: "logged_in",
      profileReady: true,
      workspaceContext: workspaceResult.data,
      documentsSetupComplete: Boolean(
        workspaceResult.data.setup.documents_setup_complete,
      ),
      permissions: permissionsResult.ok ? permissionsResult.data.permissions : null,
      accessToken: session.accessToken,
    });
  }, []);

  useEffect(() => {
    void refreshHomeState();
    const unsubscribe = subscribeToAuthSessionChanges(refreshHomeState);
    return unsubscribe;
  }, [refreshHomeState]);

  if (homeState.status === "checking") {
    return <CheckingAccessSkeleton />;
  }

  if (homeState.status === "logged_out" || showPublic) {
    return <PublicHomePage />;
  }

  if (homeState.status === "error") {
    return (
      <AppShell
        mode="app"
        status={<StatusBadge tone="error">Workspace unavailable</StatusBadge>}
      >
        <section className="mx-auto max-w-4xl px-5 py-20 text-center lg:px-8">
          <h1 className="text-3xl font-semibold tracking-[-0.04em] text-white">
            Your workspace could not be loaded.
          </h1>
          <p className="mt-4 text-sm text-zinc-500">
            Refresh the page to try again. Your setup has not been changed.
          </p>
        </section>
      </AppShell>
    );
  }

  const businessProfileComplete = isBusinessProfileComplete(
    homeState.workspaceContext?.setup,
  );

  if (!homeState.profileReady || !businessProfileComplete) {
    return (
      <SetupGate
        businessProfileComplete={businessProfileComplete}
        documentsSetupComplete={homeState.documentsSetupComplete}
      />
    );
  }

  if (!homeState.documentsSetupComplete) {
    return (
      <SetupGate
        businessProfileComplete
        documentsSetupComplete={false}
      />
    );
  }

  return (
    <MainDashboard
      accessToken={homeState.accessToken}
      businessSetup={homeState.workspaceContext?.setup ?? null}
      permissions={homeState.permissions}
      workspaceId={homeState.workspaceContext?.workspace.id ?? ""}
      workspaceReady={Boolean(homeState.workspaceContext?.workspace)}
    />
  );
}

export default function HomePage() {
  return (
    <Suspense fallback={<CheckingAccessSkeleton />}>
      <HomePageContent />
    </Suspense>
  );
}
