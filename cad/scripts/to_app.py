"""Turn a build123d shape into a mesh record the app can load, and back.

    python to_app.py my_part.step my_name ../../site/meshes.json

adds the part to the mesh file, or replaces the one with that name. Phones load
mesh-lite.json instead, so do it again for that file with coarser triangles:

    python to_app.py my_part.step my_name ../../site/mesh-lite.json 0.4

A record holds:
  n       mesh name, the one app.js asks for
  lo, sc  offset and scale per axis: position = lo + sc * p
  p       vertex positions, 3 x uint16 each, base64
  m       vertex normals, 3 x int8 each, base64
  a       soft shadow per vertex, uint8 (255 = fully lit), base64
  i       triangle corners, base64; uint16 when w is 2, uint32 when w is 4

The soft shadows of new parts are estimated from the part alone, so they can
look slightly different from the originals.
"""
import base64, json, sys
import numpy as np
from scipy.spatial import cKDTree

b64 = lambda a: base64.b64encode(a.tobytes()).decode()


def decode(r):
    get = lambda k, t: np.frombuffer(base64.b64decode(r[k]), t)
    p = np.array(r["lo"]) + np.array(r["sc"]) * get("p", "<u2").reshape(-1, 3)
    return p, get("m", "i1").reshape(-1, 3) / 127, get("a", "u1"), \
        get("i", "<u2" if r["w"] == 2 else "<u4").reshape(-1, 3)


def encode(name, pos, nrm, tri, light=None):
    lo = pos.min(0)
    sc = np.maximum(pos.max(0) - lo, 1e-6) / 65535
    if light is None:
        light = np.full(len(pos), 255, "u1")
    w = 2 if len(pos) < 65536 else 4
    return dict(n=name, lo=[round(float(v), 4) for v in lo], sc=[float(f"{v:.8g}") for v in sc], w=w,
                p=b64(np.clip(np.round((pos - lo) / sc), 0, 65535).astype("<u2")),
                m=b64(np.round(nrm * 127).astype("i1")),
                i=b64(tri.astype("<u2" if w == 2 else "<u4")), a=b64(light.astype("u1")))


def mesh(shape, tolerance=0.1, angle=0.3):
    """Triangles per face, so edges stay crisp and curved faces stay smooth."""
    P, N, I, at = [], [], [], 0
    for f in shape.faces():
        v, t = f.tessellate(tolerance, angle)
        if not t:
            continue
        v, t = np.array([tuple(x) for x in v]), np.array(t)
        c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, t[:, k], c)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        P.append(v); N.append(n); I.append(t + at); at += len(v)
    return np.concatenate(P), np.concatenate(N), np.concatenate(I)


def soft_shadow(pos, nrm, tri, reach=18.0, most=0.55):
    """Darken points that have other surface close in front of them."""
    mid = pos[tri].mean(1)
    area = np.linalg.norm(np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]), axis=1) / 2
    tree, out = cKDTree(mid), np.zeros(len(pos))
    for k, near in enumerate(tree.query_ball_point(pos + nrm * 0.5, reach)):
        d = mid[near] - pos[k]
        r = np.linalg.norm(d, axis=1) + 1e-6
        front = np.maximum(d @ nrm[k] / r, 0)
        out[k] = min((area[near] * front / (np.pi * r**2 + area[near])).sum(), 1)
    return np.round(255 * (1 - most * out))


def convert(shape, name, tolerance=0.1, angle=0.3):
    p, n, t = mesh(shape, tolerance, angle)
    return encode(name, p, n, t, soft_shadow(p, n, t))


if __name__ == "__main__":
    from build123d import import_step
    step, name, target = sys.argv[1:4]
    tolerance = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
    records = json.load(open(target))
    new = convert(import_step(step), name, tolerance)
    old = [k for k, r in enumerate(records) if r["n"] == name]
    if old:
        records[old[0]] = new
    else:
        records.append(new)
    with open(target, "w") as f:
        f.write("[" + ",\n".join(json.dumps(r) for r in records) + "]\n")
    print(("Replaced" if old else "Added"), name, "-", len(decode(new)[3]), "triangles")
