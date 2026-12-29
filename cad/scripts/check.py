"""Build the part scripts and compare each with the original CAD export.

    python check.py              every part
    python check.py oil_cap cat  just these

A part passes when its volume is within 0.2% of the original and no sampled
point on either surface is more than 0.06 mm from the other.
"""
import importlib, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from build123d import Compound, Vector, Vertex
from original import HERE, original


def points(shape):
    out = {}
    for f in shape.faces():
        at = [Vector(*v) for v in f.vertices()]
        for u, v in ((.5, .5), (.21, .3), (.77, .68)):
            try:
                p = f.position_at(u, v)
                if f.is_inside(p, 1e-3):
                    at.append(p)
            except Exception:  # some surfaces have no point there
                pass
        for p in at:
            out[tuple(round(c, 2) for c in p)] = p
    pts = list(out.values())
    return pts[::max(1, len(pts) // 250)]


def compare(name):
    new, old = importlib.import_module("parts." + name).build(), original(name)
    a, b = (sum(s.volume for s in x.solids()) for x in (new, old))
    A, B = Compound(new.faces()), Compound(old.faces())
    gap = max([A.distance_to(Vertex(*p)) for p in points(old)] + [B.distance_to(Vertex(*p)) for p in points(new)])
    volume = 100 * abs(a - b) / b
    good = len(new.solids()) == len(old.solids()) and all(s.is_valid for s in new.solids())
    return name, good and volume < 0.2 and gap < 0.06, volume, gap


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in (HERE / "parts").glob("*.py"))
    original(names[0])  # unpack once before the workers start
    failed = 0
    with ProcessPoolExecutor() as pool:
        for name, ok, volume, gap in pool.map(compare, names):
            failed += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name:22} volume {volume:.3f}%  gap {gap:.3f} mm", flush=True)
    print(f"{len(names) - failed} of {len(names)} match")
    sys.exit(bool(failed))
