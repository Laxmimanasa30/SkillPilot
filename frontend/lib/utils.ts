import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatPercent(value: number, fractionDigits = 0): string {
  return `${(value * 100).toFixed(fractionDigits)}%`;
}

export function clamp(value: number, min = 0, max = 1): number {
  return Math.min(Math.max(value, min), max);
}

export function importanceLabel(importance: string): string {
  return importance.replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

export function importanceClasses(importance: string): string {
  switch (importance) {
    case "core":
      return "border-rose-500/30 bg-rose-500/10 text-rose-200";
    case "required":
      return "border-amber-400/30 bg-amber-400/10 text-amber-200";
    case "preferred":
      return "border-sky-400/30 bg-sky-400/10 text-sky-200";
    default:
      return "border-white/10 bg-white/5 text-foreground/70";
  }
}

export function confidenceClasses(band: string): string {
  switch (band) {
    case "high":
      return "border-emerald-400/30 bg-emerald-400/10 text-emerald-200";
    case "medium":
      return "border-amber-400/30 bg-amber-400/10 text-amber-200";
    default:
      return "border-rose-400/30 bg-rose-400/10 text-rose-200";
  }
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
