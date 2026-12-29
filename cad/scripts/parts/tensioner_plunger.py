from shapes import *


def build():
    return turned(Plane((194, 0, 150), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0)),
        profile((0, -42.8905), (0, -68.8905), (6.2, -68.8905), (6.2, -42.8905), (0, -42.8905)))
