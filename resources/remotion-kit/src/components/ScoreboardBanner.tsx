import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_MONO, FONT_SANS, PALETTE } from "./StageCanvas";

export interface ScoreboardItem {
  key: string;
  name: string;
  score: number | string;
  accent?: string;
  /** Optional relative path inside Remotion public/ */
  logo?: string;
}

export interface ScoreboardBannerProps {
  items: ScoreboardItem[];
  highlightKey?: string | null;
  title?: string;
  enterFrame?: number;
  width?: number;
}

export const ScoreboardBanner: React.FC<ScoreboardBannerProps> = ({
  items,
  highlightKey = null,
  title = "LIVE COMPARISON",
  enterFrame = 0,
  width = 1120,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({
    frame: Math.max(0, frame - enterFrame),
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  return (
    <div
      style={{
        width,
        padding: "14px 22px",
        borderRadius: 22,
        background: "rgba(255,255,255,0.92)",
        backdropFilter: "blur(16px)",
        border: "1px solid rgba(20,24,33,0.10)",
        boxShadow: "0 20px 52px rgba(17,24,39,0.12), 0 2px 6px rgba(17,24,39,0.04)",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        gap: 18,
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [-18, 0])}px)`,
      }}
    >
      <div
        style={{
          fontFamily: FONT_MONO,
          fontSize: 12,
          fontWeight: 800,
          letterSpacing: "0.1em",
          color: PALETTE.inkMuted,
          paddingRight: 14,
          borderRight: "1px solid rgba(20,24,33,0.1)",
          whiteSpace: "nowrap",
        }}
      >
        {title}
      </div>

      <div style={{ display: "flex", alignItems: "center", gap: 14, flex: 1, justifyContent: "space-between" }}>
        {items.map((item) => {
          const isWinner = highlightKey === item.key;
          const badgeSpring = isWinner
            ? spring({ frame: Math.max(0, frame - enterFrame - 6), fps, config: { damping: 10, stiffness: 150 } })
            : 1;
          const badgeScale = isWinner ? interpolate(badgeSpring, [0, 1], [1.35, 1]) : 1;
          const numericScore = typeof item.score === "number" ? item.score : 1;
          const accent = item.accent ?? PALETTE.blue;

          return (
            <div
              key={item.key}
              style={{
                flex: 1,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 12,
                padding: "9px 14px",
                borderRadius: 14,
                background: isWinner ? "rgba(16,185,129,0.12)" : "rgba(20,24,33,0.035)",
                border: isWinner ? "1.5px solid rgba(16,185,129,0.55)" : "1px solid rgba(20,24,33,0.06)",
                boxShadow: isWinner ? "0 8px 22px rgba(16,185,129,0.16)" : undefined,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0 }}>
                <div
                  style={{
                    width: 30,
                    height: 30,
                    borderRadius: 9,
                    background: "#FFFFFF",
                    border: "1px solid rgba(20,24,33,0.08)",
                    display: "grid",
                    placeItems: "center",
                    padding: 4,
                    flexShrink: 0,
                  }}
                >
                  {item.logo ? (
                    <Img
                      src={staticFile(item.logo)}
                      style={{ width: "100%", height: "100%", objectFit: "contain" }}
                    />
                  ) : (
                    <div
                      style={{
                        width: 12,
                        height: 12,
                        borderRadius: "50%",
                        background: accent,
                      }}
                    />
                  )}
                </div>
                <span
                  style={{
                    fontFamily: FONT_SANS,
                    fontSize: 15.5,
                    fontWeight: isWinner ? 800 : 700,
                    color: PALETTE.ink,
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                  }}
                >
                  {item.name}
                </span>
              </div>

              <div
                style={{
                  minWidth: 44,
                  height: 32,
                  padding: "0 10px",
                  borderRadius: 99,
                  background: isWinner
                    ? "linear-gradient(135deg, #10B981, #059669)"
                    : numericScore > 0
                    ? "rgba(37,99,235,0.12)"
                    : "rgba(20,24,33,0.07)",
                  color: isWinner ? "#FFFFFF" : numericScore > 0 ? "#1D4ED8" : PALETTE.inkMuted,
                  fontFamily: FONT_MONO,
                  fontSize: 16,
                  fontWeight: 800,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 4,
                  transform: `scale(${badgeScale})`,
                  flexShrink: 0,
                }}
              >
                <span>{item.score}</span>
                {isWinner && <span style={{ fontSize: 14 }}>🏆</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
