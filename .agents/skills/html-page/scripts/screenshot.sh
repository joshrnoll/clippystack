#!/usr/bin/env bash
# Screenshot a built page with headless Chrome at a given width and mode.
#
# Usage: screenshot.sh <page.html> <out.png> [--width N] [--height N] [--mode light|dark]
#
# Defaults: --width 900, --height 2400, --mode dark. Headless Chrome will not lay out a window narrower than
# 500px, so the page always loads in an iframe of exactly --width. Below 500 the screenshot keeps a blank strip
# on the right; the page itself is laid out at --width. Set CHROME to use a specific browser binary.
#
# The page's first line names its build target (<!-- html-page-target: X -->, written by build_page.py).
# local: shot as is. artifact: the fragment is wrapped in a minimal document first. inline: a copy gets a
# stub host theme for --mode, and the frame around it paints a blue host background, so a page background
# that leaks shows up as a vellum band. A page without the marker is shot as local.
set -euo pipefail

usage() { sed -n '4p' "$0" | sed 's/^# //' >&2; exit 2; }

[[ $# -ge 2 ]] || usage
page=$1 out=$2
shift 2
width=900 height=2400 mode=dark
while [[ $# -gt 0 ]]; do
  case $1 in
    --width) width=$2; shift 2 ;;
    --height) height=$2; shift 2 ;;
    --mode) mode=$2; shift 2 ;;
    *) usage ;;
  esac
done
[[ $mode == light || $mode == dark ]] || usage
[[ -f $page ]] || { echo "no such page: $page" >&2; exit 1; }

chrome=${CHROME:-}
if [[ -z $chrome ]]; then
  for candidate in \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "/Applications/Chromium.app/Contents/MacOS/Chromium" \
    "$(command -v google-chrome || true)" \
    "$(command -v chromium || true)" \
    "$(command -v chromium-browser || true)"; do
    if [[ -n $candidate && -x $candidate ]]; then chrome=$candidate; break; fi
  done
fi
[[ -n $chrome ]] || { echo "no Chrome or Chromium found; set CHROME" >&2; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# A stand-in for a host's theme variables, in a blue palette unlike the template's vellum.
host_theme() {
  if [[ $mode == dark ]]; then
    cat <<'CSS'
<style>
  :root {
    color-scheme: dark;
    --background: #0e2240; --foreground: #e3ebf7;
    --muted: #17305a; --muted-foreground: #93a8c8;
    --card: #12294d; --card-foreground: #e3ebf7;
    --popover: #12294d; --popover-foreground: #e3ebf7;
    --secondary: #1b3766; --secondary-foreground: #d4e0f2;
    --border: #2a4677; --ring: #5b8fd9;
    --primary: #6aa6ff; --primary-foreground: #0b1a33;
    --accent: #1f3d70; --accent-foreground: #e3ebf7;
    --destructive: #ff6b6b; --warning: #f2c14e; --success: #4fd18b; --info: #4cc3ff;
    --code-background: #0a1830;
    --chart-1: #6aa6ff; --chart-2: #4fd1c5; --chart-3: #b794f6;
    --chart-4: #f6ad55; --chart-5: #f2c14e; --chart-6: #f687b3;
    --radius: 8px;
    --font-sans: system-ui, -apple-system, "Segoe UI", sans-serif;
    --font-mono: ui-monospace, Menlo, monospace;
  }
</style>
CSS
  else
    cat <<'CSS'
<style>
  :root {
    color-scheme: light;
    --background: #dfeafb; --foreground: #10213d;
    --muted: #c9daf3; --muted-foreground: #4a5f80;
    --card: #eef4fd; --card-foreground: #10213d;
    --popover: #eef4fd; --popover-foreground: #10213d;
    --secondary: #cddcf2; --secondary-foreground: #1b2f52;
    --border: #a9bfdf; --ring: #2f6fd0;
    --primary: #1f5fc4; --primary-foreground: #ffffff;
    --accent: #d3e2f7; --accent-foreground: #10213d;
    --destructive: #c62828; --warning: #a86b00; --success: #1d7a46; --info: #0b6fa8;
    --code-background: #d3e2f7;
    --chart-1: #1f5fc4; --chart-2: #0f8a7e; --chart-3: #7a4fc4;
    --chart-4: #c26a12; --chart-5: #8a7400; --chart-6: #c2407e;
    --radius: 8px;
    --font-sans: system-ui, -apple-system, "Segoe UI", sans-serif;
    --font-mono: ui-monospace, Menlo, monospace;
  }
</style>
CSS
  fi
}

target=$(head -n 1 "$page" | sed -n 's/^<!-- html-page-target: \([a-z]*\) -->$/\1/p')
frame_style="background:#888"
case ${target:-local} in
  local) shot=$page ;;
  artifact)
    shot=$tmp/page.html
    {
      printf '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
      printf '<meta name="viewport" content="width=device-width, initial-scale=1">\n</head>\n<body>\n'
      cat "$page"
      printf '\n</body>\n</html>\n'
    } >"$shot"
    ;;
  inline)
    grep -q '^<head>$' "$page" || { echo "inline page has no <head> line: $page" >&2; exit 1; }
    host_theme >"$tmp/host.html"
    shot=$tmp/page.html
    sed "/^<head>\$/r $tmp/host.html" "$page" >"$shot"
    # The frame is the host. A matching color-scheme keeps Chrome from painting an opaque iframe backdrop.
    if [[ $mode == dark ]]; then frame_style="background:#0e2240;color-scheme:dark"
    else frame_style="background:#dfeafb;color-scheme:light"; fi
    ;;
  *) echo "unknown html-page target '$target' in $page" >&2; exit 1 ;;
esac

page_url="file://$(cd "$(dirname "$shot")" && pwd)/$(basename "$shot")?mode=$mode"
cat >"$tmp/frame.html" <<EOF
<!doctype html>
<html><body style="margin:0;$frame_style">
<iframe src="$page_url" width="$width" height="$height" style="border:0;display:block"></iframe>
</body></html>
EOF

window=$(( width > 500 ? width : 500 ))
"$chrome" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
  --virtual-time-budget=3000 --window-size="$window,$height" \
  --screenshot="$(cd "$(dirname "$out")" && pwd)/$(basename "$out")" "file://$tmp/frame.html" >/dev/null 2>&1
echo "$out"
