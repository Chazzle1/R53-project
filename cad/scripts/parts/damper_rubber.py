from shapes import *


def build():
    return turned(Plane((0, 0, 0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0)),
        profile((46, 227), (52, 227), (52, 247), (46, 247), (46, 227)))
