"""Small helpers shared by the part scripts. Units are millimetres."""
from build123d import *


def profile(start, *steps):
    """Closed wire from a start point. Each step is one of
    (x, y)            straight line to x, y
    (mx, my, x, y)    arc through mx, my to x, y
    [(x, y), ...]     smooth curve through the points, ending at the last
    """
    edges, at = [], start
    for s in steps:
        if isinstance(s, list):
            edges.append(Spline(at, *s)); at = s[-1]
        elif len(s) == 2:
            edges.append(Line(at, s)); at = s
        else:
            edges.append(ThreePointArc(at, s[:2], s[2:])); at = s[2:]
    return Wire([e.edge() for e in edges])


def circle(x, y, r):
    return Wire([Edge.make_circle(r, Plane((x, y, 0)))])


def slab(frame, z0, z1, outer, *holes):
    """Flat outline with holes, extruded from z0 to z1 along the frame's Z."""
    f = Face(outer, list(holes))
    return frame * Pos(0, 0, z0) * Solid.extrude(f, Vector(0, 0, z1 - z0))


def turned(frame, outer, *holes):
    """Lathe part: a half profile in (radius, height), spun around the frame's Z."""
    f = Plane.XZ * Face(outer, list(holes))
    return frame * Solid.revolve(f, 360, Axis.Z)


def join(*solids):
    first, *rest = solids
    return first.fuse(*rest).clean() if rest else first


def copies(shape, *offsets):
    return Compound([Pos(*o) * shape for o in offsets])


def pipe(points, start, end, radius, bore=None):
    """Round pipe or cable along a smooth centre line, with optional bore."""
    path = Spline(*points, tangents=[start, end])
    def rod(r):
        return Solid(sweep(Plane(points[0], z_dir=start) * Circle(r), path).solid().wrapped)
    return rod(radius).cut(rod(bore)) if bore else rod(radius)


def twisted(frame, z0, z1, degrees, outer, *holes):
    """Like slab, but the outline turns by `degrees` on the way up (helical gears, rotors)."""
    return frame * Pos(0, 0, z0) * Solid.extrude_linear_with_rotation(
        outer, (0, 0, 0), (0, 0, z1 - z0), degrees, list(holes))
