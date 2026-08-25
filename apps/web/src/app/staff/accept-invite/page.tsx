"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { AppShell, StatusBadge } from "@/components/black-wings-design";
import { acceptStaffInvite, previewStaffInvite } from "@/lib/api/context";
import type { ApiResult, StaffInvitePreview } from "@/lib/api/types";
import { getCurrentAccessToken } from "@/lib/auth/auth-client";

type AcceptState =
  | { status: "loading" }
  | { status: "ready"; preview: StaffInvitePreview; authenticated: boolean }
  | { status: "accepted" }
  | { status: "error"; message: string };

function safeInviteMessage(result: ApiResult<unknown>): string {
  if (!result.ok && result.status === 401) {
    return "Sign in or create an account to accept this invite.";
  }
  return "This invite is no longer valid. Please ask the business owner to send a new invite.";
}

export default function AcceptStaffInvitePage() {
  const router = useRouter();
  const [state, setState] = useState<AcceptState>({ status: "loading" });
  const [mutationState, setMutationState] = useState<
    "idle" | "loading" | "error"
  >("idle");

  const token = useMemo(() => {
    if (typeof window === "undefined") {
      return "";
    }
    return new URLSearchParams(window.location.search).get("token") ?? "";
  }, []);

  useEffect(() => {
    let active = true;

    async function loadInvite() {
      if (!token) {
        setState({
          status: "error",
          message:
            "This invite is no longer valid. Please ask the business owner to send a new invite.",
        });
        return;
      }

      const [previewResult, accessToken] = await Promise.all([
        previewStaffInvite({ token }),
        getCurrentAccessToken(),
      ]);

      if (!active) {
        return;
      }

      if (!previewResult.ok) {
        setState({
          status: "error",
          message: safeInviteMessage(previewResult),
        });
        return;
      }

      setState({
        status: "ready",
        preview: previewResult.data,
        authenticated: Boolean(accessToken),
      });
    }

    void loadInvite();
    return () => {
      active = false;
    };
  }, [token]);

  async function acceptInvite() {
    const accessToken = await getCurrentAccessToken();
    if (!accessToken) {
      setState({
        status: "error",
        message: "Sign in or create an account to accept this invite.",
      });
      return;
    }

    setMutationState("loading");
    const result = await acceptStaffInvite({
      token: accessToken,
      inviteToken: token,
    });
    if (!result.ok) {
      setMutationState("error");
      setState({
        status: "error",
        message: safeInviteMessage(result),
      });
      return;
    }

    setMutationState("idle");
    setState({ status: "accepted" });
  }

  return (
    <AppShell
      mode="app"
      status={<StatusBadge tone="neutral">Staff invite</StatusBadge>}
    >
      <div className="flex min-h-[calc(100vh-6rem)] items-center justify-center p-4 lg:p-8">
        <section className="w-full max-w-2xl rounded-[1.5rem] border border-white/[0.08] bg-black/75 p-6 shadow-[0_30px_120px_rgba(0,0,0,0.38)]">
          {state.status === "loading" ? (
            <div className="space-y-4">
              <div className="h-5 w-36 animate-pulse rounded-full bg-white/10" />
              <div className="h-10 w-2/3 animate-pulse rounded-2xl bg-white/10" />
              <div className="h-28 animate-pulse rounded-2xl bg-white/[0.06]" />
            </div>
          ) : state.status === "accepted" ? (
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                Invite accepted
              </p>
              <h1 className="mt-3 text-2xl font-semibold text-[#fff5dc]">
                You are connected to the workspace.
              </h1>
              <p className="mt-3 text-sm leading-6 text-zinc-400">
                Your staff access is ready. You can now continue to the
                dashboard.
              </p>
              <button
                className="mt-6 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                onClick={() => router.push("/")}
                type="button"
              >
                Go to Dashboard
              </button>
            </div>
          ) : state.status === "error" ? (
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                Staff invite
              </p>
              <h1 className="mt-3 text-2xl font-semibold text-[#fff5dc]">
                Invite unavailable
              </h1>
              <p className="mt-3 text-sm leading-6 text-zinc-400">
                {state.message}
              </p>
              <div className="mt-6 flex flex-wrap gap-3">
                <Link
                  className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                  href="/login"
                >
                  Sign in
                </Link>
                <Link
                  className="rounded-full border border-white/10 px-5 py-3 text-sm font-semibold text-zinc-300 transition hover:bg-white/[0.06]"
                  href="/signup"
                >
                  Create account
                </Link>
                <Link
                  className="rounded-full border border-white/10 px-5 py-3 text-sm font-semibold text-zinc-300 transition hover:bg-white/[0.06]"
                  href="/"
                >
                  Back to Dashboard
                </Link>
              </div>
            </div>
          ) : (
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                Staff invite
              </p>
              <h1 className="mt-3 text-2xl font-semibold text-[#fff5dc]">
                Accept staff invite
              </h1>
              <p className="mt-3 text-sm leading-6 text-zinc-400">
                You have been invited to join this business workspace.
              </p>

              <div className="mt-6 grid gap-3 rounded-2xl border border-white/[0.08] bg-white/[0.03] p-4 text-sm text-zinc-300 sm:grid-cols-2">
                <div>
                  <p className="text-xs text-zinc-500">Business</p>
                  <p className="mt-1 font-medium text-[#fff5dc]">
                    {state.preview.workspace_name || "Business workspace"}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-zinc-500">Staff name</p>
                  <p className="mt-1 font-medium text-[#fff5dc]">
                    {state.preview.staff_member_name}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-zinc-500">Role</p>
                  <p className="mt-1 font-medium text-[#fff5dc]">
                    {state.preview.role}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-zinc-500">Expires</p>
                  <p className="mt-1 font-medium text-[#fff5dc]">
                    {new Date(state.preview.expires_at).toLocaleDateString()}
                  </p>
                </div>
                {(state.preview.email || state.preview.phone) && (
                  <div className="sm:col-span-2">
                    <p className="text-xs text-zinc-500">Contact</p>
                    <p className="mt-1 font-medium text-[#fff5dc]">
                      {[state.preview.email, state.preview.phone]
                        .filter(Boolean)
                        .join(" / ")}
                    </p>
                  </div>
                )}
              </div>

              {!state.authenticated ? (
                <div className="mt-6 rounded-2xl border border-white/10 bg-black/35 p-4">
                  <p className="text-sm text-zinc-300">
                    Sign in or create an account to accept this invite.
                  </p>
                  <Link
                    className="mt-4 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                    href="/login"
                  >
                    Sign in
                  </Link>
                  <Link
                    className="ml-3 mt-4 inline-flex rounded-full border border-white/10 px-5 py-3 text-sm font-semibold text-zinc-300 transition hover:bg-white/[0.06]"
                    href="/signup"
                  >
                    Create account
                  </Link>
                </div>
              ) : (
                <button
                  className="mt-6 rounded-full bg-[#d7b56d] px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-[#f0cf82] disabled:cursor-not-allowed disabled:opacity-60"
                  disabled={mutationState === "loading"}
                  onClick={acceptInvite}
                  type="button"
                >
                  {mutationState === "loading" ? "Accepting..." : "Accept Invite"}
                </button>
              )}

              {mutationState === "error" && (
                <p className="mt-4 text-sm text-red-300">
                  This invite is no longer valid. Please ask the business owner
                  to send a new invite.
                </p>
              )}
            </div>
          )}
        </section>
      </div>
    </AppShell>
  );
}
