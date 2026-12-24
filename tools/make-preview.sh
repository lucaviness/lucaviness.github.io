#!/bin/bash
# Remakes files/preview.png, the picture people see when lucaviness.com is texted or posted.
# Needs a Mac with Google Chrome. Run from anywhere: bash tools/make-preview.sh
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# Same page, drawn 1084px wide, with the plate's box centered and the side labels in the margin.
python3 - "$root" "$tmp/card.html" <<'P'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
page = (root / "index.html").read_text()
page = page.replace("<head>", f'<head><base href="{root.as_uri()}/">', 1)
page = page.replace("</head>", """<style>
body { display: block !important; min-height: 0 !important; margin: 0 !important; }
.plate { width: 1084px !important; margin: 28px 0 0 0 !important; position: absolute; left: 0; top: 0; }
.ask { display: none; }
</style><script>addEventListener("load", () => {
  const box = document.querySelector(".frame").getBoundingClientRect();
  document.querySelector(".plate").style.left = (innerWidth - box.width) / 2 - box.left + "px";
});</script></head>""", 1)
pathlib.Path(sys.argv[2]).write_text(page)
P

"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --user-data-dir="$tmp/chrome" --hide-scrollbars --window-size=1200,630 \
  --force-device-scale-factor=2 --screenshot="$tmp/card.png" "file://$tmp/card.html" 2>/dev/null
sips -z 630 1200 "$tmp/card.png" --out "$root/files/preview.png" >/dev/null
echo "Wrote files/preview.png"
