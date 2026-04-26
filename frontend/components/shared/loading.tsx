"use client";

import { Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";

interface LoadingProps {
  label?: string;
  className?: string;
}

export function Loading({ label = "Working…", className }: LoadingProps) {
  return (
    <div className={cn("flex items-center gap-3 text-sm text-foreground/70", className)}>
      <Loader2 className="h-4 w-4 animate-spin text-skyline-300" />
      <span>{label}</span>
    </div>
  );
}
