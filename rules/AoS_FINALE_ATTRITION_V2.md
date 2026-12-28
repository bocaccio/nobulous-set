# The attrition finale, v2

**STATUS: PRINTED AND DEALT SINCE 2026-12-26, AND STILL NOT MEASURED.**
It revises `rules/AoS_FINALE_ATTRITION.md` after a conversation on
2026-12-26; where the two disagree, this one is newer.

The cards exist: `generator/build_aosfinale.py` renders five `AoSF_*`
decks, [`aos.html`](aos.html) is the book to play from, and
`Start the Finale` on the AoS panel deals them. They REPLACED the AoSD
draft kit rather than joining it.

**AND IT IS THE AoS ENDING, NOT A KIT, SINCE 2026-12-27.** It had a book of
its own - `aos_finale_attrition.html` - while it was a draft beside the
shipped stages ending, and for that whole time the book in the AoS bag
described an ending no button had started. The finale is a chapter of
`rules/aos.html` now, the double-sided Assembly cards have left the print,
and the five decks are in the AoS and NRJ booklets. What that leaves open
is the LADDER: 66.3 / 49.8 / 38.2 / 24.3 was measured through the stages
ending, which is now the ending nothing describes.

**IT IS MEASURED SINCE 2026-12-27** - `simulation/aosatt.py`, with the
figures in `simulation/aosatt.txt`. `simulation/aos.py` could not represent
this finale, so the model sits beside it and reuses only the construction
phase. The numbers in THIS document are still arithmetic from its own rules
and are not measurements; the model's are.

**AND THE FIRST THING IT SAID WAS THAT THE TURN-SEQUENCE SIDEBAR WAS WRONG -
AND THE BOOK IS FIXED, 2026-12-27.** This document's own sidebar below still
reads "One flip only treads water... A threat turn needs two or more flips to
gain time", and that is the wrong threshold: two flips put two cards back and
step 6 turns one straight to Imminent, so a two-flip turn buys +1 card of
runway for a whole turn spent - break-even on time before the dice. Three
flips is the first turn that gains, and three flips is 9 successes. A player
following that sidebar reads 3.89 mean |off| against the peg; one who defends
the row only when the next advance would end the game reads 2.81, and one who
never touches the row reads 2.94. Every arm fails the 2.10 bar, and the gap
between them is 6.2 points at Hard.
  `rules/aos.html` now teaches the three-flip threshold and tells the player
to spend the payload rather than hold the row, and `build_aosfinale.py` pins
that sentence to 3 x `THREAT_FLIP` so it cannot drift back. The sidebar in
THIS document is left as written, because it is the design as Jon approved it
and the correction belongs in the book.

**WATCH-FOR #1 AND #2 ARE ANSWERED.** Stalling is real but is a PLAYER
error rather than a free lunch - a policy that holds the row every turn
never wins a game at all. Easy is indeed flat: 74.0% with 0.01 threat turns
a finale and nobody dying to anything.

**TWO THINGS THE BUILD DECIDED AGAINST THIS DOCUMENT**, both because Jon
asked for construction to stay as it was:

- **The third Build slots are not printed.** The table below gives Control
  Array, Power Regulator and Load Frame a third colour; the cards carry the
  shipped two-slot fronts, asserted against `aos.ASSEMBLIES`. A card asking
  three Programs is a construction change however it is described.
- **So three effects are unpriced.** Fine Control, Steady Current and
  Reinforce were designed against that premium and now sit on ordinary
  two-slot cards.

Each item is marked:

- **[DECIDED]** - Jon stated or accepted it.
- **[PROPOSED]** - drafted to fill a gap. Not yet reviewed by Jon.

"Worth N dice" figures are rough arithmetic at 0.77 successes per die,
the pool average, with no extra STR rolls. They are not measurements.

---

## Setup

| Rung | Missions | Approaching at start | Turns before loss, no flips |
|---|---|---|---|
| Easy | 3 | 4 | 10 |
| Standard | 4 | 3 | 7 |
| Hard | 5 | 2 | 5 |
| Nobulous | 6 | 1 | 4 |

- [DECIDED] Mission count is set by difficulty, 3 to 6. It is no longer
  tied to advanced elements.
- [DECIDED] Five threat cards, never removed. Those not Approaching start
  Imminent.
- [DECIDED] Payload is 3 cards, carried over from the kit. An advance
  with no card left to discard loses.
- [DECIDED] Start the finale with 3 HP. Read as a floor: raise HP to 3 if
  it is lower, and keep anything higher.
- [PROPOSED] Start with all 17 unit dice available. REC and STR carry over
  from construction (base 3 REC, 2 STR).
- [PROPOSED] Deal the missions face down and reveal the top one. After
  completing a mission, reveal the next at the start of your next turn. A
  failed mission stays face up until it is completed.
- [DECIDED] Technician abilities stop at construction. The Assembly
  effects are the finale's abilities.
- [PROPOSED] Limitations, element capacities and required-color dots are
  not used in the finale.

## The turn

1. **Commit** to threat or to the mission. Never both. [DECIDED]
2. **Roll.** Commit any number of dice and make normal STR rolls, up to
   your STR. [DECIDED: the 20 Strong version]
   After each roll, set aside the hits you want to keep. If you have a
   roll left, you may add dice from your pool, then reroll everything not
   set aside.
3. **Resolve.**
   - *Threat:* every 3 successes flips one Imminent card to Approaching.
     [DECIDED: 3 across the board] Leftovers are lost. [PROPOSED]
   - *Mission:* see below. Completing the last mission wins immediately.
4. **Exhaust** every die committed this turn, hit or miss. [DECIDED]
   Assembly and mission effects resolve after this step, so "recover"
   can return dice you just used. [PROPOSED]
5. **Recover** dice equal to REC, your choice of dice. [PROPOSED]
6. **Advance.** The rightmost Approaching card flips to Imminent. If all
   five are now Imminent, the payload advances and the row resets with one
   fewer Approaching than the last reset, minimum 1. [DECIDED]

> **Step 4 replaces the construction exhaustion table for the finale,**
> including "exactly meet Target, recover 2". It is how the published
> 20 Strong games work: every committed die exhausts, then you recover.

> **The STR roll differs from AoS construction,** where an extra roll
> rerolls a whole element. The version here is the core 20 Strong rule and
> matches BAT.

> **One flip only treads water,** because step 6 flips one straight back.
> A threat turn needs two or more flips to gain time.
>
> **[SUPERSEDED 2026-12-27 - two is break-even, not gaining.]** Two flips
> against one Advance leave you ONE card ahead for a whole turn spent.
> Three is the first turn that gains. `rules/aos.html` teaches three.

## Winning and losing

- **Win:** complete every mission. [DECIDED]
- **Lose:** the payload advances with no Payload card left. [DECIDED]
- **Lose:** Health reaches 0. **A failed mission costs 1 HP.** [PROPOSED,
  replaces losing when the dice run out]

**An empty pool is not a loss.** You may commit no dice, which simply
passes the turn: recover, then advance.

> **Why the dice loss went.** Jon asked for a check against the other
> 20 Strong games. The core rulebook, Solar Sentinels, Too Many Bones and
> Tanglewoods Red all state one general loss: Health below 1. None of the
> rules checked makes an empty pool a loss. Running dry hurts because you
> then fail challenges and lose Health. BAT, NAP and NRJ have no dice loss
> either.

> **What this fixes.** With REC 3, a dice loss needed an awkward check
> before recovery. It also gives HP a job in the finale, so +HP rewards
> stay useful to the end. The two clocks still oppose each other: rushing
> missions risks Health, and waiting for dice costs payload.

## Attempting a mission

[DECIDED] Dice pay about two thirds of a typical mission and a Program
about one third. A Program is optional.

**With a Program:**

1. Choose an Assembly with a Program still attached.
2. Spend one of its Programs. [DECIDED: 3 and 2]
   - **Regulated: 3 successes**, then flip it to Overheated.
   - **Overheated: 2 successes**, then remove it from the game.
3. Roll dice for the rest of the Target.
4. **Success:** the mission is complete. You may use that Assembly's
   effect if it has not been used.

**Without a Program:** [DECIDED]

1. Roll dice for the full Target.
2. **Success:** the mission is complete, with no Assembly effect.

**Failure, either way:** lose 1 HP. The dice are spent, and so is any
Program used. [PROPOSED]

> **3 and 2, with 1 as the fallback.** At an average Target of 7, these
> cover 43% and 29%. Overheating still costs something real: a Regulated
> Program gives 5 successes over two uses, an Overheated one gives 2 from
> one. Drop Overheated to 1 only if play shows overheating does not matter.

> **What the no-Program option does.** Running out of Programs is no
> longer a dead end, only expensive. It also lets you save a Regulated
> Program for a harder mission when the current Target is low.

---

## Assemblies

[DECIDED] Single-sided. The effect is printed on the face, so it can be
chosen during construction. Some need three Programs and carry better
effects. Each effect is used once per finale.

[PROPOSED] The table below. Three of eight are three-slot. No Assembly
asks for one color twice, which keeps the existing rule. Draft cards are
built by `generator/build_aosfinale.py`.

| Assembly | Slots | Effect | Best moment |
|---|---|---|---|
| Drive Train | P Y | **Momentum.** Skip Advance this turn. Recover 2 dice. | When the row is about to complete |
| Balance Gyro | P G | **Steady.** Gain 2 HP. | After failures |
| Sensor Array | B Y | **Early Warning.** Flip 2 Imminent threats to Approaching. | Middle |
| Articulated Arm | G Y | **Extra Hands.** On your next mission, you may spend up to 2 extra Programs from any of your Assemblies. | Before a hard mission |
| Traction Module | P B | **Fresh Treads.** Recover 6 dice. | When the pool is low |
| **Control Array** | **B G Y** | **Fine Control.** +1 STR for the rest of the finale. | Early |
| **Power Regulator** | **B G P** | **Steady Current.** +1 REC for the rest of the finale. Recover 4 dice now. | Early |
| **Load Frame** | **P Y B** | **Reinforce.** Return 1 discarded Payload card. Flip 2 Imminent threats to Approaching. | Late |

Slots by color: 5 purple, 5 yellow, 5 blue, 4 green. Two-slot colors are
unchanged from the printed fronts. The three-slot cards each gain one.

Used effects are marked by turning the card sideways, so no token is
needed.

> **Changed from the first v2 draft.** Balance Gyro now restores HP,
> because Health is a loss condition. Its 6 dice moved to Traction Module,
> whose Target reduction overlapped with the Articulated Arm. The Arm now
> uses spare Programs instead of refreshing them: a trio brings at least
> six Programs, so fuel is rarely what runs out.

> **Why Power Regulator also recovers 4.** +1 REC alone returns about one
> die a turn. Over a finale of five or so remaining turns, that is no
> better than a two-slot effect.

> **Why Load Frame also flips threats.** Late in the game the ratchet has
> reached its minimum, so a returned Payload card buys only one more turn
> by itself. The flips also stop the effect being dead in a clean run.

> **Why three slots can work this time.** They were removed on 2026-12-09
> because nothing on the front paid for the third slot. Now the effect is
> visible, and the third Program is extra finale fuel.
> `restore_big_fronts()` tested *repeated*-color third slots. These are
> three different colors, so its figures do not transfer directly.

**Covert Sensor Array** (NRJ, Tier III) [PROPOSED]: slots B Y, same effect
as Sensor Array. It is retained for the Imposter Scenario if you complete
a mission using it. This replaces "run its stage with no failed element",
because the stage no longer exists.

---

## Missions

[PROPOSED] Names and Targets are unchanged from the draft kit. Most
complications referred to rules that no longer exist, or are now far too
strong, so most are rewritten. Draft cards are built by
`generator/build_aosfinale.py`.

| Target | Mission | Complication | Change |
|---|---|---|---|
| 5 | Dead Weight | When revealed, flip the rightmost Approaching threat to Imminent. | Was a payload advance: too severe now |
| 6 | Sealed Corridor | No purple dice may be committed. | Reworded |
| 6 | The Long Haul | When revealed, set aside and reveal another. Attempt it after all others. | Same |
| 7 | Precision Extraction | You get only one STR roll. | One Assembly per mission is now the rule |
| 7 | Service Tunnel | On success, flip 1 Imminent threat to Approaching. | Was a payload step back |
| 8 | Hard Shoulder | On success, skip Advance this turn. | Now needs a success |
| 8 | Open Ground | On success, recover 3 dice. | Threats no longer arrive |
| 9 | Point of No Return | On failure, lose 2 HP instead of 1. | Was two failed missions |

If Dead Weight makes every threat Imminent, the payload advances and the
row resets as usual.

---

## What this replaces

- The advanced Assembly backs and their elements, so the shipped stages
  finale cannot share these cards.
- The six Overheat cards. Overheating now costs a Program its
  Regulated use.
- `AoSD_Reference` text, including the nine Assembly alternative uses.

## Watch for

1. **Stalling.** With 4 REC and extra STR rolls, holding the row every
   turn may cost few dice or none. Fallback: do not recover dice on a
   threat turn.
2. **Easy may be flat.** Three missions against ten turns leaves dice as
   the only pressure. Fallback: start Easy with 3 Approaching.
3. **Three-slot demand.** Three three-slot Assemblies need nine installed
   Programs from a deck of ten. That should be close to impossible.
4. **Buildable offers.** The five-card offer and color floor were tuned
   for two-slot fronts and need rechecking.
5. **Slot colors need a re-sweep.** `generator/aos.py` warns that Build
   color layouts cannot be judged by counting. Rerun `aosbuild.py` with
   these fronts before printing.
