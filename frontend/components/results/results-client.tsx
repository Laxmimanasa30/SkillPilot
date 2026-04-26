"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  CircleAlert,
  Compass,
  Sparkles,
  Trophy,
  type LucideIcon,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { AnimatedNumber } from "@/components/shared/animated-number";
import { ConfidenceRing } from "@/components/shared/confidence-ring";
import { EmptyState } from "@/components/shared/empty-state";
import { Loading } from "@/components/shared/loading";
import { api } from "@/lib/api";
import { useSkillPilot } from "@/lib/store";

import { CategoryBreakdown } from "./category-breakdown";
import { ScoreRadar } from "./score-radar";
import { SkillMatrix } from "./skill-matrix";

export function ResultsClient() {
  const { session, setSession, lastSessionId } = useSkillPilot();
  const [hydrating, setHydrating] = useState(false);

  useEffect(() => {
    if (session || !lastSessionId) return;
    setHydrating(true);
    api
      .getAssessment(lastSessionId)
      .then(setSession)
      .catch(() => setSession(null))
      .finally(() => setHydrating(false));
  }, [session, lastSessionId, setSession]);

  if (hydrating) return <Loading label="Loading dashboard…" />;

  if (!session) {
    return (
      <EmptyState
        icon={Compass}
        title="No assessment loaded"
        description="Create an assessment first — try the demo if you just want to see the UI."
        ctaLabel="Start an assessment"
        ctaHref="/input"
      />
    );
  }

  return (
    <div className="space-y-8">
      {/* Hero stats */}
      <div className="grid gap-6 lg:grid-cols-[1.05fr_0.95fr]">
        <Card className="space-y-6 p-7">
          <div className="flex items-start justify-between gap-6">
            <div>
              <span className="pill-glow text-[10px]">
                <Sparkles className="h-3 w-3 text-skyline-300" />
                {session.target_role || "Custom role"} · {session.experience_level}
              </span>
              <h3 className="mt-4 font-display text-xl font-medium leading-tight tracking-tight md:text-2xl">
                {session.summary.headline}
              </h3>
              <p className="mt-3 text-sm text-foreground/65 text-pretty md:text-[15px]">
                {session.summary.narrative}
              </p>
            </div>
            <div className="hidden md:block">
              <ConfidenceRing
                value={session.summary.fit_score / 100}
                label={`${Math.round(session.summary.fit_score)}`}
                sublabel="Fit"
                size={150}
                thickness={11}
              />
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <ScoreCard
              icon={BarChart3}
              label="Overall proficiency"
              value={session.summary.overall_score}
              suffix=" / 100"
            />
            <ScoreCard
              icon={Trophy}
              label="Role fit"
              value={session.summary.fit_score}
              suffix=" / 100"
            />
            <ScoreCard
              icon={Compass}
              label="Skills assessed"
              value={session.skills.length}
            />
            <ScoreCard
              icon={CircleAlert}
              label="Active risks"
              value={session.summary.risks.length}
            />
          </div>

          <div className="flex flex-wrap gap-2 pt-1">
            <Button asChild size="lg">
              <Link href="/plan">
                Build my learning plan
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
            <Button asChild size="lg" variant="secondary">
              <Link href="/export">Export report</Link>
            </Button>
            <Button asChild size="lg" variant="ghost">
              <Link href="/assess">Refine via interview</Link>
            </Button>
          </div>
        </Card>

        <div className="grid gap-6">
          <Card className="p-7">
            <header className="mb-3 flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-300 shadow-[0_0_8px_rgba(110,231,183,0.65)]" />
              Strengths
            </header>
            <ul className="space-y-2.5 text-sm text-foreground/85">
              {(session.summary.strengths.length
                ? session.summary.strengths
                : ["No standout strengths detected yet — refine via interview."]).map(
                (item, idx) => (
                  <motion.li
                    key={idx}
                    initial={{ opacity: 0, x: -6 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.05 }}
                    className="flex items-start gap-2.5"
                  >
                    <span className="mt-1.5 h-1 w-1 rounded-full bg-emerald-300 shadow-[0_0_8px_rgba(110,231,183,0.6)]" />
                    {item}
                  </motion.li>
                ),
              )}
            </ul>
          </Card>
          <Card className="p-7">
            <header className="mb-3 flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              <span className="h-1.5 w-1.5 rounded-full bg-rose-300 shadow-[0_0_8px_rgba(252,165,165,0.65)]" />
              Gaps
            </header>
            <ul className="space-y-2.5 text-sm text-foreground/85">
              {(session.summary.gaps.length
                ? session.summary.gaps
                : ["No critical gaps — focus on stretch goals in your plan."]).map(
                (item, idx) => (
                  <li key={idx} className="flex items-start gap-2.5">
                    <span className="mt-1.5 h-1 w-1 rounded-full bg-rose-300 shadow-[0_0_8px_rgba(252,165,165,0.6)]" />
                    {item}
                  </li>
                ),
              )}
            </ul>
          </Card>
        </div>
      </div>

      {/* Skill matrix + risks + categories */}
      <div className="grid gap-6 lg:grid-cols-[1.4fr_0.6fr]">
        <Card className="p-7">
          <header className="mb-4">
            <h4 className="font-display text-lg font-semibold">
              Skill <span className="serif-accent">matrix</span>
            </h4>
            <p className="mt-1 text-sm text-foreground/55">
              Proficiency, confidence, importance, and the evidence we used.
              Click a row to see its rationale.
            </p>
          </header>
          <SkillMatrix skills={session.skills} />
        </Card>

        <div className="space-y-6">
          <Card className="p-7">
            <header className="mb-3 flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              <CircleAlert className="h-3 w-3 text-amber-300" />
              Risks worth verifying
            </header>
            <ul className="space-y-2.5 text-sm text-foreground/85">
              {(session.summary.risks.length
                ? session.summary.risks
                : ["Confidence is solid across all key skills."]).map(
                (risk, idx) => (
                  <li key={idx} className="flex items-start gap-2.5">
                    <CircleAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-amber-300" />
                    {risk}
                  </li>
                ),
              )}
            </ul>
          </Card>
          <CategoryBreakdown skills={session.skills} />
        </div>
      </div>

      {/* Radar */}
      <Card className="p-7">
        <header className="mb-4">
          <h4 className="font-display text-lg font-semibold">
            Profile shape <span className="serif-accent">vs.</span> role demand
          </h4>
          <p className="mt-1 text-sm text-foreground/55">
            Each axis is a skill category. Larger blue area = stronger fit.
          </p>
        </header>
        <ScoreRadar skills={session.skills} className="h-[360px]" />
      </Card>
    </div>
  );
}

function ScoreCard({
  icon: Icon,
  label,
  value,
  suffix = "",
}: {
  icon: LucideIcon;
  label: string;
  value: number;
  suffix?: string;
}) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/[0.03] p-5 transition-colors hover:border-white/20 hover:bg-white/[0.05]">
      <div className="pointer-events-none absolute -right-6 -top-6 h-24 w-24 rounded-full bg-skyline-500/10 blur-2xl opacity-0 transition-opacity group-hover:opacity-100" />
      <div className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
        <Icon className="h-3 w-3" />
        {label}
      </div>
      <div className="mt-3 font-display text-2xl font-medium tracking-tight">
        <AnimatedNumber value={value} suffix={suffix} />
      </div>
    </div>
  );
}
