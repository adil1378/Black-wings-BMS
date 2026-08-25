import type { ApiResult, CurrentWorkspaceResponse, MeResponse } from "../api/types";

export type DashboardContextState =
  | { status: "loading" }
  | { status: "unauthenticated" }
  | { status: "profile_missing" }
  | { status: "authenticated_with_profile"; profileId: string }
  | { status: "workspace_missing" }
  | { status: "workspace_selection_required" }
  | { status: "workspace_invalid" }
  | { status: "workspace_verified"; workspaceId: string }
  | { status: "error"; message: string };

export function mapMeResultToDashboardState(
  result: ApiResult<MeResponse>,
  options: { tokenAvailable?: boolean } = {},
): DashboardContextState {
  if (result.ok) {
    return {
      status: "authenticated_with_profile",
      profileId: result.data.profile.id,
    };
  }

  if (result.code === "unauthenticated") {
    if (options.tokenAvailable) {
      return {
        status: "error",
        message: "Backend rejected the available auth session.",
      };
    }

    return { status: "unauthenticated" };
  }

  if (result.code === "profile_missing") {
    return { status: "profile_missing" };
  }

  return { status: "error", message: result.message };
}

export function mapWorkspaceResultToDashboardState(
  result: ApiResult<CurrentWorkspaceResponse>,
  options: { tokenAvailable?: boolean } = {},
): DashboardContextState {
  if (result.ok) {
    return {
      status: "workspace_verified",
      workspaceId: result.data.workspace.id,
    };
  }

  if (result.code === "workspace_missing") {
    return { status: "workspace_missing" };
  }

  if (result.code === "workspace_selection_required") {
    return { status: "workspace_selection_required" };
  }

  if (result.code === "workspace_invalid") {
    return { status: "workspace_invalid" };
  }

  if (result.code === "unauthenticated") {
    if (options.tokenAvailable) {
      return {
        status: "error",
        message: "Backend rejected the available auth session.",
      };
    }

    return { status: "unauthenticated" };
  }

  return { status: "error", message: result.message };
}
