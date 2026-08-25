"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import {
  getCurrentSessionSummary,
  signOutCurrentSession,
  subscribeToAuthSessionChanges,
} from "@/lib/auth/auth-client";
import {
  APP_NAV_PRESENTATION,
  SETUP_NAV_PRESENTATION,
  getLocalBusinessPresentation,
} from "@/lib/dashboard/presentation-labels";
import type { StaffPermissionMap } from "@/lib/api/types";
import { canViewPresentationKey } from "@/lib/permissions";

export type BadgeTone = "good" | "warn" | "neutral" | "error";

export function StatusBadge({
  children,
  tone = "neutral",
}: {
  children: React.ReactNode;
  tone?: BadgeTone;
}) {
  const tones = {
    good: "border-blue-500/30 bg-blue-500/10 text-blue-200",
    warn: "border-amber-500/30 bg-amber-500/10 text-amber-200",
    neutral: "border-white/10 bg-white/[0.04] text-zinc-300",
    error: "border-rose-500/30 bg-rose-500/10 text-rose-200",
  };

  return (
    <span
      className={`inline-flex items-center rounded-full border px-3 py-1 text-[11px] font-medium leading-none ${tones[tone]}`}
    >
      {children}
    </span>
  );
}

export function AuthNavigation() {
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isChecking, setIsChecking] = useState(true);
  const [isSigningOut, setIsSigningOut] = useState(false);

  const refreshSession = useCallback(async () => {
    const session = await getCurrentSessionSummary();
    setIsAuthenticated(session.authenticated);
    setIsChecking(false);
  }, []);

  useEffect(() => {
    void refreshSession();
    const unsubscribe = subscribeToAuthSessionChanges(refreshSession);
    return unsubscribe;
  }, [refreshSession]);

  async function handleSignOut() {
    setIsSigningOut(true);
    await signOutCurrentSession();
    setIsAuthenticated(false);
    setIsSigningOut(false);
    router.replace("/login");
  }

  if (isChecking) {
    return <StatusBadge tone="neutral">Checking access</StatusBadge>;
  }

  if (isAuthenticated) {
    return (
      <div className="flex flex-wrap items-center gap-2">
        <StatusBadge tone="good">Signed in</StatusBadge>
        <button
          className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:-translate-y-0.5 hover:border-blue-500/60 hover:bg-white/[0.08] disabled:cursor-not-allowed disabled:opacity-60"
          disabled={isSigningOut}
          onClick={handleSignOut}
          type="button"
        >
          {isSigningOut ? "Signing out..." : "Logout"}
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-wrap items-center gap-2">
      <Link
        className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:-translate-y-0.5 hover:border-blue-500/60 hover:bg-white/[0.08]"
        href="/login"
      >
        Login
      </Link>
      <Link
        className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
        href="/signup"
      >
        Signup
      </Link>
    </div>
  );
}

export function BrandLogo({
  compact = false,
  logoOnly = false,
  size = "normal",
}: {
  compact?: boolean;
  logoOnly?: boolean;
  size?: "normal" | "large";
}) {
  const logoSize = compact ? "w-9 h-9" : size === "large" ? "w-28 h-20" : "w-10 h-10";

  return (
    <span className="flex items-center gap-3">
      <style jsx>{`
        @keyframes logo-float {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-3px); }
        }
        .brand-logo-shell {
          animation: logo-float 5.8s ease-in-out infinite;
        }
        .brand-logo-shell::before {
          background: radial-gradient(
            circle,
            rgba(59, 130, 246, 0.35),
            rgba(30, 80, 255, 0.18) 42%,
            transparent 72%
          );
          content: "";
          inset: -12px;
          opacity: 0.42;
          position: absolute;
          transition: opacity 180ms ease;
        }
        .brand-logo-shell:hover {
          transform: translateY(-2px) scale(1.03);
        }
        .brand-logo-shell:hover::before {
          opacity: 0.7;
        }
        .brand-logo-svg {
          color: #3b82f6;
          animation: logo-rotate 6s infinite ease-in-out;
        }
        @keyframes logo-rotate {
          0%, 100% { transform: rotate(0deg); }
          50% { transform: rotate(12deg); }
        }
        @media (prefers-reduced-motion: reduce) {
          .brand-logo-shell {
            animation: none;
          }
          .brand-logo-svg {
            animation: none;
          }
        }
      `}</style>
      <span
        className={`brand-logo-shell relative flex shrink-0 items-center justify-center overflow-visible transition duration-200 ${logoSize}`}
      >
        <svg className="brand-logo-svg relative z-10 w-full h-full" viewBox="-120 -120 240 240">
          <defs>
            <linearGradient id="brandWingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#60a5fa" />
              <stop offset="100%" stopColor="#3b82f6" />
            </linearGradient>
          </defs>
          <g fill="url(#brandWingGrad)">
            <g id="brand-left-wing">
              <path d="M -14,18 C -26,16 -34,10 -46,20 C -39,22 -31,24 -24,26 C -17,27 -15,24 -14,18 Z" />
              <path d="M -20,4 C -34,2 -46,-4 -60,0 C -53,4 -46,8 -38,12 C -29,15 -23,12 -20,4 Z" />
              <path d="M -24,-10 C -42,-14 -58,-22 -72,-20 C -66,-15 -58,-10 -50,-6 C -39,-2 -30,-4 -24,-10 Z" />
              <path d="M -26,-22 C -46,-28 -66,-38 -82,-40 C -76,-33 -66,-26 -56,-20 C -44,-14 -32,-16 -26,-22 Z" />
              <path d="M -26,-32 C -48,-40 -70,-52 -90,-60 C -85,-52 -74,-42 -63,-35 C -50,-28 -34,-28 -26,-32 Z" />
              <path d="M -25,-42 C -50,-52 -75,-68 -95,-80 C -90,-72 -80,-60 -68,-52 C -54,-44 -36,-39 -25,-42 Z" />
              <path d="M -20,-50 C -45,-62 -70,-80 -95,-100 C -93,-90 -83,-75 -70,-65 C -55,-55 -35,-48 -20,-50 Z" />
            </g>
            <use href="#brand-left-wing" transform="scale(-1, 1)" />
          </g>
        </svg>
      </span>
      {!logoOnly && (
        <span>
          <span className="block text-sm font-semibold tracking-tight text-white">
            Black Wings
          </span>
          <span className="block text-[11px] text-zinc-500">
            AI Business Operating System
          </span>
        </span>
      )}
    </span>
  );
}

export function ProductTopNav({
  children,
  mode = "app",
}: {
  children?: React.ReactNode;
  mode?: "app" | "setup";
}) {
  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-black/82 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center px-5 py-4 lg:px-8">
        <Link aria-label="Black Wings home" href="/">
          <BrandLogo logoOnly size="large" />
        </Link>
      </div>
    </header>
  );
}

export function AppShell({
  children,
  mode = "app",
  permissions,
  status,
}: {
  children: React.ReactNode;
  mode?: "app" | "setup";
  permissions?: StaffPermissionMap | null;
  status?: React.ReactNode;
}) {
  const navItems = (
    mode === "setup" ? SETUP_NAV_PRESENTATION : APP_NAV_PRESENTATION
  ).filter(([labelKey]) => canViewPresentationKey(permissions, labelKey));

  return (
    <main className="min-h-screen bg-black text-[#f7f0e3]">
      <div className="pointer-events-none fixed inset-0 bg-[radial-gradient(circle_at_50%_0%,rgba(59,130,246,0.12),transparent_34%),linear-gradient(180deg,#030303_0%,#080706_58%,#050504_100%)]" />
      <div className="relative border-b border-white/[0.08] bg-blue-500/10 px-4 py-2 text-center text-xs font-semibold text-blue-300">
        Black Wings workspace intelligence
      </div>
      <div className="relative mx-auto grid min-h-[calc(100vh-33px)] max-w-[1500px] lg:grid-cols-[244px_1fr]">
        <aside className="hidden border-r border-white/[0.08] bg-[#070b13]/60 p-6 backdrop-blur-2xl lg:flex lg:flex-col">
          <Link className="block" href="/">
            <BrandLogo />
          </Link>
          <nav className="mt-10 space-y-1">
            {navItems.map(([labelKey, href]) => (
              <Link
                className="flex rounded-xl px-3 py-2.5 text-sm text-zinc-400 transition hover:bg-blue-500/5 hover:text-white"
                href={href}
                key={href}
              >
                {getLocalBusinessPresentation(labelKey).label}
              </Link>
            ))}
          </nav>
          <div className="mt-auto rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3">
            <p className="text-[10px] font-medium uppercase tracking-[0.22em] text-[#3b82f6]">
              Workspace
            </p>
            <p className="mt-3 text-sm font-medium text-white">
              Secure workspace
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Your app opens after setup is complete.
            </p>
          </div>
        </aside>

        <section className="min-w-0 bg-black/42">
          <header className="flex flex-col gap-3 border-b border-white/[0.07] bg-[#070b13]/40 px-4 py-4 sm:flex-row sm:items-center sm:justify-between lg:px-8">
            <div className="flex items-center gap-3 lg:hidden">
              <Link href="/">
                <BrandLogo compact />
              </Link>
            </div>
            <div className="hidden sm:block" />
            <div className="flex flex-wrap items-center gap-2">
              <AuthNavigation />
            </div>
          </header>
          <div>{children}</div>
        </section>
      </div>
    </main>
  );
}

export function PublicShell({ children }: { children: React.ReactNode }) {
  return (
    <main className="min-h-screen overflow-x-hidden bg-black text-white">
      <header className="sticky top-0 z-50 border-b border-white/10 bg-black/74 backdrop-blur-2xl">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-4 md:flex-row md:items-center md:justify-between lg:px-8">
          <Link href="/">
            <BrandLogo />
          </Link>
          <nav className="flex flex-wrap items-center gap-5 text-sm font-medium text-zinc-300">
            <a className="transition hover:text-white" href="#solutions">
              Solutions
            </a>
            <a className="transition hover:text-white" href="#features">
              Features
            </a>
            <a className="transition hover:text-white" href="#pricing">
              Pricing
            </a>
          </nav>
          <div className="flex flex-wrap items-center gap-2">
            <Link
              className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:-translate-y-0.5 hover:border-blue-500/60 hover:bg-white/[0.08]"
              href="/login"
            >
              Login
            </Link>
            <Link
              className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
              href="/signup"
            >
              Get Started
            </Link>
          </div>
        </div>
      </header>
      {children}
    </main>
  );
}

export function AuthTopBar() {
  return (
    <header className="relative z-30 border-b border-white/10 bg-black/86 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5 lg:px-8">
        <Link href="/">
          <BrandLogo />
        </Link>
        <div className="flex items-center gap-2">
          <Link
            className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:-translate-y-0.5 hover:border-blue-500/60 hover:bg-white/[0.08]"
            href="/login"
          >
            Login
          </Link>
          <Link
            className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
            href="/signup"
          >
            Signup
          </Link>
        </div>
      </div>
    </header>
  );
}

export function CommandCoreVisual({
  compact = false,
  motion = 0,
}: {
  compact?: boolean;
  motion?: number;
}) {
  const motionProgress = Math.min(Math.max(motion / 900, 0), 1);
  const modules = [
    { label: "Ask AI", className: "left-[5%] top-[18%]", rotate: -8, x: -18, y: -22 },
    { label: "CRM", className: "right-[8%] top-[16%]", rotate: 8, x: 16, y: -18 },
    { label: "Stock", className: "left-[2%] bottom-[25%]", rotate: 7, x: -24, y: 16 },
    { label: "Payments", className: "right-[0%] bottom-[28%]", rotate: -9, x: 22, y: 18 },
    { label: "Documents", className: "left-[27%] bottom-[8%]", rotate: -4, x: -10, y: 24 },
    { label: "Reports", className: "right-[25%] bottom-[6%]", rotate: 5, x: 12, y: 22 },
  ];

  return (
    <div
      className={`group relative overflow-hidden rounded-[2rem] border border-white/10 bg-[#030305] shadow-[0_40px_140px_rgba(0,0,0,0.52)] ${
        compact ? "min-h-[310px]" : "min-h-[560px]"
      }`}
    >
      <style jsx>{`
        @keyframes core-drift {
          0%,
          100% {
            transform: translate3d(0, 0, 0) rotateX(58deg) rotateZ(-28deg);
          }
          50% {
            transform: translate3d(0, -12px, 0) rotateX(58deg) rotateZ(-22deg);
          }
        }
        @keyframes logo-pulse {
          0%,
          100% {
            transform: translateY(0) scale(1);
          }
          50% {
            transform: translateY(-8px) scale(1.025);
          }
        }
        @keyframes card-float {
          0%,
          100% {
            translate: 0 0;
          }
          50% {
            translate: 0 -10px;
          }
        }
        @media (prefers-reduced-motion: reduce) {
          .core-panel,
          .core-logo,
          .module-chip {
            animation: none;
          }
        }
        .module-chip:hover {
          scale: 1.04;
        }
        .core-logo-svg {
          color: #3b82f6;
          animation: logo-rotate 6s infinite ease-in-out;
        }
        @keyframes logo-rotate {
          0%, 100% { transform: rotate(0deg); }
          50% { transform: rotate(12deg); }
        }
      `}</style>
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_32%,rgba(59,130,246,0.18),transparent_26%),radial-gradient(circle_at_18%_82%,rgba(59,130,246,0.1),transparent_24%),linear-gradient(180deg,#07070b_0%,#010101_100%)]" />
      <div className="absolute inset-0 opacity-[0.18] [background-image:linear-gradient(rgba(255,255,255,0.14)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.14)_1px,transparent_1px)] [background-size:46px_46px] [transform:perspective(760px)_rotateX(64deg)_scale(1.55)] [transform-origin:center_78%]" />
      <div className="absolute left-1/2 top-[48%] h-[360px] w-[360px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-blue-500/10 bg-blue-500/[0.01] blur-[1px]" />
      <div className="absolute left-1/2 top-[48%] h-[250px] w-[250px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/10 bg-white/[0.025] shadow-[0_0_120px_rgba(59,130,246,0.15)]" />
      <div className="core-panel absolute left-1/2 top-[48%] h-52 w-72 -translate-x-1/2 -translate-y-1/2 rounded-[2rem] border border-white/16 bg-[linear-gradient(135deg,rgba(255,255,255,0.12),rgba(255,255,255,0.025))] shadow-[0_32px_120px_rgba(0,0,0,0.74),0_0_90px_rgba(59,130,246,0.15)] backdrop-blur-xl [animation:core-drift_7s_ease-in-out_infinite] [transform-style:preserve-3d]">
        <div className="absolute inset-x-8 top-7 h-px bg-gradient-to-r from-transparent via-white/35 to-transparent" />
        <div className="absolute bottom-5 left-7 right-7 grid grid-cols-3 gap-2">
          {[0, 1, 2].map((item) => (
            <span
              className="h-2 rounded-full bg-white/[0.12]"
              key={item}
            />
          ))}
        </div>
      </div>
      <div className="core-logo absolute left-1/2 top-[46%] flex h-36 w-44 -translate-x-1/2 -translate-y-1/2 items-center justify-center drop-shadow-[0_0_42px_rgba(59,130,246,0.3)] [animation:logo-pulse_6s_ease-in-out_infinite]">
        <svg className="core-logo-svg w-28 h-28" viewBox="-120 -120 240 240">
          <defs>
            <linearGradient id="coreWingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#60a5fa" />
              <stop offset="100%" stopColor="#3b82f6" />
            </linearGradient>
          </defs>
          <g fill="url(#coreWingGrad)">
            <g id="brand-left-wing">
              <path d="M -14,18 C -26,16 -34,10 -46,20 C -39,22 -31,24 -24,26 C -17,27 -15,24 -14,18 Z" />
              <path d="M -20,4 C -34,2 -46,-4 -60,0 C -53,4 -46,8 -38,12 C -29,15 -23,12 -20,4 Z" />
              <path d="M -24,-10 C -42,-14 -58,-22 -72,-20 C -66,-15 -58,-10 -50,-6 C -39,-2 -30,-4 -24,-10 Z" />
              <path d="M -26,-22 C -46,-28 -66,-38 -82,-40 C -76,-33 -66,-26 -56,-20 C -44,-14 -32,-16 -26,-22 Z" />
              <path d="M -26,-32 C -48,-40 -70,-52 -90,-60 C -85,-52 -74,-42 -63,-35 C -50,-28 -34,-28 -26,-32 Z" />
              <path d="M -25,-42 C -50,-52 -75,-68 -95,-80 C -90,-72 -80,-60 -68,-52 C -54,-44 -36,-39 -25,-42 Z" />
              <path d="M -20,-50 C -45,-62 -70,-80 -95,-100 C -93,-90 -83,-75 -70,-65 C -55,-55 -35,-48 -20,-50 Z" />
            </g>
            <use href="#brand-left-wing" transform="scale(-1, 1)" />
          </g>
        </svg>
      </div>
      {modules.map((module, index) => (
        <div
          className={`module-chip absolute hidden rounded-2xl border border-white/12 bg-white/[0.07] px-4 py-3 text-xs font-semibold text-zinc-100 shadow-[0_18px_70px_rgba(0,0,0,0.35)] backdrop-blur-xl transition duration-300 group-hover:-translate-y-1 sm:block ${module.className}`}
          key={module.label}
          style={{
            animation: `card-float ${5.5 + index * 0.45}s ease-in-out infinite`,
            transform: `translate3d(${module.x * motionProgress}px, ${module.y * motionProgress}px, 0) rotate(${module.rotate + motionProgress * (index % 2 === 0 ? 8 : -8)}deg)`,
          }}
        >
          {module.label}
        </div>
      ))}
      <div className="absolute bottom-6 left-6 right-6 grid gap-3 sm:hidden">
        <div className="grid grid-cols-3 gap-2">
          {modules.slice(0, 6).map((module) => (
            <span
              className="rounded-2xl border border-white/10 bg-white/[0.06] px-2 py-2 text-center text-[10px] font-semibold text-zinc-200"
              key={module.label}
            >
              {module.label}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

export function SurfaceCard({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-3xl border border-white/10 bg-white/[0.045] p-6 shadow-[0_24px_90px_rgba(0,0,0,0.2)] ${className}`}
    >
      {children}
    </section>
  );
}

export function AuthShell({
  children,
  eyebrow,
  title,
  subtitle,
}: {
  children: React.ReactNode;
  eyebrow: string;
  title: string;
  subtitle: string;
}) {
  return (
    <main className="min-h-screen bg-black text-white">
      <div className="relative border-b border-white/[0.08] bg-blue-500/10 px-4 py-2 text-center text-xs font-semibold text-blue-300">
        Black Wings workspace intelligence
      </div>
      <AuthTopBar />
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_70%_28%,rgba(59,130,246,0.18),transparent_25%),linear-gradient(180deg,#020202_0%,#000_100%)]" />
        <div className="relative mx-auto grid min-h-[calc(100vh-96px)] max-w-7xl items-center gap-10 px-5 py-12 lg:grid-cols-[0.85fr_1.15fr] lg:px-8">
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.28em] text-[#93c5fd]">
              {eyebrow}
            </p>
            <h1 className="mt-5 max-w-xl text-4xl font-semibold tracking-[-0.045em] sm:text-5xl">
              {title}
            </h1>
            <p className="mt-5 max-w-lg text-sm leading-6 text-zinc-400">
              {subtitle}
            </p>
            <div className="mt-8 max-w-md rounded-3xl border border-white/10 bg-white/[0.045] p-5 shadow-[0_30px_120px_rgba(0,0,0,0.34)] backdrop-blur">
              {children}
            </div>
          </div>
          <CommandCoreVisual compact />
        </div>
      </section>
    </main>
  );
}
