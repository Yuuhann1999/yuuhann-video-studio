import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

/**
 * Warm editorial amber/coral radial light leak sweep (Mao 70.0s style).
 * Drop cleanly across scene entry or beat transitions.
 */
export const LightLeakWipe: React.FC<{
  duration?: number;
  tint?: string;
}> = ({ duration = 18, tint = "rgba(255, 146, 92, 0.85)" }) => {
  const frame = useCurrentFrame();
  if (frame > duration) return null;

  const p = frame / duration;
  const opacity = interpolate(p, [0, 0.35, 1], [0, 0.92, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const sweepX = interpolate(p, [0, 1], [-35, 115], {
    easing: Easing.inOut(Easing.cubic),
  });
  const scale = interpolate(p, [0, 0.4, 1], [0.85, 1.25, 1.05]);

  return (
    <AbsoluteFill style={{ pointerEvents: "none", zIndex: 85, opacity }}>
      <div
        style={{
          position: "absolute",
          inset: -200,
          background: `radial-gradient(48% 68% at ${sweepX}% 50%, ${tint} 0%, rgba(255, 209, 102, 0.45) 36%, transparent 72%)`,
          transform: `scale(${scale})`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * Directional velocity-eased whip slide container for crisp Motion transitions.
 */
export const WhipSlide: React.FC<{
  direction?: "left" | "right" | "up";
  duration?: number;
  children: React.ReactNode;
}> = ({ direction = "left", duration = 14, children }) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, duration], [0, 1], {
    easing: Easing.bezier(0.16, 1, 0.3, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const dist = (1 - t) * 180;
  const tx = direction === "left" ? dist : direction === "right" ? -dist : 0;
  const ty = direction === "up" ? dist * 0.7 : 0;
  const op = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        opacity: op,
        transform: `translate3d(${tx}px, ${ty}px, 0)`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

/**
 * Clean camera zoom-through push entrance.
 */
export const ZoomThrough: React.FC<{
  fromScale?: number;
  duration?: number;
  children: React.ReactNode;
}> = ({ fromScale = 0.88, duration = 16, children }) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, duration], [0, 1], {
    easing: Easing.bezier(0.22, 1, 0.36, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const scale = interpolate(t, [0, 1], [fromScale, 1]);
  const op = interpolate(frame, [0, 7], [0, 1], { extrapolateRight: "clamp" });

  return (
    <AbsoluteFill
      style={{
        opacity: op,
        transform: `scale(${scale})`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};
