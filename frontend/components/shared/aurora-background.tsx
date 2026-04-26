"use client";

/**
 * Site-wide ambient background:
 *  - 3 huge blurred gradient blobs that drift slowly,
 *  - a faint grid overlay with a vignette mask,
 *  - a subtle film-grain texture.
 *
 * Fixed-position so it stays put while the page scrolls.
 */
export function AuroraBackground() {
  return (
    <div
      aria-hidden
      className="pointer-events-none fixed inset-0 -z-10 overflow-hidden"
    >
      <div
        className="absolute inset-0"
        style={{ background: "radial-gradient(ellipse at top, #0a0e22 0%, #06091c 50%, #04061a 100%)" }}
      />

      {/* Drifting aurora blobs */}
      <div className="absolute -left-[10%] top-[5%] h-[55vmax] w-[55vmax] rounded-full bg-[radial-gradient(circle_at_center,rgba(99,102,241,0.32),transparent_70%)] blur-3xl animate-aurora-slow" />
      <div className="absolute right-[-15%] top-[10%] h-[50vmax] w-[50vmax] rounded-full bg-[radial-gradient(circle_at_center,rgba(217,70,239,0.22),transparent_70%)] blur-3xl animate-aurora-mid" />
      <div className="absolute left-[20%] bottom-[-15%] h-[45vmax] w-[45vmax] rounded-full bg-[radial-gradient(circle_at_center,rgba(56,189,248,0.18),transparent_70%)] blur-3xl animate-aurora-fast" />

      {/* Faint grid */}
      <div className="absolute inset-0 grid-overlay opacity-60" />

      {/* Vignette to focus the eye */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_50%,rgba(0,0,0,0.55)_100%)]" />

      {/* Film grain */}
      <div
        className="absolute inset-0 opacity-[0.035] mix-blend-overlay"
        style={{
          backgroundImage:
            "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' /></filter><rect width='100%25' height='100%25' filter='url(%23n)'/></svg>\")",
        }}
      />
    </div>
  );
}
