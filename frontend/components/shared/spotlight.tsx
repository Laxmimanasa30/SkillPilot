"use client";

import { useEffect, useRef } from "react";

/**
 * Cursor-following radial spotlight. Wrap any element with this and
 * mouse movement reveals a soft glow that tracks the pointer.
 *
 *   <Spotlight>
 *     <YourBlock />
 *   </Spotlight>
 *
 * Implementation uses CSS variables + a small mousemove listener so we
 * avoid re-rendering React subtrees on every frame.
 */
export function Spotlight({
  children,
  className = "",
  size = 520,
  intensity = 0.18,
}: {
  children: React.ReactNode;
  className?: string;
  size?: number;
  intensity?: number;
}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const onMove = (e: MouseEvent) => {
      const rect = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - rect.left}px`);
      el.style.setProperty("--my", `${e.clientY - rect.top}px`);
      el.style.setProperty("--opacity", "1");
    };

    const onLeave = () => {
      el.style.setProperty("--opacity", "0");
    };

    el.addEventListener("mousemove", onMove);
    el.addEventListener("mouseleave", onLeave);
    return () => {
      el.removeEventListener("mousemove", onMove);
      el.removeEventListener("mouseleave", onLeave);
    };
  }, []);

  return (
    <div
      ref={ref}
      className={`relative ${className}`}
      style={
        {
          "--mx": "50%",
          "--my": "50%",
          "--opacity": "0",
          "--size": `${size}px`,
          "--intensity": intensity,
        } as React.CSSProperties
      }
    >
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 z-0 rounded-[inherit] transition-opacity duration-500"
        style={{
          opacity: "var(--opacity)" as unknown as number,
          background:
            "radial-gradient(var(--size) circle at var(--mx) var(--my), rgba(165,180,252,calc(var(--intensity))), transparent 70%)",
        }}
      />
      <div className="relative z-10">{children}</div>
    </div>
  );
}
