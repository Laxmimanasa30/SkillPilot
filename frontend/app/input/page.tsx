import { Suspense } from "react";

import { InputForm } from "@/components/input/input-form";
import { Loading } from "@/components/shared/loading";
import { SectionHeading } from "@/components/shared/section-heading";

export const metadata = {
  title: "New Assessment · SkillPilot",
};

export default function InputPage() {
  return (
    <section className="container py-12">
      <SectionHeading
        eyebrow="Step 1 of 3"
        title="Tell us about the role and the candidate."
        accents={["the role"]}
        description="Paste a JD and resume, or load a sample. We'll do the parsing, scoring, and follow-up questions."
      />
      <div className="mt-10">
        <Suspense fallback={<Loading label="Preparing the form…" />}>
          <InputForm />
        </Suspense>
      </div>
    </section>
  );
}
