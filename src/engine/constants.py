# Player
MAX_HEALTH = 10
MAX_MENTAL = 2
MAX_ENERGY = 2
MAX_HUNGER = 5
MAX_THIRST = 3
MAX_HYPE = 100

# Map and game
# Movement actions and the (dx, dy) step they make. Positive y is north and
# positive x is east.
DIRECTIONS = {
    "go north": (0, 1),
    "go south": (0, -1),
    "go east": (1, 0),
    "go west": (-1, 0),
}
TERRAIN_RADIUS = 2
NIGHT_PROBABILITY_FACTOR = 0.7

# Hunt
HUNT_SUCCESS_PROBABILITY = 0.7
# Chance, for each neighbouring cell with at least one tribute in it, of
# hearing them at the start of the movement phase
NOISE_PROBABILITY = 0.6

# Bloodbath (first turn)
FLEE_PROBABILITY = 0.7         # Runners who get away without being hit
BAG_GRAB_SAFE_PROBABILITY = 0.5 # Tributes who grab a bag without being hit
BAG_FOOD = 2
BAG_WATER = 2

# Gather
# A successful gather always yields the cell's food and water yields (see
# `map.py`). Finding a weapon is a separate roll, multiplied by the cell's
# weapon multiplier.
RESOURCE_GATHER_PROBA_WHILE_GATHERING = 0.9
WEAPON_GATHER_PROBA_WHILE_GATHERING = 0.2

# Hiding
# A lucky hide yields 1 food or 1 water, among what the cell offers
RESOURCE_GATHER_PROBA_WHILE_HIDING = 0.1
WEAPON_GATHER_PROBA_WHILE_HIDING = 0.2

# Weapons
WEAPONS = [
    ("a trident", 5),
    ("a bow", 5),
    ("an axe", 4),
    ("throwing knives", 3),
    ("a pickaxe", 3),
    ("a dagger", 3),
    ("a mace", 3),
    ("a scythe", 3),
    ("a sword", 4),
    ("a machete", 4),
    ("a spear", 3),
    ("a chain", 3),
]
NATURE_WEAPONS = [
    ("a rock", 2),
    ("a branch", 2),
    ("a stone", 2),
    ("a piece of wood", 2),
]

# Shrinking arena: every night, one side of the open arena closes for good.
# It is announced at sunset. Tributes still on it at night run inwards, and
# only survive with this probability.
EVENT_PROBABILITY = 1.0
EVENT_FLEE_PROBABILITY = 0.5
# If True, an edge closes at the end of every turn (day and night) rather than
# every night. Games get about 13% shorter, but careful strategies (gathering,
# hiding) stop being viable, so it is off by default.
ARENA_CLOSES_EVERY_TURN = False
# Once only the Cornucopia is left open, a gas costs every tribute this much
# health at the end of each turn
SUDDEN_DEATH_DAMAGE = 3

# Hype
HYPE_WHEN_KILLING = 30   # in previous version : 30
HYPE_WHEN_ATTACKING = 20 # in previous version : 20
HYPE_WHEN_HUNTING = 0   # in previous version : 0
HYPE_WHEN_ATTACKED = 20  # in previous version : 20
HYPE_WHEN_GATHERING = 0  # in previous version : 0
HYPE_WHEN_RESTING = -10  # in previous version : -10
HYPE_WHEN_HIDING = -30   # in previous version : -30
HYPE_WHEN_BETRAYING = 30  # On top of the usual hype for the attack
BETRAYAL_DAMAGE_MULTIPLIER = 2
MAX_ALLIANCE_OFFERS_SHOWN = 2  # Keeps the list of actions short in crowded cells
HYPE_DECAY_PER_TURN = 5  # Sponsors slowly forget tributes who do nothing

# Sponsor gifts. The chance of a gift each turn is hype / MAX_HYPE. Tributes
# with at least GIFT_BIG_HYPE hype receive the big version. A gift costs
# GIFT_HYPE_COST hype.
GIFT_BIG_HYPE = 60
GIFT_HYPE_COST = 30
GIFT_FOOD = (1, 3)    # (small, big)
GIFT_WATER = (1, 3)
GIFT_HEALTH = (3, 10)

# Tips
TIPS = [
    # Real tips:
    "Resources are harder to find at night...",
    "Attacking players is harder at night, but being attacked is also less likely...",
    "Not sleeping at night is tiring...",
    "Medicine is the only way to recover health...",
    "Sponsors like action and love violence...",
    "You are vulnerable when you gather resources, and even more when you rest...",
    "Maybe you could find some resources while hiding...",
    "Each place always gives the same food and water when you gather there; remember the good ones...",
    "Listen: you can hear tributes in the neighbouring cells before you move...",
    "Once you have spotted a tribute, you can hunt them by name...",
    "The arena shrinks every night; sooner or later, everybody meets at the cornucopia...",
    "The more sponsors love you, the bigger their gifts...",
    "An ally defends you when you are attacked... unless they are the one attacking...",
    "Every evening, the story of the day tells you who to fear...",
    "Everyone love receiving gifts...",
    "A single morsel of food is enough to fill you up...",
    "A single drop of water is enough to quench your thirst...",
    "Sponsor approval is a valuable advantage...",
    "Cornucopia is said to be full of weapons...",
    "If sponsors don't like you, gamemakers will hate you...",
    # Propaganda:
    "Remember, only the strong survive; the Games reward those who prove their worth!",
    "The Capitol gives you a chance to shine; don't waste it, or you'll fade into obscurity.",
    "Who will rise to be our next victor? Will it be you, or will you let others claim your destiny?",
    "Fame and fortune await those who dare to fight; make the Capitol proud!",
    "Don't forget, the Capitol feeds you, trains you, and lets you play your part in history.",
    "For the glory of the Capitol, may the odds forever be in your favor.",
    "Victory will bring rewards beyond your wildest dreams—failure will be your last breath.",
    "The Games are a celebration of loyalty and honor; prove your dedication to the Capitol.",
    "Every death is a message, every victory a triumph of the Capitol's might.",
    "Fight for your life, but never forget, the Capitol controls your fate.",
    "This is your moment; make the Capitol's watchers remember you forever.",
]

# Personalities
PERSONNALITIES = [
    ("ruthless/cold-blooded", "You are trained for combat, aggressive, have a lack of empathy for weaker tributes."),
    ("strategic/cunning", "You utilize intellect, deception, and charm rather than brute force."),
    ("noble/heroic", "You show compassion, loyalty, and have a desire to protect others, even at great risk."),
    ("terrified/timid", "You are fearful of confrontation, ill-prepared for the brutality of the arena."),
    ("manipulative/charismatic", "You are skilled in winning allies and sponsors, leveraging charm or emotional appeals."),
    ("unhinged/vengeful", "You are sometimes driven by anger, trauma, or defiance, leading to erratic but dangerous behavior.")
]
