"""Builds STYX Monolith into fonts/.

desktop/  TTF and OTF
web/      WOFF2 and CSS

    pip install -r requirements.txt
    python scripts/build.py
"""

import shutil
import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fonts"
FAMILY, FILE = "STYX Monolith", "STYXMonolith-Regular"
CSS = f"""@font-face {{
  font-family: "{FAMILY}";
  font-display: swap;
  src: url("{FILE}.woff2") format("woff2");
}}
"""


def finish(path):
    """Smart dropout control and gasp for a font without hints (as gftools fix-nonhinting)."""
    font = TTFont(path)
    prep = newTable("prep")
    prep.program = ttProgram.Program()
    prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
    font["prep"] = prep
    gasp = newTable("gasp")
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 0x000F}
    font["gasp"] = gasp
    font.save(path)
    font.flavor = "woff2"
    font.save(OUT / "web" / f"{FILE}.woff2")


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for d in ("desktop", "web"):
        (OUT / d).mkdir(parents=True)
    run = subprocess.run([sys.executable, "-m", "fontmake", "-u", f"sources/{FILE}.ufo", "-o", "ttf", "otf", "--output-dir", str(OUT / "desktop"),
                          "--overlaps-backend", "pathops"], capture_output=True, text=True, cwd=ROOT)
    if run.returncode:
        sys.exit(run.stderr[-3000:])
    finish(OUT / "desktop" / f"{FILE}.ttf")
    (OUT / "web" / "STYXMonolith.css").write_text(CSS, encoding="utf-8", newline="\n")
    for f in sorted(OUT.rglob("*.*")):
        print(f"{f.relative_to(ROOT).as_posix():50} {f.stat().st_size / 1000:6.1f} kB")


if __name__ == "__main__":
    main()
