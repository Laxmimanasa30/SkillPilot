import { ResultsClient } from "@/components/results/results-client";
import { SectionHeading } from "@/components/shared/section-heading";

export const metadata = { title: "Results · SkillPilot" };

export default function ResultsPage() {
  return (
    <section className="container py-12">
      <SectionHeading
        eyebrow="Step 3 of 3"
        title="Your assessment dashboard."
        accents={["dashboard"]}
        description="A candid view of where you stand against the role — with the evidence behind every number."
      />
      <div className="mt-10">
        <ResultsClient />
      </div>
    </section>
  );
}
