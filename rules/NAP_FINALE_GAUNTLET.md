# The NAP gauntlet finale

**STATUS: DESIGN ONLY. NOTHING IMPLEMENTS ANY OF IT.** No card, rule, deck,
mix or model. `simulation/nap.py` carries the shipped Final Exam and cannot
represent this one: it has no knowledge requirement, no per-exam card
economy, no capture and no wave count. A model is `simulation/napg.py`,
beside `nap.py`, and it does not exist.

It comes out of a conversation on 2026-12-27. Jon's framing:

> The finales for BAT and AoS are mechanically different than the first
> parts of each game. NAP, on the other hand, has a finale that mostly
> mirrors the rest of the game. For BAT and AoS, you start out doing one
> thing (with the lab rats or a technician), but for the finale you end up
> with a prototyrant and a prototype automaton. For NAP, the same
> apprentice sits for the final exam.

> It could be an advanced apprentice who is basically running the apprentice
> through an academic gauntlet. They have their completed assignments as the
> knowledge base to stand against this. Almost like an actual tower defense
> (opposite to AoS).

Each item is marked:

- **[DECIDED]** - Jon stated or accepted it.
- **[PROPOSED]** - drafted to fill a gap. Not yet reviewed by Jon.

**NO FIGURE HERE IS MEASURED.** Every number is arithmetic from these rules
or from the shipped game's own tables. NAP's published ladder -
64.7 / 50.2 / 41.2 / 21.3 - was measured through the exam this replaces, so
it says nothing about this one.

---

## What it replaces

The shipped Final Exam, `nap.py:final_exam`, is three cards drawn one per
subject from a pool of twelve (three per subject, base Targets 5-8). Each
card's Target is reduced **one for one by your Credits in its subject**
(`target = max(1, base - self.credits[subject])`). You commit dice, honour
the card's printed restriction, and **lose 1 Health per success short**.
There is no pass or fail: an exam has no completion, which is why *Neural
Response Screening* was reworded on 2026-11-08 - Assignment language said
nothing a player could act on. REC fires between exams
(`self.recover(self.rec)` inside the loop), as does the card's dot colour.

The twelve exam cards and the four subjects are unchanged by anything below.

## The shape

Two gates per exam card, in order:

1. **A knowledge requirement**, paid with completed Assignments and/or dice.
2. **The exam's Target**, rolled with dice as now.

- [DECIDED] Cards and dice answer different questions. Knowledge unlocks the
  exam; dice decide whether you pass it. In the shipped game Credits only
  shrink the dice problem, so the finale has one currency under two names.
- [PROPOSED] **The two gates PARTITION the printed Target; they do not add
  to it.** An exam printing 7 becomes something like "requirement 3, then
  roll 4". The alternative - a knowledge requirement *plus* the full printed
  Target - costs roughly triple the dice this game owns once the gauntlet is
  six waves long; see **The dice budget** below.
- The partition does not make the currencies fungible. The split is fixed on
  the card, so you cannot choose to pay more knowledge and roll less. Dice
  substitute **into** the knowledge half at 2:1 and knowledge never
  substitutes into the dice half, so the asymmetry that makes the gate a
  gate survives.

## Knowledge

- [DECIDED] A completed Assignment is spent as **general knowledge worth 1**,
  or as **specific knowledge worth 2** against an exam in its own subject.
- [DECIDED] General knowledge exists so that an exam in a subject you hold
  no Credit in can still be paid. It is not primarily a strategic
  alternative; it is the floor.

**It is the common path, not an edge case.** The pool draws three of four
subjects and a Standard player leaves with four Credits across four
subjects, so at least one exam of the three is commonly unmatched. The
general rate should be calibrated as the ordinary case.

**1 is continuous with the shipped calibration.** A Credit today reduces an
exam Target by exactly 1, so general knowledge at 1 values a completed
Assignment at what it is already worth. Specific at 2 is double that, and
is where depth is paid.

**The card value is NOT the printed Target.** The first form of this was
"the card value", meaning the Request Target, 3-7. The card budget refuses
it: a NAP player finishes **3 to 7 Assignments in an entire game** - that is
the Credit goal - so the whole knowledge pool is a handful of cards against
several exams. A 7-value card against a requirement of 2 is absurd
overpayment, and a requirement of 7 payable in general knowledge exceeds a
Standard player's whole collection. Flat 1 / 2 is about the only ratio the
budget supports.

**It gives six cards a job they do not have.** `nap.py:2200` is
`if card.kind == "task" and card.subject`, and six of the 26 Assignments
have no subject - Lab Notes, Spare Organs, Restraint Table, Automaton Hand,
Failed Samples, Surgical Implements. They pay **no Credit at all** today and
contribute nothing to the exam. "Worth 1 anywhere" is the role those six are
shaped for.

**It reaches backward into the apprenticeship.** The Credit goal counts
`credit_total`, so for the purpose of leaving, a Theory Credit and an
Anatomy Credit are the same thing and subject choice is nearly cosmetic.
Under the split, the shape of the collection is a bet on the exam pool:
spread wide and you are matched everywhere at 1, concentrate and you are
devastating in one subject and paying general rates in the others.

## Paying with dice

- [DECIDED] Dice are **always** a payment option, at **2 dice per
  requirement point**.
- [DECIDED] Not gated on having no cards left. An earlier form allowed dice
  only when the knowledge pool was empty, which makes a player holding one
  junk card *worse off* than one holding none - the card denies them the
  fallback. Always-available at a bad rate has no cliff and needs no
  condition: nobody pays dice while a card would do it cheaper.

**The rate is punitive without a penalty clause.** Dice burned paying a
requirement are dice not rolling at the Target, so the cost is paid twice.

## Recovery and capture

- [DECIDED] **Card recovery is the number of committed cards minus one, and
  it is unconditional.** Every exam costs exactly one card, whatever you
  paid with.
- [DECIDED] On passing, you **take the exam card** into your knowledge base.
- [DECIDED in principle, amount open] Spending cards grants **REC**.

**The minus-one is a regressive tax, and that is what balances specific
knowledge.** Pay a requirement of 2 with one matched card and you commit 1
and recover 0 - you lose 100% of what you committed. Pay it with two general
cards and you lose 50%. Pay a larger requirement with three and you lose
33%. So depth is point-efficient and attrition-inefficient, breadth the
reverse, and the two oppose. A flat card *recovery* would have made deep
payments nearly free; a flat *loss* lands it where it should be.

**Unconditional is the whole point.** The first form offered a choice - take
back everything, or leave one and take the exam card. That makes depletion
opt-in, and a cautious player opts out, which restores exactly the full
persistence Jon ruled out: *"if ALL cards persist, paying the knowledge cost
is procedural rather than a tension element."* Unconditional makes the pool
drain at a known rate of one per wave, with capture as the only refill, and
moves the decision to **which** card you leave behind - a forecast about
exams you have not turned over, since they are revealed one at a time.

**The REC grant is bounded by the dice rate.** Spending one general card
pays 1 requirement point; two dice also pay 1 point. So a REC grant worth 2
or more dice per card spent makes the card **free** - you would spend it,
recover two dice, and the dice could have paid the same point. Therefore:

- REC **per card spent** is dead at any rate of 2, and 1 is already the edge.
- [PROPOSED] A small fixed grant **on passing an exam** is the form that
  survives: two dice for an exam paid with two cards is one die per card,
  under the bound, and it rewards clearing a wave rather than discounting
  the attempt.

**Both conversions now exist**, so the round trip must be strictly lossy:
knowledge buys dice through the REC grant, dice buy knowledge at 2:1. No
rate should let spending *k* knowledge return enough REC to buy back more
than *k* knowledge's worth of dice payment.

**Paying in dice dodges the attrition.** Recovery is defined off committed
*cards*, so a player paying entirely in dice commits none and loses none.
Burn dice to preserve knowledge is a real strategy and the trade is
deliberately bad, but it means the knowledge pool is a clock only for the
player who uses knowledge.

## Length

- [DECIDED] **Lengthen the gauntlet so subjects repeat.**
- [PROPOSED] Six waves drawn from the twelve exam cards.

**Capture only pays if subjects repeat.** The shipped pool draws each
subject at most once, so the subject of an exam you just passed cannot come
up again - a captured card could only ever be played as general knowledge,
worth 1, traded for a card worth up to 2. Nobody would take it. The capture
loop and the gauntlet length are **one decision**.

**The pool holds steady in count and drifts in composition.** Drain is one
card a wave, capture refills one, so a player who captures every time ends
each wave with the collection size they started with - and that size is the
rung (3 / 4 / 5 / 7). What changes is what the cards *are*: Assignments are
progressively replaced by exam cards, which with repeating subjects can
match and are therefore live.

## Escalation

- [DECIDED, re-homed] The exams get harder as the gauntlet proceeds.
- **NOT scaled to how many cards you hold.** Jon's first form was a set you
  select from that escalates, so that "if you collect more cards the
  difficulty stays about the same". In NAP that cancels the ladder: **the
  Credit goal IS the collection size**, 3 / 4 / 5 / 7, so escalating on card
  count is escalating on the rung, inverted. A Nobulous player collects
  seven and meets a seven-escalated exam; an Easy player collects three and
  meets a three-escalated one.
- [PROPOSED] Escalate on **wave position** instead - a clock, not a rubber
  band. It does not fight the rung, and a rising requirement is what makes
  capture load-bearing.
- The printed deck already ascends within each subject: Anatomy 6/7/7,
  Theory 6/7/8, Engineering 5/7/7, Procedure 7/8/8. A gauntlet that takes
  each subject's cards in order escalates with no new cards. This is the
  retired `EXAM_POOL_BY_CREDITS` pool pointed the other way: that rule took
  `subject_exams[:n]`, the *easiest* of each subject.

**KNOWLEDGE ESCALATION IS LOAD-BEARING, NOT A FLOURISH.** Jon, 2026-12-27,
on the version above:

> I still don't want this to be procedural. Perhaps there is a knowledge
> escalation. There should be at the least a perceived strategy around which
> cards to retain so that you don't have to spend dice. Simultaneously, the
> targets should be high enough so that the dice pool diminishes. You should
> feel like it is an actual challenge to make it through the gauntlet.

He is right, and the reason is in the arithmetic above: **drain one a wave,
capture refills one a wave, so the pool holds steady.** A pool that never
shrinks is not a squeeze, so "which card do I keep" is a mild preference
rather than a decision, and the whole payment step becomes the bookkeeping
Jon ruled out. A rising requirement is what turns a steady pool into a
failing one.

**AND THE SQUEEZE IS COMPOSITION, NOT COUNT.** The count is pinned by the
refill; what degrades is what the cards are **worth**, and a card's worth is
only its subject: 2 if that subject comes up again, 1 if it does not. So
retaining cards is a bet on which subjects remain in the gauntlet - and
because passed exams sit face up in front of you, **your knowledge
depreciates visibly as its subject is used up**. Three Anatomy exams exist;
once you have sat two, your Anatomy cards are close to worth 1.

That is the "perceived strategy around which cards to retain" asked for, and
it is reading the board rather than remembering a deck - the passed exams are
on the table, so nothing here rewards card counting.
## THE REQUIREMENT MUST BE A RUNG NUMBER

The single largest hole, and it falls straight out of the chosen values.
**In NAP the Credit goal is the collection size.** Against a flat
requirement:

| Rung | Credits | Plausible pool | Knowledge points | 3 exams at 2 |
|---|---|---|---|---|
| Easy | 3 | 1 specific, 2 general | 4 | 6 needed - short |
| Standard | 4 | 2 specific, 2 general | 6 | 6 needed - exact |
| Nobulous | 7 | 3 specific, 4 general | 10 | 6 needed - comfortable |

So a flat knowledge requirement is **strictly harder at Easy than at
Nobulous**, and eases every rung you climb. That is a column running
backwards, which NAP has done before: the comment on the
leaving-the-apprenticeship shortfall records that the unpayable version
"left NAP's Nobulous tier columns running backwards."

- [PROPOSED] The requirement tracks the rung - something like 1 / 2 / 2 / 3
  as a base - and rises with wave position on top. Without this, every other
  number here is set against a gate pointed the wrong way.

## WHAT LENGTHENING BREAKS

**`HP_START = 2`, and the shortfall penalty is uncapped.** `nap.py` takes
`self.hp -= loss` where `loss = target - total`, one Health per success
short with no cap, and death at 0. At base HP a shortfall of 2 on a single
exam ends the game. Over three exams that is already severe - it is part of
why Nobulous reads 21.3. **Over six waves it is unsurvivable**, and no
amount of knowledge fixes it, because the knowledge gate is not what kills
you.

Three ways out, in preference order:

- [PROPOSED] **Cap the loss at 1 Health per exam failed**, regardless of
  shortfall. Keeps Health as the single loss condition, which is what every
  published 20 Strong game does, and makes a long gauntlet survivable. The
  cost is that a near miss and a total miss price the same.
- [PROPOSED] **A failed exam stays face up in front of you, and N of them
  loses the game.** The failed cards are the clock, so it needs no
  component - "the finale needs to include the dice and cards". But it adds
  a second loss condition, which the core system does not do.
- **Raise starting HP for the finale**, as the AoS attrition finale does.
  Rejected here: a component sized by how badly construction went compresses
  the ladder, and NAP's apprenticeship charges Health throughout. It would
  wipe those charges at the boundary.

## THE DICE BUDGET DOES NOT SCALE WITH WAVE COUNT

The second thing lengthening breaks, and the reason the gates must partition
rather than add.

The shipped finale is three exams at Targets reduced by Credits - call it
15 successes - against 17 dice plus two REC recoveries and two dot
recoveries. That is roughly the balance that reads 50.2% at Standard.

Six waves at **undiscounted** printed Targets is about 41 successes, against
17 dice plus five REC cycles and six dot recoveries - call it 38 dice, which
at any hit rate under 1.0 cannot come close. **Dice would not merely
diminish, they would be gone by wave three and waves four to six would be
automatic failures.** That is a cliff, not a challenge.

Partitioned - requirement ~2-3 and a rolled Target of ~4-5 - six waves ask
roughly 15 knowledge points and 27 dice successes. A rung-sized pool
regenerating at one card a wave pays the first; 38 dice against 27 successes
is tight and reachable for the second, which is the shape Jon asked for: the
pool visibly diminishes and running it dry is a real way to lose.

- The hit rate per NAP die is the figure that decides whether 27 is tight or
  impossible, and it is the one number here worth checking against the model
  before any Target is set.
- [PROPOSED] Splitting the printed Target needs no new exam cards if the
  requirement is derived from the printed number rather than printed beside
  it - for example, requirement = Target minus 4, which gives 1 to 4 across
  the twelve and happens to escalate with the deck's own ascending order.

## Components

Cards and dice only, which is the set's rule. Nothing here needs a track or
a token:

- The knowledge requirement is a number printed on the exam card.
- Payment is cards laid on the exam card, which is also how partial payment
  is held across a turn.
- REC is already a NAP stat.
- Capture is moving the exam card into your knowledge row.
- **The trap:** if general and specific knowledge *accumulate* toward
  anything, that needs a score track and the set prints none. They must be
  spent immediately against the exam in front of you.

## Open

1. **What a captured exam card is worth.** Everything above assumes it
   enters the hand as an ordinary knowledge card, 1 general / 2 specific. If
   it instead pays REC, discounts a later requirement, or counts at the end,
   the capture valuation changes completely. This is the least pinned-down
   piece of the mechanic.
2. **The REC grant.** Bounded above by the dice rate; the actual number is
   unset, and a grant on the *last* wave is worth nothing - the defect that
   measured Resource Fork and Garbage Collection as literally inert in AoS.
3. **The requirement by rung and by wave.** See above.
4. **The failure penalty.** See above.
5. **How the printed Target splits** between requirement and roll, and
   whether the split is printed or derived.
6. **Gauntlet length**, and the win condition: pass all of them, pass N, or
   survive to the end.
7. **The printed restrictions.** All twelve are modelled and priced against
   the shipped Targets. A longer gauntlet means a player meets more of them,
   and a reverted Target changes what each costs.

## Watch for

- **The ladder is void.** 64.7 / 50.2 / 41.2 / 21.3 was measured through the
  shipped exam. Nothing here can be compared against it.
- **Nobulous is already 21.3**, below the band, and the net direction of
  this design is harder. Whatever re-pitches it is not the Credit goal: the
  goal is also the collection size, so raising it hands the player more
  knowledge.
- **The split is only a decision because the exams are face down.** The
  2026-11-24 rulebook change - four cards shuffled face down, turned over as
  they come - is what makes "spend this as a 1 now or hold it for a match"
  a forecast instead of a lookup. A gauntlet that reveals its waves in
  advance deletes the decision.
- **A level figure cannot tell you the decision survived.** Price it against
  policies that refuse to read the board - always match if you can, always
  pay general, always pay dice - and count the choices rather than averaging
  them.
