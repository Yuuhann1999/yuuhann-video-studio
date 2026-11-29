import React from "react";
import { Img, OffthreadVideo, staticFile } from "remotion";
import { FONT_MONO, PALETTE } from "./StageCanvas";

interface SpatialVideoFrameProps {
  /** Path under public/ (e.g. "assets/broll/deepseek-ppt.mp4" or "assets/broll/ink-studio-ref.png") */
  src: string;
  isImage?: boolean;
  startFrom?: number;
  playbackRate?: number;
  objectFit?: "cover" | "contain";
  objectPosition?: string;
  url?: string;
  badge?: React.ReactNode;
  mode?: "light" | "dark";
  width?: number;
  height?: number;
  /** Layout-level CSS zoom (>1) so Chromium rasterizes sharp text/UI instead of blurry transform upscale */
  zoom?: number;
  /** Normalized focal point inside content viewport (0..1) */
  focusX?: number;
  focusY?: number;
  /** 3D perspective rotation in degrees */
  rotateX?: number;
  rotateY?: number;
  rotateZ?: number;
  translateX?: number;
  translateY?: number;
  scale?: number;
  opacity?: number;
  /** Animated Depth-of-Field blur (px) on background media when foreground pills pop in */
  blurPx?: number;
  /** Optional custom media slot (e.g. multiple sub-Sequences inside one continuous window chrome) */
  renderMedia?: React.ReactNode;
  children?: React.ReactNode;
}

export const SpatialVideoFrame: React.FC<SpatialVideoFrameProps> = ({
  src,
  isImage = false,
  startFrom = 0,
  playbackRate = 1,
  objectFit = "cover",
  objectPosition = "center center",
  url = "localhost:4321",
  badge,
  mode = "light",
  width = 1440,
  height = 840,
  zoom = 1,
  focusX = 0.5,
  focusY = 0.5,
  rotateX = 0,
  rotateY = 0,
  rotateZ = 0,
  translateX = 0,
  translateY = 0,
  scale = 1,
  opacity = 1,
  blurPx = 0,
  renderMedia,
  children,
}) => {
  const isLight = mode === "light";
  const chromeH = 44;
  const contentH = height - chromeH;

  const rawTx = width / (2 * zoom) - focusX * width;
  const rawTy = contentH / (2 * zoom) - focusY * contentH;
  const minTx = width / zoom - width;
  const minTy = contentH / zoom - contentH;
  const tx = zoom <= 1.001 ? 0 : Math.max(minTx, Math.min(0, rawTx));
  const ty = zoom <= 1.001 ? 0 : Math.max(minTy, Math.min(0, rawTy));

  return (
    <div
      style={{
        width,
        height,
        borderRadius: 20,
        background: isLight ? "#FFFFFF" : "#0E131E",
        border: `1px solid ${isLight ? "rgba(20,24,33,0.12)" : "rgba(255,255,255,0.16)"}`,
        boxShadow: isLight
          ? "0 34px 86px rgba(17,24,39,0.16), 0 8px 24px rgba(17,24,39,0.06)"
          : "0 42px 104px rgba(0,0,0,0.68), 0 0 0 1px rgba(255,255,255,0.05) inset",
        overflow: "hidden",
        opacity,
        transform: `perspective(1500px) translate3d(${translateX}px, ${translateY}px, 0) scale(${scale}) rotateX(${rotateX}deg) rotateY(${rotateY}deg) rotateZ(${rotateZ}deg)`,
        display: "flex",
        flexDirection: "column",
        position: "relative",
        flexShrink: 0,
      }}
    >
      {/* Clean macOS Window Titlebar */}
      <div
        style={{
          height: chromeH,
          flexShrink: 0,
          background: isLight
            ? "linear-gradient(180deg, #F9F8F6 0%, #F1EFEA 100%)"
            : "linear-gradient(180deg, #171D2C 0%, #101521 100%)",
          borderBottom: `1px solid ${isLight ? "rgba(20,24,33,0.08)" : "rgba(255,255,255,0.09)"}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 18px",
          position: "relative",
          zIndex: 10,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <div style={{ width: 12, height: 12, borderRadius: 99, background: "#FF5F57" }} />
          <div style={{ width: 12, height: 12, borderRadius: 99, background: "#FEBC2E" }} />
          <div style={{ width: 12, height: 12, borderRadius: 99, background: "#28C840" }} />
        </div>

        <div
          style={{
            position: "absolute",
            left: "50%",
            transform: "translateX(-50%)",
            display: "flex",
            alignItems: "center",
            gap: 8,
            padding: "4px 16px",
            borderRadius: 8,
            background: isLight ? "rgba(20,24,33,0.05)" : "rgba(255,255,255,0.06)",
            fontFamily: FONT_MONO,
            fontSize: 12.5,
            color: isLight ? PALETTE.inkMuted : "rgba(248,250,252,0.75)",
          }}
        >
          <span style={{ color: PALETTE.emerald, fontSize: 10 }}>●</span>
          <span>{url}</span>
        </div>

        <div>{badge}</div>
      </div>

      {/* Zoomable Sharp Viewport */}
      <div
        style={{
          position: "relative",
          width,
          height: contentH,
          overflow: "hidden",
          background: isLight ? "#F6F4F0" : "#090D16",
        }}
      >
        <div
          style={{
            width,
            height: contentH,
            transform: `scale(${zoom}) translate3d(${tx}px, ${ty}px, 0)`,
            transformOrigin: "0 0",
            filter: blurPx > 0.05 ? `blur(${blurPx}px)` : undefined,
            position: "relative",
          }}
        >
          {renderMedia ? (
            renderMedia
          ) : isImage ? (
            <Img
              src={staticFile(src)}
              style={{
                width: "100%",
                height: "100%",
                objectFit,
                objectPosition,
                display: "block",
              }}
            />
          ) : (
            <OffthreadVideo
              src={staticFile(src)}
              muted
              startFrom={startFrom}
              playbackRate={playbackRate}
              style={{
                width: "100%",
                height: "100%",
                objectFit,
                objectPosition,
                display: "block",
              }}
            />
          )}
          {children}
        </div>
      </div>
    </div>
  );
};
