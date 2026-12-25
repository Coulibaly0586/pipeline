"use client";

import { useEffect, useRef } from "react";

/**
 * Fine barre sous l'en-tête : la part du chapitre déjà lue.
 * Purement visuelle (aria-hidden) ; le sommaire donne déjà la position aux lecteurs d'écran.
 */
export function ReadingProgress({ target }: { target: string }) {
  const bar = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const element = document.querySelector<HTMLElement>(target);
    if (!element || !bar.current) return;
    let frame = 0;
    const update = () => {
      frame = 0;
      const rect = element.getBoundingClientRect();
      const total = rect.height - window.innerHeight;
      const ratio = total <= 0 ? 1 : Math.min(1, Math.max(0, -rect.top / total));
      bar.current?.style.setProperty("transform", `scaleX(${ratio})`);
    };
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  }, [target]);

  return (
    <div className="reading-progress" aria-hidden>
      <div ref={bar} className="reading-progress-bar" />
    </div>
  );
}
