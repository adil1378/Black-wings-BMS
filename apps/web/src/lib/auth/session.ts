import { toSafeAuthMessage } from "./errors";
import { getSupabaseAuthConfig, getSupabaseBrowserClient } from "./supabase-client";
import type { AuthActionResult, AuthSessionSummary } from "./types";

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

  const { error } = await supabase.auth.signInWithPassword({
    email: options.email,
    password: options.password,
  });

  if (error) {
    return { ok: false, message: toSafeAuthMessage(error) };
  }

  return { ok: true, message: "Signed in successfully." };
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
