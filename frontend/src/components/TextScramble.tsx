"use client";

import React, { useEffect, useState, useRef, useCallback } from "react";

interface TextScrambleProps {
  text: string;
  className?: string;
  triggerOnHover?: boolean;
  triggerOnClick?: boolean;
  duration?: number;
  characterSet?: string;
  revealSpeed?: number;
}

const DEFAULT_CHARS = "0101XYZ_#@%&*<>-+=/\\[]{}";

export function TextScramble({
  text,
  className = "",
  triggerOnHover = true,
  triggerOnClick = true,
  duration = 1.3,
  characterSet = DEFAULT_CHARS,
}: TextScrambleProps) {
  const [displayText, setDisplayText] = useState(text);
  const [isScrambling, setIsScrambling] = useState(false);
  const isRunningRef = useRef(false);
  const frameRef = useRef<number | null>(null);

  const scramble = useCallback(() => {
    if (isRunningRef.current) return;
    isRunningRef.current = true;
    setIsScrambling(true);

    const startTime = performance.now();
    const totalDuration = duration * 1000;

    const animate = (currentTime: number) => {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / totalDuration, 1);

      // Smooth cubic ease-out for realistic cyber decryption
      const easedProgress = 1 - Math.pow(1 - progress, 3);
      const resolvedCount = Math.floor(easedProgress * text.length);

      let result = "";
      for (let i = 0; i < text.length; i++) {
        if (text[i] === " ") {
          result += " ";
        } else if (i < resolvedCount) {
          result += text[i];
        } else {
          const randomIndex = Math.floor(Math.random() * characterSet.length);
          result += characterSet[randomIndex];
        }
      }

      setDisplayText(result);

      if (progress < 1) {
        frameRef.current = requestAnimationFrame(animate);
      } else {
        setDisplayText(text);
        isRunningRef.current = false;
        setIsScrambling(false);
      }
    };

    frameRef.current = requestAnimationFrame(animate);
  }, [text, duration, characterSet]);

  useEffect(() => {
    // 200ms initial delay so mount & browser paint are complete before animation kicks off
    const timer = setTimeout(() => {
      scramble();
    }, 200);

    return () => {
      clearTimeout(timer);
      if (frameRef.current) cancelAnimationFrame(frameRef.current);
    };
  }, [scramble]);

  return (
    <span
      onClick={triggerOnClick ? scramble : undefined}
      onMouseEnter={triggerOnHover ? scramble : undefined}
      className={`inline-block select-none cursor-pointer transition-all duration-200 group relative ${className}`}
      title="Click or hover to decrypt"
    >
      <span>{displayText}</span>
      {isScrambling && (
        <span className="inline-block ml-0.5 w-2 h-4 sm:h-5 bg-cyan-400 dark:bg-cyan-300 animate-pulse align-middle" />
      )}
    </span>
  );
}
