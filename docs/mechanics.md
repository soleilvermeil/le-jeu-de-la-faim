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
- Players can move one cell per turn (north, south, east, west) or stay put. Moves past the edge, or into a closed part of the arena, are not offered
- At the start of each movement phase, for each neighbouring open cell with at least one tribute in it, there is a 60% chance of hearing them (the direction is given, not who)
- After everyone has moved, each tribute notices each other tribute in their cell with the cell's visibility probability
- If you stay in the same cell 3 turns in a row, your position is announced to everyone
- One of four maps is picked at random, and each cell gets one of that map's biomes. A successful gather always gives the biome's yields; visibility is the chance of being noticed by a tribute in the same cell:

| Map | Cell | Food | Water | Visibility | Other |
| --- | --- | --- | --- | --- | --- |
| all | Cornucopia 🌽 | 0 | 0 | 100% | weapon chance ×3, always real weapons |
| forest | Forest 🌳 | 1 | 1 | 50% | |
| forest | Lake 💦 | 0 | 3 | 90% | |
| forest | Rain forest 🌴 | 1 | 2 | 50% | |
| forest | Dry forest 🌵 | 1 | 0 | 50% | |
| jungle | Jungle 🌴 | 1 | 1 | 50% | |
| jungle | Lush jungle 🌿 | 2 | 1 | 50% | |
| jungle | River 🌊 | 1 | 3 | 90% | |
| ruins | Collapsed building 🏚️ | 0 | 1 | 50% | weapon chance ×1.5, 50% real |
| ruins | Ruined store 🏪 | 2 | 1 | 50% | weapon chance ×1.5, 50% real |
| colosseum | Dark corridor 🏰 | 1 | 0 | 30% | |
| colosseum | Wide room 🏛️ | 0 | 1 | 100% | |

### Actions
1. Hunt: attack a tribute in your cell (see Combat)
2. Gather: 90% success (63% at night). On success, you get the cell's food and water yields, and a separate 20% chance (times the cell's weapon multiplier) of also finding a weapon
3. Rest: +1 energy, if nobody attacks you
4. Hide: you cannot be attacked. 10% chance of finding something: a natural weapon (20%, times the weapon multiplier), otherwise 1 food or 1 water among what the cell offers

### Combat System
- "hunt <name>" goes after a tribute you spotted. It fails only if they hide (or died earlier that turn)
- "hunt" goes after a random tribute you spotted who is not hiding. If there is none, you search the cell: each tribute who is not hiding can be found with the cell's visibility probability
- Hits succeed 70% of the time (49% at night)
- Damage is the attacker's best weapon: bare hands 1, natural weapons (rock, branch…) 2, real weapons 3 to 5
- Damage is multiplied by the victim's action: ×1 hunting, ×2 gathering, ×4 resting, ×2 running away or grabbing a bag on the first turn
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
| Every turn | −5 |
| Receiving a gift | −30 |

### Sponsor Gifts
- At the end of each turn, the chance of a gift is hype / 100 (checked before the −5 of that turn)
- The gift is what you need most, comparing how close each need is to running out: water, food, medicine, or a real weapon if your best weapon deals less than 3 damage. If you lack nothing, no gift is sent and no hype is spent
- With 60 hype or more, the gift is big: 3 water or 3 food (instead of 1), +10 health (instead of +3), or the best weapon (instead of a random real one)
- A gift also restores 1 mind

### The Bloodbath (first turn)
- Run towards: you get a real weapon (3 to 5 damage). Then each fighter, in random order, kills another fighter still standing. About 2 in 3 fighters die
- Grab a bag: you get 2 food and 2 water. Half of the grabbers are hit by a random surviving fighter (×2 damage)
- Run away: 70% of the runners flee cleanly. The others are each hit by a random surviving fighter (×2 damage)
- Every survivor ends up in a cell next to the Cornucopia

### The Shrinking Arena
- Every evening (at sunset), one side of the open arena is chosen to burn that night. Sides where tributes have a lower average hype are more likely; if nobody stands on any side, any side can be chosen. A side that holds every remaining tribute is never chosen
- The choice is announced to everyone, and the night's map shows the burning cells with 🔥
- During the night's action phase, tributes still on that side do not act: each runs one cell inwards, and survives 50% of the time
- The side then closes for good (🚫 on the map): nobody can enter it any more. After 8 nights, only the Cornucopia remains open
- If every remaining tribute is on the burning side when it strikes, the disaster is called off
- Computer-controlled tributes always move away from the burning side
