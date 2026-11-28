"use client";

import React, { useMemo } from "react";

interface TextShimmerProps {
  children: string;
  as?: React.ElementType;
  className?: string;
  duration?: number;
  spread?: number;
}

/**
 * 21st.dev / Motion Primitives official TextShimmer
 * Smooth continuous highlight sweep across text with uniform base typography.
 * Completely eliminates mismatched or awkwardly colored words.
 */
export function TextShimmer({
  children,
  as: Component = "span",
  className = "",
  duration = 2.8,
  spread = 2,
}: TextShimmerProps) {
  const dynamicStyles = useMemo(
    () =>
      ({
        "--base-duration": `${duration}s`,
        "--spread": `${spread}`,
      } as React.CSSProperties),
    [duration, spread]
  );

  return (
    <Component
      style={dynamicStyles}
      className={`relative inline-block select-none cursor-default bg-[length:250%_100%,auto] bg-clip-text text-transparent [background-position:0_0] [background-repeat:no-repeat] animate-text-shimmer ${
        // Light mode: solid slate-900 base with smooth indigo-600 shimmer highlight
        // Dark mode: solid crisp white base with vibrant indigo-300 shimmer highlight
        "[--base-color:#0f172a] [--base-gradient-color:#6366f1] dark:[--base-color:#ffffff] dark:[--base-gradient-color:#a5b4fc] [background-image:linear-gradient(90deg,var(--base-color)_0%,var(--base-gradient-color)_calc(50%*var(--spread)),var(--base-color)_calc(100%*var(--spread)))]"
      } ${className}`}
    >
      {children}
    </Component>
  );
}
