from shapes import *


def build():
    return turned(Plane((0, 0, 0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0)),
        profile((16.3, 212), (23, 212), (23, 220), (16.3, 220), (16.3, 212)))
