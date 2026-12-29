from shapes import *


def build():
    return turned(Plane((12, -215, 0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 0.0, 1.0)),
        profile((0, 60), (0, -16), (46.5, -16), (46.5, 60), (0, 60)))
