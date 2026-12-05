"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Activity,
  BadgeCheck,
  BookOpen,
  ChevronRight,
  Database,
  FlaskConical,
  Code2,
  Gauge,
  LayoutDashboard,
  Menu,
  Microscope,
  ShieldAlert,
  Sparkles,
  Target,
  X,
} from "lucide-react";

import { cn } from "@/lib/utils";

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/data", label: "Data provenance", icon: Database },
  { href: "/formulation", label: "Formulation studio", icon: FlaskConical },
  { href: "/compression", label: "Compression lab", icon: Gauge },
  { href: "/models", label: "Quality models", icon: Activity },
  { href: "/explainability", label: "Explainability", icon: Sparkles },
  { href: "/optimization", label: "Optimization", icon: Target },
  { href: "/risk", label: "OOS & risk", icon: ShieldAlert },
  { href: "/methods", label: "Methods & limits", icon: BookOpen },
];

function Brand() {
  return (
    <Link href="/" className="group flex items-center gap-3">
      <div className="relative grid h-11 w-11 place-items-center rounded-2xl border border-teal/25 bg-gradient-to-br from-teal/20 via-cyan/10 to-violet/10 shadow-[0_0_30px_rgba(45,212,191,0.12)]">
        <Microscope className="h-5 w-5 text-teal" />
        <span className="absolute -right-1 -top-1 h-2.5 w-2.5 rounded-full bg-teal shadow-[0_0_12px_#2dd4bf]" />
      </div>
      <div>
        <div className="display text-[15px] font-bold leading-none text-white">
          Pharma<span className="text-teal">.</span>Intelligence
        </div>
        <div className="mt-1 text-[10px] font-semibold uppercase tracking-[0.19em] text-muted">
          Manufacturing · 03
        </div>
      </div>
    </Link>
  );
}

function Sidebar({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();
  return (
    <div className="flex h-full flex-col px-4 pb-5 pt-6">
      <Brand />
      <div className="mt-8 px-3 text-[10px] font-bold uppercase tracking-[0.18em] text-muted/70">
        Workspace
      </div>
      <nav className="mt-3 flex flex-1 flex-col gap-1 overflow-y-auto scrollbar-thin">
        {NAV.map((item) => {
          const active = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              className={cn("nav-item", active && "nav-item-active")}
            >
              <Icon className={cn("h-4 w-4 shrink-0", active ? "text-teal" : "text-muted")} />
              <span className="flex-1">{item.label}</span>
              {active ? <ChevronRight className="h-3.5 w-3.5 text-teal/80" /> : null}
            </Link>
          );
        })}
      </nav>

      <div className="mt-5 rounded-2xl border border-teal/15 bg-gradient-to-br from-teal/[0.07] to-transparent p-4">
        <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.14em] text-teal">
          <BadgeCheck className="h-3.5 w-3.5" />
          Research use only
        </div>
        <p className="mt-2 text-[11px] leading-relaxed text-muted">
          Not a GMP-validated system. Not for batch release or regulatory submission.
        </p>
        <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/5">
          <div className="h-full w-[77%] rounded-full bg-gradient-to-r from-teal to-cyan" />
        </div>
        <div className="mt-2 flex items-center justify-between text-[10px] text-muted">
          <span>Data budget</span>
          <span className="mono text-mutedstrong">1.47 / 1.9 GB</span>
        </div>
      </div>

      <a
        href="https://github.com/btbkhaled/pharmaceutical-manufacturing-intelligence"
        target="_blank"
        rel="noreferrer"
        className="mt-4 flex items-center justify-between rounded-xl border border-line/80 bg-white/[0.02] px-3 py-2 text-[11px] text-muted transition hover:border-teal/25 hover:text-white"
      >
        <span className="flex items-center gap-2">
          <Code2 className="h-3.5 w-3.5" />
          Source & report
        </span>
        <ChevronRight className="h-3.5 w-3.5" />
      </a>
    </div>
  );
}

function Topbar({ onMenu }: { onMenu: () => void }) {
  const pathname = usePathname();
  const label = NAV.find((item) => item.href === pathname)?.label ?? "Overview";
  return (
    <header className="sticky top-0 z-30 border-b border-line/60 bg-ink/75 backdrop-blur-xl">
      <div className="flex h-16 items-center gap-3 px-4 sm:px-6 lg:px-8">
        <button
          type="button"
          onClick={onMenu}
          className="grid h-9 w-9 place-items-center rounded-xl border border-line text-muted lg:hidden"
          aria-label="Open navigation"
        >
          <Menu className="h-4 w-4" />
        </button>
        <div className="hidden items-center gap-2 text-[11px] text-muted sm:flex">
          <span>Workspace</span>
          <ChevronRight className="h-3 w-3" />
          <span className="text-mutedstrong">{label}</span>
        </div>
        <div className="ml-auto flex items-center gap-2">
          <span className="pill pill-teal hidden sm:inline-flex">
            <span className="h-1.5 w-1.5 rounded-full bg-teal shadow-[0_0_8px_#2dd4bf]" />
            Live model artifacts
          </span>
          <a
            href="https://github.com/btbkhaled/pharmaceutical-manufacturing-intelligence"
            target="_blank"
            rel="noreferrer"
            className="flex h-9 items-center gap-2 rounded-xl border border-line px-3 text-[11px] font-semibold text-mutedstrong transition hover:border-teal/30 hover:text-white"
          >
            <Code2 className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">Repository</span>
          </a>
        </div>
      </div>
    </header>
  );
}

export function SiteShell({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    setOpen(false);
  }, []);

  return (
    <div className="relative z-10 min-h-screen">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-[264px] border-r border-line/60 bg-ink/80 backdrop-blur-xl lg:block">
        <Sidebar />
      </aside>

      {open ? (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            type="button"
            aria-label="Close navigation"
            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
            onClick={() => setOpen(false)}
          />
          <aside className="absolute inset-y-0 left-0 w-[286px] border-r border-line bg-ink shadow-2xl">
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="absolute right-3 top-4 grid h-8 w-8 place-items-center rounded-lg border border-line text-muted"
              aria-label="Close navigation"
            >
              <X className="h-4 w-4" />
            </button>
            <Sidebar onNavigate={() => setOpen(false)} />
          </aside>
        </div>
      ) : null}

      <div className="lg:pl-[264px]">
        <Topbar onMenu={() => setOpen(true)} />
        <main className="mx-auto w-full max-w-[1480px] px-4 py-8 sm:px-6 lg:px-8 lg:py-10">
          {children}
        </main>
        <footer className="mx-auto flex w-full max-w-[1480px] flex-col gap-2 border-t border-line/60 px-4 py-6 text-[11px] text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
          <span>
            Pharmaceutical Manufacturing Intelligence · Signature Project 03 · 2026
          </span>
          <span className="text-muted/80">
            Research use only · not a GMP-validated system · no clinical or regulatory claim
          </span>
        </footer>
      </div>
    </div>
  );
}
