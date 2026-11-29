import random
import itertools
from typing import Literal
from .constants import *
from .cell import Cell

class Map:

    def __init__(
        self,
        radius: int,
        which: Literal["forest", "jungle", "ruins", "colosseum"] | None = None,
    ) -> None:

        if which is None:
            which = random.choice(["forest", "jungle", "ruins", "colosseum"])

        cornucopia = Cell(
            "at|the cornucopia",
            food_yield=0,
            water_yield=0,
            icon="🌽",
            weapon_proba_multiplier=3,
            dangerous_weapon_proba=1,
            visibility_proba=1.0,
        )

        if which == "forest":

            cells = [
                Cell(
                    "in|a forest",
                    food_yield=1,
                    water_yield=1,
                    icon="🌳",
                ),
                Cell(
                    "at|a lake",
                    food_yield=0,
                    water_yield=3,
                    icon="💦",
                    visibility_proba=0.9,
                ),
                Cell(
                    "in|a dense rain forest",
                    food_yield=1,
                    water_yield=2,
                    icon="🌴",
                    visibility_proba=0.5,
                ),
                Cell(
                    "in|a dry forest",
                    food_yield=1,
                    water_yield=0,
                    icon="🌵",
                ),
            ]

        elif which == "jungle":
            cells = [
                Cell(
                    "in|a jungle",
                    food_yield=1,
                    water_yield=1,
                    icon="🌴",
                    visibility_proba=0.5,
                ),
                Cell(
                    "in|a lush jungle",
                    food_yield=2,
                    water_yield=1,
                    icon="🌿",
                    visibility_proba=0.5,
                ),
                Cell(
                    "at|a river",
                    food_yield=1,
                    water_yield=3,
                    icon="🌊",
                    visibility_proba=0.9,
                ),
            ]

        elif which == "colosseum":

            cells = [
                Cell(
                    "in|a dark corridor",
                    food_yield=1,
                    water_yield=0,
                    icon="🏰",
                    visibility_proba=0.3,
                ),
                Cell(
                    "in|a wide room",
                    food_yield=0,
                    water_yield=1,
                    icon="🏛️",
                    visibility_proba=1.0,
                ),
            ]

        elif which == "ruins":

            cells = [
                Cell(
                    "in|a collapsed building",
                    food_yield=0,
                    water_yield=1,
                    icon="🏚️",
                    visibility_proba=0.5,
                    weapon_proba_multiplier=1.5,  # A higher chance of finding weapons due to exposed materials
                    dangerous_weapon_proba=0.5,   # A slight chance of finding a real weapon
                ),
                Cell(
                    "in|a ruined store",
                    food_yield=2,
                    water_yield=1,
                    icon="🏪",
                    visibility_proba=0.5,  # Sheltered locations decrease visibility
                    weapon_proba_multiplier=1.5,  # Higher chance of finding improvised weapons
                    dangerous_weapon_proba=0.5,  # Slight chance of finding a real weapon
                ),
            ]


        self.cells = {
            (x, y): random.choice(cells)
            for x, y in itertools.product(range(-radius, radius+1), range(-radius, radius+1)) if (x, y) != (0, 0)
        }
        self.cells[(0, 0)] = cornucopia





    def draw(
        self,
        discovered_cells,
        current_position: tuple[int, int],
        inner_cell_width: int = 3,
        danger_cells: list[tuple[int, int]] = (),
        closed_cells: list[tuple[int, int]] = (),
        ally_cells: list[tuple[int, int]] = (),
    ) -> str:
        """
        Draws the map as seen by a character: discovered cells show their
        biome, others a question mark, cells in `danger_cells` a fire and
        cells in `closed_cells` (no longer part of the arena) a no-entry sign,
        and cells in `ally_cells` a handshake.
        The current position is framed by `>` and `<`.
        """

        corner = ""
        v_edge = ""
        h_edge = ""

        # Top boundary
        result = (corner + h_edge * inner_cell_width) * (2 * TERRAIN_RADIUS + 1) + corner + "\n"

        for y in range(TERRAIN_RADIUS, -TERRAIN_RADIUS-1, -1):
            result += v_edge
            for x in range(-TERRAIN_RADIUS, TERRAIN_RADIUS+1):
                if (x, y) in ally_cells:
                    icon = "🤝"
                elif (x, y) in closed_cells:
                    icon = "🚫"
                elif (x, y) in danger_cells:
                    icon = "🔥"
                elif (x, y) in discovered_cells:
                    icon = self.cells[(x, y)].icon
                else:
                    icon = "❓"
                if (x, y) == current_position:
                    icon = ">" + icon + "<"
                result += f"{icon:^{inner_cell_width}}" + v_edge
            result += "\n"
            result += (corner + h_edge * inner_cell_width) * (2 * TERRAIN_RADIUS + 1) + corner + "\n"

        # Return
        return result[:-1]
