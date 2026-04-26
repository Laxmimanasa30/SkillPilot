"use client";

import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import type { SkillScore } from "@/lib/types";

const CATEGORY_LABELS: Record<string, string> = {
  language: "Languages",
  frontend: "Frontend",
  backend: "Backend",
  data: "Data",
  ai: "AI / ML",
  devops: "DevOps",
  cloud: "Cloud",
  tools: "Tools",
  fundamentals: "Fundamentals",
  soft: "Soft skills",
};

export function CategoryBreakdown({ skills }: { skills: SkillScore[] }) {
  const buckets = new Map<string, { sum: number; count: number }>();
  for (const skill of skills) {
    const entry = buckets.get(skill.category) ?? { sum: 0, count: 0 };
    entry.sum += skill.proficiency;
    entry.count += 1;
    buckets.set(skill.category, entry);
  }
  const rows = Array.from(buckets.entries())
    .map(([cat, v]) => ({
      label: CATEGORY_LABELS[cat] ?? cat,
      value: Math.round((v.sum / v.count) * 100),
      count: v.count,
    }))
    .sort((a, b) => b.value - a.value);

  return (
    <Card className="p-6">
      <h4 className="text-sm font-semibold text-foreground/80">By category</h4>
      <p className="mt-1 text-xs text-foreground/55">
        Average proficiency across each category in your assessment.
      </p>
      <div className="mt-4 space-y-3">
        {rows.map((row) => (
          <div key={row.label}>
            <div className="flex items-center justify-between text-xs">
              <span className="font-medium text-foreground">{row.label}</span>
              <span className="text-foreground/55">
                {row.value}% · {row.count} skill{row.count > 1 ? "s" : ""}
              </span>
            </div>
            <Progress value={row.value} className="mt-1.5" />
          </div>
        ))}
      </div>
    </Card>
  );
}
