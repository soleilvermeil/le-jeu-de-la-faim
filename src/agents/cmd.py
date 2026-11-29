import os
from .base import BaseAgent
from ..shared import utils


class CMDAgent(BaseAgent):

    needs_messages = True
    avoids_danger = False

    def __init__(self, name: str):

        # Initialize the parent class
        super().__init__(name)


    def interrogate(self) -> str:
        """
        Ask the LLM to chose an action based on the current state of the game,
        which has been given to it by the `give_state_of_game` method.
        """

        # Get the possible actions
        possible_actions = self.current_state["characters"][self.name]["available_actions"]

        # Clear the console
        os.system("cls" if os.name == "nt" else "clear")

        # Print to console the private message
        print(super().messages2str(self.current_state["characters"][self.name]["messages"]))

        # Ask the user to input an action, by number or by name
        answer = utils.smart_input(
            prompt=f"\nYour choice (1-{len(possible_actions)}, or type the action): ",
            validator=lambda x: self.__parse_action(x, possible_actions) is not None,
            error_message="Invalid choice. Type a number from the list, or the beginning of an action (e.g. 'g' for gather, 'n' for go north).",
            default=None,
        )

        # Return
        return self.__parse_action(answer, possible_actions)


    @staticmethod
    def __parse_action(answer: str, possible_actions: list[str]) -> str | None:
        """
        Turns what the user typed into an action: a number from the list, the
        full action, or an unambiguous start of it (the "go " of movements can
        be left out, so "n" means "go north"). Returns None if it matches
        nothing or several actions.
        """
        answer = answer.strip().lower()
        if not answer:
            return None
        if answer.isdigit():
            index = int(answer) - 1
            return possible_actions[index] if 0 <= index < len(possible_actions) else None
        if answer in possible_actions:
            return answer
        matches = [
            action for action in possible_actions
            if action.startswith(answer) or action.removeprefix("go ").startswith(answer)
        ]
        return matches[0] if len(matches) == 1 else None


    def inform_death(self) -> None:

        # Clear the console
        os.system("cls" if os.name == "nt" else "clear")

        # Print to console the private message
        me = self.current_state["characters"][self.name]
        print(super().messages2str(me["messages"]))

        # Print the death message and the summary of the character's Games
        print(f"\nYou are dead, {self.name}. Shall your name forever be forgotten.\n")
        if me.get("summary"):
            print(me["summary"])
        print("\nThe Games go on without you...")


    def inform_game_over(self, game_state: dict) -> None:

        me = game_state["characters"][self.name]
        alive = game_state["game"]["state"]["alive_characters"]

        # The winner has not seen their last messages yet
        if me["state"]["alive"]:
            os.system("cls" if os.name == "nt" else "clear")
            print(super().messages2str(me["messages"]))
            print()
            if me.get("summary"):
                print(me["summary"])
        else:
            print(f"\n🏆 {', '.join(alive) or 'Nobody'} won the Games.")
