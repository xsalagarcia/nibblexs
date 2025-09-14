import random
from collections import namedtuple
from enum import Enum


class WormFoodType(Enum):
    STRAWBERRY = 1
    APPLE = 3
    ORANGE = 5

    @property
    def color(self):
        """
        Associated string color for each WormFoodType.
        """
        color_map = {
            WormFoodType.STRAWBERRY: "red",
            WormFoodType.APPLE: "yellow",
            WormFoodType.ORANGE: "orange"
        }
        return color_map[self]

    @classmethod
    def give_me_some_random_type(cls) -> "WormFoodType":
        return random.choice(list(cls))


