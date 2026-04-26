"use client";

import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-xl text-sm font-medium ring-offset-background transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        default:
          "shine-on-hover bg-[linear-gradient(120deg,#3b54f0_0%,#7c3aed_55%,#d946ef_100%)] bg-[length:200%_200%] text-white shadow-[0_10px_40px_-10px_rgba(99,102,241,0.7)] hover:bg-[length:160%_160%] hover:shadow-[0_18px_50px_-10px_rgba(168,85,247,0.65)] active:scale-[0.98]",
        secondary:
          "border border-white/10 bg-white/[0.04] text-foreground backdrop-blur-md hover:border-white/20 hover:bg-white/[0.08]",
        ghost: "text-foreground/80 hover:bg-white/5 hover:text-foreground",
        outline:
          "border border-white/15 bg-transparent text-foreground hover:border-white/30 hover:bg-white/5",
        destructive:
          "bg-rose-600/90 text-white hover:bg-rose-500",
        link: "text-skyline-300 underline-offset-4 hover:underline",
      },
      size: {
        default: "h-10 px-5 py-2",
        sm: "h-8 rounded-lg px-3 text-xs",
        lg: "h-12 rounded-xl px-7 text-base",
        xl: "h-14 rounded-2xl px-9 text-base",
        icon: "h-10 w-10",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  },
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        ref={ref}
        className={cn(buttonVariants({ variant, size }), className)}
        {...props}
      />
    );
  },
);
Button.displayName = "Button";

export { buttonVariants };
