"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { zodResolver } from "@hookform/resolvers/zod";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowRight,
  FileUp,
  FlaskConical,
  Sparkles,
  Wand2,
} from "lucide-react";
import { Controller, useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Loading } from "@/components/shared/loading";
import { api } from "@/lib/api";
import { useSkillPilot } from "@/lib/store";
import type { ExperienceLevel, SampleResponse } from "@/lib/types";
import { cn } from "@/lib/utils";

const schema = z.object({
  jobDescription: z.string().min(40, "JD looks too short"),
  resume: z.string().min(40, "Resume looks too short"),
  experienceLevel: z.enum(["junior", "mid", "senior", "lead"]),
  targetRole: z.string().optional(),
  demo: z.boolean().default(false),
});

type FormValues = z.infer<typeof schema>;

export function InputForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { draft, setDraft, setSession } = useSkillPilot();
  const [samples, setSamples] = useState<SampleResponse[]>([]);
  const [loadingSamples, setLoadingSamples] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [uploadingResume, setUploadingResume] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      jobDescription: draft.jobDescription,
      resume: draft.resume,
      experienceLevel: draft.experienceLevel,
      targetRole: draft.targetRole,
      demo: draft.demo,
    },
  });

  useEffect(() => {
    setLoadingSamples(true);
    api
      .samples()
      .then(setSamples)
      .catch(() => setSamples([]))
      .finally(() => setLoadingSamples(false));
  }, []);

  useEffect(() => {
    if (searchParams?.get("demo") === "1" && !form.getValues("jobDescription")) {
      // Auto-load the first sample if available.
      const first = samples[0];
      if (first) {
        applySample(first);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [samples, searchParams]);

  function applySample(sample: SampleResponse) {
    form.setValue("jobDescription", sample.job_description);
    form.setValue("resume", sample.resume);
    form.setValue("experienceLevel", sample.experience_level);
    form.setValue("targetRole", sample.target_role || "");
    form.setValue("demo", true);
  }

  async function handleResumeUpload(file: File | null) {
    if (!file) return;
    setError(null);
    setUploadingResume(true);
    try {
      const result = await api.uploadResume(file);
      form.setValue("resume", result.text, { shouldValidate: true });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not parse file.");
    } finally {
      setUploadingResume(false);
    }
  }

  async function onSubmit(values: FormValues) {
    setError(null);
    setSubmitting(true);
    setDraft({
      jobDescription: values.jobDescription,
      resume: values.resume,
      experienceLevel: values.experienceLevel,
      targetRole: values.targetRole ?? "",
      demo: values.demo,
    });
    try {
      const response = await api.createAssessment({
        job_description: values.jobDescription,
        resume: values.resume,
        experience_level: values.experienceLevel,
        target_role: values.targetRole?.trim() || null,
        demo: values.demo,
      });
      setSession(response.session);
      router.push("/assess");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setSubmitting(false);
    }
  }

  return (
    <form
      className="grid gap-6 lg:grid-cols-[1.4fr_0.9fr]"
      onSubmit={form.handleSubmit(onSubmit)}
    >
      <div className="space-y-6">
        <Card className="p-7">
          <Label htmlFor="jd">Job description</Label>
          <Textarea
            id="jd"
            placeholder="Paste the JD…"
            className="mt-2 min-h-[220px] text-[15px]"
            {...form.register("jobDescription")}
          />
          {form.formState.errors.jobDescription && (
            <p className="mt-2 text-xs text-rose-300">
              {form.formState.errors.jobDescription.message}
            </p>
          )}
        </Card>

        <Card className="p-7">
          <div className="flex items-center justify-between">
            <Label htmlFor="resume">Resume</Label>
            <label className="group inline-flex cursor-pointer items-center gap-2 rounded-lg border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs text-foreground/70 transition-colors hover:border-white/20 hover:bg-white/[0.08] hover:text-foreground">
              <FileUp className="h-3.5 w-3.5" />
              Upload PDF / TXT
              <input
                type="file"
                accept=".pdf,.txt,text/plain,application/pdf"
                className="hidden"
                onChange={(e) => handleResumeUpload(e.target.files?.[0] ?? null)}
              />
            </label>
          </div>
          <Textarea
            id="resume"
            placeholder="Paste resume content (or upload above)…"
            className="mt-2 min-h-[240px] text-[15px]"
            {...form.register("resume")}
          />
          {uploadingResume && <Loading className="mt-3" label="Extracting resume text…" />}
          {form.formState.errors.resume && (
            <p className="mt-2 text-xs text-rose-300">
              {form.formState.errors.resume.message}
            </p>
          )}
        </Card>
      </div>

      <div className="space-y-6">
        <Card emphasis="strong" className="space-y-5 p-7">
          <h3 className="text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
            Context
          </h3>

          <div>
            <Label htmlFor="targetRole">Target role (optional)</Label>
            <Input
              id="targetRole"
              placeholder="e.g. AI Engineer, Senior Frontend Engineer"
              className="mt-2"
              {...form.register("targetRole")}
            />
          </div>

          <div>
            <Label>Experience level</Label>
            <Controller
              control={form.control}
              name="experienceLevel"
              render={({ field }) => (
                <Select
                  value={field.value}
                  onValueChange={(v) => field.onChange(v as ExperienceLevel)}
                >
                  <SelectTrigger className="mt-2">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="junior">Junior (0–2y)</SelectItem>
                    <SelectItem value="mid">Mid (2–5y)</SelectItem>
                    <SelectItem value="senior">Senior (5y+)</SelectItem>
                    <SelectItem value="lead">Lead / Staff</SelectItem>
                  </SelectContent>
                </Select>
              )}
            />
          </div>

          <Controller
            control={form.control}
            name="demo"
            render={({ field }) => (
              <button
                type="button"
                onClick={() => field.onChange(!field.value)}
                className={cn(
                  "flex w-full items-start gap-3 rounded-xl border border-white/10 bg-white/[0.04] p-4 text-left transition-colors hover:bg-white/[0.07]",
                  field.value && "border-skyline-400/50 bg-skyline-400/[0.06]",
                )}
              >
                <FlaskConical
                  className={cn(
                    "mt-0.5 h-4 w-4",
                    field.value ? "text-skyline-300" : "text-foreground/60",
                  )}
                />
                <div className="space-y-0.5">
                  <div className="text-sm font-medium">Force demo mode</div>
                  <div className="text-xs text-foreground/55">
                    Skip the LLM provider entirely. Outputs come from the
                    deterministic pipeline only.
                  </div>
                </div>
              </button>
            )}
          />
        </Card>

        <Card className="p-7">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-[10px] font-medium uppercase tracking-[0.22em] text-foreground/45">
              Sample inputs
            </h3>
            {loadingSamples && <Loading label="Loading…" />}
          </div>
          <div className="space-y-2">
            {samples.length === 0 && !loadingSamples && (
              <p className="text-xs text-foreground/55">
                Backend offline. Start it with{" "}
                <code className="text-foreground">uvicorn main:app</code>.
              </p>
            )}
            {samples.map((sample) => (
              <button
                key={sample.id}
                type="button"
                onClick={() => applySample(sample)}
                className="group flex w-full items-center justify-between rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 text-left text-sm transition-colors hover:border-skyline-400/40 hover:bg-skyline-400/[0.05]"
              >
                <div>
                  <div className="font-medium">{sample.label}</div>
                  <div className="text-xs text-foreground/50">
                    {sample.experience_level} · {sample.target_role || "—"}
                  </div>
                </div>
                <Wand2 className="h-3.5 w-3.5 text-foreground/40 transition-colors group-hover:text-skyline-300" />
              </button>
            ))}
          </div>
        </Card>

        {error && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-start gap-3 rounded-xl border border-rose-400/30 bg-rose-400/10 p-3 text-sm text-rose-100"
          >
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </motion.div>
        )}

        <Button
          type="submit"
          size="xl"
          disabled={submitting}
          className="w-full"
        >
          {submitting ? (
            <Loading label="Running assessment…" className="text-white" />
          ) : (
            <>
              <Sparkles className="h-4 w-4" />
              Run assessment
              <ArrowRight className="h-4 w-4" />
            </>
          )}
        </Button>
      </div>
    </form>
  );
}
