"use client";

import { motion } from "framer-motion";

import { cn } from "@/lib/utils";

interface ConfidenceRingProps {
  value: number; // 0..1
  label?: string;
  sublabel?: string;
  size?: number;
  thickness?: number;
  className?: string;
  gradientId?: string;
}

export function ConfidenceRing({
  value,
  label,
  sublabel,
  size = 120,
  thickness = 10,
  className,
  gradientId = "skillpilot-ring",
}: ConfidenceRingProps) {
  const clamped = Math.max(0, Math.min(1, value));
  const radius = (size - thickness) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - clamped);

  return (
    <div
      className={cn("relative inline-flex flex-col items-center justify-center", className)}
      style={{ width: size, height: size }}
    >
      <svg
        width={size}
        height={size}
        viewBox={`0 0 ${size} ${size}`}
        className="-rotate-90"
      >
        <defs>
          <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#60a5fa" />
            <stop offset="50%" stopColor="#818cf8" />
            <stop offset="100%" stopColor="#e879f9" />
          </linearGradient>
        </defs>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255,255,255,0.07)"
          strokeWidth={thickness}
          fill="none"
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={`url(#${gradientId})`}
          strokeWidth={thickness}
          strokeLinecap="round"
          fill="none"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.0, ease: [0.22, 1, 0.36, 1] }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        {label !== undefined && (
          <div className="font-display text-2xl font-semibold tracking-tight">
            {label}
          </div>
        )}
        {sublabel && (
          <div className="text-[10px] uppercase tracking-widest text-foreground/50">
            {sublabel}
          </div>
        )}
      </div>
    </div>
  );
}
