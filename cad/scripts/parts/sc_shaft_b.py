from shapes import *


def build():
    p1 = turned(Plane((0, 204.25, 136), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0)),
        profile((0, 128), (0, 98.5), (8, 98.5), (8, 128), (0, 128)))
    p2 = turned(Plane((0, 204.25, 136), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0)),
        profile((0, -67.9592), (0, -84), (8, -84), (8, -67.9592), (0, -67.9592)))
    return Compound([p1, p2])
