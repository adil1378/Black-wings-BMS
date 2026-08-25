import type { WorkspaceSetupSummary } from "@/lib/api/types";

export const DOCUMENTS_SETUP_STORAGE_KEY =
  "black-wings:business-documents-complete";

export function isBusinessProfileComplete(
  setup: WorkspaceSetupSummary | null | undefined,
) {
  if (!setup) {
    return false;
  }

  return Boolean(
    setup.name?.trim() &&
      setup.business_type?.trim() &&
      setup.industry?.trim() &&
      setup.team_size?.trim() &&
      setup.location?.trim(),
  );
}

export function readDocumentsSetupComplete() {
  if (typeof window === "undefined") {
    return false;
  }

  const value = window.localStorage.getItem(DOCUMENTS_SETUP_STORAGE_KEY);
  return value === "complete" || value === "true";
}

export function markDocumentsSetupComplete() {
  if (typeof window === "undefined") {
    return;
  }

  window.localStorage.setItem(DOCUMENTS_SETUP_STORAGE_KEY, "complete");
}


export type AppAccessState =
  | "login_required"
  | "business_profile_required"
  | "business_documents_required"
  | "app_ready";

export function getAppAccessState({
  authenticated,
  businessProfileComplete,
  documentsSetupComplete,
}: {
  authenticated: boolean;
  businessProfileComplete: boolean;
  documentsSetupComplete: boolean;
}): AppAccessState {
  if (!authenticated) {
    return "login_required";
  }

  if (!businessProfileComplete) {
    return "business_profile_required";
  }

  if (!documentsSetupComplete) {
    return "business_documents_required";
  }

  return "app_ready";
}

export function getAppAccessTarget(accessState: AppAccessState) {
  if (accessState === "login_required") {
    return { href: "/login", label: "Sign in" };
  }

  if (accessState === "business_profile_required") {
    return { href: "/business-profile", label: "Complete Business Profile" };
  }

  if (accessState === "business_documents_required") {
    return { href: "/business-documents", label: "Continue to Business Documents" };
  }

  return { href: "/", label: "Open Dashboard" };
}
