"use client";

import { motion } from "framer-motion";

import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import type { SkillScore } from "@/lib/types";
import { confidenceClasses, importanceClasses } from "@/lib/utils";

export function SkillPulse({ skills }: { skills: SkillScore[] }) {
  const ranked = [...skills]
    .filter((s) => s.in_jd)
    .sort((a, b) => b.proficiency - a.proficiency)
    .slice(0, 6);

  return (
    <Card className="p-6">
      <h4 className="text-sm font-semibold text-foreground/80">
        Live skill pulse (top 6)
      </h4>
      <p className="mt-1 text-xs text-foreground/55">
        Proficiency bars rescore after every answer.
      </p>
      <div className="mt-4 space-y-3">
        {ranked.map((skill) => (
          <motion.div
            key={skill.skill_id}
            layout
            transition={{ duration: 0.4, ease: "easeOut" }}
          >
            <div className="flex items-center justify-between text-xs">
              <span className="flex items-center gap-2">
                <span className="font-medium text-foreground">{skill.name}</span>
                <span
                  className={`rounded-full border px-2 py-0.5 text-[10px] ${importanceClasses(skill.importance)}`}
                >
                  {skill.importance.replaceAll("_", " ")}
                </span>
              </span>
              <span
                className={`rounded-full border px-2 py-0.5 text-[10px] ${confidenceClasses(skill.confidence_band)}`}
              >
                conf · {skill.confidence_band}
              </span>
            </div>
            <Progress value={skill.proficiency * 100} className="mt-1.5" />
          </motion.div>
        ))}
      </div>
    </Card>
  );
}
