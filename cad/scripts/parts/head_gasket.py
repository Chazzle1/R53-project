from shapes import *


def build():
    return slab(Plane.XY, 204.5803, 205.1903,
        profile((183, 66), (-183, 66), (-183, -66), (183, -66), (183, 66)),
        circle(-170, -57, 6),
        circle(-85, -57, 6),
        circle(0, -57, 6),
        circle(85, -57, 6),
        circle(170, -57, 6),
        circle(-127.5, 0, 38.9),
        circle(-42.5, 0, 38.9),
        circle(-170, 57, 6),
        circle(-85, 57, 6),
        circle(42.5, 0, 38.9),
        circle(127.5, 0, 38.9),
        circle(0, 57, 6),
        circle(85, 57, 6),
        circle(170, 57, 6))
