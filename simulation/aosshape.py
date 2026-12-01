# -*- coding: utf-8 -*-
"""DOES AoS WANT BAT'S SHAPE AS WELL AS BAT'S LEVEL?  YES, AND IT SHIPPED.

    python aosshape.py            # 400 games a Technician on the surface
    python aosshape.py 800        # slower, tighter

ANSWERED AND SHIPPED ON 2026-12-01: STANDARD'S PROGRAM MIX WENT 2/3/5/0 ->
1/4/5/0, one card, a Routine out and a Specialized in.  Standard reads
49.7% where it read 52.3%, and

    THE LADDER NOW SITS EXACTLY ON THE FLOOR THIS FILE DERIVED - 7.5,
    with peg.over_budget() EMPTY, so no AoS mix with these two ends can
    score better and there is nothing left here to spend.

Easy, Hard and Nobulous did not move and came back byte for byte.  The
whole run of record is simulation/aosgrid.txt and the decision narrative
is aosshape.txt; peg.LADDERS["AoS"] carries the figures.

IT COST A TECHNICIAN AT THE BAND, which none of the arithmetic below could
see coming: ENGINEER READS 46.2%, 0.8 BELOW THE 47% FLOOR, where it read
50.0% before.  The per-Technician spread WIDENED rather than translating -
5.2 to 7.1 - so the cost was not extrapolable from the mean and had to be
measured.  The band pins the MEAN, which is 49.7% and inside it.  The
rival 2/5/1/2 keeps all six in band and was refused anyway: it measured
50.3% against a window ending at 50.1, so it MISSES THE FLOOR at 7.9, it
moves four cards, and it would drop Unstable from 5 to 1 at the rung whose
character is Unstable-heavy while giving Standard as much Volatile as
Hard.  That overshoot was predicted here before it was measured, because
the cell stood on the window's top edge.

EVERYTHING BELOW IS THE ARGUMENT AS IT STOOD WHEN THE QUESTION WAS OPEN,
and it is kept because the floor and the budget are why the answer is one
sentence instead of a search.  Where it says AoS "sits at 11.9" or has
"4.4 points available", that was the ladder named BEFORE in the constants.

THE SAME QUESTION NAP ANSWERED ON 2026-11-30, PUT TO THE OTHER TUNED
FAMILY.  simulation/napshape.py closed it for NAP - Hard went 5 Cr / 4 Sb
to 5 Cr / 3 Sb and the shape error came down 12.0 to 8.4 - and HANDOFF.md
section 10 has carried "AoS has still not been asked" ever since.  This
file asks it.  The target is simulation/peg.py, BAT's great third on the
normal wake, and peg.py owns every figure here.

IT IS A DIFFERENT QUESTION FOR AoS AND THE ARITHMETIC IS WHY.  NAP has two
scalar dials, so its three ladder steps have two degrees of freedom and
pinning two rungs fixes the other two: one move, one cell, one answer.
AoS'S ONLY LADDER DIAL IS COMPOSITION - which ten of the thirty-two
printed Programs a rung is dealt from, eight per class - so there is no
arithmetic that hands back a cell.  What the arithmetic hands back here is
a FLOOR and a BUDGET.

THE FLOOR.  The shape error this file minimises is the summed distance
between a ladder's three steps and the target's, and the three steps add
up to the SPAN - the distance from Easy to Nobulous.  AoS's span is 41.8
points against the target's 49.3, so the steps are 7.5 points short in
total however they are arranged, and

    NO AoS LADDER WITH THESE TWO ENDS CAN SCORE BETTER THAN 7.5.

That bound is reached by any ladder whose every step is at or under its
target step, which makes the floor a PLATEAU rather than a point - and it
is the whole reason this is answerable without a search over four rungs.
AoS sits at 11.9, so 4.4 points are available and not a tenth more.

AND THE ENDS ARE NOT FREE, which is what makes the floor a floor.  Easy
and Nobulous are the nearest cells that carry every class, under Jon's
ruling of 2026-11-27 that Specialized and Unstable must appear at all four
rungs - check_app_sync.py pins it.  The cells that would widen the span
are exactly the ones that ruling refused: aosends.py found Easy 4/6/0/0 at
+0.0 and Nobulous 0/3/0/7 at +0.6, both dealing no Unstable at all.  So
the span is a decision already taken, and this file takes it as given.

THE BUDGET, AND IT IS THE RESULT.  Of AoS's three steps only ONE breaks
its target step, and it is the middle one: 14.1 where the target allows
11.9.  The first step is 14.1 against 20.1 and the third 13.6 against
17.3, both comfortably under.  So the entire 4.4 points is one statement:

    AoS'S TWO MIDDLE RUNGS ARE 2.2 POINTS TOO FAR APART.

Nothing else about the ladder's shape is wrong.  Not the ends, not the
first step, not the third.

WHICH LEAVES THREE WAYS TO SPEND IT, and they are not equally priced.
Narrow the gap by moving Standard DOWN, Hard UP, or both; window() derives
the interval each route needs, and the two single-rung routes come out
very differently:

    STANDARD DOWN is nearly free and the top of its window is an
    improvement on both axes.  The window runs 46.3% to 50.1% - its top is
    2.2 points below where Standard ships - and Standard currently reads
    +1.9 against its own target of 50.4%, so a cell at the TOP of the
    window reads -0.3 and is nearer the target than the rung that ships.
    THE BAND CLIPS THE BOTTOM OF IT, by 0.7: the community band is 47-57%
    and the window's floor is 46.3%, so the usable interval is 47.0% to
    50.1%.  That matters because the band is the only part of the target
    external to this repository and Standard is the rung it pins, and
    because the bottom of the window is NOT an improvement in level - a
    cell at 47.0% is -3.4 where the shipped rung is +1.9.  So this route
    wants the top of its window specifically, not any cell in it.
    HARD UP COSTS LEVEL.  Its window is roughly 40.4% to 41.9% and Hard's
    own target is 38.5%, where it currently lands at -0.3.  Every cell in
    that window is +1.9 or worse.  This is the mirror of NAP, where shape
    and level wanted the same thing at the only rung either could move.

So the honest form of the question for AoS is not "does the set want BAT's
shape" but "WILL THE SET TAKE A SLIGHTLY HARDER STANDARD", and that is a
question about the band rung, which is the one rung a percentage can
actually settle.

WHAT THIS FILE DOES NOT DO IS SHIP A MIX.  It derives the floor and the
budget, searches the legal mixes for cells inside each window, and
measures whichever ladder it can build - all four tiers, six Technicians -
so the alternative can be played rather than argued about.  The decision
is Jon's and the shape error is not the only thing on the board: see the
deal-again column, which is a constraint and not a footnote.

THE CONSTRAINTS ON A CANDIDATE MIX, all of them printed rules or recorded
rulings rather than taste:
  * ten cards, no class above the eight printed (aosends.legal)
  * at least one Specialized and one Unstable - Jon, 2026-11-27
  * ROUTINE NON-INCREASING AND VOLATILE NON-DECREASING along the ladder.
    The shipped ladder runs 5/2/0/0 Routine and 0/0/2/5 Volatile, so a
    harder rung may not be dealt more of the easiest class or less of the
    hardest.  Without this a noisy surface offers a middle rung built out
    of the far rung's cards, because a win rate does not know which
    direction the deck went.
  * no mix another rung already ships: two rungs dealt the identical ten
    cards is one rung with two names, however near the figure it lands.
  * deal-again no worse than the rung already has.  COLOR_FLOOR re-deals
    any setup leaving a colour on fewer than two Programs, and Specialized
    carries two required-colour dots where the others carry one, so
    difficulty is NON-MONOTONIC in Specialized and every mix that buys
    difficulty by cutting it buys re-deals too.  Standard ships at 14.1%
    and Hard at 7.8%; both ends already throw away a setup in four, which
    was the price of the class floor, and nothing here should add to it.

THE SAMPLES, AND AoS'S SURFACE IS WORSE THAN NAP'S.  aosends.py warns in
its own docstring that at 1500 games a Technician it read 65.5 and 23.5 on
two mixes the published run reads 66.4 and 24.6 - a point each, in
OPPOSITE directions.  The published sample is 20,000 games a TECHNICIAN,
120,000 a cell, six times NAP's per-cell sample.  Worse, the six
Technicians span 5.2 points at Standard (50.0 to 55.1), so a SINGLE
Technician is not a surface here at all whatever its sample: it can sit
2.8 points off the mean, which is more than the whole 2.2-point budget.
Everything below is therefore the mean of all six, cheaply on the surface
and properly on the ladder, and NO FIGURE FROM THIS FILE SHOULD BE
PUBLISHED - it locates cells.  aosgrid.py measures what ships.

AND A SHAPE ERROR IS WORSE OFF ON A CHEAP SAMPLE THAN A WIN RATE IS,
which the 2026-11-30 run found out the hard way and confirm() exists to
answer.  The surface measured the SHIPPED ladder at 1.4 points under
peg.py at Easy - ordinary at that sample - but the shape error is
computed from the SPAN, so a span 1.4 wrong moves the FLOOR with it: the
surface put AoS's floor at 8.3 against the real 7.5 and its error at
14.8 against 11.9.  Every shape figure a surface prints is therefore
against a ladder that is not the shipped one, while the whole budget
being argued over is 2.2 points.  So the surface's own shape numbers are
not comparable to peg's, only to each other, and placing a candidate is
a separate job from locating it: `python aosshape.py confirm 4000
0/7/2/1 ...` measures the shipped rungs and the named candidates
TOGETHER at one tighter sample, with the four published cells as the
control.

AND THE SURFACE'S ERRORS ARE CORRELATED ACROSS MIXES, which is the part
that actually bit and is not a sampling-size problem at all.  aos.run
takes seed=20 and builds `random.Random(seed)` fresh every call, so
EVERY MIX AT A GIVEN SAMPLE IS PLAYED AGAINST THE IDENTICAL RANDOM
STREAM.  That is a good property for comparing two mixes - the
comparison is paired, so a difference is far less noisy than either
level - and a trap for asking whether a mix sits inside an ABSOLUTE
window, because one lucky stream shifts the whole shortlist the same
way.  Measured 2026-11-30 at 400 games a Technician, re-running four
mixes under seeds 20, 21 and 22:

    mix        seed 20  seed 21  seed 22
    2/3/5/0      52.5     52.1     54.3
    0/7/2/1      49.8     51.2     51.3
    1/5/4/0      50.5     51.0     52.3
    0/5/3/2      40.2     41.1     39.5

Three of the four move +1.8 / +1.5 / +1.8 together from seed 20 to 22,
and ONE MIX SPANS 1.5 TO 2.2 POINTS ACROSS THREE SEEDS ON ITS OWN.  So
the surface's resolution here is about two points and the budget being
spent is 2.2.  THE WINDOW TEST IS THE ONE QUESTION THIS SAMPLE CANNOT
ANSWER, and the first placement run proved it: all four Standard cells
the surface had put inside the window came back ABOVE it at 24,000
games, by 0.9 to 2.1, every one in the same direction.  Locating a cell
is still worth doing cheaply; confirm() is not optional.
"""
import statistics
import sys

import aos
import aosends
import peg

NAMES = list(aos.LEVEL_NAMES)
TIERS = ("none", "I", "II", "III")
SHIPPED = dict(aos.LEVELS)

# DERIVED, NOT TYPED - the whole point of peg.py.
TARGET = peg.house_tuple()
TARGET_STEPS = peg.ladder_steps(TARGET)
AOS_NOW = peg.LADDERS["AoS"][0]
NAP_NOW = peg.LADDERS["NAP"][0]

# THE LADDER THIS FILE'S ARGUMENT WAS MADE ABOUT, 2026-11-30 to 2026-12-01.
# Standard shipped 2/3/5/0 -> 1/4/5/0 and peg.LADDERS moved with it, so
# every claim about the 11.9 and the 4.4-point budget reads this and not
# the live ladder - five of them went stale the moment peg did, which is
# the behaviour wanted: the figures are derived and the history is typed
# ONCE, here, where a claim below asserts the three unmoved rungs against
# the live ladder.
BEFORE = (66.4, 52.3, 38.2, 24.6)

# WHAT THE ANSWER COST, measured by aosgrid.py and recorded in
# aosgrid.txt - this file does not publish figures, and these two are
# typed so the cost cannot be lost. The mean moved 2.6 down and the
# per-Technician SPREAD WIDENED, 5.2 to 7.1, so the weakest Technician
# left the band the mean stays inside.
ENGINEER = 46.2

# And the rival that was refused: 2/5/1/2, measured at the same sample.
# It keeps all six Technicians in band - engineer 47.8%, spread 5.3 -
# and it is nearer the target at -0.1. It still misses the floor.
RIVAL_STD = 50.3

# How near a demanded window a surface cell has to land to be worth
# measuring properly. One standard error of the six-Technician mean at the
# default sample is about a point, so half of that is as fine as the
# surface can discriminate and anything tighter is sorting noise - the
# mistake napshape.py made twice before it bucketed.
REACH_TOL = 0.5


# THE ARITHMETIC BELONGS TO peg.py AND IS CALLED, NOT COPIED.  All three
# of these were written here first and moved on 2026-11-30, because
# napshape.py computes the same shape error and a second copy of an
# arithmetic that reads peg.LADDERS rots exactly the way a second copy of
# a ladder does.  peg.shape_floor's own docstring records what the move
# turned up: NAP's promised 6.6 was its FLOOR, not a prediction of the
# figure one move would reach.
#   The three take a LADDER, not a step list, and the shim keeps this
# file's call sites reading the way its docstring argues.
floor_error = peg.shape_floor
over_budget = peg.over_budget


def shape_error(steps):
    """Summed distance from the target's three steps - the shape, not level.

    Takes STEPS where peg.shape_error takes a ladder, because the measured
    ladders here are built step-wise.  The two agree by construction and
    claims() asserts it.
    """
    return sum(abs(a - b) for a, b in zip(steps, TARGET_STEPS))


def window(ladder, rung):
    """The win rates `rung` may hold to put the ladder ON its floor.

    Derived from the other three rungs held still: every step at or under
    its target step, plus the ladder staying monotone.  Returns (lo, hi),
    or None if no value of this rung alone can do it.
    """
    i = NAMES.index(rung)
    lo, hi = 0.0, 100.0
    if i:                                   # the step above this rung
        up = ladder[i - 1]
        lo = max(lo, up - TARGET_STEPS[i - 1])
        hi = min(hi, up - 0.05)
    if i + 1 < len(NAMES):                  # the step below it
        dn = ladder[i + 1]
        hi = min(hi, dn + TARGET_STEPS[i])
        lo = max(lo, dn + 0.05)
    return (lo, hi) if lo < hi else None


# EVERY FIGURE THIS FILE'S DOCSTRING TYPES, AS A PREDICATE.  peg.py exists
# because a typed number goes stale silently, and this docstring argues
# almost entirely from numbers, so the arithmetic half is asserted here and
# fails loudly the moment a ladder moves.  The MEASURED half cannot be: the
# cells are whatever the surface locates.
CLAIMS = (
    ("the target steps 20.1 / 11.9 / 17.3",
     lambda: [round(v, 1) for v in TARGET_STEPS] == [20.1, 11.9, 17.3]),
    # THESE TEN DESCRIBE THE LADDER THE QUESTION WAS ASKED ABOUT, so they
    # read BEFORE. They are not history for its own sake: the floor and
    # the budget are the whole reason the answer is one sentence, and a
    # claim that silently followed peg.LADDERS would stop checking the
    # argument the moment the argument succeeded.
    ("the ladder asked about was 66.4 / 52.3 / 38.2 / 24.6",
     lambda: BEFORE == (66.4, 52.3, 38.2, 24.6)),
    ("...and ONLY Standard has moved since: the other three are live",
     lambda: (BEFORE[0], BEFORE[2], BEFORE[3])
     == (AOS_NOW[0], AOS_NOW[2], AOS_NOW[3])
     and BEFORE[1] != AOS_NOW[1]),
    ("AoS's shape error was 11.9",
     lambda: round(shape_error(peg.ladder_steps(BEFORE)), 1) == 11.9),
    ("AoS's span is 41.8 against the target's 49.3, both ends unmoved",
     lambda: round(BEFORE[0] - BEFORE[3], 1) == 41.8
     and round(AOS_NOW[0] - AOS_NOW[3], 1) == 41.8
     and round(sum(TARGET_STEPS), 1) == 49.3),
    ("so no AoS ladder with these ends can score better than 7.5",
     lambda: round(floor_error(BEFORE), 1) == 7.5
     and round(floor_error(AOS_NOW), 1) == 7.5),
    ("which left 4.4 points available and not a tenth more",
     lambda: round(shape_error(peg.ladder_steps(BEFORE))
                   - floor_error(BEFORE), 1) == 4.4),
    ("exactly one step broke its target step, the MIDDLE one, by 2.2",
     lambda: [(i, round(d, 1)) for i, d in over_budget(BEFORE)]
     == [(1, 2.2)]),
    ("Standard's route ran 46.3% to 50.1%",
     lambda: [round(v, 1) for v in window(BEFORE, "Standard")[:2]]
     == [46.3, 50.1]),
    ("...and the BAND clipped its bottom by 0.7, leaving 47.0% to 50.1%",
     lambda: round(peg.BAND[0] - window(BEFORE, "Standard")[0], 1) == 0.7
     and window(BEFORE, "Standard")[1] <= peg.BAND[1]),
    ("...so only the TOP of it beat where Standard shipped, +1.9 to -0.3",
     lambda: round(BEFORE[1] - TARGET[1], 1) == 1.9
     and round(window(BEFORE, "Standard")[1] - TARGET[1], 1) == -0.3
     and abs(peg.BAND[0] - TARGET[1]) > abs(BEFORE[1] - TARGET[1])),
    ("Hard's route ran 40.4% to 41.9%, every cell of it +1.9 or worse",
     lambda: [round(v, 1) for v in window(BEFORE, "Hard")[:2]]
     == [40.4, 41.9]
     and round(window(BEFORE, "Hard")[0] - TARGET[2], 1) >= 1.9),
    ("...where Hard still lands, at -0.3, because Standard moved instead",
     lambda: round(AOS_NOW[2] - TARGET[2], 1) == -0.3
     and SHIPPED["Hard"] == (0, 4, 4, 2)),

    # ------------------------------------------------ AND THIS IS THE ANSWER
    ("STANDARD SHIPS 1/4/5/0, reads 49.7% and is -0.7 off",
     lambda: SHIPPED["Standard"] == (1, 4, 5, 0)
     and AOS_NOW[1] == 49.7
     and round(AOS_NOW[1] - TARGET[1], 1) == -0.7),
    ("...one card off the mix it replaced, a Routine out for a Specialized",
     lambda: sum(abs(a - b) for a, b
                 in zip(SHIPPED["Standard"], (2, 3, 5, 0))) == 2
     and SHIPPED["Standard"][2:] == (5, 0)),
    ("THE LADDER IS ON ITS FLOOR - 7.5, with nothing over budget",
     lambda: round(shape_error(peg.ladder_steps(AOS_NOW)), 1) == 7.5
     and round(floor_error(AOS_NOW), 1) == 7.5
     and over_budget(AOS_NOW) == []),
    ("...which is the EQUALITY CASE: every step at or under its target",
     lambda: all(s <= t + 0.05 for s, t
                 in zip(peg.ladder_steps(AOS_NOW), TARGET_STEPS))),
    ("...so the shipped cell landed INSIDE the window it was picked from",
     lambda: window(BEFORE, "Standard")[0] <= AOS_NOW[1]
     <= window(BEFORE, "Standard")[1]),
    ("the rival 2/5/1/2 read 50.3%, OVER the window's top, and so is 7.9",
     lambda: RIVAL_STD > window(BEFORE, "Standard")[1]
     and round(shape_error(peg.ladder_steps(
         (BEFORE[0], RIVAL_STD, BEFORE[2], BEFORE[3]))), 1) == 7.9
     and [(i, round(d, 1)) for i, d in over_budget(
         (BEFORE[0], RIVAL_STD, BEFORE[2], BEFORE[3]))] == [(1, 0.2)]),
    ("AND IT COST A TECHNICIAN: engineer 46.2%, 0.8 below the band floor",
     lambda: round(peg.BAND[0] - ENGINEER, 1) == 0.8
     and not (peg.BAND[0] <= ENGINEER <= peg.BAND[1])
     and peg.BAND[0] <= AOS_NOW[1] <= peg.BAND[1]),
    ("the class-floor ruling still holds in aos.LEVELS, so the ends are pinned",
     lambda: all(SHIPPED[n][1] >= 1 and SHIPPED[n][2] >= 1 for n in NAMES)),
    # THIS FILE KEPT A SECOND COPY OF THE ARITHMETIC AND NOTHING CHECKED
    # IT, 2026-12-01. shape_error() above takes steps where peg's takes a
    # ladder, which is allowed - but napshape.py has asserted the two
    # agree since the day the shim was written and this file never did.
    # It only NAMED peg.shape_error, in a docstring, and the one-owner
    # check in check_app_sync.py was satisfied by that mention: the
    # predicate tested for the string and a docstring carries the string.
    # The same lesson as the three coverage claims in AGENTS.md, inside
    # the check that was added to stop it.
    ("peg.py owns the shape arithmetic and agrees with this file",
     lambda: round(peg.shape_error(AOS_NOW), 1)
     == round(shape_error(peg.ladder_steps(AOS_NOW)), 1)
     and round(peg.shape_error(NAP_NOW), 1)
     == round(shape_error(peg.ladder_steps(NAP_NOW)), 1)),
    # AND THE SAME ARITHMETIC EXPLAINS NAP'S OWN NUMBER, which is the one
    # external check this file has: napshape.py's docstring promised 6.6
    # and measured 8.4, and 6.6 is exactly NAP's floor by the formula
    # above. The two files are not just consistent, they agree on where
    # the figure came from.
    ("NAP's floor is 6.6 - the 6.6 napshape.py was promised",
     lambda: round(floor_error(NAP_NOW), 1) == 6.6),
    ("and NAP sits at 8.4, above its own floor, because its cell overshot",
     lambda: round(shape_error(peg.ladder_steps(NAP_NOW)), 1) == 8.4),
)


def claims():
    """Assert the docstring against the live ladders.  Returns failures."""
    bad = [t for t, p in CLAIMS if not p()]
    for t in bad:
        print("  DOCSTRING STALE: %s" % t)
    if not bad:
        print("Docstring checked: %d typed figures re-derived from peg.py "
              "and agreed." % len(CLAIMS))
    return bad


def candidates(rung):
    """Every legal mix this rung may be dealt, under the printed limits,
    the class-floor ruling and the ladder's own class ordering.

    See the constraint list in the docstring.  Routine non-increasing and
    Volatile non-decreasing is the AoS form of napshape.window()'s "both
    axes non-decreasing": the shipped ladder runs 5/2/0/0 Routine and
    0/0/2/5 Volatile, and a middle rung built out of a far rung's cards is
    not a middle rung however its win rate reads.
    """
    i = NAMES.index(rung)
    up = SHIPPED[NAMES[i - 1]] if i else None
    dn = SHIPPED[NAMES[i + 1]] if i + 1 < len(NAMES) else None
    taken = set(m for n, m in SHIPPED.items() if n != rung)
    out = []
    for r in range(aosends.PRINTED + 1):
        for s in range(aosends.PRINTED + 1):
            for u in range(aosends.PRINTED + 1):
                m = (r, s, u, aosends.CARDS - r - s - u)
                if not aosends.legal(m) or m in taken:
                    continue
                if m[1] < 1 or m[2] < 1:
                    continue
                # AND THE MOD HAS TO BE ABLE TO DEAL IT. tts/lua.lua builds
                # the Program deck by cutting ONE class down and moving the
                # others into it, so the class it starts from must be a real
                # Deck - two cards at least, since a one-card "deck" in TTS
                # is a loose card and cutTo(0) does nothing. It picks the
                # largest of the first three counts at runtime, and VOLATILE
                # IS EXCLUDED because pad(2) is the pad the Corrupted
                # Limitations borrow back at Tier II. check_app_sync.py pins
                # exactly this, and the sweep it was written for had a
                # Nobulous floor of 0/1/5/4 that would have been dealt as a
                # single Specialized card. Added here 2026-11-30 so a
                # candidate cannot be proposed that the table cannot set up;
                # every cell this file has located happens to pass it, which
                # is why it had not been noticed as missing.
                if max(m[:3]) < 2:
                    continue
                if up and not (m[0] <= up[0] and m[3] >= up[3]):
                    continue
                if dn and not (m[0] >= dn[0] and m[3] <= dn[3]):
                    continue
                out.append(m)
    return sorted(out)


def reach(rung, win, games):
    """Which legal mixes land inside this rung's window, measured.

    Ranked by distance from the rung's OWN TARGET rather than from the
    middle of the window: every cell in the window scores the same 7.5 on
    shape, so shape cannot choose between them and level is what is left
    to choose on.  The deal-again constraint is applied after the fact and
    reported, never silently - it is a property of the deal and costs
    nothing to measure, so there is no reason to hide a cell for it
    instead of printing why it was dropped.
    """
    lo, hi = win
    ship_da = aosends.dealagain(SHIPPED[rung])
    rows = []
    for m in candidates(rung):
        da = aosends.dealagain(m)
        w = aosends.winrate(m, games)
        # TWO BANDS, NOT ONE, AND THE PICK COMES FROM THE INNER ONE.
        # The first version of this had a single test widened by
        # REACH_TOL both ways and then RANKED BY DISTANCE TO THE RUNG'S
        # OWN TARGET - and since the target sits at the top of Standard's
        # window, the ranking walked straight to the boundary and picked
        # 1/5/4/0 at 50.5% against a window ending at 50.1. A cell over
        # the top does not narrow the middle step at all, which is the
        # entire job: it scored best on level while failing the shape.
        # The tolerance is there because the surface is noisy, so it may
        # widen what gets REPORTED and measured properly - never what
        # gets picked.
        rows.append((m, w, da, lo <= w <= hi,
                     lo - REACH_TOL <= w <= hi + REACH_TOL,
                     da <= ship_da + 0.05))
        print("  %-10s %6.1f%%  deal-again %5.1f%%  %s"
              % ("%d/%d/%d/%d" % m, w, da,
                 "IN WINDOW" if lo <= w <= hi
                 else ("on the edge" if lo - REACH_TOL <= w <= hi + REACH_TOL
                       else "")), flush=True)
    inside = [r for r in rows if r[3] and r[5]]
    edge = [r for r in rows if r[4] and not r[3] and r[5]]
    inside.sort(key=lambda r: abs(r[1] - TARGET[NAMES.index(rung)]))
    edge.sort(key=lambda r: abs(r[1] - TARGET[NAMES.index(rung)]))
    return rows, inside, edge


def fractions(rows):
    """Each tier as a fraction of its own solo cell.

    The figure that caught NAP's 2026-11-27 Easy step after both the off
    column and the raw campaign columns had passed it: a rung whose
    campaign tiers keep far more of their solo cell than the other three
    has stopped stepping like them, and no column of an off table shows
    it.  A reshaped AoS rung has to clear that bar too.
    """
    print("%-10s %-10s %s" % ("level", "R/S/U/V",
                              "".join("%10s" % ("tier " + t)
                                      for t in TIERS[1:])))
    for n in NAMES:
        solo = rows[n][0]
        print("%-10s %-10s %s"
              % (n, "", "".join("%9.0f%%" % (100.0 * v / solo)
                                for v in rows[n][1:])))


def ladder(label, mixes, games):
    """Measure one ladder whole and say everything that has to be true."""
    print("")
    print("-" * 74)
    print(label)
    print("-" * 74)
    print("%-10s %-10s %s" % ("level", "R/S/U/V",
                              "".join("%10s" % ("tier " + t) for t in TIERS)))
    rows = {}
    for n in NAMES:
        rows[n] = [aosends.winrate(mixes[n], games, tier=t) for t in TIERS]
        print("%-10s %-10s %s"
              % (n, "%d/%d/%d/%d" % mixes[n],
                 "".join("%9.1f%%" % v for v in rows[n])), flush=True)
    solo = tuple(rows[n][0] for n in NAMES)
    ok = True
    if any(a <= b for a, b in zip(solo, solo[1:])):
        print("  NOT MONOTONE: a harder rung is not harder.")
        ok = False
    for n in NAMES:
        if max(rows[n][1:]) >= rows[n][0]:
            print("  A TIER MAKES %s EASIER, which is the one shape a tier "
                  "must not have." % n.upper())
            ok = False
    if ok:
        print("  shape holds: monotone, and every tier below its own solo "
              "cell at every rung.")
    print("")
    print("  each tier as a fraction of its own solo cell:")
    fractions(rows)
    st = peg.ladder_steps(solo)
    print("")
    print("  steps %s   shape error %.1f   floor %.1f"
          % (" / ".join("%.1f" % v for v in st), shape_error(st),
             floor_error(solo)))
    print("  off   %s"
          % " ".join("%+.1f" % v for v in peg.off(solo)))
    return rows, ok


def confirm(mixes, games):
    """Place a handful of cells on ONE solo column at a tighter sample.

    WHY THIS EXISTS, and it is the lesson of the 2026-11-30 run.  The
    surface measured the SHIPPED ladder at 65.0 / 52.5 / 37.3 / 23.9 where
    peg.py publishes 66.4 / 52.3 / 38.2 / 24.6 - up to 1.4 out, which at
    2400 games a cell is one and a half standard errors and perfectly
    ordinary.  But a shape error is computed from the SPAN, and a span
    1.4 points wrong moves the floor with it: the surface put AoS's floor
    at 8.3 against the real 7.5 and its error at 14.8 against 11.9.  SO
    EVERY SHAPE FIGURE THE SURFACE PRINTS IS AGAINST A LADDER THAT IS NOT
    THE SHIPPED ONE, and the whole budget being argued over is 2.2.
      A surface that locates a cell cannot also place it.  This measures
    the shipped rungs and the candidates TOGETHER, at one sample, so the
    comparison is internal and the published ladder is the control: if
    the four shipped cells come back on peg.py's figures, the candidates
    beside them can be trusted to the same tolerance.
    """
    print("=" * 74)
    print("PLACING THE CANDIDATES - %d games a Technician, %d a cell"
          % (games, games * len(aos.TECHS)))
    print("=" * 74)
    print("The four shipped rungs are the CONTROL: they have to come back "
          "on peg.py's")
    print("figures or nothing else in this table means anything.")
    print("")
    print("%-12s %8s %9s %9s   %s"
          % ("R/S/U/V", "solo", "published", "deal-again", ""))
    print("-" * 74)
    got = {}
    for m in mixes:
        w = aosends.winrate(m, games)
        da = aosends.dealagain(m)
        got[m] = w
        ship = [n for n in NAMES if SHIPPED[n] == m]
        pub = ("%8.1f%%" % AOS_NOW[NAMES.index(ship[0])]) if ship else "       -"
        print("%-12s %7.1f%% %s %9.1f%%   %s"
              % ("%d/%d/%d/%d" % m, w, pub, da,
                 ("SHIPS %s" % ship[0]) if ship else ""), flush=True)
    drift = [(n, got[SHIPPED[n]] - AOS_NOW[i])
             for i, n in enumerate(NAMES) if SHIPPED[n] in got]
    if drift:
        print("")
        print("  control: %s"
              % "  ".join("%s %+.1f" % d for d in drift))
        print("  worst %.1f against a published sample six times this one."
              % max(abs(d) for _, d in drift))
    return got


def campaign(rung, mixes, games):
    """One rung's four tiers, for each candidate mix, against what ships.

    THE OTHER THREE RUNGS DO NOT NEED RE-MEASURING and are not measured
    here: a single-rung move leaves them alone, and aosgrid.txt already
    has them at 120,000 games a cell against this file's 24,000.  What a
    candidate has to clear is its OWN column - every tier below its solo
    cell - and the fraction test, which is comparable across rungs where
    the raw cells are not.  Printing the shipped row first makes the
    comparison internal, which is the only kind this sample supports.
    """
    print("=" * 74)
    print("%s ON THE CAMPAIGN AXIS - %d games a Technician, %d a cell"
          % (rung.upper(), games, games * len(aos.TECHS)))
    print("=" * 74)
    print("%-12s %9s %9s %9s %9s   %s"
          % ("R/S/U/V", "solo", "tier I", "tier II", "tier III", ""))
    print("-" * 74)
    out = {}
    for m in [SHIPPED[rung]] + [x for x in mixes if x != SHIPPED[rung]]:
        cells = [aosends.winrate(m, games, tier=t) for t in TIERS]
        out[m] = cells
        bad = [t for t, v in zip(TIERS[1:], cells[1:]) if v >= cells[0]]
        print("%-12s %s   %s"
              % ("%d/%d/%d/%d" % m,
                 "".join("%8.1f%%" % v for v in cells),
                 ("TIER %s ABOVE SOLO" % ", ".join(bad)) if bad
                 else ("SHIPS" if m == SHIPPED[rung] else "ok")), flush=True)
    print("")
    print("  each tier as a fraction of its own solo cell:")
    print("%-12s %9s %9s %9s" % ("R/S/U/V", "tier I", "tier II", "tier III"))
    for m, cells in out.items():
        print("%-12s %s"
              % ("%d/%d/%d/%d" % m,
                 "".join("%8.0f%%" % (100.0 * v / cells[0])
                         for v in cells[1:])))
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "tiers":
        rung = sys.argv[2]
        games = int(sys.argv[3])
        mixes = [tuple(int(c) for c in a.split("/")) for a in sys.argv[4:]]
        for m in mixes:
            assert aosends.legal(m), m
        claims()
        print("")
        campaign(rung, mixes, games)
        return 0
    if len(sys.argv) > 1 and sys.argv[1] == "confirm":
        games = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
        extra = [tuple(int(c) for c in a.split("/")) for a in sys.argv[3:]]
        for m in extra:
            assert aosends.legal(m), m
        claims()
        print("")
        confirm([SHIPPED[n] for n in NAMES] + extra, games)
        return 0
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    print("AoS'S SHAPE AGAINST THE TARGET - %s, %s"
          % (peg.PEG_FAMILY, peg.PEG_COLUMN))
    print("Shipped %s." % "   ".join("%s %d/%d/%d/%d" % ((n,) + SHIPPED[n])
                                     for n in NAMES))
    print("%d games a Technician, mean of the six - %d a cell."
          % (games, games * len(aos.TECHS)))
    stale = claims()
    print("")

    print("=" * 74)
    print("THE FLOOR AND THE BUDGET - arithmetic, no games")
    print("=" * 74)
    print("%-26s %s" % ("the target", " / ".join("%5.1f" % v
                                                 for v in TARGET)))
    print("%-26s %s   span %.1f" % ("", " / ".join("%5.1f" % v
                                                   for v in TARGET_STEPS),
                                    sum(TARGET_STEPS)))
    print("%-26s %s" % ("AoS as it ships", " / ".join("%5.1f" % v
                                                      for v in AOS_NOW)))
    print("%-26s %s   span %.1f"
          % ("", " / ".join("%5.1f" % v
                            for v in peg.ladder_steps(AOS_NOW)),
             AOS_NOW[0] - AOS_NOW[3]))
    print("")
    print("shape error %.1f, and the FLOOR for this span is %.1f - so %.1f"
          % (shape_error(peg.ladder_steps(AOS_NOW)), floor_error(AOS_NOW),
             shape_error(peg.ladder_steps(AOS_NOW)) - floor_error(AOS_NOW)))
    print("points are available.  The ends are pinned by the class floor, "
          "so that")
    print("floor cannot be lowered by a mix.")
    print("")
    for i, d in over_budget(AOS_NOW):
        print("STEP %d IS %.1f OVER ITS TARGET STEP: %.1f against %.1f - "
              "%s to %s."
              % (i + 1, d, peg.ladder_steps(AOS_NOW)[i], TARGET_STEPS[i],
                 NAMES[i], NAMES[i + 1]))
    print("Every other step is under.  That is the whole of the %.1f."
          % (shape_error(peg.ladder_steps(AOS_NOW)) - floor_error(AOS_NOW)))
    print("")

    routes = {}
    for rung in NAMES[1:3]:
        win = window(AOS_NOW, rung)
        here = AOS_NOW[NAMES.index(rung)]
        want = TARGET[NAMES.index(rung)]
        print("%-9s may hold %5.1f%% to %5.1f%% (ships %.1f%%, target "
              "%.1f%%)" % (rung, win[0], win[1], here, want))
        print("%-9s that window is %+.1f to %+.1f against its own target"
              % ("", win[0] - want, win[1] - want))
        # THE BAND CLIPS THE WINDOW AND IT IS NOT A DETAIL. The band is
        # the only part of the target external to this repository, so a
        # cell outside it is not a candidate however well it scores on
        # shape - and Standard's window runs 0.7 below the floor. Clipped
        # here rather than inside window(), because window() answers an
        # arithmetic question and this is a different constraint.
        #   AND ONLY AT STANDARD. The band pins the STANDARD rung and says
        # nothing about the other three - peg.py's docstring is explicit -
        # so clipping Hard's window with it is not a weaker constraint, it
        # is the wrong one. The first version of this loop computed the
        # clip for both rungs to PRINT it, while using it only at
        # Standard, and the Hard line came out as "47.0% - 41.9%": an
        # interval with its ends crossed, which is what a constraint that
        # does not apply looks like when it is applied anyway. The search
        # was right and the line was wrong, which is the dangerous way
        # round. See aosshape.txt, where the run of record still has it.
        clip = ((max(win[0], peg.BAND[0]), min(win[1], peg.BAND[1]))
                if rung == "Standard" else win)
        if clip != win:
            print("%-9s THE BAND CLIPS IT to %.1f%% - %.1f%%, and the band "
                  "pins this rung" % ("", clip[0], clip[1]))
        elif rung != "Standard":
            print("%-9s the band says nothing here, so the window stands "
                  "as a guide" % "")
        routes[rung] = clip
    print("")

    print("=" * 74)
    print("IS EITHER ROUTE REACHABLE?  %d games a cell on the surface"
          % (games * len(aos.TECHS)))
    print("=" * 74)
    picks = {}
    for rung in NAMES[1:3]:
        print("")
        print("%s, window %.1f%% to %.1f%%, ships %d/%d/%d/%d at "
              "deal-again %.1f%%"
              % ((rung,) + routes[rung] + SHIPPED[rung]
                 + (aosends.dealagain(SHIPPED[rung]),)))
        rows, inside, edge = reach(rung, routes[rung], games)
        print("")
        over = [r for r in rows if r[3] and not r[5]]
        if over:
            print("  %d cell(s) land in the window and are REFUSED for "
                  "re-dealing more" % len(over))
            print("  often than the rung already does: %s"
                  % ", ".join("%d/%d/%d/%d at %.1f%%" % (r[0] + (r[2],))
                              for r in over[:4]))
        if not inside:
            print("  NOTHING REACHABLE at %s: %d of %d cells land inside the "
                  "window" % (rung, len([r for r in rows if r[3]]), len(rows)))
            if edge:
                print("  %d sit on its edge within the %.1f tolerance, "
                      "nearest %d/%d/%d/%d at %.1f%% - which the surface "
                      "cannot separate" % ((len(edge), REACH_TOL)
                                           + edge[0][0] + (edge[0][1],)))
            continue
        print("  REACHABLE at %s.  The nearest to its own target, of the %d "
              "inside:" % (rung, len(inside)))
        for r in inside[:4]:
            print("    %-10s %6.1f%%  %+5.1f off target  deal-again %5.1f%%"
                  % ("%d/%d/%d/%d" % r[0], r[1],
                     r[1] - TARGET[NAMES.index(rung)], r[2]))
        if edge:
            print("  and on the edge, needing a proper sample to tell: %s"
                  % ", ".join("%d/%d/%d/%d at %.1f%%" % (r[0] + (r[1],))
                              for r in edge[:3]))
        picks[rung] = inside[0]
    print("")

    print("=" * 74)
    print("THE LADDERS, MEASURED - %d games a cell" % (games * len(aos.TECHS)))
    print("=" * 74)
    base, base_ok = ladder("AS IT SHIPS", SHIPPED, games)
    print("")
    print("  peg.py publishes %s for this ladder, from %s."
          % (" / ".join("%.1f" % v for v in AOS_NOW), peg.LADDERS["AoS"][1]))
    print("  measured here %s - the two samples differ by up to %.1f, which"
          % (" / ".join("%.1f" % base[n][0] for n in NAMES),
             max(abs(base[n][0] - v) for n, v in zip(NAMES, AOS_NOW))))
    print("  is the surface and not a disagreement.  Nothing here is a "
          "published figure.")

    for rung in NAMES[1:3]:
        if rung not in picks:
            continue
        cand = dict(SHIPPED)
        cand[rung] = picks[rung][0]
        ladder("%s MOVED TO %d/%d/%d/%d" % ((rung.upper(),)
                                            + picks[rung][0]), cand, games)

    print("")
    print("=" * 74)
    print("WHAT IS ACTUALLY BEING ASKED")
    print("=" * 74)
    print("Not whether the set wants BAT's shape.  The ends are decided and")
    print("the first and third steps already obey it, so the only shape")
    print("question AoS has left is WHETHER THE TWO MIDDLE RUNGS COME %.1f"
          % over_budget(AOS_NOW)[0][1])
    print("POINTS CLOSER TOGETHER - and the cheap way to do that is a")
    print("slightly harder Standard, which is also slightly nearer its own")
    print("target.  The expensive way is an easier Hard, which is the one")
    print("rung in the family that lands.")
    print("")
    print("Nothing here ships a mix.  aosgrid.py measures what does.")
    return 0 if base_ok and not stale else 1


if __name__ == "__main__":
    sys.exit(main())
