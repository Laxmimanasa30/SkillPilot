"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Layers, Sparkles, Wand2, Zap } from "lucide-react";

import { Button } from "@/components/ui/button";
import { AnimatedNumber } from "@/components/shared/animated-number";
import { Spotlight } from "@/components/shared/spotlight";

export function Hero() {
  return (
    <section className="relative overflow-hidden">
      <Spotlight size={620} intensity={0.18}>
        <div className="container relative grid gap-12 py-20 md:py-24 lg:grid-cols-[1.18fr_0.82fr] lg:py-28">
          <div className="flex flex-col gap-8">
            <motion.span
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="pill-glow self-start"
            >
              <Sparkles className="h-3.5 w-3.5 text-skyline-300" />
              <span className="font-medium tracking-wide">
                Hybrid AI agent · evidence-backed
              </span>
            </motion.span>

            <motion.h1
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.7, delay: 0.05 }}
              className="text-hero font-display font-medium text-balance"
            >
              <span className="block text-foreground">Know exactly</span>
              <span className="block">
                <span className="serif-accent gradient-text">
                  what to learn next
                </span>
              </span>
              <span className="mt-1 block text-foreground/85">
                for the role you want.
              </span>
            </motion.h1>

            <motion.p
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.12 }}
              className="max-w-xl text-sm text-foreground/65 md:text-base text-pretty"
            >
              SkillPilot reads your resume + a job description, runs a short
              adaptive interview only on the skills it&apos;s unsure about,
              and generates a 7 / 14 / 30-day learning plan with curated
              free resources.
            </motion.p>

            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.18 }}
              className="flex flex-wrap items-center gap-3"
            >
              <Button asChild size="xl">
                <Link href="/input">
                  Start your assessment
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </Button>
              <Button asChild size="xl" variant="secondary">
                <Link href="/input?demo=1">
                  <Wand2 className="h-4 w-4" />
                  Try demo data
                </Link>
              </Button>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.25 }}
              className="mt-2 grid grid-cols-3 gap-x-6 gap-y-4 border-t border-white/10 pt-7"
            >
              <Metric icon={Layers} value={38} suffix="+" label="Skills in taxonomy" />
              <Metric icon={Zap} value={6} label="Adaptive questions" />
              <Metric icon={Sparkles} value={100} suffix="%" label="Free resources" />
            </motion.div>
          </div>

          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: 14 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 0.1 }}
            className="relative hidden lg:block"
          >
            <HeroPreview />
          </motion.div>
        </div>
      </Spotlight>
    </section>
  );
}

function Metric({
  icon: Icon,
  value,
  suffix,
  label,
}: {
  icon: typeof Layers;
  value: number;
  suffix?: string;
  label: string;
}) {
  return (
    <div className="flex flex-col">
      <div className="flex items-baseline gap-1">
        <AnimatedNumber
          value={value}
          suffix={suffix}
          className="font-display text-2xl font-medium tracking-tight text-foreground md:text-3xl"
        />
      </div>
      <div className="mt-1 flex items-center gap-1.5 text-[11px] uppercase tracking-[0.18em] text-foreground/45">
        <Icon className="h-3 w-3" />
        {label}
      </div>
    </div>
  );
}

function HeroPreview() {
  const ROWS = [
    { label: "Python", value: 86, hint: "Production · 5y · pytest" },
    { label: "RAG", value: 64, hint: "1 prototype, no reranking yet" },
    { label: "Vector DBs", value: 32, hint: "Ask: chunking + ANN trade-offs" },
    { label: "MLOps", value: 21, hint: "Adjacent skill — recommended" },
  ];
  return (
    <div className="relative animate-float">
      {/* Decorative outer ring */}
      <div className="absolute -inset-12 -z-10 rounded-[40px] bg-[radial-gradient(circle_at_top,rgba(99,102,241,0.18),transparent_70%)] blur-2xl" />
      <div className="absolute -inset-px -z-10 rounded-[28px] bg-gradient-to-br from-white/15 via-white/5 to-transparent opacity-60 blur-xl" />

      <div className="glass-strong relative space-y-5 rounded-3xl p-7">
        <div className="flex items-center justify-between">
          <span className="text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
            Live preview
          </span>
          <span className="pill text-[10px]">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.7)] animate-pulse-soft" />
            Demo session
          </span>
        </div>

        <div className="flex items-center gap-5">
          <div className="relative flex h-24 w-24 items-center justify-center rounded-full">
            <div className="absolute inset-0 rounded-full bg-gradient-to-br from-skyline-500/40 via-indigo-500/30 to-magenta-500/40 blur-2xl" />
            <div className="absolute inset-1 rounded-full border border-white/10 bg-[#0c1230]/80 backdrop-blur" />
            <div className="relative text-center">
              <div className="font-display text-3xl font-semibold tracking-tight">
                82
              </div>
              <div className="text-[9px] uppercase tracking-[0.2em] text-foreground/55">
                fit
              </div>
            </div>
          </div>
          <div>
            <div className="text-[11px] uppercase tracking-[0.18em] text-foreground/45">
              For role
            </div>
            <div className="mt-0.5 font-display text-lg font-semibold leading-tight">
              <span className="serif-accent">Strong match</span>
              <span className="text-foreground/65"> — 4 gaps to close</span>
            </div>
            <div className="mt-1 text-xs text-foreground/55">AI Engineer</div>
          </div>
        </div>

        <div className="space-y-3.5">
          {ROWS.map((row, idx) => (
            <motion.div
              key={row.label}
              initial={{ opacity: 0, x: 10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.4 + idx * 0.08, duration: 0.5 }}
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium">{row.label}</span>
                <span className="text-foreground/50">{row.hint}</span>
              </div>
              <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-white/[0.05]">
                <motion.div
                  className="h-full rounded-full bg-gradient-to-r from-skyline-400 via-indigo-400 to-magenta-500"
                  initial={{ width: 0 }}
                  animate={{ width: `${row.value}%` }}
                  transition={{
                    delay: 0.5 + idx * 0.08,
                    duration: 0.9,
                    ease: [0.22, 1, 0.36, 1],
                  }}
                />
              </div>
            </motion.div>
          ))}
        </div>

        <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-4 text-xs text-foreground/75">
          <div className="mb-1 flex items-center gap-1.5 text-[10px] uppercase tracking-[0.2em] text-foreground/45">
            <Sparkles className="h-3 w-3" /> SkillPilot suggests
          </div>
          <p className="text-foreground">
            14-day plan focused on{" "}
            <span className="serif-accent">RAG depth</span> + Vector DBs, then
            adjacent MLOps basics.{" "}
            <span className="font-mono text-skyline-200">~22h</span>.
          </p>
        </div>
      </div>
    </div>
  );
}
