import tkinter as tk
from functools import partial

from src.game.game import Game
from src.gui import *
from src.gui import controlkeys


class Board:
    """
    Graphical interface of the game.
    """

    def __init__(self, root: tk.Tk):
        # Root settings
        self.root = root
        self.root.title("Nibblexs")
        self.root.resizable(width=False, height=False)

        # Canvas creation
        self.canvas = tk.Canvas(
            root,
            bg="black",
            width=WIDTH,
            height=HEIGHT
        )
        self.canvas.pack()

        self.canvas_text: str | None = None

        # Counter container creation.
        self.counter_frame = tk.Frame(self.root)
        self.counter_frame.pack()

        self.player_scores = list[tk.Variable]()
        """List of variables for binding with counters. Their value will be showed at GUI counters."""

        # Events for keys
        self.set_basic_events()

        self.game = Game(WIDTH / CELL_SIZE, HEIGHT / CELL_SIZE)

        self.game_selection()

        #self.root.bind("<Configure>", self.handle_resize)

    def restart_game_and_board(self, players: int):
        """
        Removes all elements from canvas. Re-generates player counters and scores for the given players. Restart the
        game. Paints the environment. Show the message for start playing.
        :param players: Number of players.
        :return:
        """
        self.canvas_text = None
        self.canvas.delete("all")
        self.player_scores = [tk.Variable(value="0") for i in range(players)]
        self.set_counter()
        self.game.restart(players=players, environment=1)
        for cell in self.game.environment:
            self.put_cell(cell.x, cell.y, color="cyan")
        self.show_message_on_canvas(message="Press <Space> to start, <Esc> to exit.", tag="start_message")
        self.set_control_keys()

    def put_cell(self, x: int, y: int, color: str, tag: str | None = None):
        """
        Paint a cell on canvas and put the coordinates in self.canvas_cells
        :param tag: Tag id for canvas element.
        :param x: x coordinate.
        :param y: y coordinate.
        :param color: green, red...
        :return: The id at gui.
        """
        x = x * CELL_SIZE
        y = y * CELL_SIZE
        self.canvas.create_rectangle(x, y, x + CELL_SIZE, y + CELL_SIZE, fill=color, tags=tag)

    def remove_cell(self, tags: str | list[str]):
        """
        Remove an element from canvas.
        :param tags: Reference to the element(s).
        :return:
        """
        self.canvas.delete(tags)

    def set_basic_events(self):
        """
        Just a block that binds basic keys, like pause the game and exit.
        :return:
        """

        # Pause
        self.root.bind(sequence="<space>", func=self.handle_pause)

        # Exit on Esc key pressed.
        self.root.bind(sequence="<Escape>", func=lambda e: self.root.quit())

        # Bigger canvas
        self.root.bind(sequence="+", func=partial(self.handle_resize, 1.1))
        self.root.bind(sequence='<KP_Add>', func=partial(self.handle_resize, 1.1))
        # Smaller canvas
        self.root.bind(sequence="-", func=partial(self.handle_resize, 0.9))
        self.root.bind(sequence='<KP_Subtract>', func=partial(self.handle_resize, 0.9))


    def handle_pause(self, event):
        """
        Pause or resume the game. That is: self.game.is_paused changes their value and if the game is resumed,
        self.move() is called.
        :param event:
        :return:
        """
        self.game.is_paused = not self.game.is_paused
        if not self.game.is_paused:
            self.canvas_text = None
            self.canvas.delete("centered_text")
            self.move()

    def move(self):
        """
        Move the game state forward if not paused.
        :return:
        """
        if not self.game.is_paused:
            # Move the game.
            refs_to_remove, new_cells = self.game.move_the_game()

            if self.game.is_finished:
                self.handle_finished_game()
                return

            # GUI update
            for cell in new_cells:
                self.put_cell(**cell)
            for ref in refs_to_remove:
                self.remove_cell(tags=ref)
            for worm, score in zip(self.game.worms, self.player_scores):
                score.set(len(worm.body))

            self.root.after(100, self.move)

    def set_counter(self):
        """
        Clean counter frame and generates a new counter based on self.player_scores list.
        :return:
        """
        # Clear counter_frame.
        [widget.destroy() for widget in self.counter_frame.winfo_children()]

        # Create new content.
        for i, score_player in enumerate(self.player_scores, start=1):
            tk.Label(self.counter_frame, text=f" Player {i}:", ).pack(side=tk.LEFT)
            tk.Label(self.counter_frame, textvariable=score_player).pack(side=tk.LEFT)
        self.refit_root()

    def show_message_on_canvas(self, message: str, tag: str | None = None):
        """
        Show a message in the center of the canvas. self.message will contain de message.
        :param message:
        :param tag:
        :return:
        """
        self.canvas.create_text(WIDTH / 2, HEIGHT / 2, text=message, fill="white", tags=["centered_text", tag])
        self.canvas_text = message

    def game_selection(self):
        """
        Show message for number of players selection, bind the keys for the selection, handle the selection
        unbinding the keys and restarting the game with the selected number of players.
        :return:
        """

        def handle_selection(e):
            [self.root.unbind(f"{i}") for i in range(1, 4)]
            self.restart_game_and_board(players=int(e.char))

        self.show_message_on_canvas("Type the numbers of players [1, 2, 3]. Press <Esc> to exit.")
        [self.root.bind(f"{i}", func=handle_selection) for i in range(1, 4)]

    def handle_finished_game(self):
        """
        Deactivate control keys.
        Show finished game message and offers to play again or exit.
        If the user select to play again, self.game_selection() is called.
        :return:
        """
        self.unset_control_keys()

        big_worms = [worm.name for worm in self.game.worms if self.game.max_worm_length <= worm.length]

        if len(big_worms) > 0:
            message = f"""
Game over. {big_worms} {"have" if len(big_worms) > 1 else "has"} been reached max length!. Play again?? [Y/N]"
            """
        else:
            death_worms = [worm.name for worm in self.game.worms if not worm.is_alive]
            message = f"""
Game over. {death_worms} {"have" if len(death_worms) > 1 else "has"} been collided. Play again?? [Y/N]"
            """

        self.show_message_on_canvas(message=message, tag="finished_game_message")

        def handle_selection(e):
            if e.keycode == 29:
                self.root.unbind(sequence="<KeyPress>", funcid=bind)
                self.canvas_text = None
                self.canvas.delete("centered_text")
                self.game_selection()
            elif e.keycode == 57:
                self.root.quit()

        bind = self.root.bind("<KeyPress>", func=handle_selection)

    def set_control_keys(self):
        """
        Set control keys for each worm in the game.
        :return:
        """
        for worm, control_keys_group in zip(self.game.worms, controlkeys.control_keys):
            for key, direction in control_keys_group.items():
                self.root.bind(sequence=key, func=partial(worm.set_direction, direction))

    def unset_control_keys(self):
        """
        Unset all possible control keys for the worms.
        :return:
        """
        for control_keys_group in controlkeys.control_keys:
            for key in control_keys_group.keys():
                self.root.unbind(sequence=key)

    def handle_resize(self, factor: float, *args, **kwargs):
        """
        Called when resize has to be done. Change canvas size params and calls repaint canvas.
        :param factor:
        :return:
        """
        global WIDTH, HEIGHT, CELL_SIZE
        WIDTH *= factor
        HEIGHT *= factor
        CELL_SIZE *= factor



        self.canvas.config(height=HEIGHT, width=WIDTH)
        # Automatically resize root to fit content
        self.refit_root()

        self.repaint_canvas()


    def repaint_canvas(self):
        self.canvas.delete("all")

        # Worms
        for worm in self.game.worms:
            self.put_cell(x=worm.head_position.x, y=worm.head_position.y, color=worm.color,
                          tag=f"{worm.name}_{worm.head_position.x}_{worm.head_position.y}")
            for cell in worm.body:
                self.put_cell(x=cell.x, y=cell.y, color=worm.color, tag=f"{worm.name}_{cell.x}_{cell.y}")

        # Food
        for food_point, food_type in self.game.food.items():
            self.put_cell(x=food_point.x, y=food_point.y, color=food_type.color,
                          tag=f"food_{food_point.x}_{food_point.y}")

        # Environment
        for cell in self.game.environment:
            self.put_cell(cell.x, cell.y, color="cyan")

        # Text

        if self.canvas_text is not None:
            self.show_message_on_canvas(message=self.canvas_text)

        self.root.update()

    def refit_root(self):
        self.root.update_idletasks()
        self.root.geometry(f"{self.root.winfo_reqwidth()}x{self.root.winfo_reqheight()}")