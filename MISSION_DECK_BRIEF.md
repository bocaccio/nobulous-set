# Design brief: the mission deck

**What I want from you:** ideas for eight mission cards. The hard part is not
the theme — it is that the finale they go into currently has no real
decision in it, and I have measured two attempts to give it one that both
*removed* tension instead of adding it. I want card concepts that survive
being read by a player who will optimise against them.

This brief is self-contained. Read §4 and §6 before proposing anything —
they are the two sections that will stop you re-inventing what has already
been ruled out.

---

## 1. Context

*Automaton of Shale* is one of four games in a fan-made expansion set for a
published dice-and-cards dungeon-crawler. (The base game's dice, components
and characters belong to its publisher and are not reproduced here — this
expansion ships only its own cards and rules.) One player, one session, a
campaign ladder of four difficulty rungs.

The game has two phases:

1. **Construction.** You run Programs — cards with 3 or 4 *elements*, each a
   little dice puzzle — and install six of them into a machine. A failed
   element flips a Program to its harder *Overheated* side; a second failure
   kills the card and costs Health. Construction runs about 12–14 Programs
   from a 14-card deck and ends when the deck runs out.
2. **The finale.** Your three installed *Assemblies* run a series of
   **missions**. This is the part under design.

Everything below is simulation output, ~10⁵ games an arm, not playtest. Win
rates are for the whole game, construction included, so a 5-point move in a
finale rule shows up as a 5-point move here.

## 2. The finale, exactly

You enter with three Assemblies and a pool of 17 dice. Each Assembly has
2–3 **slots**, each slot with a capacity (2 or 3 dice) and sometimes a
required colour. Dice are *allocated*, not spent — capacity binds, not
supply. Rolling a die yields 0 or 1 successes, about 0.775 expected.

The finale deals a deck of **mission cards** plus a few **Overheat cards**
(see §3). Each turn:

1. Standing **threats** advance one step. A threat that reaches step 2
   **activates**.
2. One new threat arrives.
3. You **allocate** dice: some Assemblies fund the mission, the rest hold
   the line. The same dice serve either purpose, so funding the mission is
   paid for out of the defence.
4. Roll. The mission Assemblies' successes pay the mission's **Target**
   (currently 6 for every card), and **any surplus beyond the Target is
   discarded** — it does not reach the defence. Separately, the holding
   Assemblies' own successes clear threats at 3 each; damage persists on a
   threat between turns, so diverted defensive output is never wasted.
5. Exhausted dice recover, 2 a turn.

**Two loss conditions.** Fail more than **2** missions and you lose. Let
**4** threats activate and you lose (they advance a *payload track*). You
win by completing the remaining missions.

Typical finale: **7.1 missions, 1.17 failed, 6.9 turns.** About 5% of
finales are lost to the payload track and 14% to failed missions.

## 3. The deck's hard constraints

- **Eight cards.** The three Assemblies ask 6, 7 or 8 missions depending on
  their slots, averaging 7.11, so eight is the smallest deck that never runs
  short.
- **Overheat cards shuffle in**, 0.35–1.73 a game. An Overheat card is not a
  mission: it is drawn, raises the *next* mission's Target by 1, and is
  discarded. They come from Construction, so a player who struggled there
  brings more of them.
- **No new components beyond this deck.** No new tokens, tracks, or dice. A
  card may reference anything in §4.
- **The mean Target must stay near 6**, or the whole four-rung ladder moves
  and has to be re-tuned. Cards may vary *around* 6; see §6 for how much
  that costs.
- **One card is revealed at a time**, at the start of its mission, before
  dice are allocated — unless a card says otherwise.
- **There is no mission-to-defence channel.** Surplus mission successes are
  lost. One Assembly effect carries surplus to the *next turn*, and one moves
  defensive output *into* a short mission; neither sends mission output to
  the line.

## 4. What a card can act on — and how much each is worth

This is the most useful thing in the brief. Every resource in the finale
falls into one of three classes, and the class predicts whether a card
touching it can be priced at all.

| resource | class | a card touching it |
|---|---|---|
| successes | **continuous, dense** | priceable at any size; one success a turn is worth ~8 points of win rate |
| colour coverage | **continuous, sparse** | 7% of required-colour slots go uncoverable; a card that waives *one* is worth ~1.7 points, and waiving *two* is worth the same as waiving one |
| failed missions (allowance 2) | **binary** | worth the whole loss condition, ~6 points, **whatever size the card claims** |
| the payload track (4 steps) | **binary** | ~2.4 points for one step; the first step catches nearly everything |
| threats (1 arrives a turn) | **binary, via the track** | ~2.3 points, and *every* card that acts on "the threat that matters" measures identically, because at one arrival a turn there is only ever one |
| the Overheat pile | **inert** | removing the **entire** pile is worth −0.02 points. Nothing. |
| the dice pool | **inert** | never drops below 16 of 17 dice; there is nothing to recover |

Three rules fall out of that table, and they have each cost me a day:

- **A ONCE-A-GAME card on a binary loss counter is worth the counter,
  however narrow its trigger.** "A mission failed by exactly 1 succeeds" and
  "one failed mission is struck from the record" both measure +6, even though
  the first fires in 52.7% of finales and the second in 14.8%. Grain does not
  matter — *for a once-a-game effect*. **A repeatable effect on the same
  counter prices by its rate**, which is continuous: forgiving a failure
  every 2 / 3 / 5 threats cleared measures +9.3 / +7.8 / +4.3. Corrected
  2026-12-18; the original rule was stated too broadly.
  **AND CORRECTED AGAIN 2026-12-19: this holds for an effect the player
  HOLDS, not for one that is DEALT.** The Assembly effects are spent on
  the turn that suits, so their trigger is a choice. A mission card's
  moment is chosen by the shuffle, so a clause needing an event to
  coincide with its own reveal fires at *the product of two rates* —
  measured at 0.001 and 0.044 firings a finale for the two directions
  of one such clause. **Do not propose a conditional mission card.**
- **A bigger number only helps where the resource is dense.** Two colour
  waivers are worth exactly one, because two uncoverable slots almost never
  occur together.
- **"Removal" has no timing; only "delay" does.** Spending a once-a-game
  effect early vs. holding it for the critical turn is worth +0.00 for
  anything that *removes* a counter step, and +1.5 for anything that
  *postpones* one. A counter that only goes up is reduced by one whenever
  you reduce it.

## 5. The jobs already taken

Each of the three Assemblies carries a printed effect. Nine exist; these are
the ones that measured as real, so **do not propose a mission card that
duplicates them**:

- move successes between Assemblies after the roll (≈1 success)
- bank surplus successes between turns (≈0.9 success)
- extend a threat's fuse by a turn — the set's one genuine timing decision
- absorb one threat activation; prevent one threat arriving (these two
  measure identically and are kept as deliberate duplicates)
- waive one uncoverable colour requirement
- undo one step of the payload track

## 6. What has been tried, and why it failed

**Attempt 1 — vary the Target.** Eight cards reading 4/4/5/6/6/7/8/8, mean
held at exactly 6. Result: **the game got 8–10 points easier**, monotonically
with the spread, and it saturates past a range of 4.

*Why:* the Target is revealed before dice are allocated and the player can
commit any number of Assemblies, so a low Target is cleared by one Assembly
while two hold the line, and a high Target gets everything. **Variance is
pure upside to a player who can size the response to it.** Holding the mean
does not hold the difficulty.

Worse, it made the decision *flatter*. Sweeping the player's
commit-aggression policy, both the flat and the varied deck peak at the same
setting — **the optimum does not move** — and the only thing that changes is
the penalty for getting it wrong, which falls from 13.2 points to 2.6. **A
revealed number does not create a decision; it issues an instruction.**

**Attempt 2 — more threats.** Raising the threat arrival rate to give the
defence something to do. It works as pacing and costs the finale its
difficulty band, and at any rate where the finale survives, every card that
acts on threats collapses onto the same single operation.

**The pattern to avoid:** three separate fixes have now reduced tension
rather than adding it. Anything that hands the player *more information* or
*more capacity* gets optimised into a flat, safe line.

## 7. The test an idea has to pass

Not "is it interesting" but: **does a player who reads this card and
responds to it beat a player following a fixed rule?**

Operationally, I model the player as a single aggression dial — how much
expected output they commit to a mission before holding the rest back. A
mission card creates a decision if a policy that *changes that dial when
this card is face up* beats the best possible fixed dial. The Target spread
failed exactly this test: the best fixed dial was unchanged by it.

So the ideas I am most interested in are ones where:

- the right commitment on this card is **different from the right
  commitment generally**, and
- the player cannot simply read the answer off the card.

Three directions I am already testing, to save you repeating them: a Target
revealed *after* commitment; a mission where spare successes cannot be spent
on threats at all; a mission where threats advance an extra step.

## 8. What I'd like back

Eight card concepts, or fewer with variations. For each, one line of what it
does mechanically, and one line on **which resource in §4 it touches and why
it isn't neutralised by a player optimising against it**. Theme is welcome
but secondary — the machine is a salvaged industrial automaton doing
infiltration work, and the missions are the jobs it was rebuilt to do.

Feel free to tell me the premise is wrong: if you think an eight-card deck
of differentiated missions cannot carry a decision and the real fix is
elsewhere in the turn loop, say so and say where.
