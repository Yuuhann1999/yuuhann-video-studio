import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export const PALETTE = {
  paper: "#F6F4F0",
  paperElevated: "#FFFFFF",
  paperSubtle: "#EDEAE3",
  ink: "#141821",
  inkMuted: "#5F6879",
  obsidian: "#090C14",
  obsidianCard: "#111623",
  obsidianBorder: "rgba(255,255,255,0.12)",
  lightBorder: "rgba(20,24,33,0.09)",
  blue: "#2563EB",
  indigo: "#4F46E5",
  coral: "#FF6B4A",
  amber: "#F59E0B",
  gold: "#FFD166",
  green: "#059669",
  emerald: "#10B981",
};

export const FONT_SANS =
  '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Helvetica Neue", sans-serif';
export const FONT_MONO =
  '"SF Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace';

export const StageCanvas: React.FC<{
  mode?: "light" | "dark";
  warmAccent?: string;
  coolAccent?: string;
  children: React.ReactNode;
}> = ({
  mode = "light",
  warmAccent,
  coolAccent,
  children,
}) => {
  const frame = useCurrentFrame();
  const driftX = Math.sin(frame * 0.015) * 40;
  const driftY = Math.cos(frame * 0.012) * 28;

  const isLight = mode === "light";
  const bg = isLight ? PALETTE.paper : PALETTE.obsidian;
  const glowA =
    warmAccent ?? (isLight ? "rgba(255, 190, 155, 0.34)" : "rgba(59, 130, 246, 0.20)");
  const glowB =
    coolAccent ?? (isLight ? "rgba(165, 180, 252, 0.30)" : "rgba(139, 92, 246, 0.16)");

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bg,
        fontFamily: FONT_SANS,
        color: isLight ? PALETTE.ink : "#F8FAFC",
        overflow: "hidden",
      }}
    >
      {/* Subtle Architectural Micro-Dot Matrix */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: isLight
            ? "radial-gradient(rgba(20,24,33,0.065) 1.2px, transparent 1.2px)"
            : "radial-gradient(rgba(255,255,255,0.065) 1.2px, transparent 1.2px)",
          backgroundSize: "30px 30px",
          maskImage:
            "radial-gradient(ellipse 86% 80% at 50% 50%, black 35%, transparent 100%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 86% 80% at 50% 50%, black 35%, transparent 100%)",
        }}
      />

      {/* Organic Moving Ambient Lights */}
      <div
        style={{
          position: "absolute",
          width: 1120,
          height: 760,
          left: -180 + driftX,
          top: -220 + driftY,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${glowA} 0%, transparent 68%)`,
          filter: "blur(45px)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          width: 980,
          height: 720,
          right: -160 - driftX * 0.8,
          bottom: -240 - driftY * 0.7,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${glowB} 0%, transparent 68%)`,
          filter: "blur(50px)",
          pointerEvents: "none",
        }}
      />

      {children}
    </AbsoluteFill>
  );
};

export const EditorialKicker: React.FC<{
  badge: string;
  label: string;
  mode?: "light" | "dark";
}> = ({ badge, label, mode = "light" }) => {
  const frame = useCurrentFrame();
  const enter = interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(frame, [0, 12], [10, 0], { extrapolateRight: "clamp" });
  const isLight = mode === "light";

  return (
    <div
      style={{
        position: "absolute",
        top: 40,
        left: 58,
        zIndex: 40,
        display: "flex",
        alignItems: "center",
        gap: 12,
        opacity: enter,
        transform: `translateY(${y}px)`,
      }}
    >
      <span
        style={{
          fontFamily: FONT_MONO,
          fontSize: 14,
          fontWeight: 700,
          letterSpacing: "0.08em",
          padding: "5px 12px",
          borderRadius: 99,
          background: isLight ? "rgba(37,99,235,0.10)" : "rgba(59,130,246,0.18)",
          border: `1px solid ${isLight ? "rgba(37,99,235,0.24)" : "rgba(96,165,250,0.4)"}`,
          color: isLight ? "#1D4ED8" : "#93C5FD",
        }}
      >
        {badge}
      </span>
      <span
        style={{
          fontSize: 17,
          fontWeight: 600,
          color: isLight ? "rgba(20,24,33,0.72)" : "rgba(248,250,252,0.78)",
        }}
      >
        {label}
      </span>
    </div>
  );
};
