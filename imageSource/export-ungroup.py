#!/usr/bin/env python3
"""Export the editable ungroup SVGs; requires Inkscape on PATH."""
from pathlib import Path
import subprocess


def main():
    sources = Path(__file__).resolve().parent / "ungroup"
    root = sources.parent.parent
    for source in sorted(sources.rglob("*.svg")):
        target = root / source.relative_to(sources).with_suffix(".png")
        subprocess.run(
            ["inkscape", str(source), "--export-type=png", "--export-filename=" + str(target)],
            check=True,
        )


if __name__ == "__main__":
    main()
