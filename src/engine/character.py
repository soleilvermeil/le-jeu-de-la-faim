from typing import TYPE_CHECKING, Literal
from .constants import *
from .bag import Bag
from .weapon import Weapon
from ..shared.utils import *


if TYPE_CHECKING:
    from game import Game


class Character:
    def __init__(self, name: str):
        self.name: str = name
        self.health: int = MAX_HEALTH
        self.mental: int = MAX_MENTAL
        self.energy: int = MAX_ENERGY
        self.hunger: int = MAX_HUNGER
        self.thirst: int = MAX_THIRST
        self.hype: int = 0
        self.position: tuple[int] = (0, 0)
        self.__current_action: str = "none"
        self.__rested: bool = False
        self.current_spotted_characters: int = 0
        # Names of the tributes this character noticed in their cell at the
        # start of the action phase, and the one they chose to hunt, if any
        self.spotted: list[str] = []
        self.hunt_target: str | None = None
        # Directions ("go north"...) in which this character heard someone at
        # the start of the movement phase
        self.heard: list[str] = []
        # Alliances: the current ally, the tribute who offered an alliance
        # (and may be accepted during the next action phase), and the target
        # of this turn's social action ("ally <name>" or "accept <name>")
        self.ally: str | None = None
        self.alliance_offer_from: str | None = None
        self.social_target: str | None = None
        self.bag: Bag = Bag()
        self.alive: bool = True
        self.statistics: dict = {
            "kills": 0,
            "gifts_received": 0,
            "position_history": [self.position],
            "cause_of_death": "",
            "killed_by": "",             # Name of the killer, if killed
            "killed_with": "",           # Their weapon
            "death_action": "",          # What the character was doing
            "death_day": None,
            "death_time": "",
            "place": None,               # Final rank, 1 for the winner
            "timeline": [],              # (day, time, text) key moments
        }
        self.__game: "Game" = None
        self.visited_cells: list[tuple[int]] = [(0, 0)]


    def set_game(self, game: "Game") -> None:
        self.__game = game


    def get_action(self) -> str:
        return self.__current_action


    def __repr__(self) -> str:
        return self.name


    def get_state(self) -> dict[str, Any]:
        """
        Returns a flat dictionary (i.e. all values are either strings,
        integers, floats or booleans) representing the character.
        """
        best_weapon = self.get_best_weapon()
        return {
            "alive": self.alive, #
            "health": self.health,
            "mental": self.mental,
            "energy": self.energy,
            "hunger": self.hunger,
            "thirst": self.thirst,
            "hype": self.hype,
            "current_action": self.__current_action,
            "current_spotted_characters": self.current_spotted_characters,
            "x": self.position[0],
            "y": self.position[1],
            "bag_food": self.bag.food,
            "bag_water": self.bag.water,
            "bag_best_weapon_name": best_weapon.name,
            "bag_best_weapon_damage": best_weapon.damage,
            "bag_weapons_count": len(self.bag.weapons),
            "stats_kills": self.statistics["kills"],
            "stats_gifts_received": self.statistics["gifts_received"],
            "stats_cause_of_death": self.statistics["cause_of_death"],
            "ally": self.ally or "",
            "alliance_offer_from": self.alliance_offer_from or "",
        }


    def show(self) -> str:
        """
        Returns a string representation of the character, often used to show
        the character's state to their character.
        """
        result = ""
        result += f"Name: {self.name}" + "\n"
        result += progress_bar(label="Health", value=self.health, max_value=MAX_HEALTH) + "\n"
        result += progress_bar(label="Mental", value=self.mental, max_value=MAX_MENTAL) + "\n"
        result += progress_bar(label="Energy", value=self.energy, max_value=MAX_ENERGY) + "\n"
        result += progress_bar(label="Hunger", value=self.hunger, max_value=MAX_HUNGER) + "\n"
        result += progress_bar(label="Thirst", value=self.thirst, max_value=MAX_THIRST) + "\n"
        result += progress_bar(label="Hype  ", value=self.hype  , max_value=MAX_HYPE  ) + "\n"
        result += self.bag.show() + "\n"
        return result[:-1]


    def turns_left_without(self, need: Literal["water", "food"]) -> int:
        """
        Number of turns (half-days) the character can still get through
        without finding any more of `need`, counting what is in the bag. When
        this reaches 0, the character dies at the end of the current turn
        unless they find some. Mirrors the rules in `evolve`.
        """
        in_bag = self.bag.water if need == "water" else self.bag.food
        meter = self.thirst if need == "water" else self.hunger
        maximum = MAX_THIRST if need == "water" else MAX_HUNGER
        return in_bag + maximum if in_bag > 0 else meter


    def nights_left_without_sleep(self) -> int:
        """
        Number of nights the character can still skip resting before the lack
        of sleep kills them. Mirrors the rules in `evolve`.
        """
        return self.energy + self.mental


    def status(self) -> str:
        """
        Returns the status panel shown to the player before each decision:
        their vitals, how long they can last, their bag and their sponsors.
        """
        def bar(label: str, value: int, max_value: int) -> str:
            return progress_bar(label=f"{label:<8}", value=value, max_value=max_value, end="")

        def lasting(turns: int, need: str) -> str:
            if turns == 0:
                return f"⚠️ you die at the end of this turn without {need}"
            if turns == 1:
                return f"⚠️ 1 more turn without {need}"
            return f"{turns} more turns without {need}"

        water_left = self.turns_left_without("water")
        food_left = self.turns_left_without("food")
        nights_left = self.nights_left_without_sleep()
        weapon = self.get_best_weapon()
        gift_chance = self.hype / MAX_HYPE

        lines = [
            f"❤️  {bar('Health', self.health, MAX_HEALTH)}",
            f"💧 {bar('Thirst', self.thirst, MAX_THIRST)}  {self.bag.water} water in bag · {lasting(water_left, 'water')}",
            f"🍒 {bar('Hunger', self.hunger, MAX_HUNGER)}  {self.bag.food} food in bag · {lasting(food_left, 'food')}",
            f"🛌 {bar('Energy', self.energy, MAX_ENERGY)}  " + (
                "⚠️ rest tonight or you die" if nights_left == 0 else
                f"can skip {nights_left} more night{'s' if nights_left > 1 else ''} of rest"
            ),
            f"🧠 {bar('Mind', self.mental, MAX_MENTAL)}",
            f"🎉 {bar('Hype', self.hype, MAX_HYPE)}  {gift_chance:.0%} chance of a sponsor gift this turn"
            + (" (a big one!)" if self.hype >= GIFT_BIG_HYPE else f", big gifts from {GIFT_BIG_HYPE} hype"),
            f"🔪 Weapon: {weapon.name} ({weapon.damage} damage)",
        ]
        return "\n".join(lines)


    def move(self, direction: Literal["stay", "go north", "go south", "go west", "go east"], silent: bool = False) -> None:

        # Move accordingly
        # Move accordingly. Moving out of the open arena (past its edge, or
        # into a part that has closed) does nothing.
        x, y = self.position
        if direction in DIRECTIONS:
            dx, dy = DIRECTIONS[direction]
            if self.__game.is_open((x + dx, y + dy)):
                x, y = x + dx, y + dy
        if self.position != (x, y):
            biome = self.__game.map_.cells[(x, y)].name.replace("|", " ")
            icon = self.__game.map_.cells[(x, y)].icon
            self.__game.save_message(
                "🚶{icon} {character} moved from ({coords1}) to ({coords2}), and is now {biome}",
                fmt={
                    "icon": icon,
                    "character": self.name,
                    "coords1": coords(self.position),
                    "coords2": coords(x, y),
                    "biome": biome,
                },
                channel="debug",
            )
        else:
            self.__game.save_message(
                "🚶❎ {character} decided to stay ({coords1})",
                fmt={"character": self.name, "coords1": coords(self.position)},
                channel="debug",
            )
        self.position = (x, y)

        # Update the statistics
        self.statistics["position_history"].append(self.position)

        # If the visited cell is new, add it to the list
        if self.position not in self.visited_cells:
            self.visited_cells.append(self.position)

        # If the character was moving, inform them of the current cell
        if direction != "stay":
            cell = self.__game.map_.cells[self.position]
            if not silent:
                self.__game.save_message(
                    "🚶{icon} You are now {biome}",
                    fmt={
                        "icon": cell.icon,
                        "biome": cell.name.replace("|", " "),
                    },
                    channel=self.name,
                )


    def log(self, text: str) -> None:
        """
        Adds a key moment to the character's timeline, shown in their
        end-of-game summary.
        """
        self.statistics["timeline"].append((self.__game.day, self.__game.time, text))


    def act(self, action: str) -> None:

        # Check if the character's action is valid, and print a message to the
        # character's channel if it is
        # A hunt can name its target: "hunt <name>"
        self.hunt_target = None
        self.social_target = None
        if action.startswith("ally "):
            self.social_target = action.removeprefix("ally ")
            action = "ally"
            self.__game.save_message("🤝🤝 You decided to offer {target} an alliance...", fmt={"target": self.social_target}, channel=self.name, emphasis=True)
            self.__game.save_message("🤝🤝 {character} decided to offer {target} an alliance...", fmt={"character": self.name, "target": self.social_target}, channel="debug")
        elif action.startswith("accept "):
            self.social_target = action.removeprefix("accept ")
            action = "accept"
            self.__game.save_message("🤝✅ You decided to accept {target}'s alliance...", fmt={"target": self.social_target}, channel=self.name, emphasis=True)
            self.__game.save_message("🤝✅ {character} decided to accept {target}'s alliance...", fmt={"character": self.name, "target": self.social_target}, channel="debug")
        elif action.startswith("hunt "):
            self.hunt_target = action.removeprefix("hunt ")
            action = "hunt"
            self.__game.save_message("🔪🎯 You decided to hunt {target}...", fmt={"target": self.hunt_target}, channel=self.name, emphasis=True)
            self.__game.save_message("🔪🎯 {character} decided to hunt {target}...", fmt={"character": self.name, "target": self.hunt_target}, channel="debug")
        elif action == "hunt":
            self.__game.save_message("🔪🔪 You decided to hunt...", channel=self.name, emphasis=True)
            self.__game.save_message("🔪🔪 {character} decided to hunt...", fmt={"character": self.name}, channel="debug")
        elif action == "gather":
            self.__game.save_message("🌾🌾 You decided to gather resources...", channel=self.name, emphasis=True)
            self.__game.save_message("🌾🌾 {character} decided to gather resources...", fmt={"character": self.name}, channel="debug")
        elif action == "hide":
            self.__game.save_message("👻👻 You decided to hide...", channel=self.name, emphasis=True)
            self.__game.save_message("👻👻 {character} decided to hide...", fmt={"character": self.name}, channel="debug")
        elif action == "rest":
            self.__game.save_message("🛌🛌 You decided to rest...", channel=self.name, emphasis=True)
            self.__game.save_message("🛌🛌 {character} decided to rest...", fmt={"character": self.name}, channel="debug")
        elif action == "run away":
            self.__game.save_message("🔪🌲 You decided to run away from the cornucopia...", channel=self.name, emphasis=True)
            self.__game.save_message("🔪🌲 {character} decided to run away from the cornucopia...", fmt={"character": self.name}, channel="debug")
        elif action == "grab a bag":
            self.__game.save_message("🎒🎒 You decided to grab a supply bag at the edge of the cornucopia...", channel=self.name, emphasis=True)
            self.__game.save_message("🎒🎒 {character} decided to grab a supply bag...", fmt={"character": self.name}, channel="debug")
        elif action == "run towards":
            self.__game.save_message("🔪🩸 You decided to run towards the cornucopia...", channel=self.name, emphasis=True)
            self.__game.save_message("🔪🩸 {character} decided to run towards the cornucopia...", fmt={"character": self.name}, channel="debug")
        elif action == "go north":
            self.__game.save_message("🚶⬆️ You decided to go north...", channel=self.name, emphasis=True)
            self.__game.save_message("🚶⬆️ {character} decided to go north...", fmt={"character": self.name}, channel="debug")
        elif action == "go south":
            self.__game.save_message("🚶⬇️ You decided to go south...", channel=self.name, emphasis=True)
            self.__game.save_message("🚶⬇️ {character} decided to go south...", fmt={"character": self.name}, channel="debug")
        elif action == "go west":
            self.__game.save_message("🚶⬅️ You decided to go west...", channel=self.name, emphasis=True)
            self.__game.save_message("🚶⬅️ {character} decided to go west...", fmt={"character": self.name}, channel="debug")
        elif action == "go east":
            self.__game.save_message("🚶➡️ You decided to go east...", channel=self.name, emphasis=True)
            self.__game.save_message("🚶➡️ {character} decided to go east...", fmt={"character": self.name}, channel="debug")
        elif action == "stay":
            self.__game.save_message("🚶❎ You decided to stay...", channel=self.name, emphasis=True)
            self.__game.save_message("🚶❎ {character} decided to stay...", fmt={"character": self.name}, channel="debug")
        else:
            raise ValueError(f"Unknown action: {action}")

        # Update the character's action
        self.__current_action = action


    def get_best_weapon(self) -> Weapon:
        """
        Returns the best weapon in the character's bag. If the character has no
        weapon, returns a weapon called "bare hands" with a damage of 1.
        """
        if len(self.bag.weapons) == 0:
            return Weapon("bare hands", 1)
        else:
            return max(self.bag.weapons, key=lambda w: w.damage)


    def change_hype(self, value: int, show: bool = True) -> None:
        """
        Changes the hype of the character by the given value, and prints a
        message to the character's channel if the hype is high enough and
        `show` is True.
        """
        # If `show` is True, print a message to the character's channel
        if value / MAX_HYPE >= 0.3 and show:
            self.__game.save_message("🎉✅ Sponsors loved that", channel=self.name)
        elif value / MAX_HYPE >= 0.2 and show:
            self.__game.save_message("🎉✅ Sponsors liked that", channel=self.name)
        elif value / MAX_HYPE >= 0.1 and show:
            self.__game.save_message("🎉✅ Sponsors appreciated that", channel=self.name)
        elif value / MAX_HYPE <= -0.3 and show:
            self.__game.save_message("🎉❌ Sponsors hated that", channel=self.name)
        elif value / MAX_HYPE <= -0.2 and show:
            self.__game.save_message("🎉❌ Sponsors disliked that", channel=self.name)
        elif value / MAX_HYPE <= -0.1 and show:
            self.__game.save_message("🎉❌ Sponsors were annoyed by that", channel=self.name)

        # Change the hype
        self.hype = min(max(0, self.hype + value), MAX_HYPE)

        # Print a debug message
        if value > 0:
            self.__game.save_message("🎉✅ Hype for {character} increased by {hype}".format(character=self.name, hype=value), channel="debug")
        elif value < 0:
            self.__game.save_message("🎉❌ Hype for {character} decreased by {hype}".format(character=self.name, hype=abs(value)), channel="debug")


    def loot(self, dead_character: "Character") -> None:
        """
        Loot the body of a dead character. Note that this does NOT include the
        hype of the dead character.
        """
        # Print the looting messages to the stealing character's channel
        self.__game.save_message("💰💰 You have looted {attacked_character}'s body".format(attacked_character=dead_character.name), channel=self.name)
        self.__game.save_message("💰🍒 Received {food} food".format(food=dead_character.bag.food), channel=self.name)
        self.__game.save_message("💰💧 Received {water} water".format(water=dead_character.bag.water), channel=self.name)
        if len(dead_character.bag.weapons) > 0:
            self.__game.save_message("💰🔪 Received {weapons}".format(weapons=", ".join([w.name for w in dead_character.bag.weapons])), channel=self.name)

        # Print the looting messages to the debug channel
        self.__game.save_message("💰💰 {attacking_character} has looted {attacked_character}'s body".format(attacking_character=self.name, attacked_character=dead_character.name), channel="debug")
        self.__game.save_message("💰🍒 {attacking_character} has looted {food} food".format(attacking_character=self.name, food=dead_character.bag.food), channel="debug")
        self.__game.save_message("💰💧 {attacking_character} has looted {water} water".format(attacking_character=self.name, water=dead_character.bag.water), channel="debug")
        if len(dead_character.bag.weapons) > 0:
            self.__game.save_message("💰🔪 {attacking_character} has looted {weapons}".format(attacking_character=self.name, weapons=", ".join([w.name for w in dead_character.bag.weapons])), channel="debug")

        # Transfer the resources
        self.bag.steal(dead_character.bag)

    def __be_attacked(self, other: "Character", multiplier: int = 1) -> None:
        """
        Inflict damage to the character when they are attacked by another
        character. NOTE: This method should only be called by the `attack`
        method.
        """
        damage = other.get_best_weapon().damage * multiplier
        if self.__current_action in ["hunt", "ally", "accept"]:
            damage *= 1
        elif self.__current_action == "gather":
            damage *= 2
        elif self.__current_action == "rest":
            damage *= 4
        elif self.__current_action in ["run away", "grab a bag"]:  # Only during the first turn
            damage *= 2
        else:
            raise ValueError(f"Characters should not be able to be attacked while doing '{self.__current_action}'")
        self.health = max(self.health - damage, 0)
        self.log(f"{other.name} hit you with {other.get_best_weapon().name} for {damage} damage, while you were doing '{self.__current_action}'")
        self.__game.save_message(
            "🔪🤕 {attacking_character} inflicted you {damage} damage ({current_health}/{max_health} HP left)",
            fmt={"attacking_character": other.name, "damage": damage, "current_health": self.health, "max_health": MAX_HEALTH},
            channel=self.name,
        )
        self.__game.save_message(
            "🔪🤕 You inflicted {damage} damage to {attacked_character}",
            fmt={"attacked_character": self.name, "damage": damage},
            channel=other.name,
        )
        self.__game.save_message(
            "🔪🤕 {attacked_character} took {damage} damage ({current_health}/{max_health} HP left)",
            fmt={"attacked_character": self.name, "damage": damage, "current_health": self.health, "max_health": MAX_HEALTH},
            channel="debug",
        )

        # Check if dead
        if self.health <= 0:
            self.alive = False
            self.statistics["cause_of_death"] = "killed"
            self.statistics["killed_by"] = other.name
            self.statistics["killed_with"] = other.get_best_weapon().name
            self.statistics["death_action"] = self.__current_action
            self.__game.save_message("💀🔪 You have been killed", channel=self.name)
            self.__game.save_message("💀🔪 You killed {attacked_character}".format(attacked_character=self.name), channel=other.name)
            self.__game.save_message("💀🔪 {attacked_character} has been killed".format(attacked_character=self.name), channel="public", anti_channels=[self.name, other.name])
            self.__game.save_message("💀🔪 {attacked_character} has been killed by {attacking_character}".format(attacked_character=self.name, attacking_character=other.name), channel="debug")
            for channel in [c.name for c in self.__game.get_alive_characters() if c != other]:
                self.__game.save_message("💀💀 A tribute has fallen", channel=channel)

        # If still alive, gain some hype
        else:
            self.change_hype(HYPE_WHEN_ATTACKED)

    def attack(self, other: "Character", multiplier: int = 1) -> None:
        """
        Attack another character. `multiplier` multiplies the damage on top
        of the usual multipliers (used for betrayals).
        """
        # Print the attack messages to the corresponding channels
        self.__game.save_message(
            "🔪😈 You have attacked {attacked} with {weapon}",
            fmt={"attacked": other.name, "weapon": self.get_best_weapon().name},
            channel=self.name,
        )
        self.__game.save_message(
            "🔪😈 You have been attacked by {attacking} with {weapon}",
            fmt={"attacking": self.name, "weapon": self.get_best_weapon().name},
            channel=other.name,
        )
        self.__game.save_message(
            "🔪😈 {attacking} attacked {attacked} with {weapon}",
            fmt={"attacking": self.name, "attacked": other.name, "weapon": self.get_best_weapon().name},
            channel="debug",
        )

        # Call the `__be_attacked` method of the other character
        other.__be_attacked(self, multiplier=multiplier)

        # Gain some hype for attacking
        hype_gain = HYPE_WHEN_ATTACKING

        # Check if the other character is dead
        if not other.alive:

            # Update statistics
            self.statistics["kills"] += 1
            self.log(f"You killed {other.name}")

            # Get hype for the kill + the other character's hype
            hype_gain += HYPE_WHEN_KILLING + other.hype

            # Loot the body
            self.loot(other)

        # Transfer the hype
        self.change_hype(hype_gain)


    def gather(self) -> None:
        """
        Gather resources. On success, the character finds exactly the food
        and water yields of their cell, and may also find a weapon. Success
        is less likely at night.
        """
        cell = self.__game.map_.cells[self.position]

        # Compute the success rate
        success_proba = RESOURCE_GATHER_PROBA_WHILE_GATHERING
        if self.__game.time == "night":
            success_proba *= NIGHT_PROBABILITY_FACTOR

        # If the character succeeded to gather
        if random_bool(success_proba):

            # Food and water: always the cell's yields
            food, water = cell.food_yield, cell.water_yield
            self.bag.food += food
            self.bag.water += water
            found = [f"{food} food"] * (food > 0) + [f"{water} water"] * (water > 0)
            if found:
                self.__game.save_message("🌾✅ You found {found}", fmt={"found": smart_join(found)}, channel=self.name)
            else:
                self.__game.save_message("🌾❌ There is no food or water to find here", channel=self.name)
            self.__game.save_message("🌾✅ {character} gathered {food} food and {water} water".format(character=self.name, food=food, water=water), channel="debug")

            # Weapons: a separate, rarer find
            if random_bool(WEAPON_GATHER_PROBA_WHILE_GATHERING * cell.weapon_proba_multiplier):
                if random_bool(cell.dangerous_weapon_proba):
                    weapon_tuple: tuple = random.choice(WEAPONS)
                else:
                    weapon_tuple: tuple = random.choice(NATURE_WEAPONS)
                weapon = Weapon(name=weapon_tuple[0], damage=weapon_tuple[1])
                self.bag.add_weapon(weapon)
                self.__game.save_message("🌾🔪 You found {weapon}".format(weapon=weapon.name), channel=self.name)
                self.log(f"You found {weapon.name} ({weapon.damage} damage)")
                self.__game.save_message("🌾🔪 {character} found {weapon}".format(character=self.name, weapon=weapon.name), channel="debug")

        # If the character failed to gather
        else:
            self.__game.save_message("🌾❌ You failed to gather", channel=self.name)
            self.__game.save_message("🌾❌ {character} failed to gather".format(character=self.name), channel="debug")

        # Change the hype
        self.change_hype(HYPE_WHEN_GATHERING)


    def hide(self):
        """
        Hide. Nobody can attack the character, and they have a small chance
        of finding 1 food or 1 water (among what the cell offers), or a
        natural weapon. The time of day does not matter.
        """
        cell = self.__game.map_.cells[self.position]

        # If the character found something
        if random_bool(RESOURCE_GATHER_PROBA_WHILE_HIDING):

            # A natural weapon
            if random_bool(WEAPON_GATHER_PROBA_WHILE_HIDING * cell.weapon_proba_multiplier):
                weapon_tuple = random.choice(NATURE_WEAPONS)
                weapon: Weapon = Weapon(name=weapon_tuple[0], damage=weapon_tuple[1])
                self.bag.add_weapon(weapon)
                self.__game.save_message("👻🔪 You found {weapon} while hiding".format(weapon=weapon.name), channel=self.name)
                self.__game.save_message("👻🔪 {character} found {weapon} while hiding".format(character=self.name, weapon=weapon.name), channel="debug")

            # Or 1 food or 1 water, if the cell has any
            else:
                available = ["food"] * (cell.food_yield > 0) + ["water"] * (cell.water_yield > 0)
                if available:
                    found = random.choice(available)
                    if found == "food":
                        self.bag.food += 1
                        self.__game.save_message("👻🍒 You found some food while hiding", channel=self.name)
                    else:
                        self.bag.water += 1
                        self.__game.save_message("👻💧 You found some water while hiding", channel=self.name)
                    self.__game.save_message("👻✅ {character} found 1 {found} while hiding".format(character=self.name, found=found), channel="debug")

        # If the character found nothing
        else:
            self.__game.save_message("👻❌ {character} didn't find anything while hiding".format(character=self.name), channel="debug")

        # Change the hype
        self.change_hype(HYPE_WHEN_HIDING)


    def rest(self) -> None:
        """
        Rest. The character regains some energy. NOTE: this method should only
        be called if the character is not attacked during the resolve.
        """
        # Remember that the rest was completed. Choosing to rest is not enough:
        # a hunt or a disaster can cancel it before this method runs.
        self.__rested = True

        # Add energy
        self.energy = min(self.energy + 1, MAX_ENERGY)

        # Change the hype
        self.change_hype(HYPE_WHEN_RESTING)


    def most_needed_gift(self) -> Literal["water", "food", "medicine", "weapon"] | None:
        """
        Returns what a sponsor gift should be: what the character lacks the
        most, comparing how close each need is to running out. Returns None if
        the character lacks nothing.
        """
        shortages = {
            "water": self.turns_left_without("water") / MAX_THIRST,
            "food": self.turns_left_without("food") / MAX_HUNGER,
            "medicine": self.health / MAX_HEALTH,
            "weapon": 0.7 if self.get_best_weapon().damage < 3 else 1.0,
        }
        gift, shortage = min(shortages.items(), key=lambda item: item[1])
        return gift if shortage < 1 else None


    def __receive_gift(self) -> None:
        """
        Receive a sponsor gift: what the character needs most, in a bigger
        version if their hype is high enough. A gift costs some hype.
        """
        gift = self.most_needed_gift()
        if gift is None:
            self.__game.save_message("🎁❎ Your sponsors wanted to send you a gift, but you lack nothing", channel=self.name)
            self.__game.save_message("🎁❎ {character} lacks nothing, so no gift was sent".format(character=self.name), channel="debug")
            return

        big = self.hype >= GIFT_BIG_HYPE
        size = 1 if big else 0
        adjective = "a big" if big else "a"
        self.__game.save_message("🎁🎉 An unknown sponsor sent {adjective} gift to {character}".format(adjective=adjective, character=self.name), channel="public")
        self.__game.save_message("🎁🎉 An unknown sponsor sent {adjective} gift to {character} (proba = {proba:.0%})".format(adjective=adjective, character=self.name, proba=self.hype / MAX_HYPE), channel="debug")

        if gift == "water":
            self.bag.water += GIFT_WATER[size]
            content = f"{GIFT_WATER[size]} water"
        elif gift == "food":
            self.bag.food += GIFT_FOOD[size]
            content = f"{GIFT_FOOD[size]} food"
        elif gift == "medicine":
            healed = min(self.health + GIFT_HEALTH[size], MAX_HEALTH) - self.health
            self.health += healed
            content = f"medicine (+{healed} health)"
        else:
            weapon_tuple = max(WEAPONS, key=lambda w: w[1]) if big else random.choice(WEAPONS)
            self.bag.add_weapon(Weapon(name=weapon_tuple[0], damage=weapon_tuple[1]))
            content = f"{weapon_tuple[0]} ({weapon_tuple[1]} damage)"
        self.__game.save_message("🎁✅ You received {content} from an unknown sponsor", fmt={"content": content}, channel=self.name)
        self.log(f"Sponsors sent you {content}")
        self.__game.log_event("gift", character=self.name, big=big)
        self.__game.save_message("🎁✅ {character} received {content}", fmt={"character": self.name, "content": content}, channel="debug")

        # The gift also restores some mental
        if self.mental < MAX_MENTAL:
            self.mental += 1
            self.__game.save_message("🎁❤️‍🩹 The gift made you feel a bit happier", channel=self.name)
            self.__game.save_message("🎁❤️‍🩹 {character} feels a bit happier thanks to the gift".format(character=self.name), channel="debug")

        # Update statistics, and pay for the gift
        self.statistics["gifts_received"] += 1
        self.hype = max(0, self.hype - GIFT_HYPE_COST)


    def evolve(self, time: Literal["day", "night"]) -> None:

        # Consume the rest flag now, so a cancelled rest cannot leak into the
        # next sun change if this method returns early.
        rested = self.__rested
        self.__rested = False

        # Hype: Each turn, a character might receive a gift if their hype is high enough
        if random_bool(self.hype / MAX_HYPE):
            self.__receive_gift()

        # Sponsors slowly lose interest in every tribute
        self.hype = max(0, self.hype - HYPE_DECAY_PER_TURN)

        # If the character is the last one alive, skip the evolution to avoid
        # having no winner at all. TODO: this is a temporary fix, because the
        # actor playing this character might wonder why their character does
        # not die, for example if they were starving previous turn.
        alive_characters = self.__game.get_alive_characters(as_list=True)
        if len(alive_characters) == 1:
            return

        # Thirst
        if self.bag.water >= 1:
            self.bag.water -= 1
            self.thirst = MAX_THIRST
            self.__game.save_message("💧✅ You drank some water", channel=self.name)
            self.__game.save_message("💧✅ {character} drinks water ({water} left)".format(character=self.name, water=self.bag.water), channel="debug")
        elif self.thirst > MAX_THIRST // 2:
            self.thirst -= 1
            self.__game.save_message("💧❌ You are slightly thirsty", channel=self.name)
            # self.__game.save_message("💧❌ {character} is thirsty and might die in {turns} turns".format(character=self.name, turns=self.thirst+1), channel="debug")
        elif self.thirst > 1:
            self.thirst -= 1
            self.__game.save_message("💧❌ You are thirsty", channel=self.name)
            self.__game.save_message("💧❌ {character} is thirsty and might die in {turns} turns".format(character=self.name, turns=self.thirst+1), channel="debug")
        elif self.thirst == 1:
            self.thirst -= 1
            self.__game.save_message("💧❌ You are dehydrated and will die next turn if you don't manage to find water", channel=self.name)
            self.__game.save_message("💧❌ {character} is dehydrated and might die next turn".format(character=self.name), channel="debug")
        else:
            self.alive = False
            self.statistics["cause_of_death"] = "thirst"
            self.__game.save_message("💀💧 You died of thirst", channel=self.name)
            self.__game.save_message("💀💧 {character} died of thirst".format(character=self.name), channel="public", anti_channels=self.name)
            self.__game.save_message("💀💧 {character} died of thirst".format(character=self.name), channel="debug")
            for channel in [c.name for c in self.__game.get_alive_characters()]:
                self.__game.save_message("💀💀 A tribute has fallen", channel=channel)
            return

        # Hunger
        if self.bag.food >= 1:
            self.bag.food -= 1
            self.hunger = MAX_HUNGER
            self.__game.save_message("🍒✅ You ate some food", channel=self.name)
            self.__game.save_message("🍒✅ {character} ate food ({food} left)".format(character=self.name, food=self.bag.food), channel="debug")
        elif self.hunger > MAX_HUNGER // 2:
            self.hunger -= 1
            self.__game.save_message("🍒❌ You are slightly hungry", channel=self.name)
            # self.__game.save_message("🍒❌ {character} is hungry and might die in {turns} turns".format(character=self.name, turns=self.hunger+1), channel="debug")
        elif self.hunger > 1:
            self.hunger -= 1
            self.__game.save_message("🍒❌ You are hungry", channel=self.name)
            self.__game.save_message("🍒❌ {character} is hungry and might die in {turns} turns".format(character=self.name, turns=self.hunger+1), channel="debug")
        elif self.hunger == 1:
            self.hunger -= 1
            self.__game.save_message("🍒❌ You are starving and will die next turn if you don't manage to find food", channel=self.name)
            self.__game.save_message("🍒❌ {character} is starving and might die next turn".format(character=self.name), channel="debug")
        else:
            self.alive = False
            self.statistics["cause_of_death"] = "hunger"
            self.__game.save_message("💀🍒 You died of hunger", channel=self.name)
            self.__game.save_message("💀🍒 {character} died of hunger".format(character=self.name), channel="public", anti_channels=[self.name])
            self.__game.save_message("💀🍒 {character} died of hunger".format(character=self.name), channel="debug")
            for channel in [c.name for c in self.__game.get_alive_characters()]:
                self.__game.save_message("💀💀 A tribute has fallen", channel=channel)
            return

        # Energy: if a character does not rest during the night, they will lose
        # 1 energy. If they have no energy, they will lose mental health
        # instead. During the day, energy does not change.
        if time == "night":
            if rested:
                self.__game.save_message("🛌✅ You have regained some energy", channel=self.name)
                self.__game.save_message("🛌✅ {character} has regained 1 energy".format(character=self.name), channel="debug")
            else:
                if self.energy > 1:
                    self.energy -= 1
                    self.__game.save_message("🛌❌ You are tired", channel=self.name)
                    self.__game.save_message("🛌❌ {character} is tired ({energy} energy left)", fmt={"character": self.name, "energy": self.energy}, channel="debug")
                elif self.energy == 1:
                    self.energy -= 1
                    self.__game.save_message("🛌❌ You are exhausted", channel=self.name)
                    self.__game.save_message("🛌❌ {character} is exhausted ({energy} energy left)", fmt={"character": self.name, "energy": self.energy}, channel="debug")
                elif self.mental > 1:
                    self.mental -= 1
                    self.__game.save_message("🛌❌ Your lack of sleep is driving you insane, and you should rest within {turns} turns".format(turns=self.mental+1), channel=self.name)
                    self.__game.save_message("🛌❌ {character}'s lack of sleep is driving them insane ({turns} turns before dying)".format(character=self.name, turns=self.mental+1), channel="debug")
                elif  self.mental == 1:
                    self.mental -= 1
                    self.__game.save_message("🛌❌ Your lack of sleep is driving you insane, and you should rest immediately", channel=self.name)
                    self.__game.save_message("🛌❌ {character}'s lack of sleep is driving them insane (last turns before dying)".format(character=self.name), channel="debug")
                else:
                    self.alive = False
                    self.statistics["cause_of_death"] = "madness"
                    self.__game.save_message("💀🧠 You killed yourself", channel=self.name)
                    self.__game.save_message("💀🧠 {character} killed themself".format(character=self.name), channel="public", anti_channels=[self.name])
                    self.__game.save_message("💀🧠 {character} killed themself".format(character=self.name), channel="debug")
                    for channel in [c.name for c in self.__game.get_alive_characters()]:
                        self.__game.save_message("💀💀 A tribute has fallen", channel=channel)
                    return

        # If a character has not moved for 3 turns, their position is revealed
        if len(self.statistics["position_history"]) > 3 and TERRAIN_RADIUS > 0:
            p_1 = self.statistics["position_history"][-1]
            p_2 = self.statistics["position_history"][-2]
            p_3 = self.statistics["position_history"][-3]
            if p_1 == p_2 == p_3:
                self.__game.save_message("👀👀 {character} has been spotted ({coords})".format(character=self.name, coords=coords(p_1)), channel="public")
                self.__game.save_message("👀👀 {character} has been spotted ({coords})".format(character=self.name, coords=coords(p_1)), channel="debug")

        # If a character has no health, they die (this should not happen)
        if self.health == 0 and self.alive:
            self.alive = False
            self.statistics["cause_of_death"] = "health"
            self.__game.save_message("💀💀 You died", channel=self.name)
            self.__game.save_message("💀💀 {character} died".format(character=self.name), channel="public", anti_channels=[self.name])
            self.__game.save_message("💀💀 {character} died for unknown reasons".format(character=self.name), channel="debug")
            return

        # Clears what the character noticed this turn
        self.current_spotted_characters = 0
        self.spotted = []
        self.hunt_target = None

        # Reset action (should be performed last)
        self.__current_action = "none"
