const WORKSPACE_PREFERENCE_KEY = "black-wings:selected-workspace-id";
const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

function canUseBrowserStorage(): boolean {
  return typeof window !== "undefined" && typeof window.localStorage !== "undefined";
}

export function isValidWorkspacePreference(value: string): boolean {
  return UUID_PATTERN.test(value);
}

export function readWorkspacePreference(): string | null {
  if (!canUseBrowserStorage()) {
    return null;
  }

  try {
    const value = window.localStorage.getItem(WORKSPACE_PREFERENCE_KEY);
    if (!value) {
      return null;
    }

    if (!isValidWorkspacePreference(value)) {
      window.localStorage.removeItem(WORKSPACE_PREFERENCE_KEY);
      return null;
    }

    return value;
  } catch {
    return null;
  }
}

export function saveWorkspacePreference(workspaceId: string): void {
  if (!canUseBrowserStorage() || !isValidWorkspacePreference(workspaceId)) {
    return;
  }

  try {
    window.localStorage.setItem(WORKSPACE_PREFERENCE_KEY, workspaceId);
  } catch {
    // Preference persistence is optional; backend verification remains authority.
  }
}

export function clearWorkspacePreference(): void {
  if (!canUseBrowserStorage()) {
    return;
  }

  try {
    window.localStorage.removeItem(WORKSPACE_PREFERENCE_KEY);
  } catch {
    // Ignore storage failures. The next backend request still verifies access.
  }
}
