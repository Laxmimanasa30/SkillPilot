"use client";

import { useEffect, useState } from "react";
import { useInView, useMotionValue, useSpring, useTransform } from "framer-motion";
import { useRef } from "react";

interface AnimatedNumberProps {
  value: number;
  duration?: number;
  suffix?: string;
  prefix?: string;
  decimals?: number;
  className?: string;
}

/**
 * Counts up from 0 to `value` once the element scrolls into view.
 * Uses Framer Motion's spring so the animation has a natural feel.
 */
export function AnimatedNumber({
  value,
  suffix = "",
  prefix = "",
  decimals = 0,
  className,
}: AnimatedNumberProps) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true, margin: "-50px" });
  const motion = useMotionValue(0);
  const spring = useSpring(motion, { stiffness: 80, damping: 20 });
  const display = useTransform(spring, (v) =>
    `${prefix}${v.toFixed(decimals)}${suffix}`,
  );
  const [text, setText] = useState(`${prefix}0${suffix}`);

  useEffect(() => {
    if (inView) motion.set(value);
  }, [inView, motion, value]);

  useEffect(() => {
    return display.on("change", (latest) => setText(latest));
  }, [display]);

  return (
    <span ref={ref} className={className}>
      {text}
    </span>
  );
}
