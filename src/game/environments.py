import functools

from src.game import Point


@functools.cache
def environment_1():
    blocs = set[Point]()
    for i in range(10, 20):
        for j in range(10, 20, 5):
            blocs.add(Point(x=i, y=j))
    return blocs
