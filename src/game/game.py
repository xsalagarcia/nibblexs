import random

from pip._internal.utils.misc import enum

from src.game import Point, environments
from src.game.worm import Worm, WormDirection
from src.game.wormcolor import worm_color
from src.game.wormfood import WormFoodType


class Game:
    """
    Game representation containing all data related with it.
    """

    def __init__(self, width: int, height: int):
        """
        :param width: Cells at x.
        :param height: Cells at y.
        """
        # The game is created in paused mode.
        self.is_paused = True

        self.height = height
        self.width = width

        # Worms creation
        self.worms = list[Worm]()
        """Contains the worms at game."""

        # Food dictionary
        self.food = dict[Point, WormFoodType]()
        """Contains food at game."""

        self.food_generation_capacity = 0
        """When some food is generated, the counter goes down."""

        self.max_worm_length = 0

        self.is_finished = False

        self.environment = set[Point]()

    def restart(self, players: int = 1, environment: int | None = None, max_worm_length: int = 100):
        """
        Create the worms for the players and set the game paused (self.is_paused = True).
        :param max_worm_length: When a worm reaches the max length the game is finished.
        :param environment: Set some environment.
        :param players:
        :return:
        """
        self.create_worms(players=players)
        self.is_paused = True
        self.is_finished = False
        self.max_worm_length = max_worm_length
        self.food_generation_capacity = max_worm_length * players

        match environment:
            case 1:
                self.environment = environments.environment_1()
            case _:
                self.environment = set[Point]()

    def move_the_game(self) -> tuple[list[str], list[dict[str, int | str]]]:
        """
        Move forward the game. The worm(s) advance one cell, they can eat or collide. Maybe could appear some eat.
        Resulting from moving the game, a list of elements to remove and elements to represent at gui are created and
        returned.
        :return: A tuple of two lists. The first list are the references to remove. The second list are the
        new cells to represent (each element to represent is a dictionary with `x: int`, `y: int`, `color: str` and
        `tag: str` keys).
        """
        refs_to_remove = []
        new_cells = []  # x, y, color, tag for each reference

        # For each worm, advance and check collision.
        for worm in self.worms:
            # Check collision. Change the worm status to dead if the worm collides.

            # Margins
            if worm.head_position.x < 0 or worm.head_position.x >= self.width or worm.head_position.y < 0 or worm.head_position.y >= self.height:
                worm.is_alive = False
                self.is_finished = True

            # Worm bodies.
            for any_worm in self.worms:
                if worm.head_position in any_worm.body:
                    worm.is_alive = False
                    self.is_finished = True

                # And heads.
                if any_worm != worm and any_worm.head_position == worm.head_position:
                    worm.is_alive = any_worm.is_alive = False

            # Check max length
            if len(worm.body) >= self.max_worm_length:
                self.is_finished = True

            # Environment
            if worm.head_position in self.environment:
                worm.is_alive = False
                self.is_finished = True

            # Check for food. Set food variable for worm feeding.
            food = self.food.get(worm.head_position)

            # If food is not none delete food from game and add to refs_to_remove.
            if food is not None:
                del self.food[worm.head_position]
                refs_to_remove.append(f"food_{worm.head_position.x}_{worm.head_position.y}")

            # Move the worm
            ref_to_remove = worm.move(food=food)
            if ref_to_remove is not None:
                refs_to_remove.append(f"{worm.name}_{ref_to_remove[0].x}_{ref_to_remove[0].y}")

            # Append head to new_ells list
            new_cells.append({"x": worm.head_position.x, "y": worm.head_position.y, "color": worm.color,
                              "tag": f"{worm.name}_{worm.head_position.x}_{worm.head_position.y}"})

            # Randomly appear new food
            if self.food_generation_capacity > 0:
                if random.randint(0, 100) > 90:
                    new_food_point = Point(x=random.randint(0, self.width), y=random.randint(0, self.height))
                    if new_food_point not in self.food and new_food_point not in self.environment:
                        new_food_type = WormFoodType.give_me_some_random_type()
                        self.food[new_food_point] = new_food_type
                        new_cells.append({"x": new_food_point.x, "y": new_food_point.y, "color": new_food_type.color,
                                          "tag": f"food_{new_food_point.x}_{new_food_point.y}"})
                        self.food_generation_capacity -= new_food_type.value
                    print(self.food_generation_capacity)
        return refs_to_remove, new_cells

    def create_worms(self, players: int):
        """
        Remove existing worms and create new worms.
        :param players:
        :return:
        """
        self.worms.clear()
        for i in range(players):
            self.worms.append(Worm(head_position=Point(x=(self.width // (players + 1)) * (i + 1), y=self.height // 2),
                                   color=worm_color[i],
                                   direction=WormDirection.UP if i % 2 == 0 else WormDirection.DOWN,
                                   name=f"Player_{i + 1}"))
