class Cell:

    def __init__(
        self, name: str,
        icon: str,
        food_yield: int = 1,
        water_yield: int = 1,
        visibility_proba: float = 0.5,
        weapon_proba_multiplier: float = 1,
        dangerous_weapon_proba: float = 0,
    ):
        """
        Create a new cell.

        Parameters
        ----------
        name : str
            The name of the cell, as "<preposition>|<noun>", e.g. "in|a forest".
        icon : str
            The icon of the cell, usually an emoji.
        food_yield : int
            The amount of food found by a successful gather in this cell.
        water_yield : int
            The amount of water found by a successful gather in this cell.
        visibility_proba : float
            The probability for a tribute in this cell to be noticed by
            another tribute in the same cell.
        weapon_proba_multiplier : float
            The probability of finding a weapon while gathering is multiplied
            by this value.
        dangerous_weapon_proba : float
            If a weapon is found, the probability of that weapon being a real
            weapon rather than a natural one.
        """
        self.name = name
        self.icon = icon
        self.food_yield = food_yield
        self.water_yield = water_yield
        self.visibility_proba = visibility_proba
        self.weapon_proba_multiplier = weapon_proba_multiplier
        self.dangerous_weapon_proba = dangerous_weapon_proba


    @property
    def noun(self) -> str:
        """The name of the cell without its preposition, e.g. "a forest"."""
        return self.name.split("|")[1]


    @property
    def location(self) -> str:
        """The name of the cell with its preposition, e.g. "in a forest"."""
        return self.name.replace("|", " ")


    @property
    def yields(self) -> str:
        """A short summary of what gathering here gives, e.g. "🍒1 💧3"."""
        summary = f"🍒{self.food_yield} 💧{self.water_yield}"
        if self.weapon_proba_multiplier > 1:
            summary += " 🔪+"
        return summary
