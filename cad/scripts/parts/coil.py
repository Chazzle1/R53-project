from shapes import *


def build():
    return join(
        slab(Plane.XY, 360, 392,
        profile((-66, -22), (-70.2426, -23.7574, -72, -28), (-72, -82), (-70.2426, -86.2426, -66, -88), (-16, -88), (-11.7574, -86.2426, -10, -82), (-10, -28), (-11.7574, -23.7574, -16, -22), (-66, -22))),
        slab(Plane.XY, 392, 404,
        circle(-56, -70, 8)),
        slab(Plane.XY, 392, 404,
        circle(-26, -70, 8)),
        slab(Plane.XY, 392, 404,
        circle(-56, -40, 8)),
        slab(Plane.XY, 392, 404,
        circle(-26, -40, 8)))
