from collections import namedtuple, deque, OrderedDict
from enum import Enum

from src.game import Point
from src.game.wormfood import WormFoodType


class WormDirection(Enum):
    UP = 0
    DOWN = 2
    LEFT = 1
    RIGHT = 3


class Worm:
    """
    Worm representation.
    """
    def __init__(self, head_position: Point, color: str, direction: WormDirection, name: str):
        self.body = OrderedDict[Point, None]()  # An OrderedDict is used for time performance.
        """The body of the worm. Contains all the points that forms the worm, except the head."""

        self.head_position = head_position
        """The point that references the head's worm."""

        self.color = color
        """The color of the worm."""

        self.directions = deque[WormDirection]([direction])
        """Double-ended queue containing all the directions sent by the player to control the worm. 
        These directions will be de-queued in a FIFO way for each movement."""

        self.length = 0
        """The expected length of the worm. If the worm eat, this value will increase and the tail won't move 
        while the head advances. By this way the worm will grow."""

        self.name = name
        """The name of the worm."""

        self.is_alive = True
        """If the worm crashes their status will be False."""

    def move(self, food: None | WormFoodType = None) -> Point | None:
        """
        Make the worm go forward. If food is sent, the worm grows (self.length increase their value).
        The head point is added to the body, the tail is purged if self.length is greater than len(self.body).

        :param food:
        :return:
        """

        # If food is sent, the length increase depending on food value.
        if food is not None:
            self.length += food.value

        # The head is added to body
        self.body[self.head_position] = None

        # Get the direction (deque if there is more than one direction changes, otherwise, get the value without deque).
        match self.directions[0] if len(self.directions) == 1 else self.directions.popleft():
            # And go forward to the given direction.
            case WormDirection.RIGHT:
                self.head_position = Point(x=self.head_position.x + 1, y=self.head_position.y)
            case WormDirection.LEFT:
                self.head_position = Point(x=self.head_position.x - 1, y=self.head_position.y)
            case WormDirection.UP:
                self.head_position = Point(x=self.head_position.x, y=self.head_position.y - 1)
            case WormDirection.DOWN:
                self.head_position = Point(x=self.head_position.x, y=self.head_position.y + 1)

        # Purge the tail if necessary (and return purged point)
        if len(self.body) > self.length:
            return self.body.popitem(last=False)

    def set_direction(self, direction: WormDirection, *args, **kwargs):
        """
        Changes worm direction for the next movement.
        If body length > 0, 180º changes are not allowed.
        :param direction:
        :return:
        """
        if self.directions[-1].value == direction.value or self.directions[-1].value % 2 == direction.value % 2 and len(self.body) > 0:
            return
        self.directions.append(direction)
