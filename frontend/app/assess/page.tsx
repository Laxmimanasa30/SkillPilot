import { AssessmentClient } from "@/components/assessment/assessment-client";
import { SectionHeading } from "@/components/shared/section-heading";

export const metadata = { title: "Assessment · SkillPilot" };

export default function AssessmentPage() {
  return (
    <section className="container py-12">
      <SectionHeading
        eyebrow="Step 2 of 3"
        title="Adaptive interview."
        accents={["Adaptive"]}
        description="We only ask follow-ups about the skills we're not sure about. Each answer rescores the matrix in real time."
      />
      <div className="mt-10">
        <AssessmentClient />
      </div>
    </section>
  );
}
