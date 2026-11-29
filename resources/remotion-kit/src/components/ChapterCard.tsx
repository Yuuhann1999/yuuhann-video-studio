import React from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_MONO, PALETTE, StageCanvas } from "./StageCanvas";
import { LightLeakWipe } from "./Transitions";

interface ChapterCardProps {
  num: string;      // e.g. "01"
  title: string;    // e.g. "原理"
  subtitle: string; // e.g. "PRINCIPLE · 3 STEPS"
  duration: number;
}

export const ChapterCard: React.FC<ChapterCardProps> = ({
  num,
  title,
  subtitle,
  duration,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const badgeSpring = spring({ frame: frame - 3, fps, config: { damping: 14, stiffness: 120 } });
  const titleSpring = spring({ frame: frame - 7, fps, config: { damping: 15, stiffness: 110 } });
  const subSpring = spring({ frame: frame - 14, fps, config: { damping: 16, stiffness: 100 } });

  const exitOp = interpolate(frame, [duration - 10, duration], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitScale = interpolate(frame, [duration - 10, duration], [1, 1.06], {
    easing: Easing.in(Easing.cubic),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const lineW = interpolate(frame, [10, 28], [0, 340], {
    easing: Easing.bezier(0.22, 1, 0.36, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <StageCanvas
      mode="light"
      warmAccent="rgba(255, 138, 101, 0.24)"
      coolAccent="rgba(165, 180, 252, 0.22)"
    >
      <LightLeakWipe duration={14} tint="rgba(255, 155, 105, 0.72)" />

      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          opacity: exitOp,
          transform: `scale(${exitScale})`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
          {/* Coral Circular Chapter Badge (Mao 21.0s signature) */}
          <div
            style={{
              width: 82,
              height: 82,
              borderRadius: "50%",
              background: "linear-gradient(135deg, #FF7A59, #FF5533)",
              boxShadow: "0 16px 36px rgba(255, 95, 58, 0.34)",
              display: "grid",
              placeItems: "center",
              color: "#FFFFFF",
              fontFamily: FONT_MONO,
              fontSize: 30,
              fontWeight: 800,
              transform: `scale(${badgeSpring}) rotate(${interpolate(badgeSpring, [0, 1], [-18, 0])}deg)`,
              opacity: badgeSpring,
            }}
          >
            {num}
          </div>

          <div
            style={{
              fontSize: 132,
              fontWeight: 800,
              letterSpacing: "-0.04em",
              color: PALETTE.ink,
              lineHeight: 1,
              opacity: titleSpring,
              transform: `translateY(${interpolate(titleSpring, [0, 1], [32, 0])}px)`,
            }}
          >
            {title}
          </div>
        </div>

        {/* Clean tracked hairline + English mono subtitle */}
        <div
          style={{
            marginTop: 28,
            width: lineW,
            height: 2,
            background: "linear-gradient(90deg, transparent, rgba(20,24,33,0.22), transparent)",
          }}
        />
        <div
          style={{
            marginTop: 20,
            fontFamily: FONT_MONO,
            fontSize: 19,
            fontWeight: 600,
            letterSpacing: "0.32em",
            color: PALETTE.inkMuted,
            opacity: subSpring,
            transform: `translateY(${interpolate(subSpring, [0, 1], [12, 0])}px)`,
          }}
        >
          {subtitle}
        </div>
      </div>
    </StageCanvas>
  );
};
