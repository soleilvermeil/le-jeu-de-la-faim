import random
from typing import List
from ..engine.constants import DIRECTIONS


class BaseAgent:

    # Whether the agent reads the game's messages to decide. If any agent
    # does, the game cannot run headless (which skips building messages).
    needs_messages: bool = False

    # Whether the game should keep this agent out of cells that burn tonight
    # (see `avoid_danger`). Players who decide for themselves (humans, LLMs)
    # are left alone.
    avoids_danger: bool = True

    def __init__(self, name: str):
        self.name = name
        self.current_state = None


    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name})"


    def messages2str(self, messages: List[str]) -> str:
        """
        Returns a string representation of a list of messages.
        """
        # Naive conversion of list of messages to a string
        messages = "\n".join(messages)

        # Removes all newline characters at the start and end of each message
        messages = messages.strip("\n")

        # Removes all triple newline characters with double
        messages = messages.replace("\n\n\n", "\n\n")

        # Return
        return messages


    def str2border(self, s: str, total_length: int = 80) -> str:
        """
        Returns a string with a border around it.
        """
        return f"{s:-<{total_length-1}}"



    def give_state_of_game(self, game_state: str) -> None:
        """
        Sends the current state of the game to the LLM, which will later be
        used to make a decision.
        """
        self.current_state = game_state


    def interrogate(self) -> str:
        """
        Ask the agent to chose an action based on the current state of the game,
        which has been given to it by the `give_state_of_game` method.
        """
        raise NotImplementedError("The method `interrogate` must be implemented by the child class.")


    def inform_death(self) -> None:
        """
        Inform the agent that the character has died.
        """
        pass


    def inform_game_over(self, game_state: dict) -> None:
        """
        Inform the agent that the Games are over, with the final state of the
        game (which includes each character's summary).
        """
        pass


    def is_alive(self) -> bool:
        """
        Simple method to check if the character is alive.
        """
        return self.current_state["characters"][self.name]["state"]["alive"]


    def avoid_danger(self, action: str) -> str:
        """
        Corrects a movement so that it does not end in a cell that burns
        tonight, or try to leave the open arena. Other actions are returned
        unchanged.
        """
        game_state = self.current_state["game"]["state"]
        if game_state["day"] == 0 or game_state["phase"] != "move":
            return action

        me = self.current_state["characters"][self.name]
        x, y = me["state"]["x"], me["state"]["y"]
        danger = {tuple(cell) for cell in game_state["danger_cells"]}

        def destination(move: str) -> tuple[int, int]:
            dx, dy = DIRECTIONS.get(move, (0, 0))
            return (x + dx, y + dy)

        safe = [move for move in me["available_actions"] if destination(move) not in danger]
        if action in safe:
            return action
        if not safe:
            return action
        # A move that is not possible used to mean staying put: keep that
        # when staying is safe
        if action not in me["available_actions"] and "stay" in safe:
            return "stay"
        return random.choice(safe)
