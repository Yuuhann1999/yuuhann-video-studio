# Optional Branded Outro Slot

This directory intentionally does **not** include any personal or channel-specific outro clip.

If you want to append your own 3–4 second channel outro (with its own built-in chime/audio) after your video's main content:

1. Place your personal clip here as `outro.mp4` (or keep it gitignored / outside the repo when sharing workflows).
2. In your Remotion composition, fade out main BGM to `0` at least ~1 second or several frames before `MAIN_END_FRAME`, stop main subtitles at `MAIN_END_FRAME`, and mount `<OffthreadVideo src={staticFile("outro/outro.mp4")} />` without `muted` at `from={MAIN_END_FRAME}`.
3. Run `scripts/verify-render.sh "<rendered.mp4>" <MAIN_END_SEC>` to verify the outro's audio track is preserved cleanly.
