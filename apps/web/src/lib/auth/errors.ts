const DEFAULT_AUTH_ERROR = "Authentication request failed safely.";

export function toSafeAuthMessage(error: unknown): string {
  if (!error || typeof error !== "object") {
    return DEFAULT_AUTH_ERROR;
  }

  const message = "message" in error ? String(error.message) : DEFAULT_AUTH_ERROR;

  if (containsSensitiveMarker(message)) {
    return DEFAULT_AUTH_ERROR;
  }

  return message;
}

function containsSensitiveMarker(value: string): boolean {
  const lowered = value.toLowerCase();

  return [
    "bearer ",
    "service_role",
    "service-role",
    "jwt",
    "apikey",
    "api key",
    "password=",
    "postgres://",
    "postgresql://",
    "supabase_service_role",
  ].some((marker) => lowered.includes(marker));
}
