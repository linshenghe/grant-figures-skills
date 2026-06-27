#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: export_drawio.sh INPUT.drawio [OUTPUT_DIR] [--force]

Exports editable draw.io source to SVG and PNG using the draw.io desktop CLI.
By default, refuses to overwrite existing exports. Pass --force to replace them.
USAGE
}

if [[ $# -lt 1 || $# -gt 3 ]]; then
  usage
  exit 2
fi

input="$1"
out_dir="${2:-$(dirname "$input")}"
force="false"

if [[ "${2:-}" == "--force" ]]; then
  out_dir="$(dirname "$input")"
  force="true"
elif [[ "${3:-}" == "--force" ]]; then
  force="true"
fi

drawio_bin="${DRAWIO_BIN:-/Applications/draw.io.app/Contents/MacOS/draw.io}"

if [[ ! -f "$input" ]]; then
  echo "Input not found: $input" >&2
  exit 1
fi

if [[ ! -x "$drawio_bin" ]]; then
  echo "draw.io CLI not found or not executable: $drawio_bin" >&2
  exit 1
fi

mkdir -p "$out_dir"
stem="$(basename "$input" .drawio)"
svg="$out_dir/$stem.svg"
png="$out_dir/$stem.png"

if [[ "$force" != "true" ]]; then
  for target in "$svg" "$png"; do
    if [[ -e "$target" ]]; then
      echo "Refusing to overwrite existing file: $target" >&2
      echo "Use --force or choose a new versioned draw.io filename." >&2
      exit 1
    fi
  done
fi

"$drawio_bin" -x -f svg -o "$svg" "$input"
"$drawio_bin" -x -f png -s 2 -o "$png" "$input"

for target in "$svg" "$png"; do
  if [[ ! -s "$target" ]]; then
    echo "Export failed or produced empty file: $target" >&2
    exit 1
  fi
done

echo "Exported: $svg"
echo "Exported: $png"
