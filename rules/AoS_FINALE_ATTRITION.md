# The attrition finale

> **SUPERSEDED THE SAME DAY, BY
> [`AoS_FINALE_ATTRITION_V2.md`](AoS_FINALE_ATTRITION_V2.md).** Where the
> two disagree, v2 is newer. Read this document for the reasoning - it
> argues each piece at length and v2 does not repeat the argument - and
> read v2 for what the design actually is. Four things below it reverses:
>
> - **The dice loss condition is gone**, which is the premise section
>   immediately following. Running out of dice no longer loses the game:
>   an empty pool simply passes the turn, and Health is the second loss
>   condition instead, at 1 HP per failed mission. v2 argues it from the
>   other 20 Strong games - the core rulebook, Solar Sentinels, Too Many
>   Bones and Tanglewoods Red all state one general loss, Health below 1,
>   and none of them makes an empty pool one. Depletion still bites; it
>   bites through failed missions rather than through a pool check.
> - **Mission count is set by the rung**, 3 to 6, not by the number of
>   advanced Assembly elements. That was the tie this document kept and
>   called the thing with the wrong feel.
> - **Assemblies go single-sided**, with the finale effect printed on the
>   face so it can be chosen during construction, and three of eight ask
>   for a third Program.
> - **It replaces the advanced Assembly backs and the six Overheat
>   cards.** Unlike the draft kit, which was built to touch nothing, v2
>   cannot share the shipped game's cards.

**STATUS: A DESIGN, NOT A BUILD.** Nothing here is printed, rendered,
modelled or measured. No card, rule, deck or mix in this repository
implements it, and `simulation/aos.py` cannot represent it as written -
see **What the model cannot do yet**. It is Jon's design from a
conversation on 2026-12-26, written down so it survives, with the
reasoning attached to each piece. Every number in it is either arithmetic
from the rules as stated, or unset. **There is not one measured figure in
this document.**

It is a successor to the mission draft finale in
[`AoS_FINALE_DRAFT_KIT.md`](AoS_FINALE_DRAFT_KIT.md), not a patch to it.
It changes the win condition, the role of dice, the role of threats and
what construction hands forward. The kit stays exactly as it is until
somebody decides otherwise.

---

## The premise: the dice run out

**This is 20 Strong's own premise, and the finale had stopped honouring
it.** In the shipped and drafted finales dice come back when an element
resolves: 42% of finales never lose a single die, and the low-water mark
averages 16.01 of 17. The pool is reachable and never reached, so it is
not a resource - it is a capacity constraint on *where* dice go, never on
how many you hold.

Here, dice deplete. **REC happens at the end of each turn** and returns a
fixed number. REC is meant to be *roughly sufficient to hold threat
steady* and no more, so:

- Treading water is free.
- **Every bit of actual progress is net depletion.**
- The pool is a budget for the whole finale rather than a per-turn
  allowance.

Running out of dice is a loss condition.

---

## Winning and losing

**Binary. Did you complete every mission before either clock killed you?**

- **Complete all missions** → win.
- **Payload failure** runs out → loss.
- **Dice** run out → loss.

**There is no per-mission failure allowance.** A failed mission attempt
costs what you spent on it and the turn it took; it is a tempo loss, not
a strike. The current kit's "at most two failed missions" is gone.

> **Why.** With two clocks already running, a third loss condition is
> redundant, and the allowance produced a measured artifact: the optimal
> policy sometimes abandons missions *on purpose* to free dice for the
> line. Failure as pure tempo loss removes the incentive to throw a
> mission, without any rule forbidding it.

**And the two clocks oppose each other, which is the engine.** Mediating
threat costs dice; not mediating costs payload. No line of play buys you
out of both at once.

---

## Threat: a ratcheting timer

**Five threat cards, always placed. They are never eliminated, only
delayed.**

- The **difficulty rung sets how many start on the Approaching side**,
  left to right: **Easy 4, Standard 3, Hard 2, Nobulous 1.** The rest
  start Imminent.
- **At the end of each turn the rightmost Approaching card flips to
  Imminent.**
- **When every card is Imminent:** the payload advances once, and the row
  **resets to the rung's spread**.
- **Each reset restores one fewer Approaching card than the last,
  floored at 1.**

**An Imminent card does nothing on its own.** The row is purely a timer
face; the only thing that ever happens is the row completing. Threats do
not exhaust dice, do not bite individually and are not worth "clearing"
in any sense - there is nothing to clear.

**Mediation is dice only.** Spending dice flips Imminent cards back to
Approaching, and **more than one may be flipped in a turn** if you spend
enough. Assemblies and Programs cannot touch threat at all.

> **Why the row is a timer and not a subgame.** A row of threats with its
> own clearing economy was modelled in `simulation/aosrow.py` and the
> result was that its size moved the rate at which the line emptied it
> from 85% to 40% and moved the whole-game win rate **not at all** - the
> player simply reallocated. A row that is a clock face has no economy to
> reallocate into.

> **Why the difficulty is a starting position.** You can see how hard the
> game is, on the table, at setup. A Nobulous player lays out the row and
> sees four cards already Imminent and one turn of slack. That is dread
> you can point at, and it is the opposite of a Target someone chose.

> **Why it ratchets down rather than growing.** A cycle lasts as many
> turns as there are Approaching cards, so *adding* a card each cycle
> would make each cycle longer and the game would slacken as it ran. The
> ratchet takes slack away instead, which guarantees the game ends whether
> or not you are playing well.

> **Why the floor.** See the arithmetic below: without a floor the rung
> sets both the starting slack *and* how many cycles you survive, so the
> gap between rungs gets squared and Nobulous collapses before it starts.

### The arithmetic that is settled

A cycle lasts as many turns as there are Approaching cards. At the kit's
payload of **3 cards**, the fourth advance loses, so you get four cycles.
**With no mediation at all**, and with the ratchet floored at 1:

| rung | cycle lengths | baseline runway |
|---|---|---|
| Easy | 4, 3, 2, 1 | **10 turns** |
| Standard | 3, 2, 1, 1 | **7 turns** |
| Hard | 2, 1, 1, 1 | **5 turns** |
| Nobulous | 1, 1, 1, 1 | **4 turns** |

Unfloored it reads 10 / 6 / 3 / **1**, where a zero-length cycle is a
reset in which every card is already Imminent, so the payload advances
immediately and chains. That is a cliff, not a ladder.

**This is arithmetic from the rules above and nothing more.** It says
what a player gets before spending a single die on threat, which is what
they feel when they are behind. What they actually play with is
mediation, and nothing here predicts that.

**Note what the floor costs.** It compresses the hard end: Hard and
Nobulous sit at 5 turns against 4, nearly the same game, while Easy is
out at 10. **The starting spread has stopped separating the top rungs**,
so the flip price has to do that work instead - probably by being
unaffordable at Nobulous in a way it is not at Hard. The flip price is
the most load-bearing unset number in this design.

---

## Missions: the win condition

**The number of missions is tied to the number of advanced Assembly
elements**, as the kit already does when it cuts the Mission deck to the
element count. **The Target does not scale with elements.**

To attempt a mission:

1. **Choose an Assembly**, and with it that Assembly's effect.
2. **Pay with one Program attached to that Assembly.** A **Regulated**
   Program contributes the full advanced-element value; an **Overheated**
   one contributes **that value minus 1**.
3. **Make up the difference with dice.**

> **Why the element count sets the size and not the difficulty.** A
> Target that scales with your own elements is *compensatory*: build a
> bigger machine, face a bigger number, and the game quietly cancels your
> construction. It reads as being punished for building well. Tying the
> *count* to elements is different in kind, because more elements also
> means more slots, more Programs attached and more fuel - **the finale
> gets bigger, not harder.**

**So two separate axes, from two separate sources:**

| axis | set by | comes from |
|---|---|---|
| how **big** the finale is | advanced element count | what you built |
| how **hard** it is | ratio of Regulated to Overheated Programs | how cleanly you built it |

---

## Programs: two uses, and what overheating really costs

**A Program has two uses, and the card already shows which you are on.**

- Used on its **Regulated** face → **flip it to Overheated** (worth 1
  less from now on).
- Used on its **Overheated** face → **removed from the game**.

**This needs no new component.** The card already has two faces and the
game already flips them; the state is always visible and there is nothing
to track. It is a clean fit with the rule that the set prints cards, the
20 dice and the dial chip and nothing else.

**And it is the construction-to-finale link, in the right currency.** A
Program you overheated during construction arrives in the finale with
**one use instead of two**. Overheating costs you half a Program,
permanently, in the phase where Programs are what you spend.

> **This should probably replace the Overheat card mechanism**, which
> only ever nudged the next mission's Target by +1 to a cap of +2. That
> was one integer wide and it was the *only* thing the finale knew about
> how construction went. Six Overheat cards are printed in the kit
> (`AoSD_Missions`), so retiring them is a real change and not a
> deletion of nothing. **Not decided.**

**The decay is also what stops Programs being coupons.** Spending a
Regulated face now means it is worth 1 less later, so you are choosing
*when* to spend and not only what - the same shape as the dice decision.
If value were simply additive and non-decaying, optimal play would
collapse to "spend the least that clears", which is arithmetic rather
than a decision.

**Still open: one reason the Programs are not interchangeable.** If every
Program is just a number and numbers add, the decay is the only texture.
Colour is the cheapest candidate, since it is already printed and already
means something in construction. **Nothing is decided here, and one
source of non-interchangeability is almost certainly enough - two makes a
mission a chore.**

---

## Assembly effects: three one-shots

**The effect belongs to the Assembly, not the Program**, and fires when a
mission is successfully completed using that Assembly.

**Each Assembly effect may be used once in the whole finale.**

> **Why the Assembly and not the Program.** There are three Assemblies and
> thirty-two Programs. Three effects can be learned and re-chosen every
> mission; thirty-two is a reference card nobody reads. And the effect is
> then a payoff for what you *built*.

> **Why one-shot.** Pricing. A repeatable +1 REC is nearly impossible to
> balance - it compounds out of control, or it has to be made so small it
> is not worth reading, with little in between. **One-time use is what
> lets the effects be big enough to be memorable.** It also lets Programs
> be ongoing fuel and effects be three one-shots, two resources with
> different shapes instead of one tangled pair.

**The Assembly choice survives anyway**, because you are still picking
whose Programs to spend. So one action carries two decisions: whose fuel
do I burn, and do I cash its effect while I am here.

### Effects are strong, permanent and deliberately differently-timed

Sketches, not a list:

- **+1 REC permanently** - wants to be taken **early**, because it is a
  raise on the income the whole economy runs on and it compounds.
- **Re-add a card to the Payload Failure pile** - **cannot be used until
  the payload has failed at least once**, so it is gated behind being
  hurt.

**GIVE THE THREE DIFFERENT NATURAL CLOCKS ON PURPOSE.** If all three want
the same moment they are all spent on turn two and the back half of the
finale has no Assembly decision left in it, only arithmetic. One that
wants to be early, one that wants to be late, one situational, is what
keeps a decision alive the whole way through. **This is a constraint on
writing them, not something to hope for.**

> **An effect gated behind a loss can be printed stronger**, because it
> only ever fires in games that already went wrong, and a player who is
> winning cannot exploit it. The cost is that in a clean run it is a dead
> slot - so the Assembly carrying it is a different *kind* of build
> decision from the other two, a hedge rather than a tool, and the card
> should read that way or it will feel like a cheat when it sits unused.

**And the payload effect is not a simple hold.** Payload slack converts
into dice: one more card means one more reset you can afford, which means
a turn you can skip mediating, which is a rebate across every remaining
turn. Taken as early as the gate allows it pays a dividend; held, it is
insurance against one specific death. **Which wins depends on how close
the dice are to the edge**, and that is the decision.

### Mission effects are the small half

One-time and tactical: **recover 3 dice**, **flip a threat card**, **do
not flip a threat this turn**. They keep a mission worth doing even when
the Assembly effect lands badly, and the time-buying ones are the right
antidote to the one real risk in the threat design - that mediation is
*invisible progress*, a card turning over so that a bad thing happens
later, which reads as maintenance rather than achievement. The same
effect framed as a prize reads completely differently.

---

## What the model cannot do yet

`simulation/aos.py` cannot measure any of this as written. In rough order
of difficulty:

1. **Dice do not deplete.** They return when an element resolves. The
   whole premise is absent, and `FINALE_THREAT_BITE` / `RECOVERY` are a
   different mechanism entirely (and a measured no-op: recovery 2 and
   recovery 0 give the *same* 565 wins of 1200 on identical seeds).
2. **There is no REC.** No per-turn income exists.
3. **Threats are cleared, not delayed.** Both the queue and
   `FINALE_THREAT_MODE = "row"` have a clearing economy; this design has
   none.
4. **There is no ratchet** and no rung-dependent starting row.
5. **Programs do not carry into the finale at all.** `aos.py` is explicit
   that nothing a Regulated face prints carries forward.
6. **Assemblies have no effects.**
7. **The win condition is a failure allowance**, not completion of every
   mission.

**This is a new finale model, not a set of dials on the existing one.**
Anyone starting it should expect to write `simulation/aosatt.py` beside
`aos.py` rather than adding guards to `_finale_*`.

---

## The numbers that are not set

Nothing below has a value, and **no number in this design has been
measured against anything**:

- **REC.** Everything depends on whether a mission costs two turns of
  income or six.
- **The flip price** - dice per Imminent card flipped back. The most
  load-bearing number here, because the starting spread no longer
  separates Hard from Nobulous and this has to.
- **Starting dice**, and whether 20 Strong's 17 is still right when dice
  deplete.
- **Mission Targets**, and the mapping from advanced element count to
  mission count.
- **Advanced element values**, which are what a Regulated Program
  contributes.
- **Payload size.** Three cards is inherited from the kit and nothing
  argues for it here.
- **How many Assembly effects** - three is one per Assembly, and the
  right number depends on how long the finale runs, which nothing knows.

## What to measure first, when somebody does

1. **Is the dice budget the binding constraint?** If games end on the
   payload almost always, the premise has not landed and REC is too
   generous.
2. **Does the flip price separate Hard from Nobulous?** The floored
   ratchet leaves them 5 turns against 4. If the win rates come out
   within a point or two, the ladder has lost its top end.
3. **Is there an Assembly decision in the back half?** Count the turns in
   which more than one Assembly was a live option, not the average.
4. **Does the Regulated-to-Overheated ratio actually move the game?**
   This is the whole construction-to-finale link. If it is worth less
   than a point or two, it is decoration and the link is still missing.
