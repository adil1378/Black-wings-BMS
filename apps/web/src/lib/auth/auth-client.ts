import { toSafeAuthMessage } from "./errors";
import { getSupabaseAuthConfig, getSupabaseBrowserClient } from "./supabase-client";
import type {
  AuthActionResult,
  AuthSessionDebugSummary,
  AuthSessionSummary,
} from "./types";

const AUTH_SESSION_WAIT_TIMEOUT_MS = 5000;
const AUTH_SESSION_WAIT_INTERVAL_MS = 100;

export function getAuthConfigurationMessage(): string | null {
  const config = getSupabaseAuthConfig();
  return config.ok ? null : config.message;
}

export async function signInWithEmailPassword(options: {
  email: string;
  password: string;
}): Promise<AuthActionResult> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { ok: false, message: "Auth is not configured yet." };
  }

  const { data, error } = await supabase.auth.signInWithPassword({
    email: options.email,
    password: options.password,
  });

  if (error) {
    return { ok: false, message: toSafeAuthMessage(error) };
  }

  if (data.session?.access_token && data.session.refresh_token) {
    const { error: sessionError } = await supabase.auth.setSession({
      access_token: data.session.access_token,
      refresh_token: data.session.refresh_token,
    });

    if (sessionError) {
      return { ok: false, message: toSafeAuthMessage(sessionError) };
    }
  }

  const session = await waitForAuthenticatedSession();
  if (!session.authenticated) {
    return {
      ok: false,
      message:
        "Sign-in completed, but the local session is not ready yet. Return to the dashboard after a moment.",
    };
  }

  return { ok: true, message: "Signed in successfully." };
}

export async function signUpWithEmailPassword(options: {
  email: string;
  password: string;
}): Promise<AuthActionResult> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { ok: false, message: "Auth is not configured yet." };
  }

  const { error } = await supabase.auth.signUp({
    email: options.email,
    password: options.password,
  });

  if (error) {
    return { ok: false, message: toSafeAuthMessage(error) };
  }

  return {
    ok: true,
    message: "Signup request submitted. Check email confirmation if it is enabled.",
  };
}

export async function requestPasswordReset(email: string): Promise<AuthActionResult> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { ok: false, message: "Auth is not configured yet." };
  }

  const { error } = await supabase.auth.resetPasswordForEmail(email);

  if (error) {
    return { ok: false, message: toSafeAuthMessage(error) };
  }

  return { ok: true, message: "If the account exists, a reset link will be sent." };
}

export async function signOutCurrentSession(): Promise<AuthActionResult> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { ok: false, message: "Auth is not configured yet." };
  }

  const { error } = await supabase.auth.signOut();

  if (error) {
    return { ok: false, message: toSafeAuthMessage(error) };
  }

  return { ok: true, message: "Signed out successfully." };
}

export async function getCurrentAccessToken(): Promise<string | null> {
  const summary = await getCurrentSessionSummary();
  return summary.authenticated ? (summary.accessToken ?? null) : null;
}

export async function getCurrentSessionSummary(): Promise<AuthSessionSummary> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { authenticated: false };
  }

  const { data, error } = await supabase.auth.getSession();

  if (error || !data.session?.access_token) {
    return { authenticated: false };
  }

  return {
    authenticated: true,
    accessToken: data.session.access_token,
  };
}

export async function getCurrentSessionDebugSummary(): Promise<AuthSessionDebugSummary> {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return { sessionExists: false, tokenAvailable: false };
  }

  const { data, error } = await supabase.auth.getSession();

  if (error || !data.session) {
    return { sessionExists: false, tokenAvailable: false };
  }

  return {
    sessionExists: true,
    tokenAvailable: Boolean(data.session.access_token),
  };
}

async function waitForAuthenticatedSession(): Promise<AuthSessionSummary> {
  const deadline = Date.now() + AUTH_SESSION_WAIT_TIMEOUT_MS;

  while (Date.now() < deadline) {
    const session = await getCurrentSessionSummary();
    if (session.authenticated) {
      return session;
    }

    await new Promise((resolve) =>
      window.setTimeout(resolve, AUTH_SESSION_WAIT_INTERVAL_MS),
    );
  }

  return { authenticated: false };
}

export function subscribeToAuthSessionChanges(callback: () => void): () => void {
  const supabase = getSupabaseBrowserClient();

  if (!supabase) {
    return () => {};
  }

  const {
    data: { subscription },
  } = supabase.auth.onAuthStateChange(() => {
    callback();
  });

  return () => {
    subscription.unsubscribe();
  };
}
