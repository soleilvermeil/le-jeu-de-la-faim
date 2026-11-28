# Rules of the Hunger Games

You are a tribute. Twenty-four of you can enter the arena, or fewer, but the Games do not care how many start. They end when only one tribute is still alive. If the last of you die in the same moment, the Games end with no victor.

You play by typing a command when the arena asks for one. Anything else is rejected, and you are asked again. You cannot talk, trade, form a truce the arena will enforce, or choose the tribute you strike. You decide where you go and what you do. The Games decide whom you meet.

## How time passes

The Games open with the bloodbath, before Day 1. After that, every day has four beats:

1. **Day, movement.** You take one step, or you stay.
2. **Day, action.** You hunt, gather, rest, or hide.
3. **Night, movement.** You step again.
4. **Night, action.** You act again. The Gamemakers also loose a disaster somewhere in the arena.

Your body is updated at sunset and again at sunrise, after the action and after any disaster. Walking itself does not make you hungrier. Eating, drinking, sponsor gifts, and a sleepless night are all settled at those two moments.

At sunset the Capitol reads the names of everyone who has died since the previous sunset. The bloodbath is included in the first reading. Deaths during the night are not named until the next sunset. When someone dies, you are told at once that a tribute has fallen, but not who, unless you killed them or they killed you.

## What you are asked

| Moment | You type one of |
| --- | --- |
| The bloodbath | `run towards`, `run away` |
| Movement | `go north`, `go south`, `go east`, `go west`, `stay` |
| Action | `hunt`, `gather`, `rest`, `hide` |

On an action you are told how much food you are carrying, how much water, and which weapon you are wielding. You are not shown a sheet of numbers for health, hunger, thirst, energy, or sponsor approval. Those arrive as messages: damage and the health you have left, hunger and thirst, exhaustion, and whether the sponsors loved or hated what you just did.

After each beat, the Capitol adds a remark. Some of those remarks are true and are collected at the end of these rules. The rest are propaganda. Propaganda does not change how the arena works.

## Your body

You begin whole, and empty-handed.

| | You start at | The most it can be | What it means |
| --- | --- | --- | --- |
| Health | 10 | 10 | Weapon damage. At 0 you die. Only sponsor medicine restores it. |
| Hunger | 5 | 5 | Falls when you have nothing to eat. At the bottom, you starve. |
| Thirst | 3 | 3 | Falls when you have nothing to drink. At the bottom, you die of thirst. |
| Energy | 2 | 2 | Spent by staying awake at night. Rest gives it back. |
| Mental | 2 | 2 | What you spend after your energy is gone. At the bottom, you take your own life. |
| Hype | 0 | 100 | How much the sponsors care. It is never shown as a number. |

Health does not heal with rest, food, or time. A sponsor's medicine is the only cure, and it restores 5 health, never past 10.

### Food and water

You do not choose when to eat or drink. At sunset and at sunrise, if your bag holds at least one food, you eat one and your hunger is filled completely. One morsel is a full meal. Water works the same way: one drink fills your thirst completely.

A reserve therefore burns one unit at each of those moments, even when you were already full. Five meals last five sunsets-and-sunrises, which is two and a half days, and keep you fed the whole time. When the bag is empty, the meter starts to fall.

Without food, hunger drops one step at each sunset and each sunrise:

1. Slightly hungry, three times.
2. Hungry.
3. Starving. The next time you still have nothing, you die.
4. Death, on the sixth check.

From a full stomach and an empty bag, that is three days.

Without water, thirst drops faster:

1. Slightly thirsty.
2. Slightly thirsty again.
3. Dehydrated. The next check kills you if you still have no water.
4. Death, on the fourth check.

From a full thirst meter, that is two days. Thirst is checked before hunger. If both would kill you, you die of thirst.

### Sleep

Energy does not fall during the day. At night, if you did not rest, you lose 1 energy. The messages come in order: tired, then exhausted (you are at 0). Further sleepless nights spend mental health instead: first a warning, then a last warning that you must rest immediately, then death. Starting from full energy and a sound mind, the fifth night without sleep is fatal.

A completed rest gives back 1 energy, and never past 2. Rest does not heal your mind. Only a sponsor's gift does that, and only by 1.

If you are attacked while trying to rest, the rest is cancelled. You gain no energy, and the sponsors do not penalise you for a rest you never got. The night does not exhaust you either: the arena still counts that you had lain down. It may even tell you that you regained energy. Your energy number is unchanged.

## The bag

You carry food, water, and every weapon you have picked up. When you fight, only your best weapon matters. The others stay in the bag until a better one replaces it as the one you wield.

You can take a dead tribute's food, water, and weapons only when you kill them with a normal attack. Bodies left by the bloodbath's instant killings, by starvation, by madness, or by a Gamemaker disaster are not looted.

## The arena

The arena is a square of five by five squares. The Cornucopia is the center. Two steps is as far as you can go in any cardinal direction. A step past the edge leaves you where you are.

The map is printed when you choose a direction. North is the top. A square you have never entered is shown as ❓. Your current square is marked with your position around its symbol. You remember every square you have visited.

Your location is also given in degrees. The Cornucopia is `+0°N +0°W`. Going north raises the north figure. Going south lowers it, down to `-2°N`. Going west raises the west figure. Going east lowers it, and east of the Cornucopia the west figure becomes negative.

Each square has a ground. The ground changes how much food and water a successful search yields, how likely a search is to turn up a weapon instead, how often that weapon is a real one, and how easy you are to see. Amounts are multiplied, then rounded to whole units. Poor ground can round down to nothing, so a "successful" search can still fill your bag with nothing.

One of four arenas is drawn at random. Every square except the Cornucopia is a random patch of that arena's ground. You are not told the arena's name. You learn it by walking.

The Cornucopia, in every arena, is a poor place to eat or drink and the best place to arm yourself. Food and water found there are halved. A successful search turns up a weapon three times as often as in ordinary ground (six times in ten, instead of two times in ten), and that weapon is always a real one. Hunters on the Cornucopia always see everyone who is not hiding.

### Forest

| Ground | Symbol | Food | Water | Weapon find | Real weapon | Seen by a hunter |
| --- | --- | --- | --- | --- | --- | --- |
| Forest | 🌳 | ×1 | ×1 | ×1 | never | 1 in 2 |
| Lake | 💦 | ×1 | ×3 | ×1 | never | 9 in 10 |
| Dense rain forest | 🌴 | ×1 | ×1.5 | ×1 | never | 1 in 2 |
| Dry forest | 🌵 | ×0.5 | ×0.5 | ×1 | never | 1 in 2 |

### Jungle

| Ground | Symbol | Food | Water | Weapon find | Real weapon | Seen by a hunter |
| --- | --- | --- | --- | --- | --- | --- |
| Jungle | 🌴 | ×1.5 | ×1.5 | ×1 | never | 1 in 2 |
| Lush jungle | 🌿 | ×3 | ×2 | ×1 | never | 1 in 2 |
| River | 🌊 | ×1 | ×3 | ×1 | never | 9 in 10 |

### Ruins

| Ground | Symbol | Food | Water | Weapon find | Real weapon | Seen by a hunter |
| --- | --- | --- | --- | --- | --- | --- |
| Collapsed building | 🏚️ | ×0.2 | ×0.5 | ×1.5 | 1 in 2 | 1 in 2 |
| Ruined store | 🏪 | ×1.5 | ×1 | ×1.5 | 1 in 2 | 1 in 2 |

A ruined store is one of the few places outside the Cornucopia where a real weapon can be picked up off the ground. A collapsed building is almost barren of food.

### Colosseum

| Ground | Symbol | Food | Water | Weapon find | Real weapon | Seen by a hunter |
| --- | --- | --- | --- | --- | --- | --- |
| Dark corridor | 🏰 | ×0.1 | ×0.1 | ×1 | never | 3 in 10 |
| Wide room | 🏰 | ×0.1 | ×0.1 | ×1 | never | always |

Searches in the colosseum round down to no food and no water. You live there on what you already carry, on what you take from the dead, and on sponsor gifts. A dark corridor is the hardest place in any arena to be found by a hunter. A wide room is as exposed as the Cornucopia.

### Meeting other tributes

After everyone has moved, you are told the names of tributes who **stayed** in the square you just walked into. You are not told about tributes who walked in at the same time as you. A tribute who stayed is not told that you arrived.

### Being seen from the sky

The Capitol keeps a trail of your movements. The opening position counts. So does every step you choose, every step that fails because you are already at the edge, the step you take when you flee the bloodbath, and the step a disaster forces on you. Choosing `stay` does not add to the trail.

When your last three recorded movements leave you on the same square, the Capitol announces that square in a public bulletin. The screen you play on shows only what is said to you, so you will not see someone else's bulletin, and you will not see your own. Pushing against the edge is what usually causes the announcement, because each shove is recorded even though you do not move. Camping with `stay` does not.

## The bloodbath

Everyone starts on the Cornucopia. You either run in, or you run away.

**Run towards.** You always come up with a real weapon, drawn at random from the list below. Then, if any other tribute who also ran in is still alive, you kill one of them outright. There is no attack roll and no loot: their new weapon dies with them. You gain a large measure of sponsor approval (30 hype). The order is random. Someone ahead of you may kill you first. A tribute killed before their own turn never receives a weapon and never kills anyone. Survivors of the charge stay on the Cornucopia until the first real movement.

**Run away.** Seven times in ten you get clear, and you take one random step off the Cornucopia. You do not come away armed. The narration may say you fled far. It is one square.

Three times in ten you are caught. A surviving tribute who ran to the weapons strikes you with that new weapon, at double damage, using the normal rules of combat (so a killing blow is looted, and both of you can gain sponsor approval). If you live, you still take that one random step.

If nobody ran to the Cornucopia, there is no one to catch you, and every escape succeeds.

Double damage from a fresh weapon is often fatal. You have 10 health. A trident or a bow deals 5, doubled to 10. An axe, a sword, or a machete deals 4, doubled to 8, and leaves you at 2. Anything else on the Cornucopia list deals 3, doubled to 6, and leaves you at 4.

## The four actions

Actions are settled square by square. In a square, tributes who are not hunting act first. Hunts land afterwards. A tribute who has already been killed is no longer there to be struck.

### Hunt

You search the square you are standing on. Hiding tributes are invisible to you. Everyone else is noticed or overlooked according to the ground (the "seen by a hunter" column). If you notice nobody, the hunt ends. If you notice one or more, you attack one of them at random. You do not pick the name.

By day, a swing connects 7 times in 10. By night, that falls to about half (7 in 10, reduced by the night, which comes out to just under 1 in 2). A miss deals no damage and does not interest the sponsors. Night does not reduce the damage of a blow that lands.

Damage is your best weapon's damage, multiplied by what the target is doing:

| The target is | Damage |
| --- | --- |
| Hunting | ×1 |
| Gathering | ×2 |
| Resting | ×4 |
| Fleeing the bloodbath | ×2 |

Hiding is not a multiplier. A hiding tribute is simply not chosen.

A blow that connects and does not kill gives you and your target both a strong gain in sponsor approval (20 hype each). A blow that kills gives you that same gain, plus a further large gain (30), plus all of the approval the dead tribute had stored. You then take everything in their bag. Your kill is counted.

Several hunters in one square each choose their own target. If the tribute you wanted dies before your swing, you find nobody.

### Gather

By day, a search succeeds 9 times in 10. By night, that falls to a bit under 2 in 3 (the same night reduction as hunting).

When a search succeeds, it turns up a weapon instead of rations with a chance of 1 in 5, multiplied by the ground. On the Cornucopia that is 3 in 5. In the ruins it is 3 in 10. On most other ground it stays 1 in 5. If the result is a weapon, the ground then decides whether it is a real weapon or a stick or a stone. Wilderness almost never yields a real weapon. The ruins do, half the time. The Cornucopia always does.

Otherwise you find 1, 2, or 3 units, split at random between food and water, then scaled by the ground and rounded. You might find only food, only water, or both. Gathering does not change your standing with the sponsors.

You still gather even if a hunter in your square is about to strike you. The supplies land in your bag before the blow, and the blow is at double damage.

### Rest

You regain 1 energy, up to 2. The sponsors are annoyed (you lose 10 hype).

You are an easy kill. A hunter who connects deals four times their weapon's damage, which is enough for any real weapon to kill a healthy tribute, and enough for bare hands (1 damage) to deal 4.

If a hunter has already chosen you, you do not rest. You are told you could not sleep. You do not regain energy, and you do not lose sponsor approval for the rest.

Resting by day is allowed. It still restores energy, and it is still dangerous. Only the night drains you for staying awake.

### Hide

Hunters cannot choose you. The night does not make hiding any less effective, because it was never a roll they could fail. They simply do not look for you.

The sponsors hate hiding. You lose 30 hype, whether or not you find anything.

There is 1 chance in 10 that you find something while hidden. When you do, it may be a crude weapon, a rock, a branch, a stone, or a piece of wood, and that weapon is added to your bag. The chance that the find is a weapon uses the same 1-in-5 figure as gathering, scaled by the ground. Unlike gathering, a weapon found while hiding is never a real one.

The arena may also tell you that you found food or water while hiding. Those rations are not put in your bag.

## Weapons

You wield whichever weapon you own that deals the most damage. With an empty bag, you fight with your bare hands for 1 damage.

Real weapons, from the Cornucopia, from a ruin, or from a sponsor:

| Weapon | Damage |
| --- | --- |
| Trident, bow | 5 |
| Axe, sword, machete | 4 |
| Throwing knives, pickaxe, dagger, mace, scythe, spear, chain | 3 |

Crude weapons, from the woods or from a hiding place:

| Weapon | Damage |
| --- | --- |
| Rock, branch, stone, piece of wood | 2 |

A sponsor who sends a weapon always sends a real one, and only if you are carrying none at all.

## Sponsors

Hype runs from 0 to 100. You are not told the figure. You are told how the sponsors felt when it moves far enough to notice:

| Change | What you hear |
| --- | --- |
| 30 or more, up | They loved it. You may also hear that they liked it. |
| 20 up | They liked it. |
| 10 down | They were annoyed. |
| 30 down | They hated it. |

What moves it:

| What happened | Hype |
| --- | --- |
| You kill with a normal attack | +20 for the blow, +30 for the death, plus all of the victim's hype |
| You kill outright in the bloodbath | +30 |
| You land a blow and they live | +20 |
| You survive a blow | +20 |
| You gather | 0 |
| A hunt misses, or finds nobody | 0 |
| You rest, and the rest is completed | −10 |
| You hide | −30 |

At sunset and at sunrise, before you eat or drink, the sponsors may send a gift. The chance is your hype as a percentage: at 40 hype, 2 chances in 5; at 0, never. The check happens twice a day.

A gift is only sent for a need you actually have, and only one need is answered:

| Gift | When you can receive it | What you get |
| --- | --- | --- |
| Water | Your waterskin is empty, and you are not fully quenched | 1 water |
| Food | Your food bag is empty, and you are not fully fed | 1 food |
| Medicine | You are below 10 health | 5 health |
| Weapon | You own no weapon | A random real weapon |

If a gift arrives while your mind is not full, it also restores 1 mental health. That is the only way mental health comes back.

If the roll succeeds but you need nothing on that list, the drone crashes in a tree and you receive nothing. Either way, a successful roll cuts your hype back to 50. A failed roll leaves your hype as it was.

Food or water from a gift can be consumed in the same sunset or sunrise, because you eat and drink just after the gift arrives. You will not be sent food while you still have food in the bag, even if you are about to eat the last of it.

## Night disasters

Every night, during the action, the Gamemakers try to kill everyone standing in one zone of the arena. Tributes outside that zone act as usual. Tributes inside it do not: their hunt, search, rest, or hiding is cancelled, and they flee.

The four zones are not four equal halves, and two of the names do not match the compass.

- **North** is only the northernmost row.
- **South** is the Cornucopia's row and both rows south of it.
- The zone called **east** is the Cornucopia's column and both columns to its west.
- The zone called **west** is only the easternmost column.

A square can sit in more than one zone. The single square one step north and one step east of the Cornucopia sits in none of them. A disaster never strikes there.

A zone with nobody in it is ignored. A zone that already contains every living tribute is ignored, so the Gamemakers will not knowingly wipe out the whole field at once. If every zone is ignored, the night is ordinary and everyone acts.

Otherwise a zone is picked at random, weighted toward low sponsor approval. Among tributes standing in a zone, a low average hype makes that zone likelier. If those tributes have no sponsor approval at all, the zone is weighted by how many of them are there. This is what the Capitol means when it says that sponsors who do not like you are how the Gamemakers learn to hate you.

If you are in the zone, you are told a deadly event is happening. You then run one random step, in any direction the edge of the arena still allows. You do not choose the direction.

- If that step is still inside the zone, you die.
- If that step leaves the zone, you survive 4 times in 5. The fifth time, you stumble and die anyway.

On a thin edge, such as the northern row, most of the random steps keep you in the fire. Leaving is not the same as living.

## What you learn, and what you do not

You are told:

- The day or the night, and when the sun sets or rises.
- The map of squares you have already seen, and the name of the ground under your feet.
- Your food, your water, and the weapon in your hand, each time you must act.
- The names of tributes who stayed where you just arrived.
- Blows you land and blows you take, including the weapon and your health afterwards.
- When your rest is interrupted, when a search fails, and when a hunt finds nobody.
- Hunger, thirst, exhaustion, and the approach of madness, in words rather than figures.
- Whether the sponsors loved, liked, were annoyed by, or hated what you did.
- A gift that reaches you, and the moment a drone meant for you crashes.
- That a tribute has fallen, at the moment it happens.
- At sunset, the names of the dead since the last sunset, and how many tributes are still standing.
- That you have won, when you are the last one alive.
- That you are dead.

You are not told the other tributes' health, bags, or sponsor approval. You are not told who else walked into your square. You are not told who killed whom unless you were the killer or the one who died. You are not given a number for your own hype.

## How you die

| End | When |
| --- | --- |
| Killed | A blow, or an instant death in the bloodbath, brings your health to 0. The bloodbath's instant deaths do not use health at all. |
| Thirst | Four checks with nothing to drink, starting from a full meter. Sooner, if you were already thirsty. |
| Hunger | Six checks with nothing to eat, starting from a full stomach. |
| Hazard | A night disaster catches you, or you stumble while escaping one. |
| Madness | You keep spending nights awake after your energy and then your mind are gone. |
| The last of your health | If you are somehow still marked alive at 0 health when the sun moves, you die then. |

The last living tribute is spared the sunset and sunrise checks. The Games would rather have a victor than a flawless ledger. That protection does not cover a disaster, a wound, or the bloodbath. It only stops the last tribute from starving, thirsting, or losing their mind in the same breath that made them last.

## How you win

Be alive when nobody else is.

The bloodbath hands a real weapon to anyone who runs in and lives, and it leaves that weapon on the dead, where nobody can loot it. After that, food and water leave your bag on a clock you do not control. Medicine exists only as a gift. Gifts go to tributes the sponsors already enjoy, and the sponsors gain approval from blood more than from a quiet camp. Hiding keeps you off a hunter's list and costs you their favour, which is also what draws the Gamemakers at night. Rest keeps you sane and makes you the easiest target in the square. The ground under you decides whether a day of searching was worth standing where a hunter can see you.

## Remarks from the Capitol that are actually true

The rest of what the Capitol says between beats is advertisement. These lines match the arena:

- Resources are harder to find at night.
- Attacking is harder at night, and so is being hit, because the same roll covers both.
- Staying awake at night tires you.
- Medicine is the only way to recover health.
- The sponsors like action, and they love violence.
- You are vulnerable while you gather, and more vulnerable while you rest.
- One morsel fills you. One drink quenches you.
- Sponsor approval is worth having.
- The Cornucopia is where the weapons are.
- If the sponsors do not like you, the Gamemakers will hate you.

The Capitol also suggests that you might find rations while hiding. You might be told that you did. Check your bag before you trust it.
