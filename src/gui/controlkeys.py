from src.game.worm import WormDirection

control_keys = [{
        "<Right>": WormDirection.RIGHT,
        "<Up>": WormDirection.UP,
        "<Down>": WormDirection.DOWN,
        "<Left>": WormDirection.LEFT
    }, {
        "d": WormDirection.RIGHT,
        "w": WormDirection.UP,
        "s": WormDirection.DOWN,
        "a": WormDirection.LEFT
    }, {
        "ñ": WormDirection.RIGHT,
        "o": WormDirection.UP,
        "l": WormDirection.DOWN,
        "k": WormDirection.LEFT
    }
    ]
