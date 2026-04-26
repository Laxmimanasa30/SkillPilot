import * as React from "react";

import { cn } from "@/lib/utils";

export type TextareaProps = React.TextareaHTMLAttributes<HTMLTextAreaElement>;

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, ...props }, ref) => {
    return (
      <textarea
        ref={ref}
        className={cn(
          "flex min-h-[120px] w-full rounded-xl border border-white/10 bg-white/[0.04] px-3.5 py-3 text-sm text-foreground placeholder:text-foreground/40 ring-offset-background transition-colors focus-visible:border-skyline-400/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-skyline-400/40 focus-visible:ring-offset-0 disabled:cursor-not-allowed disabled:opacity-50",
          className,
        )}
        {...props}
      />
    );
  },
);
Textarea.displayName = "Textarea";
