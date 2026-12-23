# Automaton of Shale — the rework, in progress

**NOT SHIPPED. NOT AN OWNER OF ANY RULE.** `rules/aos.html` is still the
game; nothing here has been printed, modelled as live, or measured as a
whole. This records the design decisions taken on 2026-12-17, the figures
that constrain them, and the questions still open, so the next session does
not have to reconstruct them from a transcript.

Measured figures come from `simulation/aosrewrite.py` / `aosrewrite.txt`.
Every dial named below exists in `simulation/aos.py` and defaults OFF.

---

## Why it is being reworked

Two complaints, and they turned out to be one fact.

- *"We built something. What does this thing DO now?"* The installed
  Programs have no mechanical presence in the finale. The Assembly back is
  a fixed card whatever you put in its slots, so the build decides which
  stages you face, not what you face them with. The Program sits in the
  slot turned to show a colour that is never read again.
- *"The monster assembly seems different on paper, but doesn't feel
  different."* A finale stage is entered with about **16 dice available
  against a Target+1 cap that admits about 9**. Every element fills to its
  cap every time, so there is no allocation decision. Games that reach the
  finale win it **94–96%** of the time.

So the finale is a formality with a ~5% tax, and the two complaints are the
same thing: the machine does nothing, and there is nothing to decide while
it does it.

---

## Settled

### The Programming phase

1. **No rounds.** One continuous Program deck; a card that flips goes back
   into it. The deck is the clock.
   *The round count was always inert — four rounds measured 2.8% against
   three at 2.7% and five at 2.5%, and the deck clock alone costs 1.7
   points, all of it falling on "could not build a trio" rather than on
   Health, because losing a round boundary loses a reshuffle and so costs
   information rather than survivability.*
2. **Regulated, no failed elements → install the Program.**
3. **Regulated, one failed element → flip it to Overheated, return it to
   the Program deck, and add one Overheat card to the finale deck.**
   *The flip IS the overheat event — the card is physically turning to the
   side named for it — so this is the most literal placement, not a
   compromise. It is also where the fuel is: a one-failure Regulated run
   lands on roughly 40–45% of first appearances, so a 10-card deck
   generates about 4 Overheat cards a game. Generating only on the
   Overheated side yields under 1 a game unless the retry loop stays, and
   that loop reads 6.7–25.2%.*
   *An Overheat card costs NOTHING during construction — no dice, no
   Health, no card. The whole cost lands in the finale, so this is pure
   anticipatory pressure and it does not move the construction win rate at
   all.*
4. **Two failed elements, either face → the Program is retired from the
   game and you lose 1 Health.**
5. **Only 4–5 Overheat cards exist. If you must add one and none remain,
   you lose.** This is what terminates the Programming phase now that a
   flipped card returns to the deck.
   *It is the right terminator because it is visible and countable on the
   table. The three alternatives were measured and all fail: Health ends
   it at 86–90% deaths, retiring cards destroys the deck (4.2–5.2 of it
   against six slots to fill), and a per-card retry cap only converts a
   retry into a retirement.*
   *It mostly shortens losses rather than adding them: Overheat cards run
   3.3–4.1 a game but only 1.0–1.6 in the games that REACH the finale, so
   the games generating a lot are the games already lost.*

### The finale — reverse tower defense

6. **The three Assembly backs become the board, not the demand.** Each
   back element becomes a slot: its **colour dot still requires one die of
   that colour**, and its **number becomes how many dice fit** rather than
   the total to beat.
   *This is free and it is the whole fix. Trio capacity is 18–22 against a
   17-die pool, so the allocation binds every turn — against today's ~9 of
   ~16, which is why no decision exists. No printed number is retuned.*
   *It also dissolves the colour trap: three of the 84 trios demand five
   green dots against a four-green pool and cannot be allocated at all
   today, and nineteen more demand exactly four of one colour. As
   capacities, a colour you cannot cover is a slot you cannot fill — a
   disadvantage, not a dead game — which retires the required-colour
   shortfall that currently fails a whole stage.*
7. **Overheat cards raise the next mission's Target.** On revealing one,
   keep revealing until a mission appears; that mission's Target rises by
   **+1 per Overheat card revealed**, to a **maximum of +2**.
8. **Scoring is binary**: a mission is completed or it is not. There is
   no partial credit and no accumulating score.
9. **The difficulty rung sets a FAILURE ALLOWANCE** — complete all but N
   missions — taking the place the rounds column would have had.
   *Settled 2026-12-17, replacing an accumulating points total. The total
   inverted the element count: more missions against a fixed total made
   each mission worth less, so a three-element trio was SAFER, and with
   capacity and Overheat stacking pointing the same way the trio choice
   collapsed from a trade into a right answer. An allowance scales with
   the mission count instead — at an allowance of 2, a 6-mission trio must
   complete 4 of 6 and a 9-mission trio 7 of 9, so more elements means a
   higher required FRACTION and three-element backs are the hard pick
   again, exactly as today. Binary scoring is native to it, and the
   grammar matches the construction phase's "at most N failed elements",
   so one rule shape covers the whole game.*
   *What it costs: an allowance is not a climb. The mission deck becomes a
   gauntlet to survive rather than a track to advance along, which is
   thinner than the reverse-tower-defense sketch's "ten mission progress".*
   **AND MEASURED 2026-12-17, THAT COST IS NOT THINNESS — IT IS THAT THE
   THREATS CANNOT MATTER.** The track was a SECOND LOSS CONDITION that
   threats fed directly. Without it the finale has one loss condition, too
   many failed missions, which threats reach only indirectly through dice -
   so they are permanently second-order and no rate, fuse, cost or bite
   makes holding the line worth doing. Dropping the track removed the thing
   the line was ever protecting.*
   *This gives the ladder a SECOND AXIS. Today AoS's entire difficulty is
   the deck mix, which only shapes construction; the Imposter finale has
   been cut on two axes since 2026-11-16. The upside is that the mix stops
   having to carry everything — that pressure is what put the Engineer 0.4
   below the 47% band floor. The cost is that all four rungs get
   re-pegged, which the finale change forces anyway.*
10. **The number of missions equals the number of elements across the
    three built Assembly backs** — 6, 7, 8 or 9; five backs carry two
    elements and four carry three, mean 7.1.
    *This preserves what the element count already means. Three-element
    backs are the cruel ones, the flat fronts exist to conceal which is
    which, and reading the front's `Advanced colors` line to dodge them is
    worth +1.76 to an experienced player — which is what retiring the
    look-alike pairs on 2026-12-15 bought. A rework where element count
    stopped mattering would throw that away.*
    **MEASURED 2026-12-17, IT DOES NOT PRESERVE IT — IT REVERSES IT.** A
    three-element back brings 7–8 capacity where a two-element back brings
    6, and the extra capacity more than pays for the extra mission. The
    element count still matters and now rewards the cruel-looking card, so
    the +1.76 an experienced player gets from reading the fronts points the
    other way under this finale.*

---

## Open

### Needs a decision before anything can be measured

- ~~The Overheated side's one-failure outcome~~ — **SETTLED as *retry* on
  2026-12-18.** The published ladder was measured on it and stands; the
  length objection below does not survive measurement, and the recommendation
  for the other branch rested on `OVERHEAT_ON_FLIP` being true, which it has
  never been in any measured configuration. See "The branch, settled" at the
  end of this file. The two candidates as they were argued:
  - *retry* — return it to the deck again, as originally proposed. Keeps
    "it must be completed and installed", but measured 6.7–25.2% because
    the loop multiplies exposure to the only thing that retires a card:
    the game runs 15–21 Programs against the shipped 10, each one another
    Catastrophic roll.
  - *install it damaged* — a one-failure Overheated run installs. Lands on
    the economy that measured 44.2% at a 14-card deck, and termination is
    guaranteed at two appearances a card. **Recommended**, now that the
    Overheat cards are generated on the flip and no longer depend on this
    branch for fuel.
- ~~A mission's base Target~~ — priced at **5** on 2026-12-17, see "Pricing
  the Target" below. Costs for threats and Assembly effects can now follow.
- ~~The allowance per rung~~ — **SETTLED at 2 flat on 2026-12-18**, and the
  3 / 2 / 1 / 0 proposal loses badly: it takes the shape error from 1.70 to
  **16.54**, lifting Easy by 8.2 points and dropping Nobulous to **5.8%**
  against a 17.7% peg. The allowance is too powerful a dial to vary by
  rung; composition carries the rungs. See `simulation/aosprereq.txt`.
- ~~Mission points per mission and the total per rung~~ — dissolved by the
  allowance. Missions need no printed point value, which makes the mission
  card a Target and little else.
- **The security deck's identity and size.** The cheapest candidate is the
  Programs you did not install: already in hand, already carrying values
  and colours, and thematically the systems that did not make the cut.
  A new deck is the alternative and costs art, a `CARD_MANIFEST` entry, a
  TTS deck, and — the Wake-Up card lesson — a `pack.py` `GAMES` entry in
  the same change that renders it.

### Design work not started

- ~~What each Assembly's successes DO~~ — drafted 2026-12-17, see
  "The nine Assembly effects" below. Still needs costs in successes, which
  wait on the mission numbers.
- **Whether the six installed Programs become one-shot abilities** via
  their printed Program Rewards, gated by face: a Regulated part's Reward
  available, an Overheated part's not. Six parts, six abilities, chosen
  during construction, with no new text on a Program card. `rec3` is
  literally "recover dice", which answers the requirement that the player
  always feel they have resources.
- **Whether dice return at end of turn.** AoS already prints "allocating
  dice is not spending them"; carrying that into the finale means the pool
  erodes from threats that get through rather than from use, which is the
  tower-defense shape and stops the player facing an empty pool.
- ~~**The turn loop itself**~~: threat arrives, standing threats advance,
  allocate, roll, spend successes on progress or on threats, recover.
  **Designed and priced 2026-12-17** — `FINALE_THREATS` and five dials, in
  `simulation/aosthreat.txt`. It works as pacing and **it does not produce
  a decision**: see the section at the end of this file, which finds that
  "one Assembly a mission" is what forecloses the trade.
- **The payload ratchet** — reserving a die each turn once the payload is
  secured, so the back half is harder than the front. **It lost its
  trigger**: the sketch keyed it to "five progress" and there is no
  progress track any more. The replacement is a mission count — once half
  your missions are completed — but that has to be stated, not assumed.

---

## Scale, for whoever puts numbers to this

- The pool is **17 dice** (4 Purple / 4 Blue / 4 Green / 4 Yellow / 1 Red),
  less whatever construction left exhausted. Red can never satisfy a
  colour dot.
- The whole pool rolled once is worth **13.17 expected successes**, about
  0.775 a die. Sixteen dice placed yields roughly **12 successes a turn**,
  so a seven-turn finale produces on the order of 85 successes to spend.
- Trio capacity is **18–22**; individual backs run 6, 7 or 8.
- Base Technician is **2 HP / 2 STR / 3 REC**, Health capped at 6 and
  raised only by a Program Reward.

## What the rework must not quietly break

- **NRJ's Tier III carryover.** AoS contributes 6 Backdoor Routines and the
  **Covert Sensor Array**, whose entire retention condition is "build it
  and run its stage *Erase the Audit Trail* with no failed element". If
  stages stop existing, that condition needs replacing, and so does the
  ninth Assembly's reason to be a separate card.
- **The Assembly backs' art and flavour.** Reading the backs as capacities
  keeps all nine cards, their flavour text, and the duplex print
  relationship. A design that discards the backs throws away nine designed
  cards and the Tier III card with them.
- **The 47% community band.** AoS has already lost one Technician to its
  floor; a re-peg on two axes should check the per-Technician spread, not
  just the mean.

---

## The nine Assembly effects

Drafted 2026-12-17. Each effect is read off that back's own name and
flavour line; none is invented from scratch, and none needs new art. Costs
in successes are deliberately absent — they wait on a mission's base
Target, which is still open.

> **PRICED 2026-12-17, once the track settled the Target at 6 — and only
> two of them can be priced in successes.** One success a turn is worth
> +7.7 points and the second +0.8, so **the band is one success wide**;
> against that, *Correct a Heading* costs 1.06 and *Place a Fragile Load*
> 0.90, while five effects are worth a fraction of the only unit there is.
> **Three are worth nothing at all** and **two are the same card at the
> shipped threat rate.** Full table and argument in
> `simulation/aosprice.txt`; the claims below are marked where measurement
> contradicts them.

### The rule that makes the set work

**Every Assembly's successes may always go to the mission. Each Assembly
also has ONE named alternative use.** The decision each turn is, per
Assembly, mission or effect.

This is not decoration. If an Assembly's effect were its only output, a
5-card offer could show five Assemblies that score no progress and the
game would be unwinnable off the deal - the AoS dead-deal problem in a new
place. Making progress the floor and the effect the alternative removes it
outright, and it restores the dual sink the reverse-tower-defense sketch
started from: progress, or hold the line.

### The nine

| Back (Assembly) | Slots | Cap | Named alternative use |
|---|---|---|---|
| **Rapid Approach** (Drive Train) | B3 G3 | 6 | **Spends before threats advance.** Reaches the target before the warning becomes an alarm. |
| **Correct a Heading** (Control Array) | P2 Y4 | 6 | **Move successes between Assemblies after the roll.** The heading corrects itself and nobody admits it was wrong. |
| **Recover from a Stumble** (Balance Gyro) | B3 Y3 | 6 | **Absorb one threat activation.** The stumble is absorbed on the second step. |
| **Unobserved Entry** (Sensor Array) | P4 G2 | 6 | **Stop a threat arriving, or remove one before it advances.** Cameras loop and the corridor never learns it was occupied. |
| **Carry a Moving Load** (Load Frame) | G3 G2 Y3 | 8 | **Carries the payload; the reserved die comes off this Assembly, not the pool.** The crate arrives upright, having objected throughout. |
| **Sustain Peak Output** (Power Regulator) | P3 P2 B2 | 7 | **Recover exhausted dice.** Output holds flat for the full duration. |
| **Place a Fragile Load** (Articulated Arm) | P2 B3 B2 | 7 | **Bank successes between turns.** It waits to be told it may let go. |
| **Cross Broken Ground** (Traction Module) | G3 Y3 | 6 | **Ignore an Overheat rise on a mission it funds, and take the cost.** The ground is crossed. Some of it is carried along. |
| **Erase the Audit Trail** (Covert Sensor Array) | P2 G3 G2 | 7 | **Remove an Overheat card from the finale deck.** The ledger agrees with itself again. |

### Why these nine, and not nine others

- **The jobs are covered without duplication**: progress is the floor on
  all nine; threats get a preventer (`Unobserved Entry`) and an absorber
  (`Recover from a Stumble`); the economy gets `Sustain Peak Output`;
  **— MEASURED 2026-12-17, THE PREVENTER AND THE ABSORBER ARE THE SAME
  CARD.** At the shipped rate of 1, with a fuse of 2, the threat that
  activates *is* the one that arrived two turns ago, so stopping an arrival
  and absorbing an activation remove the same event: +2.8 and +2.8 at bite
  1, +4.5 and +4.5 at bite 3, +5.4 and +5.4 at bite 5, identical to a
  decimal. They separate only at rate 2, and then by half a point. **And
  `Sustain Peak Output` is worth nothing at every dial tested** — +0.0 to
  +0.5 across five arms — because activations are rare and recovery 2 a
  turn already outpaces them.
  flexibility gets a mover (`Correct a Heading`) and a bank (`Place a
  Fragile Load`); the payload gets its hauler; and the Overheat cards get
  a permanent answer and a local one.
- **The two Overheat answers are not redundant.** `Erase the Audit Trail`
  removes a card from the deck - prevention, permanent, helps missions you
  have not seen. `Cross Broken Ground` ignores the rise on the mission in
  front of you - reaction, local, costs something. Different timing,
  different price.
  **They are not redundant with each other; they are both redundant with
  the game.** Both price at 0.00–0.05 successes. An Overheat card is a turn
  on which no mission is attempted, the raise it causes is capped at +2 and
  resets each mission, and the pile is small. There is almost nothing there
  to answer. **Measured as a distribution, it is worse than cheap:** 90.2%
  of Easy finales carry **no Overheat card at all**, and 79.3% / 73.0% /
  67.1% of Standard, Hard and Nobulous ones. The mean (0.23 / 0.65 / 0.92 /
  1.47) describes no game anyone plays. Those two effects are not cheap
  cards but **blank ones**, and the +2 cap binds only on the 3-or-more
  tail — 3.0% of Easy finales against 19.6% of Nobulous. As difficulty
  texture the pile grades correctly; it is as card content that it fails.
- **`Place a Fragile Load` is the counter to binary scoring.** Banking
  successes between turns is the only way to assemble a total larger than
  one turn's output, which is what a mission at +2 demands. The mechanic
  already exists in AoS's vocabulary - the `link` Technician banks a
  success from an element that cleared with room - so it needs no new
  concept.
- **`Correct a Heading` is the insurance.** Binary scoring's danger is
  landing one short and losing the whole mission; this is the card that
  makes a mis-allocation recoverable. Note its Y4 slot, the second largest
  in the set, which makes it cheap to over-fund with yellow.
- **`Sustain Peak Output` is the answer to "don't demoralize me"** (Jon,
  2026-12-17): the player must "feel like they still have enough resources
  (dice) to proceed with the game with the hope of gaining back some dice
  via card effects". This is that hope, printed on a card.
- **`Erase the Audit Trail` gives the Covert Sensor Array its reason to
  exist** in the new structure. The open dependency above is that its NRJ
  retention condition names a stage that may stop existing; an effect that
  erases the record of the damage is the same fiction and survives the
  rework.

### The element count, and what the concealment does not fix

**The element count's meaning inverts.** Three-element backs carry MORE
capacity (7-8 against 6) and bring MORE missions. Today they are the cruel
ones - more elements to pass - and the flat fronts exist to conceal which
is which, with the front's `Advanced colors` line worth +1.76 to a player
who learns to read it AWAY from them. Under the rework the read points the
other way.

**SETTLED 2026-12-17: the flat fronts keep concealing.** The read still
pays whichever way it points, and a reward for expertise reads better than
a tax on ignorance. No art changes.

**AND THAT IS NOT THE PROBLEM.** The problem is not which way the read
points, it is whether a read is still a DECISION. Three mechanisms all
favour three-element backs at once:

- **Capacity.** 7-8 against 6.
- **Granularity.** More missions against a fixed points total means each
  mission is worth less, so a single failure costs less.
- **Overheat stacking.** Four Overheat cards spread across nine missions
  stack less often than across six, and under a +2 cap stacking is the
  dangerous part. More missions is SAFER.

Against that, one cost: a three-element back commits three colour dots
rather than two, and four of them demand a DOUBLE (Load Frame two green,
Power Regulator two purple, Articulated Arm two blue, Covert two green).
A trio of Load Frame, Covert and Articulated Arm locks all four green dice
into dots. But a dot-committed die is still IN a slot doing work, so the
cost is flexibility, not throughput - and that does not outweigh three
advantages.

So the trio choice would collapse from a trade into a right answer, which
is worse than the inverted read and cannot be fixed by concealing it.

**THE FIX: scale the requirement with the mission count.** Set the
difficulty rung's number as a FAILURE ALLOWANCE rather than a points
total - complete all but N missions, N by rung. Then:

- more elements means more missions means more to complete, so
  three-element backs are the hard pick again, exactly as today;
- the `Advanced colors` read keeps its current direction, so the
  concealment goes on hiding a penalty and nothing about the fronts needs
  rethinking;
- binary scoring is native to it - each mission is already pass or fail;
- the grammar matches the construction phase's "at most N failed
  elements", so it is one rule shape across the whole game;
- and it still occupies the slot the rounds column would have had, one
  number per rung, which is what "mission points tied to difficulty" asked
  for.

This REINTERPRETS settled decision 9 rather than contradicting it: the
rung's number becomes an allowance instead of an accumulating score. The
cost is that an allowance is not a climb - the reverse-tower-defense
sketch wanted a progress track to advance along, and "do not fail too
much" is a thinner feeling than "nine of ten". If the progress track
matters more than the trio trade, the alternative is to print a capacity
on each back independent of its element count - but that re-prices nine
cards and throws away the property that made the capacity reading free,
namely that the printed numbers already sit where they need to.

---

## What the allowance settled on its own

**The write-off budget now exists.** The open question was that a mission
raised to +2 and left uncompleted costs its whole value, so the player
needs an explicit way to abandon one - the triage decision the
construction phase has and the staged finale does not. **The allowance IS
that budget.** At 2 you may deliberately abandon two missions, and
choosing WHICH two, knowing an Overheat card may raise one you were
counting on, is the decision the finale has never had. It did not need a
new rule; it fell out of the difficulty dial.

**And it gives the Overheat cards their teeth in a legible currency.**
Four or five cards across 6-9 missions raises roughly half of them, and at
Standard the player holds two write-offs. So each badly stacked mission
threatens to spend one. The pile on the table and the allowance on the mat
are the same clock read from two ends, which is what a doom counter should
feel like.

---

## Pricing the Target, 2026-12-17

Exact distributions, not simulation: every die is a d6 and the pools are
small, so each figure below is a convolution and not a sample. Dice are
purple [1,1,1,1,2,0] EV 1.000, blue [1,1,1,2,0,0] 0.833, green
[1,1,2,0,0,0] 0.667, yellow [1,2,0,0,0,0] 0.500, red [1,1,1,1,1,2] 1.167;
the 17-die pool is EV 13.167.

### A mission's base Target is 5

Binary scoring prices against a PERCENTILE, never a mean: a Target set at
the expected value is a coin flip. And the unit that pays a mission is a
whole Assembly's output, not an arbitrary handful of dice, so the Target
has to sit against what ONE Assembly produces.

Filled first out of a full pool - its colour dots committed, then the best
free dice - each back clears 5:

| back | cap | dice | EV | >=5 | >=6 (+1) | >=7 (+2) |
|---|---|---|---|---|---|---|
| Cross Broken Ground | 6 | G Y R P P P | 5.33 | 69.7% | 43.7% | 21.4% |
| Recover from a Stumble | 6 | B Y R P P P | 5.50 | 74.6% | 48.3% | 24.2% |
| Rapid Approach | 6 | B G R P P P | 5.67 | 78.5% | 53.5% | 27.9% |
| Correct a Heading | 6 | P Y R P P P | 5.67 | 79.5% | 52.8% | 26.9% |
| Unobserved Entry | 6 | P G R P P P | 5.83 | 82.9% | 58.3% | 31.1% |
| Erase the Audit Trail | 7 | P G G R P P P | 6.50 | 90.0% | 72.8% | 48.8% |
| Sustain Peak Output | 7 | P P B R P P B | 6.83 | 93.8% | 80.6% | 58.1% |
| Place a Fragile Load | 7 | P B B R P P P | 6.83 | 93.8% | 80.6% | 58.1% |
| Carry a Moving Load | 8 | G G Y R P P P P | 7.00 | 92.9% | 79.8% | 59.7% |

**Why 5 and not 6 or 7.** At 5 a well-fed Assembly clears 70-94% and a
thinly fed one does not, so funding IS the decision. At 6 the worst back
is 43.7% and the mission needs two Assemblies, which leaves one for
everything else. At 7 only the big backs can do it alone.

> **THIS WAS REASONED FROM A FINALE WITH NO THREATS, and at base 5 funding
> is NOT the decision** — measured 2026-12-17, one Assembly suffices so
> reliably that a commit policy allowed to use two or three still commits
> **1.05–1.19**. "Needs two Assemblies, which leaves one for everything
> else" is only a defect while the leftover Assembly has nothing to do;
> with threats it has the line, so that is the trade rather than the flaw.
> Target 6 and 7 are what give the commit margin an interior optimum at
> all. See `simulation/aosthreat.txt`.

**And the Overheat rise bites at 5 without being lethal.** +1 takes a
typical back from 78% to 54% and +2 to 31%, so a +1 mission is a hard ask
and a +2 is usually a write-off - which is what the allowance is for.

**The back you built shows up here for free.** Cross Broken Ground clears a
base mission at 69.7% and Carry a Moving Load at 92.9%: a 23-point spread
out of capacity alone, with no card text. That is "what does this thing
DO" answered in the arithmetic.

### The third Assembly starves, and that is the game

Capacity is 18-22 against 17 dice, so somebody always goes short. Fill
greedily and the last Assembly gets the dregs - measured across three
trios, a third Assembly left with EV 1.00, 1.50 or 2.83 and no chance at
all of clearing 5:

```
  Rapid + Correct + Recover      5.67 / 4.67 / 2.83
  Carry + Sustain + Place        7.00 / 5.17 / 1.00
  Rapid + Carry + Erase          5.67 / 6.00 / 1.50
```

This is not a fault. Spread evenly and three Assemblies sit near EV 4.4
and each clears 5 at about half; concentrate and two clear it comfortably
while the third does nothing. **Two hot and one cold, or three lukewarm,
is the decision every turn** - and it is exactly what a tower defense
should ask, since you cannot man every tower. The surplus the old finale
had is gone and the shortfall replaced it.

### What the finale can and cannot be

At base 5, one Assembly a mission and Overheat cards raising some:

| missions | raised | N=3 | N=2 | N=1 |
|---|---|---|---|---|
| 6 | 0 | 97.6% | 87.5% | 60.6% |
| 6 | 4 | 85.5% | 58.6% | 25.7% |
| 7 | 2 | 89.6% | 67.7% | 34.6% |
| 9 | 0 | 88.6% | 68.4% | 37.8% |
| 9 | 4 | 67.1% | 38.7% | 14.3% |

**The allowance fix is confirmed numerically**: at every allowance and
every raise count, nine missions is harder than six. 68.4% against 87.5%
at N=2 clean. Three-element backs are the hard pick again, so the flat
fronts go on concealing a penalty exactly as they were built to.

> **THIS IS WRONG, AND IT IS THE TABLE ABOVE THAT IS WRONG.** That table
> varied the mission count while HOLDING CAPACITY FIXED, which the real
> cards cannot do: nine missions means three THREE-element backs, and
> those carry caps 8/7/7 where two-element backs carry 6/6/6. Measured on
> the real backs, nine missions reads **97.7%** against six missions'
> **88.5%** at N=2 — three-element backs are the **EASY** pick, by nine
> points. The allowance inverts the element count exactly as the points
> total it replaced did, by a different route. See
> `simulation/aosfinale.txt`.

**AND HERE IS THE CONSTRAINT THAT GOVERNS EVERYTHING ELSE.** To land on
the 46.6% Standard peg, construction must REACH the finale this often:

```
  finale 50%  ->  construction must reach 93.2%
  finale 60%  ->  construction must reach 77.7%
  finale 70%  ->  construction must reach 66.6%
  finale 76%  ->  construction must reach 61.3%
  finale 85%  ->  construction must reach 54.8%
  finale 95%  ->  construction must reach 49.1%   <- today
```

Measured reach is about 46% at a 14-card deck on clean/nocat and about
53% shipped. **So the finale cannot be a 50/50 gate and still hit the
peg** - at 50% it would need a construction phase that almost never fails,
which is not a game. The affordable band is roughly **75-85%**, which is
N=2 at Standard with six or seven missions, and it still demands
construction reach 55-61% against today's 46-53%.

That gap is the next piece of work and it is measurable, not mysterious:
deck size and the install bar are the two levers, and deck 20 already
measured 52.5%. The finale is being made interesting rather than deadly,
and that is the right trade - 95% to ~80% is the whole difference between
a formality and a phase.

---

## Closing the construction gap, 2026-12-17

Standard, 2400 games a cell, seed 20 for every arm - RANKS, does not
place. REACH is what matters: three Assemblies built with Health left.
The finale must then win 46.6/REACH to hit the peg, so reach wants 55-61%.

### First, two corrections

**The gap was wider than reported.** The 44.2% quoted all day came from an
arm with `CF_SETS_ASIDE` False, where two failed elements did NOT retire
the card. Under the settled rule it is **REACH 38.0% at deck 14** and
52.8% at deck 20.

**And `RECOVERY_ON_CLEAN` was swept the wrong way round.** It means only a
clean Program refills the pool - a tightening, not a loosening. Measured
at 2.1% reach with 97.7% Health deaths, which confirms the dial's own
note: the flat REC refill is what holds the pool in equilibrium, and
gating it collapses the game. It is not a lever for this gap.

### The one lever that matters

| at deck 16, supply unlimited | REACH | ran | OHcard | OHpart |
|---|---|---|---|---|
| nothing changed (clean/nocat) | 42.9% | 15.61 | 5.86 | 1.03 |
| the CF costs the card only | 44.8% | 16.57 | 6.19 | 1.05 |
| starting Health 3 | 47.5% | 16.82 | 6.27 | 1.08 |
| starting Health 4 | 50.1% | 17.62 | 6.51 | 1.15 |
| Health 3 + the CF costs the card only | 50.3% | 17.80 | 6.54 | 1.14 |
| **one failure installs on BOTH faces** | **61.6%** | 9.98 | 1.15 | 3.03 |
| **Health 3 + installs on both** | **69.8%** | 10.74 | 1.37 | 3.19 |

At deck 20 the same shape: 52.8% plain, 63.3% with Health 3 and the card-
only charge, **69.5%** with installs-on-both, 75.5% with both.

**Health and the Catastrophic charge are small.** Health 3 is worth +4.6
and the card-only charge +1.9; together +7.4, which takes deck 16 to 50.3%
and still misses the band. **The install bar is worth +18.7 on its own.**

**And it unties the generation knot in the same move.** Installing on one
failure means the card never flips, so `ran` falls 15.61 to 9.98 and
flip-generation collapses from 5.86 to 1.15 - while DAMAGED INSTALLS rise
from 1.03 to 3.03. That is exactly the 2-3 a 4-5 pile wants. The change
that fixes reach fixes the rate.

### But it deletes the mechanic it is supposed to serve

With one failure installing on the Regulated face, a card never flips and
the Overheated side is never played. `OHpart` counts parts STAMPED
overheated, not cards run on the back - so the stamp survives and the beat
does not. Bought that way, the numbers cost the design.

**OVERRULED BY JON, 2026-12-17**, later the same day: "If you complete the
program on the overheated side, you install it as normal. If you fail on
the overheated side, you add an overheat card." So the Overheated face
installs on a CLEAN run only, and generation keys to FAILING there - his
original rule, `OVERHEAT_RETRY`, with no flip-generation. Everything from
here to the end of this section is superseded; it is kept because the
+18.7 measurement still says where the force in this phase lives. See
"Inside Jon's ruleset" below for what replaced it.

**~~THE FIX IS TO MAKE IT A CHOICE.~~** A one-failure Regulated run offers:
install it damaged now, or flip it and send it back for a clean install
later. That brackets between 42.9% and 61.6%, keeps the Overheated side in
play, and is a decision rather than a dice outcome. Jon floated this shape
himself on 2026-12-17 from the other direction - "thinking about whether
there should be an option to not install an overheated program".

It also escapes a trap the fixed rules cannot. **`OHpart` FALLS as the
deck grows** - 1.58 at deck 10, 1.12 at 14, 0.61 at 20 - because a bigger
deck offers more cards to pick clean installs from. So deck size, the
lever that fixes reach while keeping the flip, starves install-keyed
generation: deck 20 with Health 3 and the card-only charge reaches 63.3%
but carries 0.70 damaged parts, not enough for a pile of four. Under a
choice, installing damaged is a decision and not an accident, so the rate
stops depending on the deck.

### What still needs measuring

The choice needs a policy in the model before it can be priced, and the
policy is the design: install when the slot is needed, flip when there is
deck left to wait for. A naive always-install reads 61.6% and a naive
never-install 42.9%; where a real player lands between them is the number
that decides whether Health 3 is needed at all.

---

## Inside Jon's ruleset, 2026-12-17

Settled: Regulated clean installs, one failure flips the card back into
the deck, two retires it for 1 Health; **the Overheated face installs on a
CLEAN run and a FAILURE there adds an Overheat card** and sends the card
back. No flip-generation. `INSTALL_BARS ("clean","clean")` plus
`OVERHEAT_RETRY`.

### Deck size looked exhausted and was not - because it is composition

| | REACH | ran | HP0 | no-trio | OHcard |
|---|---|---|---|---|---|
| deck 16 (2,7,7,0) | 24.0% | 18.62 | 57.7% | 18.3% | 3.13 |
| deck 20 (4,8,8,0) | 40.0% | 18.99 | 51.1% | 8.8% | 2.13 |
| **deck 24 (8,8,8,0)** | **63.4%** | 17.13 | 35.2% | 1.4% | 0.59 |
| deck 26 (8,8,8,2) | 58.0% | 17.28 | 41.3% | 0.6% | 0.51 |
| deck 32, every Program | 45.8% | 18.90 | 53.7% | 0.5% | 0.45 |
| deck 24 + Health 3, CF card only | 73.1% | 19.94 | 24.4% | 2.5% | 1.05 |

**THE GAP CLOSES WITH THE RULESET UNTOUCHED.** Deck 24 reaches 63.4%,
above the 55-61% the peg asks for, with no change to Health, the install
bar or the charge.

**And it is not size, it is ROUTINE COUNT.** Deck 24 is deck 20 plus four
Routine cards; deck 32 adds all eight Volatile and falls to 45.8%. Size
and composition have been confounded above deck 14 all day and this
separates them: the easy class is the lever.

**A HARNESS ERROR, recorded so it is not repeated.** An earlier sweep
listed "deck 24" as (4,10,10,0). Only EIGHT Programs exist per class, so
that mix clamped and the row was deck 20 measured a second time - two
byte-identical blocks, which is the same tell that caught the dial leak in
aosrewrite.txt. A composition is not a deck size; check it against the
printed counts.

### And the tension that no lever escapes

**The Overheat card is generated by FAILURE, and reach is improved by
REDUCING failure.** Every lever that fixes one starves the other, and the
figures above show it three times over: deck 20 carries 2.13 cards at 40%
reach, deck 24 carries 0.59 at 63.4%, deck 24 with Health 3 carries 1.05
at 73.1%. Earlier the install bar did the same thing from the other side -
+18.7 reach, flip-generation 5.86 down to 1.15.

**So the pile size has to be decided AFTER the reach target, never
before.** A 4-5 card pile was priced when generation ran 3-4 a game. At
deck 24 generation is 0.59, so the pile wants to be one or two cards, or
each card has to be much nastier than +1 - a single card carrying the
whole +2, say. The alternative is to key generation to something that is
not a failure, which is a design change and not a dial.

### Where the peg now lands

Deck 24 at 63.4% reach against a finale winning 76-82% - allowance 2, six
or seven missions - gives **48-52% overall against the 46.6% peg**. The
gap is closed and the finale keeps its teeth. What it costs is the
Overheat pile, which at 0.59 a game would sit unused.

### A correction to how this was framed

Win rate was the wrong measure of whether the finale is a real phase.
Today's finale is a formality because it holds NO DECISION - ~16 dice
against a cap admitting ~9, so every element fills itself. The rework
fixes that at any win rate: capacity 18-22 against 17 dice starves the
third Assembly, so two hot and one cold is a choice, and the allowance
makes writing a mission off a choice. A finale won 90% of the time while
making those choices is a different object from one won 95% of the time by
filling slots.

---

## The policy question, settled 2026-12-17

Jon's thesis: 20 Strong does not reward conservative play; the higher the
difficulty the more you must play on the edge; difficulty comes from the
Program composition, and the skill is knowing when to decline a Program.
Four hypotheses were measured against it. **Three are no.**

| at deck 14, Jon's ruleset | REACH | ran | OHcard | EXHfin |
|---|---|---|---|---|
| baseline | 19.1% | 18.16 | 3.39 | 0.39 |
| spread, not greedy | 19.3% | 18.35 | 3.43 | 0.38 |
| push Regulated, careful Overheated (-1,0) | 1.0% | 18.09 | 3.14 | - |
| a Catastrophic needs three failures | 25.7% | 25.99 | 11.18 | - |
| decline on colours, returns to the deck, free | 20.1% | 41.66 | 3.47 | 0.34 |
| decline when the pool cannot fund it, free | 21.6% | 86.71 | 3.25 | 0.30 |
| decline every Unstable, free | 3.7% | 140.05 | 3.72 | 0.34 |

**THE POLICY SPACE IS FLAT.** Greedy and spread differ by 0.2 points, and
the margin extremes are artefacts - the +1 die is load-bearing, not slack,
so at exactly Target an element needs every die to succeed. `players.py`
said this first: "AoS has the least room of the three by construction -
Target + 1 is a RULES cap", and its `strategic` profile, "what Jon calls
the aggressive player", is ALREADY the policy these models run. **So the
19% is not an artefact of timid play.** The gap is structural.

**DECLINING IS WORTH +1 TO +2.5, AND ONLY BY BREAKING THE CLOCK.** `ran`
goes 18 to 42 and then 87; declining every Unstable runs 140 Programs and
reaches 3.7%; declining everything hits the 200-Program guard with no-trio
at 100%. The 2026-11-03 dead-button verdict was priced under rules where
one failure still installed, and both halves of it have moved - but the
answer comes out the same for a new reason.

**AND THAT IS THE THIRD TIME ONE LAW HAS BITTEN.** `CF_THRESHOLD` 3,
"nothing retires a card", and a free return all fail the same way: **in a
game with no rounds, anything that lets a card come back at no cost
removes the clock.** The deck clock only works while every appearance can
resolve the card for good. Write it on the wall before proposing a fourth.

### The dice handoff, measured at last

**EXHfin is 0.30 to 0.44 dice.** The finale inherits a FULL POOL whatever
the policy. The pool is never refreshed - `fresh_dice()` is called in
`__init__` and nowhere else - but the between-Program REC refill tops it
up over ~18 Programs, and the recovery after the LAST construction run is
untouched by every dial here.

So the trade Jon describes from playing the other games - "I want to play
conservatively, but in order to do well you need to be willing to push
your luck", a conservative build arriving dice-poor - **does not exist in
AoS as modelled**. There is no carried cost between the phases at all,
which may be part of why the AoS finale reads flat: nothing you did in
construction is still true when you get there.

**It is a lever if the trade should exist.** Withholding the recovery
after the final construction run would hand the finale a real deficit and
make a clean, cheap build worth something it currently is not. That is a
design change and not a dial, and it is untested.

---

## Dice cannot carry, and the Overheat card is the only cost

**SETTLED 2026-12-17: a failed Overheated run costs an Overheat card and
nothing else.** No burn, no dice price, no second charge.

Measured before the call was closed, so the price is on the record:

| at deck 14 | REACH | ran | HP0 | OHcard | **EXHfin** |
|---|---|---|---|---|---|
| no burn - the printed gradient | 19.1% | 18.16 | 57.5% | 3.39 | **0.39** |
| burn half the allocation | 14.2% | 15.80 | 77.4% | 1.82 | **0.50** |
| burn all of it | 13.6% | 14.99 | 83.0% | 1.35 | **0.36** |

At deck 20: 40.0% / 35.0% / 34.5%, EXHfin 0.38 / 0.30 / 0.35.

**THE BURN BUYS NO CARRY AT ALL.** EXHfin moves from 0.39 to 0.50 and then
back to 0.36, for five points of reach. Burning the whole allocation leaves
the finale with the same full pool as burning nothing.

**AND THE REASON IS GENERAL, so do not try a fourth version of it:
RECOVERY IS A RATE AND A BURN IS AN EVENT.** REC 3 a Program across ~18
Programs absorbs any finite burn long before the finale. What the burn
actually does is make the game harder IN THE MOMENT - Health deaths 57.5%
to 77.4% - and the deficit is gone by the handoff. The only thing that
would carry is cutting the RATE, and that is the dial RECOVERY_ON_CLEAN
already showed collapses the game to 2.1%.

**So dice exhaustion cannot carry in AoS. Full stop.** Not by the burn, not
by withholding the last Recovery - there is nothing exhausted to withhold -
and not by any cost priced on a single event.

**It starves the pile too**, which is the fourth time a lever that fixes
one thing has starved another: generation falls 3.39 to 1.82 to 1.35,
because games die sooner and run fewer Programs.

### What carries instead

The Overheat card. It is generated by exactly the event the design means
to price, it survives into the finale, it is visible on the table the whole
way, and it runs at 2.07-3.43 a game - enough for a pile of four or five.
What it carries is not dice but DIFFICULTY: a mission at +1 or +2 that may
have to be written off against the allowance. The complaint that nothing
from construction is still true in the finale is answered by that pile, and
dice do not have to carry as well.

### And if dice should bind in the finale, that is the finale's own dial

`FINALE_RECOVERY` controls recovery WITHIN the finale. In the staged
finale it was worth nothing - about two dice against a seven-dice surplus.
The rework inverts that: capacity 18-22 against a 17-die pool means the
finale is already short, so a pool that depletes as it is played would bind
every turn. That is dice mattering in the phase where dice ARE the
decision, rather than a deficit inherited from a phase that is over.
UNTESTED in the new structure.

---

## The ladder, and why the clean bar cannot hold it

Two principles, both Jon's, both 2026-12-17: the two phases should feel
about equally hard, so each wants ~68% at Standard; and the expected win
rate should align player type with setup difficulty, so the DIAGONAL of the
policy-by-rung matrix should be roughly flat and the skill gap should widen
as the rung hardens. REACH only - the finale is not in these figures.

| rung | deck | no punt | punt cheap | punt flip | skill gap |
|---|---|---|---|---|---|
| Easy | 10 | 27.0% | 24.7% | 25.4% | -1.6 |
| Standard | 10 | 7.1% | 5.6% | 5.8% | -1.3 |
| Hard | 10 | 1.6% | 1.4% | 1.3% | -0.2 |
| Nobulous | 10 | 0.0% | 0.1% | 0.0% | +0.1 |
| **Easy** | **14** | **54.1%** | 42.3% | 53.7% | **-0.4** |
| **Standard** | **14** | **19.1%** | 18.0% | 19.4% | **+0.2** |
| **Hard** | **14** | **3.0%** | 3.2% | 3.2% | **+0.2** |
| **Nobulous** | **14** | **0.7%** | 0.7% | 0.7% | **+0.0** |

The deck-14 ladder keeps the shipped shape - Easy Routine-heavy, Nobulous
Volatile-heavy - at (7,3,4,0) / (2,6,6,0) / (0,5,5,4) / (0,3,4,7).

**THERE IS NO SKILL GRADIENT. Zero at every rung, both ladders.** And the
surplus explanation offered for the deck-10 ladder was wrong: punting is no
better at 14, at 20 (exactly 0.0) or at 24 (-10 on cheap). `fits_plan`
punting is not the skill in AoS, and the most obvious case of Jon's
decision is worth nothing. The honest reading is that the proxy is too
crude OR the skill lives elsewhere, and this table cannot tell them apart.

**AND THE HARD END DOES NOT FUNCTION.** Hard 3.0% and Nobulous 0.7%. Easy
at 54.1% is the only rung with breathing room, and it sits below its own
published 69.6%.

### Why, and it is not a tuning problem

P(clean run) by class, every element funded to Target+1 best-first out of a
FULL pool - the best case there is, one card, nothing else exhausted:

| card | dice to fund | left of 17 | P(clean) |
|---|---|---|---|
| Routine [2,3,2] | 10 | 7 | 59.6% |
| Specialized [3,2,3] | 11 | 6 | 50.1% |
| **Unstable [3,2,3,2]** | **14** | **3** | **28.5%** |
| **Volatile [3,3,3,2]** | **15** | **2** | **21.7%** |

> **THIS TABLE IS ALSO ONE CARD A CLASS AND DICE ONLY.** `[3,2,3]` is a
> THREE-element Specialized and five of the eight are four-element, so the
> 50.1% is the easiest member of its class standing in for the class. The
> in-situ figure is 22.6% at Standard.

**THE CLEAN-INSTALL BAR IS INCOMPATIBLE WITH FOUR-ELEMENT PROGRAMS.** The
hard rungs ARE the four-element classes, and a clean sweep of four elements
is 22-29% at best - against six installs needed, with two failures
retiring the card. Funding one Volatile card takes 15 of 17 dice, so it
cannot even be attempted properly while anything else is exhausted.

So this is the install bar again, reached from the ladder instead of from
the mean - and this time with a REASON rather than a magnitude. It is not
"nocat is worth +18.7". It is that **the hard end of the ladder is defined
by four-element cards and the rule demands all four**.

### The two ways out

1. **Loosen the bar on the Overheated face.** One failure installs there,
   so a four-element card gets a real second chance; the Regulated face
   keeps the clean requirement and the flip still happens. Measured at 61.6%
   reach (deck 16) and 68.9% (deck 14, with the raised Catastrophic
   threshold) - the 68% both principles ask for. Jon ruled this out on
   2026-12-17, before the ladder was measured.
2. **Take the hard classes down to three elements** and express their
   difficulty in Targets instead of element count. That is a card-data
   change to 16 cards, and AGENTS.md says to raise a suspected design error
   rather than act on it - this is that raise.

Nothing else measured today spans the gap: Health is worth +2 to +5, the
Catastrophic charge +2, spread +0.2, punting 0, the burn -5, and a bigger
deck works only by adding Routine, which is the same as making the ladder
easier rather than making the rule work.

---

## Three elements: JON'S CALL, and it works

Chosen 2026-12-17 over loosening the install bar: Unstable and Volatile
drop to THREE elements and carry their difficulty in Targets.
`aos.three_element_hard()` models it. NOT PRINTED - the generator still
prints four, so calling it makes the model DISAGREE with the cards and
check_app_sync.py will say so.

The multiset is the unit, as PROGRAM_TARGETS' Volatile note already says -
one multiset permuted, so no card in a class is harder than another. Three
elements leaves few permutations, and eight identical fronts would undo the
distinctness work of 2026-12-15, so the pick is the SIX-permutation
multisets whose spread is under a point: **Unstable (2,3,4)** (sum 9, 12
dice, P(clean) 41.6-42.4%) and **Volatile (2,4,5)** (sum 11, 14 dice,
27.3-28.0%). (3,3,3) and (4,4,4) were refused for having ONE permutation;
(3,3,4) grades more smoothly at 35.0% but has three.

P(clean) by class goes from 59.6 / 50.1 / 28.5 / 21.7 to
**59.6 / 50.1 / 42.0 / 27.7**.

> **DO NOT ORDER THE CLASSES BY THIS ROW.** Measured in situ it reads
> ~61-66 / ~19-27 / ~36-54 / ~19-20 - Specialized is out by 27 points and
> below Unstable, not above it. The proxy models one card per class out of
> a full pool and ignores the colour dots. See "the class order is
> inverted" at the end of this file.

| rung, deck 14 | no punt | punt cheap | punt flip | skill gap | OHcard |
|---|---|---|---|---|---|
| Easy | **67.3%** | 41.6% | 67.0% | -0.3 | 1.22 |
| Standard | 41.8% | 32.1% | **46.2%** | **+4.5** | 2.16 |
| Hard | 19.0% | 16.4% | **21.3%** | **+2.3** | 2.46 |
| Nobulous | 11.6% | 11.1% | **15.5%** | **+3.9** | 2.09 |

Four elements read 54.1 / 19.1 / 3.0 / 0.7 with a skill gap of zero.

**THE STRUCTURAL FAILURE IS FIXED.** Hard 3.0% to 21.3%, Nobulous 0.7% to
15.5%. The hard rungs function.

**AND THE SKILL GRADIENT EXISTS NOW**, in the shape Jon asked for: -0.3 at
Easy, where a player who funds every Program still reaches 67.3% and needs
no cleverness, then +4.5 / +2.3 / +3.9 as the rungs harden. Punting is
worth something exactly where the design wants it to be. This is the first
AoS policy lever that is not pinned by the Target+1 cap.

### What is still short, and it is now a TUNING gap

Standard reaches 46.2% where both principles want ~68%, so the finale
would have to be near-perfect to land the published 46.6%. Hard at 21.3%
is the weak rung - the others sit close to their published figures
(67.3 vs 69.6, 46.2 vs 46.6, 15.5 vs 16.4), Hard sits 13 points under
34.7%. Those are gaps the measured levers can reach: Health 3 was +2 to
+5, the Catastrophic charge on the card only +2.

**AND THE PILE NOW UNDER-GENERATES AT EASY**: OHcard 1.22, against a pile
of four or five. An Easy game that never overheats never meets the
finale's own mechanic.

### The cost to raise before cutting any card

Element count stops reading as difficulty. Today it carries no signal -
Specialized is mostly four-element and Routine prints two - but after this
the two HARDEST classes are the only ones consistently showing three, so a
Volatile card looks lighter than a Routine [2,2,2,2]. Difficulty would be
carried by the printed numbers alone. The four physical element allocation
mats are unaffected: Routine and Specialized still print four-element
cards, so no component count changes.

---

## The diagonal, read with the player model

`simulation/playertypes.py` builds four player classes on two axes - risk
propensity and strategic optimization - one per rung, and validates on the
DIAGONAL. Jon, 2026-12-17. Deck 14, three elements, REACH only:

| player | Easy | Standard | Hard | Nobulous |
|---|---|---|---|---|
| careful | **68.8%** | 42.1% | 19.8% | 13.6% |
| steady | 67.8% | **43.5%** | 20.5% | 12.6% |
| bold | 67.6% | 43.7% | **21.8%** | 13.2% |
| sharp | 68.5% | 44.2% | 21.5% | **14.9%** |

**THE SHAPE IS RIGHT.** Easy is flat - 68.8 / 67.8 / 67.6 / 68.5, so skill
buys nothing and a risk-averse player has the breathing room the rung is
for - and every harder rung rises with skill. The diagonal is
**68.8 / 43.5 / 21.8 / 14.9** against the then-published 69.6 / 46.6 / 34.7 /
16.4.

**THE TARGET MOVED ON 2026-12-17, AFTER THIS WAS MEASURED.**
`peg.LADDERS["BAT"]` reads **71.0 / 48.1 / 36.2 / 17.7** now - a flat +1.4
at every rung, from `batrev`'s pass threshold being corrected, not from any
rule (see `simulation/batpeg_margin.txt`). The rework ladder was NOT
re-measured; the peg moved under it.

**AND THE OFFSETS TYPED HERE FIRST - -2.2 / -4.6 / -14.4 / -2.8, mean 6.0 -
COMPARED TWO DIFFERENT QUANTITIES.** This diagonal is REACH and the target
is a WIN RATE. See the section below for the comparable figures; the short
version is that the finale wins ~96% at every rung, so the real offsets are
about four points worse than that row and **HARD IS THE WEAK RUNG by 17.5
points, not 14**. And since these
are reach figures the finale still multiplies down from them, so reach
near the peg means a final win rate BELOW it - which is the same
equal-phases gap, now measured per rung instead of once.

**THE SPREAD IS ONLY ~2 POINTS**, so AoS has a thin player axis even in the
rework. That is the Target+1 cap again: the only lever the cap does not pin
is the punt, so optimization has one thing to act on rather than several.

### What the model cost to get right

Two corrections, both committed with the module. `BOLD["aos"] = -1` made
boldness an ERROR - a global negative fill margin is the -30-point move,
not a strategy - so a "bold" AoS player was strictly dominated and the
ladder inverted, `bold` reading 60.8% at Easy against `careful`'s 68.3%.
AoS has no risk axis; its risk is the punt. And `opt` spanning only
0.55-0.95 diluted every deviation into noise, because a margin taken 45% of
the time collapses toward the optimum where players.py's cautious player
commits BAT at 1.6 ALWAYS. The classes must be separable before a diagonal
means anything.

**BAT IS NOT VALIDATED.** Its rows are non-monotonic - `bold` below
`steady` at Hard and Nobulous - but by 2.5 points against a +/-2.2-point
sampling error at 400 games a cell. That is noise, not a result, and the
instrument's behaviour in BAT is still an open question.

---

## The Hard rung, 2026-12-17 - and the class order is inverted

Asked for after the peg moved. The answer is not a Hard-rung tuning: the
rework's class order is wrong, and re-laddering Hard against the current
cards would be fitting a number to a defect.

### Three corrections before any of it means anything

**1. REACH IS NOT THE WIN RATE, and this document has compared them
throughout.** Measured together at 6,000 games a rung, default policy,
three elements, deck 14:

| rung | REACH | WIN | target | off | HP0 | no-trio | finale |
|---|---|---|---|---|---|---|---|
| Easy | 67.6% | 65.1% | 71.0% | **-5.9** | 21.6% | 10.8% | 96.3% |
| Standard | 43.5% | 41.8% | 48.1% | **-6.3** | 40.0% | 16.6% | 96.2% |
| Hard | 19.4% | 18.7% | 36.2% | **-17.5** | 68.8% | 11.8% | 96.6% |
| Nobulous | 12.8% | 12.3% | 17.7% | **-5.4** | 78.8% | 8.4% | 96.0% |

**2. THE FINALE DOES NOT LADDER AT ALL** - 96.3 / 96.2 / 96.6 / 96.0, flat
to within noise. So construction carries the entire difficulty ladder, and
the "two phases equally hard" principle at the top of this file **is not
being tested**: the reworked finale is not in `aos.py`. What the model runs
is the SHIPPED finale (`FINALE_MODE "stages"`, `FINALE_ALLOWED 2`, printed
Targets), which `aos.py` has called a formality since 2026-11-25. Every
reach figure in this document is therefore within ~4% of its own win rate,
which is why comparing the two columns looked harmless.

**3. THE SHIPPED GAME'S HARD RUNG IS FINE.** Shipped AoS reads 38.2% at
Hard against the new target's 36.2%, **+2.0**. This hole is the rework's
alone and nothing printed is in question.

### Hard dies of Health, and Health does not fix it

HP0 runs 21.6 / 40.0 / **68.8** / 78.8 across the rungs while no-trio stays
flat at 8-17%, so the rework dies of Health and not of clock. The obvious
lever does not work. At 2,400 games a cell, three elements:

| arm | Easy | Standard | Hard | Nobulous |
|---|---|---|---|---|
| printed (HP 2, CF charges) | 67.3% | 41.8% | 19.0% | 11.6% |
| **HP 3** | **70.7%** | **47.0%** | **19.8%** | **14.7%** |
| CF charges the card only | 65.7% | 43.5% | 21.3% | 12.7% |
| both | 71.0% | 45.5% | 21.2% | 14.4% |

**HP 2 -> 3 is worth +3.4 / +5.2 / +0.8 / +3.1.** It lifts three rungs by
three to five points and moves Hard by EIGHT TENTHS, with HP0 still at 65%.
At Hard an extra Health point buys one more failed card, not a built
Assembly, because the per-card success probability is what binds there.
(The card-only charge is +1.7 to +2.3 on two rungs and NEGATIVE at Easy;
all of it is inside 2 sigma at this sample, so do not price it from here.
START_HP 2 and `CF_COSTS_HP` True are both PRINTED, so either arm is a
component or rule change to raise, not to adopt.)

### The only lever that moves Hard is composition - and it exposed the defect

Each Volatile card is worth about **-4.5 points of reach** at Hard: 0 Vol
37.3%, 1 Vol 31.2%, 2 Vol 27.9%, 3 Vol 21.6%, 4 Vol 19.3% at HP 2, deck 14.

But swapping ONE Specialized for ONE Unstable **GAINS 4.9 points** -
(0,6,7,1) reads 36.0% against (0,7,6,1)'s 31.0%, on three seeds at 9,000
games a cell with a spread of 0.9. That is backwards: Unstable is supposed
to be the HARDER class.

### THE CLASS ORDER IS INVERTED, and `three_element_hard()` did it

| class | 4-element cards | dots a card | Target sum |
|---|---|---|---|
| Routine | 2 of 8 | 1.00 | 7.38 |
| **Specialized** | **5 of 8** | **2.25** | 9.12 |
| Unstable | **0 of 8** | 1.00 | 9.00 (was 10.12) |
| Volatile | **0 of 8** | 1.00 | 11.00 |

The three-element change took Unstable's Target sum from 10.12 to **9.00,
below Specialized's 9.12**, while leaving Specialized as **the only class
that still mostly prints four elements and the only one carrying more than
one colour dot**. The class the change was built to fix is now easier than
the class above it, on every axis but Target.

**THE REAL PER-CLASS CLEAN RATE, measured in situ** - the share of runs
coming out with zero failed elements, in real games at each rung, HP 3:

| rung | Routine | Specialized | Unstable | Volatile |
|---|---|---|---|---|
| Easy | 65.8% | **26.9%** | 54.4% | - |
| Standard | 61.0% | **22.6%** | 47.6% | - |
| Hard | - | **18.9%** | 39.8% | 20.2% |
| Nobulous | - | **18.3%** | 35.8% | 18.7% |

**SPECIALIZED IS THE HARDEST CLASS IN THE GAME.** It is below Volatile at
Hard (18.9 against 20.2) and at Nobulous (18.3 against 18.7), and it is
meant to be the second EASIEST.

**AND THE P(clean) TABLE IN THIS FILE IS WHY NOBODY SAW IT.** That table
reads 59.6 / 50.1 / 42.0 / 27.7; in situ the classes read ~61-66 / ~19-27 /
~36-54 / ~19-20. Routine matches. **Specialized is out by 27 points and in
the wrong place in the order.** The table models ONE representative card
per class out of a FULL pool and it picked `[3,2,3]`, a THREE-element
Specialized, when five of the eight are four-element - and it ignores the
required-colour dots entirely. A one-card dice-only proxy cannot order
classes that differ in element count and dot count.

**Both halves are priced.** Cutting Specialized to one dot a card lifts
every Hard mix by 6-7 points but closes only 1.9 of the 4.9 inversion, so
the dots are about two fifths of it and the element count is the rest.

### What follows

The ladder (7,3,4,0) / (2,6,6,0) / (0,5,5,4) / (0,3,4,7) is built on
Routine < Specialized < Unstable < Volatile. **That order no longer holds**,
so Hard cannot be re-laddered until the cards are fixed. The cheapest fix
is the same move already made for the other two classes: take Specialized's
five four-element cards to three elements, which also removes the last
four-element cards outside Routine.

### The candidates, for when the order is fixed

HP 3, deck 14, three elements, 9,000 games a cell on three seeds. Hard
wants REACH **37.7%** (36.2 target over a 0.96 finale):

| (R,S,U,V) | deck | REACH |
|---|---|---|
| (0,5,5,4) today | 14 | 20.7% |
| (0,6,6,2) | 14 | 28.6% |
| (0,7,6,1) | 14 | 31.0% |
| (0,6,7,1) | 14 | 36.0% |
| (1,6,6,1) | 14 | 36.4% |
| (0,7,7,0) | 14 | 40.1% |

**Do not adopt one of these.** Every row is measured through the inverted
class order, so the cell that lands here is the cell that exploits the
defect - and once the order is fixed the rung needs almost no help at all.
The section below supersedes this table.

### What is still short after all of it

Under HP 3 the other three rungs read 70.4 / 45.6 / - / 13.9 against the
74.0 / 50.1 / - / 18.4 that a 96% finale demands, so **a uniform ~4 points
remain at every rung** even with Hard set aside. That is a level gap, not a
shape gap, and no lever measured today closes it.

### A harness error, recorded so it is not repeated

The first per-class measurement counted `len(self.built())` before and
after `run_program` and read **0.0% for every class at every rung**.
`install()` is a separate call, so nothing is ever built inside
`run_program`. The clean rate comes off its RETURN value, which is the
count of failed elements. A column of identical zeroes is the same tell as
two byte-identical blocks.

---

## Specialized fixed, and the ladder re-cut, 2026-12-17

Modelled on Jon's call, as `aos.three_element_spec()` - Specialized to
**three elements**, the multiset `{2,3,3}` permuted, sum 8, which seats it
between Routine's 7.38 and Unstable's 9.00. Not printed, exactly as
`three_element_hard()` is not printed.

### The order comes back, at the cells actually proposed

Share of runs coming out clean, in real games, HP 2, 3,000 a rung:

| rung | arm | Routine | Specialized | Unstable | Volatile |
|---|---|---|---|---|---|
| Easy | before | 63.7% | **24.6%** | 50.4% | - |
| Easy | **fixed** | 64.8% | **58.6%** | 53.8% | - |
| Standard | before | 58.7% | **21.7%** | 44.6% | 22.9% |
| Standard | **fixed** | 58.5% | **50.5%** | 45.8% | 26.7% |
| Hard | before | - | **21.2%** | 41.9% | 22.2% |
| Hard | **fixed** | - | **47.3%** | 43.0% | 25.2% |
| Nobulous | before | - | **19.9%** | 38.2% | 20.1% |
| Nobulous | **fixed** | - | **42.7%** | 38.8% | 20.8% |

**Monotone at every rung**, where before Specialized sat below Volatile at
three of the four.

### AND THE DOTS TURN OUT TO BE FREE - a correction

The earlier reading was that the dots are about two fifths of the
inversion, from cutting Specialized to one dot while leaving four
elements, which lifted every Hard mix 6-7 points. **That does not survive
the element fix.** At three elements, cutting the dots as well is worth
**0.4 points** of clean rate - 61.0% keeping the printed 2.12 dots against
61.4% at one:

| arm | Easy | Standard | Hard | Nobulous |
|---|---|---|---|---|
| three elements, printed dots | 78.4% | 69.1% | 40.3% | 22.1% |
| three elements, one dot | 77.4% | 65.4% | 34.5% | 18.7% |

The two fixes are **not additive**: element count subsumes the dots,
because a dot only bites when there are enough elements for the colours to
compete over. **So Specialized keeps its dots** - the class's whole
identity is that it asks for colours, and at three elements that costs
almost nothing. The proposal is the element count alone, which is also the
smaller change to the cards: five fronts, no dot edits.

### Then every rung overshot, so the ladder was re-cut

Fixing Specialized moved the rungs **+13 / +26 / +21 / +9** on reach. Hard
gained twenty-one points from a card fix, which is what a 17.5-point hole
with a defect under it looks like. The mix ladder had to be re-cut, ranked
on one shared seed and then placed on seeds it had never seen:

| rung | (R,S,U,V) | WIN | target | off |
|---|---|---|---|---|
| Easy | **(5,4,5,0)** | 71.9% | 71.0 | **+0.9** |
| Standard | **(1,5,5,3)** | 46.6% | 48.1 | **-1.5** |
| Hard | **(0,4,6,4)** | 37.2% | 36.2 | **+1.0** |
| Nobulous | **(0,2,4,8)** | 16.7% | 17.7 | **-1.0** |

Three seeds (7 / 211 / 509), 6,000 games a cell, spread under 1.1 on every
cell. Against the target of 2026-12-17:

| ladder | \|off\| | shape | floor |
|---|---|---|---|
| the rework before this | 8.78 | 23.70 | 0.50 |
| shipped AoS | 3.75 | 11.30 | 11.30 |
| **re-cut, Hard (0,4,6,4)** | **1.10** | **6.90** | **0.00** |
| re-cut, Hard left printed | 1.55 | 10.50 | 0.00 |

**Better on level and span than anything that ships**, and the span floor
is zero for the first time: 55.2 points end to end against the target's
53.3, where shipped AoS gives up 11.3 to a span of 42.0.

### Two things worth saying plainly

**HP 2 IS ENOUGH.** Every figure above is at the **printed** `START_HP 2`
with the printed Charged Failure cost. The HP 3 arm measured earlier was
buying back a card defect, and with the defect gone it is not needed - so
this proposal is cards only, and asks for **no component change**.

**AND HARD NEEDED ALMOST NO RE-LADDERING.** Left exactly as printed,
`(0,5,5,4)`, Hard reads 39.0% against the 36.2% target, **+2.8** - inside
the band on its own. `(0,4,6,4)` is one Specialized traded for one
Unstable and takes it to +1.0. The rung that read 17.5 points under needed
one card class fixed and, optionally, one card moved.

### What is still open

- **Nothing here is printed.** `generator/aos.py` still prints four
  elements on five Specialized fronts, and `check_app_sync.py` holds the
  two apart on purpose. Adopting this means editing the generator, the
  rules and the mod together, then `audit_pnp.py`.
- **The finale is still not the reworked one.** It wins 95-97% flat at
  every rung here too, so construction still carries the whole ladder and
  "two phases equally hard" remains untested.
- Routine still prints two four-element cards. It is the healthiest class
  at 58-65% clean, so they were left alone.
- `{2,3,3}` has **three** permutations where `three_element_hard` insisted
  on six. The eight cards stay distinct on front-plus-dots, which is what
  this class has always been told apart by, but it is a weaker kind of
  distinctness than Unstable and Volatile got.

---

## The finale, modelled at last — 2026-12-17

Built on Jon's call as `aos.FINALE_MODE = "missions"`, implementing items
6–10 above: the three built Assembly **backs** as the board, each element a
slot whose number is how many dice **fit** and whose dot still demands one
die of that colour in that slot; one mission per element, 6–9 of them;
binary scoring; the rung sets a failure allowance; Overheat cards raise the
next mission's Target +1 each to a cap of +2. Every capacity is read off the
printed backs — caps 6/6/6/6/6/7/7/7/8, trio span 18–22 against 17 dice,
which matches the capacity table above exactly. Full argument and provenance
in `simulation/aosfinale.txt`.

**It has no threats.** The turn loop and the threats are still on the Open
list, so this is the allocation half of a reverse tower defense with nothing
to defend against. **Every finale figure here is an upper bound.**

### Validated against the table above, which is how the error was found

40,000 trials a cell. Six missions with none raised reproduces to within a
point (88.5% against 87.5%), so the core mechanic is the same game. The rows
that diverged named two real differences: that table's "raised" column is
**+1 a card**, not the +2 cap (at +1 it matches to 0.4), and — the important
one — **it held capacity fixed while varying the mission count**, which the
cards cannot do. That is the correction flagged inline above.

### The allowance is a real second axis, and a coarse one

Finale win rate in real games, 3,600 a rung:

| allowance | Easy | Standard | Hard | Nobulous |
|---|---|---|---|---|
| 0 | 50.5% | 47.7% | 45.5% | 44.8% |
| **1** | **83.3%** | **78.9%** | **80.1%** | **75.5%** |
| 2 | 95.7% | 93.6% | 94.0% | 90.3% |
| 3 | 98.7% | 98.1% | 98.0% | 97.6% |

The affordable band above is 75–85% and expected **N=2** to land there. N=2
measures **~93%** — still a formality, because the real backs are easier
than the cap-6 assumption behind that estimate. **N=1 is the design point.**
The axis is coarse: 47 / 79 / 93 / 98, no setting between 0 and 1, and equal
phases at Standard want 69.4% — which no integer allowance can give.

### The two-axis ladder, placed on seeds it was not chosen on

Allowance 1 at every rung, HP 2 as printed, 13 / 307 / 613, 6,000 a rung:

| rung | (R,S,U,V) | win | target | off | reach | finale |
|---|---|---|---|---|---|---|
| Easy | (8,4,2,0) | 71.0% | 71.0 | **+0.0** | 85.0% | 83.5% |
| Standard | (0,6,7,1) | 49.2% | 48.1 | **+1.1** | 59.6% | 82.5% |
| Hard | (1,4,6,3) | 37.4% | 36.2 | **+1.2** | 47.0% | 79.6% |
| Nobulous | **(0,3,4,7)** | 18.4% | 17.7 | **+0.7** | 23.6% | 78.2% |

| ladder | \|off\| | shape | floor |
|---|---|---|---|
| **two-axis, finale live** | **0.75** | **1.70** | 0.70 |
| one-axis, 96% formality | 1.10 | 6.90 | 0.00 |
| shipped AoS | 3.75 | 11.30 | 11.30 |

**The best ladder measured in this project** on level and shape; the hero's
own is 3.3 / 5.3 / 0.9. Two properties worth having: **Nobulous is the
printed mix**, landing at +0.7 with no change at all; and **the finale
grades by itself** — 83.5 / 82.5 / 79.6 / 78.2 — with the allowance held at
1 everywhere, because the Overheat pile construction accrues runs 0.40 /
0.76 / 1.09 / 1.96 cards up the ladder. Both phases grade on one dial each.

### What is still wrong with it

- **The phases are not equal.** Standard runs construction 59.2% against
  finale 82.5%, where a 48.1% rung wants 69.4% each. Far closer than the
  46% / 96% it replaces, but the stated principle is not met and the
  allowance cannot be set to meet it.
- **The 47% band floor is touched again.** At Standard the weakest
  Technician reads 44.2 / 46.5 / 47.8 across the three seeds, so on one seed
  in three a Technician sits below 47%, with a 7.5–8.5 point spread. The
  mean is comfortable and one Technician is not — which is exactly the check
  this file asked for.
- **And all of it is an upper bound until the threats exist.**

---

## The threats, designed — and what they showed, 2026-12-17

Built on Jon's call after the threatless finale came out slack at the
allowance this file asks for. Turn order is the one above, exactly.
`FINALE_THREATS` plus five dials; full argument in
`simulation/aosthreat.txt`.

**Why the threats were the missing half.** With none, one Assembly funds
the mission and **the other two roll for nothing** — two thirds of the
output with nowhere to go. That, not a low Target, is why the finale read
93%.

### The setting that works, and it gives the allowance back

Rate **2** a turn, clearing cost **3** successes, bite **3** dice,
recovery **2**, fuse **2**, damage **chips**, activations do **not** touch
Health, allowance **2**. Placed on seeds 29 and 419, 4,800 a rung:

| rung | (R,S,U,V) | win | target | off | finale | acts | dice left |
|---|---|---|---|---|---|---|---|
| Easy | (8,4,2,0) | 76.1% | 71.0 | +5.1 | 88.1% | 1.47 | 13.6 |
| Standard | (0,6,7,1) | 51.9% | 48.1 | +3.8 | 86.4% | 1.47 | 13.3 |
| Hard | (1,4,6,3) | 40.6% | 36.2 | +4.4 | 86.7% | 1.41 | 13.5 |
| Nobulous | (0,3,4,7) | 18.5% | 17.7 | +0.8 | 82.6% | 1.47 | 12.8 |

The pool erodes 17 → 13, about 1.45 threats a game get through and three
quarters are cleared. **And allowance 2 — this file's own figure — now
lands in the band**, where the threatless model needed 1. The figure was
right; the pressure it was priced against was missing. The mixes above
were cut against a 96% formality and want re-cutting about four points
harder.

**A third coarse dial.** Clearing at 3 gives 83–88% and at 4 gives 67–75%,
with nothing between — the same shape as the allowance's 47/79/93/98. Three
integer dials with 10–30 point steps cannot hit a ten-point band; only the
mix can.

### The finding that matters more than the numbers

**"Progress, or hold the line" is not a decision that pays.**
`FINALE_THREAT_POLICY` runs the obvious alternative — give the strong
Assembly to the line when a threat is about to activate, writing that
mission off against the allowance on purpose — against the obvious default,
over ~40 arms:

- With a **flat** clearing threshold, triage **lost everywhere** (0.1–4.1
  points) *and cleared less* (54.8% → 47.8%): diverted successes were being
  wasted on partial clears that round down.
- **Chip damage fixes the waste, not the dominance.** Triage stops losing
  (−3.0 → +0.6 on the same dials, and clears 0.2 *more*) but every arm's
  margin runs −0.6 to +0.9, inside the ±1.0 the sample carries. Level, not
  better.
- A **Health** bite is not a trade at all: 2.2–2.7 activations a game
  against `START_HP 2` gives 70–97% Health deaths, the finale collapses to
  1–16%, and triage is worse everywhere.

**Why, structurally:** the mission is funded by one Assembly and the line
by the other two, and **those are different dice**. The funder takes the
best dice that fit and the remainder physically cannot go anywhere else. An
allocation with one legal answer is not a decision, however many threats
are on the table.

**So the fix is not a threat number.** The trade becomes real only when the
same dice could serve either purpose — when a mission can be funded by
**more than one** Assembly, so committing a second is a real sacrifice of
the line. `FINALE_MISSION_FUND "all"` exists for this and is **untested
with threats**; it needs a commit policy of its own, which is the same
shape as BAT's `COMMIT_MARGIN` and sweeps the same way.

> **"One Assembly a mission" — item 6's own reading, and the basis of the
> Target-of-5 pricing — is what forecloses the decision this rework exists
> to create.** That is a conflict inside the spec, not a tuning gap, and it
> is the next thing to settle.

### Still not modelled

The nine Assembly effects (three of which are *threat* effects, so the
threat system is exactly what lets them be priced at last), the payload
ratchet whose trigger was lost, and Program Rewards as one-shot abilities.
None of them changes the structural finding; all of them move the numbers.

---

## Funding a mission from more than one Assembly — tested, 2026-12-17

The previous section said the trade becomes real only when **the same dice
could serve either purpose**. `FINALE_MISSION_FUND "all"` plus
`FINALE_COMMIT_MARGIN` does that: commit the fewest Assemblies whose
expected successes clear the Target by the margin, and whatever is left
holds the line. Shaped after `batrev.COMMIT_MARGIN`. The test was whether
the margin has an **interior optimum**.

**At Target 5 it is a plateau and a cliff.** Standard, 2,400 a cell:

| margin | −3.0 | −2.0 | −1.0 | 0.0 | +0.5 | +1.0 | +2.0 |
|---|---|---|---|---|---|---|---|
| win | 50.8 | 51.4 | 52.5 | 52.4 | 52.9 | 50.9 | 34.0 |
| committed | 1.05 | 1.06 | 1.07 | 1.12 | 1.19 | 1.37 | 1.98 |

Flat inside noise, then a collapse — and **the committed count never leaves
1.05–1.19**. "All" collapses back into "one", because at base 5 one
Assembly already clears a mission at 70–93%. **The funding rule was not the
blocker; the Target is**, which is the correction flagged inline above.

**At Target 6 and 7 the curve finally bends.** Target 7 at rate 2 / clear 3
peaks at margin −1.0 — 21.0% against 15.6% on both sides, committing 1.37,
so both answers get used. Target 6 peaks at +0.5 by about three points.

### And that is where it stops: the peak and the band never meet

Nine further arms, Target 6–7 against rate 1–2 and clear 2–5, margin
re-swept inside each. Every one behaves the same way:

- **Whenever the finale is in the 75–85% band, the margin curve is
  monotone** — funding the mission harder is always better. Target 6 / rate
  1 / clear 3 runs 43.6 → 54.9 from margin −2.0 to +1.0, and its best cell
  commits 1.76 Assemblies while clearing 41% of threats and taking 2.65
  activations. **The winning policy is to let them through.**
- **Whenever holding the line is worth doing, the finale has collapsed.**
  Target 6 / rate 2 / clear 5 peaks at a 34.2% finale; Target 7 / rate 2 /
  clear 3 peaks at 21.0% win.

**Why, and it is not a number.** A failed mission costs one of three
permitted failures; an activation costs three dice of which two come back.
For the line to compete, an activation must be worth about a mission — and
an activation worth a mission makes the one to six of them a game lethal,
which is what the Health arms showed at 70–97% deaths. There is nothing in
between, because the allowance (3) and the activation count (1–6) are both
small integers.

**The real blocker is that the finale has one loss condition.** Threats
reach it only through dice, so they are second-order by construction, and
every threat dial is an adjustment to a second-order term. For "progress,
or hold the line" to describe this game, **threats need a loss condition of
their own** — a payload they advance on that ends the game by itself. That
is a design decision, not a dial, and it is what this whole chain of
measurements points at.

**Built and measured the same day — see the section below. It works.**

---

## The payload track, and the fork at last — 2026-12-17

The threats' own loss condition, built on Jon's call. **Each activation
advances the payload one step; the payload reaching `FINALE_TRACK` loses the
game outright.** Two budgets — failures against the allowance, steps against
the track — and the player trades between them. Full argument in
`simulation/aostrack.txt`.

**Its length is deliberately not scaled by mission count.** A nine-mission
trio runs nine turns and takes half again as many arrivals against a payload
that does not grow, so a fixed track presses harder on three-element backs.
Scaling it would reintroduce exactly the bug item 9 describes in the points
total the allowance replaced.

### What the track alone fixed, and what it did not

At Target 5 it made the payload the **dominant loss cause** — 8.5–18.6% of
finales against 2.9–6.2% lost to missions — so the second loss condition is
real. **And the commit margin was still flat**, 0.97–1.03 committed across
every plateau. The track flipped *which* extreme dominates and it was still
an extreme, because at Target 5 one Assembly already clears a mission.

**The margin can only bend where both are true:** one Assembly is *not*
enough — Target 6, the value this file rejected for needing two — and
committing that second one costs something **first-order**, which is the
track.

### And then the fork is real

Target 6, track 4, rate 1, clear 3, bite 1, recovery 2, fuse 2, chip,
allowance 2. Standard, 1,800 a cell:

| margin | −1.0 | **0.0** | **+0.5** | +1.0 | +1.5 |
|---|---|---|---|---|---|
| win | 44.8 | **49.4** | **50.0** | 36.8 | 21.4 |
| finale | 73.7 | **82.5** | **81.3** | 61.7 | 35.4 |
| committed | 1.02 | 1.16 | 1.20 | 1.54 | 1.81 |
| cleared | 93.0% | 86.4% | 84.8% | 56.0% | 23.4% |
| lost to payload | 0.8% | 4.9% | 5.0% | 32.4% | 64.1% |
| lost to missions | 25.5% | 12.6% | 13.7% | 6.0% | 0.5% |

**An interior optimum, falling 5 points left and 13 right** — and the two
ends are the two failure modes, each reachable: at −1.0 the policy defends
everything and loses a quarter of its finales to failed missions; at +1.5 it
pays every mission and loses two thirds to the payload. **The first arm in
this whole chain where the margin bends while the finale sits in the 75–85%
band.**

### The ladder at those dials

Seeds 53 and 877, 4,800 a rung:

| rung | (R,S,U,V) | win | target | off | finale | payload | missions |
|---|---|---|---|---|---|---|---|
| Easy | (8,4,2,0) | 70.6% | 71.0 | −0.4 | 82.5% | 3.5% | 14.0% |
| Standard | (0,6,7,1) | 49.7% | 48.1 | +1.6 | 81.2% | 4.8% | 14.1% |
| Hard | (1,4,6,3) | 38.0% | 36.2 | +1.8 | 80.7% | 5.3% | 14.1% |
| Nobulous | (0,3,4,7) | 18.6% | 17.7 | +0.9 | 80.0% | 6.3% | 13.7% |

| ladder | \|off\| | shape | floor |
|---|---|---|---|
| **track, both phases live** | **1.18** | **3.10** | 1.30 |
| threats, no track | 3.52 | 5.50 | 0.00 |
| threatless finale | 0.75 | 1.70 | 0.70 |
| shipped AoS | 3.75 | 11.30 | 11.30 |

The threatless ladder still scores better on paper — and scores it on a
formality. **This one is in the band at every rung**, with both loss
conditions live at every rung and the track grading 3.5% → 6.3% up the
ladder by itself. Nobulous is still the mix the deck already prints.

### And it largely un-inverts the element count

Finale win by the number of missions the built trio produced — its element
count — in real games:

| missions | finale win | finales |
|---|---|---|
| 6 | 82.1% | 3,818 |
| 7 | 83.9% | 11,032 |
| **8** | **77.0%** | 5,611 |

Against the allowance alone, nine missions measured **nine points easier**
than six. Here eight is **5.1 points harder** than six and 6.9 harder than
seven: the penalty is restored at the hard end, which is the end the flat
fronts conceal. **Not fully** — six against seven is +1.8 the wrong way,
inside 2σ but not a penalty either, so the bottom of the range is flat
rather than graded, and no nine-mission cell cleared 200 finales.

### Still open

Nothing is printed, and **the track is a new component** — a payload marker
and a four-step track that no existing card carries. Target 6 changes every
mission. But the nine Assembly effects can finally be priced: *Unobserved
Entry* stopping an arrival and *Recover from a Stumble* absorbing an
activation are each worth a track step, which is a real currency at last.
And the payload ratchet's lost trigger has an obvious home again — **once
the payload has moved at all.**

---

## The nine effects, priced — 2026-12-17

Each effect measured **free, once a turn**, its gain divided by what one
success a turn is worth on the same arm. Pricing each through its own
spend-or-fund policy would have measured the policy as much as the effect.
Dials are the cell `aostrack.txt` placed; 4,500 games an arm, three seed
families, each game seeded from its own index. Full argument in
`simulation/aosprice.txt`.

**A harness fault, caught by an impossible sign.** The first pass gave
*Cross Broken Ground* −1.9 and *Erase the Audit Trail* −0.5. Both are
strictly beneficial by construction, so a negative figure is a broken
measurement, not a weak effect: one RNG stream served every arm, and any
effect that changes how many dice are rolled shifts every later draw.
Re-seeding each game from its own index put every figure above zero.
**Checking a sign against the mechanic is the cheapest harness test there
is, and it was the only thing that caught this.**

### The exchange rate saturates after one success

| successes a turn | +1 | +2 | +3 |
|---|---|---|---|
| Standard win | 56.2% (**+7.7**) | 57.0% (+0.8) | 57.0% (+0.0) |
| Standard finale | 93.6% | 94.9% | 94.9% |

One success a turn takes the finale from 80.7% to 93.6% and the second is
worth a tenth of the first. **The band is one success wide**, and that one
fact governs every price below.

### The prices, in successes a turn

| effect | Standard | Nobulous | verdict |
|---|---|---|---|
| **Correct a Heading** | 1.06 | 0.94 | **one success** |
| **Place a Fragile Load** | 0.90 | 0.86 | **one success** |
| Recover from a Stumble | 0.36 | 0.68 | under one |
| Unobserved Entry | 0.36 | 0.68 | under one, *and the same card* |
| Rapid Approach | 0.31 | 0.55 | under one |
| Cross Broken Ground | 0.05 | −0.02 | nothing |
| Erase the Audit Trail | 0.00 | −0.02 | nothing |
| Sustain Peak Output | 0.00 | 0.00 | **nothing, at every dial** |
| Carry a Moving Load | — | — | unmeasurable (no ratchet) |

### And five of the eight cannot be priced in successes at all

The cost must be an integer number of successes, the rate saturates after
one, and five effects are worth a *fraction* of that unit. Price them at 1
and they are never taken; at 0 and they are free. **This is the wall the
threats hit, reached from the other side** — there the allowance was 3
against 1–6 activations, here it is one success against five effects worth
a third to two thirds of one. Same answer: the unit is too coarse, so the
price belongs in a different currency. A die, a track step, an Overheat
card, or a frequency cap are all finer than a success.

**The two that do price at a full success are both movers** — one moves
successes between Assemblies after the roll, the other between turns. On a
band one success wide, putting a success exactly where it was needed is
worth about a whole extra one. That is why these two and nothing else.

### And the threat trio's price is a dial, not a card

The same arms put the threat effects at **+2.8 at rate 1 and +15.2 at rate
2**, against a success a turn's +7.7 — a swing from a third of a success to
over two, on one dial nobody would think of as theirs. Any number printed
on those three cards is really a number about `FINALE_THREAT_RATE`, which
is `cross-family-thresholds` in another coat.

### What this leaves

1. **The two movers are the set's real content**, at one success each, and
   that pair is ready to print.
2. **Five effects need a finer currency or a frequency cap**; which is a
   design decision. **Settled 2026-12-18: a once-a-game cap** — see the
   section below. It prices all five correctly and makes a decision for
   exactly one of them.
3. **Three have no job, and two of the rest are the same job twice.** Nine
   names over about four distinct jobs is not a pricing problem and no
   number will fix it.

---

## The once-a-game cap — 2026-12-18

The currency chosen for the five effects that cannot be priced in
successes: **free, but once a game.** A cap's claim on a card slot is that
*when* you spend it matters, so each was run three ways against the same
deals — **first** spends the use at the earliest opportunity, **smart**
holds it for the turn it saves the game, **turn** is the once-a-turn basis
the prices were measured through. **Smart minus first is the decision.**
4,500 games an arm, three seed families, per-game seeding.

| effect | first | smart | turn | **smart − first** |
|---|---|---|---|---|
| **Rapid Approach** | +0.82 | +2.33 | +2.38 | **+1.51** |
| Recover from a Stumble | +2.36 | +2.38 | +2.80 | +0.02 |
| *setback* (test, not printed) | +0.82 | +2.33 | +2.49 | **+1.51** |
| Unobserved Entry | +2.29 | +2.42 | +2.80 | +0.13 |
| Cross Broken Ground | +0.42 | +0.42 | +0.42 | +0.00 |

Standard; Nobulous agrees in sign everywhere (+0.44 / −0.07 / +0.44 / −0.02
/ +0.00).

**The cap works as a price.** Once-a-turn to once-a-game costs about 0.4
points on the absorber and the preventer, so it bounds them without gutting
them, needs no new component, and asks for no integer nobody can pay.

**And it makes a decision for exactly one of them.** Rapid Approach
*delays*; the others *remove*. A removed threat is worth the same whenever
it is removed — threats are homogeneous and arrive at a constant rate — so
there is nothing to time. A one-turn delay is worth nothing on most turns
and a whole game on the turn the payload would complete. **Delay is a timing
card; removal is not.** *Cross Broken Ground* reads exactly +0.00 by
construction: a raise must be present for it to act, so first and smart are
the same turn.

### And the obvious fix duplicates a card rather than adding one

That principle says to rewrite the absorber from removal to delay. Modelled
as `setback` — a test of the generalization, **not proposed card text** —
and it does gain the timing, +1.51 and +0.44. **It also reads identically
to Rapid Approach, to two decimals, at both rungs, on every column
including the turn it lands on.** At rate 1 with fuse 2 there is at most one
threat about to activate, so "extend the fuse a turn" and "knock the most
advanced threat back a turn" are the same operation on the same threat.

**So the constraint is the rate, not the drafting.** At one arrival a turn
the finale has one threat worth thinking about at a time, and every effect
acting on "the threat that matters" collapses onto the same action — which
is why Stumble and Unobserved were already the same card and why `setback`
is a third copy. **The set cannot hold two threat-timing cards at this
rate.** Raising it separates them and costs the finale its band; that trade
is in `aosthreat.txt` and it did not survive.

### A perception problem worth more than the number

The smart Rapid Approach is spent in **5.0% of finales** and is still worth
+1.51 — more than the effects a player uses every game. A card that sits in
hand nineteen games in twenty is right for the model and will feel dead at
the table, and **the figure that recommends it is the figure a player never
sees.** Full argument in `simulation/aoscap.txt`.

### Decided: both stay

**Recover from a Stumble and Unobserved Entry both keep their slots**,
capped, as free once-a-game bonuses at about +2.4 each. Taken on feel, as
the note above says such a call has to be; the figures do not argue against
it, since neither is a decision but neither is overpriced, and the cap is
what makes "free" safe to print.

What the set carries after that, said plainly: **two cards that read
differently and measure the same.** Stumble drops a threat that is
activating, Unobserved Entry stops one arriving, and at
`FINALE_THREAT_RATE 1` those are the same threat either way — hence +2.38
against +2.42 smart. The nine Assemblies were required to *read*
differently and these two do; they were never required to *measure*
differently, and they will not while the rate is 1. **The duplication is
deliberate and recorded here so it is not re-discovered as a defect.** The
dial that would separate them is the arrival rate, and raising it costs the
finale its band — so if `FINALE_THREAT_RATE` ever moves, this pair is the
first thing to re-measure.

---

## Reworking the four the cap could not rescue — 2026-12-18

The cap left four effects with nothing. Each was reworked onto a resource
the finale demonstrably has, and **two of the four could not be rescued at
all — for opposite reasons.** Full workings in `simulation/aosrework.txt`.

### First, the prior question: what does the finale have?

| rung | Overheat in deck | finales with none | turns carrying a raise | missions failed | dots uncoverable |
|---|---|---|---|---|---|
| Easy | 0.25 | 89.5% | 2.4% | 1.19 | 6.8% |
| Standard | 0.61 | 80.5% | 5.2% | 1.18 | 7.0% |
| Hard | 1.02 | 71.2% | 8.3% | 1.16 | 7.0% |
| Nobulous | 1.52 | 66.2% | 11.3% | 1.15 | 7.1% |

And the dice pool never empties: **16.2 to 16.5 of seventeen dice at its
lowest**, because the bite is one die, recovery is two a turn, and
activations average 0.43–0.64 a *finale*.

**So all four failed the same way, and it was never the wording.** Cross
Broken Ground was keyed to a raise, Erase the Audit Trail to a pile that is
absent in two finales of three, *Sustain Peak Output to exhausted dice that
do not exist* — it measured +0.00 because it genuinely is a no-op,
recovering two dice from an empty list — and *Carry a Moving Load to a
reserved payload die the finale does not have*, its draft having been
written against a payload that cost a die rather than one that advances on
a track.

### Two worked

**Cross Broken Ground → ignore one required colour the pool cannot cover.**
From **+0.16 to +1.68** at Standard, with five of five seed families
positive at both rungs, and from a trigger that fires on 5% of turns to one
that acts in **84% of finales**. Still under one success, which is where
the cap is the right price. It also drops payload loss from 5.1% to 2.6%,
because filled slots make successes and successes clear threats.
`_finale_allocate`'s own docstring had been asking for this card — "a
colour the pool cannot cover leaves that slot UNFILLABLE … a disadvantage,
not a dead game" — and nothing in the set answered it.

**Carry a Moving Load → repair the payload track.** **+2.40 capped** at
Standard and +1.08 at Nobulous, which is exactly where the capped threat
effects landed. Uncapped it is a rules change and not a card: payload loss
goes 5.1% → **0.0%**, one of the finale's two loss conditions simply gone.
Capped it is spent in 5.9% of finales and saves 4.1 points of the 5.1 — an
80% hit rate, the most precisely targeted card in the set.

### Two could not be, and neither is a wording problem

**Erase the Audit Trail — the resource is inert, and strengthening cannot
reach it.** Removing the **entire** Overheat pile is worth −0.02 at Standard
and −0.01 at Nobulous, mixed signs, inside a spread of 0.58. Not rare —
*nothing*. The pile averages 0.25–1.52 cards and each adds at most one to
one mission's Target. **The Overheat pile is a Technician-phase resource
that the finale inherits and does not use.**

**Sustain Peak Output — the resource is load-bearing, and weakening cannot
reach it either.** With nothing to recover it had to re-key, and the only
thing a finale turn reliably has is a mission that just failed (1.17 a
finale at every rung). **Every grain of that lever prices the same**: throw
the mission again +8.74, forgive a shortfall of exactly one +8.04, strike
the failure from the record +8.76; capped, +5.85, +6.15, +6.51. The finest
grain conceivable is worth **75% of a success every turn**. The lever is the
allowance, and the allowance is a difficulty dial.

### The finding underneath all four

**A finale resource is either continuous or binary, and this finale has
nothing in between.**

- **Continuous** — degrades a turn without ending the game: successes, and
  colour coverage. Priceable at any grain, because a card can take a slice.
- **Binary** — a loss condition with a counter: failed missions (allowance
  2), the payload track (4), and threats, which reach the player through
  the track. A card acting on one is worth *the value of the loss
  condition*, divided by nothing. **Grain does not matter**: forgiving a
  near miss is used in 52.7% of finales and striking a failure in 14.8%,
  for the same +6, because both convert the same games.
- **Inert** — the Overheat pile, exhausted dice. Zero at any strength.

That one axis reads off the whole pricing history. The two movers act on
successes and price in successes. The three threat cards collapsed onto
each other because they share one binary counter. The failure lever
saturates. Overheat is inert. And "ignore a required colour" landed in the
band because **colour coverage is the only other continuous resource the
finale has.**

### And repair is removal: no timing, proved three times

Smart minus first is **+0.00** for the payload repair, for the near miss and
for the strike — and for the repair that is not a construction artifact,
since smart genuinely waits until the track is at 3 of 4 and spends in 5.9%
of finales where first spends early and often. Same value. **A counter that
only goes up is reduced by one whenever you reduce it**, and a use spent on
a game that never reaches the limit costs nothing, because that game was
won. The cap found that delay is a timing card and removal is not; this
extends it — *repair is removal*, and only an effect that changes **when** a
counter advances can reward holding.

### What is open, and it is not a number

Two of the nine now have no job that can be priced. Both continuous
resources are taken — successes by Correct a Heading and Place a Fragile
Load, colour by the reworked Cross Broken Ground — and every binary counter
prices at the counter. So the Covert Sensor Array and the Power Regulator
can carry a flavour line and no effect, a second copy of a job already
done, or an effect that is honestly a difficulty dial and is printed
knowing it. The model has shown which fixes are affordable; it does not
pick one.

---

## A second copy at a different number — 2026-12-18

Two Assemblies were left with no priceable job. **Settled: a second copy of
a job already done, at a different number** — over a flavour line with no
effect, on the grounds that a card doing nothing reads worse at the table
than a card doing something twice. That makes the number the whole design,
so the first question is whether a different number buys a different price.
**The section above predicted where it would, and that prediction is half
wrong.** Workings in `simulation/aossecond.txt`.

| grain | Standard | Nobulous | does the number buy a price? |
|---|---|---|---|
| bank 1 success | +5.12 | +1.81 | — |
| bank 2 successes | +6.58 | +2.27 | **yes**, 4 of 4 families |
| bank any (printed) | +6.97 | +2.42 | **yes**, 4 of 4 families |
| ignore 1 colour | +1.90 | +0.34 | — |
| ignore 2 colours | **+1.90** | **+0.35** | **no** — signs mixed |
| repair 1 step, capped | +2.38 | +1.02 | — |
| repair 2 steps, capped | +2.79 | +1.30 | a little, 4 of 4 |

The units reconcile: one success a turn is +8.22 at Standard, so banking
any is 0.85 successes against the 0.90 in the pricing table above, measured
through a different harness. **The whole banking ladder sits inside the
one-success band.**

### It is not continuous versus binary. It is density.

A second unit of a card is worth something only if the resource supplies a
second unit **in the same window**.

- **Banking is dense.** A surplus exists on most successful turns, so a
  second success of headroom finds a second success to carry — a real
  ladder with real diminishing returns.
- **Colour shortfall is sparse.** 7% of dotted slots go uncoverable and two
  almost never go uncoverable in one allocation, so **one waiver already
  catches nearly every occurrence there is.**
- **The payload is sparse at the margin.** One step of repair already takes
  payload loss from 5.1% to 1.0%, so the second step can only reach the 1.0%
  left.

**This corrects the section above.** "Continuous — priceable at any grain"
is too strong: continuity says a card *can* take a slice, density says
whether there is a second slice to take, and colour coverage is continuous
and single-grained. The binary half stands, because it was about the
*trigger's narrowness* — a near miss forgiven in 52.7% of finales against a
failure struck in 14.8%, for the same +6 — and not about magnitude, which
the repair ladder shows does buy a little.

### The assignment

**Power Regulator → a second copy of Place a Fragile Load, capped.**
"Output holds flat for the full duration" *is* banking — a regulator
smooths output across turns — and banking is the one job where a second
number measures apart. At cap 1: **+5.12 / +1.81** against the printed
card's +6.97 / +2.42. Same job, distinctly lower price, both inside the
band. **Note what this does to the set:** Correct a Heading and Place a
Fragile Load were *the two movers*; this makes three, with the other six at
+2.4 or below. Banking's floor is cap 1, so a cheaper banking card does not
exist.

**Covert Sensor Array → a second copy of Unobserved Entry's job.** It is
the forgery of the Sensor Array, whose effect is Unobserved Entry, so a
card indistinguishable from the one it imitates is the theme and not a
defect. **Predicted, not measured:** at `FINALE_THREAT_RATE 1` every threat
grain has collapsed onto one operation three times — Stumble against
Unobserved at +2.38 / +2.42, and the setback rewrite reproducing Rapid
Approach to two decimals — so a fourth threat card should read +2.3 to +2.4
capped. That follows from three measurements and is not itself one.

### What a number cannot settle

Three of the nine now move 5 points or more and six move 2.4 or less, and
nothing in the model says that spread is wrong. Whether a third mover makes
the Power Regulator an auto-pick beside the Load Frame is a question about
the feel of a draft, and the model does not answer it.

---

## The four prerequisites, before anything is printed — 2026-12-18

Asked to implement the rework in the cards, the rules and the mod. It
cannot be yet, and one of the four blockers **invalidates every figure
published for the rework**. Workings in `simulation/aosprereq.txt`.

### 1. The Overheated branch — and every published figure is the wrong one

> **SETTLED as *retry* on 2026-12-18, and this section was never marked.**
> `aos.py:2502` records the choice, `aosprereq.txt` has "PREREQUISITE 1,
> SETTLED: RETRY", and the register list above is struck through — only this
> section still reads as open, while sections 3 and 4 carry markers. **Its
> table is also mislabelled and its central argument no longer holds**; both
> re-measured 2026-12-22 in `aosover.txt`. The paragraphs below are kept as
> written, with the corrections after them.


`simulation/aos.py` ships `OVERHEAT_RETRY = False` and the register
recommends *install it damaged*, but **every harness run on the 17th and
18th set it `True`.** So 70.6 / 49.7 / 38.0 / 18.6 describes the *retry*
game.

| branch | Easy | Standard | Hard | Nobulous | shape | floor |
|---|---|---|---|---|---|---|
| retry | 70.0 | 48.6 | 37.6 | 18.3 | 3.20 | 1.60 |
| **damaged** | 67.4 | 45.1 | 33.8 | 15.8 | **1.70** | 1.70 |
| house peg | 71.0 | 48.1 | 36.2 | 17.7 | — | — |

**And the recommended branch is the better-formed one.** Damaged sits 1.9
to 3.6 points low at every rung, but its shape error is **1.70 against
retry's 3.20** — the rung-to-rung spacing is nearly twice as good and it is
the *level* that is wrong. A level shift is what composition recovers; a
shape error is not. So the evidence favours damaged plus a re-cut of the
four mixes — which is a retune, and `HANDOFF.md` still says not to clear a
check by tuning.

**Per-Technician spread**, which "what the rework must not quietly break"
asks for by name: 4.1–9.4 points, the **architect** weakest and the
**debugger** strongest at every rung on both branches. At Standard the
architect reads **40.1%** on the damaged branch — seven points under the
47% band — and 44.5% on retry. The mean hides this at both.

### 2. The security deck — which is the wrong question

| rung | installed | dead | **left** | cards the finale needs | left ≥ need |
|---|---|---|---|---|---|
| Easy | 6.00 | 1.16 | 6.84 | 6.87 | 66.7% |
| Standard | 6.00 | 1.21 | 6.79 | 6.88 | 68.0% |
| Hard | 6.00 | 1.53 | 6.47 | 6.89 | 59.0% |
| Nobulous | 6.00 | 1.66 | 6.34 | 6.89 | 56.5% |

The leftovers exist and are marginally too few. **But that count assumes
every mission is a physical card**, and the model does not derive them that
way — it reads the mission count off the three Assembly backs. If the backs
carry the missions, the deck holds Overheat cards alone (0.25–1.52) and
6.3 leftovers are six times what is needed.

**So the question is not "which deck" but "are missions cards at all".**
Three candidates now: the backs carry them and only Overheat is dealt; the
uninstalled Programs; or the **Limitations** deck, which `aos.py`'s own
comment already names as "the one deck the finale does draw from".

### 3. The allowance per rung — settled, and the proposal loses

| arm | Easy | Standard | Hard | Nobulous | shape |
|---|---|---|---|---|---|
| flat 2, damaged | 67.4 | 45.1 | 33.8 | 15.8 | **1.70** |
| 3/2/1/0, damaged | 75.6 | 45.1 | 24.5 | **5.8** | **16.54** |
| flat 2, retry | 70.0 | 48.6 | 37.6 | 18.3 | 3.20 |
| 3/2/1/0, retry | 78.6 | 48.6 | 27.4 | 6.7 | 18.58 |

**The allowance is too powerful a dial to vary by rung.** 3/2/1/0 lifts Easy
by 8.2 points and drops Nobulous by 10.0, a tenfold shape degradation, and
puts "complete every mission" at 5.8% against a 17.7% peg. **Settled: 2 at
every rung**, with composition carrying the rungs.

### 4. The Covert Sensor Array's retention condition

> **SETTLED 2026-12-22: "build it into your trio and complete the finale with
> at most one failed mission".** Jon's call off the measurement in "Can a
> player be asked for a clean finale?" below. The strict form was six and a
> half times harder than what it replaces; this one is the only other form
> that is a condition at all. Recorded in the draft rulebook; `rules/aos.html`
> and `rules/nrj.html` still carry the stage wording, because the stages game
> is what is printed.


Two sentences, both naming a structure the rework removes — `rules/nrj.html`
("build it and run **its stage** clean") and `rules/aos.html` ("run **its
stage** — *Erase the Audit Trail* — with no failed element"). Stages cease
to exist, and the second sentence also names the **effect**, which the
second-copy decision reassigned to a copy of Unobserved Entry. That sentence
loses both its noun and its verb.

The nearest analogue is "build it into your trio and complete the finale
with no failed mission", but **its achievability is not measured**: failures
average 1.15–1.19 a finale, so a clean *finale* is probably harder than the
clean *stage* it replaces, and by how much nobody has run. Whatever replaces
it must not name an Assembly effect, since the effects are drafts and one
has already moved.

---

## The branch, settled: retry — 2026-12-18

**Settled as *retry*.** The published ladder was measured on it, so
**70.0 / 48.6 / 37.6 / 18.3** stands at −1.0 / +0.5 / +1.4 / +0.6, and no
re-cut of the mixes is needed — which removes the retune the other branch
would have required. The register argued against retry on two grounds the
win rate does not show, and neither survives measurement.

| | win | Programs | worst 5% | dead | **Overheat** |
|---|---|---|---|---|---|
| retry, Easy | 69.8% | 12.42 | 21 | 1.41 | 0.35 |
| retry, Standard | 48.7% | 13.13 | 24 | 1.83 | 0.81 |
| retry, Hard | 37.4% | 14.23 | 27 | 2.40 | 1.25 |
| retry, Nobulous | 18.3% | 14.38 | 30 | 3.12 | 1.73 |
| damaged, Easy | 67.2% | 12.24 | 20 | 1.65 | **0.00** |
| damaged, Standard | 45.2% | 12.75 | 22 | 2.37 | **0.00** |
| damaged, Hard | 33.7% | 13.52 | 22 | 3.09 | **0.00** |
| damaged, Nobulous | 15.6% | 13.26 | 23 | 3.87 | **0.00** |

**The length objection does not survive.** The register said retry "runs
15–21 Programs against the shipped 10". It runs **12.4–14.4**, and damaged
runs 12.2–13.5 — a gap of 0.2 to 0.9 Programs. Both branches cost about the
same two or three extra Programs, and almost none of it is the loop.

**And retry is less deadly, not more.** It loses 1.41–3.12 cards a game
against damaged's 1.65–3.87, at every rung. Damaged is the harder game, so
it runs longer in the losing direction and buries more cards doing it.

**What retry does cost is the tail.** The 95th percentile runs 21 / 24 / 27 /
**30** Programs against 20 / 22 / 22 / 23. At Nobulous one game in twenty is
a thirty-Program sitting. That is the real price, and no mean contains it.

**The recommendation for the other branch rested on a false premise.** It
read "now that the Overheat cards are generated on the flip and no longer
depend on this branch for fuel" — but `OVERHEAT_ON_FLIP` is **False in every
configuration anything was ever measured in**, so the retry loop is the only
source and **damaged generates 0.00 Overheat cards at every rung.** Choosing
damaged would have silently deleted the Overheat mechanic, the finale deck's
Overheat component, and the two Assembly effects keyed to the pile. Read
backwards, that is also why those two effects measured so badly: the pile
they answer is thin even on the branch that makes it.

**The module default stays `False` on purpose.** `aos.run()` reads the
defaults and models the *shipped* game. The dial now carries the decision in
a comment, and the rule is explicit: **every rework harness must set
`OVERHEAT_RETRY` true.** Leaving that silent is what let the rework be
measured on the unchosen branch for two days.

---

## The deck: from a deck, but not the free one — 2026-12-18

**Settled: the missions come from a deck**, not off the three Assembly
backs. Which leaves which deck — and the cheapest candidate, the Programs
construction did not install, can be tested rather than argued about.
`FINALE_DECK_LEFTOVERS` caps the finale at that pile, which is the honest
reading of "deal from the Programs you did not install".

| | win | missions | pile binds | off peg |
|---|---|---|---|---|
| **from the leftovers** | | | | shape **4.41** |
| Easy | 72.8% | 6.52 | 58.3% | +1.8 |
| Standard | 50.9% | 6.48 | 56.2% | +2.8 |
| Hard | 40.1% | 6.28 | 63.4% | +3.9 |
| Nobulous | 19.3% | 6.17 | 64.3% | +1.6 |
| **from the backs** | | | | shape **3.14** |
| Easy | 70.0% | 7.11 | — | −1.0 |
| Standard | 48.6% | 7.11 | — | +0.5 |
| Hard | 37.4% | 7.11 | — | +1.2 |
| Nobulous | 17.9% | 7.12 | — | +0.2 |

The pile binds **more than half the time** — 56.2% to 64.3% of finales are
shortened, from 7.11 missions to 6.17–6.52. On its own that is survivable.

**What is not survivable is which way the bias points.** A shorter finale is
an easier finale, and the pile is smallest exactly where construction went
worst: the cap binds 58.3% of the time at Easy and 64.3% at Nobulous, and
the finale loses 0.59 missions at Easy against 0.95 at Nobulous. **The rule
refunds difficulty in proportion to how badly the player did.** Every rung
comes in high, the middle worst, and the shape error rises from 3.14 to 4.41.

**That is a negative feedback loop, not a tuning error.** It cannot be
dialled out by re-cutting the mixes, because the mixes set how hard
construction is and the loop pays back a fraction of exactly that. Lose more
Programs, get a shorter finale. The uninstalled Programs are the wrong deck
for a better reason than their size.

**So it is a new deck, and the size is 8** — the trio asks 6, 7 or 8 by
capacity and averages 7.11, with the Overheat cards shuffling in on top at
0.35–1.73 a game. The pipeline cost is known: art, a `CARD_MANIFEST` entry,
a `tts/decks.py` entry, a `build_catalog` entry, and — the Wake-Up card
lesson — a `pack.py` `GAMES` entry **in the same change that renders it**,
with `audit_pnp.py` afterwards.

**But eight identical cards are a counter, not a deck.** In the model a
mission carries nothing but a Target, identical for every one of them, so a
new deck as specified is a stack of eight cards that all say 6. If the set
is paying for art, a manifest entry, a TTS deck and a PnP page, the deck
should earn it by making the missions **differ** — and nothing in the design
says how, nor has anything priced it. A uniform stack is a legitimate answer
too, and the cheap one: it makes the deck a randomiser for where the Overheat
cards fall, which is a real job but a small one.

---

## Making the missions differ, by Target — 2026-12-18

**The eight mission cards differ.** The cheapest axis is the Target itself,
so the deck deals a per-card Target in place of the flat 6. **Hold the mean
at 6 and vary the spread**, because the mean is what the ladder was placed
on.

| spread | realised mean | Easy | Standard | Hard | Nobulous | failed |
|---|---|---|---|---|---|---|
| uniform `6 6 6 6 6 6 6 6` | 6.000 | 69.8 | 48.8 | 38.1 | 18.4 | 1.18 |
| narrow `5 5 6 6 6 6 7 7` | 6.001 | 75.0 | 52.5 | 40.2 | 19.6 | 1.06 |
| wide `4 4 5 6 6 7 8 8` | 6.000 | 81.1 | 56.8 | 43.4 | 21.2 | **0.72** |
| verywide `3 4 5 6 6 7 8 9` | 6.002 | 80.7 | 56.5 | 43.2 | 21.1 | 0.76 |
| house peg | — | 71.0 | 48.1 | 36.2 | 17.7 | — |

**Holding the mean does not hold the difficulty.** Spread is worth **+4
points at a range of 2 and +8 to +10 at a range of 4**, monotone, because
the player *adapts*: funding is "all" and the Target is revealed before dice
are committed, so a low Target is cleared by one Assembly while two hold the
line, and a high Target gets everything. Variance is pure upside to a player
who can size the response to it. **And it saturates past a range of four** —
wide and verywide are the same arm to within noise.

So a varying Target cannot be printed at mean 6: the narrow spread wants
about +0.4 on the mean and the wide spread about +1.

### And the reason to want it does not hold

The case was never that the cards should differ. It was that a revealed
Target would finally give "how many Assemblies is this mission worth" an
input, where at a flat Target the margin sweep was a plateau and then a
cliff.

| margin | flat win | flat payload | **wide win** | **wide payload** |
|---|---|---|---|---|
| −1.0 | 42.9% | 0.8% | 49.4% | 1.5% |
| 0.0 | 48.6% | 4.7% | 56.7% | 2.8% |
| **+0.5** | **48.9%** | 5.9% | **56.8%** | 4.0% |
| +1.0 | 35.7% | **34.1%** | 54.2% | 8.8% |
| +1.5 | 21.9% | **63.2%** | 50.3% | 15.7% |

**The optimum does not move and the cliff goes away.** Both peak at +0.5.
What changes is the price of being wrong: over-committing by one step costs
**13.2 points at a flat Target and 2.6 at a wide one**, a fourfold reduction
in the penalty.

~~**So a varying Target does not give the finale a decision. It replaces a
decision with an instruction.**~~ **Corrected the same day — see "Does
reading the Target pay" below.** The margin conclusion stands: the margin
dial is not where the decision lives. But the claim that there is no
decision was an artefact of the harness, which reads the Target for free and
optimally, and a Target-blind player turns out to be **17 points worse** on
a varied deck. The spread is not a non-decision; it is an *easy* decision
with a very large payoff.

**What is genuinely good about it, and it is not nothing:** the finale
becomes forgiving of a misjudgement. A player who over-commits an Assembly
currently loses the game a third of the time; with a spread of four they
lose 2.6 points of win rate. A cliff is tension and a slope is
accessibility, and which is wanted is a design question — but that is the
real effect of the change, and not the effect it was asked for.

**A caveat on shape error at this sample size.** The uniform arm reads shape
4.39 where the identical configuration measured 3.14 in the deck section —
the same game on a diverged random stream. Per-rung offsets moved by at most
0.5 while the shape error moved 1.25, so **shape amplifies small per-rung
noise** and a difference under about 1.5 is not a measurement here. The
comparisons above rest on the per-rung offsets, which are robust.

---

## Does reading the Target pay? — 2026-12-18, correcting the section above

Outside review pointed out that my test — does a card-conditioned policy
beat a fixed one — would pass for a deck that merely taught the player eight
instructions, and proposed a four-policy decomposition instead. Checking the
model against that taxonomy found something worse than a weak criterion.

**The commitment rule is `want = need + margin`.** It scales with the
revealed Target, so **the modelled player is card-conditioned by
construction** — policy B in that taxonomy, and never policy A. Every
published arm read the Target for free and optimally. So "the player adapts
the spread away" was not a finding; it was in the harness. `FINALE_COMMIT_ABSOLUTE`
makes the commitment ignore the Target, set to the mean plus the same
margin, so the two policies agree exactly on a flat deck.

| rung | deck | A blind | B reads | Δ card |
|---|---|---|---|---|
| Standard | flat 6 | 46.9% | 48.9% | +2.01 |
| Standard | **wide 4–8** | **39.9%** | **57.0%** | **+17.11** |
| Nobulous | flat 6 | 17.1% | 18.6% | +1.43 |
| Nobulous | **wide 4–8** | **14.3%** | **21.2%** | **+6.89** |

**Reading the Target is worth 17 points on a varied deck and 2 on a flat
one.** A blind player is *hurt* by the spread (46.9 → 39.9); a reading
player is helped (48.9 → 57.0). The interaction is **+15.1** at Standard and
+5.5 at Nobulous.

So the correct statement is narrower than the one I published this morning:
**the spread is an easy decision with a huge payoff, not an absent one.** It
rewards competence rather than judgement — which for a solo campaign game may
be perfectly acceptable, but it is a different design object from tension,
and the distinction is worth keeping.

**And the flat Δ of +2.0 is not noise.** On a flat deck the two policies
differ only in that the blind one also ignores the **Overheat raise**, so
+2.0 is the value of noticing that the Target went up by 1. That is the
cheapest decision in the finale and it is already worth two points.

## Coupled production: both candidates are a tax, not a trade

The same review proposed missions that change the *production function* of
allocated dice rather than the amount demanded, coupling the two loss
conditions through successes — the one resource measured as genuinely
granular. Its two picks, four of the eight cards carrying the twist:

- **Signal Interception** — if the line rolls under 3, the mission loses 2.
- **Security Lockdown** — a failed mission halves the line's output.

| arm | Easy | Standard | Hard | Nobulous | fires |
|---|---|---|---|---|---|
| baseline | 69.0 | 48.4 | 38.0 | 18.7 | — |
| signal | 67.1 | 47.0 | 36.9 | 17.9 | 0.69–0.93 |
| signal, commit less | 67.1 | 47.0 | 36.7 | 17.9 | 0.66–0.83 |
| **signal, commit more** | **71.1** | **49.0** | **38.3** | 18.3 | 1.80–1.91 |
| lockdown | 69.4 | 48.6 | 38.2 | 18.6 | 0.54–0.57 |
| **lockdown, commit more** | **72.6** | **50.1** | **39.2** | 18.9 | 0.27–0.29 |
| lockdown, commit less | 69.3 | 48.6 | 38.0 | 18.5 | 0.58–0.60 |

**Signal Interception is a −1.4 point tax and Security Lockdown does
nothing** (−0.4 to +0.2, inside noise). Lockdown fails for a reason the
resource table predicts: it routes a continuous penalty into a binary
counter whose first step already catches nearly everything, and it only
fires on a turn the player has already lost the mission, when the line's
output is small anyway.

**Both do move the per-card optimum — upward.** Committing *more* on a
twisted card beats the standing policy for both, by 2 to 4 points, where
committing more *globally* was catastrophic (35.7% at margin 1.0). So the
cards genuinely reward deviating from a standing policy, which is more than
the Target spread's margin sweep showed.

**But the deviation is the same for both cards: commit harder.** A player
learns one rule and applies it to both, which is precisely the "eight
instructions" failure the review warned about, arriving with two cards and
one instruction. And for Signal Interception the right response is to ignore
the coupling the card exists to create — committing more makes it fire twice
as often (0.78 → 1.89) and still wins.

---

## Making the line worth holding — 2026-12-18

Both coupled-production candidates punished a thin line and were out-earned
by abandoning it. These three let the line **buy** instead.

### Foresee: defence buys information, and it works

Clearing a threat reveals the next mission's Target. Baseline is the *blind*
policy on the wide deck — the only place sight is worth anything — and the
ceiling is the reading policy.

| Standard | win | committed | failed | payload | sights/turn |
|---|---|---|---|---|---|
| A blind, no help | 40.0% | 1.17 | 1.65 | 5.6% | — |
| **A blind + foresee** | **53.0%** | 1.36 | 0.92 | 6.1% | 0.58 |
| A blind + foresee, hold back | 52.2% | 1.33 | 0.98 | 6.0% | 0.60 |
| B reads everything | 56.8% | 1.43 | 0.58 | 4.0% | — |

**The line bought +13.10 of a +16.89 gap — 78%**, and 80% at Nobulous. It
earns a look on 0.58 of turns and captures 0.78 of the value. Failures fall
1.65 → 0.92, and **the payload loss barely moves** (5.6% → 6.1%): the
information is not being paid for out of the defence, which is what separates
this from every coupled-production arm.

It is **the only mechanism tested that makes defensive output productive
without being out-earned by abandoning the line** — and far too strong to
print as it stands. Note what it does *not* add: holding back on top of
foresee is slightly worse, so the decision is not about the commitment
margin. It is about whether to clear a threat at all, which is the first time
that question has had an answer other than "insurance".

### Relay: defence becomes production, and it inverts the game

| arm | Easy | Standard | Hard | Nobulous | carried |
|---|---|---|---|---|---|
| baseline | 69.3 | 48.5 | 38.0 | 18.8 | — |
| relay cap 1 | 77.8 | 54.1 | 41.8 | 20.7 | 3.92 |
| relay cap 2 | 79.1 | 55.1 | 42.5 | 21.0 | 7.11 |
| relay cap 3 | 79.4 | 55.1 | 42.6 | 21.0 | 9.47 |
| **relay 2, hold back −0.5** | **80.3** | **56.4** | **43.4** | **21.8** | 8.44 |

Cap 1 is already +6 and cap 3 saturates. **The best arm under-commits to the
mission** — `committed` falls 1.18 → 1.04 and payload loss 4.4% → 1.6%. So
relay creates a policy shift, opposite to the coupled cards, but what it
creates is a **defence-first game** rather than a fixed version of this one.

### Forgive: the control, and it refutes a rule of mine

| arm | Easy | Standard | Hard | Nobulous | fires |
|---|---|---|---|---|---|
| forgive every 2 | 80.3 | 56.0 | 43.2 | 21.1 | 0.68–0.77 |
| forgive every 3 | 78.8 | 54.9 | 42.4 | 20.8 | 0.47–0.56 |
| forgive every 5 | 75.3 | 52.9 | 40.8 | 20.1 | 0.22–0.28 |

**+9.3 / +7.8 / +4.3 at Easy as N goes 2 / 3 / 5 — the value scales with the
rate**, where the resource table predicted it would price flat.

**The rule has a scope limit I had not noticed.** "A card on a binary loss
counter is worth the counter however narrow its trigger" was derived from
*once-a-game* effects, comparing a trigger firing in 52.7% of finales against
one in 14.8%, both measuring +6. A **repeatable** effect is different: N sets
how often it fires, and a rate is continuous even where the counter is
binary. Corrected in the brief.

### Where this leaves the question

Defence can be made worth holding, and **information is the currency that
does it** without being out-earned — 78–80% of the largest measured quantity
in the finale, with the payload loss unmoved. But sight at one cleared threat
is worth +13 and relay at cap 1 is worth +6. **The next question is not
whether the line can buy something. It is how little it can be allowed to
buy.**

---

## How little can the line be allowed to buy? — 2026-12-18

Three axes cheapen the transaction: the **bar** (cleared threats a look), the
**grain** (the Target, or only which side of the deck's median it falls on),
and the **share** (how many of the eight cards offer a look at all — the axis
that matters for a deck, because sight is a card's property and not a global
rule). All against the blind policy on the wide deck.

| arm | Standard | Nobulous | failed | payload | looks |
|---|---|---|---|---|---|
| blind baseline | — | — | 1.66 | 5.5% | — |
| cost 1, full, all 8 | +13.18 | +5.56 | 0.93 | 6.0% | 4.07 |
| cost 2, full, all 8 | +8.85 | +3.86 | 1.25 | 5.7% | 2.30 |
| cost 3, full, all 8 | +6.36 | +2.74 | 1.39 | 5.5% | 1.44 |
| cost 1, **half**, all 8 | **+13.89** | +5.76 | 0.89 | 6.2% | 3.70 |
| cost 1, full, 4 of 8 | +8.07 | +3.96 | 1.28 | 5.7% | 2.20 |
| cost 1, full, 2 of 8 | +4.54 | +2.53 | 1.46 | 5.7% | 1.14 |
| **1 of 8, cost 1** | **+2.51** | **+1.60** | 1.54 | 5.7% | 0.58 |
| 2 of 8, cost 2 | +4.06 | +2.06 | 1.48 | 5.7% | 0.91 |
| reads everything | +16.90 | +7.03 | 0.58 | 4.0% | — |

**The printable point is one card in eight at one cleared threat** — +2.51 at
Standard, +1.60 at Nobulous, inside a band about 3 points wide. As a card it
is one line: *"If you cleared a threat this turn, look at the next mission."*
And it is **one** card, not eight.

**Share is the cleanest lever** and close to linear in the count: 8 / 4 / 2 /
1 cards gives +13.18 / +8.07 / +4.54 / +2.51. The bar is coarser and costs a
line of rules text where the share costs nothing.

### Coarse information is more expensive than full, which is backwards

"Hot or cold" beats the exact Target at every dose: **+13.89 against +13.18**
on all eight, +10.58 against +8.85 at cost 2, +3.21 against +2.51 at one card
in eight. The coarse signal is a *shrunk* estimate, and shrinkage beats the
point estimate when the response is lumpy — the real Target of 8 pulls a
third Assembly onto the mission and strips the line, where the high half's
mean of 7.0 commits two and keeps one back. With an allowance of 2 a
written-off mission is affordable and a stripped line is not.

**But part of that is the policy, and the gap deserves naming.** The triage
branch in `_finale_commit` — *"a write-off spent on purpose, which is what
the allowance is a budget for"* — sits after the `FINALE_MISSION_FUND ==
"all"` return, so **it has never run in any measured arm of the reworked
finale.** The modelled player cannot choose to write a mission off; it always
tries to clear. Full sight therefore makes it play *worse* on the extremes,
and the coarse band accidentally supplies the restraint triage would have
supplied deliberately. A human reading Target 8 would simply write it off. So
full sight is understated here, and the inversion is evidence about the
harness as much as about the card.

### What the printable dose actually buys

At one card in eight, threats cleared a finale move **5.46 → 5.52**, which is
nothing. The card is a +2.5 bonus, not a behavioural change. The version that
made the line worth holding — clearing on 0.58 of turns, failures 1.66 → 0.93
— costs four times the whole band.

**So the choice is not "how little" after all.** Print it cheap and get a
small bonus that changes no decisions, or print it strong and pay for it with
a higher mean Target. **Shrinking it until it fits removes the thing that
made it interesting.**

One exception worth keeping: at **Nobulous every sight arm drops payload loss
from 6.8% to 5.7%**, the cheapest included, and threats cleared rise 5.32 →
5.39. Where threats bite hardest the card changes behaviour even at one in
eight.

---

## Is this mission worth attempting? — 2026-12-18

Outside review put the triage gap above every card result and asked that
mission-card work stop until it was measured. It was right to.

| Standard | win | want | luck | aband | turn | cleared | payload | wspare |
|---|---|---|---|---|---|---|---|---|
| A flat blind none | 46.6% | 0.00 | 1.24 | — | — | 5.72 | 5.6% | 1.07 |
| B flat full none | 48.7% | 0.00 | 1.12 | — | — | 5.69 | 5.9% | 1.12 |
| D wide blind none | 39.7% | 0.00 | 1.66 | — | — | 5.46 | 5.5% | 0.83 |
| E wide blind **state** | 41.8% | 0.25 | 1.59 | 0.25 | 4.19 | 5.78 | 1.5% | 0.62 |
| F wide full none | 57.0% | 0.00 | 0.57 | — | — | 5.46 | 4.0% | 1.46 |
| G wide full **cost** | 50.8% | 1.56 | 0.46 | 1.56 | 3.69 | 6.17 | 0.5% | 0.15 |
| H wide full **state** | 57.5% | 0.52 | 0.53 | 0.52 | 4.66 | 6.14 | 1.3% | 1.01 |
| I wide earned none | 53.1% | 0.00 | 0.93 | — | — | 5.66 | 6.1% | 1.18 |
| J wide earned **state** | 54.9% | 0.44 | 0.78 | 0.44 | 4.78 | 6.09 | 1.9% | 0.91 |

**The premise is half right.** Winners leave **0.83–1.46 of the two failures
unspent**, so they consume half to one of them — accidentally. Nothing was
ever spent on purpose, which is the part the review has right, but the
allowance is not idle. And the slack is largest (1.46) exactly where triage
helps least.

**The contextual rule is the only one that works, and by a wide margin.** The
bare Target threshold is *actively harmful*: abandoning every Target-8 mission
costs **6.2 points** against attempting everything. The state-conditioned rule
gains +0.55. **The gap between the naive rule and the contextual one is +6.72
at Standard and +2.85 at Nobulous — larger than any card effect measured in
this whole exercise**, and exactly the "another instruction" failure the
review predicted. The timing confirms it: state abandons at turn 4.66 against
cost's 3.69, so the contextual policy waits to see how the finale is going.

The mechanism is the defence. Payload loss collapses 4.0% → 1.3% and threats
cleared rise 5.46 → 6.14: three Assemblies on the line for one turn is worth
more than the mission they were going to lose anyway.

### But information and triage are substitutes, not complements

| triage is worth | |
|---|---|
| with no sight at all | **+2.07** |
| with earned sight | +1.72 |
| with full sight | +0.55 |

Triage is worth most where the player knows least and nothing where it knows
everything. **Both fix the same deficiency** — committing to missions that
should not be attempted. Sight stops it by sizing the commitment correctly;
triage stops it by declining. So a finale where defence both prevents losses
*and* buys intelligence, *and* failures are tactical sacrifices, is two
solutions to one problem. The design should pick one.

### And the diagnostic did not clear

The review is formally right that full information weakly dominates coarse
under an optimal policy — a player given the exact Target can always discard
the precision — so the measured reversal is **policy misspecification, not a
property of the game**. Kept as a benchmark:

| | Standard | Nobulous |
|---|---|---|
| coarse − full, no triage | +0.61 | +0.19 |
| coarse − full, with triage | +0.92 | +0.13 |

**It does not shrink.** Triage repaired a different hole from the one the
reversal diagnoses: "never declines a mission" is not the same defect as
"over-reacts to an extreme Target within an attempt".

**What this does not settle:** the state policy is hand-written — a bar, a
reserve, an urgency test — so +0.55 is a heuristic's figure and not a
ceiling. Enumerating the eight Assembly assignments and evaluating
continuation values would give a real upper benchmark, and until that exists
every "the player adapts it away" claim here carries the caveat that one such
claim already had to be struck.

---

## The eight-assignment benchmark — 2026-12-19

Outside review: the aggression dial cannot represent deliberate sacrifice,
asymmetric Assembly selection or the changing marginal value of a failure, so
it should not be the benchmark for optimal play. Built as
`simulation/aosbench.py` — kept rather than left in scratch, because it is a
standing benchmark and not a sweep.

**How it is kept honest.** Construction is not re-implemented: `aos.py` runs
it and an inert hook captures what reaches the finale, so the benchmark
differs from the model of record *only* in the finale turn loop.

| test | result |
|---|---|
| `alloc()` vs `_finale_allocate` on 4,000 random inputs | **4000/4000 identical** |
| same captured finales, same policy | **95.23% vs 95.23%**, failures 0.57, missions 7.11 |

Those are arm F's own figures to the digit.

| policy | Standard win | failed | aband | Nobulous win | gap |
|---|---|---|---|---|---|
| heuristic (the dial) | 95.23% | 0.57 | 0.00 | 92.07% | — |
| rollout, independent | 97.80% | 0.55 | 0.12 | 95.91% | +2.57 / +3.85 |
| rollout, paired | 97.71% | 0.60 | 0.13 | 95.19% | +2.48 / +3.12 |
| **rollout, paired + incumbent** | **98.53%** | 0.74 | 0.17 | **95.43%** | **+3.30 / +3.37** |

**The dial leaves about three points of finale win rate on the table**, and
since one-step rollout improvement is a *lower* bound on optimal play, optimal
play is at least that far above it.

**And the gain is not triage.** The rollout abandons only 0.12–0.17 missions a
finale against the heuristic triage policy's 0.52. The three points come from
**asymmetric assignment** — *which* Assemblies, not how many — exactly the
capability the review named. The dial sorts the three by how many dice they
can place and takes a prefix, so it can never send the second-best Assembly
to the mission and the best one to the line.

### A harness bug worth recording, because the first run said the opposite

At 24 independent rollouts the first version scored **−0.18** at Standard
while abandoning 1.25 missions a finale and spending 2.05 of its two
failures. One-step rollout cannot be worse than its base policy when the
estimates are exact, so a negative gap had to be the estimator — and it was
not max-bias. **The tie-break was the policy.** Actions were enumerated by
bitmask and **mask 0 is the empty set**, so with `v > bestv` from −1.0 every
tie went to the action examined first, which is *abandoning the mission*. At
24 rollouts many states have all-equal estimates, so the finale was being
thrown away by an iteration order. Making the heuristic's own action the
incumbent that keeps ties took abandonment from 1.25 to 0.17 and the gap from
−0.18 to +3.30.

**Common random numbers are right here and wrong for a ladder.** Rolling every
action out on the same streams pairs the comparison and collapses the variance
of the *difference*, which is what an argmax needs — the exact opposite of the
rule for difficulty sweeps, where one shared stream across cells correlates
them and hides real gaps. There the levels are wanted; here only the contrast
between actions in one state.

### What this settles

That the dial is not a ceiling, and that **every "the player adapts it away"
figure in this project is measured through a policy about three points short
of a one-step improvement** — so any card priced against it is priced against
a weak opponent, and the direction of that error is known. It does *not*
establish what optimal play looks like: 24 rollouts is coarse, the base policy
inside each rollout is still the dial, and a deeper improvement would need
more samples or a second iteration.

---

## The eight mission cards, designed and measured — 2026-12-19

Designed against the brief's resource table, then measured in three nested
arms. Harness `simulation/aosdeck.py`; workings in `simulation/aosprereq.txt`.

| card | T | clause | budget |
|---|---|---|---|
| **Precision Extraction** | 6 | only one Assembly may fund it | the commitment |
| **Forced Entry** | 8 | at least two must fund it | the commitment |
| **Blind Drop** | 6 | commit before the Target is revealed | information |
| **Sealed Corridor** | 5 | no purple die on a funding Assembly | colour, sparse |
| **Dead Weight** | 4 | advance the payload one step on reveal | the track |
| **Open Ground** | 7 | no threat arrives this turn | threats |
| **Emergency Reroute** | 7 | on failure, the payload takes the hit | both counters |
| **The Long Haul** | 5 | set aside; resolved after the last mission | timing |

Names follow the outside proposal where its concept survived; Signal
Interception and Security Lockdown are not here because they measured as a
tax and a null on 2026-12-18.

| arm | Easy | Standard | Hard | Nobulous | fails | track |
|---|---|---|---|---|---|---|
| A uniform, flat 6 | 70.23 | 49.35 | 37.62 | 17.94 | 1.14 | 0.51 |
| B the Targets only | 80.85 | 56.62 | 43.17 | 20.35 | 0.59 | 0.89 |
| C the whole deck | 80.40 | 55.88 | 43.02 | 20.08 | 0.70 | 1.54 |

**B − A = +10.62 / +7.27 / +5.55 / +2.41. C − B = −0.45 / −0.74 / −0.15 /
−0.27.** The spread is the entire deck and **the text is worth nothing** —
eight clauses, every one firing, moving less than a point in total and in the
wrong direction. Leave-one-out finds nothing hiding in the net: dropping
`cap1` costs +0.40/+0.38/+0.40/+0.50, and **dropping `floor2` reproduces the
full deck to every digit on all four rungs.**

### Three findings, each sharper than the number

**A commit floor is a restatement of its own Target.** `floor2` fires 0.886
times a finale and is exactly inert, because at Target 8 the policy already
wants two Assemblies — `want = need + 0.5 = 8.5` against about 5 from one. A
floor binds only on a *low* Target, where one Assembly would have sufficed,
and there it is a pure tax; a cap binds only on a *high* one, where it is
near-lethal. There is no third pairing.

**`cap1` helps the player, and that tells you which budget is pressed.** It
raises failures (0.70 against 0.62), lowers the payload (1.54 against 1.62)
and nets +0.4. Trading a failure for two Assemblies on the line is a *good*
trade here, because the payload runs 1.5 of 4 and the allowance 0.6 of 3.

**A DEALT CARD HAS NO TIMING, so a conditional clause fires at the product of
two rates.** This corrects the brief's own rule. "A once-a-game card on a
binary counter is worth the counter however narrow its trigger" was derived
from the *Assembly* effects, which the player **holds** and spends when it
suits — their trigger is a choice. A mission card's moment is chosen by the
shuffle. Emergency Reroute fires **0.001** times a finale; inverted as
`absorb` it fires 0.044 — forty-four times more — and is still worth
+0.33/+0.10/+0.06/+0.13. 0.044 is 0.125 × 0.35, its deck share times the
activation rate, exactly. **Conditional clauses cannot go on mission cards.**
The seven unconditional ones all fire 0.75–0.89, essentially whenever drawn.

### And the mean must rise with the spread

| arm | Easy | Standard | Hard | Nobulous | finale | &#124;off&#124; |
|---|---|---|---|---|---|---|
| every Target +1, no clauses | 71.52 | 48.19 | 37.19 | 17.48 | 78.8–84.0 | **0.46** |
| every Target +1, with clauses | 68.46 | 47.31 | 36.54 | 16.77 | 75.6–80.4 | 1.15 |
| house peg | 71.00 | 48.10 | 36.20 | 17.70 | | |

**Targets 5, 6, 6, 7, 7, 8, 8, 9 land on the peg** — |off| 0.46 against the
2.1 bar, better than the printed game's own 1.10, with the finale inside the
75–85% band on every rung. A spread around mean 6 is *not* the difficulty of
a flat 6, because a policy that reads the Target banks the cheap missions.

**What that means for the art.** The eight Targets carry the design and the
text is nearly free, so write the clauses for how the cards **read** — eight
jobs that feel different — and tune the ladder with the Targets alone. That
is `perception-over-precision` arriving where it predicted, and it is a
better outcome than clauses that mattered, because flavour and balance stop
competing for the same knob.

---

## Re-cutting the mixes — 2026-12-19, and they do not need re-cutting

Two stages, per the project's own rule: a cheap sweep of all **456** legal
14-card mixes to rank, then placement on seeds the pick was not made on.
345 survive the class floor — every rung deals at least one Specialized and
one Unstable. Harness `simulation/aosmix.py`.

| ladder | Easy | Standard | Hard | Nobulous | &#124;off&#124; | seeds |
|---|---|---|---|---|---|---|
| A, from the sweep | 70.40 | 48.85 | 34.77 | 14.88 | 1.40 | 457, 1699 |
| B, from the sweep | 70.40 | 44.94 | 33.15 | 14.88 | 2.41 | 457, 1699 |
| **the incumbent** | 68.88 | 47.85 | 37.25 | 18.12 | **0.96** | 457, 1699 |
| A, from the sweep | 70.06 | 50.00 | 33.38 | 15.02 | 2.09 | 211, 3301 |
| **the incumbent** | 69.15 | 49.58 | 37.00 | 17.65 | **1.05** | 211, 3301 |

**The incumbent wins on both independent seed pairs** — 0.96 and 1.05 against
the 2.1 bar, finale 76.9–81.3% on every rung, inside the band everywhere. The
earlier `deck7` reading of 1.15 was these same mixes on another seed pair.
**Nothing is re-cut.**

### The sweep's picks failed the same way twice, and that is the finding

It said `(0,3,3,8)` was 17.50; it placed at 14.88 and 15.02. It said
`(1,5,4,4)` was 35.83; it placed at 34.77 and 33.38. The misses are 2.6–2.8
points and they point the **same way** on independent seeds, so this is not
placement noise — the sweep was wrong about those cells.

**Winner's curse, and the arithmetic is plain.** 240 games a mix puts the
standard error near 2.4 points at the Nobulous end. Taking the argmin of
|sweep − peg| over 345 candidates does not sample the cells nearest the peg;
it samples the cells whose sweep *error* points at the peg. With that many
near-tied candidates the expected selection bias is about one standard error,
and the observed bias is 2.6–2.8. **The cells did not drift. They were chosen
because they were flattered.**

So the rule in this project needs its second half said out loud. "Rank with a
cheap sweep, never place" is not enough: **a rank chosen from hundreds of
cells is itself a placement.** Either place every serious candidate, or narrow
the field on something other than the number being optimised.

## Hard Shoulder, measured — and the clause set with it — 2026-12-19

*Hard Shoulder* was the one mission clause chosen rather than measured, and
the reason given for keeping it that way was wrong. It is implemented as
`noadvance`: standing threats do not advance on the turn it is revealed.
`MISSION_DECK_V3` is the printed deck.

| arm | Easy | Standard | Hard | Nobulous | \|off\| | finale |
|---|---|---|---|---|---|---|
| targets7, no clauses | 71.52 | 48.19 | 37.19 | 17.48 | 0.46 | 78.8–84.0 |
| deck7, dead reroute in the slot | 68.46 | 47.31 | 36.54 | 16.77 | 1.15 | 75.6–80.4 |
| **deck8, Hard Shoulder** | **70.02** | **48.60** | **37.42** | **17.31** | **0.77** | 78.0–82.2 |

**The card is what puts the printed deck on the peg.** With the dead
Emergency Reroute in the slot Easy sat 2.54 light; with *Hard Shoulder* it
sits 0.98.

Leave-one-out over all eight clauses, off `deck8`. Positive means the clause
**helps** the player.

| clause | card | Easy | Standard | Hard | Nobulous |
|---|---|---|---|---|---|
| `cap1` | Precision Extraction | +11.14 | +8.29 | +6.27 | +2.79 |
| `nothreat` | Open Ground | +8.08 | +5.41 | +4.73 | +1.96 |
| `noadvance` | **Hard Shoulder** | **+1.71** | **+1.43** | **+0.92** | **+0.60** |
| `blind` | Blind Drop | 0.00 | 0.00 | 0.00 | 0.00 |
| `floor2` | Forced Entry | 0.00 | 0.00 | 0.00 | 0.00 |
| `nopurple` | Sealed Corridor | −2.21 | −0.86 | −1.33 | −0.36 |
| `delay` | The Long Haul | −3.06 | −1.73 | −1.20 | −0.19 |
| `payload` | Dead Weight | −7.13 | −4.92 | −3.77 | −1.79 |
| | **sum** | +8.53 | +7.62 | +5.62 | +3.01 |
| | **net, deck8 − targets7** | −1.50 | +0.41 | +0.23 | −0.17 |

**The clauses are not "close to free" — they cancel.** The net is small; no
single clause is. The leave-one-out sum (+8.53 at Easy) does not reconcile
with the net (−1.50), a ten-point interaction, because every clause touching
the payload track or the die pool competes with the rest for one budget. The
earlier claim that "no single one is worth 0.5" came from a partial
leave-one-out in which only `cap1`, `floor2` and `absorb` had been dropped —
and two of those three are the free ones. Corrected in the draft rulebook.

**It is not *Open Ground*'s twin.** Three to five times apart, and the split
is in the loss condition: drop *Open Ground* and the share of finales lost to
the payload goes 12.4 → 22.3; drop *Hard Shoulder* and it goes 12.4 → 14.6.
Removing an activation and deferring one are different purchases.

**Unconditional in text, conditional on the board.** It fires 0.372 times a
finale against ~0.877 for every other clause — it acts on 42% of the turns it
is drawn, because only 51% of finale turns have a standing threat to hold
(the new `stand%` column; spare successes clear threats faster than `RATE=1`
supplies them). The softer form of what killed Emergency Reroute. Counted as
"a threat was standing", not "the card was drawn", per
*zero-means-did-not-act*; confirmed from inside the table, since on the
`drop=nothreat` arm, where more threats stand, it fires 0.470.

**Two cards are worth exactly nothing, for two explained reasons.** `blind`
and `floor2` reproduced the base to every digit on all four rungs and on
`fails`, `track`, `lost%` and `stand%` too — the signature of a no-op, not of
a cheap card. Probed by moving each card to Target 4 (`deck8@<clause>:<n>`):
`blind` then costs −6.20/−4.13/−3.28/−1.58 and `floor2` −3.75/−2.87/−1.79/−1.02.
Both are live. They are free *where they sit*: **Blind Drop's Target is 7 and
the deck's mean Target is exactly 7.0**, so the blind and the informed
commitment are the same number — a cross-card coupling that breaks the moment
any other Target changes — and Forced Entry asks for two Assemblies at a
Target one Assembly cannot pay, so the policy already sends two.

**Read `cap1`'s +11.14 as a policy artifact.** The commit heuristic
over-funds — today's eight-assignment benchmark put a rollout policy +3.30
ahead of it at Standard — and *Precision Extraction* forbids exactly that.
Drop it and failed missions fall (1.00 → 0.57) while lost-to-payload rises
(12.4 → 29.1) and standing threats rise (51.0 → 61.6): the dice spent
over-funding a mission are dice not chipping a threat. `nothreat` and
`noadvance` are board-state, not policy, and are safe to read.

Nothing changed. `deck8` is at |off| 0.77 against the 2.1 bar with the finale
in band on every rung. Workings in `simulation/aosprereq.txt`.

## The two dead mission cards, redesigned — 2026-12-19

*Blind Drop* and *Forced Entry* measured exactly zero and are replaced. **The
eight Targets are unchanged; only the two clauses moved.** Nothing printed or
on the table had to change — the eight mission cards exist only in
`rules/aos_mission_draft.html` and the model's write-ups.

| | | Target | |
|---|---|---|---|
| **Service Tunnel** | `repair` | 7 | Move the payload **back** one step as this card is revealed. |
| **Point of No Return** | `costs2` | 9 | If this mission fails, it counts as **two** failed missions. |

Four candidates were implemented and measured as single-card swaps into
`deck8`. The baseline for every swap is `deck8` with the old clause dropped,
which for these two *is* the base deck to every digit — that is what "worth
exactly zero" means. Negative costs the player.

| clause | slot | Easy | Standard | Hard | Nobulous | fires |
|---|---|---|---|---|---|---|
| `nochip` | T7 | −1.33 | −1.43 | −0.94 | −0.52 | 0.471 |
| `nochip` | T9 | −1.48 | −1.33 | −1.00 | −0.43 | 0.463 |
| `costs2` | **T9** | **−4.27** | −3.16 | −2.42 | −0.89 | **0.129** |
| `costs2` | T7 | −0.58 | −0.75 | −0.36 | −0.33 | **0.028** |
| `repair` | T7 | +3.48 | +2.63 | +1.89 | +0.94 | 0.417 |
| `repair` | T9 | +3.75 | +2.55 | +1.79 | +0.88 | 0.408 |
| `either` | T7 | −1.67 | −0.85 | −1.04 | +0.12 | 0.883 |

**One clause is Target-sensitive and two are not.** `costs2` fires 4.6× as
often at Target 9 as at Target 7, because it acts only on a failure and the
hardest mission is the one that fails — that card is placed on evidence. My
hypothesis that `nochip` would be vacuous at Target 9 (the player empties the
trio, so there is no spare to lose) was **wrong**: the spare comes from the
Assemblies left on the line, and how many those are barely moves with the
Target.

**A free card is load-bearing.** The obvious filling — a real complication in
each dead slot — takes the ladder out of band.

| deck | (61, 907) | \|off\| | (211, 3301) | \|off\| |
|---|---|---|---|---|
| V3, two dead cards | 70.02 48.60 37.42 17.31 | 0.77 | 70.60 50.56 37.92 18.08 | 1.24 |
| V4, `nochip`+`costs2` | 64.48 44.19 34.31 16.00 | **3.51** | 65.29 46.62 34.67 16.46 | **2.49** |
| **V5, `repair`+`costs2`** | 69.04 47.81 36.73 17.31 | **0.79** | 69.65 50.06 37.33 17.79 | **1.13** |

The two costly clauses *add* (−5.54 together at Easy) and the Easy rung had
0.98 of room. **The dead cards were not two empty cards** — the eight Targets
were calibrated with those slots free, so they were part of the sum. The
replacements therefore had to be a pair, one giving and one taking. V5
matches V3 on both seed pairs, finale 78.0–81.9% throughout.

Leave-one-out inside V5: `repair` +3.29/+2.37/+1.73/+0.89 (fires 0.402),
`costs2` −4.46/−3.42/−2.58/−0.94 (fires 0.130). Sum −1.17 against a net of
−0.98 — they cancel *cleanly*, interaction 0.19, where the eight-clause set
disagreed with its own sum by ten points. Two clauses pressing different
budgets do not fight over one.

**And the shape improved at the same difficulty.** The payload mean falls
1.96 → 1.51 and finales lost to the payload fall 12.4 → 7.5, while allowance
consumed rises 1.00 → 1.13 of 2. The finale was a race against the payload
almost alone; it is now two loss conditions.

***Split Decision* was cut: a choice with one right answer.** "Advance the
payload one step, or exhaust two dice" — the only candidate asking *which*
budget pays. Sweeping `FINALE_EITHER_KEEP` (the pool depth at which the
player pays with the payload instead) gives 68.35 / 68.35 / 66.31 / 56.62 at
Easy for 0 / 8 / 16 / 99. Monotone: always paying with the payload is 11.73
points worse than always paying with dice. A tax wearing a dilemma's clothes.
(0 and 8 are identical — the pool is never that shallow at reveal, so the
dial cannot act below 16.)

**The `costs2` caveat**, stated in the draft: `_finale_commit` is never told
the clause, so the policy cannot press harder on a card where failure is
dearer, and a real player would. −4.46 is the *most* it can cost. This is the
mirror of the `cap1` caveat — there the policy's error inflated a
restriction's value, here its blindness inflates a penalty's.

Workings in `simulation/aosprereq.txt`.

## Teaching the commit policy to see Point of No Return - 2026-12-19

The mission-deck write-up closed with a caveat: `_finale_commit` is never
told which clause was revealed, so the modelled player funds *Point of No
Return* - where a failure costs **two** of the two-card allowance - exactly
as it funds any other Target 9. Its measured -4.46 at Easy was an upper
bound, not a price.

`FINALE_COMMIT_BRACE` adds expected successes to the commitment when the
revealed clause is in `FINALE_DEAR_CLAUSES`, which holds `costs2` alone. It
defaults to **0.0** and stays there.

Swept on the printed deck, it is **monotone to saturation**: 69.04 at Easy
unbraced, 72.06 at brace 3.0, where the policy commits all three Assemblies
every time the card appears and cannot commit more. The policy was not
merely different from a human's; it was wrong, and the card was being
over-charged for it.

A monotone dial is a bug report about the harness, not a finding about the
card, so it took two controls.

**Control 1 - is the global appetite mis-set?** `FINALE_COMMIT_MARGIN` swept
on the same arm has a genuine interior optimum - 67.10 / 69.04 / 70.00 /
70.71 / 64.71 at Easy for 0.0 / 0.5 / 1.0 / 1.5 / 2.0 - so the trade is
real. But the configured value is 0.5 and the best is 1.5: **the modelled
player wants about one more expected success than it asks for**, worth
+1.67 at Easy across the whole deck. That is left alone, because raising it
reprices every AoS figure here. It also settles the control the other way
round from the obvious reading: bracing *one* card in eight buys +1.40,
nearly as much as raising the margin on all *eight* buys (+1.67), so the
under-commitment is concentrated on this card rather than spread.

**Control 2 - the Target or the clause?** The dearest card is also the
highest Target. Pointing the brace at a card whose failure costs one
separates them, brace 2.0 throughout, against the 69.04 base:

| braced card | Target | Easy | change |
|---|---|---|---|
| Sealed Corridor (`nopurple`) | 6 | 66.25 | **-2.79** |
| Service Tunnel (`repair`) | 7 | 68.98 | -0.06 |
| Open Ground (`nothreat`) | 8 | 69.25 | +0.21 |
| Point of No Return (`costs2`) | 9 | 71.27 | **+2.23** |

Over-committing is *bad* everywhere else in the deck. Only the card whose
failure costs two rewards it, and it rewards it ten times what the Target-8
card does.

**What the card costs**, against the clean leave-one-out arm, on two seed
pairs: blind -4.46 / -3.42 / -2.58 / -0.94 and -4.35 / -3.02 / -2.63 /
-1.33; bracing -2.23 / -1.54 / -1.56 / -0.31 and -2.12 / -1.35 / -1.11 /
-0.97. The card costs a bracing player about half what it costs a blind one,
and the +2.23 gain at Easy reproduced to two decimals on independent
streams. **The price is an interval, and the width of the interval is the
card.** For scale, making all nine Assemblies read differently hands an
experienced player +1.76; this one card is worth +2.23.

**The default is 0.0** because every earlier figure was measured blind,
because the brace is a skill rather than a fact about the game, and because
turning it on would put the deck at |off| 0.912 and 1.902 on the two pairs
against 0.792 and 1.132 - in band, at the top of it, for a reason unrelated
to difficulty.

**What this does not vindicate.** The optimum is at the corner: commit
everything, every time, and the curve never turns back. The card creates a
single exception to a decision, not a graded one, and a player learns the
exception once. That is permitted of a penalty where it was not permitted of
*Split Decision*, whose whole text was supposed to *be* the choice - but it
is the honest limit. **This card is a tuition fee, not a dilemma.** It earns
its slot on the 2.23 points it charges for not reading it.

## The commit margin raised from 0.5 to 1.0 - 2026-12-19

Pinned in all three harnesses that describe the reworked finale cell -
`aosdeck.configure`, `aosmix.configure` and `aosbench`'s bench config - which
have to move together or they measure different games. `aos.py`'s own default
was already 1.0 and is untouched.

**It was not mis-set. It was stale.** The section above records where 0.5
came from: a sweep on 2026-12-17 in which *"Target 6 peaks at +0.5 by about
three points"*. Since that day every Target went up by one and the payload
track was added. The dial was fitted to a Target-6 deck and never re-swept.

That same section contains the sentence the new curve answers: *"Whenever the
finale is in the 75-85% band, the margin curve is monotone — funding the
mission harder is always better… The winning policy is to let them
through."* It is not monotone now. **The payload track did the job it was
built for** - it turned the margin into a real trade, and the cliff is the
fix working rather than a flaw.

**Why 1.0 and not the argmax at 1.5.** Three reasons, none of them the
ladder. Only the first step replicates: 0.5 to 1.0 is +0.96 and +0.73 on two
seed pairs, where past it one pair gives +0.71 and the other +0.14, so
yesterday's "+1.67" was half seed pair. 1.5 is a ledge - a quarter-step past
it costs -1.96 and a half-step -6.00, against -0.71 for sitting half a point
low, and under asymmetric loss you sit below the argmax. And the cliff is the
**payload track**, not the policy: across 1.5 / 1.75 / 2.0 the commitment
moves smoothly (1.800 / 1.818 / 1.860 Assemblies a mission) while finales
lost to the payload jump 9.8 / 12.1 / 17.7. A threshold in a loss condition
moves when the track length, the threat rate or a Target does.

**Placement holds or improves**: |off| 0.792 to **0.502** on one pair and
1.132 to **1.123** on the other, with every rung's finale inside 75-85. The
deck was in band at 0.5 too, so nothing is being rescued - this is a change
to the player, not to the difficulty.

**The deck's shape is stable.** The two new cards barely moved (*Service
Tunnel* +3.29 to +3.65, *Point of No Return* -4.46 to -4.17), the
pre-replacement deck re-run at the new margin still lands within half a point
of the new one, and the payload's share of losses still falls by about two
fifths.

**The brace is not a substitute for the margin**, which was the obvious
worry - two mechanics fixing one deficiency do not stack. Measured rather
than assumed: at margin 1.0 the brace gains +2.44 and +1.89 on the two pairs
against +2.23 and +2.23 at margin 0.5. Unchanged. The card's under-funding is
a separate deficiency from the global one.

**Sealed Corridor changed sign, and it is the margin.** It cost the player
2.21 at margin 0.5 and now helps by 0.88. Measured directly on one deck:
-1.73 at 0.5, +0.88 at 1.0. A clause denying the policy its strongest die is
costly to a player who under-funds and valuable to one who over-funds - the
`cap1` mechanism on a second card, and the clearest demonstration yet that a
restriction's price is a statement about the policy.

### And the finding nobody asked for

`targets7` - the same eight Targets with **no clauses at all** - was the arm
the whole deck study was built against. Re-run at margin 1.0 it gives
58.12 / 39.10 / 29.90 / 14.19 against 71.52 / 48.19 / 37.19 / 17.48 at margin
0.5. **It collapsed by 13.40 points at Easy while the designed deck gained
0.96.** So what the clause set is worth went from -1.50 / +0.41 / +0.23 /
-0.17 to **+11.88 / +9.19 / +6.98 / +3.37**, while the leave-one-out sum
barely moved (+8.53 to +9.52).

With no clauses nothing protects the player from its own appetite: `targets7`
at margin 1.0 fails only 0.46 missions a finale and loses 30.9 per cent of
finales to the payload, threats standing on 69.2 per cent of turns. `cap1`
and `nothreat` are the brakes.

**So the old headline - "the clauses are close to free, they cancel" - was an
artifact of the policy's appetite and not a fact about the cards.** A figure
of the form "what the printed text buys" is a difference between two arms,
and here the arm with no text was the one more sensitive to the dial. The
cards' own values were right; the sentence built on top of them was not.

**Addendum - the three nested decks, re-measured.** The old "the spread is
the whole deck" box compared a flat Target-**6** control against a spread
that had since been raised by one, which charges the spread for the raise. A
`uniform7` arm was added - flat Target 7, the printed deck's own base - and at
margin 1.0 the three nested arms at Easy run **32.21 / 58.12 / 70.00**, with
the payload track at 3.17 / 2.40 / 1.57 of 4 and lost-to-payload at 61.8 /
30.9 / 8.1 per cent. The spread is worth about 26 points and the text about
12 on top of it; both are large. Each layer of the deck buys the player back
a step of payload, which is the mechanism in one line. Flat 6 is 53.31 - 21
points above flat 7 - which is why the control had to be re-cut at all.

**Addendum 2 - the benchmark has a fourth copy of the cell, and its deck is
obsolete.** `aosbench.py` was run at both margins to test "the modelled player
is weaker than a good one" directly. It printed **the same figures to every
digit** at 0.5 and at 1.0, which by this repository's own rule means the dial
did not act - and it did not: `aosbench` transcribes the turn loop, so its
heuristic reads a module constant `MARGIN`, not `aos.FINALE_COMMIT_MARGIN`.
Both runs reporting 1461 finales was the visible tell.

Wired properly, the heuristic's own win rate on that deck across 1461
finales runs **94.05 / 94.66 / 90.55 / 84.12** at margin 0.0 / 0.5 / 1.0 /
1.5. **It peaks at 0.5**, so `MARGIN` stays there while the other three
owners go to 1.0 - because this harness does not test the printed deck. Its
Targets are `WIDE = (4,4,5,6,6,7,8,8)`, mean **6.0**, against the printed
deck's mean **8.0**.

**That is a confirmation of the raise, not a contradiction.** A transcribed
turn loop sharing no code with `aos.py`'s finale independently reproduces
"0.5 is right for a mean-6 deck" - exactly the provenance that made 0.5 stale
once the deck's mean became 8. Across the two arms the relationship is about
half a point of margin per point of mean Target.

**What is still open, and it is not small:** the +3.29 gap is quoted
throughout this repository as evidence that the shipped player is weaker than
a good one. It is a true statement about the heuristic on `WIDE` at `WIDE`'s
own best margin, and **not** a statement about the printed deck - which is the
question it keeps getting cited for. Aligning `WIDE` to the printed Targets
and re-deriving the gap is the work that would answer it.

## The rollout benchmark aligned to the printed deck - 2026-12-20

`aosbench.py` measured an obsolete deck: `WIDE = (4,4,5,6,6,7,8,8)`, eight
bare Targets of mean 6.0, from before every Target went up by one and with
**no card text at all**. The second part matters more: the clause set is
worth about twelve points at Easy and what it mostly buys is protection from
over-funding, so a benchmark on bare Targets measured the heuristic where its
worst habit runs unchecked. It now plays the printed deck with all eight
clauses transcribed; `WIDE` is kept as a named legacy arm.

**Three defects turned up in the transcription, none of them a judgement
call.** `RAISE_CAP` was 1 against the model's 2, halving every Overheat rise
here for as long as the file has existed. The policy was asked at the wrong
point in the turn - the model advances threats, resolves activations and lets
a threat arrive *before* calling the commitment, so it sizes against a pool
activations have eaten, where this file asked first and bit afterwards. And
the test's own note told people the one comparison that validates the file
was invalid; it is not, because `entry_states` keeps a game only when the
finale was reached.

With all three fixed the transcription validates: on 1461 finales at
Standard, **aos.py 81.66 against the bench's 82.07** - two loops sharing no
finale code.

**New guards, written as predicates a name cannot satisfy.**
`test_constants` compares all nine transcribed constants against the dials
they copy (nothing had ever compared `RAISE_CAP` with anything).
`test_clauses` asserts each clause *acts* - fourteen predicates, so a clause
that is dealt and then ignored fails. And `deck_pairs` refuses an arm
containing a clause this loop does not implement, which is how `WIDE` went
stale.

**An independent confirmation of the margin raise.** The heuristic's own
finale win on the printed deck, 1461 finales at Standard, by both loops:

| margin | 0.5 | 1.0 | 1.5 | 2.0 |
|---|---|---|---|---|
| bench | 81.52 | **82.07** | 81.52 | 72.76 |
| aos.py | 80.97 | 81.66 | **82.41** | 75.77 |

Both say 0.5 is below the optimum and 2.0 falls off a cliff; they disagree
only about where inside 1.0-1.5 the peak sits, which is the flat region the
raise was chosen inside.

### The gap, re-derived

| arm | heuristic | strict gap | room | share |
|---|---|---|---|---|
| `WIDE`, Standard, margin 0.5 | 94.11 | +3.35 | 5.89 | 56.9 |
| printed, Easy, margin 1.0 | 83.80 | +4.82 | 16.20 | 29.8 |
| printed, Standard, margin 1.0 | 82.07 | +4.72 | 17.93 | 26.3 |
| printed, Nobulous, margin 1.0 | 76.59 | +7.26 | 23.41 | 31.0 |

**On the deck that ships, one step of policy improvement is worth 4.7 to 7.3
points of finale win**, against the +3.29 that has been quoted - the cited
figure understated the shortfall by about a third. Read the strict row only;
the other two are inflated by an argmax over noisy estimates.

Two caveats. Absolute gaps across arms of different difficulty are not
comparable as "how much worse the player is" - `WIDE` leaves only 5.89 points
to win and the printed deck 17.93, and as a *share* of the room the rollout
does better on `WIDE`. And **the gap does not rise with difficulty**, though
it looks as if it does: Nobulous has 44 per cent more room and shows 51 per
cent more gap, so the shares are flat at 31.0 against 29.8. That kills a
tempting inference about the ladder being steeper in the model than in life.

**And the remaining gap is not the margin.** Raising it bought about +0.55 of
finale win; the gap to the one-step bound is +4.72. The bulk sits where a
single scalar cannot reach - asymmetric Assembly selection and **deliberate
abandonment**. The rollout funds nothing on 0.24 missions a finale and ends
with 1.41 failures of its permitted 2, against the heuristic's 0.00 and 1.06:
it spends the allowance on purpose and wins 4.72 more for it. That is the
measured price of the option the dial does not have.

## Teaching the model to abandon a mission - 2026-12-21

The write-off machinery (`FINALE_TRIAGE_MODE`, `_triage`) already existed and
had never been turned on, so the rules have always permitted two failed
missions while the model had never spent one on purpose. Those are different
games. The first thing out was not a tuning problem.

**The Target bar abandons the worst card in the deck, by construction.** Both
existing modes bar on `need`, and the dearest card carries the highest
Target: Point of No Return is Target 9 *and* spends two of the allowance.
Over 300 games, `"state"` at bar 8.0 spent **53 of its 58 write-offs on it** -
91 per cent. The bar was meant to read "expensive to *attempt*" and on this
deck it reads "expensive to *lose*", because the deck correlates the two and
nothing in `_triage` ever looked at the clause.

So no setting of the Target bar helps - every one either does nothing
(bar 10+, firing 0.01 a finale) or loses, **up to thirty points at Easy**.

A third mode, **`"card"`**, refuses the dear card and otherwise follows
`"state"`. No longer spending its budget on Target 9, it fires on plainer
missions, so its useful bar is lower:

| bar | Easy | Std | Hard | Nob | write-offs a finale |
|---|---|---|---|---|---|
| off | 70.08 | 47.62 | 37.35 | 17.71 | 0.000 |
| 5.0 | 69.19 | 47.90 | 37.73 | 17.69 | 1.141 |
| 6.0 | 70.31 | 48.46 | 37.98 | 17.71 | 0.824 |
| **7.0** | **71.02** | **49.29** | **38.58** | 17.62 | 0.460 |
| 8.0 | 70.15 | 47.96 | 37.62 | 17.71 | 0.035 |

An **interior optimum at bar 7**, not a monotone climb, so this is a finding
and not a bug report. (Bars 6.0/6.5 and 7.0/7.5 pair up because `need` is an
integer - the same threshold, so those identical cells are arithmetic rather
than a dead dial.)

**And it replicates:** card@7 against its own base gives +0.94 / +1.67 /
+1.23 / −0.09 on seeds (61, 907) and +1.77 / +0.78 / +1.16 / +0.62 on
(211, 3301) - seven of eight cells positive, mean about **+1.0 point** of
whole-game win, with the firing rate reproducing to three digits.

**What the benchmark says, and why it is not the evidence.** With card@7 the
strict rollout gap narrows from +4.82 / +4.72 / +7.26 to +4.13 / +4.65 /
+6.53. The cross-loop check splits - `aos.py` gains +1.30 of finale win where
the transcription loses 0.48, against a baseline agreement of +0.41 - but
**that is noise, not a defect**: 1461 finales at p ≈ 0.82 carry about ±1.0
point each, so a 1.78-point split between two independent streams is ~1.3
sigma, and the earlier 0.41 agreement was the same luck pointing the other
way. A policy change is sized on the whole-game sweep (19,200 games a rung,
replicated); the benchmark is for the *bound*. Its own disclaimer now says
so, and no longer claims the dial can never fund nothing.

**Left off by default.** The ability is in, guarded and measured, but every
published AoS figure was measured through a player that could not abandon,
and turning this on lifts all four rungs by about a point: |off| goes 0.639
to 0.918 on one seed pair and 0.797 to 1.755 on the other - inside the 2.1
band but spending it, and with every rung now *above* its peg target instead
of scattered round it. That is a ladder re-place, not a dial flip.

## The write-off turned on, and the ladder did not need re-placing - 2026-12-21

`FINALE_TRIAGE_MODE = "card"`, bar 7.0, is now the default in `aos.py`,
`aosdeck.configure`, `aosmix.configure` and `aosbench`. The re-place it was
expected to force was measured and is not needed.

**First, a stale deck in the mix harness.** `aosmix.configure` pinned
`MISSION_DECK_V2` - the Target-6 deck from before every Target went up by
one, before the payload track, and missing three of the printed clauses. Its
docstring says "against the DESIGNED mission deck" and was right when it was
written. Every mix this harness has ranked since V2 was superseded was ranked
against a deck nobody plays. Now V5.

**The ladder, placed both ways**, 400 games a Technician a seed:

| seeds (61, 907) | Easy | Std | Hard | Nob | \|off\| | shape |
|---|---|---|---|---|---|---|
| write-off off | 70.00 | 48.29 | 36.88 | 17.56 | 0.50 | 2.49 |
| write-off on | 71.44 | 48.92 | 37.65 | 17.81 | 0.70 | 2.34 |

| seeds (211, 3301) | Easy | Std | Hard | Nob | \|off\| | shape |
|---|---|---|---|---|---|---|
| write-off off | 70.38 | 50.31 | 37.54 | 18.02 | 1.12 | 4.73 |
| write-off on | 71.42 | 51.19 | 38.23 | 17.83 | 1.42 | 5.62 |

Turning it on is worth +1.44 / +0.63 / +0.77 / +0.25 and +1.04 / +0.88 /
+0.69 / −0.19, and costs 0.20 and 0.30 of |off|. Mean |off| goes 0.81 to 1.06
against a bar of 2.1, and every rung's finale win stays inside 75-85 (79.15
to 83.96 across all eight cells). **The band absorbs it.** The mixes are
unchanged: (8,4,2,0), (0,6,7,1), (1,4,6,3), (0,3,4,7).

**And every re-place tried was worse.** Against the incumbent's 0.70 / 1.42:
the slate taken from the sweep's own ranking placed at 2.12 / 1.45; Hard →
(0,4,6,4) at 1.43 / 2.07; Hard → (2,3,5,4) at 1.36 / 1.28. Only the last beat
the incumbent at all, on one seed pair of two, so none was adopted, and the
shape error prefers the incumbent everywhere by a wide margin.

**The sweep cannot place, and this is how badly.** Its cells are 40 games a
Technician on one seed, and against 400-game placements they carry three to
four points: (0,4,6,4) swept 35.00 and places at 31.7, while (1,4,6,3) swept
36.67 and places at 37.9 - **the sweep ranked the incumbent as the easier of
the two and it is the harder by six points.**

**A sweep cell can also invent a shape problem.** The sweep put Nobulous's
finale win at 94.34 per cent, which reads as a rung whose difficulty sits
entirely in construction - a real fault if true, since each phase should sit
near the square root of the rung. Placed properly it is 80.28 and 79.19; the
sweep figure rested on about 53 finales. A shape finding needs a placement as
much as a level finding does.

**A second reference check**, because the inert check does not cover this
code at all: `aos.run` uses `FINALE_MODE "stages"`, so no mission-finale
change can move it, and the write-off was invisible to it in both directions.
The mission cell now has its own fixed value - 600 games, seed 40000+,
Standard mix, architect, printed deck: **275/600 with the write-off off,
279/600 with card@7**, the shipped default.

## Can a player be asked for a clean finale? — 2026-12-22

Prerequisite 4 said the Covert Sensor Array's retention condition names a
structure the rework removes, that the nearest replacement — *complete the
finale with no failed mission* — "has never been measured", and that it is
"probably harder than the clean *stage* it replaces". It is measured now.
`simulation/aosclean.py` is the reproducer and `aosclean.txt` the output:
96,000 games, 400 a technician a rung, six technicians, four rungs, on two
seeds.

**It is not probably harder. It is between two and a half and six and a half
times harder, and the reason is not a number.**

| condition, at Standard | seed 61 | seed 211 |
|---|---|---|
| the OLD one: one stage clean, per stage | **80.72** | **79.84** |
| the NEW one: clean finale, shipped policy | **11.95** | **13.54** |
| the NEW one: clean finale, no write-off | **28.85** | **29.90** |
| a softened new one: at most one failed mission | 68.27 | 70.24 |

### The rewording changes the quantifier, which is why no dial recovers it

The old condition asks for **one** unit clean out of three stages. The new
one asks for **every** unit clean out of about 7.1 missions. Both sentences
say "clean", so the rewrite reads like a translation of the same idea into
the new vocabulary, and it is a different *kind* of condition. The factor
between them is the unit count, so no Target, allowance or mix move brings
it back — those change the per-unit rate, and the per-unit rate is already
high.

| rung | missions | fails | per-mission | 0.87 ** n | measured |
|---|---|---|---|---|---|
| Easy | 7.10 | 0.95 | 86.60 | 35.99 | **29.67** |
| Standard | 7.08 | 0.89 | 87.39 | 38.52 | **28.85** |
| Hard | 7.12 | 0.95 | 86.61 | 35.94 | **28.38** |
| Nobulous | 7.13 | 0.90 | 87.45 | 38.41 | **25.71** |

**And it is harder than the naive product.** Independent missions at 87%
would give 36–39%; the measured rate is 8 points under, because an eroded
pool makes every later mission worse. Mission failures are positively
correlated, so "all of them" costs more than multiplying suggests.

### The real decision the card creates is whether to pursue it at all

The shipped policy **spends the failure allowance on purpose** — the
write-off is worth about +1.0 point of whole-game win — and every write-off
is a failed mission. So a player holding the Array has to give that up:

| policy | retention | whole-game win, Standard |
|---|---|---|
| write-off on (shipped) | 11.95 / 13.54 | 48.96 / 50.62 |
| write-off off | 28.85 / 29.90 | 48.25 / 50.75 |

**Seventeen points of retention for about 0.7 of a point of win rate**, and
that is a real choice. But note what kind: it is a choice about whether to
*chase* the condition, not about how to *meet* it. Once chasing it, playing
more carefully buys almost nothing — the commit margin at 1.5 is worth about
**+2 points** of retention on both seeds, and at 2.0 it gives that back and
costs 4 points of win rate as well. So the condition is a decision followed
by a dice roll, not a decision the player keeps making.

### It barely scales with the rung

Retention runs 29.7 / 28.9 / 28.4 / 25.7 across a ladder whose win rate runs
70 to 18 — a 4-point spread against a 52-point one. The old condition did not
scale either (82.7 / 80.7 / 80.2 / 79.8), so this is not a regression. It is
worth deciding on purpose rather than inheriting.

### What this does not settle, and the harness check

**The two arms are not a controlled A/B.** The rework is a different game
with a different deck size, so this compares *what the condition asks of a
player today* against *what it would ask after the rework*. That is the right
question for a retention condition and it is not one clause isolated.

**The `stages` arm doubles as the harness check**, because it runs the
shipped game whose ladder is published: 68.0 / 50.7 / 39.9 / 25.8 and
66.8 / 48.5 / 39.0 / 24.4 against `peg.LADDERS["AoS"]`'s 66.3 / 49.8 / 38.2 /
24.3 — within about a point at every rung, which is what says the harness is
measuring the game and not something near it.

### The choice is narrower than four candidates, and one of them is not a condition

Asked for the two-failure form as well, the grid settles the shape of the
decision: **`two%` equals `finwin%` in all forty rows, exactly.** A finale is
lost on the *third* failed mission, so every finale you complete already has
at most two — "at most two failed missions" is *complete the finale* with
nothing added, and that is an identity, not a measurement that happened to
land. So the whole space is **nought, one, or no condition at all.**

| the whole design space, Standard | seed 61 | seed 211 |
|---|---|---|
| no failed mission, shipped policy | 11.95 | 13.54 |
| no failed mission, no write-off | 28.85 | 29.90 |
| **at most one, shipped policy** | **53.43** | **56.30** |
| **at most one, no write-off** | **68.27** | **70.24** |
| at most two — i.e. no condition | 80.70 | 81.82 |
| *(what it replaces: one stage clean)* | *80.72* | *79.84* |

### ADOPTED 2026-12-22: at most one failed mission

**"Build it into your trio and complete the finale with at most one failed
mission."** Jon's call off these figures. It settles prerequisite 4.

It was the only remaining option that is a condition, and it is the one that
lands nearest the 80 it replaces. Two candidates were considered and dropped
with it: *restore the quantifier* — name a single mission rather than the
finale — which keeps the old condition's shape but has nothing to name,
because the rework does not tie missions to Assemblies; and *key it to the
rework's own structures*, the threat line or the payload track, which is
unmeasured and would stop the condition reading as a version of the old one
at all. Both remain available if the printed deck moves.

**Softening halves the write-off tension rather than removing it.** Every
write-off is a failed mission. Under the strict form any write-off at all
disqualifies, so the player gives up 17 points of retention by playing for
the win; under the adopted form they have one to spend and the policy spends
0.42–0.49 of it on average, so about half of finales qualify while still
using it, and the gap is 14 points. The card stays a decision, and a softer
one.

**It names no Assembly effect**, which the old wording did — those nine
effects are drafts and one has already moved. *Erase the Audit Trail* itself
survives the rework as an Assembly back, so only the condition's noun was
lost, not the card it named.

**Nothing a player can read has changed.** The wording lives in
`rules/aos_mission_draft.html`; `rules/aos.html` and `rules/nrj.html` still
print "run its stage clean", because the stages game is what is printed and
the rework is still blocked on four prerequisites.

## The ninth mission, and the bug under it — 2026-12-22

The draft's open list says: *"The ninth mission. Eight cards, and a trio can
ask nine."* `simulation/aosninth.py` is the reproducer, `aosninth.txt` the
output: 216,000 games, three arms, two seeds.

### The code has always answered it, silently and generously

`base = tgts.pop() if tgts else FINALE_MISSION_TARGET` falls back to the
**bare base Target with no clause** — on the printed deck a tied-easiest card
carrying no text at all. **Every rework figure published before today was
measured through that rule**, and nobody chose it. `FINALE_NINTH` now names
the three answers: `target` (the fallback as it stands), `reshuffle` (the
discard comes back), `cap` (the deck is the demand).

### It arises in 1.9% of finales, not the 4.8% the deck's shape suggests

| missions asked, Standard | 6 | 7 | 8 | 9 |
|---|---|---|---|---|
| share of finales | 20.1 | 51.6 | 26.2 | **2.1** |

The player picks *away* from three-element backs — on seven of the nine the
slot count forecasts the back length, the effect `HANDOFF.md` records under
the flat-fronts work. A uniform trio would hit nine at 4.8%.

### All three answers are worth about a tenth of a point

| whole-game win | target 61 | cap 61 | target 211 | cap 211 |
|---|---|---|---|---|
| Easy | 71.49 | 71.61 | 70.59 | 70.72 |
| Standard | 49.09 | 49.27 | 49.56 | 49.60 |
| Hard | 37.83 | 37.92 | 38.08 | 38.23 |
| Nobulous | 18.41 | 18.47 | 18.79 | 18.88 |

`reshuffle` against `target` is +0.01 to +0.06 — indistinguishable. Given a
ninth mission actually arises, the win rate reads 68.73 / 69.51 under
`target` and 69.81 / 71.70 under `reshuffle`, on about 370 ninths an arm a
seed: a standard error near 2.4 points, so **the two are the same within
noise, and the sign is not even the expected one.** A real card has the
higher mean Target (7.0 against 6) but carries text, and half the clauses are
brakes.

### So the choice is free on difficulty, and the structural argument decides it

**Each rule changes the rate at which its own case arises, and the model
cannot see that** — the modelled player's trio choice does not re-optimise
against `FINALE_NINTH`, so 1.9% is the rate under *today's* policy, not under
the rule.

- **`cap`** — a nine-element trio faces *eight* missions, the same as an
  eight-element one, while holding 7–8 dice a back instead of 6. It
  **rewards** the long backs: more capacity, no more work. A real player
  would take them more often, amplifying the very case being handled. It also
  reads backwards at the table — you chose more work and got less.
- **`target`** — mildly the same way round, since the ninth is the easiest
  card in the deck. And in a deck whose whole point is that the text matters,
  a mission with no text reads like a card someone forgot to print.
- **`reshuffle`** — **neutral.** The ninth is drawn from the same
  distribution as the first eight, so which backs you take does not change
  what a mission is worth. It needs nothing printed.

### ADOPTED 2026-12-22: reshuffle

**"If the Mission deck runs out, shuffle the discards and keep dealing."**
Jon's call, off the structural argument and not off the numbers — the numbers
said the choice was free. `FINALE_NINTH` defaults to `"reshuffle"` in `aos.py`
and is pinned in `aosdeck`, `aosmix` and `aosbench`; `"target"` restores every
figure published before this date.

**Neither reference cell in `AGENTS.md` can see it** — both read 279 and 275
under either mode, because 600 games hold about 360 finales and so about seven
ninth missions. A reference cell blind to a dial is not a check on it, which
is the same hole the inert check has for the whole mission finale. The guard
that does hold is `aosbench.test_constants`, now 16/16: adding `NINTH` to it
also caught **`BASE`**, a bare literal `6` at the bench's own pop site that
nothing had ever compared against `aos.FINALE_MISSION_TARGET` — the same shape
of hole `RAISE_CAP` sat in for that file's whole life.

### The bug under it: `three_element_hard()` was not idempotent

Pricing the arms in one process gave 272 / 279 / 279, and **the same arm run
first and third gave 272 and 279.** The mode was irrelevant.

`three_element_hard()` built each card's back by raising the ringed element,
reading the ring off `PROGRAM_REQS` — and only *then* rewrote `PROGRAM_REQS`
into three slots. Two cards print their dot in the **fourth** slot, which
three slots do not have, so on the first call `next((j for j, c in
enumerate(dots[:3]) if c), 0)` found no dot and the `, 0)` default silently
ringed element 0:

| | first call | thereafter |
|---|---|---|
| Unstable back 6 | `[5, 3, 2]` | `[4, 3, 3]` |
| Volatile back 4 | `[5, 5, 2]` | `[4, 5, 3]` |

So it contradicted its own docstring for exactly those two cards, and calling
it twice accidentally repaired them. **The fix is the order
`three_element_spec()` already uses two functions down**, whose comment names
the hazard in as many words: *"Cap the dots FIRST ... or a card can ring a
slot it no longer requires."* The answer was written beside it the whole time.

**What moved, and what did not:**

- **Not the shipped game.** `three_element_hard()` is called only by
  `aosdeck.configure`, `aosmix.configure`, `aosbench` and `aosninth` — all
  rework harnesses. The published AoS ladder is untouched and the inert check
  is byte-identical.
- **Not the reference checks.** Both read exactly what they read before — 279
  with the write-off, 275 without — because they call `configure()` once *per
  game* and had always been in the converged state.
- **Yes every harness that configures once:** `aosdeck`, `aosmix`,
  `aosbench`, `aosclean`. On the reference cell, 272 → 279.

**The reference check disagreeing with the harness it checks is the only
reason this was found.** A check written in a different idiom from the code
it guards is not redundancy — here it was the whole signal. Nothing else
compares the two, every local invariant held, and `check_app_sync.py` and
`coverage.py` passed throughout.

## Three elements or four, and is the reprint avoidable? — 2026-12-22

The draft's open list: *"Three-element Unstable and Volatile are not
printed."* `simulation/aoselem.py` is the reproducer, `aoselem.txt` the
output: 76,800 games, four arms, two seeds.

**There was a cheaper candidate and nobody had measured it.**
`three_element_hard()`'s docstring says the cut was Jon's call *"against the
alternative of loosening the install bar on the Overheated face"*, and
`INSTALL_BARS`' own comment calls `("clean", "nocat")` **the rewrite**, keeping
`("clean", "clean")` only *"so the cost of that cliff can be measured rather
than asserted"*. The harnesses run `("clean", "clean")`. The two are
**substitutes** for one deficiency — a clean bar multiplying over elements —
and the looser bar costs nothing to print.

| arm | Easy | Standard | Hard | Nobulous | mean \|off\| | shape |
|---|---|---|---|---|---|---|
| **3-clean** (incumbent) | 70.25 | 49.46 | 37.58 | 18.67 | **1.11** | 2.55 |
| | 69.12 | 50.79 | 37.50 | 19.42 | **1.90** | 6.38 |
| **4-nocat** (no reprint) | 62.21 | 22.96 | 17.71 | 4.62 | 16.38 | 28.42 |
| | 64.17 | 21.92 | 17.42 | 5.75 | 15.94 | 33.58 |
| **4-clean** (as printed) | 57.29 | 7.96 | 5.71 | 0.25 | 25.45 | 49.12 |
| | 58.46 | 8.04 | 5.88 | 0.46 | 25.04 | 50.33 |
| **3-nocat** (both) | 70.33 | 51.46 | 40.62 | 23.92 | 3.67 | 6.88 |
| | 69.17 | 52.17 | 40.08 | 26.21 | 4.57 | 10.71 |
| *house peg* | *71.0* | *48.1* | *36.2* | *17.7* | *bar 2.1* | |

### The cards as printed cannot run this finale at all

`4-clean` puts Standard at **8** against a peg of 48 and Nobulous at a
**quarter of one per cent** — and only 0.46% of Nobulous games *reach* the
finale, so every mission card, threat and payload rule of the past week would
never be seen. That is the control, and it is why something had to change.

### The looser bar is the largest single dial in the game, and still not enough

Dropping the Overheated face from `clean` to `nocat` is worth about **fifteen
points** at Standard (7.96 → 22.96). It needs forty. It leaves the row 24–25
points low, and the **shape** error at 28–34 against the incumbent's 2.5–6.4 —
so four elements is wrong in spacing as well as level, and composition cannot
recover a shape error.

### And the two do not stack — they substitute

`3-nocat` **overshoots**: +3.36 to +4.07 at Standard and +6.22 to +8.51 at
Nobulous, for a worse \|off\| than the cut alone. Pick one. The cut is the one
that lands.

**So the open item is not "which fix" — it is whether to pay for the reprint,
and nothing cheaper exists.**

### What the reprint actually is: 21 cards, and not divisible

Counted rather than assumed: Unstable 8 and Volatile 8 go from four elements
to three, and **five of the eight Specialized** do too (printed
3/4/3/4/3/4/4/4), with its dots truncated into three slots. **The draft's open
item named only two of the three classes.** It is not divisible either —
calling `three_element_hard` without `three_element_spec` makes Specialized
the hardest class in the set, which is the inversion the cut exists to fix.

**The Assembly backs are untouched by either cut**, so the mission count is
still 6–9 and none of the finale work of the past week depends on this. I had
said it changed the mission count; it does not.

### And the sync check does not say so, whatever the draft claimed

The draft said *"this page and the cards are describing different games, and
the sync check says so."* **It does not.** `check_app_sync.py` walks
`simulation/aos.py` as an **AST**, so it compares the generator against
`aos.py`'s *import-time* tables — which still print four elements and
therefore agree, at 0 failures. The three-element game exists only as a
runtime mutation applied by `three_element_hard()` and
`three_element_spec()`, and **a source walk cannot see a runtime mutation.**
Nothing in the repository compares the configured rework against the cards.
The draft now says so instead.

**Harness check:** the `3-clean` arm reproduces the incumbent placement at
\|off\| 1.11 and 1.90, against the 1.10 recorded when the cut was adopted — so
the four-element arms were measured by a harness that gets the known cell
right.

### APPROVED 2026-12-22: pay for the reprint

Jon's call on the measurement above. The cut is the only arm that lands and
no rules-only alternative exists, so the set pays for it. `simulation/aosreprint.py`
turns the decision into a list (`aosreprint.txt`); `aosreprint.py check`
asserts the generator still prints the manifest's "before" column, which is
the guard that was missing while the cut lived only as a runtime mutation.

**Twenty-one cards, and that is the floor.** Unstable 8 and Volatile 8 all
print four elements. Specialized prints 3/4/3/4/3/4/4/4, so five change and
**the other three already print a permutation of (2,3,3)** — give each the
permutation it already carries and it needs no reprint. Routine is not in the
cut.

**The permutation assignment is free, and that is worth a card.** Every card
in a class carries the same multiset — the point of the cut is that no card in
a class is harder than another — so the model cannot tell one assignment from
another. `three_element_hard()` assigns permutation `i % 6` by index and so
reprints **twenty-two**, reordering *Traverse Difficult Terrain* from [3,2,3]
to [2,3,3] for nothing. **Choose the assignment for flavour** when the cards
are redrawn, matching what is already printed wherever it is free to.

**What the reprint does not touch**, checked rather than assumed: the Assembly
backs (so the mission count is still 6–9); `rules/aos.html`, which states no
element count anywhere; the TTS mod, whose five "four element" references are
all the four element **mats**, the table row where the dice go, one per element
*type*, not a Program's element count; and the card form itself — **six of the
eight Routine cards already print three elements**, so nothing new has to be
drawn.

### But it breaks the shipped game, and that sets the order

`simulation/aosship.py`, 72,000 games an arm:

| rung | four (printed) | three (the cut) | published |
|---|---|---|---|
| Easy | 66.98 | 74.39 | 66.3 |
| Standard | 49.29 | **67.26** | 49.8 |
| Hard | 37.69 | **56.64** | 38.2 |
| Nobulous | 23.93 | **42.18** | 24.3 |
| mean \|off\| | 3.23 | 16.87 | |

The control arm reproduces the published ladder within **0.7 of a point at
every rung**, so the other arm is measured by a harness that gets the known
cell right. **The cut makes the shipped game eighteen points easier** at
Standard, Hard and Nobulous alike, leaving Nobulous at 42% — easier than
Standard is today.

**The four-element cards are not an oversight the rework corrects. They are
the calibration of the game currently in the box.** So the reprint and the
rework are **one change, not two**: the cut must not be written into
`generator/aos.py` while `rules/aos.html` still describes stages. Nothing in
`generator/`, `tts/` or `rules/aos.html` was touched for this decision.

## ADOPTED 2026-12-22: the permutation rule — and "free" was wrong twice

> **THE COLOUR DOT KEEPS ITS PRINTED SLOT AND CARRIES THE CLASS'S LOWEST
> TARGET. THE OTHER TWO TARGETS FILL THE REMAINING SLOTS ASCENDING.**

`simulation/aosreprint.txt` is that rule applied, card for card, verified
against the arm that measured it.

**I said the assignment was free for flavour. It is not, on either axis.**

**Which Target carries the dot is worth about nine points of Standard win
rate** (`aosdot.py`, 9,600 games an arm a seed). The Overheated back is the
front with +1 on the **ringed** element, and the ring is the colour dot — so
the Target under the dot decides what the back asks.

| dot on | Standard | mean \|off\| | shape | back multisets |
|---|---|---|---|---|
| index (as committed this morning) | 49.5 / 50.8 | 1.11 / 1.90 | 2.6 / 6.4 | 2–3 a class, **ragged** |
| **low** | 50.2 / 49.0 | **1.46 / 1.18** | **2.1 / 1.7** | one a class, max 5 |
| mid | 53.5 / 54.6 | 3.86 / 4.45 | 6.6 / 8.8 | one a class, max 5 |
| high | 45.8 / 44.7 | 1.96 / 1.67 | 4.3 / 5.4 | one a class, **max 6** |

**And the order of the other two is worth about one point** (`aosorder.py`),
first caught as **2675 wins against 2744 out of 6000 on identical seeds** —
which a pure relabelling cannot produce.

| order | mean \|off\| | shape |
|---|---|---|
| **ascending** | **1.46 / 1.18** | 2.1 / 1.7 |
| descending | 2.22 / 1.61 | 1.4 / 3.4 |
| printed-matching | 2.36 / 1.64 | 3.1 / 4.0 |

Ascending is the only arm under the 2.1 bar on **both** seeds.

### Why the relabelling argument looked safe and was not

The mats are labelled "Element 1" to "Element 4" and carry no colour or
character, so swapping two Targets between slots looks like renaming them. But
**elements resolve in order** and the model's per-element decisions key on
which are still unresolved — the Architect moves dice *"between unresolved
elements"*, the Engineer picks *"up to 2 elements"*, and under a clean install
bar a failure ends the run early. **I did not isolate which channel
dominates.** The effect is measured; the mechanism is not.

### Why low rather than high

They are a point apart and both near the bar, so the sweep **ranks and cannot
place** — the tie is broken on something that is not a number. Dotting the high
Target puts a **6** on the Volatile Overheated face, and **nothing in AoS
prints a Target above 3 today**, front or back; the cut already introduces 4s
and 5s on the fronts. A 6 needs six successes from at most seven dice out of a
pool of seventeen. Low also takes the best shape of any arm and is the only arm
under the bar on both seeds, so the printability argument is not buying
anything the numbers were not already pointing at.

### And it costs three cards more than the floor: 24, not 21

The three Specialized Programs that already print three elements — *Traverse
Difficult Terrain*, *Track a Moving Subject*, *Clear an Obstacle* — do not
carry their dot on their lowest Target, so pinning the dot moves their numbers
too. **All three classes in the cut now reprint entire.** That is the price of
one back multiset per class, and it is worth paying: it is what makes "no card
in a class is harder than another" true on **both** faces, which is the
property the whole cut exists to deliver and which the index assignment
silently broke.

## The Overheated branch, re-measured under today's cell — 2026-12-22

`simulation/aosover.py`, 9,600 games an arm a seed, with the mission finale,
the reshuffle rule and the adopted permutation assignment in place.

### There are three branches, not two, and the record's table is mislabelled

Its **"damaged"** row is `OVERHEAT_RETRY=False` — and that branch does not
install anything. It falls through to `prog["status"] = "aside"`, which
**loses** the card. The only install site in `aos.py` sits behind the
`INSTALL_BARS` gate, so under `("clean","clean")` a Program that failed one
element on the Overheated face cannot install at all. The row measures *"the
card is lost"*.

**The register's recommendation is a third branch, and it is expressible after
all**: `INSTALL_BARS = ("clean","nocat")` is exactly *"a one-failure Overheated
run installs"*. It was never measured as the Overheated question because it had
been filed as an install-bar question.

| arm | Standard | mean \|off\| | shape | Overheat cards a game |
|---|---|---|---|---|
| **retry** | 50.21 / 48.96 | 1.46 / 1.18 | **2.08 / 1.67** | 0.90 / 0.92 |
| lost | 47.38 / 46.75 | 1.25 / 1.70 | 1.29 / 2.83 | **0.00** |
| damaged | 52.75 / 51.54 | 5.09 / 4.56 | 5.76 / 7.80 | **0.00** |

### The shape argument for leaving retry has evaporated

This section rests its case on damaged's shape error of **1.70 against retry's
3.20** — "nearly twice as good" — and reasons that a level error is recoverable
by composition while a shape error is not. **Under today's cell retry reads 2.08
and 1.67.** The gap is gone, closed by the permutation rule adopted this morning
rather than by changing branch. So **the re-cut of the four mixes this section
says the evidence favours is not needed**, and the tension with `HANDOFF.md`'s
*"still do not clear a check by tuning"* dissolves — there is nothing left to
tune for.

**And the register's actual recommendation is the worst arm**: \|off\| 4.56–5.09,
shape 5.76–7.80, overshooting +7.93 and +8.72 at Nobulous. `aos.py` refutes the
register on *fuel*; this refutes it on *difficulty*, which is the stronger
ground. **Both non-retry branches generate zero Overheat cards**, not just the
mislabelled one — so under either, the finale deck's Overheat component and the
two Assembly effects keyed to the pile have no fuel. Retry is the only branch
that keeps the mechanic.

## The per-technician spread is real — and no longer a defect

`simulation/aostech.py`, 12,000 games a technician across three seeds.

**At 400 games a technician the spread cannot be told from noise** — one
technician near 50% has a standard error of 2.5 points there, and the expected
*range* of six such samples is about seven points with no real difference at
all. `aosover.py`'s 5.5-to-11.5 ranges are that, and they disagreed with this
section's ordering (on one seed the *optimizer* was weakest at 45.00 with the
architect at 50.00). **That disagreement was the noise, not a finding.**

| technician | pooled |
|---|---|
| debugger | **56.34** |
| operator | 51.76 |
| compiler | 50.11 |
| engineer | 49.23 |
| optimizer | 48.36 |
| architect | **47.58** |

Observed range **8.77** points; standard error 0.46 a technician; the range six
technicians would show from sampling alone is about **1.32**. The spread exceeds
that more than sixfold and the ordering holds on all three seeds.

**So this section's ordering is confirmed and its severity is not.** It reports
the architect at 40.1% and 44.5% at Standard, "seven points under the 47% band".
**Under today's cell the architect reads 47.58 and no technician is under the
floor.** The defect has gone, and nothing was done about it directly — the
mission finale, the reshuffle rule and the permutation assignment moved it.

**But the spread now consumes the band.** The band is 47–57, ten points wide,
and the spread is 8.77 of them: 47.58 to 56.34 fits inside it almost exactly.
**Choosing the debugger over the architect is worth very nearly a whole
difficulty rung.** That breaks no check here and no check could catch it, because
every rung's *mean* is in band and the mean is what the ladder reads. It is
recorded as a design fact, not a defect: whether a ten-point technician choice is
wanted is not a number's call.

**And the architect has 0.58 of a point of headroom**, being weakest at every
rung. Anything costing it half a point puts a technician under the floor while
the ladder goes on reading in band. `aostech.py` is cheap — run it after any
change that touches allocation.

### ACCEPTED 2026-12-22: the technician spread stands

Jon's call. A technician choice worth very nearly a whole difficulty rung is a
property of the game, not a defect, and nothing is to be done about it.

**It is accepted at the measured figures and not in general** — 8.77 points of
spread with the weakest technician at 47.58 — because nothing else in the tree
can see this axis. Every rung's *mean* is in band, the mean is what the ladder
reads, and a later change that widened the spread or dropped a technician under
the floor would pass every check here. So the accepted state is now a guard:

```bash
cd simulation && python aostech.py check      # about a minute
```

It runs 2,000 games a technician on one seed and fails if the spread widens
past 11.97 or the weakest technician falls under 45.90 — the accepted figures
plus the sampling width of a cheap run, which is 3.2 points of range and 1.1 of
level. **Those tolerances are not precision**; a failure means something moved
by more than a cheap run can explain away, and the full reading
(`python aostech.py 4000 61 211 977`) should be taken before acting on one.

**The guard was checked against a regression rather than only against the
present**: run on the `lost` branch it reports the architect at 44.35, flags
three technicians under the floor and exits 1. Only the floor arm fires there —
the range arm is the looser of the two by design, because a cheap run's noise
is wide, so the floor is the sharper instrument.
