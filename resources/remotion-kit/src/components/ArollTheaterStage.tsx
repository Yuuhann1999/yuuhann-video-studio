import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { EditorialKicker } from "./StageCanvas";
import { LightLeakWipe } from "./Transitions";

export interface ArollTheaterStageProps {
  src: string;
  duration: number;
  badge?: string;
  label?: string;
  fitMode?: "cover" | "contain-left";
  bgHex?: string;
  panFromX?: number;
  panToX?: number;
  scaleFrom?: number;
  scaleTo?: number;
  objectPosition?: string;
  rightOverlay?: React.ReactNode;
  floatingOverlay?: React.ReactNode;
  fadeOutFrames?: number;
  lightLeakTint?: string;
}

export const ArollTheaterStage: React.FC<ArollTheaterStageProps> = ({
  src,
  duration,
  badge,
  label,
  fitMode = "cover",
  bgHex = "#FAF8F4",
  panFromX = 0,
  panToX = -14,
  scaleFrom = 1.0,
  scaleTo = 1.04,
  objectPosition = "center center",
  rightOverlay,
  floatingOverlay,
  fadeOutFrames = 0,
  lightLeakTint,
}) => {
  const frame = useCurrentFrame();
  const safeDur = Math.max(24, duration);

  const scale = interpolate(frame, [0, safeDur], [scaleFrom, scaleTo], {
    easing: Easing.bezier(0.22, 1, 0.36, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const tx = interpolate(frame, [0, safeDur], [panFromX, panToX], {
    easing: Easing.bezier(0.22, 1, 0.36, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const enterOp = interpolate(frame, [0, 8], [0.86, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const exitOp =
    fadeOutFrames > 0
      ? interpolate(frame, [Math.max(10, safeDur - fadeOutFrames), safeDur], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const isContainLeft = fitMode === "contain-left";

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgHex,
        overflow: "hidden",
        opacity: enterOp * exitOp,
      }}
    >
      {isContainLeft ? (
        <div
          style={{
            position: "absolute",
            left: 26,
            top: badge && label ? 84 : 44,
            bottom: 110,
            width: 1420,
          }}
        >
          <Img
            src={staticFile(src)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              objectPosition: "left center",
              WebkitMaskImage: "linear-gradient(90deg, black 0%, black 70%, transparent 94%)",
              maskImage: "linear-gradient(90deg, black 0%, black 70%, transparent 94%)",
              transform: `translate3d(${tx}px, 0, 0) scale(${scale})`,
              transformOrigin: "18% 56%",
            }}
          />
        </div>
      ) : (
        <Img
          src={staticFile(src)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            objectPosition,
            transform: `translate3d(${tx}px, 0, 0) scale(${scale})`,
            transformOrigin: "50% 6%",
          }}
        />
      )}

      {/* Soft upper-left readability glow when kicker badge sits over full-bleed cover artwork */}
      {!isContainLeft && badge && label && (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            width: 860,
            height: 240,
            background:
              "radial-gradient(closest-side at 28% 26%, rgba(255,255,255,0.88) 0%, rgba(255,255,255,0.45) 52%, transparent 100%)",
            pointerEvents: "none",
            zIndex: 18,
          }}
        />
      )}

      {/* Right-side editorial wash only in cover mode when rightOverlay sits over detailed artwork */}
      {!isContainLeft && rightOverlay && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              "linear-gradient(90deg, rgba(250,248,244,0) 34%, rgba(250,248,244,0.68) 50%, rgba(250,248,244,0.88) 100%)",
            pointerEvents: "none",
            zIndex: 12,
          }}
        />
      )}

      {/* Subtle bottom cushion protecting editorial subtitles */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 150,
          background:
            "linear-gradient(180deg, rgba(250,248,244,0) 0%, rgba(250,248,244,0.72) 100%)",
          pointerEvents: "none",
          zIndex: 20,
        }}
      />

      {lightLeakTint && <LightLeakWipe duration={13} tint={lightLeakTint} />}

      {badge && label && <EditorialKicker badge={badge} label={label} mode="light" />}

      {rightOverlay && (
        <div
          style={{
            position: "absolute",
            left: "39%",
            right: 68,
            top: 96,
            bottom: 136,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            zIndex: 25,
          }}
        >
          {rightOverlay}
        </div>
      )}

      {floatingOverlay && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            zIndex: 35,
            pointerEvents: "none",
          }}
        >
          {floatingOverlay}
        </div>
      )}
    </AbsoluteFill>
  );
};
