"""Proof for a dispute on tests/test_screens_phone_check.py::test_real_v2118_accepted_when (builder8, 2026-12-10).

The test asks for no fault on /dashboard/ at 375x812 on UI2 V2.118. The ask defines TEXT_TOO_SMALL as visible text drawn
under 9 px, the SVG font size times its scale on screen. V2.118's Dashboard draws the market sky (static/dashfloor.js) as one
SVG with viewBox width 1200 at width:100% of its box, so on a 375 px screen its scale is at most 375/1200 and its 9 to 11 px
labels are drawn at most 2.8 to 3.4 px. A tool true to the ask must list them, so the test asks what no correct code can give.
This script reads the edition's own source and prints the bound; it reads no page and starts no browser.
"""

import re
import sys
from pathlib import Path

SKY_JS = Path("${HOME_DIR}/volat_release/UI/UI2/UI2_V2_118/static/dashfloor.js")
PHONE_WIDTH_PX = 375
LIMIT_PX = 9.0


def main() -> int:
    """Print each sky label class with its largest possible drawn size at 375 px; exit 0 when every one is under 9 px."""
    src = SKY_JS.read_text(encoding="utf-8")
    width = int(re.search(r"\bW = (\d+), H = \d+", src).group(1))
    fit = re.search(r"cssText = '([^']*)'", src).group(1)
    print(f"{SKY_JS}: viewBox width {width}; svg style: {fit}")
    scale = PHONE_WIDTH_PX / width
    fonts = re.findall(r"\.(ds-[a-z]+)\{font:\d+ ([\d.]+)px", src)
    under = 0
    for cls, px in fonts:
        drawn = float(px) * scale
        under += drawn < LIMIT_PX
        print(f".{cls}: font {px} px x scale at most {scale:.4f} = at most {drawn:.2f} px on a {PHONE_WIDTH_PX} px screen")
    print(f"{under} of {len(fonts)} label classes are drawn under {LIMIT_PX} px at {PHONE_WIDTH_PX}x812: TEXT_TOO_SMALL by the "
          "ask's own definition, so 'none on Dashboard at 375x812' cannot hold for a correct tool")
    return 0 if fonts and under == len(fonts) else 1


if __name__ == "__main__":
    sys.exit(main())
