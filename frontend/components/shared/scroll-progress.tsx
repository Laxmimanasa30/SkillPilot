"use client";

import { motion, useScroll, useSpring } from "framer-motion";

/**
 * Thin gradient line at the very top of the viewport that fills as the
 * page scrolls. Uses a spring so it never feels jittery.
 */
export function ScrollProgress() {
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, {
    stiffness: 130,
    damping: 24,
    mass: 0.4,
  });

  return (
    <motion.div
      style={{ scaleX, transformOrigin: "0% 50%" }}
      className="fixed inset-x-0 top-0 z-[60] h-[2px] bg-gradient-to-r from-skyline-400 via-indigo-400 to-magenta-500 shadow-[0_0_12px_rgba(165,180,252,0.6)]"
      aria-hidden
    />
  );
}
