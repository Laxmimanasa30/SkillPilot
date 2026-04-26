"use client";

import { useState } from "react";
import { ChevronRight } from "lucide-react";

import { Progress } from "@/components/ui/progress";
import type { SkillScore } from "@/lib/types";
import {
  cn,
  confidenceClasses,
  importanceClasses,
  importanceLabel,
} from "@/lib/utils";

export function SkillMatrix({
  skills,
  className,
}: {
  skills: SkillScore[];
  className?: string;
}) {
  const [openId, setOpenId] = useState<string | null>(null);

  return (
    <div className={cn("overflow-x-auto", className)}>
      <div className="min-w-[680px]">
        <div className="grid grid-cols-[1.5fr_0.9fr_1.1fr_1.1fr_30px] gap-3 border-b border-white/5 pb-2.5 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
          <span>Skill</span>
          <span>Importance</span>
          <span>Proficiency</span>
          <span>Confidence</span>
          <span />
        </div>
        <ul className="divide-y divide-white/5">
          {skills.map((skill) => {
            const open = openId === skill.skill_id;
            return (
              <li key={skill.skill_id}>
                <button
                  type="button"
                  onClick={() =>
                    setOpenId((cur) => (cur === skill.skill_id ? null : skill.skill_id))
                  }
                  className={cn(
                    "grid w-full grid-cols-[1.5fr_0.9fr_1.1fr_1.1fr_30px] items-center gap-3 py-3.5 text-left transition-colors hover:bg-white/[0.02]",
                    open && "bg-white/[0.025]",
                  )}
                >
                  <span>
                    <span className="block text-sm font-medium">{skill.name}</span>
                    <span className="block text-[11px] text-foreground/45">
                      {skill.category} · {skill.in_resume ? "in resume" : "not in resume"}
                      {skill.in_jd ? " · in JD" : " · not in JD"}
                    </span>
                  </span>
                  <span>
                    <span
                      className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-medium ${importanceClasses(skill.importance)}`}
                    >
                      {importanceLabel(skill.importance)}
                    </span>
                  </span>
                  <span>
                    <Progress value={skill.proficiency * 100} className="h-1.5" />
                    <span className="mt-1 block font-mono text-[11px] text-foreground/55">
                      {Math.round(skill.proficiency * 100)}%
                    </span>
                  </span>
                  <span>
                    <span
                      className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-medium ${confidenceClasses(skill.confidence_band)}`}
                    >
                      {Math.round(skill.confidence * 100)}% · {skill.confidence_band}
                    </span>
                  </span>
                  <ChevronRight
                    className={cn(
                      "h-4 w-4 text-foreground/40 transition-transform",
                      open && "rotate-90 text-foreground/70",
                    )}
                  />
                </button>
                {open && (
                  <div className="space-y-3 border-t border-white/5 bg-white/[0.02] p-5 text-sm">
                    <p className="text-foreground/85 text-pretty">{skill.rationale}</p>
                    {skill.evidence.length > 0 && (
                      <div>
                        <h5 className="text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
                          Evidence
                        </h5>
                        <ul className="mt-2 space-y-2">
                          {skill.evidence.map((ev, idx) => (
                            <li
                              key={idx}
                              className="rounded-xl border border-white/5 bg-white/[0.02] p-3 text-xs text-foreground/70"
                            >
                              <span className="mr-2 rounded-full bg-white/[0.06] px-1.5 py-0.5 font-mono text-[10px] uppercase tracking-wider text-foreground/55">
                                {ev.source}
                              </span>
                              {ev.text}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
