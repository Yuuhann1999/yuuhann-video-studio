import React from "react";
import { interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_MONO } from "./StageCanvas";

export interface WebcamPipProps {
  src: string;
  startFrom?: number;
  label?: string;
  enterFrame?: number;
  accentColor?: string;
  size?: number;
}

/**
 * Isolated talking-head webcam PIP pinned strictly to the LEFT Douyin safe zone
 * (left: 38, bottom: 122, size: 236 -> x=38..274, y=722..958).
 * Never overlaps the stage SpatialVideoFrame (left >= 304) or bottom subtitles (y >= 972).
 */
export const WebcamPip: React.FC<WebcamPipProps> = ({
  src,
  startFrom = 0,
  label = "YUUHANN · 实测原声",
  enterFrame = 0,
  accentColor = "#2563EB",
  size = 236,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({
    frame: Math.max(0, frame - enterFrame),
    fps,
    config: { damping: 14, stiffness: 125 },
  });

  const opacity = frame < enterFrame ? 0 : Math.min(1, pop * 1.15);
  const scale = interpolate(pop, [0, 1], [0.88, 1]);
  const slideY = interpolate(pop, [0, 1], [22, 0]);

  return (
    <div
      style={{
        position: "absolute",
        left: 38,
        bottom: 122,
        width: size,
        height: size,
        zIndex: 65,
        opacity,
        transform: `translate3d(0, ${slideY}px, 0) scale(${scale})`,
        transformOrigin: "center bottom",
        pointerEvents: "none",
      }}
    >
      {/* Crisp studio frame + subtle accent halo */}
      <div
        style={{
          width: "100%",
          height: "100%",
          borderRadius: 34,
          overflow: "hidden",
          border: "3px solid rgba(255,255,255,0.94)",
          boxShadow: `0 20px 44px rgba(17,24,39,0.28), 0 0 0 1px rgba(20,24,33,0.08), 0 0 26px ${accentColor}33`,
          backgroundColor: "#0F172A",
          position: "relative",
        }}
      >
        <OffthreadVideo
          src={staticFile(src)}
          muted
          startFrom={startFrom}
          playbackRate={1}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: "scale(1.13)",
            transformOrigin: "center center",
            display: "block",
          }}
        />

        {/* Subtle bottom vignette inside PIP for label readability */}
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 0,
            height: 54,
            background: "linear-gradient(180deg, transparent 0%, rgba(9,12,20,0.72) 100%)",
            pointerEvents: "none",
          }}
        />

        {label && (
          <div
            style={{
              position: "absolute",
              left: 12,
              right: 12,
              bottom: 10,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 6,
              padding: "4px 10px",
              borderRadius: 99,
              background: "rgba(9,12,20,0.78)",
              border: `1px solid ${accentColor}66`,
              backdropFilter: "blur(8px)",
              fontFamily: FONT_MONO,
              fontSize: 11,
              fontWeight: 700,
              letterSpacing: "0.04em",
              color: "#F8FAFC",
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            <span
              style={{
                width: 7,
                height: 7,
                borderRadius: "50%",
                backgroundColor: accentColor,
                boxShadow: `0 0 8px ${accentColor}`,
                flexShrink: 0,
              }}
            />
            <span>{label}</span>
          </div>
        )}
      </div>
    </div>
  );
};
