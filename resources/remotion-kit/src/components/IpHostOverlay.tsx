import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_SANS } from "./StageCanvas";

export interface IpHostOverlayProps {
  src: string;
  enterFrame?: number;
  exitFrame?: number;
  side?: "right" | "left";
  size?: number;
  bubble?: string;
  flipX?: boolean;
}

export const IpHostOverlay: React.FC<IpHostOverlayProps> = ({
  src,
  enterFrame = 14,
  exitFrame,
  side = "right",
  size = 260,
  bubble,
  flipX = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pop = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 13, stiffness: 115 },
  });

  const exitOp =
    exitFrame !== undefined
      ? interpolate(frame, [exitFrame - 10, exitFrame], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const opacity = pop * exitOp;
  if (opacity <= 0.01) return null;

  const bobY = Math.sin(frame * 0.11) * 4.5;
  const tilt = Math.sin(frame * 0.07) * 1.4;
  const slideY = interpolate(pop, [0, 1], [34, 0]) + (1 - exitOp) * 24;

  return (
    <div
      style={{
        position: "absolute",
        bottom: 122,
        ...(side === "left" ? { left: 40 } : { right: 40 }),
        zIndex: 62,
        display: "flex",
        flexDirection: "column",
        alignItems: side === "left" ? "flex-start" : "flex-end",
        pointerEvents: "none",
        opacity,
        transform: `translate3d(0, ${slideY + bobY}px, 0) scale(${interpolate(pop, [0, 1], [0.86, 1])})`,
      }}
    >
      {bubble && (
        <div
          style={{
            fontFamily: FONT_SANS,
            background: "rgba(255,255,255,0.96)",
            border: "1.5px solid rgba(37,99,235,0.28)",
            boxShadow: "0 14px 32px rgba(17,24,39,0.16)",
            borderRadius: 16,
            padding: "10px 18px",
            fontSize: 18,
            fontWeight: 700,
            color: "#141821",
            marginBottom: 8,
            whiteSpace: "nowrap",
          }}
        >
          {bubble}
        </div>
      )}

      <Img
        src={staticFile(src)}
        style={{
          width: size,
          height: "auto",
          filter: "drop-shadow(0 16px 28px rgba(17,24,39,0.22))",
          transform: `scaleX(${flipX ? -1 : 1}) rotate(${tilt}deg)`,
        }}
      />
    </div>
  );
};
