from typing import Literal
import os
import datetime
import random
import itertools
import json
from .constants import *
from .character import Character
from .map import Map
from .weapon import Weapon
from ..shared.utils import *


# Load 'sentences.json'
CURRENT_DIRECTORY = os.path.dirname(__file__)
SENTENCES_PATH = os.path.join(CURRENT_DIRECTORY, "sentences.json")
SENTENCES = json.load(open(SENTENCES_PATH, "r", encoding="utf8"))


class Game:

    def __init__(self, character_names: list[str], map_name: str | None = None, headless: bool = False):

        self.id = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
        self.__characters = [Character(name) for name in character_names]
        self.day: int = 0
        self.time: Literal["day", "night"] = "day"
        self.__announced_dead_characters: list[Character] = []
        self.public_messages: list[str] = []
        self.debug_messages: list[str] = []
        self.private_messages: dict[str, list[str]] = {name: [] for name in character_names}
        self.map_ = Map(which=map_name, radius=TERRAIN_RADIUS)
        self.phase: Literal["move", "act"] = "move"
        self.__headless = headless

        # The edge of the arena where tonight's disaster will strike. It is
        # chosen and announced at sunset, so tributes can leave it during the
        # night's movement phase.
        self.hazard_region: Literal["north", "south", "east", "west"] | None = None

        # Fill the game field for every character
        for character in self.__characters:
            character.set_game(self)


    def get_alive_characters(self, as_list: bool = False) -> list[Character]:
        # NOTE: The following optimization had actually no huge impact :(
        if not as_list:
            return filter(lambda character: character.alive, self.__characters)
        elif as_list:
            return [character for character in self.__characters if character.alive]


    def get_dead_characters(self) -> list[Character]:
        """
        Get ALL dead characters, including those that have not been announced
        dead yet.
        """
        return [character for character in self.__characters if not character.alive]


    def get_all_characters(self) -> list[Character]:
        return self.__characters


    def save_message(
        self,
        message: str,
        channel: str,
        anti_channels: str = None,
        emphasis: bool = False,
        fmt: dict[str, str] = {}
    ) -> None:

        if self.__headless:
            return

        # Check if there is a key equal to the message. If so, return a random
        # sentence from the list of sentences
        if message in SENTENCES and len(SENTENCES[message]) > 0:
            # message = random.choice(sentences[message] + [message])
            message = random.choice(SENTENCES[message])

        # Format the message
        message = message.format(**fmt)

        # If emphasis, put newline before and after
        if emphasis:
            message = "\n" + message + "\n"

        # If the message is debug, send to the debug messages
        if channel == "debug":
            self.debug_messages.append(message)

        # If the message is public, send to the public messages
        if channel == "public":
            self.public_messages.append(message)

        # If the message is something else, check if the channel is the name
        # of a character, and store it if so
        if channel in [c.name for c in self.__characters]:
            self.private_messages[channel].append(message)


    def start_game(self):

        # Print the welcome message
        for channel in ["public", "debug"] + [c.name for c in self.__characters]:
            self.save_message(
                "🎉🎉 Welcome to the Hunger Games! 🎉🎉\n🎉🎉 {tributes} brave tributes stand ready, poised before the Cornucopia filled with weapons, where survival and strategy collide. 🎉🎉\n🎉🎉 In mere seconds, the Hunger Games will begin! 🎉🎉\n🎉🎉 May the odds be ever in your favor! 🎉🎉",
                fmt={"tributes": len(self.__characters)},
                channel=channel,
            )


    def get_state_of_game(self) -> dict[str, str]:

        # Ask the character what they want to do now
        for character in self.__characters:
            if not character.alive:
                continue

            # If the character is the only one alive, announce the victory
            # instead of asking for an action
            if len(self.get_alive_characters(as_list=True)) == 1 and character.alive:
                self.save_message("🎉🎉 You have won the Hunger Games! 🎉🎉", channel=character.name, emphasis=True)
                self.save_message(
                    "🎉🎉 {character} has won the Hunger Games! 🎉🎉",
                    fmt={"character": character.name},
                    channel="public",
                    emphasis=True,
                    anti_channels=[character.name],
                )
                self.save_message(
                    "🎉🎉 {character} has won the Hunger Games! 🎉🎉",
                    fmt={"character": character.name},
                    channel="debug",
                    emphasis=True,
                )
                continue

            # Prompts are only built for players who read them. The map in
            # particular is slow to draw.
            if self.__headless:
                continue

            # Ask the character for their next decision, with everything they
            # need to know to make it
            prompt = self.__build_prompt(character, self.__get_options(character))
            self.save_message(
                # The prompt is already final: escape braces so that
                # `save_message` does not try to format it again
                prompt.replace("{", "{{").replace("}", "}}"),
                channel=character.name,
                emphasis=True,
            )

        # Build state
        state = {
            "game": {
                "id": self.id,
                "state": {
                    "day": self.day,
                    "time": self.time,
                    "phase": self.phase,
                    "alive_characters": [c.name for c in self.get_alive_characters()],
                    "dead_characters": [c.name for c in self.get_dead_characters()],
                },
                "messages": self.public_messages,
            },
            "characters": {
                c.name: {
                    "name": c.name,
                    "state": c.get_state(),
                    "messages": self.private_messages[c.name],
                    "available_actions": [action for action, _ in self.__get_options(c)] if c.alive else [],
                } for c in self.__characters
            },
            "debug": {
                "messages": self.debug_messages,
            }
        }

        # Reset messages
        self.public_messages = []
        self.debug_messages = []
        for name in self.private_messages:
            self.private_messages[name] = []

        # Return state
        return state


    def __get_options(self, character: Character) -> list[tuple[str, str]]:
        """
        Returns the actions the character can choose right now, each with a
        short description of what it does.
        """
        if self.day == 0:
            return [
                ("run towards", "grab a good weapon (3-5 damage), but many tributes die in the bloodbath"),
                ("run away", "flee into the arena; you may get hurt on the way, and you start unarmed"),
            ]

        if self.phase == "move":
            options = []
            for action, (dx, dy) in DIRECTIONS.items():
                destination = (character.position[0] + dx, character.position[1] + dy)
                if destination not in self.map_.cells:
                    continue  # Edge of the arena
                if destination in character.visited_cells:
                    description = self.map_.cells[destination].name.split("|")[1]
                else:
                    description = "unexplored"
                if self.hazard_region is not None and destination in self.__get_cells_in_region(self.hazard_region, width=EVENT_REGION_WIDTH):
                    description += " · 🔥 DEADLY TONIGHT"
                options.append((action, description))
            here = "stay where you are"
            if self.hazard_region is not None and character.position in self.__get_cells_in_region(self.hazard_region, width=EVENT_REGION_WIDTH):
                here += " · 🔥 DEADLY TONIGHT"
            options.append(("stay", here))
            return options

        night = self.time == "night"
        hunt_chance = HUNT_SUCCESS_PROBABILITY * (NIGHT_PROBABILITY_FACTOR if night else 1)
        gather_chance = RESOURCE_GATHER_PROBA_WHILE_GATHERING * (NIGHT_PROBABILITY_FACTOR if night else 1)
        return [
            ("hunt", f"attack someone in your cell ({hunt_chance:.0%} to hit if you find them); sponsors love it (+{HYPE_WHEN_ATTACKING} hype per hit)"),
            ("gather", f"look for food, water or weapons ({gather_chance:.0%} success); you take 2x damage if attacked"),
            ("rest", f"regain 1 energy; you take 4x damage if attacked; sponsors dislike it ({HYPE_WHEN_RESTING} hype)"),
            ("hide", f"nobody can attack you, but you rarely find anything; sponsors hate it ({HYPE_WHEN_HIDING} hype)"),
        ]


    def __build_prompt(self, character: Character, options: list[tuple[str, str]]) -> str:
        """
        Builds the message asking the character for their next decision.
        """
        if self.day == 0:
            lines = [
                f"🌽 The Games are about to begin, {character.name}.",
                "",
                character.status(),
                "",
                "What do you do when the gong sounds?",
            ]
        else:
            icon = "🌞" if self.time == "day" else "🌙"
            when = f"{icon} {self.time.capitalize()} {self.day}"
            cell = self.map_.cells[character.position]
            lines = [
                f"{when} · {character.name}, you are {cell.name.replace('|', ' ')} ({coords(character.position)})",
                "",
                character.status(),
            ]

            if self.hazard_region is not None:
                lines += ["", f"🔥 Warning: the {self.hazard_region} edge of the arena will be deadly tonight."]
                if character.position in self.__get_cells_in_region(self.hazard_region, width=EVENT_REGION_WIDTH):
                    lines.append("🔥 You are inside it! " + ("Move out now." if self.phase == "move" else "You will have to run for your life."))

            if self.phase == "move":
                danger_cells = self.__get_cells_in_region(self.hazard_region, width=EVENT_REGION_WIDTH) if self.hazard_region else []
                lines += [
                    "",
                    self.map_.draw(discovered_cells=character.visited_cells, current_position=character.position, danger_cells=danger_cells),
                    ">< you   ❓ unexplored" + ("   🔥 deadly tonight" if danger_cells else ""),
                    "Disasters strike one edge of the arena each night, usually where tributes have the least hype.",
                    "",
                    "Where do you want to go?",
                ]
            else:
                if character.current_spotted_characters:
                    lines += ["", f"👀 You spotted {character.current_spotted_characters} tribute(s) here when you arrived."]
                lines += ["", "What do you want to do?"]

        width = max(len(action) for action, _ in options)
        for i, (action, description) in enumerate(options, start=1):
            lines.append(f"  {i}. {action:<{width}}  {description}")
        return "\n".join(lines)


    def set_action(self, name: str, action: str):
        for character in self.__characters:
            if character.name == name:
                character.act(action)
                break


    def update_game(self):

        # Resolve the first turn
        if self.day == 0:
            # Show time (manually)
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message("🩸🩸 The bloodbath has begun", channel=channel, emphasis=True)

            # Resolve the first turn
            self.__resolve_first_turn()

            # Pass time manually
            self.day = 1

        # Resolve the mouvements
        elif self.phase == "move":

            # Show time
            self.__show_time_and_day()

            # Resolve movements
            self.__resolve_movements()

            # Update the game phase
            self.phase = "act"

        # Resolve the actions
        elif self.phase == "act":

            # Show time
            self.__show_time_and_day()

            # The hazard announced at sunset does not strike if every tribute
            # left stands in it, as it could leave the Games without a winner
            if self.hazard_region is not None:
                characters_in_hazard_region = self.__get_characters_in_region(region=self.hazard_region, width=EVENT_REGION_WIDTH)
                if len(characters_in_hazard_region) == len(self.get_alive_characters(as_list=True)):
                    self.save_message("🔥❎ Every tribute is in the deadly zone: the Gamemakers held back", channel="debug")
                    self.hazard_region = None

            if self.time == "night" and self.hazard_region is not None:

                # Resolve the hazard announced at sunset. Tributes still in
                # the region have to run instead of acting.
                hazard_region = self.hazard_region
                self.hazard_region = None
                characters_in_hazard_region = self.__get_characters_in_region(region=hazard_region, width=EVENT_REGION_WIDTH)
                characters_outside_hazard_region = [c for c in self.get_alive_characters() if c not in characters_in_hazard_region]
                self.__resolve_actions(characters_subset=characters_outside_hazard_region)
                self.__resolve_hazard(hazard_region=hazard_region)

            else:

                # Resolve actions
                self.__resolve_actions()

            # Pass time
            self.__pass_time()

            # Update the game phase
            self.phase = "move"

        # Show random tip
        for channel in ["public"] + [c.name for c in self.__characters]:
            self.save_message(
                "📝📝 {tip}",
                fmt={"tip": random.choice(TIPS)},
                channel=channel,
                emphasis=True,
            )


    def __get_characters_in_cell(self, position: tuple[int, int]) -> list[Character]:
        characters = [character for character in self.__characters if (character.position == position and character.alive)]
        random.shuffle(characters)
        return characters


    def __resolve_first_turn(self):
        """
        The first turn of the game will be resolved differently. Characters will
        have to choose between trying to get a weapon or running away from the
        cornucopia. All characters that chose to run towards it will eventually
        get a weapon, or be killed.
        """

        # Some characters are able to flee as planned
        fleeing_characters = [character for character in self.__characters if character.get_action() == "run away" and random_bool(FLEE_PROBABILITY)]
        random.shuffle(fleeing_characters)

        # Some characters will not be able to flee
        trapped_characters = [character for character in self.__characters if character.get_action() == "run away" and character not in fleeing_characters]
        random.shuffle(trapped_characters)

        # Some characters will fight
        fighting_characters = [character for character in self.__characters if character.get_action() == "run towards"]
        random.shuffle(fighting_characters)

        for character in fighting_characters:
            if not character.alive:
                continue

            # Give a weapon to the character
            weapon_tuple: tuple = random.choice(WEAPONS)
            weapon: Weapon = Weapon(name=weapon_tuple[0], damage=weapon_tuple[1])
            character.bag.add_weapon(weapon)
            self.save_message(
                "🔪➕ You found {weapon}",
                fmt={"weapon": weapon.name},
                channel=character.name,
            )
            self.save_message(
                "🔪➕ {character} found a weapon",
                fmt={"character": character.name},
                channel="public",
                anti_channels=[character.name],
            )
            self.save_message(
                "🔪➕ {character} found {weapon}",
                fmt={"character": character.name, "weapon": weapon.name},
                channel="debug",
            )

            # Make characters kill each other
            potential_victims = [other for other in self.__characters if other != character and other.alive and other.get_action() == "run towards"]
            if len(potential_victims) > 0:
                victim = random.choice(potential_victims)
                victim.alive = False
                victim.statistics["cause_of_death"] = "killed"
                character.statistics["kills"] += 1
                self.save_message(
                    "🔪💀 You managed to slay {attacked}",
                    fmt={"attacked": victim.name},
                    channel=character.name,
                )
                self.save_message(
                    "🔪💀 You have been slain by {attacker}",
                    fmt={"attacker": character.name},
                    channel=victim.name,
                )
                self.save_message(
                    "🔪💀 {attacker} slew {attacked}",
                    fmt={"attacker": character.name, "attacked": victim.name},
                    channel="public",
                    anti_channels=[character.name, victim.name],
                )
                self.save_message(
                    "🔪💀 {attacker} slew {attacked}",
                    fmt={"attacker": character.name, "attacked": victim.name},
                    channel="debug",
                )
                for channel in [c.name for c in self.get_alive_characters() if c != victim]:
                    self.save_message("💀💀 A tribute has fallen", channel=channel)

                character.change_hype(HYPE_WHEN_KILLING)

        # Some characters that try to escape are hurt
        for attacked in trapped_characters:
            potential_attackers: list[Character] = [c for c in fighting_characters if c.alive]
            if len(potential_attackers) == 0:
                break
            attacker: Character = random.choice(potential_attackers)
            self.save_message(
                "🔪🤕 You have been hurt by {attacker} during your escape",
                fmt={"attacker": attacker.name},
                channel=attacked.name,
            )
            self.save_message(
                "🔪🤕 {attacked} was hurt during their escape",
                fmt={"attacked": attacked.name},
                channel="public",
                anti_channels=[attacked.name],
            )
            self.save_message(
                "🔪🤕 {attacker} hurt {attacked} during their escape",
                fmt={"attacker": attacker.name, "attacked": attacked.name},
                channel="debug",
            )
            attacker.attack(attacked)

        # All characters that try to escape are able to flee
        for character in fleeing_characters + trapped_characters:
            if not character.alive:
                continue
            self.save_message(
                "💨🌳 You fled into the arena",
                channel=character.name,
            )
            self.save_message(
                "💨🌳 {character} fled into the arena",
                fmt={"character": character.name},
                channel="public",
                anti_channels=[character.name],
            )
            self.save_message(
                "💨🌳 {character} fled into the arena",
                fmt={"character": character.name},
                channel="debug",
            )
            character.move(random.choice(["go north", "go south", "go west", "go east"]))


    def __resolve_movements(self):
        """
        Every character moves according to their choice of action. When a character
        just moved on a cell, they are informed about the characters already on
        that cell, that didn't move.
        """
        moving_characters = [character for character in self.__characters if character.get_action() in ["go north", "go south", "go west", "go east"]]
        static_characters = [character for character in self.__characters if character.get_action() == "stay"]

        # Move the characters
        for character in moving_characters:
            if not character.alive:
                continue
            character.move(character.get_action())

        # Inform the characters about the static characters
        for character in moving_characters:
            current_position = character.position
            characters_in_same_cell = self.__get_characters_in_cell(current_position)
            static_characters_in_same_cell = [character for character in characters_in_same_cell if character in static_characters]
            if len(static_characters_in_same_cell) > 0:
                character.current_spotted_characters = len(static_characters_in_same_cell)
                self.save_message(
                    "👀👀 You spotted {characters} nearby",
                    fmt={"characters": smart_join([p.name for p in static_characters_in_same_cell], sep=", ", last_sep=" and ")},
                    channel=character.name,
                )
                self.save_message(
                    "👀👀 {character} spotted {characters} nearby",
                    fmt={"characters": smart_join([p.name for p in static_characters_in_same_cell], sep=", ", last_sep=" and "), "character": character.name},
                    channel="debug",
                )


    def __get_cells_in_region(
        self,
        region: Literal["north", "south", "east", "west"],
        width: int = TERRAIN_RADIUS,
    ) -> list[tuple[int, int]]:

        # Get all cells
        all_cells: list[tuple[int, int]] = list(itertools.product(range(-TERRAIN_RADIUS, TERRAIN_RADIUS + 1), repeat=2))

        # A band of `width` squares along one edge. Positive y is north and
        # positive x is east, matching movement. The far side has to negate
        # the same threshold; otherwise south and east swallow the centre.
        threshold = TERRAIN_RADIUS - width
        if region == "north":
            return [c for c in all_cells if c[1] > threshold]
        elif region == "south":
            return [c for c in all_cells if c[1] < -threshold]
        elif region == "east":
            return [c for c in all_cells if c[0] > threshold]
        elif region == "west":
            return [c for c in all_cells if c[0] < -threshold]
        else:
            raise ValueError("Region must be one of 'north', 'south', 'east', 'west'")


    def __get_characters_in_region(
        self,
        region: Literal["north", "south", "east", "west"],
        width: int = TERRAIN_RADIUS,
    ) -> list[Character]:

        # Get cells in region
        cells_in_region = self.__get_cells_in_region(region=region, width=width)

        # Filter characters based on cells and return
        characters_in_region = [
            c for c in self.__characters
            if c.alive and c.position in cells_in_region
        ]
        return characters_in_region


    def __get_lowest_hype_region(
        self,
        width: int = TERRAIN_RADIUS,
    ) -> Literal["north", "south", "east", "west"] | None:

        # Define weight for each region
        region_weights: dict[str, float] = {
            "north": 0,
            "south": 0,
            "east": 0,
            "west": 0,
        }

        for region in ["north", "south", "east", "west"]:

            # Get infos useful for later
            characters_in_region = self.__get_characters_in_region(region=region, width=width)
            total_characters_in_region = len(characters_in_region)
            sum_of_hypes = sum([c.hype for c in characters_in_region])

            # Never take a hazard zone were all characters are in
            if total_characters_in_region == len(self.get_alive_characters(as_list=True)):
                average_hype = sum_of_hypes / total_characters_in_region
                zone_weight = 0

            # Usual case
            elif total_characters_in_region > 0 and sum_of_hypes > 0:
                average_hype = sum_of_hypes / total_characters_in_region
                zone_weight = 1 / average_hype

            # If no hype, the weight is the number of characters in the zone (which is usually a low enough number for the weight to be very high)
            elif total_characters_in_region > 0:
                average_hype = sum_of_hypes / total_characters_in_region
                zone_weight = total_characters_in_region

            # If no character, set everything to 0
            else:
                average_hype = 0
                zone_weight = 0

            region_weights[region] = zone_weight
            self.save_message(
                "🔥🔥 Region {region} has {total_characters_in_hazard_zone} characters with an average hype of {average_hype:.2f} (weight = {zone_weight:.2f})",
                fmt={
                    "region": region,
                    "total_characters_in_hazard_zone": total_characters_in_region,
                    "average_hype": average_hype,
                    "zone_weight": zone_weight,
                },
                channel="debug",
            )

        # Abort if no valid hazard zone is found
        if sum(list(region_weights.values())) == 0:
            self.save_message(
                "🔥🔥 No valid hazard zone found",
                channel="debug",
            )
            return None

        # Return a random region based on the weights
        chosen_region = random.choices(
            list(region_weights.keys()),
            list(region_weights.values()),
        )[0]
        self.save_message(
            "🔥🔥 Chosen hazard zone: {chosen_region}",
            fmt={"chosen_region": chosen_region},
            channel="debug",
        )
        return chosen_region


    def __resolve_actions(self, characters_subset: list[Character] | None = None) -> None:
        """
        Once every character has chosen an action, the game will make them happen.
        Hunt actions are high priority and will be resolved first. Characters that
        are attacked will not be able to act.
        """

        cells = list(itertools.product(range(-TERRAIN_RADIUS, TERRAIN_RADIUS + 1), repeat=2))
        random.shuffle(cells)
        for x, y in cells:

            # Get all characters in the cell
            characters_in_the_cell = self.__get_characters_in_cell((x, y))

            # If using a subset, filter the characters
            if characters_subset is not None:
                characters_in_the_cell = [c for c in characters_in_the_cell if c in characters_subset]

            # Define random battles, useful for later
            hunting_characters = [character for character in characters_in_the_cell if character.get_action() == "hunt"]
            attacks: dict[Character, Character] = {}
            for attacker in hunting_characters:

                    # Each person in the same cell as the attacker has a chance
                    # to be attacked. But each potential target has a chance to
                    # not be detected by the attacker, based on the visibility
                    # of the cell.
                    potential_victims = [
                        c for c in characters_in_the_cell
                        if c != attacker
                        and c.get_action() != "hide"
                        and random_bool(self.map_.cells[(x, y)].visibility_proba)
                    ]
                    if len(potential_victims) > 0:
                        attacked = random.choice(potential_victims)
                        attacks[attacker] = attacked
                    else:
                        self.save_message(
                            "🔪❌ You found nobody nearby",
                            channel=attacker.name,
                        )
                        self.save_message(
                            "🔪❌ {attacker} found no one to attack",
                            fmt={"attacker": attacker.name},
                            channel="debug",
                        )


            # Start with non hunting characters
            non_hunting_characters = [character for character in characters_in_the_cell if character.get_action() != "hunt"]
            for character in non_hunting_characters:

                # Gather
                if character.get_action() == "gather":
                    character.gather()

                # Hide
                if character.get_action() == "hide":
                    character.hide()

                # Rest (if not attacked)
                if character.get_action() == "rest" and character not in attacks.values():
                    character.rest()

            # End with hunts: resolve attacks
            for attacker, attacked in attacks.items():

                # Check that both characters are still alive
                if attacker.alive and attacked.alive:

                    # Check for probability of success
                    success_proba = HUNT_SUCCESS_PROBABILITY
                    if self.time == "night":
                        success_proba *= NIGHT_PROBABILITY_FACTOR

                    # Attack if everything is fine
                    if random_bool(success_proba):
                        attacker.attack(attacked)

                    # If the attack failed
                    else:
                        self.save_message(
                            "🔪❌ You tried to attack {attacked}, but they escaped your assault",
                            fmt={"attacked": attacked.name},
                            channel=attacker.name,
                        )
                        self.save_message(
                            "🔪❌ {attacker} tried to attack you, but you barely escaped",
                            fmt={"attacker": attacker.name},
                            channel=attacked.name,
                        )
                        self.save_message(
                            "🔪❌ {attacker} tried to attack {attacked}, but they escaped",
                            fmt={"attacker": attacker.name, "attacked": attacked.name},
                            channel="debug",
                        )

                # If one of the characters is dead during the resolve, skip.
                # More precisely: if the attacked died (and thus if the
                # attacker is still alive), simply state that nobody was found.
                elif attacker.alive:
                    self.save_message(
                        "🔪❌ You found nobody nearby",
                        channel=attacker.name,
                    )
                    self.save_message(
                        "🔪❌ {attacker} wanted to attack {attacked}, but they died in the meantime",
                        fmt={"attacker": attacker.name, "attacked": attacked.name},
                        channel="debug",
                    )

                # If the attacker died, simply skip.
                else:
                    pass

            # If character had originally chosen to rest but was attacked, they
            # will not be able to rest
            for attacked in characters_in_the_cell:
                if attacked.get_action() == "rest" and attacked in attacks.values() and attacked.alive:
                    self.save_message(
                        "🛌🔪 Because of the assault, you couldn't get a wink of sleep",
                        channel=attacked.name,
                    )
                    self.save_message(
                        "🛌🔪 {attacked} couldn't rest because of the assault",
                        fmt={"attacked": attacked.name},
                        channel="debug",
                    )


    def __resolve_hazard(self, hazard_region: Literal["north", "south", "east", "west"]) -> None:
        """
        During the game, events can happen. A band along one edge of the arena
        becomes dangerous at night, and characters randomly move. The ones who
        do not move out of the dangerous zone will be killed. Note that the
        event will focus regions where tributes have the lowest average hype.
        """

        characters_in_hazard_region = self.__get_characters_in_region(region=hazard_region, width=EVENT_REGION_WIDTH)

        for character in characters_in_hazard_region:
            self.save_message("🔥🔥 A deadly event is occurring", channel=character.name)
        self.save_message(
            "🔥🔥 Deadly zone is occurring {hazard_region}",
            fmt={"hazard_region": hazard_region},
            channel="debug",
        )
        # TODO: put the following back
        # self.save_message(f"🔥🔥 {len(characters_in_hazard_zone)} trapped characters: {', '.join([c.name for c in total_characters_in_hazard_zone])}", channel="debug")

        # Each character moves in a random direction (TODO: the character can chose)
        for character in characters_in_hazard_region:
            potential_directions = []
            if character.position[0] > -TERRAIN_RADIUS:
                potential_directions.append("go west")
            if character.position[0] < TERRAIN_RADIUS:
                potential_directions.append("go east")
            if character.position[1] > -TERRAIN_RADIUS:
                potential_directions.append("go south")
            if character.position[1] < TERRAIN_RADIUS:
                potential_directions.append("go north")
            direction = random.choice(potential_directions)
            self.save_message(
                "🔥🔥 You tried fleeing to the {direction}",
                fmt={"direction": direction.replace("go ", "")},
                channel=character.name,
            )
            self.save_message(
                "🔥🔥 {character} tried fleeing to the {direction}",
                fmt={"character": character.name, "direction": direction.replace("go ", "")},
                channel="debug",
            )
            character.move(direction, silent=True)

        # Kill characters that are still in the hazard zone
        for character in characters_in_hazard_region:
            if character.position in self.__get_cells_in_region(hazard_region, width=EVENT_REGION_WIDTH):
                character.alive = False
                character.statistics["cause_of_death"] = "hazard"
                self.save_message(
                    "💀🔥 You did not manage to escape the danger",
                    channel=character.name,
                )
                self.save_message(
                    "💀💀 {character} died",
                    fmt={"character": character.name},
                    channel="public",
                    anti_channels=[character.name]
                )
                self.save_message(
                    "💀🔥 {character} did not manage to escape the danger",
                    fmt={"character": character.name},
                    channel="debug"
                )
                for channel in [c.name for c in self.__characters if c != character]:
                    self.save_message(
                        "💀💀 A tribute has fallen",
                        channel=channel,
                    )
            else:
                if random_bool(1-EVENT_FLEE_PROBABILITY):
                    character.alive = False
                    character.statistics["cause_of_death"] = "hazard"
                    self.save_message(
                        "💀🔥 You stumbled trying to escape the danger",
                        channel=character.name,
                    )
                    self.save_message(
                        "💀💀 {character} died",
                        fmt={"character": character.name},
                        channel="public",
                        anti_channels=[character.name],
                    )
                    self.save_message(
                        "💀🔥 {character} stumbled trying to escape the danger",
                        fmt={"character": character.name},
                        channel="debug",
                    )
                else:
                    self.save_message(
                        "🔥✅ You barely escaped the hazard zone",
                        channel=character.name,
                    )
                    self.save_message(
                        "🔥✅ {character} barely escaped the hazard zone",
                        fmt={"character": character.name},
                        channel="debug",
                    )


    def __show_time_and_day(self) -> str:

        if self.phase == "move":
            prefix = "Start of "
        else:
            prefix = ""
        if self.time == "day":
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message(
                    "🌞🌞 {prefix}Day {day}",
                    fmt={"prefix": prefix, "day": self.day},
                    channel=channel,
                    emphasis=True,
                )
        else:
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message(
                    "🌙🌙 {prefix}Night {day}",
                    fmt={"prefix": prefix, "day": self.day},
                    channel=channel,
                    emphasis=True,
                )


    def __pass_time(self):
        """
        The game will advance time by one unit and make characters evolve.
        """
        # Save message of the time change
        if len(self.public_messages) == 1:
            self.save_message("All is calm... too calm...", channel="public")
        if self.time == "day":
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message("🌞🌙 The sun sets...", channel=channel, emphasis=True)
        else:
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message("🌙🌞 The sun rises...", channel=channel, emphasis=True)
            self.day += 1

        # Make characters evolve
        for character in self.get_alive_characters():
            character.evolve(self.time)

        if self.time == "day":
            self.time = "night"
        else:
            self.time = "day"

        # Announce deaths (only at end of day)
        if self.time == "night":
            new_deaths = [character for character in self.__characters if not character.alive and character not in self.__announced_dead_characters]
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                if len(new_deaths) > 0:
                    self.save_message("💀🫡 The fallen:", channel=channel, emphasis=True)
                    for character in new_deaths:
                        self.save_message(
                            "- {character}",
                            fmt={"character": character.name},
                            channel=channel,
                        )
                        self.__announced_dead_characters.append(character)

            # Announce the remaining tributes
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                if channel == "debug":
                    self.save_message("⚔️⚔️ The standing:", channel="debug", emphasis=True)
                    for character in self.get_alive_characters():
                        self.save_message(
                            "- {character}",
                            fmt={"character": character.name},
                            channel="debug",
                        )
                else:
                    self.save_message(
                        "⚔️⚔️ {number} tributes remain standing",
                        fmt={"number": len(self.get_alive_characters(as_list=True))},
                        channel=channel,
                        emphasis=True,
                    )

            # Choose where tonight's disaster will strike, and warn everybody
            # so they can get away from it during the night's movement
            if len(self.get_alive_characters(as_list=True)) > 1 and random_bool(EVENT_PROBABILITY):
                self.hazard_region = self.__get_lowest_hype_region(width=EVENT_REGION_WIDTH)
            if self.hazard_region is not None:
                for channel in ["public", "debug"] + [c.name for c in self.get_alive_characters()]:
                    self.save_message(
                        "🔥⚠️ The Gamemakers have announced that the {region} edge of the arena will be deadly tonight",
                        fmt={"region": self.hazard_region},
                        channel=channel,
                        emphasis=True,
                    )
