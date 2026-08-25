"use client";

import Link from "next/link";

import { BrandLogo, StatusBadge, SurfaceCard } from "@/components/black-wings-design";

const ownerSections = [
  "User management",
  "Business overview",
  "User credits",
  "Subscription status",
  "Service requests",
  "Usage overview",
  "Platform settings",
  "Internal notes",
];

export function OwnerAdminPage() {
  return (
    <main className="min-h-screen bg-black text-white">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_50%_0%,rgba(143,92,255,0.18),transparent_34%),linear-gradient(180deg,#030303_0%,#060505_100%)]" />
      <header className="relative border-b border-white/10 bg-black/82 px-5 py-5 backdrop-blur-xl lg:px-8">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <BrandLogo />
          <Link
            className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:border-[#8f5cff]/60 hover:bg-white/[0.08]"
            href="/"
          >
            Back to Black Wings
          </Link>
        </div>
      </header>
      <section className="relative mx-auto max-w-6xl px-5 py-16 lg:px-8">
        <StatusBadge tone="warn">Restricted placeholder</StatusBadge>
        <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-[-0.055em] sm:text-5xl">
          Owner admin access requires verified owner role.
        </h1>
        <p className="mt-5 max-w-2xl text-sm leading-6 text-zinc-400">
          This area is reserved for Black Wings platform operations. Owner role verification and real admin data are not enabled in the frontend.
        </p>
        <div className="mt-10 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {ownerSections.map((section) => (
            <SurfaceCard key={section}>
              <h2 className="text-base font-semibold text-white">{section}</h2>
              <p className="mt-3 text-sm leading-6 text-zinc-500">
                Access will remain locked until verified owner permissions are available.
              </p>
            </SurfaceCard>
          ))}
        </div>
      </section>
    </main>
  );
}
