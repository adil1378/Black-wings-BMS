import type { ApiError, ApiErrorCode, ApiResult } from "./types";

type RequestOptions = {
  token?: string;
  workspaceId?: string;
  fetcher?: typeof fetch;
};

type WriteRequestOptions = RequestOptions & {
  body?: unknown;
};

const DEFAULT_ERROR_MESSAGE = "Request failed.";

export function getApiBaseUrl(): string {
  const value = process.env.NEXT_PUBLIC_API_BASE_URL?.trim();
  return value ? value.replace(/\/+$/, "") : "";
}

export function buildApiUrl(path: string, baseUrl = getApiBaseUrl()): string {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  if (!baseUrl) {
    return normalizedPath;
  }
  return `${baseUrl}${normalizedPath}`;
}

export function buildHeaders(options: RequestOptions = {}): Headers {
  const headers = new Headers({
    Accept: "application/json",
  });

  if (options.token) {
    headers.set("Authorization", `Bearer ${options.token}`);
  }

  if (options.workspaceId) {
    headers.set("X-Workspace-Id", options.workspaceId);
  }

  return headers;
}

export async function apiGet<T>(
  path: string,
  options: RequestOptions = {},
): Promise<ApiResult<T>> {
  const fetcher = options.fetcher ?? fetch;

  try {
    const response = await fetcher(buildApiUrl(path), {
      method: "GET",
      headers: buildHeaders(options),
      cache: "no-store",
    });

    if (!response.ok) {
      return mapErrorResponse(response.status, await readSafeErrorMessage(response));
    }

    return {
      ok: true,
      status: response.status,
      data: (await response.json()) as T,
    };
  } catch {
    return {
      ok: false,
      status: null,
      code: "network_error",
      message: "Network request failed.",
    };
  }
}

export async function apiPost<T>(
  path: string,
  options: WriteRequestOptions = {},
): Promise<ApiResult<T>> {
  return apiWrite<T>("POST", path, options);
}

export async function apiPostFormData<T>(
  path: string,
  formData: FormData,
  options: RequestOptions = {},
): Promise<ApiResult<T>> {
  const fetcher = options.fetcher ?? fetch;

  try {
    const response = await fetcher(buildApiUrl(path), {
      method: "POST",
      headers: buildHeaders(options),
      body: formData,
      cache: "no-store",
    });

    if (!response.ok) {
      return mapErrorResponse(response.status, await readSafeErrorMessage(response));
    }

    return {
      ok: true,
      status: response.status,
      data: (await response.json()) as T,
    };
  } catch {
    return {
      ok: false,
      status: null,
      code: "network_error",
      message: "Network request failed.",
    };
  }
}

export async function apiPatch<T>(
  path: string,
  options: WriteRequestOptions = {},
): Promise<ApiResult<T>> {
  return apiWrite<T>("PATCH", path, options);
}

export async function apiDelete<T>(
  path: string,
  options: RequestOptions = {},
): Promise<ApiResult<T>> {
  return apiWrite<T>("DELETE", path, options);
}

async function apiWrite<T>(
  method: "POST" | "PATCH" | "DELETE",
  path: string,
  options: WriteRequestOptions = {},
): Promise<ApiResult<T>> {
  const fetcher = options.fetcher ?? fetch;
  const headers = buildHeaders(options);

  if (method !== "DELETE") {
    headers.set("Content-Type", "application/json");
  }

  try {
    const response = await fetcher(buildApiUrl(path), {
      method,
      headers,
      body: method === "DELETE" ? undefined : JSON.stringify(options.body ?? {}),
      cache: "no-store",
    });

    if (!response.ok) {
      return mapErrorResponse(response.status, await readSafeErrorMessage(response));
    }

    return {
      ok: true,
      status: response.status,
      data: (await response.json()) as T,
    };
  } catch {
    return {
      ok: false,
      status: null,
      code: "network_error",
      message: "Network request failed.",
    };
  }
}

async function readSafeErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    return typeof body.detail === "string" ? body.detail : DEFAULT_ERROR_MESSAGE;
  } catch {
    return DEFAULT_ERROR_MESSAGE;
  }
}

function mapErrorResponse(status: number, message: string): ApiError {
  return {
    ok: false,
    status,
    code: mapErrorCode(status, message),
    message,
  };
}

function mapErrorCode(status: number, message: string): ApiErrorCode {
  if (status === 401) {
    return "unauthenticated";
  }

  if (status === 400 && message.includes("required")) {
    return "workspace_missing";
  }

  if (status === 400 && message.includes("valid UUID")) {
    return "workspace_invalid";
  }

  if (status === 403 && message.includes("profile")) {
    return "profile_missing";
  }

  if (status === 403 && message.includes("selection is required")) {
    return "workspace_selection_required";
  }

  if (status === 403) {
    return "forbidden";
  }

  if (status === 404) {
    return "not_found";
  }

  return "unexpected_error";
}
