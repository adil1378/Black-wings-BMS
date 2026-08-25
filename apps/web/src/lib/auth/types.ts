export type AuthConfig = {
  supabaseUrl: string;
  supabaseAnonKey: string;
};

export type AuthConfigResult =
  | { ok: true; config: AuthConfig }
  | { ok: false; message: string };

export type AuthActionResult =
  | { ok: true; message: string }
  | { ok: false; message: string };

export type AuthSessionSummary = {
  authenticated: boolean;
  accessToken?: string;
};

export type AuthSessionDebugSummary = {
  sessionExists: boolean;
  tokenAvailable: boolean;
};
