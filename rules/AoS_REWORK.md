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
8. **Scoring is binary**: complete a mission and take its points, or get
   nothing from it.
9. **Mission points are the difficulty dial**, taking the place the rounds
   column would have had.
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

---

## Open

### Needs a decision before anything can be measured

- **The Overheated side's one-failure outcome.** Two candidates:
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
- **A mission's base Target**, since +1 and +2 only mean something against
  it. With binary scoring a mission at +2 you cannot complete costs its
  whole value, so the player needs either a reason to keep funding it or an
  explicit way to write it off — the triage decision construction already
  has and the current finale does not.
- **Mission points per mission, and the total per difficulty rung.** With
  6–9 missions against a fixed total, a short-mission trio means fewer and
  larger opportunities plus less Overheat exposure, and a long one the
  reverse. That trade should be deliberate rather than fallen into.
- **The security deck's identity and size.** The cheapest candidate is the
  Programs you did not install: already in hand, already carrying values
  and colours, and thematically the systems that did not make the cut.
  A new deck is the alternative and costs art, a `CARD_MANIFEST` entry, a
  TTS deck, and — the Wake-Up card lesson — a `pack.py` `GAMES` entry in
  the same change that renders it.

### Design work not started

- **What each Assembly's successes DO.** One line per back, nine cards.
  The names already carry it: `Rapid Approach` pushes progress,
  `Unobserved Entry` suppresses threats, `Sustain Peak Output` recovers
  dice, `Place a Fragile Load` protects the payload. This is what makes
  "which three Assemblies" a loadout decision taken three rounds early,
  and it is the direct answer to "what does this thing DO".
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
- **The turn loop itself**: threat arrives, standing threats advance,
  allocate, roll, spend successes on progress or on threats, recover.
- **The payload ratchet** — reserving a die each turn past half progress,
  so the back half is harder than the front.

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
