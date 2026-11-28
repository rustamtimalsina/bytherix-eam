"use client";

import React, { ReactNode } from "react";

interface AnimatedGradientTextProps {
  children: ReactNode;
  className?: string;
  speed?: number;
}

/**
 * 21st.dev / Magic UI official AnimatedGradientText
 * A refined pill badge with an ultra-thin 1px animated gradient border.
 * Zero tacky box shadows or radioactive glows.
 */
export function AnimatedGradientText({
  children,
  className = "",
  speed = 1,
}: AnimatedGradientTextProps) {
  return (
    <div
      style={
        {
          "--bg-size": `${speed * 300}%`,
        } as React.CSSProperties
      }
      className={`group relative inline-flex items-center justify-center rounded-full px-3.5 py-1 text-xs font-medium backdrop-blur-md bg-white/70 dark:bg-slate-900/70 border border-slate-200/60 dark:border-white/10 transition-colors duration-300 select-none ${className}`}
    >
      {/* 1px Animated Gradient Border Track */}
      <div
        className="absolute inset-0 block h-full w-full animate-gradient bg-gradient-to-r from-blue-500/30 via-indigo-500/40 to-cyan-400/30 dark:from-indigo-400/25 dark:via-cyan-400/35 dark:to-blue-400/25 bg-[length:var(--bg-size)_100%] p-[1px] rounded-full pointer-events-none"
        style={{
          WebkitMask:
            "linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)",
          WebkitMaskComposite: "destination-out",
          maskComposite: "exclude",
        }}
      />
      {children}
    </div>
  );
}
