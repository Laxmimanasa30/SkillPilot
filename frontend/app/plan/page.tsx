import { PlanClient } from "@/components/plan/plan-client";
import { SectionHeading } from "@/components/shared/section-heading";

export const metadata = { title: "Learning Plan · SkillPilot" };

export default function PlanPage() {
  return (
    <section className="container py-12">
      <SectionHeading
        eyebrow="Personalized learning plan"
        title="A short, opinionated path forward."
        accents={["opinionated"]}
        description="Adjacent skills first, free resources only, every task explained."
      />
      <div className="mt-10">
        <PlanClient />
      </div>
    </section>
  );
}
