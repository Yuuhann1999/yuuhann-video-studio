import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface ScanBracketsProps {
  left: number;
  top: number;
  width: number;
  height: number;
  color?: string;
  label?: string;
  enterFrame?: number;
}

/**
 * Mao-style animated emerald/blue corner tracking brackets that spring-snap onto active cards/UI elements.
 */
export const ScanBrackets: React.FC<ScanBracketsProps> = ({
  left,
  top,
  width,
  height,
  color = "#10B981",
  label,
  enterFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const s = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 130 },
  });
  if (s <= 0.02) return null;

  const pad = interpolate(s, [0, 1], [28, 0]);
  const arm = 24;
  const stroke = 3.5;

  return (
    <div
      style={{
        position: "absolute",
        left: left - pad,
        top: top - pad,
        width: width + pad * 2,
        height: height + pad * 2,
        pointerEvents: "none",
        zIndex: 55,
        opacity: s,
      }}
    >
      {/* 4 Crisp Corner Brackets */}
      {[
        { l: 0, t: 0, bt: stroke, bl: stroke, r: "10px 0 0 0" },
        { right: 0, t: 0, bt: stroke, br: stroke, r: "0 10px 0 0" },
        { l: 0, bottom: 0, bb: stroke, bl: stroke, r: "0 0 0 10px" },
        { right: 0, bottom: 0, bb: stroke, br: stroke, r: "0 0 10px 0" },
      ].map((c, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: c.l,
            right: c.right,
            top: c.t,
            bottom: c.bottom,
            width: arm,
            height: arm,
            borderTop: c.bt ? `${c.bt}px solid ${color}` : undefined,
            borderBottom: c.bb ? `${c.bb}px solid ${color}` : undefined,
            borderLeft: c.bl ? `${c.bl}px solid ${color}` : undefined,
            borderRight: c.br ? `${c.br}px solid ${color}` : undefined,
            borderRadius: c.r,
            boxShadow: `0 0 14px ${color}66`,
          }}
        />
      ))}

      {label && (
        <div
          style={{
            position: "absolute",
            top: -36,
            left: 0,
            padding: "4px 12px",
            borderRadius: 99,
            background: color,
            color: "#FFFFFF",
            fontSize: 14,
            fontWeight: 700,
            boxShadow: `0 6px 18px ${color}55`,
            whiteSpace: "nowrap",
          }}
        >
          {label}
        </div>
      )}
    </div>
  );
};
