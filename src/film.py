"""Blender side of a procedural rebuild."""
from geo import *
def main(args):
    metric_scene()
    use_device()
    import campus
    return campus.run(args)
