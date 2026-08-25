"use client";

import Link from "next/link";

import { AppShell, StatusBadge, SurfaceCard } from "@/components/black-wings-design";

export function SetupGate({
  businessProfileComplete,
  documentsSetupComplete,
}: {
  businessProfileComplete: boolean;
  documentsSetupComplete: boolean;
}) {
  const nextHref = businessProfileComplete
    ? "/business-documents"
    : "/business-profile";
  const nextLabel = businessProfileComplete
    ? "Continue to Business Documents"
    : "Complete Business Profile";

  return (
    <AppShell
      mode="setup"
      status={<StatusBadge tone="warn">Setup required</StatusBadge>}
    >
      <section className="mx-auto max-w-5xl px-5 py-16 lg:px-8">
        <div className="rounded-[2rem] border border-white/10 bg-white/[0.045] p-8 shadow-[0_40px_140px_rgba(0,0,0,0.36)]">
          <p className="text-xs font-semibold uppercase tracking-[0.28em] text-[#a98cff]">
            Black Wings setup
          </p>
          <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-[-0.05em] text-white sm:text-5xl">
            Finish the setup steps before opening the main app.
          </h1>
          <p className="mt-5 max-w-2xl text-sm leading-6 text-zinc-400">
            Black Wings uses your verified business profile and knowledge setup to prepare the AI Business Brain.
          </p>
          <div className="mt-8 grid gap-4 md:grid-cols-2">
            <SurfaceCard>
              <StatusBadge tone={businessProfileComplete ? "good" : "warn"}>
                {businessProfileComplete ? "Complete" : "Required"}
              </StatusBadge>
              <h2 className="mt-5 text-xl font-semibold text-white">
                Business Profile
              </h2>
              <p className="mt-3 text-sm leading-6 text-zinc-500">
                Business name, type, industry, team size, and location.
              </p>
            </SurfaceCard>
            <SurfaceCard>
              <StatusBadge tone={documentsSetupComplete ? "good" : "warn"}>
                {documentsSetupComplete ? "Complete" : "Next step"}
              </StatusBadge>
              <h2 className="mt-5 text-xl font-semibold text-white">
                Business Documents
              </h2>
              <p className="mt-3 text-sm leading-6 text-zinc-500">
                Prepare documents and knowledge categories for future AI retrieval.
              </p>
            </SurfaceCard>
          </div>
          <Link
            className="mt-8 inline-flex rounded-full bg-white px-6 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
            href={nextHref}
          >
            {nextLabel}
          </Link>
        </div>
      </section>
    </AppShell>
  );
}
