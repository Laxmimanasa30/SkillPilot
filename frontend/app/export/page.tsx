import { ExportClient } from "@/components/export/export-client";
import { SectionHeading } from "@/components/shared/section-heading";

export const metadata = { title: "Export · SkillPilot" };

export default function ExportPage() {
  return (
    <section className="container py-12">
      <SectionHeading
        eyebrow="Export & share"
        title="Take it with you."
        accents={["with you"]}
        description="Download a polished PDF report or the raw JSON. Share with mentors, hiring managers, or future-you."
      />
      <div className="mt-10">
        <ExportClient />
      </div>
    </section>
  );
}
