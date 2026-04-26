"use client";

import { useMemo } from "react";
import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

import type { SkillScore } from "@/lib/types";
import { cn } from "@/lib/utils";

const IMPORTANCE_TO_DEMAND: Record<string, number> = {
  core: 1.0,
  required: 0.85,
  preferred: 0.55,
  nice_to_have: 0.3,
};

export function ScoreRadar({
  skills,
  className,
}: {
  skills: SkillScore[];
  className?: string;
}) {
  const data = useMemo(() => {
    const buckets = new Map<string, { sumProf: number; sumDemand: number; count: number }>();
    for (const skill of skills) {
      const cat = skill.category;
      const entry = buckets.get(cat) ?? { sumProf: 0, sumDemand: 0, count: 0 };
      entry.sumProf += skill.proficiency;
      entry.sumDemand += IMPORTANCE_TO_DEMAND[skill.importance] ?? 0.4;
      entry.count += 1;
      buckets.set(cat, entry);
    }
    return Array.from(buckets.entries())
      .map(([cat, v]) => ({
        category: cat.replace(/-/g, " "),
        you: Math.round((v.sumProf / v.count) * 100),
        role: Math.round((v.sumDemand / v.count) * 100),
      }))
      .sort((a, b) => a.category.localeCompare(b.category));
  }, [skills]);

  if (data.length < 3) {
    return (
      <div
        className={cn(
          "flex items-center justify-center text-xs text-foreground/55",
          className,
        )}
      >
        Need at least 3 skill categories to plot the radar.
      </div>
    );
  }

  return (
    <div className={cn("w-full", className)}>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} outerRadius="78%">
          <defs>
            <linearGradient id="you-fill" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor="#60a5fa" stopOpacity={0.65} />
              <stop offset="100%" stopColor="#e879f9" stopOpacity={0.5} />
            </linearGradient>
          </defs>
          <PolarGrid stroke="rgba(255,255,255,0.08)" />
          <PolarAngleAxis
            dataKey="category"
            tick={{ fill: "rgba(255,255,255,0.55)", fontSize: 11 }}
          />
          <PolarRadiusAxis
            angle={30}
            domain={[0, 100]}
            tick={{ fill: "rgba(255,255,255,0.35)", fontSize: 10 }}
            stroke="rgba(255,255,255,0.05)"
          />
          <Radar
            name="Role demand"
            dataKey="role"
            stroke="rgba(244, 114, 182, 0.7)"
            fill="rgba(244, 114, 182, 0.1)"
            strokeDasharray="4 4"
          />
          <Radar
            name="Your strength"
            dataKey="you"
            stroke="#a5b4fc"
            fill="url(#you-fill)"
          />
          <Tooltip
            contentStyle={{
              background: "rgba(15,23,42,0.92)",
              border: "1px solid rgba(255,255,255,0.08)",
              borderRadius: 12,
              color: "white",
              fontSize: 12,
            }}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
