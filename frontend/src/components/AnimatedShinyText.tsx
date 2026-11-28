"use client";

import React, { CSSProperties } from "react";

interface AnimatedShinyTextProps {
  children: React.ReactNode;
  className?: string;
  shimmerWidth?: number;
}

export function AnimatedShinyText({
  children,
  className = "",
  shimmerWidth = 100,
}: AnimatedShinyTextProps) {
  return (
    <span
      style={
        {
          "--shimmer-width": `${shimmerWidth}px`,
        } as CSSProperties
      }
      className={`inline-block bg-clip-text text-transparent bg-no-repeat [background-position:0_0] [background-size:var(--shimmer-width)_100%] [transition:background-position_1s_cubic-bezier(.6,.6,0,1)_infinite] bg-gradient-to-r from-neutral-900 via-indigo-500 to-neutral-900 dark:from-white/70 dark:via-white dark:to-white/70 animate-shimmer-sweep ${className}`}
    >
      {children}
    </span>
  );
}
