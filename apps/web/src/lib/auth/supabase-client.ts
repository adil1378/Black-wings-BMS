import { createClient, type SupabaseClient } from "@supabase/supabase-js";

import type { AuthConfigResult } from "./types";

let client: SupabaseClient | null = null;
const SUPABASE_AUTH_STORAGE_KEY = "black-wings:supabase-auth";

export function getSupabaseAuthConfig(): AuthConfigResult {
  const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL?.trim();
  const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY?.trim();

  if (!isConfiguredValue(supabaseUrl) || !isConfiguredValue(supabaseAnonKey)) {
    return {
      ok: false,
      message: "Auth is not configured yet.",
    };
  }

  return {
    ok: true,
    config: {
      supabaseUrl,
      supabaseAnonKey,
    },
  };
}

export function getSupabaseBrowserClient(): SupabaseClient | null {
  if (typeof window === "undefined") {
    return null;
  }

  const config = getSupabaseAuthConfig();

  if (!config.ok) {
    return null;
  }

  client ??= createClient(config.config.supabaseUrl, config.config.supabaseAnonKey, {
    auth: {
      autoRefreshToken: true,
      detectSessionInUrl: true,
      persistSession: true,
      storage: window.localStorage,
      storageKey: SUPABASE_AUTH_STORAGE_KEY,
    },
  });
  return client;
}

function isConfiguredValue(value: string | undefined): value is string {
  return Boolean(
    value &&
      !value.startsWith("replace_with_") &&
      value !== "<placeholder>" &&
      value !== "",
  );
}
