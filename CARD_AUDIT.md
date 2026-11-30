# Card audit, 2026-11-30

Every card in the three games and the Imposter scenario, read against the
ruleset as it stands today, with the tiers looked at in particular.

**What was run:** `coverage.py` (is every printed effect implemented?),
`audit.py` (does every card reach the table and fire?, 1500 games a deck),
a terminology sweep of the card data against the four rulebooks, and a
length and repetition ranking of all 408 printed strings.

**Scale:** 273 printed card effects in 32 decks — BAT 56 cards, NAP 59,
AoS 54, NRJ 51, Imposter scenario 29.

**Headline:** nothing is broken at the table, but one printed Tier III
ability is switched off in the model and three places say in their own
output that no card prints it. That is the finding worth acting on.

---

## 1. A printed Tier III ability nothing implements

**Severity: high. It is a rule a player can use and no published figure
includes.**

The four Devious Opportunities that bank for the exam — Raid the Supply
Cabinet, Helpful Test Subject, Nobulous Owes You One, Definitely
Curriculum-Approved — print this on their footer, and have since
2026-10-26:

> When completed, keep this card: spend it once during the Final Exam, **or
> discard it during the apprenticeship to ignore one Setback's restrictions
> for the rest of the game.**

`rules/nrj.html` prints the same rule, in more detail, in the same commit.

`simulation/nap.py` has:

```python
DEVIOUS_IGNORE_SETBACK = ()
```

set empty on 2026-11-06, in the commit *"Implement every printed effect the
audit found unmodelled"*, with this reasoning above it:

> So a coupon earned by any of the six bought "ignore a Setback" - an
> ability NONE OF THE SIX PRINTS

**Half of that is right and half of it is backwards.** The defect being
fixed was real: `ignore_setback()` called `.pop()` and took whichever coupon
was on the end, so a coupon from any of the six could pay for it. The fix
should have named the four cards that print it. Instead the lever was
emptied on the grounds that no card prints it — and four of them do.

It has propagated. Both of the repository's own audit tools now assert it in
their printed output:

- `coverage.py`: *"an ability none of them prints"*
- `audit.py`: *"0 (0%) spent on the off-card setback-ignore - which is
  printed on none of the six"*

`EXAM_COUPONS` already names exactly the four payouts in question, so the
correction is `DEVIOUS_IGNORE_SETBACK = EXAM_COUPONS` — which is also what
the comment offers as "reproduce the old model", because for these four
cards the old fungible behaviour and the correct behaviour coincide in
population, differing only in that `.pop()` chose the wrong card.

**What it is worth is unmeasured.** The old fungible version measured −0.7
points, because the policy spent on a Setback a coupon that was worth more
at an exam. So the correct version may be worth very little — but NAP's
published Tier III column (51.6 / 40.9 / 30.2 / 20.7) was measured with a
printed option switched off, and that is not a thing to leave unstated.

**Decide which way to fix it.** Either implement it, or take the clause off
the four cards and out of `rules/nrj.html`. The audit's job is to say that
the three owners disagree, not to choose.

### Resolved the same day: implemented

Jon's call. `DEVIOUS_IGNORE_SETBACK = EXAM_COUPONS`, and the lever turned out
to be the easy half.

`ignore_setback()` was already written and runs at the **end of every Time
Slot**, so switching it on with no guard spends the first coupon earned on
whatever Setback is worst at the time, long before the exam it was banked
for. That is what the old `.pop()` version did. Measured at Standard over
12,000 games a cell:

| banked before cashing | Tier III | against the clause off |
| --- | --- | --- |
| off | 40.9% | — |
| keep 0 (greedy) | 38.2% | **−2.6** |
| keep 1 | 40.1% | −0.8 |
| **keep 2 (ships)** | 41.3% | +0.4 |
| keep 3 | 41.0% | +0.1 |

So the printed card is worth nothing to a player who banks and **up to two
and a half points to one who does not** — which is a fact about the card,
not about the model. `nap.DEVIOUS_KEEP_FOR_EXAM` is the dial.

**At the published sample it is worth about a third of a point.** The
20,004-game grid reads Tier III **52.0 / 41.2 / 30.5 / 20.6** against
51.6 / 40.9 / 30.2 / 20.7, and one standard error there is 0.35. The control
is the rest of the grid: solo, Tier I and Tier II came back **identical to
the tenth**, which is what a Tier III-only change has to do.

**It behaves like the safety valve it is.** `audit.py` measures 13 of 814
coupons discarded, 2%, and they come almost entirely from the two cards that
otherwise rot — Raid the Supply Cabinet, unused 69%, and Helpful Test
Subject, 61%.

**And `audit.py` could not see it at first.** `spend_devious()` removes by
name, which is the same list method the exam path uses, so the instrument
counted every discard as an exam spend; the only sign was `unused` falling
two points. It wraps the lever rather than the list now.

---

## 2. One card still speaks the old language

**Severity: low, and it is one word.**

`generator/build_bat.py`, the Experiment *Methodological Optimization*:

> Reduce the Target to 0. The old Tyrant **reclaims** the stronger revealed
> Splice and your Prototyrant grafts the weaker.

The felt stopped saying RECLAIMED on 2026-11-26 and the book stopped on
2026-11-30. There are now **zero** occurrences of "reclaim" in any of the
four rulebooks, and one on a printed card.

`check_app_sync.py` has a check for exactly this rename and it passes,
because it reads the overlay and the book and not the card data. Worth
extending while fixing the word.

**Fix, done:** "the old Tyrant **retains** the stronger revealed Splice", and
`check_app_sync.py`'s rename check now reads the card data as well as the
overlay and the book — the gap that let this survive four days.

---

## 3. coverage.py counts its cards out of the frozen lab

**Severity: medium, structural.**

`coverage.py` — the tool `AGENTS.md` says to run before trusting any
statement about what is modelled — takes its card inventory from
`playtest/dist/catalog.json`. The lab was frozen on 2026-11-25 and that file
has not been regenerated since; all 32 Program cards in it still read
`"kind": "Routine Program · Stable side"`, and the class was renamed
**Regulated** on 2026-11-26.

The card *names* are all current, so every count coverage prints is right
and its conclusions hold today. What does not hold is the guarantee: a card
added, dropped or renamed after the freeze would not appear, and coverage
would go on reporting a full house.

**Fix:** move the inventory off `catalog.json` and onto the generator's own
tables, or regenerate `catalog.json` as part of the build and accept that
one file in the frozen tree is not frozen.

---

## 4. Cards that never reach the table

Measured, not guessed — `audit.py`, 1500 games a deck.

| what | reading | reason |
| --- | --- | --- |
| **AoS Volatile Programs**, all 8 | run in **0%** of Standard games | the Standard mix is 2 Routine / 3 Specialized / 5 Unstable / **0 Volatile**. **See the correction below — this one was my misreading, not a fault** |
| **AoS Backdoor Routines**, 4 of 6 | claimed in **0%** of games | Root Access, Diagnostic Port, Privilege Escalation and Packet Sniffer. Claiming costs the next Program Reward and the policy values all four below one Reward. Their printed *conditions* are met 69% / 13% / 22% / 65% of the time — they are declined, not unreachable |
| **BAT Unexpected Resilience** | claimed 18%, **spent 0%** | the timing clause added when the unrestricted card measured +10.2 now makes it a card you hold and never get to use. Its finale clause bites 7.5%, the lowest of the eighteen |
| **BAT Controlled Failure** | condition met **0%** | it asks you to commit zero dice deliberately. No policy in the model does that; a player at a table might, so this is a model gap rather than a dead card |
| **NAP Raid the Supply Cabinet** | coupon unused **71%** | and Helpful Test Subject 62%. See §1 — the printed escape valve for an unspendable coupon is the one the model cannot use |

Two effects are unmodelled by declaration and both are fair: BAT's
*Diagnostic Trial* buys a look at the next Experiment and the policy has no
lookahead to spend it on; AoS's *Packet Sniffer* informs a Program selection
the model does not make.

### Correction, same day: Volatile is not a dead deck

Checked on Jon's say-so, and the finding does not survive it. `aos.LEVELS`
is the whole mix:

| | Routine | Specialized | Unstable | Volatile |
| --- | --- | --- | --- | --- |
| Easy | 5 of 10 | 2 | 3 | — |
| Standard | 2 of 10 | 3 | 5 | — |
| Hard | — | 4 | 4 | **2 of 10** |
| Nobulous | — | 2 | 3 | **5 of 10** |

**Volatile is dealt at Hard and Nobulous, and Routine is not dealt there at
all.** Those are the same decision seen from opposite ends — the mix *is* the
difficulty — and it was made on 2026-11-25 off a 101-mix sweep in
`aosvol.py`, confirmed at 20,000 games a cell in `aosvol_finals.txt`. Every
printed Program deck is dealt at some rung. Nothing is wasted print.

**What was actually wrong is the instrument, and it is worth fixing.**
`audit.py` runs AoS at `aos.LEVELS["Standard"]` everywhere, so a deck the
Standard mix does not deal reads "never run" — and the line it printed said
"at this mix", which I read past. **No difficulty-gated card in the set was
ever measured for firing.** The fix is in: `audit.py` now prints which rung
deals which Program deck, reads it from `aos.LEVELS`, and says outright
whether any deck is dealt at no rung at all. The dead-card line now says
"never run AT STANDARD".

**So the live item in this section is the Backdoor Routines**, where four of
six are reachable, offered, and declined every time. Priced on 2026-11-30 —
`simulation/aosprice.py`, recorded in `aosprice.txt` and in `aos.py` beside
the gross table it corrects — and the answer is not the one the question
assumed.

### Priced: the policy is claiming the wrong two cards

**A Program Reward costs 2.0 points.** Claim everything with claiming free
and Tier III reads 40.0% against a 34.0% floor; charge it and the same
policy reads 35.9%. Net of that price the order inverts:

| card | net | gross | claimed before? |
| --- | --- | --- | --- |
| **Root Access** | **+1.9** | +1.6 | **no** |
| Garbage Collection | +0.7 | +5.8 | yes |
| Privilege Escalation | −0.3 | +1.0 | no |
| **Resource Fork** | **−0.5** | **+6.2** | **yes** |
| Diagnostic Port | −0.7 | +1.4 | no |
| Packet Sniffer | −2.2 | +0.0 | no |

**One of the two cards the policy claimed is net negative on its own.**

*These figures replace a first pass that called `aos.run("Specialized")` —
which runs the whole Specialized deck, because only a name from `LEVELS`
selects a mix. Everything was measured on the wrong game. The conclusion
survived the correction and got larger; the numbers did not, so they were
re-measured before anything was committed.*

`BACKDOOR_WORTH` ships as `("fork", "garbage")`, chosen off the gross
column — and `aos.py` says above that column that those figures "were
measured with claiming free, which it is not". The caveat was written and
the policy was set from the figures anyway.

**Resource Fork is sold at its own worst price.** Its condition is
completing a Program efficiently, so it is met on exactly the Programs whose
Reward you were about to collect: the card and its bill arrive together.
Root Access keeps most of its gross because its condition and payoff sit
where the forfeited Reward was worth least.

**Every one of the four best pairs contains Root Access**, and the shipped
pair is joint fifth of fifteen:

| | | | |
| --- | --- | --- | --- |
| garbage + root **+4.5** | fork + root +3.1 | root + escalate +2.9 | root + diag +2.8 |
| root + sniff +1.9 | **fork + garbage +1.9** (was shipping) | garbage + diag +1.6 | garbage + escalate +1.4 |
| garbage + sniff +0.7 | fork + escalate −0.1 | fork + diag −0.2 | diag + escalate −0.2 |
| fork + sniff −0.6 | escalate + sniff −0.6 | diag + sniff −0.9 | |

**Every pair containing Root Access is at or above the old one.** The gap is
2.6 points, about seven standard errors at 15,000 games a cell, and both
conditions are common — Root Access met in 69% of games, Garbage Collection
in 63% — so this is a pair a player is offered and would find, which is the
standard this project sets for a policy.

**The control is that the old pair reproduces the published figure**: fork +
garbage reads 36.1% and `aosgrid.txt` publishes 36.1% at Standard, so the
other fourteen rows are read against a harness that lands on the figure of
record.

**Packet Sniffer's −2.0 is the price tag, not the card.** Its reward is the
one effect in the deck this module does not implement, so the run pays 2.4
for nothing.

**Switched, 2026-11-30, Jon's call.** `BACKDOOR_WORTH = ("garbage",
"root")`, and AoS's published Tier III column is re-measured on it:

| rung | Tier III | was | change |
| --- | --- | --- | --- |
| Easy | **54.9%** | 50.2% | +4.7 |
| Standard | **38.7%** | 36.1% | +2.6 |
| Hard | **25.0%** | 23.3% | +1.7 |
| Nobulous | **13.9%** | 13.5% | +0.4 |

Solo, Tier I and Tier II came back identical at the same 120,000 games a
cell, so `peg.py` does not move — the off column is still −4.1 / +1.9 /
−0.3 / +3.4. Standard's +2.6 is the figure `aosprice.py` predicted on a
different script at 15,000 games a cell: two passes, one number.

**And it clears an inversion nobody had raised.** Tier III at Easy read
50.2% against a Tier II of 50.5% — the campaign tier sitting *below* the one
beneath it, which is a shape no tier should have. It now reads 54.9%, and
Tier III is above Tier II at all four rungs and below its own solo cell at
all four.

`("fork", "garbage")` reproduces the old figures.

---

## 5. Text: what is long, and what is said twice

408 printed strings ranked. The set is mostly tight; the weight is
concentrated in a few places.

### The duplicated sentences

| printed | times | where |
| --- | --- | --- |
| "Claiming gives up the next Upgrade a completed Experiment earns." | **6** | every BAT Research Note |
| "Claiming gives up the next Program Reward you would claim." | **6** | every AoS Backdoor Routine |
| "…Purple first; if it holds no Purple, exhaust its weakest." | 3 | Accelerated Trials, Hypermetabolism, and Independent Funding with Blue |

**And the Backdoor Routines say one thing twice on the same card.** The
sub-head reads *"Maximum 2 Backdoor Routines claimed per game"* and the
footer reads *"Once you have claimed 2, you cannot claim more."* Those are
the same rule, eleven words apart, on all six cards.

**Done, 2026-11-30**, without moving anything off the card: the cost is what
a player weighs while deciding whether to claim, so it belongs where the
decision is. It is seven words instead of ten — *"Claiming gives up your
next earned Upgrade"* and *"Claiming gives up your next Program Reward"* —
and the Backdoor Routines' duplicated cap is gone from the footer, leaving
the sub-head above the condition. The three card sheets that changed are the
three decks whose text changed, which the byte-reproducible render confirms.

**There was precedent for moving it off the card entirely**, set in this
repository on 2026-11-12 and recorded in `build_nrj.py`:

> THE DEMAND SIDE NO LONGER REPEATS "If unresolved, flip to Demand". It
> printed that on the Demand face, where it is either already done or
> nonsense, and the flip is now one rule in `rules/nrj.html` for all four.

The claim cost is the same shape: a rule that is true of every card in the
deck, printed once per card.

### The longest cards

| words | card | what makes it long |
| --- | --- | --- |
| **58** | Independent Funding (Protocol, Tier I) | two unrelated mechanics and a line of flavour — *"The grant funds ambitious work only."* — inside the rules text. Nearly double the next longest card in the set |
| 36 | the exam Devious Opportunity footer | printed on four cards; half of it is the clause from §1 |
| 33 | Cross-Contamination (Protocol) | two mechanics, the second conditional on the first |
| 33 | BAT Experiment, "reduce the Target by 2…" | a choice, a roll, and two outcomes |
| 32 | Shared Equipment Budget (Protocol) | a setup step and a per-Experiment step |
| 32 | BAT Attack, greatest Upgrade Value | a target rule with two tie-breaks |
| 31 | Redundant Organs (Modification) | a save and an unrelated restriction |
| 30 | Accelerated Trials (Protocol) | a Target change and a dice tax |

**Four of the top eight are Tier I Experimental Protocols.** That deck is
the wordiest thing in the set by a clear margin, and it is a deck you read
once at setup and then have to remember all game.

---

## 6. What is sound

Worth saying, because an audit that only lists faults misleads.

- **271 of 273 printed effects are implemented**, and the two that are not
  are declared with reasons in the source.
- **Every NAP card is modelled** — 26 Assignments, 6 Opportunities, 6
  Setbacks, 12 Final Exams, 6 Apprentice sides, 6 Time Slot and FINF cards.
- **All 12 Final Exam restrictions** are honoured by `exam_commit` and by
  the scoring step.
- **All 18 Imposter clauses** fire in the finale, and 17 of the 18 bite
  often enough to matter; the one that does not is declared.
- **Corrupted Limitations draw evenly** — 16.3% to 17.1% against a 16.7%
  ideal over 8221 draws.
- **The AoS Program decks are evenly used** within the mix that deals them:
  Routine 20-23%, Specialized 30-36%, Unstable 52-57%.
- **Tyrant Attacks all appear** in 83-89% of games.
- **The finale is reproducible** across hash seeds, so nothing in it depends
  on set or dict ordering.

---

## Recommended order

1. **Settle §1** — implement the clause or unprint it. It is the only
   finding where a player and the model disagree about what a card does.
2. **Fix §2** — one word, and extend the rename check to the card data.
3. **Do the §5 text pass** — the two six-times clauses, the doubled claim
   cap, and Independent Funding. Nothing else in the set needs cutting.
4. ~~**Raise §4 Volatile**~~ — withdrawn. Volatile deals at Hard and
   Nobulous; the finding was the audit tool reading one rung. `audit.py`
   reports per rung now. The live §4 item is the Backdoor Routines' price.
5. **§3 when convenient** — coverage.py's inventory wants moving off the
   frozen catalog.
