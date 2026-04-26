import Link from "next/link";
import { Compass } from "lucide-react";

export function SiteFooter() {
  return (
    <footer className="relative mt-12 border-t border-white/5">
      <div className="pointer-events-none absolute inset-x-0 -top-px h-px bg-gradient-to-r from-transparent via-white/15 to-transparent" />
      <div className="container flex flex-col items-start justify-between gap-6 py-10 md:flex-row md:items-center">
        <div className="flex items-center gap-3">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-skyline-500 to-magenta-500 shadow-[0_6px_24px_-6px_rgba(99,102,241,0.55)]">
            <Compass className="h-3.5 w-3.5 text-white" />
          </span>
          <div className="text-xs">
            <div className="font-medium text-foreground/85">SkillPilot</div>
            <div className="text-foreground/45">
              Hybrid skill assessment + adaptive interview · v0.1
            </div>
          </div>
        </div>
        <nav className="flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-foreground/55">
          <Link href="/" className="transition-colors hover:text-foreground/85">
            Overview
          </Link>
          <Link
            href="/input"
            className="transition-colors hover:text-foreground/85"
          >
            New assessment
          </Link>
          <Link
            href="/results"
            className="transition-colors hover:text-foreground/85"
          >
            Results
          </Link>
          <a
            href={
              (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000") +
              "/docs"
            }
            target="_blank"
            rel="noreferrer"
            className="transition-colors hover:text-foreground/85"
          >
            API docs ↗
          </a>
        </nav>
      </div>
    </footer>
  );
}
