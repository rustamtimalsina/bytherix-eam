"use client";

import React from "react";
import { motion, type Variants } from "framer-motion";

interface TextBlurRevealProps {
  text: string;
  className?: string;
  duration?: number;
  delay?: number;
}

/**
 * 21st.dev Text Blur Reveal
 * Cinematic word-by-word blur-in transition with smooth spring physics.
 * Pure typography, no clickable buttons, no cursor blocks.
 */
export function TextBlurReveal({
  text,
  className = "",
  duration = 0.6,
  delay = 0.08,
}: TextBlurRevealProps) {
  const words = text.split(" ");

  const container: Variants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: delay,
        delayChildren: 0.05,
      },
    },
  };

  const child: Variants = {
    hidden: {
      opacity: 0,
      filter: "blur(12px)",
      y: 8,
    },
    visible: {
      opacity: 1,
      filter: "blur(0px)",
      y: 0,
      transition: {
        type: "spring",
        damping: 14,
        stiffness: 120,
        duration: duration,
      },
    },
  };

  return (
    <motion.span
      variants={container}
      initial="hidden"
      animate="visible"
      className={`inline-flex flex-wrap justify-center gap-x-[0.3em] cursor-default select-none ${className}`}
    >
      {words.map((word, index) => (
        <motion.span
          key={`${word}-${index}`}
          variants={child}
          className="inline-block"
        >
          {word}
        </motion.span>
      ))}
    </motion.span>
  );
}
