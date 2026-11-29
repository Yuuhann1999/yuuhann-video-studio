import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { SUBTITLES } from "../timeline";
import { FONT_SANS, PALETTE } from "./StageCanvas";

function renderHighlights(text: string, highlights: string[]): React.ReactNode {
  if (!highlights || highlights.length === 0) return text;
  const valid = highlights.filter(Boolean);
  if (valid.length === 0) return text;

  const escaped = valid.map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const regex = new RegExp(`(${escaped.join("|")})`, "g");
  const pieces = text.split(regex);

  return pieces.map((part, idx) =>
    valid.includes(part) ? (
      <span key={idx} style={{ color: PALETTE.gold, fontWeight: 800 }}>
        {part}
      </span>
    ) : (
      <React.Fragment key={idx}>{part}</React.Fragment>
    )
  );
}

/**
 * Editorial subtitle bar reading directly from frame-locked edlTimeline.json.
 * Positioned safely below WebcamPip (left: 38, bottom: 122) and SpatialVideoFrame (bottom ~ 930).
 */
export const EditorialSubtitle: React.FC = () => {
  const frame = useCurrentFrame();

  const active = SUBTITLES.find(
    (s) => frame >= s.startFrame && frame <= s.endFrame
  );
  if (!active) return null;

  const dur = Math.max(8, active.endFrame - active.startFrame);
  const rel = (frame - active.startFrame) / dur;

  const op = interpolate(rel, [0, 0.08, 0.92, 1], [0, 1, 1, 0.9], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const y = interpolate(rel, [0, 0.12], [6, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        bottom: 30,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 95,
      }}
    >
      <div
        style={{
          padding: "10px 28px",
          borderRadius: 15,
          background: "rgba(12, 16, 24, 0.86)",
          backdropFilter: "blur(14px)",
          border: "1px solid rgba(255,255,255,0.14)",
          boxShadow: "0 14px 36px rgba(0,0,0,0.34)",
          fontFamily: FONT_SANS,
          fontSize: 38,
          lineHeight: 1.3,
          fontWeight: 700,
          letterSpacing: "0.015em",
          color: "#FFFFFF",
          opacity: op,
          transform: `translateY(${y}px)`,
          maxWidth: 1600,
          textAlign: "center",
        }}
      >
        {renderHighlights(active.text, active.highlights)}
      </div>
    </div>
  );
};
