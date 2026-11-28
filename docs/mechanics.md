# Le Jeu de la Faim

## Core Game Mechanics

All values below come from [`src/engine/constants.py`](../src/engine/constants.py). If you change a constant, update this page.

### Basic Information
- The game is a survival simulation where multiple tributes compete until only one remains
- Turns alternate between day and night. A "turn" below means one of them (half a day)
- Each turn has two phases: movement, then action. Needs (water, food, sleep) and sponsor gifts are resolved at the end of each turn

### Character Stats
- Health (max 10): reduced by attacks, death at 0
- Thirst (max 3): see below
- Hunger (max 5): see below
- Energy (max 2) and Mind (max 2): see below
- Hype (max 100): sponsor gift probability

### Water, food and sleep
- At the end of each turn, a tribute who carries water drinks 1 and their thirst refills to 3. Otherwise thirst drops by 1; a tribute whose thirst is already 0 dies. With no water, you can therefore get through 3 more turns, and die at the end of the 4th
- Food works the same way, with a maximum of 5
- At the end of each night, a tribute who did not complete a rest loses 1 energy, or 1 mind once energy is 0. A tribute with 0 energy and 0 mind dies. With full stats, you can skip 4 nights of rest
- Resting gives +1 energy (day or night). A rest is cancelled if you are attacked during it

### Map and Movement
- The arena is a 5×5 grid with the Cornucopia at the centre (0, 0). North is +y, east is +x
- Players can move one cell per turn (north, south, east, west) or stay put. Moving against the edge is not offered
- When you move into a cell, you are told which tributes stayed in it
- If you stay in the same cell 3 turns in a row, your position is announced to everyone
- One of four maps is picked at random. Multipliers apply to the amount of food and water found; visibility is the chance that a hunter notices you:

| Map | Cell | Food | Water | Visibility | Other |
| --- | --- | --- | --- | --- | --- |
| all | Cornucopia 🌽 | ×0.5 | ×0.5 | 100% | weapon chance ×3, always real weapons |
| forest | Forest 🌳 | ×1 | ×1 | 50% | |
| forest | Lake 💦 | ×1 | ×3 | 90% | |
| forest | Rain forest 🌴 | ×1 | ×1.5 | 50% | |
| forest | Dry forest 🌵 | ×0.5 | ×0.5 | 50% | |
| jungle | Jungle 🌴 | ×1.5 | ×1.5 | 50% | |
| jungle | Lush jungle 🌿 | ×3 | ×2 | 50% | |
| jungle | River 🌊 | ×1 | ×3 | 90% | |
| ruins | Collapsed building 🏚️ | ×0.2 | ×0.5 | 50% | weapons ×1.5, 50% real |
| ruins | Ruined store 🏪 | ×1.5 | ×1 | 50% | weapons ×1.5, 50% real |
| colosseum | Dark corridor 🏰 | ×0.1 | ×0.1 | 30% | |
| colosseum | Wide room 🏰 | ×0.1 | ×0.1 | 100% | |

### Actions
1. Hunt: attack a tribute in your cell (see Combat)
2. Gather: 90% success (63% at night). On success, 20% chance (times the cell's weapon multiplier) of finding a weapon; otherwise 1 to 3 items, split randomly between food and water, then multiplied by the cell's multipliers
3. Rest: +1 energy, if nobody attacks you
4. Hide: you cannot be attacked. 10% chance of finding 1 to 2 items, or a natural weapon

### Combat System
- Each hunter picks a random tribute in their cell who is not hiding and whom they notice (cell visibility). If there is nobody, the hunt finds no one
- Hits succeed 70% of the time (49% at night)
- Damage is the attacker's best weapon: bare hands 1, natural weapons (rock, branch…) 2, real weapons 3 to 5
- Damage is multiplied by the victim's action: ×1 hunting, ×2 gathering, ×4 resting, ×2 running away from the Cornucopia
- The killer loots the victim's whole bag and takes their hype

### Hype System
| Event | Hype |
| --- | --- |
| Hitting someone | +20 |
| Killing someone | +30, plus the victim's hype (on top of the +20 for the hit) |
| Being hit and surviving | +20 |
| Hunting, gathering | 0 |
| Resting | −10 |
| Hiding | −30 |

### Sponsor Gifts
- At the end of each turn, the chance of a gift is hype / 100
- The gift is chosen among what you lack: 1 water (if your bag has none and you are thirsty), 1 food (same for hunger), medicine (+5 health, if hurt) or a real weapon (if unarmed). It also restores 1 mind
- If you lack nothing, the drone crashes and the gift is lost
- After any gift attempt, your hype is halved

### The Bloodbath (first turn)
- Run towards: you get a real weapon (3 to 5 damage). Then each fighter, in random order, kills another fighter still standing. Roughly a third of all tributes die here
- Run away: 70% of the runners flee cleanly. The others are each hit by a random surviving fighter (×2 damage)
- Every survivor ends up in a cell next to the Cornucopia

### Disasters
- Every evening (at sunset), one edge of the arena, 1 cell wide, is chosen for the night's disaster. Edges where tributes have a lower average hype are more likely. An edge that holds every remaining tribute is never chosen
- The choice is announced to everyone, and the night's map shows the deadly cells with 🔥
- During the night's action phase, tributes still in the zone do not act: each runs one cell in a random direction. Those still in the zone die; those who got out still die 20% of the time
- If every remaining tribute is in the zone when it strikes, the disaster is called off
