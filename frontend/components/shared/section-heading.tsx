import { cn } from "@/lib/utils";

interface SectionHeadingProps {
  eyebrow?: string;
  title: string;
  /** Words inside the title that should render in italic serif accent. */
  accents?: string[];
  description?: string;
  className?: string;
  align?: "left" | "center";
}

/**
 * Renders a section title with optional italic serif accent words.
 * Provide accent phrases via `accents` — they'll be replaced with a
 * `<span class="serif-accent">…</span>` block inside the title.
 */
export function SectionHeading({
  eyebrow,
  title,
  accents = [],
  description,
  className,
  align = "left",
}: SectionHeadingProps) {
  const titleNode =
    accents.length === 0
      ? title
      : renderWithAccents(title, accents);

  return (
    <div
      className={cn(
        "flex flex-col gap-3",
        align === "center" && "items-center text-center",
        className,
      )}
    >
      {eyebrow && (
        <span className="text-[11px] font-medium uppercase tracking-[0.22em] text-foreground/50">
          <span className="mr-2 inline-block h-px w-6 translate-y-[-3px] bg-gradient-to-r from-skyline-400/0 to-skyline-400/80 align-middle" />
          {eyebrow}
        </span>
      )}
      <h2 className="text-display font-display font-medium text-balance">
        {titleNode}
      </h2>
      {description && (
        <p
          className={cn(
            "max-w-2xl text-sm text-foreground/60 text-pretty md:text-base",
            align === "center" && "mx-auto",
          )}
        >
          {description}
        </p>
      )}
    </div>
  );
}

function renderWithAccents(title: string, accents: string[]) {
  // Build a regex that matches any of the accent phrases (case-insensitive).
  const escaped = accents
    .map((a) => a.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))
    .join("|");
  const regex = new RegExp(`(${escaped})`, "gi");
  const parts = title.split(regex);
  return parts.map((part, idx) =>
    accents.some((a) => a.toLowerCase() === part.toLowerCase()) ? (
      <span key={idx} className="serif-accent gradient-text">
        {part}
      </span>
    ) : (
      <span key={idx}>{part}</span>
    ),
  );
}
