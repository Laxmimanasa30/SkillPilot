"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Calendar,
  Clock,
  Compass,
  ExternalLink,
  GraduationCap,
  Layers,
  RefreshCw,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { EmptyState } from "@/components/shared/empty-state";
import { Loading } from "@/components/shared/loading";
import { api } from "@/lib/api";
import { useSkillPilot } from "@/lib/store";
import type { Horizon, LearningPlan } from "@/lib/types";
import { cn } from "@/lib/utils";

const HORIZON_OPTIONS: { value: Horizon; label: string }[] = [
  { value: 7, label: "7 days" },
  { value: 14, label: "14 days" },
  { value: 30, label: "30 days" },
];

const FOCUS_LABEL: Record<string, string> = {
  foundation: "Foundation",
  depth: "Depth",
  application: "Application",
};

const FOCUS_COLOR: Record<string, string> = {
  foundation: "border-sky-400/30 bg-sky-400/10 text-sky-200",
  depth: "border-indigo-400/30 bg-indigo-400/10 text-indigo-200",
  application: "border-emerald-400/30 bg-emerald-400/10 text-emerald-200",
};

export function PlanClient() {
  const { session, setSession, lastSessionId } = useSkillPilot();
  const [plan, setPlan] = useState<LearningPlan | null>(null);
  const [horizon, setHorizon] = useState<Horizon>(14);
  const [weeklyHours, setWeeklyHours] = useState(8);
  const [loading, setLoading] = useState(false);
  const [hydrating, setHydrating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (session || !lastSessionId) return;
    setHydrating(true);
    api
      .getAssessment(lastSessionId)
      .then((s) => {
        setSession(s);
        if (s.learning_plan) setPlan(s.learning_plan);
      })
      .catch(() => setSession(null))
      .finally(() => setHydrating(false));
  }, [session, lastSessionId, setSession]);

  useEffect(() => {
    if (session?.learning_plan && !plan) {
      setPlan(session.learning_plan);
      setHorizon(session.learning_plan.horizon_days);
      setWeeklyHours(session.learning_plan.weekly_hours_target);
    }
  }, [session, plan]);

  async function generate(forceHorizon?: Horizon, forceHours?: number) {
    if (!session) return;
    setError(null);
    setLoading(true);
    try {
      const result = await api.buildPlan(
        session.id,
        forceHorizon ?? horizon,
        forceHours ?? weeklyHours,
      );
      setPlan(result.plan);
      setSession({ ...session, learning_plan: result.plan });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not build plan.");
    } finally {
      setLoading(false);
    }
  }

  const totalResources = useMemo(() => {
    if (!plan) return 0;
    return plan.milestones.reduce(
      (acc, m) => acc + m.tasks.reduce((a, t) => a + t.resources.length, 0),
      0,
    );
  }, [plan]);

  if (hydrating) return <Loading label="Loading plan…" />;

  if (!session) {
    return (
      <EmptyState
        icon={Compass}
        title="No assessment loaded"
        description="Run an assessment first so we can tailor a plan to your gaps."
        ctaLabel="Start an assessment"
        ctaHref="/input"
      />
    );
  }

  return (
    <div className="space-y-6">
      <Card className="p-6">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h3 className="font-display text-xl font-semibold">
              Choose your horizon
            </h3>
            <p className="mt-1 text-sm text-foreground/60">
              We&apos;ll pack tasks into weekly buckets respecting your weekly
              hours target. Adjacent skills appear after foundational ones.
            </p>
          </div>
          <Button
            onClick={() => generate()}
            disabled={loading}
            className="self-end"
          >
            {loading ? (
              <Loading className="text-white" label="Generating…" />
            ) : (
              <>
                <RefreshCw className="h-4 w-4" />
                {plan ? "Regenerate plan" : "Generate plan"}
              </>
            )}
          </Button>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-2">
          <div>
            <h4 className="text-xs uppercase tracking-wider text-foreground/45">
              Time horizon
            </h4>
            <div className="mt-2 inline-flex rounded-xl border border-white/10 bg-white/[0.04] p-1">
              {HORIZON_OPTIONS.map((opt) => (
                <button
                  type="button"
                  key={opt.value}
                  onClick={() => {
                    setHorizon(opt.value);
                    generate(opt.value, weeklyHours);
                  }}
                  className={cn(
                    "rounded-lg px-3 py-1.5 text-xs font-medium transition-colors",
                    horizon === opt.value
                      ? "bg-white/10 text-foreground"
                      : "text-foreground/55 hover:text-foreground",
                  )}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>
          <div>
            <h4 className="text-xs uppercase tracking-wider text-foreground/45">
              Weekly hours target
            </h4>
            <div className="mt-2 flex items-center gap-3">
              <input
                type="range"
                min={3}
                max={20}
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(Number(e.target.value))}
                onMouseUp={() => generate(horizon, weeklyHours)}
                onTouchEnd={() => generate(horizon, weeklyHours)}
                className="h-1.5 w-48 appearance-none rounded-full bg-white/[0.08] accent-skyline-400"
              />
              <span className="rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 text-xs text-foreground">
                {weeklyHours}h / week
              </span>
            </div>
          </div>
        </div>
      </Card>

      {error && (
        <div className="rounded-xl border border-rose-400/30 bg-rose-400/10 p-3 text-sm text-rose-100">
          {error}
        </div>
      )}

      {plan ? (
        <>
          <div className="grid gap-4 md:grid-cols-3">
            <Stat icon={Calendar} label="Plan length" value={`${plan.horizon_days} days`} />
            <Stat icon={Clock} label="Total time" value={`${plan.total_hours} hours`} />
            <Stat icon={Layers} label="Resources" value={`${totalResources}`} />
          </div>

          <Card className="p-6">
            <p className="text-sm text-foreground/70">{plan.summary}</p>
          </Card>

          <Tabs defaultValue={`week-${plan.milestones[0]?.week ?? 1}`}>
            <TabsList>
              {plan.milestones.map((m) => (
                <TabsTrigger key={m.week} value={`week-${m.week}`}>
                  Week {m.week}
                </TabsTrigger>
              ))}
            </TabsList>
            {plan.milestones.map((milestone, idx) => (
              <TabsContent key={milestone.week} value={`week-${milestone.week}`}>
                <motion.div
                  key={milestone.week}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: idx * 0.05 }}
                  className="space-y-5"
                >
                  <Card emphasis="strong" className="overflow-hidden p-7">
                    <div className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
                      <span className="h-1.5 w-1.5 rounded-full bg-skyline-300 shadow-[0_0_8px_rgba(165,180,252,0.65)]" />
                      Week {milestone.week}
                    </div>
                    <div className="mt-2 flex flex-wrap items-baseline justify-between gap-2">
                      <h3 className="font-display text-2xl font-semibold tracking-tight">
                        {milestone.title}
                      </h3>
                      <span className="rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 font-mono text-[11px]">
                        {milestone.estimated_hours}h budgeted
                      </span>
                    </div>
                    <p className="mt-2 text-sm text-foreground/65 text-pretty">
                      {milestone.summary}
                    </p>
                  </Card>
                  <div className="grid gap-4 md:grid-cols-2">
                    {milestone.tasks.map((task) => (
                      <Card key={task.skill_id + task.focus} className="p-6">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <span
                              className={cn(
                                "inline-flex items-center rounded-full border px-2.5 py-0.5 text-[10px] font-medium uppercase tracking-[0.18em]",
                                FOCUS_COLOR[task.focus],
                              )}
                            >
                              {FOCUS_LABEL[task.focus]}
                            </span>
                            <h4 className="mt-2.5 font-display text-lg font-semibold tracking-tight">
                              {task.skill_name}
                            </h4>
                          </div>
                          <span className="rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 font-mono text-[11px]">
                            ~{task.estimated_hours}h
                          </span>
                        </div>
                        <p className="mt-2 text-sm text-foreground/65">
                          {task.rationale}
                        </p>
                        <ul className="mt-4 space-y-3">
                          {task.resources.map((resource) => (
                            <li
                              key={resource.id}
                              className="rounded-xl border border-white/5 bg-white/[0.02] p-3"
                            >
                              <div className="flex items-start justify-between gap-3">
                                <a
                                  href={resource.url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="flex items-center gap-2 text-sm font-medium text-foreground hover:text-skyline-200"
                                >
                                  <GraduationCap className="h-3.5 w-3.5 text-skyline-300" />
                                  {resource.title}
                                  <ExternalLink className="h-3 w-3 opacity-60" />
                                </a>
                                <span className="text-[11px] text-foreground/55">
                                  {resource.duration_hours}h · {resource.difficulty}
                                </span>
                              </div>
                              <p className="mt-1 text-xs text-foreground/55">
                                {resource.reason}
                              </p>
                            </li>
                          ))}
                        </ul>
                      </Card>
                    ))}
                  </div>
                </motion.div>
              </TabsContent>
            ))}
          </Tabs>

          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-white/[0.03] px-5 py-4">
            <div>
              <h4 className="text-sm font-semibold">Done planning?</h4>
              <p className="text-xs text-foreground/55">
                Export the plan + assessment to PDF or JSON for sharing.
              </p>
            </div>
            <Button asChild>
              <Link href="/export">Open export view</Link>
            </Button>
          </div>
        </>
      ) : (
        <EmptyState
          icon={GraduationCap}
          title="Plan not generated yet"
          description="Pick a horizon and weekly target above, then click Generate plan."
        />
      )}
    </div>
  );
}

function Stat({
  icon: Icon,
  label,
  value,
}: {
  icon: typeof Calendar;
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-white/[0.03] p-4">
      <div className="flex items-center gap-2 text-xs text-foreground/55">
        <Icon className="h-3.5 w-3.5" />
        {label}
      </div>
      <div className="mt-2 font-display text-xl font-semibold">{value}</div>
    </div>
  );
}
