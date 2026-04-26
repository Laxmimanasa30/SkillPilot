"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { Compass, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/", label: "Home" },
  { href: "/input", label: "Start" },
  { href: "/assess", label: "Assessment" },
  { href: "/results", label: "Results" },
  { href: "/plan", label: "Plan" },
  { href: "/export", label: "Export" },
] as const;

export function SiteHeader() {
  const pathname = usePathname();
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={cn(
        "sticky top-0 z-40 transition-all duration-300",
        scrolled
          ? "border-b border-white/10 bg-[#06091c]/85 shadow-[0_8px_30px_-12px_rgba(0,0,0,0.6)] backdrop-blur-2xl backdrop-saturate-150"
          : "border-b border-transparent bg-transparent",
      )}
    >
      <div className="container flex h-16 items-center justify-between gap-6">
        <Link href="/" className="group flex items-center gap-2.5">
          <span className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-skyline-500 via-indigo-500 to-magenta-500 shadow-[0_8px_30px_-8px_rgba(99,102,241,0.7)] transition-transform group-hover:scale-105">
            <span className="absolute inset-0 rounded-xl bg-gradient-to-br from-white/20 to-transparent" />
            <Compass className="relative h-4 w-4 text-white" />
          </span>
          <span className="font-display text-base font-semibold tracking-tight">
            Skill<span className="gradient-text">Pilot</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 rounded-full border border-white/10 bg-white/[0.04] px-1 py-1 text-xs backdrop-blur-md md:flex">
          {NAV.map((item) => {
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname?.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "relative rounded-full px-3 py-1.5 transition-colors",
                  active
                    ? "text-foreground"
                    : "text-foreground/60 hover:text-foreground/90",
                )}
              >
                {active && (
                  <span className="absolute inset-0 rounded-full bg-gradient-to-br from-white/15 to-white/5 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]" />
                )}
                <span className="relative">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <Button asChild size="sm" className="hidden md:inline-flex">
          <Link href="/input">
            <Sparkles className="h-3.5 w-3.5" />
            New assessment
          </Link>
        </Button>
      </div>
    </header>
  );
}
