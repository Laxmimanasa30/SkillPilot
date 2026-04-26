"use client";

import { useEffect, useState } from "react";
import { Check, Compass, Download, FileText, Share2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";
import { Loading } from "@/components/shared/loading";
import { api } from "@/lib/api";
import { useSkillPilot } from "@/lib/store";
import { downloadBlob } from "@/lib/utils";

export function ExportClient() {
  const { session, setSession, lastSessionId } = useSkillPilot();
  const [hydrating, setHydrating] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [downloadingJson, setDownloadingJson] = useState(false);
  const [copied, setCopied] = useState(false);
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

  if (hydrating) return <Loading label="Loading session…" />;

  if (!session) {
    return (
      <EmptyState
        icon={Compass}
        title="Nothing to export yet"
        description="Run an assessment first, then come back here for downloads."
        ctaLabel="Start an assessment"
        ctaHref="/input"
      />
    );
  }

  async function downloadPdf() {
    setError(null);
    setDownloadingPdf(true);
    try {
      const response = await fetch(api.exportPdfUrl(session!.id));
      if (!response.ok) throw new Error(`PDF export failed (${response.status})`);
      const blob = await response.blob();
      downloadBlob(blob, `skillpilot-${session!.id.slice(0, 8)}.pdf`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "PDF export failed.");
    } finally {
      setDownloadingPdf(false);
    }
  }

  async function downloadJson() {
    setError(null);
    setDownloadingJson(true);
    try {
      const response = await fetch(api.exportJsonUrl(session!.id));
      if (!response.ok) throw new Error(`JSON export failed (${response.status})`);
      const blob = await response.blob();
      downloadBlob(blob, `skillpilot-${session!.id.slice(0, 8)}.json`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "JSON export failed.");
    } finally {
      setDownloadingJson(false);
    }
  }

  async function copyShare() {
    const text =
      `${session!.summary.headline}\n\n` +
      `Fit: ${Math.round(session!.summary.fit_score)} / 100 · ` +
      `Overall: ${Math.round(session!.summary.overall_score)} / 100\n\n` +
      `${session!.summary.narrative}`;
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2200);
    } catch {
      setError("Clipboard not available — copy from the preview below.");
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
      <Card className="space-y-5 p-6">
        <h3 className="font-display text-xl font-semibold">
          {session.summary.headline}
        </h3>
        <p className="text-sm text-foreground/65">{session.summary.narrative}</p>

        <div className="grid gap-3 sm:grid-cols-2">
          <Button onClick={downloadPdf} disabled={downloadingPdf}>
            {downloadingPdf ? (
              <Loading className="text-white" label="Building PDF…" />
            ) : (
              <>
                <FileText className="h-4 w-4" />
                Download PDF report
              </>
            )}
          </Button>
          <Button
            variant="secondary"
            onClick={downloadJson}
            disabled={downloadingJson}
          >
            {downloadingJson ? (
              <Loading label="Preparing JSON…" />
            ) : (
              <>
                <Download className="h-4 w-4" />
                Download JSON
              </>
            )}
          </Button>
          <Button variant="outline" onClick={copyShare} className="sm:col-span-2">
            {copied ? (
              <>
                <Check className="h-4 w-4 text-emerald-300" />
                Copied to clipboard
              </>
            ) : (
              <>
                <Share2 className="h-4 w-4" />
                Copy summary for sharing
              </>
            )}
          </Button>
        </div>

        {error && (
          <p className="rounded-xl border border-rose-400/30 bg-rose-400/10 p-3 text-xs text-rose-100">
            {error}
          </p>
        )}

        <div className="grid grid-cols-2 gap-3 text-xs text-foreground/65">
          <Pill label="Session" value={session.id.slice(0, 8) + "…"} />
          <Pill label="Provider" value={session.provider} />
          <Pill label="Mode" value={session.demo_mode ? "Demo" : "Live"} />
          <Pill
            label="Generated"
            value={new Date(session.created_at).toLocaleString()}
          />
        </div>
      </Card>

      <Card className="p-6">
        <h4 className="text-sm font-semibold text-foreground/80">
          Demo summary preview
        </h4>
        <p className="mt-1 text-xs text-foreground/55">
          A quick at-a-glance snapshot — the full PDF report includes the skill
          matrix, evidence snippets, interview answers, and the learning plan.
        </p>
        <div className="mt-4 space-y-3 text-sm">
          <Section title="Strengths" items={session.summary.strengths} tone="emerald" />
          <Section title="Gaps" items={session.summary.gaps} tone="rose" />
          <Section title="Risks" items={session.summary.risks} tone="amber" />
        </div>
      </Card>
    </div>
  );
}

function Pill({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2">
      <div className="text-[10px] uppercase tracking-wider text-foreground/45">
        {label}
      </div>
      <div className="mt-1 truncate text-sm text-foreground">{value}</div>
    </div>
  );
}

function Section({
  title,
  items,
  tone,
}: {
  title: string;
  items: string[];
  tone: "emerald" | "rose" | "amber";
}) {
  const dot =
    tone === "emerald"
      ? "bg-emerald-300"
      : tone === "rose"
        ? "bg-rose-300"
        : "bg-amber-300";
  return (
    <div className="rounded-xl border border-white/5 bg-white/[0.02] p-3">
      <h5 className="text-xs font-semibold text-foreground/70">{title}</h5>
      {items.length === 0 ? (
        <p className="mt-1 text-xs text-foreground/45">—</p>
      ) : (
        <ul className="mt-2 space-y-1.5 text-foreground/85">
          {items.map((item, idx) => (
            <li key={idx} className="flex items-start gap-2">
              <span className={`mt-1.5 h-1.5 w-1.5 rounded-full ${dot}`} />
              {item}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
