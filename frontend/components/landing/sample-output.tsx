"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, BookOpen, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { SectionHeading } from "@/components/shared/section-heading";

const PLAN = [
  {
    week: 1,
    title: "Foundations: RAG + Vector DBs",
    summary: "Chunking strategies, FAISS basics, evals primer.",
    hours: 8,
    items: [
      "Hugging Face LLM Course – Chapter 1 & 2",
      "FAISS getting started",
      "Build a 50-doc RAG over your own notes",
    ],
  },
  {
    week: 2,
    title: "Depth: Reranking + Function Calling",
    summary: "OpenAI cookbook patterns + structured output.",
    hours: 8,
    items: [
      "OpenAI Cookbook – Function calling",
      "Anthropic – Build with Claude",
      "Add a reranker to your week-1 RAG",
    ],
  },
];

export function SampleOutput() {
  return (
    <section className="container relative pb-32 pt-8">
      <SectionHeading
        eyebrow="Sample output"
        title="Your plan, with reasons attached."
        accents={["with reasons"]}
        description="Every task explains why it's on your list and what you'll be able to do after it."
      />

      <div className="mt-12 grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-50px" }}
          transition={{ duration: 0.6 }}
          className="glass-strong relative overflow-hidden p-7"
        >
          <div className="mb-6 flex items-center justify-between">
            <span className="pill-glow text-[10px]">14-day plan</span>
            <span className="font-mono text-[11px] text-foreground/55">
              Adjacent skills · ~16h total
            </span>
          </div>

          <ol className="relative space-y-7">
            {/* Vertical gradient spine */}
            <div className="pointer-events-none absolute bottom-2 left-3 top-2 w-px bg-gradient-to-b from-skyline-400/40 via-indigo-400/30 to-magenta-500/20" />

            {PLAN.map((week, idx) => (
              <motion.li
                key={week.week}
                initial={{ opacity: 0, x: -10 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: idx * 0.1 }}
                className="relative pl-12"
              >
                <div className="absolute left-0 top-0.5 flex h-7 w-7 items-center justify-center rounded-full border border-white/15 bg-[#0a1029]/95 font-mono text-[11px] font-semibold text-foreground shadow-[0_0_24px_rgba(99,102,241,0.35)]">
                  {week.week}
                </div>
                <div className="flex items-baseline justify-between gap-3">
                  <h3 className="font-display text-base font-semibold">
                    {week.title}
                  </h3>
                  <span className="rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-0.5 font-mono text-[10px] text-foreground/65">
                    {week.hours}h
                  </span>
                </div>
                <p className="mt-1 text-sm text-foreground/60">{week.summary}</p>
                <ul className="mt-3 space-y-1.5 text-sm">
                  {week.items.map((it) => (
                    <li
                      key={it}
                      className="flex items-start gap-2 text-foreground/80"
                    >
                      <BookOpen className="mt-0.5 h-3.5 w-3.5 shrink-0 text-skyline-300" />
                      {it}
                    </li>
                  ))}
                </ul>
              </motion.li>
            ))}
          </ol>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, delay: 0.1 }}
          className="flex flex-col justify-between gap-6"
        >
          <div className="glass space-y-3 p-7">
            <div className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              <Sparkles className="h-3 w-3 text-skyline-300" />
              Honest scoring
            </div>
            <h4 className="font-display text-xl font-semibold">
              <span className="serif-accent">Honest</span> about uncertainty.
            </h4>
            <p className="text-sm text-foreground/65 text-pretty">
              SkillPilot reports a{" "}
              <span className="text-foreground">confidence band</span> for every
              skill. If we&apos;re unsure, we ask — we don&apos;t guess. Demo
              mode shows you exactly the same output without an API key.
            </p>
          </div>
          <div className="glass space-y-3 p-7">
            <div className="flex items-center gap-2 text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              <BookOpen className="h-3 w-3 text-skyline-300" />
              Curated resources
            </div>
            <h4 className="font-display text-xl font-semibold">
              <span className="serif-accent">Free</span>, curated, opinionated.
            </h4>
            <p className="text-sm text-foreground/65 text-pretty">
              Every resource ships with a one-line reason. No paywalls, no
              affiliate links — just the thing you should actually open next.
            </p>
            <Button asChild variant="secondary" className="mt-1 self-start">
              <Link href="/input">
                Run it yourself
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
