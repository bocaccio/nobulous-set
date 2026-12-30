# The NAP Master Adept finale

**REVISED 2026-12-29: FINAL EXAMINATION DAY.** Jon's revision of that day
replaced the structure this document was written around. Everything below
is the ARGUMENT BEHIND IT and is superseded wherever the two disagree;
`rules/nap_finale_master.html` is the procedure, and the cards are built
to the revision.

What the revision changed:

- **The day is three time slots of three**, not three format stacks of
  three. Nine of the twelve are dealt **face down** into a 3 x 3 grid, one
  row beside each Time Slot card, **at random** - no format rule, no
  subject rule, no redeal. Three are never seen. A row is revealed when
  its period comes up; the rows below stay down.
- **The Time Slot cards stay on the table.** Each one heads a period. That
  reverses the sweep of six days earlier by retiring its reason: the sweep
  existed because the old deal put everything in one row, so Afternoon and
  Evening headed rows with nothing beside them.
- **A whole row is prepared at once.** Every examination in the row has to
  have its knowledge paid in full before a single die is rolled, which is
  the change that gives Credits teeth - they can no longer be spent on one
  paper, recovered, and spent on the next within a slot.
- **Forfeiture**, during knowledge preparation only, of the examination
  with the **lowest printed success target** among those left. 1 Health
  each, repeatable. The restriction is what stops the player dumping the
  hardest paper, and it bites the Written - the card that asks the fewest
  successes and the most knowledge.
- **Victory is survival**: at least 1 Health after three periods. Passing
  every paper is not required, and a failed one costs a flat 1 Health
  whatever the progress on it.
- **Special recovery**: the **leftmost** card of the revealed row recovers
  *every* exhausted die of its dot's colour, once, before preparation.
- **The Master Adept is a per-slot clock.** Its four edges are After Roll
  1, 2, 3 and **Evaluation**, and it resets every period - twelve quarter
  turns in a day where it used to cycle continuously.
- **Evaluation is 1 Health per UNFINISHED examination**, not a flat toll
  every fourth turn. A slot cleared clean costs nothing, which is what
  pays for early completion without a separate reward.
- **`EXHAUST_ORDER` is (3, 2, 1)**, from the revision's own table:
  Standard after roll 3, Hard after 2 and 3, Nobulous after all three. It
  was (2, 1, 3). See the open question below, which this closes.

What it did **not** change: the twelve cards' numbers. They already print
knowledge 4 / 3 / 2 by format and targets 6 / 7 / 8, which is the
revision's own format table, and their dots are already three each of
Blue, Yellow, Purple and Green with no Red - the distribution it asks for,
arriving for free because the dots are the shipped Final Exam's own. The
faces gained a label on the dot and nothing else.

What it did **not answer**:

- **The arithmetic.** Nine cards average 63 successes, and the day allows
  nine strategy rolls: 7 a roll, with nothing wasted and no surplus
  carried between papers. Whether a pool of 17 that also parks about nine
  dice as knowledge every slot can pay that is the first thing to measure,
  and `simulation/napm.py` still does not exist.
- **The grid's spread.** A random row can be three Writtens - 13 knowledge
  to prepare for 18 successes, near-unpayable without forfeiting twice -
  or three Practicals, about 5 knowledge for 24 successes in three rolls.
  The two tails fail for opposite reasons, so one constraint cannot fix
  both. This is the revision's own playtest priority 9.
- **How many Credits are worth having.** Everything committed is released
  at the end of every slot, completed or discarded, so the same Credits
  are re-spent each period and what matters is how many can be fielded in
  one morning - about four at the printed values. Beyond that they are
  dead for knowledge, which makes the aligned/other spread the dial that
  rewards breadth, not the level.
**SETTLED THE SAME DAY: the examiner walks down the left column.** The
overlay is a 3 x 4 grid of Assignment spaces. The nine papers take the
RIGHT-HAND three of every row and the Master Adept takes the LEFT one,
starting in the Morning and moved down a row by the player at the end of
each period. So the card carries two states at once - which way up it is
says how much of the period is spent, which row it sits in says which
period you are in - and the spaces below it are how much day is left. The
Time Slot cards keep their own column, further left again, outside the
painted spaces.

That replaces the first build's reading, which put the Adept beside the
MIDDLE row on the reasoning that an examiner presides over the whole day.
It does not preside over the day; it walks through it.

**SETTLED 2026-12-30: the turn, and what the dice budget then is.** Jon set
the cycle: within one **strategy roll** you commit and roll up to **STR**
times; at the end of it every die committed to a paper is **exhausted** and
**REC** runs; then the Adept turns a quarter and the next strategy roll
begins. Three a slot, nine a day, so REC fires nine times where the first
build had it once at the end of a slot. Knowledge dice are exempt from the
sweep and return *available* when their paper leaves the row - they are this
finale's stored progress. The Adept's exhaust is the **player's choice** of
any available die, made with the row face up. Special recovery **stays at the
top of the period**, unmoved.

Why special recovery does not move, since the tidy answer is that it should:
the apprenticeship's version is steerable only because *you chose the
colour* - you pick one of two revealed Assignments as Primary and that pick
sets the dial, so the decision lives in the choosing and the recovery is its
payoff. This finale deals the row. The same timing would hand the player the
dump-one-colour line with no choice paying for it, and the Evening's would be
dead besides. Leaving the colour unknown until it lands makes spreading
exhaustion across colours the live decision instead.

**And the arithmetic, part answered.** From `simulation/dice.py`'s own faces
(purple 1.0, blue 0.83, green 0.67, yellow 0.5, red 1.17), the whole 17-dice
pool thrown once is **13.2** successes, **17.6** if every die rerolls. The day
asks **63**. Under the first build's one-REC-a-slot it reaches about **27**;
under the turn above, **43.8**, or **54.5** with rerolls.

Three things follow, none of them modelled - `simulation/napm.py` still does
not exist:

- **Recovery alone cannot close it.** Recovery returns only dice already
  exhausted, and at the top of the day almost none are. The Morning is the
  best period this game will ever have and it is 13.2 (11.7 after parking
  knowledge) against a row asking 21.
- **Completion-gated recovery is the wrong shape.** REC fired when a paper
  resolves pays out when you are doing well and nothing when you are behind,
  so the slot that most needs dice cannot trigger it. That was the first
  proposal and it is why REC went per-turn.
- **The targets are where the rest of it is.** Nine papers ask 63 at the
  printed 6 / 7 / 8, 36 at 3 / 4 / 5, 27 at the 2 / 3 / 4 the cards carried
  until 2026-12-29 - and 27 is the old budget almost exactly, which is why
  that table fit. 6 / 7 / 8 was adopted so the restriction clauses lifted
  from the shipped Final Exam would mean something again. The clauses want
  6 to 8 and the pool wants 3 to 4: a vice, not a slider, and open.

`HP_START` is 2, capped at 3, and Evaluation costs 1 per unfinished
examination - so one Evaluation two papers short ends the game. Survival
rather than passing is not a softer bar at this Health.

---

**STATUS, 2026-12-28: BUILT AND PLAYED, NOT MEASURED.** The header below
said "DESIGN ONLY, nothing implements any of it" for a few hours and was
true when written; what is true now is narrower and worse.

What EXISTS: `generator/build_napmaster.py` renders `NAPM_Examinations`
(12) and `NAPM_MasterAdept` (2, **double-sided**); `rules/nap_finale_master.html` ->
`rules/NAP_Finale_Master_Adept.pdf` is the book, a fifth Custom_PDF in the
NAP box; `startMasterAdept` in `tts/lua.lua` deals it, and `FINALE.NAP`
points at it, so **this is the only ending the NAP finale button starts**.

**AND IT IS THE FINAL EXAM, ADMINISTERED BY THE MASTER ADEPT** - Jon,
2026-12-28, correcting the framing the first build shipped with: "The
Master Adept is the one administering the final exam. The cards should
have Final Exam on the back (and the label)." So the twelve are Final Exam
cards and the Master Adept is the examiner, not the deck. The TTS deck is
`Final Examinations` and not `Final Exams`, because the shipped
`NAP_FinalExams` already answers to both `Final Exams` and `Final Exam`
and `check_app_sync.py` refuses two decks one nickname - a naming
constraint from the mod, visible nowhere on a printed card.

What DOES NOT: **no model, and therefore no figure.** `simulation/napm.py`
does not exist. `simulation/nap.py` carries the shipped Final Exam and
cannot represent this one - no knowledge requirement, no format stacks, no
rotation timer, no persistent examination progress - so nothing here can
be reached by setting a dial in it. Every number in this document is
arithmetic from its own rules or unset.

**SO THE TABLE AND THE BOOK DISAGREE.** `rules/nap.html` still describes
the Final Exam, and `nap.LEVELS` with 64.7/50.2/41.2/21.3 was measured
through it - that is the whole of NAP's calibration, and it is about an
ending no button now deals. `startExam` is kept, reached by nothing, for
exactly that reason. The gap closes by modelling this finale and rewriting
`nap.html` around it, or by putting the Final Exam back on the button.
Neither has been chosen; do not treat the first as settled because the
cards are printed.

It comes out of a conversation on 2026-12-28: a prototype specification,
a design review against what NAP actually prints, and Jon's response to
that review. Each item is marked:

- **[DECIDED]** - Jon stated or accepted it.
- **[PROPOSED]** - drafted to fill a gap. Not yet reviewed by Jon.

**NO WIN RATE HERE IS MEASURED.** Every number is arithmetic from these
rules or from the shipped game's own tables, and the two combinatorial
figures are enumerations of the setup draw with no game played. NAP's
published ladder - 64.7 / 50.2 / 41.2 / 21.3 - was measured through the
exam this replaces, so it says nothing about this one.

---

## Where this stands against the gauntlet

`rules/NAP_FINALE_GAUNTLET.md` is a different design for the same finale,
from 2026-12-27. It is **not superseded wholesale**: the two agree on the
premise - a knowledge gate the apprenticeship pays for, standing in front
of the dice - and disagree on nearly every mechanism after it.

| | gauntlet | Master Adept |
|---|---|---|
| knowledge is | completed Assignments | Credit cards |
| value | general 1 / specific 2 | per-rung, aligned / nonaligned |
| spent or held | spent, one card a wave, capture refills | committed, returned at full value |
| structure | six waves, one at a time | nine exams, three stacks, three active |
| the clock | pool composition decays | four-rotation timer, 1 HP a cycle |
| exam failure | 1 HP per success short | none; HP is lost only to the timer |
| Targets | partitioned out of the printed number | set fresh per format |

**THE GAUNTLET ASKED THIS DESIGN'S CENTRAL QUESTION AND THIS DESIGN ANSWERS
IT.** Its open question 3 - "the requirement by rung" - was raised there
because a flat knowledge requirement is *strictly harder at Easy than at
Nobulous*: in NAP the Credit goal is also the collection size, so every rung
you climb hands the player more knowledge. The per-rung Credit values below
are that fix, and the table in **The exchange rate** is the first thing in
either document to show a knowledge gate landing level.

Its open question 4 - "the failure penalty" - is answered too, by removing
exam failure outright. The gauntlet had worried that `HP_START = 2` against
an uncapped per-success loss was unsurvivable over six waves; a timer that
charges 1 HP a cycle and nothing else is the other way out of the same hole.

**WHAT THIS DESIGN GIVES UP BY USING CREDITS.** The gauntlet paid knowledge
with completed Assignments, which gave the **six subjectless Assignments** -
Lab Notes, Spare Organs, Restraint Table, Automaton Hand, Failed Samples,
Surgical Implements - a job they do not have today: they pay no Credit at
all (`nap.py`: `if card.kind == "task" and card.subject`) and contribute
nothing to the exam. Credits are 3 to 7 a game; completed Assignments are
more numerous. Narrowing the knowledge base to Credits is what makes the
exchange rate tunable, and the price is that those six cards stay inert.

## What it replaces

The shipped Final Exam is three cards drawn one per subject from a pool of
twelve, each card's Target reduced one for one by your Credits in its
subject (`nap.py:2832`, `target = max(1, base - self.credits[subject])`).
You commit dice, honour the printed restriction, and lose 1 Health per
success short (`nap.py:2900`). There is no pass or fail. REC and the card's
dot colour both fire between exams.

- [DECIDED] **Remove the Credit discount.** Credits satisfy knowledge
  requirements and nothing else. Keeping both would reward a Credit twice
  and deepen the inversion the exchange rate is there to remove.
- [DECIDED] The twelve exam cards keep their mechanical identities -
  colour restrictions, critical-success modifiers, dice floors, red-die
  interactions. Written, Practical and Demonstration are design frameworks,
  **not mechanically identical templates**.

## Setup

- [DECIDED] Three examination stacks, one per **format**, not per subject.
- [DECIDED] Each stack holds three of the four examinations of its format,
  drawn at random, with the constraint that **all four subjects appear**
  among the nine.
- [DECIDED] Only the top examination of each stack is active. The rest stay
  face down.
- [DECIDED] Nine examinations at every difficulty.
- [DECIDED] Place every earned Credit card in the available knowledge pool.

**FORMAT STACKS ARE THE CHANGE THAT MAKES SPECIALIZATION PAY.** Under
subject stacks only one exam per subject is ever active, so useful aligned
knowledge caps at the single largest requirement - two Credits - and a third
in a subject is worth nothing. Under format stacks two or three active exams
can share a subject. Enumerating the draw alone, 200,000 times, with no game
played:

| active exams sharing the commonest subject | share of draws |
|---|---:|
| 1 of 3 | 38.8% |
| 2 of 3 | 55.3% |
| 3 of 3 | 5.9% |

So the useful cap in one subject becomes `ceil(9 / aligned value)` - **3 at
Easy and Standard, 5 at Hard and Nobulous** - and it rises exactly where
depth is wanted. It also prevents a player permanently dedicating one
subject's Credits to one stack, and keeps all four subjects live.

## The turn

- [DECIDED] Knowledge is paid **before** dice may be allocated to an
  examination.
- [DECIDED] Committed knowledge stays committed until that examination
  completes, then returns **at full value**. No diminishing returns, and it
  cannot be withdrawn.
- [DECIDED] Examination progress persists between strategy rolls.
- [DECIDED] A newly revealed examination is eligible on the next strategy
  roll, not the current one.
- [DECIDED] Master Adept penalties resolve **after** REC.
- [DECIDED] Four-rotation cycle: a universal **1 HP on Rotation 4**, and
  difficulty-specific dice exhaustion on Rotations 1 to 3.
- [DECIDED] The Master Adept has **no success target of its own**.

## Winning and losing

- [DECIDED] Immediate victory on completing all nine examinations.
- [DECIDED] Defeat at zero Health. Health is the only loss condition, which
  is what every published 20 Strong game does.
- [DECIDED] **No automatic HP loss for an incomplete examination** in the
  first prototype. An incomplete exam already costs locked knowledge,
  exhausted dice and a step of the timer; charging Health on top would
  double-count it and discourage working several exams at once.
- [DECIDED, deferred] A **voluntary conditional pass** - spend 1 HP per
  missing success to complete an examination whose constraints are already
  satisfied - is the natural second decision channel. It is deliberately
  out of the first prototype and goes in only if measurement says the
  finale has just one.

## The exchange rate

- [DECIDED] Supplemental knowledge is **gone** as an independent resource.
  It needed a component the set does not print: at Easy it was four points
  committable separately across three examinations and persisting across
  rolls, which one dial chip cannot hold.
- [DECIDED, 2026-12-28] **And the rotation timer stopped needing one too.**
  It was a chip walked along a printed track; it is now the Master Adept
  card ITSELF, given a quarter turn after each strategy roll, with a
  Rotation number in each corner and the one at the top being the current
  one. Jon: "Master Adept card rotates. There should be two double-sided
  cards (one side for each difficulty level)." That is 2 cards for 4
  rungs, each side printing only its own rung's exhaust pattern and Credit
  values, so the card in front of a player describes their game and no
  other - and the whole finale now prints inside `components-are-cards`
  with no token at all.
- [DECIDED, 2026-12-28] The pairing is **card 1 Easy over Standard, card 2
  Hard over Nobulous**, which is RUNGS order as fronts 0,2 over backs 1,3.
  `check_app_sync.py` holds `tts/lua.lua`'s two lookup tables against that,
  because a face off by one deals a player somebody else's difficulty and
  every count on the table still reads right.
- [DECIDED, 2026-12-28] **The face is radial**, to Jon's sketch: a Rotation
  block on each of the four edges, a circular hub with the rung's Credit
  and die values, the diagonals drawn corner to corner, and no header
  band. Whichever edge is at the top is the current Rotation. It replaced
  a four-row table in which all four Rotations were equally legible at
  every moment - the card did not change when the game did, which is the
  one thing a clock has to do.
- [OPEN] **Which Rotations cost a die.** `EXHAUST_ORDER` is `(2, 1, 3)`, so
  Standard spends its one on Rotation 2, Hard adds Rotation 1, Nobulous
  adds Rotation 3. Jon's sketch showed a HARD card costing on Rotations 2
  and 3 - a different order. The sketch was read as a layout and the order
  left alone, because nothing models this finale and neither value has a
  measurement behind it. Worth asking rather than assuming.
- [DECIDED] Its job passes to **difficulty-specific Credit values printed
  on the Master Adept card**, which needs no new component.
- [PROPOSED] The values. Jon marked these provisional.

| rung | aligned Credit | nonaligned Credit | knowledge die | exhaust a cycle |
|---|---:|---:|---:|---:|
| Easy | 4 | 2 | 1 | 0 |
| Standard | 3 | 2 | 1 | 1 |
| Hard | 2 | 1 | 1 | 2 |
| Nobulous | 2 | 1 | 1 | 3 |

**THE BILL IS FIXED AT NINE AND CANNOT BE TWELVE.** Format stacks make the
active trio exactly one Written, one Practical and one Demonstration, so the
concurrent requirement is `W + P + D` every turn, at every rung. Three
Writtens can never be active together. This is a consequence of the stack
change and not a separate decision: it makes the economy tunable, and it
removes all variance from the bill - no turn is light and no turn is heavy.

**READ THE GRADIENT AS CREDITS PER EXAMINATION, NOT AS TOTAL KNOWLEDGE.**
Total theoretical knowledge is the wrong measure twice over: it assumes
every Credit is aligned, and it ignores that excess is wasted because the
requirement is discrete. What binds is `ceil(requirement / aligned value)`:

| rung | aligned | Written | Demo | Practical | trio costs | Credit goal | spare |
|---|---:|---:|---:|---:|---:|---:|---:|
| Easy | 4 | 1 | 1 | 1 | 3 | 3 | **+0** |
| Standard | 3 | 2 | 1 | 1 | 4 | 4 | **+0** |
| Hard | 2 | 2 | 2 | 1 | 5 | 5 | **+0** |
| Nobulous | 2 | 2 | 2 | 1 | 5 | 7 | **+2** |

Three of the four rungs land at **exactly zero spare**. What survives is one
rung and two Credits, and it is not inert: sitting one Credit on each active
exam, dice committed per turn reads Easy 0, Standard 1, Hard 3 and
**Nobulous 0** - the hardest rung commits the fewest dice while taking the
heaviest exhaust, so the surplus cancels the one gradient pointing the right
way.

- [PROPOSED] **A knowledge surcharge printed on the Master Adept, +0 / +0 /
  +0 / +1 per examination.** At Nobulous the trio becomes 5 + 4 + 3 = 12,
  costing 3 + 2 + 2 = 7 Credits - exactly the goal. All four rungs then land
  at +0. It is one more row on a card already being printed and needs no
  component.

**AND +0 IS THE ONE VALUE WITH NEITHER A DECISION NOR PRESSURE IN IT.** At
exactly zero spare the Credit allocation inside the finale is forced: every
Credit goes where it must. The choice moves entirely into the apprenticeship,
before the draw is known - which may be the intent, since the rung is
described as demanding preparation, but the specification justifies the
rework by making Credits tangible *in the finale*. A small surplus is what
creates a decision and a shortfall is what creates pressure. This is the
tension to resolve before the values are placed, and a level figure cannot
resolve it: price it against policies that refuse to read the board, and
count the turns rather than averaging them.

## The twelve cards, classified

- [PROPOSED] The classification below. It uses the model's own clause
  semantics (`nap.py:215`): `need` and `among` are **contribution** clauses -
  named colours must succeed - while `colors`, `no_red` and `dice` are
  **commitment** clauses shaping which dice you throw. `dice: n` is a
  **floor**, not a cap.

| format | marker | Anatomy | Theory | Engineering | Procedure |
|---|---|---|---|---|---|
| **Written** | shape clause, fewest dice | B 6 `colors 3` | G 6 `no_red, colors 3` | G 5 `crit any=1` | Y 7 `no_red, colors 3` |
| **Demonstration** | `need` - a named colour must land | Y 7 `need Y,B` | P 7 `need B,P` | B 7 `no_red, need P` | P 8 `dice 4, colors 3` |
| **Practical** | `dice` floor, or volume `among` | P 7 `among 2 of B,P` | Y 8 `colors 4, crit red=1` | B 7 `dice 4, crit Y=3` | G 8 `dice 5, colors 3` |

**THE FORMATS ARE ALREADY LATENT IN THE SHIPPED CARDS.** Written is strictly
the lowest Target in all four subjects - 5 / 6 / 6 / 7 - against
Demonstration at 7 / 7 / 7 / 8 and Practical at 7 / 7 / 8 / 8. The hierarchy
did not have to be imposed on cards calibrated years before anyone thought
of it; it fell out.

- [PROPOSED] **One card needs a clause added.** Procedure has no
  contribution clause at all, so its Demonstration has nothing to
  demonstrate. Give the Purple-dot card `need: ("purple",)`, matching its
  own printed dot. One clause, following the card's existing colour, and it
  satisfies the demonstration-colour requirement without inventing a
  placeholder. Every other card keeps its exact mechanics.

## Provisional knowledge and Targets

- [PROPOSED] Everything in this section EXCEPT the success Targets.
- [DECIDED, 2026-12-29] The success Targets are the format's: **Written 6,
  Demonstration 7, Practical 8**. They were 2 / 3 / 4, and open questions 4
  and 5 below were right about them - the restrictions are lifted verbatim
  from cards whose Targets run 5 to 8, and against 2 / 3 / 4 a dice floor of
  4 or 5 met or overshot the whole Target while a Yellow Crit worth 3 was
  three quarters of a Practical. Jon read two of those off the printed cards
  on 2026-12-29 and chose to move the Targets rather than rewrite twelve
  clauses. 6 / 7 / 8 is the shipped Target of each format collapsed to one
  number, so seven of the twelve now ask exactly what their original asked
  and the rest are within 1; a nine-card draw totals 63 against the shipped
  draw's ~62. THE PRICE IS THE BUDGET BELOW: 27 successes against 27
  knowledge was the premise of the cut, and the success side is 63 now while
  the knowledge side is untouched. Neither figure is measured.
- [DECIDED, 2026-12-29] Council Recognition Drill asks for a **Blue** die,
  not a Purple one. Its dot is blue and it was the one card of the twelve
  whose contribution clause named a colour its own dot does not. The shipped
  original prints that mismatch too, so this is a deliberate divergence from
  it; the dot cannot move, because `_assert_shipped()` holds it against the
  model, and this file already states for Unexpected Policy Debate that a
  clause follows the card's own dot.

The balance targets are 27 total successes and 27 total knowledge. The flat
split hits both exactly - 9 x 3 successes, and 3x4 + 3x3 + 3x2 knowledge -
so **any per-card variation is a zero-sum trade within its format.** That
constraint is worth knowing before twelve numbers are assigned.

Put the variation on **knowledge** and leave successes flat per format.
The success side already carries per-card texture through the restrictions;
knowledge has none. Harsher clause, less knowledge, so a card is not charged
twice:

| format | successes | Anatomy | Theory | Engineering | Procedure | sum |
|---|---:|---:|---:|---:|---:|---:|
| Written | 6 | 4 | 4 | 5 | 3 | 16 |
| Demonstration | 7 | 2 | 4 | 3 | 3 | 12 |
| Practical | 8 | 3 | 1 | 2 | 2 | 8 |

Reasons, so the numbers can be argued with rather than copied: Engineering's
Written is a bonus clause and its Target is the lowest in the set, so it
asks the most knowledge; Procedure's costs red *and* breadth, so it asks
least. Anatomy's Demonstration must land a **yellow**, the weakest die at
0.833 expected successes, against Theory's blue and purple at 1.111 and
1.167 - the four demonstrations are **not equally hard** even when they
print the same line, which is why they do not print the same line here.
Theory's Practical wants four distinct colours with red crits devalued.

A three-card draw per format therefore asks 24 to 30 knowledge around the
flat 27.

## The HP clock

**THE FINALE'S LENGTH BUDGET IS 8 ROLLS OR 12, WITH NOTHING BETWEEN.**
`HP_START = 2` and Health is capped at 3 (`nap.py:2332`), the Rotation 4
penalty is a flat 1 HP, and defeat is at zero. So a player entering at 2 HP
dies on the second penalty, at roll 8; one entering at 3 dies at roll 12.
One point of Health is worth 50% of the entire finale.

The specification wants 6 to 8 strategy rolls typically. **That sits exactly
on the 2 HP cliff**, so at base Health the typical game ends on its own
deadline, and the whole difference between a comfortable finale and an
impossible one is whether the apprenticeship happened to bank a Health.

- This is the first thing to check once a model exists. It is not obviously
  wrong - a finale that ends on its deadline is a tight finale - but a
  budget quantised to two values by an integer cap is fragile, and nothing
  in the apprenticeship was calibrated to deliver a particular Health at
  this boundary.
- [PROPOSED] If it does need loosening, the rotation count is the dial that
  moves it continuously, not the HP cap. Raising Health at the boundary is
  the refund shape this project has already rejected twice: a component
  sized by how the earlier phase went compresses the ladder, and NAP's
  apprenticeship charges Health throughout.

## What is still open

1. **The Credit values.** Marked provisional by Jon. The exchange-rate table
   is arithmetic, not a measurement, and it assumes the flat 4/3/2 bill.
   Re-derive it against whatever the per-card knowledge values end up being.
2. **The Nobulous +2**, and whether the surcharge above is the fix or
   whether the surplus is the fair reward for a Credit goal of 7.
3. **Whether +0 leaves a decision in the finale at all.** See above. The
   single most important open question, because every other number here is
   tuned around +0.
4. ~~**The success Targets.**~~ CLOSED 2026-12-29 by putting them back:
   6 / 7 / 8, a nine-card draw of 63 against the shipped draw's ~62. The
   2 / 3 / 4 cut was the thing this question warned about, and it was read
   off the printed cards before any model existed to measure it.
5. ~~**What the restrictions cost at the new Targets.**~~ CLOSED by the
   same change, and closed by REMOVING the new Targets rather than by
   pricing the clauses at them. What is still open is the opposite
   question: whether the Targets are now so close to the shipped ones that
   nine examinations is three times too much work for an 8-to-12-roll
   clock. That is question 6's territory and wants the model.
6. **Whether the dice ever bind.** With knowledge covering the bill at every
   rung and no exam failure, it is not yet clear what the player is short
   of. The exhaust gradient is the only pressure, and at Easy it is zero.
7. **The subjectless Assignments.** Six cards with no job. The gauntlet
   design gave them one; this one does not.

## Watch for

- **The ladder is void.** 64.7 / 50.2 / 41.2 / 21.3 was measured through the
  shipped exam. Nothing here can be compared against it, and NAP was already
  2.20 off the peg with Nobulous at 21.3.
- **The gradient must be read as Credits per examination.** Total knowledge
  misleads in both directions, and it is what made the first review of this
  design overstate the inversion as a whole ladder running backwards when it
  is one rung and two Credits.
- **A phase needs a clock, and this one has it.** The four-rotation timer
  cannot be out-waited, which is more than the AoS attrition finale manages.
  Do not trade it away for a dial that reads better.
- **Nothing here is reachable.** No button, no rulebook section, no deck.
  A component that ships with no way to reach it, or no way to be told what
  to do with it, reads as a broken component - that has cost this project
  three separate bug reports.
