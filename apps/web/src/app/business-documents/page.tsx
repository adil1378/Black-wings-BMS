"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ChangeEvent, FormEvent, useCallback, useEffect, useState } from "react";

import {
  AppShell,
  CommandCoreVisual,
  StatusBadge,
  SurfaceCard,
} from "@/components/black-wings-design";
import {
  isBusinessProfileComplete,
  markDocumentsSetupComplete,
} from "@/components/workflow/workflow-state";
import {
  deleteBusinessDocument,
  getBusinessDocuments,
  getCurrentStaffPermissions,
  getCurrentWorkspaceContext,
  markBusinessDocumentsSetupComplete,
  uploadBusinessDocument,
} from "@/lib/api/context";
import type {
  ApiResult,
  BusinessDocumentCategory,
  BusinessDocumentListResponse,
  BusinessDocumentSummary,
  StaffPermissionMap,
} from "@/lib/api/types";
import { getCurrentAccessToken } from "@/lib/auth/auth-client";
import {
  clearWorkspacePreference,
  readWorkspacePreference,
} from "@/lib/dashboard/workspace-preference";
import { canManage, canView } from "@/lib/permissions";

const documentCategories: BusinessDocumentCategory[] = [
  "Business Documents",
  "Product Lists",
  "Customer Files",
  "Invoices and Bills",
  "Policies and SOPs",
  "FAQs and Support Knowledge",
  "Sales and Marketing Material",
  "Other",
];

const allowedFileTypes = ".pdf,.txt,.csv,.xlsx,.doc,.docx,.png,.jpg,.jpeg";

type PageState =
  | "loading"
  | "login_required"
  | "business_required"
  | "access_restricted"
  | "error"
  | "ready";
type UploadState =
  | { status: "idle"; message?: string }
  | { status: "loading"; message: string }
  | { status: "success"; message: string }
  | { status: "error"; message: string };

function formatFileSize(sizeBytes: number | null) {
  if (!sizeBytes) {
    return "Unknown size";
  }

  if (sizeBytes < 1024 * 1024) {
    return `${Math.max(1, Math.round(sizeBytes / 1024))} KB`;
  }

  return `${(sizeBytes / (1024 * 1024)).toFixed(1)} MB`;
}

function safeErrorMessage(result: ApiResult<unknown>) {
  return result.ok ? "" : result.message || "Request failed.";
}

export default function BusinessDocumentsPage() {
  const router = useRouter();
  const [pageState, setPageState] = useState<PageState>("loading");
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [permissions, setPermissions] = useState<StaffPermissionMap | null>(null);
  const [workspaceHint, setWorkspaceHint] = useState<string | undefined>();
  const [documentsState, setDocumentsState] = useState<
    ApiResult<BusinessDocumentListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [category, setCategory] =
    useState<BusinessDocumentCategory>("Business Documents");
  const [title, setTitle] = useState("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadState, setUploadState] = useState<UploadState>({
    status: "idle",
  });
  const [completionState, setCompletionState] = useState<UploadState>({
    status: "idle",
  });

  const loadDocuments = useCallback(
    async (token: string, hint?: string) => {
      setDocumentsState({ status: "loading" });
      const result = await getBusinessDocuments({
        token,
        workspaceId: hint,
      });
      setDocumentsState(result);
      if (result.ok && result.data.setup_complete) {
        markDocumentsSetupComplete();
      }
      return result;
    },
    [],
  );

  useEffect(() => {
    async function loadState() {
      const token = await getCurrentAccessToken();
      if (!token) {
        setPageState("login_required");
        return;
      }

      let hint = readWorkspacePreference() ?? undefined;
      setAccessToken(token);

      let workspaceResult = await getCurrentWorkspaceContext({
        token,
        workspaceId: hint,
      });

      if (hint && !workspaceResult.ok) {
        clearWorkspacePreference();
        hint = undefined;
        workspaceResult = await getCurrentWorkspaceContext({ token });
      } else if (
        hint &&
        workspaceResult.ok &&
        !isBusinessProfileComplete(workspaceResult.data.setup)
      ) {
        const defaultWorkspaceResult = await getCurrentWorkspaceContext({
          token,
        });
        if (
          defaultWorkspaceResult.ok &&
          isBusinessProfileComplete(defaultWorkspaceResult.data.setup)
        ) {
          clearWorkspacePreference();
          hint = undefined;
          workspaceResult = defaultWorkspaceResult;
        }
      }

      setWorkspaceHint(hint);

      if (!workspaceResult.ok) {
        setPageState("error");
        return;
      }

      if (!isBusinessProfileComplete(workspaceResult.data.setup)) {
        setPageState("business_required");
        return;
      }

      const permissionsResult = await getCurrentStaffPermissions({
        token,
        workspaceId: workspaceResult.data.workspace.id,
      });
      const nextPermissions = permissionsResult.ok
        ? permissionsResult.data.permissions
        : null;
      setPermissions(nextPermissions);

      if (permissionsResult.ok && !canView(nextPermissions, "documents")) {
        setPageState("access_restricted");
        return;
      }

      if (workspaceResult.data.setup.documents_setup_complete) {
        markDocumentsSetupComplete();
      }

      setPageState("ready");
      await loadDocuments(token, hint);
    }

    void loadState();
  }, [loadDocuments, router]);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    setSelectedFile(event.target.files?.[0] ?? null);
    setUploadState({ status: "idle" });
  }

  async function handleUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!accessToken || !selectedFile) {
      setUploadState({
        status: "error",
        message: "Choose a file before uploading.",
      });
      return;
    }

    const formData = new FormData();
    formData.set("file", selectedFile);
    formData.set("category", category);
    if (title.trim()) {
      formData.set("title", title.trim());
    }

    setUploadState({ status: "loading", message: "Uploading document..." });
    const result = await uploadBusinessDocument({
      token: accessToken,
      workspaceId: workspaceHint,
      formData,
    });

    if (!result.ok) {
      setUploadState({ status: "error", message: safeErrorMessage(result) });
      return;
    }

    setTitle("");
    setSelectedFile(null);
    setUploadState({ status: "success", message: "Document uploaded." });
    await loadDocuments(accessToken, workspaceHint);
  }

  async function handleDelete(document: BusinessDocumentSummary) {
    if (!accessToken) {
      return;
    }

    if (!window.confirm(`Delete ${document.file_name}?`)) {
      return;
    }

    setUploadState({ status: "loading", message: "Deleting document..." });
    const result = await deleteBusinessDocument({
      token: accessToken,
      workspaceId: workspaceHint,
      documentId: document.id,
    });

    if (!result.ok) {
      setUploadState({ status: "error", message: safeErrorMessage(result) });
      return;
    }

    setUploadState({ status: "success", message: "Document deleted." });
    await loadDocuments(accessToken, workspaceHint);
  }

  async function completeSetup() {
    if (!accessToken) {
      setCompletionState({
        status: "error",
        message: "Sign in before continuing.",
      });
      return;
    }

    setCompletionState({
      status: "loading",
      message: "Saving setup progress...",
    });

    const result = await markBusinessDocumentsSetupComplete({
      token: accessToken,
      workspaceId: workspaceHint,
    });
    if (!result.ok) {
      setCompletionState({
        status: "error",
        message: "Setup completion could not be saved. Please try again.",
      });
      return;
    }

    const workspaceResult = await getCurrentWorkspaceContext({
      token: accessToken,
      workspaceId: workspaceHint,
    });
    if (
      !workspaceResult.ok ||
      !workspaceResult.data.setup.documents_setup_complete
    ) {
      setCompletionState({
        status: "error",
        message: "Setup was saved, but the workspace status did not refresh yet.",
      });
      return;
    }

    markDocumentsSetupComplete();
    setCompletionState({
      status: "success",
      message: "Documents setup saved.",
    });
    router.push("/");
  }

  const documentsReady = documentsState.status !== "loading" && documentsState.ok;
  const documents = documentsReady ? documentsState.data.documents : [];
  const canContinue = documents.length > 0;
  const canManageDocuments = canManage(permissions, "documents");

  return (
    <AppShell
      mode="setup"
      permissions={permissions}
      status={<StatusBadge tone="neutral">Knowledge setup</StatusBadge>}
    >
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_30%,rgba(143,92,255,0.22),transparent_25%),linear-gradient(180deg,#020202_0%,#000_100%)]" />
        <div className="relative mx-auto grid max-w-7xl items-center gap-10 px-5 py-14 lg:grid-cols-[0.9fr_1.1fr] lg:px-8">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.28em] text-[#b79cff]">
              Business documents
            </p>
            <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-[-0.045em] sm:text-6xl">
              Build the knowledge base for your AI Business Brain.
            </h1>
            <p className="mt-5 max-w-xl text-sm leading-6 text-zinc-400">
              Upload real business files now. AI reading and RAG processing will connect in a later phase.
            </p>
            {pageState === "login_required" ? (
              <Link
                className="mt-8 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                href="/login"
              >
                Sign in
              </Link>
            ) : pageState === "business_required" ? (
              <Link
                className="mt-8 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                href="/business-profile"
              >
                Complete Business Profile
              </Link>
            ) : pageState === "error" ? (
              <div className="mt-8 rounded-2xl border border-rose-300/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
                Your workspace could not be verified. Refresh the page to try
                again.
              </div>
            ) : pageState === "access_restricted" ? (
              <div className="mt-8 rounded-2xl border border-[#d7b56d]/25 bg-[#d7b56d]/10 px-4 py-3 text-sm text-[#fff0bd]">
                You do not have access to this area. Ask the business owner to update your access.
              </div>
            ) : pageState === "ready" ? (
              <div className="mt-8 flex flex-wrap gap-3">
                {canManageDocuments && (
                <button
                  className={`inline-flex rounded-full px-5 py-3 text-sm font-semibold transition ${
                    canContinue
                      ? "bg-white text-black hover:-translate-y-0.5 hover:bg-zinc-200"
                      : "cursor-not-allowed border border-white/15 bg-white/[0.04] text-zinc-300"
                  }`}
                  disabled={!canContinue || completionState.status === "loading"}
                  onClick={() => void completeSetup()}
                  type="button"
                >
                  {completionState.status === "loading"
                    ? "Saving..."
                    : "Continue to Dashboard"}
                </button>
                )}
                {canManageDocuments && (
                <button
                  className="inline-flex rounded-full border border-white/15 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 hover:bg-white/[0.08]"
                  disabled={completionState.status === "loading"}
                  onClick={() => void completeSetup()}
                  type="button"
                >
                  Skip documents for now
                </button>
                )}
              </div>
            ) : (
              <span className="mt-8 inline-flex rounded-full border border-white/15 bg-white/[0.05] px-5 py-3 text-sm font-semibold text-white">
                Checking setup...
              </span>
            )}
            {completionState.message && (
              <p
                className={`mt-4 rounded-2xl border px-4 py-3 text-sm ${
                  completionState.status === "error"
                    ? "border-rose-300/30 bg-rose-500/10 text-rose-100"
                    : "border-[#8f5cff]/35 bg-[#8f5cff]/10 text-[#f1eaff]"
                }`}
              >
                {completionState.message}
              </p>
            )}
          </div>
          <CommandCoreVisual compact />
        </div>
      </section>

      {pageState === "ready" && (
        <section className="border-t border-white/10 bg-black px-5 py-12 lg:px-8">
          <div className="mx-auto grid max-w-7xl gap-6 lg:grid-cols-[0.9fr_1.1fr]">
            {canManageDocuments && (
            <SurfaceCard>
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#b79cff]">
                    Upload
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold tracking-[-0.03em] text-white">
                    Add a business document
                  </h2>
                </div>
                <StatusBadge tone="neutral">10MB max</StatusBadge>
              </div>
              <form className="mt-6 space-y-4" onSubmit={handleUpload}>
                <label className="block space-y-2 text-sm">
                  <span className="text-zinc-300">Category</span>
                  <select
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) =>
                      setCategory(event.target.value as BusinessDocumentCategory)
                    }
                    value={category}
                  >
                    {documentCategories.map((documentCategory) => (
                      <option key={documentCategory} value={documentCategory}>
                        {documentCategory}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="block space-y-2 text-sm">
                  <span className="text-zinc-300">Title optional</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                    onChange={(event) => setTitle(event.target.value)}
                    placeholder="Sales policy, product sheet, invoice batch..."
                    value={title}
                  />
                </label>
                <label className="block space-y-2 text-sm">
                  <span className="text-zinc-300">File</span>
                  <input
                    accept={allowedFileTypes}
                    className="w-full rounded-2xl border border-dashed border-white/15 bg-black/50 px-4 py-5 text-sm text-zinc-300 outline-none transition file:mr-4 file:rounded-full file:border-0 file:bg-white file:px-4 file:py-2 file:text-sm file:font-semibold file:text-black focus:border-[#8f5cff]/70"
                    onChange={handleFileChange}
                    type="file"
                  />
                </label>
                <button
                  className="w-full rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
                  disabled={uploadState.status === "loading"}
                  type="submit"
                >
                  {uploadState.status === "loading"
                    ? uploadState.message
                    : "Upload document"}
                </button>
              </form>
              {uploadState.message && (
                <p
                  className={`mt-4 rounded-2xl border px-4 py-3 text-sm ${
                    uploadState.status === "error"
                      ? "border-rose-300/30 bg-rose-500/10 text-rose-100"
                      : "border-[#8f5cff]/35 bg-[#8f5cff]/10 text-[#f1eaff]"
                  }`}
                >
                  {uploadState.message}
                </p>
              )}
            </SurfaceCard>
            )}

            <SurfaceCard>
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-xs font-medium uppercase tracking-[0.24em] text-[#b79cff]">
                    Uploaded documents
                  </p>
                  <h2 className="mt-3 text-2xl font-semibold tracking-[-0.03em] text-white">
                    Knowledge files
                  </h2>
                </div>
                <StatusBadge tone={documents.length ? "good" : "neutral"}>
                  {documents.length} uploaded
                </StatusBadge>
              </div>

              {documentsState.status === "loading" ? (
                <p className="mt-6 text-sm text-zinc-500">Loading documents...</p>
              ) : !documentsState.ok ? (
                <p className="mt-6 rounded-2xl border border-rose-300/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
                  {safeErrorMessage(documentsState)}
                </p>
              ) : documents.length === 0 ? (
                <div className="mt-6 rounded-3xl border border-white/10 bg-black/40 p-5">
                  <p className="text-sm font-semibold text-white">
                    No documents uploaded yet.
                  </p>
                  <p className="mt-2 text-sm leading-6 text-zinc-500">
                    Upload at least one real document or skip this step for now.
                  </p>
                </div>
              ) : (
                <div className="mt-6 space-y-3">
                  {documents.map((document) => (
                    <article
                      className="rounded-3xl border border-white/10 bg-black/40 p-4"
                      key={document.id}
                    >
                      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                        <div>
                          <p className="text-sm font-semibold text-white">
                            {document.title || document.file_name}
                          </p>
                          <p className="mt-1 text-xs text-zinc-500">
                            {document.category} · {formatFileSize(document.size_bytes)}
                          </p>
                          <p className="mt-2 text-xs text-[#f6e9c7]">
                            Ready for AI reading soon
                          </p>
                        </div>
                        <div className="flex items-center gap-2">
                          <StatusBadge tone="good">Uploaded</StatusBadge>
                          {canManageDocuments && (
                          <button
                            className="rounded-full border border-white/15 bg-white/[0.04] px-3 py-2 text-xs font-semibold text-zinc-100 transition hover:border-rose-300/40 hover:text-rose-100"
                            onClick={() => void handleDelete(document)}
                            type="button"
                          >
                            Delete
                          </button>
                          )}
                        </div>
                      </div>
                    </article>
                  ))}
                </div>
              )}
            </SurfaceCard>
          </div>
        </section>
      )}
    </AppShell>
  );
}
