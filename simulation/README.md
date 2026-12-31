# Simulation

Balance models for all four Nobulous Set games, written 2026-09-20.

```
python table.py              # the full cross-tab, 20,000 games per cell, ~3min
python table.py 4000         # quicker pass
python run_all.py            # same thing; kept as the documented entry point
python batrev.py one         # BAT AS IT SHIPS: one seeded playthrough, named cards
python batii.py              # what NRJ Tier II costs BAT, and where
python batrev.py batch       # BAT as it ships: the four-rung ladder
python bat.py                # the RETIRED printed BAT - one game on its own
```

**BAT's model of record is `batrev.py`.** `bat.py`, and therefore the BAT
column of `table.py` and of `RESULTS.txt`, models the printed game that the
scavenged-Tyrant revision replaced on 2026-11-20. See the Files table below
and the dated note over the BAT results.

`RESULTS.txt` holds the last full run.

Pure standard library. No dependencies.

## Why this exists

The win rates printed in `rules/bat.html` and quoted in `README.md` and
`HANDOFF.md` came from simulations run before this repo, and **that code was
never committed anywhere**. A search of every Claude Code transcript, the CLI
history, and a full claude.ai data export turned up nothing: the models lived
in a browser conversation and did not survive. `AGENTS.md` warns against
changing simulation-calibrated numbers, which is untenable when nothing can
re-derive them. These models replace that missing tooling.

They are **not** a reconstruction of the originals and do not reproduce their
figures. Read the fidelity notes before quoting anything here.

## Files

| file | what it models |
|---|---|
| `peg.py` | **THE ONE OWNER of the difficulty target** every other ladder is read against, with each family's provenance. Run it to see the target and the three games against it; `check_app_sync.py` pins it |
| `batpeg.py` | measures the target from BAT as it ships - the great third on the normal wake, which is the column BAT's brief names - and asserts conservation on every game. Output in `batpeg.txt` |
| `bathero.py` | the PROTOTYRANT HERO's ladder - one Rat, a seated red die and three moved dials - re-derived from `batrev.PROTO_HERO` and ASSERTED against every figure batrev's R37 and R38 blocks publish, so a comment fails on re-run rather than drifting. NOT the peg: `peg.LADDERS["BAT"]` is the SHIPPED battle, and `batpeg.py` SETS the pre-hero dials itself before it measures - it asserted them until 2026-12-03, which stopped being a guard and became a crash the day the hero shipped. Output in `bathero.txt` |
| `whylose.py` | **WHAT ACTUALLY KILLS THE PROTOTYRANT** - the great third's losses split into Health, the round limit and nothing else, and then what a round that could not break its Splice was short of, straight off `batrev.forced_why`. Written 2026-12-03 because `batrev.py` and `HANDOFF.md` had both been citing a `whylose.py` that did not exist. Output in `whylose.txt` |
| `batii.py` | **WHAT NRJ TIER II COSTS, AND WHERE IT IS CHARGED** - the -13.7 at Standard split by which of a part's FOUR readings of Value carries it, using the R40/R41 dials. R2's Experiment Target in the lab and the wall carry about half each and compound; the attack dice carry one point, and the six Modifications' own text is a credit of about +7 rather than the modelling floor it was written up as. Also re-measures the tier ladder on the peg's basis, because `batrev.tiers()` never set PROTO_HERO. Output in `batii.txt` |
| `napends.py` | what it would cost to put NAP's two END rungs on the target - the whole menu is one Setback or one Credit at each end, because six Setback cards exist and every rung must keep one. Output in `napends.txt` |
| `aosends.py` | the same question for AoS, whose only ladder dial is which ten of the thirty-two Programs a rung is dealt from. Reports the deal-again rate beside every win rate, since a mix that re-deals one setup in three is not a rung. Output in `aosends.txt` |
| `aosgrid.py` | the whole AoS grid in ONE run - four rungs x four tiers, the mean of the six Technicians, 20,000 games a Technician a cell - with the deal-again rate published beside each win rate. Replaces the two merged runs the AoS third of `RESULTS.txt` used to be, and is the file `peg.py` names for AoS. Output in `aosgrid.txt` |
| `dice.py` | the shared 20 Strong dice; face distributions taken verbatim from the playtest engines |
| `cards.py` | hero rosters and the NRJ tier modules - the axes a balance table gets asked for |
| `batrev.py` | **Build-a-Tyrant, the scavenged-Tyrant design that ships: BAT'S MODEL OF RECORD.** Experiments that graft and reclaim, the Wake-Up clock, the battle against the old Tyrant's wall |
| `bat.py` | RETIRED - the PRINTED Build-a-Tyrant that preceded the 2026-11-20 revision: Splice Phase and the old Tyrant Battle. Still the source of the transcribed card tables `check_app_sync.py` holds against `generator/build_bat.py`, and nothing else in it describes BAT any more |
| `nap.py` | Apprenticeship: the Assignment row, Demand penalties, and the SHIPPED Final Exam - the ending `rules/nap.html` stopped describing on 2026-12-30. `nap.LEVELS` and NAP's published ladder are this exam's; `startExam` is kept and reached by nothing, exactly as AoS's `startAdvanced` is |
| `napm.py` | **FINAL EXAMINATION DAY, the ending `rules/nap.html` describes since 2026-12-30** - nine examinations in a 3 x 3 grid, Credits spent as knowledge, dice swept and REC'd nine times a day, Health the only loss. Subclasses `nap.Game` and overrides ONE method, so the apprenticeship is the shipped phase and not a copy; `check()` proves it over 80 seeds. THE DAY CANNOT BE PASSED at the printed numbers - 0.0% at every rung, not one row of three completed - and recovery is the only axis that reaches the ladder. Output in `napm.txt` |
| `aos.py` | Automaton of Shale: Element allocation, Programs, cycles, Advanced |
| `aosatt.py` | **the ATTRITION FINALE, the ending `rules/aos.html` describes since 2026-12-27** - threat row, payload stack, Programs spent as fuel, Health as the second loss. Subclasses `aos.Game` and overrides ONE method, so construction is the shipped phase and not a copy; `check()` proves it. Output in `aosatt.txt` |
| `finale.py` | **the Imposter finale that ships**: the Dossier, the attention dial, the pace against the clock |
| `nrj.py` | SUPERSEDED - the nine-attempt Suspicion finale it replaced, kept because other files cite it |
| `table.py` | the cross-tab: difficulty x NRJ tier x hero card |
| `run_all.py` | thin wrapper over `table.py` |
| `healthsweep.py` | tunes the Tyrant's Health against a target ladder |
| `aoseconomy.py` | whether AoS can be given a dice economy, and what it costs |
| `sweep.py` | every game, every difficulty, every hero, every NRJ tier |
| `dicetension.py` | whether running out of dice is actually the pressure, per game |
| `audit.py` | per card: how often it reaches the table, and whether its text does anything |
| `coverage.py` | per card: is its printed effect implemented AT ALL - every claim asserted against the live modules |
| `imposter.py` | the SUPERSEDED finale's dice economy, and the diagnosis that led to rebuilding it |
| `proto/fix.py` | candidate repairs for the finale, and which of them do nothing |
| `supply.py` | whether the campaign's 18 cards can actually be banked, and whether standalone matches |
| `protocols.py` | per-Protocol tuning sweep for BAT's NRJ Tier I |
| `proto/` | HISTORY - the earlier proposed rewrite of the OLD BAT battle, kept out of the shipping model at the time; `batrev.py` settled the question it was asking - see `proto/README.md` |

Card data is transcribed from canonical sources, never retyped from memory:
Program targets and Element counts from `playtest/dist/app.js`; NAP Tasks,
Setbacks and Council Scenarios from `playtest/dist/suite.js`; Upgrade Values,
Rat statlines, Final Exams, Demand penalties and hero rosters from
`generator/build_*.py`; tier modules from `rules/nrj.html`.

## How the simulation works

Each model plays complete games, one at a time, and counts wins. No formulas
or closed-form odds - it deals the real decks, rolls the real dice and follows
each game's own round structure. 20,000 games a cell.

**The dice.** `dice.py` holds the five unit dice. Each is a d6 whose faces are
MISS (0), BASIC HIT (1 damage) or CRIT (2 damage), with one crit per color:

| | Yellow | Green | Blue | Purple | Red |
|---|---|---|---|---|---|
| quantity | 4 | 4 | 4 | 4 | 1 |
| hit sides | 2 | 3 | 4 | 5 | 6 |
| of which crits | 1 | 1 | 1 | 1 | 1 |
| miss sides | 4 | 3 | 2 | 1 | 0 |

That is the table on page 7 of `20-Strong_Rulebook.pdf`, and the five entries
in `FACES` match it exactly. 17 dice in total.

**The round**, from the core rulebook's Game Flow (pp. 10-16):

1. *Commit* dice from the pool into the active area.
2. *Roll* every unapplied die in the active area.
3. *Apply* hits to active cards.
4. Repeat 1-3 up to STR times, re-rolling everything still unapplied.
5. *Resolve*: suffer damage from undefeated cards, exhaust the dice, recover
   up to REC of them.

Each model implements this with its own game's overrides, because a deck's
rules take precedence over the general ones:

- **AoS** replaces blanket exhaustion with the printed exhaustion gradient -
  dice past Target + 1 exhaust, beating a Target by 2+ exhausts one, failing
  an element exhausts all of them, an extra STR roll exhausts that element's
  dice, and hitting a Target exactly recovers 2.
- **NAP** lets successes be *stored* on an unresolved Assignment, locking
  those dice to the card until it resolves, and adds Special Recovery, which
  returns every exhausted die of the queued color.
- **BAT** exhausts committed dice each Experiment and recovers REC; in the
  battle it recovers REC + 1 and the rest are gone for good.

**STR** is modeled as "apply every hit, re-roll the misses once", which is
optimal play of the repeat rule rather than a separate mechanic.

**The policies.** Every model plays one fixed greedy line - commit the
strongest dice, commit just enough to clear the Target, chase the nearest
objective. It does not play well, and it never plays the per-card text.

## Verification against the rulebooks

Checked 2026-09-20 against `20-Strong_Rulebook.pdf` and each game's own rules:

| check | result |
|---|---|
| die faces, all five colors | match p.7 exactly |
| 17 dice, 4 per color plus Red | match |
| crit = 2 damage but still one hit | match |
| Health below 1 loses; stats capped 1-6 | match |
| AoS exhaustion gradient | matches `rules/aos.html` |
| NAP stored progress, Special Recovery | matches `rules/nap.html` |
| NAP Demand penalties, per card | matches `build_nap.py` |
| BAT commit 6 / reroll misses / REC + 1 | matches `rules/bat.html` |
| BAT Red die ownership and hand-off | fixed this pass |
| BAT borrowing, banish risk by Upgrade count | added this pass |
| BAT Upgrade-deck reshuffle, Malfunction top-up | fixed this pass |

Six BAT rules were **found wrong and fixed** in this pass; all six had made the
game too easy. See the BAT section below.

## Calibration

The 20 Strong Community Game Stats sheet records the published titles at
**47-57%, and 53% across 955 games** (Solar Sentinels 49%, Too Many Bones 55%,
Hoplomachus 53%, Tanglewoods Red/White/Gold 47/53/57%). A finished game in this
system sits near 50%, and that is the yardstick for everything below. The BAT
ladder published in `rules/bat.html` is Specimens and Tyrant Health - 5/9, 6/10,
7/12, 8/14 - and not win rates: no rulebook prints a win rate any more, and the
five-rung `~70/63/56/49/42` this sentence used to quote was a ladder from a
rulebook that no longer publishes one, with five rungs where BAT has four.

Against that band the three games read, re-measured 2026-11-05 at 20,000 games
a cell, Easy 62.7 / 55.5 / 60.1% and Standard **53.2 / 48.8 / 51.7%**
(BAT / NAP / AoS) on the no-NRJ axis, with the finale at **48.7%**
(`finale.py`; the nine-attempt version it replaced reads 61.6% in `nrj.py`,
which still models it and is not what ships). The finale read 50.5% until
2026-11-14 and 54.8% for part of that one day, and FOUR things have happened
to it since - three that day, and one on 2026-11-16. The eighteen Imposter clauses printed on the Tier III cards were
implemented, and `finale.CLAUSES = False` restores the figure every earlier
line here was measured through. The policy grid turned out to have no WHEN
on its Research axis - all four values spent the Pool the session it was
dealt - so holding it for later was added and became the default, worth
+13.3 on a pool of flat -2s with nothing exhausted, and `res = "small"`
restores the old one. That +13.3 is a zero-dice reading and no rung sits
at zero dice now: at the Easy rung that ships, holding a flat pool LOSES
12.7 points and holding a pool of clauses gains 4.6, so reproducing the
pre-2026-11-14 model takes both controls together.
The fourth is that the model now chooses WHICH retained card to spend rather
than spending whatever came to hand (`CARD_PICK`, worth +5.0 and `"any"`
restores it), and the difficulty ladder was RE-CUT against the third the
same day and AGAIN against the fourth: it reads
**48.7 / 39.6 / 33.0 / 22.1** against aims of 50/40/30/20, where the first
cut read 51.6 / 39.4 / 27.7 / 20.4 and the morning before it
54.8 / 47.6 / 42.2 / 32.8. The sentence that stood here - "the dice dial
cannot be re-cut to make it" - was wrong: it can, because holding stops
paying once the dice come off, so the handicap takes the policy away along
with the dice. It cannot do it ALONE, though, which is what the second cut
found: the colour dice run out before the hardest aim, so the last two rungs
take a point of Health instead and read 4 and 3 where the Imposter cards
print 5. What it cost is that Easy starts tired now, twelve of sixteen
colour dice, where the rule used to be that Easy exhausts none.
`finale.py`'s header has the whole argument. All three games and the finale
are in the band at Standard on their own column - AoS since the 2026-11-05
re-pitch onto the strongest allocation line the printed rules allow, and NAP
since the model started playing the printed End-of-Day burn.

**NAP left the band on 2026-11-11** and the paragraph above is the model as
it stood on 2026-11-06. `rules/nap.html` was revised that day and five of the
edits changed rules `nap.py` implements - one row per Time Slot, a Demand
penalty that bills once and discards, REC at End of Day only, the higher
Target of two revealed Setbacks, and two printed rules the model had never
played at all. It plays all of them now; the dial block above `LEVELS` says
which and what each is worth. Both columns below are 20,000 games a cell, six
Apprentices averaged, straight off `RESULTS.txt`:

| difficulty | 2026-11-06 | 2026-11-11 | |
| --- | --- | --- | --- |
| Easy | 56.3% | 50.5% | -5.8 |
| Standard | 48.6% | **43.0%** | -5.6 |
| Hard | 38.4% | 31.8% | -6.6 |
| Nobulous | 29.4% | 24.8% | -4.6 |

Standard is 4.0 points under the 47% floor, and all six Apprentices are under
it together, so the ladder dropped rather than came apart:

| Apprentice | Easy | Standard | Hard | Nobulous |
| --- | --- | --- | --- | --- |
| Prodigy | 51.6% | 44.2% | 32.7% | 25.0% |
| Slacker | 47.9% | 40.6% | 29.4% | 22.7% |
| Technician | 52.5% | 44.8% | 34.7% | 27.6% |
| Savant | 50.6% | 42.0% | 31.4% | 23.8% |
| Opportunist | 50.1% | 42.7% | 30.2% | 23.8% |
| Lab Rat | 50.2% | 43.5% | 32.5% | 25.9% |
| spread | 4.6 | 4.2 | 5.3 | 4.9 |

The rungs sit 7.5, 11.2 and 7.0 points apart against 7.7, 10.2 and 9.0
before: the top step held, Standard to Hard steepened by a point, and Hard to
Nobulous flattened by two. The hard end of the ladder is the part that
compressed.

**Tier II took worse than the solo column shows** - -9.8 / -8.7 / -7.0 / -6.8
against solo's -5.8 / -5.6 / -6.6 / -4.6. The campaign's pressure peak was
already the weakest cell on the board and Nobulous at Tier II now reads
15.8%. That has not been looked at, and it is a separate question from the
pitch decision below, which was taken on the solo column.

**Decided 2026-11-11: the new pitch stands and `LEVELS` does not move.** NAP
is the one game in the set pitched below the 47-57% band, and that is now a
choice on the record rather than a number nobody re-read. The lever if it is
ever revisited is the Setback count - about 5 points a card at the 2026-11-06
measurement, so Standard 3 -> 2 would land near 48 - and the Credit goal is
the other half of `LEVELS` if a finer step is wanted.

**Reversed 2026-11-12, and `LEVELS` moved on both dials.** The Assignment
revision took another 5 to 7 points off - almost all of it the new Final
Exam pool, which replaced a Credit-weighted draw that two of the four owners
had been building out of the *cheapest* exams in each subject - and that put
Standard around 37%, too far under to leave. Both dials were then swept
together for the first time (`nap_ladder.py`); each had only ever been moved
against a column measured with the other held still, which is how the ladder
briefly inverted when Standard alone went to 2 Setbacks.

That sweep landed on 5/0, 6/1, 7/2, 8/4 and Standard at 52.1%. The ladder
was then stepped one Credit down and one Setback up, at Jon's ask - the same
diagonal, shifted, so each dial still moves one step a rung:

> **SUPERSEDED TWICE ON 2026-11-25, and `RESULTS.txt` now carries the
> current grid.** The ladder below is the one that shipped until the Special
> Recovery age rule landed. That rule took the Credit goals down one, to
> 3 / 4 / 5 / 6, and REC up to 3, which overpaid: Standard went to 55.4%, the
> top of the band, and played as a game that never asked for a hard decision.
> The Setback counts then went up one, to **2 / 3 / 4 / 5**, taking back the
> half of the payment that costs no printed rule. The current grid is
> `napgrid.txt`, and it is the NAP third of `RESULTS.txt`:
>
> | difficulty | goal / Setbacks | solo | Tier I | Tier II | Tier III |
> | --- | --- | --- | --- | --- | --- |
> | Easy | 3 / 2 | 64.5% | 58.8% | 46.4% | 52.0% |
> | **Standard** | **4 / 3** | **50.0%** | 48.1% | 34.2% | 41.2% |
> | Hard | 5 / 3 | 40.0% | 38.2% | 25.7% | 33.4% |
> | Nobulous | 7 / 5 | 21.8% | 20.0% | 14.1% | 20.6% |
>
> **HARD WENT 4 SETBACKS TO 3 ON 2026-11-30, AND IT IS THE SHAPE
> QUESTION CLOSING** - the last open item in `HANDOFF.md` section 10.
> Three ladder steps have two degrees of freedom, so pinning Standard
> and Nobulous left exactly one move, and BAT's shape demanded Hard at
> **38.5%, which is Hard's own target**. The nearest cell overshoots to
> 40.0% - there is none between 5/4's 35.4 and 5/3's 40.0 - so the shape
> error went **12.0 to 8.4** and not the 6.6 the arithmetic promises;
> `peg.DELIBERATE` records the miss so nobody reads +1.5 as a rung
> wanting a tenth off. The other three rungs came back byte for byte at
> the same 20,004 games. **The Setback axis now reads 2 / 3 / 3 / 5**, so
> Standard to Hard is a pure Credit step - the one cost no percentage
> shows, and the thing to watch at the table. `napshape.txt`.
>
> **NOBULOUS WENT 6 TO 7 CREDITS ON 2026-11-27 AND IT STANDS**: it was 4.5
> points too easy and it lands at +0.6. **EASY WENT 3 TO 2 THE SAME DAY AND
> CAME BACK THE SAME EVENING.** Against the `peg.py` target of that day -
> 70.5 / 50.4 / 38.5 / 21.2, which is NOT the target any more; it was
> re-placed on 2026-12-16 and NAP now reads -4.9 / +3.6 / +6.5 / +4.9
> against it - the ladder read **-6.0 / -0.4 / +1.5 / +0.6**.
 Neither Setback count has
> moved since 2026-11-25, so the sixth printed Setback card is still unspent
> and no card is reprinted. The control was exact: Easy, Standard and Hard
> came back byte for byte identical in all twelve of their cells, and so did
> all six Apprentices at Standard.
>
> **Easy's -6.0 is deliberate, and `peg.DELIBERATE` now records it** - the
> structural half of the fix, because the gap was stepped twice in one day
> for want of an entry saying so. The target is a *guide and not an
> equivalence*, as `peg.py`'s own docstring puts it, and it says least at
> Easy: an unconditional NAP rate is read against BAT's **best** third, where
> BAT's own Easy is 70.5% conditional on a good lab and 40.4% overall. NAP's
> 64.5 sits between them, the community band pins only Standard, and AoS
> reads 66.4% at Easy, so the two even families agree there within 1.9.
>
> **Why 2 Credits came back, which is the reverse of what this file said for
> six hours.** At `2/2` Easy read 72.5% solo - *nearer* the target at +2.0 -
> and its three NRJ cells came up +10.4 / +12.5 / +12.5 to 69.2 / 58.9 /
> 64.1. The campaign went flat: Tier I's bite fell to 3.3 points, and **Tier
> II held 81% of its own solo cell** where Standard holds 68%, Hard 66% and
> Nobulous 65%. At `3/2` it holds 72%, in line with the rest. A rung nearer
> the target had stopped behaving like a rung, and no column of the off table
> shows that. `3/1` was not the answer either: the Setback swap floors at
> none, so **`3/1` and `3/2` are the same rung in campaign play** and differ
> only in solo, 68.8% against 64.5%. **Read both tables, in either
> direction** - a cell nearer the target can be the worse rung, and a cell
> that moves the campaign can move it the wrong way.
>
> What is thin is the **shape margin at Nobulous**: Tier III clears its own
> solo cell by 1.1 points there, the narrowest on the board (the others are
> 12.9 / 9.1 / 5.2). And **shape is the only open question left**, with the
> level closed by hand rather than by a number: the steps are
> 14.6 / 14.6 / 13.6 against a target that steps 20.1 / 11.9 / 17.3, so NAP
> is 12.0 points from the target's shape where AoS is 11.9. Both of the cells
> refused on 2026-11-27 were better on shape than the one that ships -
> `3/1` would have been 7.7 and `2/2` was 8.8 - so that trade was taken
> knowingly.
>
> **Standard was mid-band for the first time** on this ladder, and still is.
> The sentence that stood here said that against BAT's pegged
> 63.7 / 52.8 / 37.8 / 25.8 the two ends were the closest they had been
> (+0.8 and -0.1); **that target was retired on 2026-11-26** - see
> `peg.py` - and it was Standard that landed and both ends that were out,
> the reverse of the claim it replaced.
> One Apprentice is out: Slacker reads 46.5%, 0.5 below the
> floor, where this ladder's predecessor had Opportunist 0.3 above the
> ceiling. `napharder.txt` sizes all eleven levers that were considered and
> `napladder.txt` has the five ladders; see `rules/RULES_CHANGELOG.txt` for
> the decision and for the two exam questions still open. Everything under
> this note is history.

| difficulty | goal / Setbacks | solo | Tier I | Tier II | Tier III |
| --- | --- | --- | --- | --- | --- |
| Easy | 4 / 1 | 58.1% | 47.6% | 34.9% | 43.9% |
| **Standard** | **5 / 2** | **49.0%** | 41.1% | 29.0% | 38.8% |
| Hard | 6 / 3 | 37.0% | 35.1% | 22.9% | 33.7% |
| Nobulous | 7 / 4 | 26.3% | 24.5% | 16.8% | 25.7% |

Twenty thousand games a cell, six Apprentices averaged, straight off
`RESULTS.txt`. **Standard is 49.0%** - inside the 47-57% band but near the
floor, and the hardest Standard in the set (BAT 53.2, AoS 50.7 on the same
run). What the step buys is Nobulous and the campaign: 26.3% against BAT's
pegged 25.8 is half a point out where 8/4 was 3.3 out, Tier I costs 10.5 /
7.9 / 1.9 / 1.8 instead of 21 and 2, and Tier III is below its own solo cell
at every rung rather than level with it at Nobulous. Hard is 37.0 against the
pegged 37.8, the 0.8 it already was. Both of the things the previous ladder
left open came from Easy having no Setbacks for Tier I to swap out, and every
rung now carries one. The derivation is beside `LEVELS` in `nap.py` and in
`rules/RULES_CHANGELOG.txt`.

Do not retype these. `table.py` computes the calibration verdicts from the
grids it just ran, and `RESULTS.txt` is its transcript; this paragraph is a
summary that has gone stale twice, once in the figures and once in the
conclusion drawn from them.

The figures this paragraph used to carry - AoS 71.2% at Standard, the finale at
53.1% - were from before required colours and before the Rewards were restored.
An audit on 2026-11-04 found them here, in `table.py`'s calibration footer and
in `RESULTS.txt`.

Two changes on 2026-10-28 moved NAP and AoS there, and neither was a
difficulty dial. **NAP had every printed Target raised by 1** - the 26 Task
Requests, the 6 Opportunities and the 12 Final Exam bases, with the Task
Demands deliberately left alone - which took Standard from 76.0% to 49.8%.
**AoS gained a rule**: on a Catastrophic Failure you may exhaust 2 misses on
failed Elements to negate the Health loss, which took Standard at Tier III
from 27.9% to 54.2%. The calibration block `table.py` prints carries the
reasoning for both, including why NAP's Demands did not move.

**The retune is the headline and it inverts the old conclusion.** These
models played one fixed policy, and in three of the four games it was 6 to
34 points below the best setting of its own dials - NAP most of all, because
it threw one expected success PAST each requirement when a short roll banks
its progress for free. So "the set reads low" was mostly a statement about
the player. AoS is the control: its policy was already optimal, Target + 1
being a rules cap, and it did not move. Every difficulty dial in the set was
calibrated against the old play and none has been re-pitched; see the CAVEATS
block in `RESULTS.txt`. The rulebooks no longer print win rates at all, so
that file is the only place they live.

## Results

Full run in `RESULTS.txt`. 20,000 games per cell. Tier columns are cumulative,
and are *not* difficulty levels - Tier II is the documented pressure peak and
Tier III hands tools back.

Three tables below still carry a **Brutal** row and a `published` column. Both
are historical: each of those runs was made to diagnose a specific modelling
bug against the ladder published at the time, before BAT was re-tuned onto
5/6/7/8 Specimens against 3/4/7/11 Buff HP and before Brutal was dropped so
all four games share Easy / Standard / Hard / Nobulous. The rows are left as
measured - they are the evidence for the fixes described with them, not the
current ladder. For that, see `table.py`.

### NAP - FINF dial x NRJ tier

| FINF | no NRJ | Tier I | Tier II | Tier III |
|---|---|---|---|---|
| +3 | 41.6% | 37.8% | 25.6% | 30.5% |
| +2 | 42.7% | 40.5% | 26.6% | 32.1% |
| +1 | 43.9% | 41.3% | 27.2% | 33.5% |
| **−1** *(Standard)* | **48.0%** | **44.3%** | **31.8%** | **39.8%** |
| −2 | 50.4% | 46.5% | 32.8% | 41.7% |
| −3 | 51.8% | 48.0% | 35.5% | 44.7% |

Measured 2026-10-27, 7,200 games a cell, BEFORE the policy retune later the
same day - so these cells are about 30 points low and are kept only for the
shape of the dial, which is what the section is about. The retuned Credit
goal curve, at 4 Setbacks (the count Standard carried until the 2026-11-06
re-peg took every rung down one, to 3/3/4/5), runs 76.3% at 6 Credits,
65.8% at 8, 55.6% at 10,
then 52.4 / 50.1 / 48.0% at 12 / 14 / 16: raising the goal looks like the
obvious lever for re-pitching NAP, and on its own it bottoms out near 48%.

It is not the lever that was used. The Credit goal could not put both axes in
band at any value, because the no-NRJ game leans on the Final Exam Targets
and the goal does not touch them. Raising every printed Target by 1 did, and
unlike the goal it also narrowed the per-Apprentice spread. See the
calibration block in `table.py`.

Every cell here used to read 15-19%, from before the Primary-choice policy
was corrected - it took the cheaper of the two revealed Assignments and
ignored what the card paid. The dial spans 10 points end to end and Standard
sits in the middle of it.

Tier I is close to a wash - the Following Setbacks it swaps in are harsher
per card but displace base Setbacks of similar weight. Tier II is the trough,
as designed: 4 Imposter Tasks that are Mandatory and grant no Credits remove
four Credit chances and force four clears. Tier III recovers 6-9 points, more
than the other two games get back.

These cells run above the cross-tab's NAP row (Standard 42.1%) because this
table holds the Credit goal at 6 and moves only the FINF dial, while the
cross-tab moves the goal and the Setback count together.

### BAT - difficulty x NRJ tier

> **THESE FIGURES MEASURE THE RETIRED PRINTED BATTLE.** `rules/bat.html`
> adopted the scavenged-Tyrant design on 2026-11-20 and `simulation/batrev.py`
> is BAT's model of record; everything in this section, including the two
> `####` subsections under it, describes the game that design replaced. It is
> kept as the recorded evidence for the modelling fixes measured against it.
>
> The ladder that ships is not an overall win rate. BAT is judged on thirds
> split by the Prototyrant's total graft Value at Wake-Up, because a GREAT lab
> should still be a fight and a POOR one close to hopeless - `batrev.py batch`,
> 2000 games a rung:
>
> | rung | Specimens | rounds | overall | poor lab | great lab |
> |---|---|---|---|---|---|
> | Easy | 5 | 12 | 37.8% | 14.3% | 65.0% |
> | **Standard** | 7 | 10 | 23.4% | 5.1% | **46.5%** |
> | Hard | 7 | 9 | 16.5% | 1.4% | 37.1% |
> | Nobulous | 8 | 8 | 8.9% | 0.5% | 21.6% |
>
> Difficulty is Specimens AND ROUNDS now; Prototyrant Health is a flat 12 on
> every rung and Buff HP does not exist. **Standard's great third, 46.5%, is
> the figure the design is pegged to.** The NRJ tiers against that structure,
> great-lab, 1200 games a cell, read none / I / II / III: Easy 65.5 / 60.2 /
> 56.2 / 56.2, Standard 47.5 / 45.5 / 28.0 / 28.0, Hard 36.0 / 35.0 / 20.2 /
> 20.2, Nobulous 21.8 / 17.5 / 7.8 / 7.8. Tier III equals Tier II by
> construction, because only the Research Note's price is modelled and not its
> reward, so every Tier III figure is a lower bound. `batrev.py`'s own
> docstring carries the working and the open questions; `HANDOFF.md` section
> `## 9a000000000` carries the design.

Difficulty is **Specimens added to the Upgrade deck / the Tyrant's Health**.
The track is the five Splices in random order, then the Health dial; damage
runs left to right. The current numbers are in `RESULTS.txt`.

| difficulty | Specimens | Health | no NRJ |
|---|---|---|---|
| Easy | 5 | 9 | 62.7% |
| Standard | 6 | 10 | 53.2% |
| Hard | 7 | 12 | 40.1% |
| Nobulous | 8 | 14 | 28.1% |

> The **Health** column above predates 2026-11-18, when part of the Tyrant's
> Health moved onto the Buff HP card and the core dropped to 8 / 9 / 9 / 11
> with a wall of 1 / 1 / 2 / 2. `bat.DIFFICULTY` is authoritative; the win
> rates were chosen to hold, and `price_buff_ladder.py` shows the working.

#### WARNING: these rates are measured through a bad borrow policy

**The model's borrow policy is worth 10 to 12 points, which is more than
every rule change priced in this repository put together.** It borrows
whenever the acting Rat's hand falls short of the Target and never weighs
the one-in-four chance that the borrowed die is banished for good. A policy
identical except that it declines a borrow which cannot close the gap wins
**+12.0 / +11.8 / +10.4 / +9.7** by rung, and simply never borrowing scores
the same to within noise - so essentially all of it is bad borrows declined
rather than good borrows found.

| rung | shipped | declines hopeless borrows | never borrows |
|---|---|---|---|
| Easy | 59.8% | 71.8% | 71.5% |
| Standard | 51.6% | 63.5% | 63.5% |
| Hard | 39.2% | 49.7% | 49.5% |
| Nobulous | 27.5% | 37.2% | 36.7% |

Jon's own play, reported 2026-11-18, is the second column: the Rats hold a
purple and a blue with "an occasional green or yellow for borrowing
purposes". So **Standard is pegged into a 49-54% band that the same game
reads at 63.5% once the phase is played well**, and the Splice Phase's
measured pressure was largely self-inflicted. `BORROW_POLICY` ships at
`"short_best"` because every published figure stands on it; whether to
re-baseline the band or change the policy is a design decision. See
`price_borrow.py` for the measurement, and note that it also reverses the
borrow table's own ordering: under the shipped policy every alternative
reading looks like a gift, and under a competent one all sixteen cells go
the other way.

**This paragraph is about `bat.py`, the retired module, and its
`BORROW_POLICY` — not about `batrev`'s `LAB_BORROW`, which arrived
2026-12-14 as R53 and is a different dial on a different model.** The
design decision named above was taken for `batrev` on that date: its
`borrow_for` had refused any borrow one allowed die could not close on its
own, which is nobody's play, and it now takes the best allowed die whenever
the attempt is short. `bat.py`'s `BORROW_POLICY` is untouched and every
figure in this section still stands on it. Jon's reported play in the second
column — a purple and a blue, "an occasional green or yellow for borrowing
purposes" — is the evidence that a player does borrow, and it is cited in
R53 for exactly that.

#### The battle was rewritten

The Tyrant battle this model describes is not the one in the older sections
below. Jon played the original and found it tedious, and the model agreed:
the correct play was to commit only what recovery returned, so the dice pool
was a per-round income rather than a budget. The battle ran 9.1 rounds and
ended with **7.1 of about 10 dice unspent**; its trough equalled its mean,
meaning the pool did not move at all. Committing freely was 14.5 points
WORSE than hoarding.

Five changes, measured in `proto/` and now the rules:

1. **A Splice must be met in one attack or the blow bounces.** The rule a
   Rat's Upgrades already used, applied to the Tyrant. Overflow from a broken
   Splice carries on and may break the next; nothing is ever part-damaged.
2. **A breaking Splice banishes a die of its own color** (`BREAK_BANISH`).
   Its printed effect is never used - see below for why the old aura went.
3. **A Rat's Upgrade is spent whenever it blocks**, whatever the blow.
4. **The Tyrant breaks containment after 8 rounds** (`ROUND_LIMIT`).
5. **Buff HP folded into Health**, so difficulty is one number again, and
   the 6-dice commit cap was removed after measuring that an uncapped pool
   opens nothing.

Spending now beats hoarding by **+7.2**, the fight is 7.2 rounds, and the
pool troughs at 3.0 with 36% of games dropping to two dice or fewer - ahead
of NAP's 20% on `dicetension.py`'s measure.

**The campaign rule had to move with it.** Because an Upgrade is spent to
block, a winning party ends holding a median of ZERO; only 2% of wins left
the 3 the old carry-forward rule asked for. BAT now retains from the
Upgrades held when the battle BEGAN, which 86% of wins have 3 or more of.

#### HISTORY: the leftmost-Splice aura, and why it was cut

*This section describes the battle as it was BEFORE the rewrite above. It is
kept because it is the measurement that motivated the change.*

The old track was **Buff HP, then the five Splices in random order, then the
Health dial**, and the leftmost surviving Splice supplied its printed effect
free on every Tyrant attack. Firing every round compounded: with the effects
on the win rate collapsed from 62% to 16%, with nothing usable in between.
Inert or lethal. A Splice now does nothing while it stands and banishes one
die when it breaks, which is a cost you can feel without a compounding one.

All 30 cards are encoded individually from their printed text - 16 Upgrades,
8 Specimens, 6 Modifications - as a 4-tuple of (damage added to the Tyrant's
attack, damage blocked off the Rats' attack, successes removed, Rat dice
exhausted). Of the Splices that actually reach the Tyrant in play, **51% add
damage, 38% block, and 12% are inert** (pure dice-recovery cards, which do
nothing for a Tyrant whose six dice never exhaust).

It is **off by default**. The table below is historical - it has a Brutal
row and a `published` column - and the collapse it shows was an artifact of
two model faults since fixed: the adopted +1 on Experiment Targets charged
twice, and Upgrade cards leaking out of a deck the rules make inexhaustible.
Measured now at Standard with no tier module, the effects are worth **+3.7**
(42.8% off, 46.5% on), not -52. The historical figures:

| difficulty | effects on | effects off | published |
|---|---|---|---|
| Easy | 16.1% | 68.3% | ~70% |
| Standard | 10.2% | 62.4% | ~63% |
| Hard | 7.2% | 58.9% | ~56% |
| Brutal | 6.2% | 54.5% | ~49% |
| Nobulous | 6.4% | 50.8% | ~42% |

**Both kinds of effect hurt the Rats, which is the core problem.** Attack
effects kill Rats faster; blocking effects stretch the fight out, so the
Tyrant simply gets more attacks. There is no leftmost Splice that is good news
for the player. Rats knocked out per game goes from 2.47 of 4 to 3.80 of 4.

A sensitivity probe - overriding every card with a flat bonus - shows how
narrow the margin is: +0 gives 62.2% at Standard, +1 gives 43.5%, +2 gives
5.5%. **One point of extra Tyrant damage per attack costs roughly 19 points of
win rate.** That is worth keeping regardless of whose numbers are right: BAT
sits on a knife edge about one damage point wide.

So either the printed effects are worth far less in play than their text
reads, or they are not meant to fire on every attack, or the published ladder
predates the rule. This model cannot tell which, so it reports the
effects-off column and says so rather than picking the flattering number.

**The tier row still runs the wrong way - do not use it.** See the caveat
below.

#### Rules this pass found wrong

A second read of `rules/bat.html`, after the first round of fixes below, found
three more - and these were the ones that mattered:

4. **The Red die was available every turn.** Red belongs to one Rat at a time.
   Only the active Rat may commit it, and only if it is the Rat holding it;
   after use it is set aside and placed on a **non-active** Rat at the start of
   the next turn. So it is available every *other* turn at best. The model gave
   the active Rat a free Red - the strongest die in the game, with no miss face
   - on every single Experiment.
5. **Borrowing and banishing were not modeled at all.** A Rat may borrow one
   non-Red die from another, with the allowed colors narrowing as its Upgrade
   count rises (0 Upgrades: any color, 17% banish risk; 3 Upgrades: Yellow
   only, 67%). The die is rolled by itself afterwards and a miss **banishes it
   from the game permanently**, which shrinks the shared battle pool for the
   rest of the game. Games now banish 1.4 dice on average.
6. **Deck exhaustion was wrong both ways.** Running out of Upgrades is "not a
   malfunction - reshuffle the Upgrade discard instead", but the model ended
   the Splice Phase early. And the Splicing Machine Malfunction tops the Tyrant
   up from *unused Upgrade cards*, where the model was using Specimens.

#### The first three

All three had made BAT too easy. Reading `20-Strong_Rulebook.pdf` and the
battle section of `rules/bat.html` against the code turned them up:

1. **A Rat's Upgrades had no carryover.** The rules say damage that meets an
   Upgrade's Value destroys it "and the rest carries on to the next Upgrade
   under the same test, then to Health"; only damage that can meet *no*
   remaining Upgrade stops dead. The model destroyed one Upgrade and stopped,
   so a big hit could never wipe two Upgrades or reach Health.
2. **The Tyrant drew its dice off damaged Values.** It draws dice equal to the
   highest Value among the Splices it still holds, and Value is printed -
   "damage already marked on that card does not weaken it". The model used the
   damaged remainder, so a wounded Tyrant rolled fewer dice than it should.
3. **Damage ignored the Defense-first order.** The track then ran Buff HP,
   Defense Splices, the rest, then Health. (Buff HP has since been folded
   into Health and the order is now simply the five Splices, then Health.)

All six fixes together moved Standard from 85.3% to 62.9% - onto the
published ~63%.

### HISTORY: BAT - the Tyrant dice rule

*Measured before the battle was rewritten, against the ladder published at
the time. The arrangement it settled - the Tyrant's six dice coming out of
the Rats' own supply - is still what `rules/bat.html` and the model use, so
the conclusion stands even though every number here is superseded.*

| difficulty | playtest UI | rulebook | published ladder | error |
|---|---|---|---|---|
| Easy | 66.2% | 84.3% | ~70% | −3.8 |
| Standard | 62.9% | 81.9% | ~63% | **−0.1** |
| Hard | 58.8% | 78.5% | ~56% | +2.8 |
| Brutal | 55.0% | 75.1% | ~49% | +6.0 |
| Nobulous | 50.8% | 72.6% | ~42% | +8.8 |

*playtest UI* = the Tyrant's six dice are carved out of the Rats' pool.
*rulebook* = the Tyrant keeps its own 2 Purple / 2 Blue / 1 Green / 1 Yellow
that "never exhaust", separate from the shared battle pool swept up from the
Rats - which is what `rules/bat.html` describes.

Two things follow. The gap between the arrangements is **18-22 points**, far
larger than the 6-11 first measured. And the playtest UI column now tracks the
published ladder closely at the easy end - Standard lands on it - while the
rulebook column sits 14-31 points above it everywhere. Whatever produced the
published ladder behaves like the playtest rule, not the printed one.

The residual error is all **slope**: the published ladder spans 28 points from
Easy to Nobulous and this model spans 15. Difficulty is Specimen count, so the
missing steepness is very likely the 8 Specimen abilities, plus the
frontmost-Splice effect, which grows stronger exactly as Specimens accumulate
(it fires free on every Tyrant attack and uses the card's printed Value, and
Specimens are the Value-5 cards).

### AoS - Program deck x NRJ tier

> **SUPERSEDED 2026-11-25.** The table below is the EIGHT-card AoS with a
> clean-run install rule, and is kept as the evidence for the Tier I repair
> the prose under it analyses. The ladder that ships is ten cards over four
> decks - Easy `5/2/3/0`, Standard `1/4/5/0`, Hard `0/4/4/2`, Nobulous
> `0/2/3/5` - and installing now needs at most one failed element rather
> than a clean run. It reads 66.4 / 49.7 / 38.2 / 24.6 solo, which is
> -4.1 / -0.7 / -0.3 / +3.4 against `peg.py`. `aosgrid.txt` is the whole
> grid in one run and `RESULTS.txt` carries a copy of it.
>
> **STANDARD STEPPED 2/3/5/0 TO 1/4/5/0 ON 2026-12-01, FOR SHAPE** - one
> card, a Routine out and a Specialized in - and **the ladder now sits
> exactly on its shape floor**: 11.9 to 7.5, with `peg.over_budget()`
> empty, so no AoS mix with these two ends can score better. It is the
> only one of the three families of which that is true; NAP sits 1.8
> above its own floor because the cell it wanted does not exist, and BAT
> is the target. Easy, Hard and Nobulous came back byte for byte. It also
> cut the deal-again rate from 14.0% to 6.0%.
> **It cost a Technician at the band**: Engineer reads 46.2%, 0.8 below
> the 47% floor, where it read 50.0% - the per-Technician spread widened
> rather than translating, 5.2 to 7.1. The mean is 49.7% and in band,
> which is what the band pins, and the set already carries NAP's Slacker
> 0.5 below the same floor. The rival `2/5/1/2` keeps all six in band
> and was refused: it measured 50.3% against a window ending at 50.1, so
> it misses the floor at 7.9, moves four cards, and drops Unstable from
> 5 to 1 at the rung whose character is Unstable-heavy.
> `aosshape.py` and `aosshape.txt` are the argument and the record.
>
> **THE TWO ENDS STEPPED 2026-11-27**, so that Specialized AND Unstable both
> deal at all four rungs: Easy `4/3/3/0` to `5/2/3/0` and Nobulous `0/3/3/4`
> to `0/2/3/5`. The cells that LAND on the target were refused for dealing
> no Unstable Program at all - Easy `4/6/0/0` at +0.0 and Nobulous `0/3/0/7`
> at +0.6, both re-dealing less often than the rungs they would have
> replaced - so the ends that shipped buy the class floor and pay for it in
> setup: each throws away about one setup in four, 25.7% and 25.6% against
> 16.6% and 16.8% before. Specialized is the colour carrier, and holding
> Unstable at three leaves it as the only card either end can spend.
>
> **VOLATILE REACHES TWO RUNGS** as of later the same day, and Specialized
> is no longer pinned at 3. The pin was why Volatile had existed at one
> rung only: with it fixed and Routine already 0 by Hard, the only cards a
> bottom rung had left to spend were Unstable ones, and Unstable is capped
> at the 8 printed. `aosvol.py` sweeps 101 mixes with the pin off.
> Specialized turns out not to be simply the easier card - it carries two
> required-colour dots where the other three classes carry one, so it is
> the harder card on colour supply and the easier one on Targets, and
> difficulty bottoms out around Specialized 1-2 and climbs again at 0.
> That is also what chose Nobulous: fewer Specialized means a higher
> deal-again rate against the colour floor, and `0/2/4/4` bought 1.2
> points of difficulty for 10.5 points of re-dealing.

Measured 2026-11-06, 20,000 games a cell, `ALLOC_MODE = sacrifice_short`.

| difficulty | no NRJ | Tier I | Tier II | Tier III |
|---|---|---|---|---|
| Easy 3/3/2 | 59.6% | 48.8% | 41.9% | 56.9% |
| Standard 2/3/3 | **52.0%** | **40.8%** | 33.6% | **46.6%** |
| Hard 1/3/4 | 43.3% | 32.6% | 25.5% | 38.9% |
| Nobulous 0/3/5 | 35.2% | 25.2% | 18.0% | 30.7% |

**All three tier columns rose 5-6 points on 2026-11-06 when one Tier I card
was capped**, and they had to: "I Don't Have Time for This" is 1 of 6 drawn
at setup and every tier includes that draw, so a card going 1.2% to 34.9% is
worth (34.9 - 1.2) / 6 = 5.6 points to each of them. Tier I 34.7 -> 40.8,
Tier II 28.4 -> 33.6, Tier III 40.7 -> 46.6. The three moving together by the
predicted amount, with the solo column not moving at all, is the check that
the cap is contained to the card.

**The Tier III column moved 11 points on 2026-11-06 and no AoS card
changed.** The model gave Tier III two *fungible* charges and spent every one
of them as Root Access, in any cycle; the card prints "During Advanced
Programming", and the other five Backdoor rewards did nothing at all. Each
claim now does what its card prints, so Standard goes 29.7% to 40.7%. The
figure published before that date was not a measurement of this module - it
was a measurement of part of one card. `BACKDOOR_REWARDS = False` in `aos.py`
restores the pooled model every earlier figure was measured on.

The solo, Tier I and Tier II columns are untouched by it, which is the check
that the change is contained: only Tier III grants a Routine.

The ladder names moved one rung down on 2026-11-05, when the pitch moved from
honest allocation to the strongest line the printed rules allow. The outcome
barely moved with it - Standard went 52.9% to 52.0% and Nobulous did not
budge - because a harder ladder and a stronger policy very nearly cancel. The
point of the change was not the level but what the level describes: the
figures now measure the line a player who triages actually takes. A player who
funds every element reads about 8 points lower, 44.0% at Standard.

Every earlier copy of this table is wrong twice over, and this one was too
until 2026-11-05: it was indexed Easy 5/3/0 ... Nobulous 2/3/3, the ladder
from before the 2026-11-03 retune, with figures from before required colours,
the allocation floor and the corruption exclusion. Earlier still it was
indexed by whole Program decks (Routine 43.3%, Specialized 9.3%, Unstable
2.2%) rather than by the mix. Three different axes have been called "AoS
difficulty", so match the ladder before trusting any row.

**THE LOOSE END IS THE CAMPAIGN AXIS, AND IT IS TIER I, NOT TIER III.**
Read the tiers as STEPS rather than as levels and the three games say:

| Standard | solo | -> Tier I | -> Tier II | -> Tier III | III/solo |
|---|---|---|---|---|---|
| BAT | 53.2% | -3.1 | -11.4 | **+9.2** | **90.0%** |
| NAP | 48.8% | -4.6 | -8.1 | +3.9 | 82.0% |
| AoS | 52.0% | **-11.2** | -7.2 | +13.0 | **89.6%** |

**The reference moved on 2026-11-06, and it was the bug.** BAT's 81.6% - the
figure this section called the shape the design wants, and the figure NAP's
Devious Opportunities were re-priced to match - was measured through the
pooled-token defect in BAT's own Tier III. Honest, BAT reads 90.0%, so no
game in the set now has the 81-85% shape. By rung, III/solo reads BAT 86.4 /
90.0 / 92.8 / 97.2, NAP 83.8 / 82.0 / 84.8 / 86.9, AoS 95.5 / 89.6 / 89.8 /
87.2. All three obey the rule - Tier III beats Tier II, stays under solo -
but BAT at Nobulous is 97.2%, which is flat, and NAP is now the outlier in
the other direction. **AoS also overshoots.** Its Tier I step was -17.3 until 2026-11-06, when the
card that dug the hole was capped; at -11.2 it is still the deepest of the
three. Tier III clears Tier II and stays below solo, which is BAT's rule, but
at 89.6% of its own solo column it is the *shallowest* campaign penalty of
the three, and at Easy it is 95.5% - nearly flat. That is the next thing to
look at on this axis. It is a consequence of the Tier I repair rather than of
anything Tier III does: capping one of six setup cards lifts all three tier
columns equally, because all three draw it. One upside came with it - AoS
Standard at Tier III is 46.6%, which brings the campaign column to within
0.4 of the 47-57% band for the first time.

Priced one card at a time at Standard, 6,000 games a cell, against a 51.8%
solo column, the six Nobulous Interference cards read:

| Tier I, alone in the deck | | |
|---|---|---|
| Memory Leak | 33.3% | -18.4 |
| **I Don't Have Time for This** | **34.9%** | **-16.9** |
| Works on My Machine | 36.6% | -15.2 |
| Legacy Hardware | 40.1% | -11.7 |
| Undocumented Dependencies | 40.5% | -11.3 |
| Nobulous Was Here | 51.3% | -0.5 |

This table is reproducible from the shipped model: `INTF_PICK` in `aos.py`
forces the draw, and *makes* the draw and discards it, so every cell runs the
same random stream as the games the grid averages. The version printed before
2026-11-06 came from a scratch harness that skipped the draw, which moved
each cell by about a point.

**"I Don't Have Time for This" was a 1.2% card until 2026-11-06** - not a
difficulty setting, a loss, drawn 1 game in 6 - and splitting its two clauses
said which one: begin all Programs Overheated is worth roughly nothing, and
*"when an already-Overheated Program fails, cycle it to the bottom of its
deck instead of setting it aside"* was the whole -50. The mechanism is the
interaction and it is invisible on the card. Normal escalation is stable ->
overheated -> aside; clause one starts everything at the second step, so
clause two replaced the *third* and nothing could ever leave the deck. A
Program you cannot beat comes back until it kills you. The clause that reads
as mercy was the trap.

Capping how many times one Program may return read, at Tier I: 3 -> 19.3%,
2 -> 24.3%, **1 -> 34.9%**, clause deleted -> 52.1%. Deleting puts the card
above the solo column, so it wanted capping rather than cutting.

**Applied.** The card now reads *"Begin all Programs Overheated. The first
time each already-Overheated Program fails, cycle it to the bottom of its
deck instead of setting it aside."* The cap is `RECYCLE_LIMIT` /
`RECYCLE_SCOPE` in `aos.py`, where `-1` restores the uncapped card every
figure before this date was measured on.

The wording had to choose a scope and the two are not close: *each* Program
gets one reprieve and reads 34.9%, while once per *game* reads 49.8% - which
would make the harshest-sounding card in the deck the second mildest in it.

A second thing this table says: the six Interference cards spanned 0.7 to
50.5 points before the cap and 0.5 to 18.4 after it. Five of the six now sit
between -11.3 and -18.4, which is a deck. The card left outside is now
**Nobulous Was Here at -0.5, too mild rather than too harsh** - raised, not
fixed, and the same complaint the Backdoor rewards draw below.

### NRJ - the finale

61.6% in the cross-tab and 61.7% in imposter.py's own 4,000-game pass, up
from 32.4%, after one line was added to the Imposter card: **"your REC is 3
minus the number of cards in the Suspicion row"**, with 5 starting Health
rather than 4. About 11 of those points are the 2026-10-27 policy retune
rather than the card: the finale rewards committing two expected successes
past the Target, because a failed attempt is gone for good and leaves the
Suspicion row one card taller. The tiers apply to the three games above, not to the
finale.

That was a repair, not a re-tune. `imposter.py` measured the finale on
`dicetension.py`'s scale and found no dice pressure at all - 0% of commit
decisions at two dice or fewer, 0.0% empty - because the pool collapsed to
exactly REC by the fourth attempt and sat on that floor for the remaining
five. It could not run out, so running out was never a worry. With the floor
coupled to the Suspicion row it declines 17.0 -> 3.5 -> 0.4 across the nine
attempts, and the finale leads the set on all six tension columns - 5.0 mean
against NAP's 10.9 and AoS's 13.7, and it is the only game in the set where
the pool runs out at all. An earlier pass here said five of six, reasoning
from figures that had been copied out of dicetension.py and left to go
stale; imposter.py now calls that tool instead of holding a copy.

`proto/fix.py` has the twenty-one candidates and combinations that were
measured and rejected, and the negative
result is the useful part: **nothing that leaves the recovery floor fixed can
create dice tension**, however far it moves the win rate. One candidate
banishes eight of the seventeen dice every game and reads 0% and 0.0%.

Two earlier NRJ figures were artifacts and are gone. **100%** came from
treating all 18 Research Pool cards as spendable at a flat -3, when only 9 of
the 18 reduce anything - "Candidate or damaged card" is worth 0 - and retained
values are -2 to -5 on a category match, -2 off it. **9.3%** came from REC
handing back the *weakest* exhausted dice: `commit()` filled the pile
strongest-first and recovery popped the end of it, an accident of list order
worth 21 points.

The campaign hand-off was audited separately, by running the three games
and reading what each banks: `supply.py`. Supply is sufficient everywhere,
and **standalone is a fair stand-in for a real campaign** - 61.8% against
58.7% to 61.4% across the four difficulties. Two assumptions in `build_pool`
were wrong and are fixed: a retained BAT Specimen is available on 86-96% of
wins rather than the 50% assumed, and the first AoS Advanced Program is
Stable by rule so the flat 50/50 Stable/Overheated was never reachable
(34-38% Overheated in practice).

What is still wrong is the slope. One point of starting Health is worth 19 to
41 points of win rate and one point on all 24 Targets about 32, because nine
pass/fail attempts against a small failure budget amplify any dial about
ninefold. Flattening that means grading each attempt rather than passing or
failing it. The consolation is that one number now serves as the difficulty
ladder the finale has never had: 3/4/5/6 starting Health gives 2.0%, 20.5%,
61.6%, 80.4%, with dice pressure rising along it. The retune made those
rungs WIDER, not narrower - the 4-to-5 step alone is 41 points - so they are
not shippable as a ladder without re-pitching.

## The hero axis

Every game's heroes share one statline and differ only in ability text,
which the rulebooks state outright:

- AoS - "All six begin at 2 HP / 2 STR / 3 REC and differ only in ability."
- NAP - "All six begin at 2 HP / 2 STR / 2 REC; they differ only in abilities."
- BAT - both sides of each Lab Rat print the same HP/STR/REC.

This section used to say ability text was exactly what these models omit, so
the heroes came out identical here. They are modelled now, and because the
statlines really are identical the whole spread is ability text:

| game | best | worst | spread |
|---|---|---|---|
| AoS Technicians | Debugger 54.6% | Compiler 47.1% | 7.5 |
| NAP Apprentices | Technician 49.3% | Savant 41.1% | 8.2 |
| BAT Lab Rat sides | tool_keeper 53.2% | adaptation 49.6% | 3.6 |

The NAP row was `Technician 80.8% / Prodigy 73.5%` until 2026-11-06, which
was a reading from a much earlier calibration and had Prodigy worst for the
plainest of reasons: **Prodigy had no ability.** It prints a relaxation of
the colour rule and `nap.py` enforced that rule on the COMMIT rather than on
the successes, so there was nothing to relax and `ABILITIES` mapped it to
`None` - while Prodigy was the default in `nap.run` and the Apprentice
`audit.py` audits NAP with. With `COLOR_RULE_ON_SUCCESS` in, the ability is
worth **+4.4 points**, the largest of the six, and Prodigy is mid-field.

At Standard with no tier module; the full tables are in `RESULTS.txt`, and all
twenty cards are listed in `cards.py`. BAT's axis is not a pick of one card:
all four Rats always play, so it is 16 side-combinations, and Rat abilities do
not apply in the Tyrant Battle at all - which is why its spread is the
narrowest.

**AoS's spread was 41 points this morning, and it was one card.** The
Debugger read 88.4% against five Technicians inside 47.1-54.3. The giveaway
was not the level but the slope: across Easy to Nobulous the other five lose
23.0 to 26.3 points while the Debugger lost **10.2** and still won 81% on the
rung meant to be won one time in five. Its ability was "after failing by
exactly 1 success, reroll 1 allocated die" - and a reroll only pays when you
are short by exactly 1, so the ability grew with the difficulty it was
supposed to be graded by and cancelled it. Picking the Debugger was not a
choice of how to play but a choice to switch the ladder off, which is a worse
problem than a card being strong: the ladder is the only thing the campaign
axis has to say.

This only became visible on 2026-11-05, when two model defects that had been
hiding each other were fixed. The model forced the Debugger to spend its extra
STR roll before Debug could fire, which understated it at 68.0%; it also made
the Architect dismantle its own allocation, understating that card by 15
points. One card too strong and one too weak cancelled in the six-Technician
mean, so the published AoS figures looked settled while both were wrong.

**The fix was a different ability, not a smaller one.** Metering the reroll
does work - once per cycle and once in Advanced Programming reads 62.7% on a
25.5-point slope - but it buys a second cadence clause and still leaves the
card 8.4 clear of the roster, because the trigger is the problem and the
frequency is only a brake on it. Debug now reads **"Once per Program, before
rolling an element, swap 1 of its dice for a die from your available pool"**:
one clause, no cadence, and a payout that does not depend on having missed.
It reads **54.6%** on a **24.0** slope, 0.3 above the Architect, and adding it
to the other five widens the roster spread from 7.2 to **7.5** - a sixth card
that distorts nothing. `link` (carry a surplus success onward) is the same
disease from another angle and reads slope 16.5; the full candidate table is
in `RESULTS.txt` and every variant is still in `aos.py`.

## Fidelity

What every model implements: exact die faces, printed Targets, the dice economy
(commit, exhaust, recover), STR rerolls, HP and failure tracking, and each
game's win condition.

**The BAT tier row reads correctly now.** It used to run backwards: the tier
modules made BAT *easier*, contradicting the intent that Tier II is the
pressure peak. That was a model fault, not a design one, and it took three
fixes - the Tyrant Attack deck, the Protocol die-borrowing clauses, and
tier effects that REPLACE base cards instead of adding to them. Tier II is
now the trough in every BAT column, matching AoS and NAP.

What remains unmodelled is **per-card text**. **Do not trust this block or
any other prose about coverage — run `coverage.py`.** It holds the same list
as a set of predicates over the live modules and exits non-zero when one of
them stops being true, which is the only form of this claim that has ever
stayed correct. Four coverage comments in the models were stale on
2026-11-06, `audit.py` carried two of them in its own report, and several
claims in this very block have been wrong before, including a run of five
that all said BAT content was omitted after it had been implemented.

As of 2026-11-08: **2 of 255 printed card faces have no modelled effect, in
2 of the 30 decks** - down from 68 in 13 when the audit of 2026-11-06 was
written. Both are printed rewards that pay in INFORMATION, in models with no
decision for the information to change: BAT's Diagnostic Trial and AoS's
Packet Sniffer. Modelling either would mean inventing a decision the game
does not offer. The third was NAP's Neural Response Screening, and it was a
different kind of gap - its Crit clause was Assignment language on a card
with no completion step, so there was nothing to model until the card said
something an exam can mean. It was reworded on 2026-11-08 and went in with
the rewording, which also makes NAP's column the first measured with all
twelve exam restrictions. HANDOFF.md section 10 and the bottom of
RESULTS.txt carry the argument, what was fixed, and the four things that
were raised rather than fixed - including the re-peg NAP now needs, since
enforcing the colour rule on SUCCESSES rather than on the commit costs about
5 points and is what the cards print.

- **BAT** - 19 of the 20 Experiment effects are implemented. The exception
  is Diagnostic Trial, which buys a look at the next Experiment; the policy
  has no lookahead to spend it on. The 16 Upgrade abilities, all 7 Tyrant
  Attacks, both Modification sides and the Protocol borrowing clauses are
  modelled. The frontmost Splice has no effect *by rule* - on the Tyrant a
  Splice is only its Value - so that is a design decision, not a gap.
- **BAT Research Notes** - the claim conditions are all modelled, but a
  claim goes into one pooled counter that is spent on two of the six printed
  rewards. Four printed rewards do nothing. This is the live limit on BAT's
  Tier III column: Notes are claimed 4.3 times a game and buy very little.
- **NAP** - Apprentice abilities, the 26 Request effects, Opportunity effects
  and subject-icon wilds. Player-favorable on net, so NAP reads low. The
  printed Demand penalties, Setback blocking and the Final Exam *are*
  implemented.
- **AoS** - Technician abilities and the 6 Limitations.
- **NRJ** - 1 of the 24 Scenario effects, down from 18. Across the Chamber
  buys a look at the next Scenario and the policy has no lookahead to spend
  it on. The six clauses that restrict WHICH dice may contribute were the
  last block added. `imposter.py` measures what they do: three of them block
  the majority of the attempts they appear in and the set is worth -1.9
  points, because a blocked attempt was already lost and being blocked saves
  the dice it would have wasted. One of the six - the Yellow ban - blocks
  0%, because a pool recovered strongest-first holds no Yellow to bar.

**Policy sensitivity is large.** Each model plays one fixed greedy policy. NRJ
measured the size of this: rationing the Research Pool evenly across the nine
attempts scored 3.4%, and spending it to close whichever Targets it could reach
scored 9.2% - with no change to the rules being modeled. Single figures here
are policy-dependent, so prefer the *shape* of a column to its level.

## If you find the original simulations

They would be worth keeping beside these. Two questions they could settle:
whether the published ~63% Standard reflects card effects this model omits,
and whether the current BAT dice rule was ever simulated at all.
