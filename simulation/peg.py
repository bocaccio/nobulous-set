# -*- coding: utf-8 -*-
"""THE ONE OWNER of the difficulty target the three games are tuned against.

    python peg.py        # the target, every family against it, provenance

WHY THIS FILE EXISTS. From 2026-11-12 to 2026-11-26 the target was the four
numbers 63.7 / 52.8 / 37.8 / 25.8, typed by hand into eight files and
described in most of them as "the pegged ladder in rules/bat.html, the one
ladder in the set aimed at the community band on purpose". THREE SEPARATE
THINGS ABOUT THAT SENTENCE WERE FALSE AT THE SAME TIME.

  rules/bat.html PRINTS NO PERCENTAGE AT ALL. Not that one, not any: the
  file contains zero "%" characters and always has. Four files cited a
  rulebook for a figure no rulebook has ever carried.

  NO BAT RUN EVER PRODUCED THOSE FOUR NUMBERS TOGETHER. It is a composite
  of four cells from four configurations, assembled by hand:

    Easy      63.7  supply.txt's BANKING table, whose Standard reads 56.1
    Standard  52.8  batrev_batch.txt, GRAFT_REVEAL 2, DECKS 12/13/14/15
    Hard      37.8  batrev.py's lab-quality table, and its attrition run
    Nobulous  25.8  the HP sweep's deck-15 / HP-9 cell, which batrev.py's
                    own docstring warns to "read as DECK SIZE ONLY"

  CARD_MANIFEST.txt attributed the same four numbers to a THIRD scheme
  again - "Easy 5/9, Standard 6/10, Hard 7/12, Nobulous 8/14... at 3000
  games" - so the composite had been carried across at least three
  difficulty schemes without being re-measured once.

  AND IT WAS THE WRONG COLUMN. On 2026-11-20 BAT adopted the
  scavenged-Tyrant design and its BRIEF changed with it. HANDOFF.md says so
  in as many words: "Standard's great third, 46.5%, is the figure the
  design is pegged to... Do not read the overall column against the old
  band: that band was set for an overall win rate and this ladder is not
  one." BAT is judged on its games split into thirds by the Prototyrant's
  total graft Value at Wake-Up, because a GREAT lab should still be a fight
  and a POOR one close to hopeless. Its OVERALL column is about 23% at
  Standard, which is not a figure anything should be pegged to - and NAP
  and AoS spent six days pegged to a stale reading of exactly that column.

NOTHING CAUGHT ANY OF IT BECAUSE NOTHING WAS ASKED TO. There was no owner
and no check: eight copies of a number cannot disagree with each other.
check_app_sync.py now pins this file, and the predicate is that every
ladder's four figures must be FINDABLE IN THE OUTPUT FILE IT NAMES. A
comment cannot satisfy that and neither can a rename.

-----------------------------------------------------------------------
WHAT THE TARGET IS
-----------------------------------------------------------------------

THE ANCHOR IS THE BAND, and it is the only part that was never in doubt:
the 20 Strong community's own reported win rate, 47-57%, mean 53.0%. It is
external to this repository, so it cannot go stale when a model changes -
which is exactly the property the composite lacked.

THE LADDER IS BAT'S, re-measured 2026-11-26 on the column BAT's brief
names: the GREAT third, on the games where the old Tyrant woke NORMALLY.
Jon pegs difficulty mostly to the normal wake (2026-11-26), and the early
wake is 4-5% of games and wins almost none of them at the top two rungs.

MIND WHAT THE SAMPLES MEAN, because the two grids do not agree on it.
NAP's 20,004 is the TOTAL for a cell - napgrid.py divides it by the six
Apprentices - and AoS's 20,000 is PER TECHNICIAN, so an AoS cell is 120,000
games and a NAP cell is 20,004. Both files used to say "20,000 games a cell"
about samples six times apart.

MIND WHAT KIND OF NUMBER IT IS. BAT's great third is a CONDITIONAL win rate
- given a good lab - while NAP's and AoS's columns are unconditional. They
are not the same quantity and this file does not pretend they are. The
great third is used because it is the figure BAT's own design is pegged to
and the only BAT column with a band-sized value in it; comparing the other
two games' overall columns against it is the closest the set can get, and
the gap it reports is a guide and not an equivalence.

AND IT NEEDS THE BIG SAMPLE. A third of the games is a third of the
sample, so the great third at 20,000 games a rung is about 6,700 games a
cell. The 2,000-game pilot of the same measurement read 71.6 / 47.8 / 35.6
/ 24.1 against the 70.5 / 50.4 / 38.5 / 21.2 below - up to 3 points out.
Do not re-peg off a quick run.
"""
import io
import os
import sys

LEVELS = ("Easy", "Standard", "Hard", "Nobulous")

# THE EXTERNAL ANCHOR. Not measured here and not ours to move.
BAND = (47.0, 57.0)
BAND_MEAN = 53.0

# Which family's ladder is the target, and WHICH COLUMN OF IT - because
# getting the column wrong is the mistake this file was written to end.
PEG_FAMILY = "BAT"
PEG_COLUMN = "great third, normal wake"
# ...measured through the PRE-HERO battle. See the note on LADDERS["BAT"]:
# the hero shipped on 2026-12-03 and the target deliberately did not move.

# THE TARGET IS BAT'S PRE-HERO BATTLE, AND THAT IS NOW A DECISION RATHER
# THAN A FACT. The hero shipped on 2026-12-03 - the Lab Rats leave at the
# Wake-Up, the Prototyrant fights alone, Red is seated at the battle pool -
# and BAT's LIVE ladder is no longer the four figures below. It is
# bathero.py's PLACED_MEAN, 73.3 / 53.0 / 38.9 / 20.9 since 2026-12-03,
# which sits |off| 1.5 from them. It was 73.7 / 52.8 / 39.3 / 19.3 at |off|
# 2.1 until the Tyrant Attack deck was repointed at the dice pool and the
# Wake-Up recovery went back to 4 - see batrev R39 and simulation/whylose.py
# for why five of those seven cards were pushing a resource that ends 0.0%
# of games at the bottom two rungs.
#   THE TARGET DID NOT MOVE WITH IT, by Jon's call of 2026-12-02. That
# decision - batpay.py's search, refused - was argued by holding the hero
# against the families that SHIPPED, all three at |off| 2.1:
#     shipped NAP   2.1      shipped AoS   2.1      hero BAT   2.1
# Re-pegging to the hero would make BAT 0.0 by construction and put NAP at
# 3.8 and AoS at 4.2, re-opening two families that are each on or near their
# own shape floor. The refusal rests on the target staying still, so it does.
#   AND IT STILL DOES AT |off| 1.5, which is the first time BAT has sat
# INSIDE the standard its own target set rather than on it. That is not a
# reason to re-peg either: the 1.5 was not bought by tuning a dial towards
# peg.HOUSE - batpay.py's search for exactly that was refused on
# 2026-12-02 and stays refused - it is where BAT landed once a deck that
# was pointed at Health got pointed at the dice pool instead. The gap NAP
# and AoS still carry is the SET's gap and nothing here has measured it
# again.
#   SO THE FOUR BELOW ARE A TARGET, NOT A CURRENT MEASUREMENT, and the file
# that reproduces them says so in its own dials: batpeg.py SETS
# PROTO_HERO=False and PROTO_FACE=None before it measures, which is why
# batrev's dial survives the hero shipping instead of being deleted into it.
# Re-measuring BAT will NOT reproduce this row, and is not meant to.
#   IT ASSERTED THOSE TWO UNTIL 2026-12-03 AND THAT WAS NOT THE SAME THING.
# The assert was a guard while the hero defaulted off; the moment it shipped,
# batpeg.py crashed on its own first screenful and this row had no runnable
# reproducer for as long as it took somebody to run it. The six dials it
# still asserts have no shipped-on counterpart and stay asserts.
#
# figures, the output file they must be findable in, how they were measured
LADDERS = {
    # RE-PLACED 2026-12-16 BY JON'S CALL, which is the decision every note
    # above this line says was still open. It was 70.5 / 50.4 / 38.5 / 21.2
    # and its provenance is STILL simulation/batpeg.txt, untouched, because
    # nothing else can produce that row and overwriting it would have been
    # the one unrecoverable half of this change. The new row has a file of
    # its own beside it.
    #   WHAT IS IN THE MOVE, and the two parts are not the same kind of
    # thing. Only ABOUT 1.05 POINTS OF IT WAS BOUGHT by the two rules; the
    # other ~2.3 is DRIFT the repository already knew about and had not
    # re-pegged through. The control is simulation/batpeg_r55.txt's own
    # pair: 70.3 / 48.1 / 35.2 / 17.9 with both dials put back, against
    # 69.6 / 46.6 / 34.7 / 16.4 with them on - same harness, same 20,000
    # games a rung, same seed, so -0.7 / -1.5 / -0.5 / -1.5.
    #   AND THAT CORRECTS THE FIGURES THE RULES WERE ADOPTED ON. Measured
    # apart at 9,000 games a rung they read 1.3 (third tier) and 1.1 (bag),
    # which summed to 2.4 and looked additive; measured TOGETHER against a
    # matched control at 20,000 they cost 1.05 between them - less than
    # either looked worth alone. The 9,000-game deltas were inside their own
    # noise and both were high. Do not quote 1.3 or 1.1 as a cost; quote
    # 1.05 for the pair, and do not split it, because nothing here measured
    # the halves at a sample that could tell them apart.

    #   AND THIS RE-OPENS NAP AND AOS, exactly as the 2026-12-02 refusal
    # predicted it would. Both were placed against the old row at |off| 2.1
    # and 2.05; against this one they are far outside the 2.1 bar, and
    # neither has been re-measured or re-tuned. That is not a bug in this
    # row - it is the set's gap, which the old target was holding still
    # rather than closing. The next call is whether NAP and AoS come down
    # to BAT or BAT goes back up to them; until one of those happens, the
    # two families' |off| figures in this file are HONEST and FAILING, and
    # that is the point of re-placing rather than freezing.
    #   AND THIS ROW IS A COMMIT_MARGIN 0.0 MEASUREMENT OF A MODEL THAT NOW
    # RUNS AT 0.5. batrev's pass threshold moved on 2026-12-17 - it is the
    # dial that decides whether the Rats swing while expecting to fall short
    # of the Target, and 0.0 was globally too timid. Re-measured through the
    # same command, sample and seed in simulation/batpeg_margin.txt, BAT
    # reads 71.0 / 48.1 / 36.2 / 17.7: a FLAT +1.4 / +1.5 / +1.5 / +1.3.
    #   THE ROW IS LEFT ALONE DELIBERATELY. Re-placing the target is a
    # design call and it is Jon's, as the 2026-12-16 one was; so until it is
    # made, BAT'S OWN |off| OF ZERO IS TRUE BY CONSTRUCTION AND NOT BY
    # MEASUREMENT - the peg family is the one family whose figure this file
    # cannot show drifting, and it has drifted 1.4 points.
    #   WHICH WAY IT WOULD GO IS UNUSUAL: BAT is the LOW family at three of
    # the four rungs, so raising it IMPROVES both others. Projected by hand
    # from those rows, AoS goes 4.48 -> 3.75 and NAP 4.98 -> 4.25 on mean
    # |off|, both still failing the 2.1 bar, Easy worse and the other three
    # rungs better for each. That is the 'tune BAT up rather than bring the
    # other two down' option RESULTS.txt names, arrived at by policy rather
    # than by design - which is the thing to be careful about, not a reason
    # to refuse it.
    "BAT": ((71.0, 48.1, 36.2, 17.7), "simulation/batpeg_margin.txt",
            "20,000 games a rung, seed 20, great third on the normal wake, "
            "PROTO_HERO off - the pre-hero battle, re-placed 2026-12-17 "
            "through batrev's corrected pass threshold, with the R55 "
            "borrow tier and available-dice bag still in it"),

    # HARD STEPPED 35.4 -> 40.0 ON 2026-11-30, the shape question
    # closing: 5 Cr / 4 Sb became 5 Cr / 3 Sb. See nap.LEVELS and
    # simulation/napshape.txt. Easy, Standard and Nobulous came back
    # byte for byte at the same sample, which is the control.
    #   AND EVERY CELL MOVED ON 2026-12-10 WITHOUT THE LADDER MOVING,
    # which is why there is no control run for this row. The colour
    # rule's gate now lifts on stored progress (nap.STORED_WAIVES_COLOR,
    # rules/nap.html, simulation/napgrid.txt); the four cells are the
    # same 3/2, 4/3, 5/3 and 7/5, played through a changed rule. False
    # on that dial reproduces the previous row exactly.
    #   READ THE TWO MEASURES APART HERE, because they moved opposite
    # ways. Level got WORSE - mean |off| 2.1 -> 2.6, Standard -0.4 ->
    # +1.4 and Hard +1.5 -> +3.1, while Easy improved -6.0 -> -4.8.
    # Shape error rose 8.4 -> 10.0 and the floor FELL 6.6 -> 5.8, the
    # span having widened 42.7 -> 43.5 toward BAT's 49.3: a longer
    # ladder is cheaper to shape and this one did not take the discount.
    # RE-MEASURED 2026-12-10, THE SECOND TIME THAT DAY: FINF left the
    # game. The morning's colour-rule change had put this ladder out at
    # Standard (+1.4) and left mean |off| at 2.57; taking the second dial
    # out brought it back without touching a Credit goal or a Setback
    # count. STANDARD IS -0.2 AND NOBULOUS +0.1, and mean |off| is 2.20.
    #   SO THE RE-PEG THAT WAS OPEN THIS MORNING IS CLOSED, and nothing
    # was chosen to close it. Standard and Hard were out by +1.4 and
    # +3.1; they read -0.2 and +2.7 now because a dial came off the game
    # for its own reasons. Easy's -5.8 and Hard's +2.7 are the two old
    # deliberate gaps and they are what is left.
    #   IT COST SHAPE, which is the trade and it is worth naming: error
    # 10.0 -> 11.1 and the budget overrun on the last step 2.1 -> 2.6,
    # while the floor barely moved (5.8 -> 5.9). The steps are
    # 14.5 / 9.0 / 19.9 against the target's 20.1 / 11.9 / 17.3 - the
    # middle step flattened and the bottom one stretched.
    "NAP": ((64.7, 50.2, 41.2, 21.3), "simulation/napgrid.txt",
            "20,004 games a cell TOTAL - 3,334 an Apprentice - overall"),
    # STANDARD STEPPED 52.3 -> 49.7 ON 2026-12-01, the shape question
    # closing for the second family: the Program mix went 2/3/5/0 ->
    # 1/4/5/0, one Routine out and one Specialized in. See aos.LEVELS
    # and simulation/aosshape.txt. Easy, Hard and Nobulous came back
    # byte for byte in all twelve of their cells, and so did all six
    # Technicians at the OLD mix, which is the control.
    #   THAT LADDER WAS ON ITS SHAPE FLOOR AND THIS ONE IS NOT, which
    # is the one thing to read carefully here, because the raw error
    # got BETTER while the standing got worse. The fronts went flat and
    # the finale went to two forgiven elements on 2026-12-09 (see
    # aosgrid.txt and rules/RULES_CHANGELOG.txt); every cell moved.
    # shape_error fell 7.5 -> 6.7 and the FLOOR fell further, 7.5 ->
    # 6.1, because the span widened 41.8 -> 43.2 and a longer ladder
    # can reach a better shape. So over_budget() is no longer empty:
    # the middle step is 12.2 against 11.9, 0.3 over. AoS sits 0.6
    # above its floor, NAP 1.8 above its own, and BAT is the target -
    # so NO family is on its floor now. Anything that still says AoS
    # is, is stale.
    #   ON LEVEL IT IMPROVED, mean |off| 2.12 -> 1.85, and the ENGINEER
    # CAME BACK INTO BAND at 47.3% against the 47% floor where the
    # 2026-12-01 step had left it at 46.2%. All six Technicians are in
    # band for the first time since that step. BOTH OF THOSE WERE
    # OVERTAKEN ON 2026-12-15 by the entry below this one: the figures
    # here are the six-Assembly offer's and aos.OFFER_SIZE = 6 is what
    # reproduces them.
    #   FIVE ASSEMBLIES OFFERED, 2026-12-15, and the two middle rungs are
    # the only solo cells that moved: Easy and Nobulous came back at 68.1
    # and 24.9 byte for byte at the same seed and sample, which is the
    # control this run carries and the thing that says where the offer
    # binds. The span is therefore unchanged and so is shape_floor.
    #   IT IMPROVES ON BOTH READINGS. mean |off| 1.85 -> 1.63 and
    # shape_error 6.70 -> 6.50 against a floor still at 6.10, so AoS sits
    # 0.40 above its floor where it sat 0.60, and over_budget()'s middle
    # step is 0.2 over the allowed 11.9 where it was 0.3.
    #   AND IT COST THE ENGINEER THE BAND AGAIN. 46.6% against the 47%
    # floor, 0.4 below, where 2026-12-09 had just brought it back to
    # 47.3%; the spread widened 6.9 -> 7.5 rather than translating. The
    # band pins the MEAN, which is 50.7% and inside it. This is the
    # THIRD live out-of-band number in the set, with NAP's Slacker 0.5
    # below and it is the smallest of them.
    #   NINE DISTINCT ASSEMBLY FRONTS, 2026-12-15, and the figures above
    # are superseded by the ones below. Every Assembly BACK was re-coloured
    # so that no two Assemblies read the same front and all six colour
    # pairs appear; no Target and no element count moved. The whole of the
    # change is which two colours each back asks for.
    #   READ THIS ROW AS A RE-MEASUREMENT AND NOT AS A MOVE. The change was
    # measured BEFORE it shipped at eight seeds and 96,000 games an arm:
    # Standard came back -0.44 +/- 0.32 against a colour-rotation CONTROL
    # of +0.24 +/- 0.31, both indistinguishable from zero, which is what
    # aos.py's comment argues from first principles - the dice pool carries
    # four of every colour, LIMITATIONS carries one per colour, and
    # choose_trio never reads a back. This grid is ONE seed. Its Standard
    # moved +0.2, the opposite sign to that point estimate and a fifth of
    # its standard error. Nothing here says the deck got easier or harder.
    # The row is published because the row has to be the deck that ships.
    #   ON LEVEL IT GAVE BACK WHAT THE OFFER CUT BOUGHT: mean |off| 1.63 ->
    # 1.82, off now -2.6 / +0.5 / +0.5 / +3.7. That is 0.19 of mean |off|
    # against a bar of 2.1, and it is the same size as the cells' own
    # resolution.
    #   AND AoS IS ON ITS SHAPE FLOOR AGAIN, which is the one figure here
    # worth a second look - shape_error 6.50 -> 6.30 against a floor that
    # ROSE 6.10 -> 6.30, so over_budget() is EMPTY for the first time since
    # 2026-12-09 and the middle step is 11.9 against the allowed 11.9.
    # IT IS THREE COINCIDENT 0.2s AND NOT AN ACHIEVEMENT: Easy fell 0.2,
    # which narrowed the span 43.2 -> 43.0, which raised the floor 0.2 onto
    # an error that fell 0.2. A different seed can take it straight back.
    # Do not spend anything to keep it.
    #   WHICH MAKES THE 2026-12-09 PARAGRAPH ABOVE STALE IN ITS LAST LINE -
    # "anything that still says AoS is on its floor is stale" was true for
    # six days and is now false. That is what these blocks are dated for;
    # the standing is computed by over_budget() and never read off prose.
    #   THE ENGINEER DID NOT MOVE AT ALL, 46.6% both times, still 0.4 below
    # the 47% floor and still the smallest of the set's three live
    # out-of-band numbers. The spread is 7.5 both times. architect 53.5,
    # debugger 54.1, optimizer 51.0, engineer 46.6, operator 51.6, compiler
    # 48.7; the mean is 50.9% and the band pins the mean.
    #   WHAT IT ACTUALLY COST IS NOT IN THIS ROW. A player who reads the
    # Advanced colors line and dodges the long backs gains 1.76 points at
    # Standard where the old deck's look-alike fronts let them gain 0.76 -
    # see simulation/aosgrid.txt. The published ladder is measured with the
    # BLIND choose_trio, as every AoS row here always has been, so this row
    # describes a first game and not a fifth.
    #   SIX BUILD PAIRINGS, 2026-12-15, and the figures above are
    # superseded by the ones below. The FRONT side was re-paired the same
    # day as the backs and is a different kind of change: two cards moved,
    # the Articulated Arm from Purple-Green to Green-Yellow and the
    # Traction Module from Blue-Yellow to Purple-Blue, so that all six
    # pairings of two colours are now some Assembly's Build design.
    #   THIS ROW IS A RE-MEASUREMENT AND THE BACKS' ROW WAS NOT. Build
    # colours FEED the model - choose_trio reads build_slots and every
    # Program install is a colour match - where a back's colours are
    # invisible to it. So the backs' grid could only confirm an argument
    # from first principles and this grid could genuinely have moved.
    #   IT CAME BACK FLAT. 67.9 / 50.9 / 39.0 / 24.9 -> 68.0 / 50.8 / 39.1
    # / 24.8, every rung within 0.1, which at 120,000 games a cell is the
    # resolution and not a result. mean |off| 1.82 -> 1.78, off now -2.5 /
    # +0.4 / +0.6 / +3.6. The gate measure predicted this before the build:
    # aosbuild's dead-deal rate at Standard is 0.29% for this assignment
    # against 0.28% for the shipped one.
    #   DO NOT READ "FREE" AS A PROPERTY OF SIX PAIRINGS. The sweep found a
    # FOUR-pairing layout that deals 2.25% dead at Standard, eight times
    # the shipped rate, and a six-pairing one that deals 0.28%. Which two
    # pairings get doubled decides it; how many pairings exist does not.
    # See generator/aos.py for the table and do not interpolate in it.
    #   AND THE FLOOR MOVED WITH THE SPAN AGAIN, which is the one line of
    # the paragraph above worth rewriting. shape_error 6.30 -> 6.10 against
    # a floor that FELL 6.30 -> 6.10, over_budget() still empty. Easy +0.1
    # and Nobulous -0.1 widened the span 43.0 -> 43.2 and the floor
    # followed it down.
    #   "THREE COINCIDENT 0.2s" UNDERSTATES IT: it is not coincidence at
    # all. shape_floor()'s own docstring carries the identity - summed
    # absolute error equals the span shortfall EXACTLY when no step
    # exceeds its target step - so while over_budget() is empty,
    # shape_error IS the floor by arithmetic and tracks the span alone.
    # BEING ON THE FLOOR IS THE SAME STATEMENT AS over_budget() BEING
    # EMPTY. Do not report them as two facts, and do not read a falling
    # shape_error as shape improving while that list is empty; it means
    # the ladder got longer at the ends.
    #   THE ENGINEER IS STILL THE SET'S SMALLEST OUT-OF-BAND NUMBER, 46.5%
    # against the 47% floor, 0.5 below where it was 0.4. The spread is 7.5
    # for the third reading running. architect 53.5, debugger 54.0,
    # optimizer 50.5, engineer 46.5, operator 51.9, compiler 48.6; the mean
    # is 50.8% and the band pins the mean.
    #   WHAT THIS CHANGE COST IS NOT ON LEVEL EITHER. Six pairings over
    # nine cards leaves at least three fronts worn by a single Assembly -
    # 2+2+2+1+1+1 is the best split - so the Balance Gyro, the Articulated
    # Arm and the Traction Module each name their own card to a player who
    # has learnt the set. That is the arithmetic minimum and not a choice,
    # and it costs an experienced player nothing further: since the backs
    # were re-coloured all eight base fronts already named their card.
    # A REQUIRED-COLOUR SHORTFALL FAILS THE WHOLE STAGE, 2026-12-15, and
    # this row is a BUG FIX rather than a design change - the rulebook has
    # always printed it. rules/aos.html on the finale: "Every element
    # carries a required color ... If you cannot supply one, lose 1 Health
    # as usual and EVERY ELEMENT IN THAT STAGE COUNTS AS FAILED." The model
    # returned a flat 1 from that branch whatever deck it was in, which is
    # right for an ordinary Program and wrong for a finale stage, and it
    # fires on 3.57% of them. See FINALE_REQ_FAILS_STAGE in aos.py; set it
    # False to reproduce any AoS figure published before this date.
    #   SO EVERY AoS LADDER BEFORE TODAY WAS OPTIMISTIC, by 1.7 at Easy,
    # 1.0 at Standard, 0.9 at Hard and 0.5 at Nobulous. Not by much, and
    # for a reason worth writing down: a shortfall already costs 1 Health
    # out of a starting 2 and already spends one of the two failures the
    # finale forgives, so the games it mis-scored were overwhelmingly lost
    # either way. The mis-scoring was real and concentrated almost entirely
    # on games that were going to lose.
    #   IT COST THIS ROW MOST OF ITS HEADROOM. |off| 1.78 -> 2.05 against a
    # bar of 2.1, so AoS now clears it by five hundredths. shape 6.10 ->
    # 7.30 with the floor rising to meet it, so the family is still ON its
    # floor and over_budget() is still empty - Easy falling 1.7 against
    # Nobulous's 0.5 shortened the span 43.2 -> 42.0, and a shorter span IS
    # a higher floor. Standard 49.8% stays in band.
    #   AND IT NEARLY COST AoS ITS PLACE as the tighter of the two shipped
    # families: 2.05 against NAP's 2.20, a margin of 0.15 where it was 0.42
    # this morning. batrev.py's refusal is written against AoS as the
    # tighter one, and that sentence now rests on 0.15.
    #   DATED 2026-12-15 THROUGHOUT, WHICH IS WHEN THE BUG WAS FOUND AND
    # FIXED AND WHEN THIS GRID WAS STARTED; it ran 4,704s and finished after
    # midnight, so git will date the commit 2026-12-16. The other dates in
    # this block are the day of the change, as everywhere else in the file.
    #   MEASURED AT 120,000 GAMES A CELL, forecast at 72,000
    # first: the forecast said 66.2 / 49.9 / 38.2 / 24.5 and the grid says
    # 66.3 / 49.8 / 38.2 / 24.3. A SINGLE CELL SAID THE OPPOSITE - one
    # Technician at one seed over 3,000 games read +0.10, the wrong sign,
    # and very nearly closed this as harmless. Rank with a cheap sweep;
    # never place with one.
    "AoS": ((66.3, 49.8, 38.2, 24.3), "simulation/aosgrid.txt",
            "20,000 games a TECHNICIAN a cell - six of them, so 120,000 "
            "games - overall"),
}

# BAT's OVERALL column, recorded so that the two can never be confused
# again - and asserted to differ from the pegged column, because the whole
# failure was one being read as the other.
# RE-MEASURED WITH THE TARGET, 2026-12-16: it was (40.4, 23.3, 15.4, 7.6).
BAT_OVERALL = (41.0, 21.9, 13.8, 5.9)


# AND ONE LADDER IN THE SET IS DELIBERATELY NOT PEGGED HERE, recorded so
# that nobody applies HOUSE or BAND to it by reflex. The Imposter finale
# aims at a ladder of its own, because a finale is replayed on its own and
# the band was set for a campaign game. It is NOT in LADDERS: everything
# there is printed against HOUSE and off() would be misleading for this
# one. Asked against BAT it scores 22.7 with a floor of 22.7, which says
# nothing about the finale and everything about its span - 26.6 where
# BAT's is 49.3.
#   aim, measured, where the measurement lives, how, and why not HOUSE.
UNPEGGED = {
    "NRJ finale": ((50.0, 40.0, 30.0, 20.0), (48.7, 39.6, 33.0, 22.1),
                   "simulation/finale.txt",
                   "6,000 games x 5 seeds = 30,000 a cell, finale.py "
                   "section 8",
                   "a finale is replayed on its own, so it is allowed to "
                   "be a harder thing than a campaign game"),
}

# RUNGS WHERE A GAP IS DELIBERATE, and the reason it is. The target is a
# GUIDE AND NOT AN EQUIVALENCE - see the docstring - and it says least at
# EASY, where an unconditional rate is read against BAT's BEST third and
# the community band says nothing at all. So a family may sit well below
# the target there on purpose, and without an entry here nothing records
# that it did. NAP'S EASY RUNG WAS STEPPED TWICE IN ONE DAY FOR WANT OF
# THIS TABLE: the gap read as a defect both times, because a bare -6.0 in
# a printout looks like one.
DELIBERATE = {
    ("NAP", "Easy"): "Jon's call, 2026-11-27: 64.5% is the right solo feel "
                     "for Easy, and this is the rung the target says least "
                     "about. Stepped to 2/2 (+2.0) earlier the same day and "
                     "reverted the same evening - the campaign went flat. "
                     "THE RUNG MOVED TWICE ON 2026-12-10 AND NOBODY CHOSE "
                     "EITHER MOVE: the colour rule's gate lifting on stored "
                     "progress took it 64.5 -> 65.7, and FINF leaving the "
                     "game took it back to 64.7, so the gap was -5.8, then "
                     "-4.9 when the target was re-placed on 2026-12-16, and is "
                     "-6.3 since it was re-placed again on 2026-12-17 through "
                     "batrev's corrected pass threshold. THE "
                     "DECISION IS UNCHANGED through both - the call was "
                     "about the feel of this rung, not about its distance "
                     "from a target this rung says least about, and 64.7 is "
                     "within a rounding of the 64.5 it was made at.",
    ("NAP", "Hard"): "THE OVERSHOOT IS THE BOARD AND NOT A CHOICE OF LEVEL, "
                     "2026-11-30. This rung was moved for SHAPE, not level - "
                     "BAT's shape with Standard and Nobulous pinned demands "
                     "38.5%, which is Hard's own target - and the nearest "
                     "cell the two dials can build overshoots it. 5 Cr / 4 Sb "
                     "reads 35.4% and 5 Cr / 3 Sb reads 40.0%; THERE IS "
                     "NOTHING BETWEEN THEM. +1.5 is the smaller miss, so do "
                     "not read it as a rung wanting a tenth off: it wants a "
                     "cell this game does not have. simulation/napshape.txt. "
                     "BOTH CELL FIGURES PREDATE 2026-12-10, when this rung "
                     "moved twice and nobody chose either move: the colour "
                     "rule took 5 Cr / 3 Sb to 41.6% and FINF leaving the "
                     "game took it to 41.2%, so the overshoot was +2.7 and "
                     "was +6.5 when the target was re-placed on 2026-12-16 and "
                     "is +5.0 since the 2026-12-17 re-placement lifted the "
                     "target 1.4 points at every rung "
                     "- "
                     "against the +1.5 this note was written about. IT IS NOT THE "
                     "SET'S WORST CELL, and this note said it was: AoS Nobulous "
                     "is +6.6 and NAP Easy -6.3 against this rung's +5.0. THAT "
                     "SENTENCE WAS ALREADY WRONG BEFORE 2026-12-17 - AoS Nobulous "
                     "was +7.9 against the 2026-12-16 target where this rung was "
                     "+6.5 - so it is corrected here, not caused here. THE "
                     "ARGUMENT IS UNTOUCHED - there is still nothing "
                     "between 35.4 and 41.2 - and the re-peg that was open "
                     "that morning closed without a decision, and the one "
                     "re-opened on 2026-12-16 closed WITH one: Jon adopted "
                     "two measured rules and re-placed the target through "
                     "them, so this overshoot was 6.5, and it is 5.0 since the "
                     "2026-12-17 re-placement. NAP has not "
                     "been re-measured against it. BUT 5 Cr / "

                     "4 Sb HAS NOT BEEN RE-MEASURED WITHOUT FINF: 35.4 is "
                     "a FINF figure, so the lower cell's distance is not "
                     "known to a tenth today. simulation/napgrid.txt.",
    ("AoS", "Easy"): "THE CLASS FLOOR REFUSED THE CELL THAT LANDS, "
                     "2026-11-27. Jon's ruling is that Specialized AND "
                     "Unstable deal at all four rungs; 4/6/0/0 reads +0.0 "
                     "- dead on - and deals no Unstable Program at all, so "
                     "it was refused and 5/2/3/0 ships at -4.1. BOTH FIGURES ARE "
                     "THE 2026-11-27 PAIR, measured against each other the "
                     "day the ruling was made; this rung reads -4.7 today "
                     "- it read -4.2, then -3.3 when the target was re-placed "
                     "on 2026-12-16 and the RUNG did not move, the peg coming "
                     "down to it, and -4.7 since 2026-12-17 took the peg back "
                     "UP past where it started: three targets, and this rung "
                     "has not moved once - "
                     "and the refused cell has not been re-measured since, so "
                     "do not read the gap between them off two dates. "
                     "Recorded "
                     "here on 2026-12-01, when the shape question closed "
                     "and these two ends became the family's only "
                     "remaining gaps. simulation/aosclass.txt.",
    ("AoS", "Nobulous"): "THE SAME RULING, the same day: 0/3/0/7 reads "
                     "+0.6 and deals no Unstable Program, so 0/2/3/5 "
                     "ships at +3.4 - again the 2026-11-27 pair, and this "
                     "rung reads +6.6 today, where it read +3.1 against the "
                     "target before 2026-12-16 and +7.9 against that one: "
                     "this end is the one a re-placement moves most, because "
                     "the peg moves and this rung sits above it either way. BOTH ENDS TOGETHER ARE WHY AoS HAS A "
                     "SHAPE FLOOR AT ALL rather than 0 - they set the "
                     "span short of the target's 53.3 - 49.3 until 2026-12-16, "
                     "and this sentence did not follow it then - and "
                     "shape_floor() is exactly that shortfall. THIS NOTE "
                     "HAS CARRIED FOUR DIFFERENT FLOORS AND NOW CARRIES "
                     "NONE: it said 7.5 at a span of 41.8, then 6.1 at "
                     "43.2 from 2026-12-09, then 6.3 at 43.0 and then 6.1 "
                     "at 43.2 again, both on 2026-12-15, and whether the "
                     "ladder SITS on it has been true, false and true "
                     "again across those runs. "
                     "over_budget() returns that standing and this "
                     "sentence no longer asserts it - every run that "
                     "moves an END moves the floor, and both ends are "
                     "exactly what this note is about. These two ends "
                     "are still the only AoS numbers left to argue "
                     "about, and the argument is still the class floor "
                     "and not the mix; simulation/aosgrid.txt.",
}

# DERIVED, NEVER TYPED. This is the structural half of the fix: there is
# nothing here for a hand to copy out of step.
HOUSE = dict(zip(LEVELS, LADDERS[PEG_FAMILY][0]))


def house_tuple():
    """The target in LEVELS order, for callers that want a row."""
    return tuple(HOUSE[lvl] for lvl in LEVELS)


def off(figures):
    """A family's ladder against the target, in LEVELS order."""
    return tuple(f - HOUSE[lvl] for f, lvl in zip(figures, LEVELS))


def ladder_steps(figures):
    """The three gaps between rungs - the SHAPE, as against the level.

    Worth printing beside the target because the two ends are chased on it.
    BAT's great third steps 22.9 / 11.9 / 18.5, and its rungs are set by the
    ROUND LIMIT (12/10/9/8) - a round is not worth the same at every rung,
    so the ladder it hands the other two to copy is an irregular one.
      THAT ROW WAS 20.1 / 11.9 / 17.3 HERE UNTIL 2026-12-17 and had been
    wrong since 2026-12-16: the re-placement that day moved the target and
    nothing recomputed this line, which is the standing hazard of typing a
    derived figure into prose. The 2026-12-17 re-placement barely touched
    it - 23.0 / 11.9 / 18.3 to 22.9 / 11.9 / 18.5 - because a FLAT lift of
    1.4 points at every rung preserves the span, and the span is what the
    steps sum to. SO THAT RE-PLACEMENT IS A PURE LEVEL MOVE: mean |off|
    improved for both families (AoS 4.48 -> 3.75, NAP 4.98 -> 4.25) while
    their shape floors moved a tenth (AoS 11.20 -> 11.30, NAP 9.80 ->
    9.90). The 2026-12-16 one moved both at once, which is why its
    consequences were harder to read.
    Pegging a LEVEL to it is a different proposition from pegging a SHAPE
    to it.
      BOTH TUNED FAMILIES HAVE NOW BEEN ASKED WHICH THE SET WANTS, and both
    answered by moving one rung: NAP's Hard on 2026-11-30 (12.0 -> 8.4) and
    AoS's Standard on 2026-12-01 (11.9 -> 7.5). Both were nearly even
    ladders where the target is not, and both now step unevenly after it.
    WHERE EACH SITS AGAINST ITS OWN FLOOR IS COMPUTED, NOT TYPED HERE -
    over_budget() answers it and shape_floor() below explains it; see
    simulation/napshape.py and aosshape.py. This sentence used to assert
    it, and it was wrong from 2026-12-09, when AoS left its floor, to
    2026-12-15, when AoS landed back on it. Six days of a standing claim
    about a quantity one line of arithmetic returns.
      NO STEP LIST IS TYPED HERE ANY MORE, which is the point. It used to
    carry NAP's and AoS's and they were last wrong on 2026-11-27, when they
    described ladders two steps old - a stale step list in the docstring of
    the function that computes step lists. `python peg.py` prints the live
    ones under every family.
    """
    return tuple(a - b for a, b in zip(figures, figures[1:]))


def _target(target):
    """The step list to measure a shape against: HOUSE unless one is named.

    ONLY THE FINALE NAMES ONE. It is pegged to its own 50/40/30/20 and not
    to BAT - see UNPEGGED above - so the three functions below take a
    target rather than being copied into nrjshape.py with a different
    constant. The default is None rather than house_tuple() so that HOUSE
    is read when the function RUNS and never frozen at import time.
    """
    return ladder_steps(house_tuple() if target is None else tuple(target))


def shape_error(figures, target=None):
    """How far a ladder's three steps are from the target's, summed.

    The SHAPE measure, as against off() which is the LEVEL one. Lives here
    rather than in napshape.py, aosshape.py and nrjshape.py because all
    three compute it, and a second copy of an arithmetic that reads
    peg.LADDERS is the same failure mode as a second copy of the ladder.
    `target` defaults to HOUSE; the finale passes its own aim.
    """
    return sum(abs(a - b) for a, b in
               zip(ladder_steps(figures), _target(target)))


def shape_floor(figures, target=None):
    """The best shape_error any ladder with THESE TWO ENDS can reach.

    THIS IS WHY A FAMILY CAN BE OUT OF SHAPE WITH NOTHING LEFT TO SPEND,
    and it is one line of arithmetic. The three steps sum to the SPAN -
    Easy minus Nobulous - so against a target with a wider span they are
    short by (target span - span) in total however they are arranged.
    Summed absolute error is at least that shortfall, with equality
    exactly when no step exceeds its own target step. So:

      * a ladder shorter than the target has a shape error it cannot beat
        without moving an END, and
      * the floor is a PLATEAU, not a point - every arrangement with each
        step at or under its target step scores the same.

    IT EXPLAINS A FIGURE THAT WAS ALREADY PUBLISHED. napshape.py's
    arithmetic promised NAP 6.6 if Hard stepped and the move measured 8.4,
    which read as the surface overshooting a cell - and it was that, but
    6.6 is ALSO exactly NAP's floor by this formula. The promise was never
    "the shape error after this move"; it was "the best this span allows",
    which no single move was obliged to reach. Nobody noticed because
    nothing computed the floor until AoS was asked the same question on
    2026-11-30 and its answer turned out to be the floor itself.

    AND IT SETTLES A QUESTION BY MAKING IT EMPTY, 2026-12-01. Asked
    against HOUSE, the NRJ finale scores 22.7 and its floor is 22.7 - the
    whole of it is the span gap, 26.6 against 49.3 - so there is no move
    in that reading at all and the figure is not a defect. Against the aim
    the finale is actually pegged to, it scores 5.2 with a floor of 3.4.
    A SHAPE ERROR IS ONLY EVER A STATEMENT ABOUT A PAIR, ladder and
    target, which is why `target` is a parameter and not a constant.
    """
    return max(0.0, sum(_target(target))
               - (figures[0] - figures[-1]))


def over_budget(figures, tol=0.05, target=None):
    """Which steps exceed their own target step, and by how much.

    The whole of the distance from shape_floor(): a ladder is on its floor
    when this is empty. Printing it is usually more useful than printing
    the error, because it says WHICH step to argue about - AoS's 4.4 points
    of available improvement are entirely its middle step, and no part of
    the first or third.
    """
    return [(i, s - t) for i, (s, t)
            in enumerate(zip(ladder_steps(figures), _target(target)))
            if s - t > tol]


def in_band(pct):
    """Where one win rate sits against the community band."""
    lo, hi = BAND
    if pct < lo:
        return "%.1f below" % (lo - pct)
    if pct > hi:
        return "%.1f above" % (pct - hi)
    return "in band"


def noise_band(n, sigma=3.0):
    """How far two sampled win rates of n games each may differ on noise.

    HERE BECAUSE TWO HARNESSES NEEDED IT AND NEITHER SHOULD OWN IT. napm.py
    and aosatt.py both assert the campaign's rule that a tier must never
    make its own game easier, and both had to answer "is this gap real?".
    A guard that answers it with a FIXED number is wrong at every sample
    size but one - napm.py's first version used a flat 2.0 points and
    reported an inversion on its first run that did not reproduce (+4.7 at
    600 games a cell, +2.0 at 2400 on the same seed, -2.5 on another).

    Worst case p = 0.5, two cells, treated as INDEPENDENT even where they
    share a stream. That is deliberately conservative: a shared stream
    cancels some of the noise and there is no general way to say how much,
    and a guard that fires on noise is a guard that gets ignored - which is
    how audit_pnp.py got to twelve standing complaints.

    IT CATCHES GROSS INVERSIONS ONLY, and that limit belongs in the open.
    At 600 games the band is 8.7 points, so batrev.py's own historical +1.0
    would pass it. batrev.py's tiers() is a human reading a table, and a
    human who sees a consistent tilt across several arms is doing something
    no per-cell test can do. The printed tables are not redundant with the
    assertions.
    """
    return sigma * (2 ** 0.5) * (0.5 / max(1.0, float(n) ** 0.5)) * 100.0


def provenance():
    """Every ladder's figures must be findable in the file it names.

    This is what check_app_sync.py asserts, and it is the reason a stale
    figure cannot hide here: re-measure and the output file changes, so
    the claim fails until the claim is updated too.
    """
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bad = []
    for fam, lvl in sorted(DELIBERATE):
        if fam not in LADDERS:
            bad.append("DELIBERATE names family %s, which has no ladder"
                       % fam)
        if lvl not in LEVELS:
            bad.append("DELIBERATE names rung %s, which is not a level"
                       % lvl)
    checkable = [(n, f, r) for n, (f, r, _h) in LADDERS.items()]
    # THE UNPEGGED LADDERS ARE CHECKED ON THEIR MEASURED FIGURES, not on
    # their aims: an aim is a decision and belongs here, a measurement is
    # a reading and belongs in the file that took it.
    checkable += [(n, m, r) for n, (_a, m, r, _h, _w) in UNPEGGED.items()]
    for name, figs, rel in sorted(checkable):
        path = os.path.join(root, rel.replace("/", os.sep))
        if not os.path.exists(path):
            bad.append("%s: %s is missing" % (name, rel))
            continue
        with io.open(path, encoding="utf-8", errors="replace") as f:
            src = f.read()
        missing = [("%.1f" % v) for v in figs if ("%.1f" % v) not in src]
        if missing:
            bad.append("%s: %s does not contain %s"
                       % (name, rel, ", ".join(missing)))
    return bad


def main():
    print("THE TARGET - %s's %s, owned here." % (PEG_FAMILY, PEG_COLUMN))
    print("The community band is %.0f-%.0f%%, mean %.1f%%, and it is what "
          "the target" % (BAND[0], BAND[1], BAND_MEAN))
    print("is anchored on. Standard is in it; the hard end is outside it on "
          "purpose.")
    print("")
    print("%-8s %7s %8s %7s %8s   %s"
          % ("", "Easy", "Standard", "Hard", "Nobulous", "measured in"))
    print("-" * 78)
    for name in (PEG_FAMILY,) + tuple(n for n in sorted(LADDERS)
                                      if n != PEG_FAMILY):
        figs, rel, how = LADDERS[name]
        tag = name + (" *" if name == PEG_FAMILY else "  ")
        print("%-8s %6.1f%% %7.1f%% %6.1f%% %7.1f%%   %s"
              % ((tag,) + figs + (rel,)))
        if name != PEG_FAMILY:
            print("%-8s %+6.1f  %+7.1f  %+6.1f  %+7.1f    %s"
                  % (("",) + off(figs) + (how,)))
        else:
            print("%-8s %-33s %s" % ("", "the target itself", how))
        print("%-8s steps of %4.1f / %4.1f / %4.1f"
              % (("",) + ladder_steps(figs)))
    print("")
    print("* the target. BAT's OVERALL column, which is NOT it, reads "
          "%s" % " / ".join("%.1f" % v for v in BAT_OVERALL))
    print("  - 23.7 points under the band at Standard. Read the great third "
          "against")
    print("  the band and the overall column against nothing: the band was "
          "set for")
    print("  an overall rate, but not for a game split into thirds.")
    print("")
    if DELIBERATE:
        print("DELIBERATE GAPS - a number below is not a defect:")
        for fam, lvl in sorted(DELIBERATE):
            print("  %s %s, %+.1f: %s"
                  % (fam, lvl, off(LADDERS[fam][0])[LEVELS.index(lvl)],
                     DELIBERATE[(fam, lvl)]))
        print("")
    if UNPEGGED:
        print("NOT PEGGED HERE - and the band does not apply to these:")
        for name in sorted(UNPEGGED):
            aim, got, rel, how, why = UNPEGGED[name]
            print("  %s aims at %s, measured in %s"
                  % (name, " / ".join("%.0f%%" % v for v in aim), rel))
            print("    reads    %s      %s"
                  % (" / ".join("%.1f%%" % v for v in got), how))
            print("    off      %s"
                  % " / ".join("%+.1f" % (g - a) for g, a in zip(got, aim)))
            print("    steps of %4.1f / %4.1f / %4.1f  against its own "
                  "%4.1f / %4.1f / %4.1f"
                  % (ladder_steps(got) + ladder_steps(aim)))
            print("    shape %.1f, floor %.1f, over budget %s"
                  % (shape_error(got, aim), shape_floor(got, aim),
                     [(i, round(d, 1))
                      for i, d in over_budget(got, target=aim)] or "none"))
            print("    asked against HOUSE instead: shape %.1f, floor "
                  "%.1f - the whole of it is the span, so there is no "
                  "move in that reading"
                  % (shape_error(got), shape_floor(got)))
            print("    why not HOUSE: %s" % why)
        print("")
    print("Standard against the band: " + ", ".join(
        "%s %.1f%% (%s)" % (n, LADDERS[n][0][1], in_band(LADDERS[n][0][1]))
        for n in (PEG_FAMILY,) + tuple(sorted(set(LADDERS) - {PEG_FAMILY}))))
    bad = provenance()
    print("")
    if bad:
        print("PROVENANCE BROKEN:")
        for b in bad:
            print("  " + b)
        return 1
    print("Provenance checked: every figure above was found in the file it "
          "names.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
