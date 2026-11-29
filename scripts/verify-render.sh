#!/usr/bin/env bash
# Post-render technical & visual QA for rendered Remotion MP4s.
# Usage:
#   ./verify-render.sh <video.mp4> [main_end_sec] [contact_sheet.jpg]
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <video.mp4> [main_end_sec] [contact_sheet.jpg]" >&2
  exit 2
fi

MP4="$1"
if [ ! -f "$MP4" ]; then
  echo "File not found: $MP4" >&2
  exit 1
fi

TOTAL_DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$MP4")
MAIN_END_SEC="${2:-$TOTAL_DUR}"
DEFAULT_SHEET="$(dirname "$MP4")/verify-contact-sheet.jpg"
SHEET="${3:-$DEFAULT_SHEET}"

BLACK_CUTOFF=$(awk "BEGIN { v = $MAIN_END_SEC - 0.8; if (v < 1) v = $TOTAL_DUR; printf \"%.3f\", v }")
SAMPLE_FPS=$(awk "BEGIN { printf \"%.6f\", 15.9 / $TOTAL_DUR }")

echo "=== 1. FFPROBE STREAMS & CONTAINER ==="
ffprobe -v error \
  -show_entries format=duration,size,bit_rate \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels \
  -of compact "$MP4"

echo ""
echo "=== 2. BLACKDETECT (0 .. ${BLACK_CUTOFF}s) ==="
if ! ffmpeg -v info -t "$BLACK_CUTOFF" -i "$MP4" -vf "blackdetect=d=0.1:pix_th=0.10" -an -f null - 2>&1 | grep -E "blackdetect|black_start"; then
  echo "ZERO_BLACK_GAPS"
fi

echo ""
echo "=== 3. EBUR128 LOUDNESS (0 .. ${MAIN_END_SEC}s) ==="
ffmpeg -v info -t "$MAIN_END_SEC" -i "$MP4" -af ebur128=peak=true -vn -f null - 2>&1 | tail -n 14

IS_SHORT=$(awk "BEGIN { print ($MAIN_END_SEC < ($TOTAL_DUR - 0.5)) ? 1 : 0 }")
if [ "$IS_SHORT" = "1" ]; then
  echo ""
  echo "=== 4. OUTRO AUDIO VOLUMEDETECT (${MAIN_END_SEC}s .. end) ==="
  ffmpeg -v info -ss "$MAIN_END_SEC" -i "$MP4" -af volumedetect -vn -f null - 2>&1 | grep -E "max_volume|mean_volume"
fi

echo ""
echo "=== 5. 16-FRAME CONTACT SHEET ==="
ffmpeg -y -i "$MP4" -vf "fps=${SAMPLE_FPS},scale=480:270,tile=4x4" -frames:v 1 "$SHEET" 2>/dev/null
ls -lh "$SHEET"
echo "QA COMPLETE — inspect $SHEET visually with read_file."
