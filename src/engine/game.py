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

        # The edge of the arena where the next disaster will strike, at the
        # end of the current turn. It is chosen and announced when the turn
        # starts, so tributes can leave it during the movement phase.
        self.hazard_region: Literal["north", "south", "east", "west"] | None = None

        # Notable public events (gifts, alliances, betrayals), used by the
        # recap at sunset. Deaths are read from the characters' statistics.
        self.events: list[dict] = []
        self.__recapped_events: int = 0

        # The open part of the arena, as the outermost open coordinate on each
        # side. Every night, one side moves one cell inwards, until only the
        # Cornucopia remains.
        self.bounds: dict[str, int] = {
            "north": TERRAIN_RADIUS,
            "south": -TERRAIN_RADIUS,
            "east": TERRAIN_RADIUS,
            "west": -TERRAIN_RADIUS,
        }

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
                character.statistics["place"] = 1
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
                    "arena_bounds": dict(self.bounds),
                    "closing_side": self.hazard_region,
                    "danger_cells": self.get_danger_cells(),
                },
                "messages": self.public_messages,
            },
            "characters": {
                c.name: {
                    "name": c.name,
                    "state": c.get_state(),
                    "messages": self.private_messages[c.name],
                    "available_actions": [action for action, _ in self.__get_options(c)] if c.alive else [],
                    "spotted": list(c.spotted),
                    "heard": list(c.heard),
                    # The end-of-game summary, once the character's Games are
                    # over (dead, or last one standing)
                    "summary": self.get_summary(c) if not self.__headless and c.statistics["place"] is not None else "",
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
                ("run towards", "fight for a good weapon (3-5 damage); about 2 in 3 of those who try die"),
                ("grab a bag", f"snatch a supply bag ({BAG_FOOD} food, {BAG_WATER} water) at the edge; you may get hurt"),
                ("run away", "flee into the arena unarmed; you may get hurt on the way"),
            ]

        danger_cells = self.get_danger_cells()

        if self.phase == "move":
            options = []
            for action, (dx, dy) in DIRECTIONS.items():
                destination = (character.position[0] + dx, character.position[1] + dy)
                if not self.is_open(destination):
                    continue  # Edge of the arena, or a closed part of it
                if destination in character.visited_cells:
                    cell = self.map_.cells[destination]
                    description = f"{cell.noun} ({cell.yields})"
                else:
                    description = "unexplored"
                if action in character.heard:
                    description += " · 👂 you heard someone"
                if destination in danger_cells:
                    description += f" · 🔥 DEADLY {self.__burn_time().upper()}"
                options.append((action, description))
            here = "stay where you are"
            if character.position in danger_cells:
                here += f" · 🔥 DEADLY {self.__burn_time().upper()}"
            options.append(("stay", here))
            return options

        night = self.time == "night"
        hunt_chance = HUNT_SUCCESS_PROBABILITY * (NIGHT_PROBABILITY_FACTOR if night else 1)
        gather_chance = RESOURCE_GATHER_PROBA_WHILE_GATHERING * (NIGHT_PROBABILITY_FACTOR if night else 1)
        cell = self.map_.cells[character.position]
        options = []
        offerer = self.get_character(character.alliance_offer_from)
        if offerer is not None and offerer.alive and character.ally is None and offerer.ally is None:
            options.append((f"accept {offerer.name}", f"become {offerer.name}'s ally (they offered it)"))
        for name in character.spotted:
            if name == character.ally:
                options.append((f"hunt {name}", f"betray your ally {name}: a sure hit with {BETRAYAL_DAMAGE_MULTIPLIER}x damage; sponsors love it (+{HYPE_WHEN_BETRAYING} hype)"))
            else:
                options.append((f"hunt {name}", f"attack {name}, whom you spotted ({hunt_chance:.0%} to hit unless they hide); +{HYPE_WHEN_ATTACKING} hype per hit"))
        if character.ally is None:
            for name in character.spotted[:MAX_ALLIANCE_OFFERS_SHOWN]:
                options.append((f"ally {name}", f"offer {name} an alliance; they can accept during their next action"))
        options += [
            ("hunt", "search your cell for someone to attack" + (" (you spotted nobody)" if not character.spotted else "")),
            ("gather", f"find {cell.yields} here ({gather_chance:.0%} success), maybe a weapon; you take 2x damage if attacked"),
            ("rest", f"regain 1 energy; you take 4x damage if attacked; sponsors dislike it ({HYPE_WHEN_RESTING} hype)"),
            ("hide", f"nobody can attack you, but you rarely find anything; sponsors hate it ({HYPE_WHEN_HIDING} hype)"),
        ]
        return options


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
                f"{when} · {character.name}, you are {cell.location}" + (f" ({coords(character.position)})" if character.position != (0, 0) else ""),
                "",
                character.status(),
            ]

            ally = self.get_character(character.ally)
            if ally is not None:
                if ally.position == character.position:
                    where = "is here with you"
                else:
                    dx = ally.position[0] - character.position[0]
                    dy = ally.position[1] - character.position[1]
                    where = "is " + coords(dx, dy).replace(" of the Cornucopia", " of you")
                lines += ["", f"🤝 Your ally {ally.name} {where}. Allies don't attack each other by chance, and defend each other."]
            offerer = self.get_character(character.alliance_offer_from)
            if self.phase == "act" and offerer is not None and character.ally is None:
                lines += ["", f"🤝 {offerer.name} offered you an alliance. Accept it now, or the offer lapses."]

            danger_cells = self.get_danger_cells()
            if self.hazard_region is not None:
                lines += ["", f"🔥 Warning: the {self.hazard_region} edge of the arena will burn {self.__burn_time()}, then close for good."]
                if character.position in danger_cells:
                    lines.append("🔥 You are on it! " + ("Move inwards now." if self.phase == "move" else "You will have to run for your life."))

            if self.phase == "move":
                closed_cells = [c for c in self.map_.cells if not self.is_open(c)]
                legend = ">< you   ❓ unexplored"
                if danger_cells:
                    legend += f"   🔥 burns {self.__burn_time()}"
                if closed_cells:
                    legend += "   🚫 closed"
                lines += [
                    "",
                    self.map_.draw(
                        discovered_cells=character.visited_cells,
                        current_position=character.position,
                        danger_cells=danger_cells,
                        closed_cells=closed_cells,
                        ally_cells=[ally.position] if ally is not None and ally.position != character.position else [],
                    ),
                    legend + ("   🤝 your ally" if ally is not None and ally.position != character.position else ""),
                    ("Every turn" if ARENA_CLOSES_EVERY_TURN else "Every night") + ", one edge of the arena burns and closes, usually where tributes have the least hype.",
                ]
                if character.heard:
                    lines += ["", "👂 You heard someone " + smart_join([f"to the {d.removeprefix('go ')}" for d in character.heard], sep=", ", last_sep=" and ") + "."]
                lines += ["", "Where do you want to go?"]
            else:
                if character.spotted:
                    lines += ["", "👀 You spotted " + smart_join(character.spotted, sep=", ", last_sep=" and ") + " here. They may have spotted you too."]
                lines += ["", "What do you want to do?"]

        width = max(len(action) for action, _ in options)
        for i, (action, description) in enumerate(options, start=1):
            lines.append(f"  {i}. {action:<{width}}  {description}")
        return "\n".join(lines)


    def get_character(self, name: str | None) -> Character | None:
        """
        Returns the character with that name, or None.
        """
        return next((c for c in self.__characters if c.name == name), None)


    def log_event(self, kind: str, **data) -> None:
        """
        Records a notable public event, told in the recap at sunset.
        """
        self.events.append({"day": self.day, "time": self.time, "kind": kind, **data})


    def __record_deaths(self) -> None:
        """
        Records when each newly dead character died and their final place.
        Tributes who die in the same phase share the same place. Also ends
        alliances with the dead, and between the last two tributes.
        """
        alive = self.get_alive_characters(as_list=True)
        for character in self.__characters:
            if not character.alive and character.statistics["death_day"] is None:
                character.statistics["death_day"] = self.day
                character.statistics["death_time"] = self.time
                character.statistics["place"] = len(alive) + 1
                ally = self.get_character(character.ally)
                if ally is not None and ally.alive:
                    ally.ally = None
                    ally.log(f"Your ally {character.name} died")
                    self.save_message("🤝💀 Your ally {name} has fallen", fmt={"name": character.name}, channel=ally.name)
        if len(alive) == 2 and alive[0].ally == alive[1].name:
            for character, other in [(alive[0], alive[1]), (alive[1], alive[0])]:
                character.ally = None
                self.save_message("🤝💔 Only you and {other} remain: your alliance is over", fmt={"other": other.name}, channel=character.name, emphasis=True)
            self.log_event("alliance_over", a=alive[0].name, b=alive[1].name)


    def __form_alliance(self, a: Character, b: Character) -> None:
        a.ally, b.ally = b.name, a.name
        a.alliance_offer_from = b.alliance_offer_from = None
        for character, other in [(a, b), (b, a)]:
            character.log(f"You allied with {other.name}")
            self.save_message("🤝🤝 You are now allied with {other}", fmt={"other": other.name}, channel=character.name)
        self.save_message("🤝🤝 {a} and {b} are now allies", fmt={"a": a.name, "b": b.name}, channel="debug")
        self.log_event("alliance", a=a.name, b=b.name)


    def __resolve_alliances(self, characters: list[Character]) -> None:
        """
        Resolves this turn's social actions. Acceptances of last turn's offers
        come first; then unanswered offers lapse; then new offers are made.
        Two tributes who offer each other an alliance in the same turn become
        allies at once.
        """
        for character in characters:
            if character.get_action() != "accept":
                continue
            other = self.get_character(character.social_target)
            if (other is not None and other.alive and character.alliance_offer_from == other.name
                    and character.ally is None and other.ally is None):
                self.__form_alliance(character, other)
            else:
                self.save_message("🤝❌ The alliance offer is no longer valid", channel=character.name)

        for character in self.get_alive_characters():
            character.alliance_offer_from = None

        for character in characters:
            if character.get_action() != "ally" or character.ally is not None:
                continue
            other = self.get_character(character.social_target)
            if other is None or not other.alive or other.ally is not None:
                self.save_message("🤝❌ {other} did not answer your offer", fmt={"other": character.social_target}, channel=character.name)
                continue
            if other.get_action() == "ally" and other.social_target == character.name and other in characters:
                self.__form_alliance(character, other)
                continue
            other.alliance_offer_from = character.name
            self.save_message("🤝❔ You offered {other} an alliance. They can accept it during their next action", fmt={"other": other.name}, channel=character.name)
            self.save_message("🤝❔ {character} offered you an alliance. You can accept it during your next action", fmt={"character": character.name}, channel=other.name)
            self.save_message("🤝❔ {character} offered {other} an alliance", fmt={"character": character.name, "other": other.name}, channel="debug")


    def __recap(self) -> str:
        """
        The story of the day, told to everybody at sunset: who fell and how,
        who is dangerous, who the sponsors favour, alliances and betrayals.
        """
        causes = {
            "thirst": "thirst",
            "hunger": "hunger",
            "madness": "lack of sleep",
            "hazard": "the flames",
            "health": "their wounds",
            "gas": "the gas",
        }
        alive = self.get_alive_characters(as_list=True)
        new_deaths = [c for c in self.__characters if not c.alive and c not in self.__announced_dead_characters]
        self.__announced_dead_characters += new_deaths
        events = self.events[self.__recapped_events:]
        self.__recapped_events = len(self.events)

        lines = [f"📜 The story of Day {self.day}"]
        if new_deaths:
            fallen = [
                f"{c.name} ({'killed by ' + c.statistics['killed_by'] if c.statistics['cause_of_death'] == 'killed' else causes.get(c.statistics['cause_of_death'], 'unknown causes')})"
                for c in new_deaths
            ]
            lines.append(f"💀 {len(new_deaths)} tribute{'s' if len(new_deaths) > 1 else ''} fell: " + smart_join(fallen, sep=", ", last_sep=" and "))
        else:
            lines.append("💀 Nobody fell. The audience is getting restless...")
        for event in events:
            if event["kind"] == "betrayal":
                lines.append(f"🗡️ {event['traitor']} betrayed their ally {event['victim']}!")
            elif event["kind"] == "alliance":
                lines.append(f"🤝 {event['a']} and {event['b']} were seen joining forces")
            elif event["kind"] == "alliance_over":
                lines.append(f"💔 {event['a']} and {event['b']} are the last two: their alliance is over")
        gifts = [e for e in events if e["kind"] == "gift"]
        if gifts:
            names = unique([e["character"] for e in gifts])
            lines.append("🎁 Sponsors sent gifts to " + smart_join(names, sep=", ", last_sep=" and "))
        killers = sorted([c for c in alive if c.statistics["kills"] > 0], key=lambda c: -c.statistics["kills"])
        if killers:
            top = killers[0]
            lines.append(f"🔪 Most feared: {top.name} ({top.statistics['kills']} kill{'s' if top.statistics['kills'] > 1 else ''})")
        armed = [c.name for c in alive if c.get_best_weapon().damage >= 3]
        if armed:
            lines.append("🗡️ Rumour has it that " + smart_join(armed[:4], sep=", ", last_sep=" and ") + (" carry" if len(armed) > 1 else " carries") + " real weapons")
        favourite = max(alive, key=lambda c: c.hype, default=None)
        if favourite is not None and favourite.hype >= 30:
            lines.append(f"🎉 The sponsors' favourite: {favourite.name}")
        lines.append(f"⚔️ {len(alive)} tribute{'s' if len(alive) > 1 else ''} remain{'' if len(alive) > 1 else 's'}")
        return "\n".join(lines)


    def get_summary(self, character: Character) -> str:
        """
        The end-of-game summary for one character: their place, how they
        died, a hint about what could have saved them, and their key moments.
        """
        stats = character.statistics
        total = len(self.__characters)
        place = stats["place"]
        ordinal = {1: "1st", 2: "2nd", 3: "3rd"}.get(place, f"{place}th")
        lines = [f"🏁 Your Games, {character.name}", ""]
        if place == 1:
            lines.append(f"👑 You won, out of {total} tributes!")
        else:
            moment = f"{stats['death_time'].capitalize()} {stats['death_day']}" if stats["death_day"] else "the bloodbath"
            if stats["death_day"] == 0:
                moment = "the bloodbath"
            lines.append(f"🏅 You finished {ordinal} out of {total}, and fell during {moment}.")
        lines.append(f"🔪 {stats['kills']} kill{'s' if stats['kills'] != 1 else ''} · 🎁 {stats['gifts_received']} gift{'s' if stats['gifts_received'] != 1 else ''} · 🗺️ {len(character.visited_cells)} places explored")

        cause = stats["cause_of_death"]
        hint = None
        if place != 1:
            if cause == "killed":
                lines.append(f"💀 Killed by {stats['killed_by']}, with {stats['killed_with']}, while you were doing '{stats['death_action']}'.")
                hint = {
                    "rest": "Resting takes 4x damage. When someone is around, hide or move away before resting.",
                    "gather": "Gathering takes 2x damage. Gather where you spotted nobody, or hide when someone is near.",
                    "run towards": "About 2 in 3 tributes who fight at the Cornucopia die there. Grabbing a bag is much safer.",
                    "run away": "Running away is usually safe, but a fighter can still catch you.",
                    "grab a bag": "Half of those who grab a bag get hit. With a little luck, it pays off.",
                }.get(stats["death_action"], f"{stats['killed_by']} had a better weapon. Looting, gathering at the Cornucopia or high hype can get you one.")
            elif cause in ["thirst", "hunger"]:
                lines.append(f"💀 You died of {cause}.")
                key = "water_yield" if cause == "thirst" else "food_yield"
                icon = "💧" if cause == "thirst" else "🍒"
                known = [(getattr(self.map_.cells[c], key), c) for c in character.visited_cells]
                best_yield, best_cell = max(known, key=lambda item: item[0])
                if best_yield >= 2:
                    hint = f"The best source you knew was {self.map_.cells[best_cell].noun} ({icon}{best_yield}), {coords(best_cell)}. Gathering there before running out would have saved you."
                else:
                    hint = f"You never found a good source. Explore early: some places give {icon}2 or {icon}3 per gather."
            elif cause == "hazard":
                lines.append("💀 You were caught by the flames.")
                hint = "The burning edge is announced the turn before. Moving inwards during the movement phase keeps you safe."
            elif cause == "gas":
                lines.append("💀 You choked on the Gamemakers' gas.")
                hint = "Once only the Cornucopia is left, the gas wears everybody down. Strike first, and keep your health up."
            elif cause == "madness":
                lines.append("💀 Lack of sleep drove you mad.")
                hint = "Every night without rest costs energy, then your mind. Rest at night when your energy is low."
        if hint:
            lines.append(f"💡 {hint}")

        if stats["timeline"]:
            lines += ["", "Your key moments:"]
            for day, time, text in stats["timeline"][-10:]:
                when = "Bloodbath" if day == 0 else f"{time.capitalize()} {day}"
                lines.append(f"  {when:<9} {text}")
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
            self.__record_deaths()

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
                characters_in_hazard_region = self.__get_characters_in_region(region=self.hazard_region)
                if len(characters_in_hazard_region) == len(self.get_alive_characters(as_list=True)):
                    self.save_message("🔥❎ Every tribute is in the deadly zone: the Gamemakers held back", channel="debug")
                    self.hazard_region = None

            if self.hazard_region is not None:

                # Resolve the hazard announced at sunset. Tributes still in
                # the region have to run instead of acting.
                hazard_region = self.hazard_region
                self.hazard_region = None
                characters_in_hazard_region = self.__get_characters_in_region(region=hazard_region)
                characters_outside_hazard_region = [c for c in self.get_alive_characters() if c not in characters_in_hazard_region]
                self.__resolve_actions(characters_subset=characters_outside_hazard_region)
                self.__resolve_hazard(hazard_region=hazard_region)

            else:

                # Resolve actions
                self.__resolve_actions()

            # Record deaths from the actions before time passes
            self.__record_deaths()

            # Pass time
            self.__pass_time()

            # Update the game phase
            self.phase = "move"

        # Record who died during this update
        self.__record_deaths()

        # Before each movement phase, tributes may hear others nearby
        if self.phase == "move":
            self.__listen()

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

        # Some characters grab a supply bag at the edge of the cornucopia, and
        # some of them get hurt doing it
        bag_characters = [character for character in self.__characters if character.get_action() == "grab a bag"]
        for character in bag_characters:
            character.bag.food += BAG_FOOD
            character.bag.water += BAG_WATER
            character.log(f"You grabbed a bag with {BAG_FOOD} food and {BAG_WATER} water")
            self.save_message("🎒✅ You grabbed a bag with {food} food and {water} water", fmt={"food": BAG_FOOD, "water": BAG_WATER}, channel=character.name)
            self.save_message("🎒✅ {character} grabbed a supply bag", fmt={"character": character.name}, channel="public", anti_channels=[character.name])
            self.save_message("🎒✅ {character} grabbed a supply bag", fmt={"character": character.name}, channel="debug")
        trapped_characters += [character for character in bag_characters if not random_bool(BAG_GRAB_SAFE_PROBABILITY)]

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
            character.log(f"You fought your way to {weapon.name} ({weapon.damage} damage)")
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
                victim.statistics["killed_by"] = character.name
                victim.statistics["killed_with"] = weapon.name
                victim.statistics["death_action"] = "run towards"
                character.statistics["kills"] += 1
                character.log(f"You killed {victim.name} at the Cornucopia")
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
        for character in fleeing_characters + unique(trapped_characters + bag_characters):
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

        # Once everybody has moved, tributes look around their cell
        self.__spot()


    def __spot(self) -> None:
        """
        Each tribute may notice each other tribute in the same cell, with the
        cell's visibility probability. They can then hunt them by name.
        """
        for character in self.get_alive_characters():
            others = [c for c in self.__get_characters_in_cell(character.position) if c != character]
            visibility = self.map_.cells[character.position].visibility_proba
            character.spotted = [c.name for c in others if c.name == character.ally or random_bool(visibility)]
            character.current_spotted_characters = len(character.spotted)
            if character.spotted:
                names = smart_join(character.spotted, sep=", ", last_sep=" and ")
                self.save_message("👀👀 You spotted {characters} nearby", fmt={"characters": names}, channel=character.name)
                self.save_message("👀👀 {character} spotted {characters} nearby", fmt={"character": character.name, "characters": names}, channel="debug")


    def __listen(self) -> None:
        """
        Each tribute may hear tributes in the neighbouring open cells, which
        tells them in which direction someone is (but not who).
        """
        for character in self.get_alive_characters():
            character.heard = []
            for action, (dx, dy) in DIRECTIONS.items():
                neighbour = (character.position[0] + dx, character.position[1] + dy)
                if self.is_open(neighbour) and self.__get_characters_in_cell(neighbour) and random_bool(NOISE_PROBABILITY):
                    character.heard.append(action)


    def is_open(self, position: tuple[int, int]) -> bool:
        """
        Whether a cell is part of the open arena (inside it, and not closed).
        """
        x, y = position
        return (
            self.bounds["west"] <= x <= self.bounds["east"]
            and self.bounds["south"] <= y <= self.bounds["north"]
        )


    def __release_gas(self) -> None:
        """
        Sudden death: once only the Cornucopia is left open, a gas costs every
        tribute SUDDEN_DEATH_DAMAGE health at the end of each turn. It never
        kills every remaining tribute at once: the healthiest one survives.
        """
        alive = self.get_alive_characters(as_list=True)
        if any(bound != 0 for bound in self.bounds.values()) or len(alive) <= 1:
            return
        for channel in ["public", "debug"] + [c.name for c in alive]:
            self.save_message("☠️☠️ The Gamemakers flood the Cornucopia with a choking gas", channel=channel, emphasis=True)
        if all(c.health <= SUDDEN_DEATH_DAMAGE for c in alive):
            survivor = max(alive, key=lambda c: (c.health, random.random()))
        else:
            survivor = None
        for character in alive:
            character.health = max(character.health - SUDDEN_DEATH_DAMAGE, 1 if character == survivor else 0)
            self.save_message("☠️🤕 The gas burns your lungs ({health}/{max_health} HP left)", fmt={"health": character.health, "max_health": MAX_HEALTH}, channel=character.name)
            if character.health == 0:
                character.alive = False
                character.statistics["cause_of_death"] = "gas"
                character.log("The gas got you")
                self.save_message("💀☠️ {character} choked on the gas", fmt={"character": character.name}, channel="debug")
                for channel in [c.name for c in self.__characters if c != character]:
                    self.save_message("💀💀 A tribute has fallen", channel=channel)


    def __burn_time(self) -> str:
        """
        When the announced disaster strikes: at the end of the current turn.
        """
        return "tonight" if self.time == "night" else "today"


    def get_danger_cells(self) -> list[tuple[int, int]]:
        """
        The cells that will burn at the end of this turn, or an empty list.
        """
        return self.__get_cells_in_region(self.hazard_region) if self.hazard_region else []


    def __get_cells_in_region(
        self,
        region: Literal["north", "south", "east", "west"],
    ) -> list[tuple[int, int]]:
        """
        The open cells along one side of the open arena.
        """
        if region not in self.bounds:
            raise ValueError("Region must be one of 'north', 'south', 'east', 'west'")
        open_cells = [c for c in self.map_.cells if self.is_open(c)]
        if region in ["north", "south"]:
            return [c for c in open_cells if c[1] == self.bounds[region]]
        return [c for c in open_cells if c[0] == self.bounds[region]]


    def __get_characters_in_region(
        self,
        region: Literal["north", "south", "east", "west"],
    ) -> list[Character]:
        cells_in_region = self.__get_cells_in_region(region=region)
        return [c for c in self.__characters if c.alive and c.position in cells_in_region]


    def __choose_closing_side(self) -> Literal["north", "south", "east", "west"] | None:
        """
        Chooses the side of the arena that burns and closes tonight. Sides
        where tributes have a low average hype are more likely. A side that
        holds every remaining tribute is never chosen. Returns None when no
        side can close any more.
        """
        alive = self.get_alive_characters(as_list=True)
        candidates = [side for side, bound in self.bounds.items() if bound != 0]
        candidates = [side for side in candidates if len(self.__get_characters_in_region(side)) < len(alive)]
        if not candidates:
            self.save_message("🔥🔥 No side of the arena can close", channel="debug")
            return None

        weights = []
        for side in candidates:
            characters_in_region = self.__get_characters_in_region(side)
            total = len(characters_in_region)
            sum_of_hypes = sum(c.hype for c in characters_in_region)
            if total == 0:
                weight = 0.0
            elif sum_of_hypes > 0:
                weight = total / sum_of_hypes  # 1 / average hype
            else:
                weight = float(total)
            weights.append(weight)
            self.save_message(
                "🔥🔥 Side {side} has {total} characters with a total hype of {hype} (weight = {weight:.2f})",
                fmt={"side": side, "total": total, "hype": sum_of_hypes, "weight": weight},
                channel="debug",
            )

        # If nobody stands on any side, any side may close
        if sum(weights) == 0:
            weights = [1.0] * len(candidates)
        chosen = random.choices(candidates, weights)[0]
        self.save_message("🔥🔥 Chosen side: {side}", fmt={"side": chosen}, channel="debug")
        return chosen


    def __resolve_actions(self, characters_subset: list[Character] | None = None) -> None:
        """
        Once every character has chosen an action, the game will make them happen.
        Hunt actions are high priority and will be resolved first. Characters that
        are attacked will not be able to act.
        """

        # Alliances are settled before anything else
        acting = characters_subset if characters_subset is not None else self.get_alive_characters(as_list=True)
        self.__resolve_alliances(acting)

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
                    # A hunter who named a target goes after them. They
                    # escape only if they hide (or are not there any more).
                    if attacker.hunt_target is not None:
                        target = next((c for c in characters_in_the_cell if c.name == attacker.hunt_target), None)
                        if target is not None and target.get_action() != "hide":
                            attacks[attacker] = target
                        else:
                            self.save_message(
                                "🔪❌ {target} slipped out of sight before you could strike",
                                fmt={"target": attacker.hunt_target},
                                channel=attacker.name,
                            )
                            self.save_message(
                                "🔪❌ {attacker} could not find {target}",
                                fmt={"attacker": attacker.name, "target": attacker.hunt_target},
                                channel="debug",
                            )
                        continue

                    # Otherwise, they go after someone they spotted, or
                    # search the cell for someone
                    potential_victims = [
                        c for c in characters_in_the_cell
                        if c.name in attacker.spotted and c.get_action() != "hide" and c.name != attacker.ally
                    ]
                    if not potential_victims:
                        potential_victims = [
                            c for c in characters_in_the_cell
                            if c != attacker
                            and c.get_action() != "hide"
                            and c.name != attacker.ally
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

                # Betraying an ally: a sure hit with extra damage
                if attacker.alive and attacked.alive and attacker.ally == attacked.name:
                    attacker.ally = attacked.ally = None
                    self.save_message("🗡️🗡️ You betrayed your ally {attacked}!", fmt={"attacked": attacked.name}, channel=attacker.name, emphasis=True)
                    self.save_message("🗡️🗡️ Your ally {attacker} betrayed you!", fmt={"attacker": attacker.name}, channel=attacked.name, emphasis=True)
                    self.save_message("🗡️🗡️ {attacker} betrayed {attacked}", fmt={"attacker": attacker.name, "attacked": attacked.name}, channel="debug")
                    attacker.log(f"You betrayed {attacked.name}")
                    attacked.log(f"Your ally {attacker.name} betrayed you")
                    self.log_event("betrayal", traitor=attacker.name, victim=attacked.name)
                    attacker.attack(attacked, multiplier=BETRAYAL_DAMAGE_MULTIPLIER)
                    attacker.change_hype(HYPE_WHEN_BETRAYING)

                # Check that both characters are still alive
                elif attacker.alive and attacked.alive:

                    # Check for probability of success
                    success_proba = HUNT_SUCCESS_PROBABILITY
                    if self.time == "night":
                        success_proba *= NIGHT_PROBABILITY_FACTOR

                    # Attack if everything is fine
                    if random_bool(success_proba):
                        attacker.attack(attacked)

                        # The victim's ally, if they are here and able to,
                        # strikes back
                        defender = self.get_character(attacked.ally)
                        if (defender is not None and defender.alive and attacker.alive
                                and defender.position == attacked.position and defender != attacker
                                and defender in characters_in_the_cell
                                and defender.get_action() not in ["hide", "rest"]):
                            self.save_message("🤝🛡️ {defender} came to your defence", fmt={"defender": defender.name}, channel=attacked.name)
                            self.save_message("🤝🛡️ You came to {attacked}'s defence", fmt={"attacked": attacked.name}, channel=defender.name)
                            self.save_message("🤝🛡️ {defender} defended {attacked}", fmt={"defender": defender.name, "attacked": attacked.name}, channel="debug")
                            if random_bool(success_proba):
                                defender.attack(attacker)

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
        The side of the arena announced at sunset burns, then closes for good.
        Tributes still on it run one cell inwards, and survive with
        EVENT_FLEE_PROBABILITY.
        """
        characters_in_hazard_region = self.__get_characters_in_region(region=hazard_region)
        inwards = {"north": "go south", "south": "go north", "east": "go west", "west": "go east"}[hazard_region]

        self.save_message(
            "🔥🔥 Deadly zone is occurring {hazard_region}",
            fmt={"hazard_region": hazard_region},
            channel="debug",
        )
        for character in characters_in_hazard_region:
            self.save_message("🔥🔥 The ground around you bursts into flames! You run inwards", channel=character.name)
            character.move(inwards, silent=True)
            if random_bool(EVENT_FLEE_PROBABILITY):
                self.save_message("🔥✅ You barely escaped the flames", channel=character.name)
                self.save_message(
                    "🔥✅ {character} barely escaped the hazard zone",
                    fmt={"character": character.name},
                    channel="debug",
                )
            else:
                character.alive = False
                character.statistics["cause_of_death"] = "hazard"
                self.save_message("💀🔥 You did not manage to escape the danger", channel=character.name)
                self.save_message(
                    "💀💀 {character} died",
                    fmt={"character": character.name},
                    channel="public",
                    anti_channels=[character.name],
                )
                self.save_message(
                    "💀🔥 {character} did not manage to escape the danger",
                    fmt={"character": character.name},
                    channel="debug",
                )
                for channel in [c.name for c in self.__characters if c != character]:
                    self.save_message("💀💀 A tribute has fallen", channel=channel)

        # The burnt side is now closed
        self.bounds[hazard_region] += 1 if hazard_region in ["south", "west"] else -1
        for channel in ["public", "debug"] + [c.name for c in self.get_alive_characters()]:
            self.save_message(
                "🚫🚫 The {side} edge of the arena is now closed",
                fmt={"side": hazard_region},
                channel=channel,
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

        # Make characters evolve, and record who died of it during the turn
        # that just ended
        for character in self.get_alive_characters():
            character.evolve(self.time)
        self.__release_gas()
        self.__record_deaths()

        if self.time == "day":
            self.time = "night"
        else:
            self.time = "day"
            self.day += 1

        # Tell the story of the day (only at sunset)
        if self.time == "night":
            recap = self.__recap()
            for channel in ["public", "debug"] + [c.name for c in self.__characters]:
                self.save_message(recap.replace("{", "{{").replace("}", "}}"), channel=channel, emphasis=True)
            self.save_message("⚔️⚔️ The standing: " + ", ".join(c.name for c in self.get_alive_characters()), channel="debug")

        # Choose where the next disaster will strike, and warn everybody so
        # they can get away from it during the coming movement phase. It
        # happens every night, or every turn if ARENA_CLOSES_EVERY_TURN.
        if self.time == "night" or ARENA_CLOSES_EVERY_TURN:
            if len(self.get_alive_characters(as_list=True)) > 1 and random_bool(EVENT_PROBABILITY):
                self.hazard_region = self.__choose_closing_side()
            if self.hazard_region is not None:
                for channel in ["public", "debug"] + [c.name for c in self.get_alive_characters()]:
                    self.save_message(
                        "🔥⚠️ The Gamemakers have announced that the {region} edge of the arena will burn {when}, then close for good",
                        fmt={"region": self.hazard_region, "when": self.__burn_time()},
                        channel=channel,
                        emphasis=True,
                    )
