from shapes import *


def build():
    return turned(Plane((0, 0, 174.4), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0)),
        profile((5.4, 96.5), (10.48, 96.5), (10.48, 158.5), (5.4, 158.5), (5.4, 96.5)))
