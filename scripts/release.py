"""Packs fonts/ and license into one zip in release/

    python scripts/release.py
"""

import shutil
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FILE = "STYXMonolith"
FONTS, OUT = ROOT / "fonts", ROOT / "release"


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    top = f"{FILE}-{TTFont(FONTS / 'desktop' / f'{FILE}-Regular.ttf')['head'].fontRevision:.3f}"
    path = OUT / f"{top}.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(ROOT / "OFL.txt", f"{top}/OFL.txt")
        for f in sorted(FONTS.rglob("*.*")):
            z.write(f, f"{top}/{f.relative_to(FONTS).as_posix()}")
    print(path.name, f"{path.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
