"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";

import { motion } from "framer-motion";
import {
  ArrowRight,
  CheckCircle2,
  CircleDashed,
  MessageSquareQuote,
  PartyPopper,
  Send,
  Sparkles,
  TrendingUp,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { ConfidenceRing } from "@/components/shared/confidence-ring";
import { EmptyState } from "@/components/shared/empty-state";
import { Loading } from "@/components/shared/loading";
import { api } from "@/lib/api";
import { useSkillPilot } from "@/lib/store";
import type { InterviewQuestion } from "@/lib/types";
import { cn, importanceClasses } from "@/lib/utils";

import { SkillPulse } from "./skill-pulse";

export function AssessmentClient() {
  const { session, setSession, lastSessionId } = useSkillPilot();
  const [hydrating, setHydrating] = useState(false);
  const [draftAnswer, setDraftAnswer] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (session || !lastSessionId) return;
    setHydrating(true);
    api
      .getAssessment(lastSessionId)
      .then(setSession)
      .catch(() => setSession(null))
      .finally(() => setHydrating(false));
  }, [session, lastSessionId, setSession]);

  const unanswered: InterviewQuestion[] = useMemo(
    () => (session?.questions ?? []).filter((q) => !q.answered),
    [session],
  );
  const answered = useMemo(
    () => (session?.questions ?? []).filter((q) => q.answered),
    [session],
  );
  const currentQuestion = unanswered[0] ?? null;
  const totalQuestions = (session?.questions ?? []).length;
  const progressPct = totalQuestions
    ? Math.round((answered.length / totalQuestions) * 100)
    : 0;

  async function handleSubmitAnswer() {
    if (!session || !currentQuestion) return;
    const text = draftAnswer.trim();
    if (text.length < 5) {
      setError("Give us a sentence or two so we can grade fairly.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const response = await api.submitAnswers(session.id, [
        { question_id: currentQuestion.id, answer: text },
      ]);
      setSession(response.session);
      setDraftAnswer("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit answer.");
    } finally {
      setSubmitting(false);
    }
  }

  function handleSkip() {
    if (!currentQuestion || !session) return;
    setDraftAnswer("");
    setSubmitting(true);
    api
      .submitAnswers(session.id, [
        {
          question_id: currentQuestion.id,
          answer: "(skipped — no detailed answer)",
        },
      ])
      .then((r) => setSession(r.session))
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Could not skip."),
      )
      .finally(() => setSubmitting(false));
  }

  if (hydrating) return <Loading label="Loading session…" />;

  if (!session) {
    return (
      <EmptyState
        icon={MessageSquareQuote}
        title="No active assessment yet"
        description="Run a new assessment first — pick a sample on the input page if you just want to demo."
        ctaLabel="Start an assessment"
        ctaHref="/input"
      />
    );
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
      <div className="space-y-6">
        <Card className="overflow-hidden p-7">
          <div className="flex items-center justify-between">
            <span className="pill">
              <CircleDashed className="h-3 w-3" />
              {answered.length} answered · {unanswered.length} remaining
            </span>
            <Button asChild variant="ghost" size="sm">
              <Link href="/results">
                Skip to results
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </Button>
          </div>

          {/* Progress bar */}
          <div className="mt-5 h-1 w-full overflow-hidden rounded-full bg-white/[0.05]">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${progressPct}%` }}
              transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
              className="h-full rounded-full bg-gradient-to-r from-skyline-400 via-indigo-400 to-magenta-500"
            />
          </div>

          {currentQuestion ? (
            <motion.div
              key={currentQuestion.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35 }}
              className="mt-7 space-y-5"
            >
              <div className="flex flex-wrap items-center gap-2 text-xs">
                <span
                  className={cn(
                    "inline-flex items-center rounded-full border px-2.5 py-0.5 font-medium",
                    importanceClasses(
                      session.skills.find((s) => s.skill_id === currentQuestion.skill_id)
                        ?.importance ?? "preferred",
                    ),
                  )}
                >
                  {currentQuestion.skill_name}
                </span>
                <span className="text-foreground/45">
                  {currentQuestion.rationale}
                </span>
              </div>
              <h3 className="font-display text-2xl font-semibold leading-snug tracking-tight">
                <span className="serif-accent text-foreground/70">Q.</span>{" "}
                {currentQuestion.question}
              </h3>
              <Textarea
                placeholder="Type your answer — be specific. Production stories, trade-offs, what you'd do differently."
                value={draftAnswer}
                onChange={(e) => setDraftAnswer(e.target.value)}
                className="min-h-[180px] text-base"
              />
              {error && <p className="text-xs text-rose-300">{error}</p>}
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="font-mono text-[11px] text-foreground/50">
                  {draftAnswer.trim().length > 0
                    ? `${draftAnswer.trim().split(/\s+/).length} words`
                    : "Aim for ~3 sentences."}
                </span>
                <div className="flex items-center gap-2">
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={handleSkip}
                    disabled={submitting}
                  >
                    Skip
                  </Button>
                  <Button
                    type="button"
                    onClick={handleSubmitAnswer}
                    disabled={submitting}
                  >
                    {submitting ? (
                      <Loading className="text-white" label="Grading…" />
                    ) : (
                      <>
                        <Send className="h-4 w-4" />
                        Submit answer
                      </>
                    )}
                  </Button>
                </div>
              </div>
            </motion.div>
          ) : (
            <div className="mt-8 space-y-5 text-center">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-emerald-300/20 bg-emerald-500/10 text-emerald-200 shadow-[0_0_30px_rgba(110,231,183,0.25)]">
                <PartyPopper className="h-6 w-6" />
              </div>
              <div>
                <h3 className="font-display text-2xl font-semibold">
                  No more <span className="serif-accent">questions</span>.
                </h3>
                <p className="mt-1 text-sm text-foreground/60">
                  We have enough signal. Head to your results dashboard.
                </p>
              </div>
              <Button asChild size="lg">
                <Link href="/results">
                  Open dashboard <ArrowRight className="h-4 w-4" />
                </Link>
              </Button>
            </div>
          )}
        </Card>

        {answered.length > 0 && (
          <Card className="p-7">
            <h4 className="text-sm font-semibold text-foreground/85">
              Previous answers
            </h4>
            <div className="mt-4 space-y-4">
              {answered.map((q) => (
                <div
                  key={q.id}
                  className="rounded-2xl border border-white/[0.06] bg-white/[0.02] p-4"
                >
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-foreground/85">
                      {q.skill_name}
                    </span>
                    <span className="inline-flex items-center gap-1 text-emerald-300">
                      <CheckCircle2 className="h-3 w-3" />
                      Quality {Math.round((q.quality_score ?? 0) * 100)}%
                    </span>
                  </div>
                  <p className="mt-2 text-sm text-foreground/70">{q.question}</p>
                  <p className="mt-2 whitespace-pre-line text-sm text-foreground">
                    {q.answer}
                  </p>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>

      <div className="space-y-6">
        <Card emphasis="strong" className="flex flex-col items-center gap-4 p-7">
          <ConfidenceRing
            value={session.summary.fit_score / 100}
            label={`${Math.round(session.summary.fit_score)}`}
            sublabel="Fit score"
            size={170}
            thickness={12}
          />
          <p className="text-center text-sm text-foreground/70 text-pretty">
            {session.summary.headline}
          </p>
          <div className="flex w-full items-center justify-between rounded-xl border border-white/10 bg-white/[0.025] p-3 text-xs">
            <span className="text-foreground/55">Overall proficiency</span>
            <span className="font-mono font-medium">
              {Math.round(session.summary.overall_score)} / 100
            </span>
          </div>
        </Card>

        <SkillPulse skills={session.skills} />

        <Card className="p-7">
          <h4 className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
            <TrendingUp className="h-3 w-3 text-emerald-300" /> Progress
          </h4>
          <p className="mt-2 text-xs text-foreground/55">
            Each answer rescores proficiency + confidence. We stop probing once
            we&apos;re confident enough.
          </p>
          <div className="mt-4 flex flex-wrap gap-2">
            <span className="rounded-full border border-emerald-400/30 bg-emerald-400/10 px-2.5 py-0.5 text-[11px] text-emerald-200">
              Answered: {answered.length}
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.05] px-2.5 py-0.5 text-[11px]">
              Open: {unanswered.length}
            </span>
            <span className="rounded-full border border-skyline-400/30 bg-skyline-400/10 px-2.5 py-0.5 text-[11px] text-skyline-100">
              <Sparkles className="mr-1 inline h-3 w-3" />
              {session.provider}
            </span>
            {session.demo_mode && (
              <span className="rounded-full border border-amber-400/30 bg-amber-400/10 px-2.5 py-0.5 text-[11px] text-amber-200">
                Demo mode
              </span>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
