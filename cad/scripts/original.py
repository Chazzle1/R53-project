"""Read single parts out of the original CAD export.

    python original.py head        writes head.step
    python original.py             lists every part

The first run unpacks the export into .cache, which takes about half a minute.
"""
import sys, zipfile
from pathlib import Path
from build123d import Compound, export_brep, export_step, import_brep, import_step

HERE = Path(__file__).parent
ZIP = HERE.parent / "R53_W11_engine_and_G285_gearbox.zip"
CACHE = HERE / ".cache"


def unpack():
    CACHE.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        step = z.extract(z.namelist()[0], CACHE)
    count = {}
    for part in import_step(step).children:
        n = count[part.label] = count.get(part.label, 0) + 1
        solids = part.solids()
        export_brep(solids[0] if len(solids) == 1 else Compound(solids),
                    CACHE / (part.label + (f"__{n}" if n > 1 else "") + ".brep"))
    Path(step).unlink()
    (CACHE / "done").touch()


def original(name):
    """One part, in engine position. Repeats are name__2, name__3 and so on."""
    if not (CACHE / "done").exists():
        unpack()
    return import_brep(CACHE / f"{name}.brep")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        if not (CACHE / "done").exists():
            unpack()
        print("\n".join(sorted(p.stem for p in CACHE.glob("*.brep"))))
    for name in sys.argv[1:]:
        export_step(original(name), f"{name}.step")
        print(f"wrote {name}.step")
