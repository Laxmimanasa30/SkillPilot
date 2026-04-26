"use client";

import { motion } from "framer-motion";
import {
  BarChart3,
  Brain,
  ClipboardCheck,
  GraduationCap,
  MessagesSquare,
  Upload,
} from "lucide-react";

import { SectionHeading } from "@/components/shared/section-heading";

const STEPS = [
  {
    icon: Upload,
    title: "Upload",
    body: "Paste your JD and resume, or use a sample. PDF + plain text supported.",
  },
  {
    icon: Brain,
    title: "Parse",
    body: "We normalize 38+ skills with deterministic matchers + lightweight embeddings.",
  },
  {
    icon: ClipboardCheck,
    title: "Score",
    body: "We score proficiency, confidence, importance, and pull evidence snippets.",
  },
  {
    icon: MessagesSquare,
    title: "Probe",
    body: "Adaptive interview — only 5 to 7 questions for skills we're unsure about.",
  },
  {
    icon: BarChart3,
    title: "Explain",
    body: "Dashboard with strengths, gaps, risks, and per-skill rationale.",
  },
  {
    icon: GraduationCap,
    title: "Plan",
    body: "Personalized 7/14/30-day plan, adjacent skills first, free resources only.",
  },
] as const;

export function HowItWorks() {
  return (
    <section className="container relative py-24">
      <SectionHeading
        eyebrow="The pipeline"
        title="A real agent — not a keyword matcher."
        accents={["A real agent"]}
        description="Every step is observable. Every score has evidence behind it. Confidence is honest."
      />

      <div className="relative mt-14">
        {/* Decorative connecting line behind the cards */}
        <div className="pointer-events-none absolute left-1/2 top-1/2 hidden h-px w-[80%] -translate-x-1/2 -translate-y-1/2 bg-gradient-to-r from-transparent via-white/15 to-transparent lg:block" />

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {STEPS.map((step, idx) => (
            <motion.div
              key={step.title}
              initial={{ opacity: 0, y: 18 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.5, delay: idx * 0.07 }}
              className="glass card-grad-border group relative overflow-hidden p-7"
            >
              {/* Number watermark */}
              <span className="pointer-events-none absolute right-4 top-2 select-none font-display text-7xl font-bold leading-none text-white/[0.025] transition-colors group-hover:text-white/[0.04]">
                {String(idx + 1).padStart(2, "0")}
              </span>

              <div className="relative flex h-11 w-11 items-center justify-center rounded-2xl border border-white/10 bg-gradient-to-br from-white/[0.08] to-white/[0.02] shadow-[inset_0_1px_0_rgba(255,255,255,0.08)]">
                <step.icon className="h-4 w-4 text-skyline-200" />
              </div>
              <div className="mt-5 flex items-baseline gap-2">
                <span className="font-mono text-[10px] uppercase tracking-[0.22em] text-foreground/45">
                  Step {idx + 1}
                </span>
              </div>
              <h3 className="mt-1 font-display text-lg font-semibold">
                {step.title}
              </h3>
              <p className="mt-2 text-sm text-foreground/60 text-pretty">
                {step.body}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
