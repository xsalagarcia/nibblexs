WIDTH = 800.0
HEIGHT = 600.0
CELL_SIZE = 10.0


def resize_canvas_params(factor: float):
    global WIDTH, HEIGHT, CELL_SIZE
    WIDTH *= factor
    HEIGHT *= factor
    CELL_SIZE *= factor
