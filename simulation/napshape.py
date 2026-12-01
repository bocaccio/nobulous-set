# -*- coding: utf-8 -*-
"""DOES NAP WANT BAT'S SHAPE AS WELL AS BAT'S LEVEL?  YES, AND IT SHIPPED.

    python napshape.py           # 3000 games a cell, six Apprentices
    python napshape.py 6000      # slower, tighter

ANSWERED 2026-11-30: HARD WENT 5 Cr / 4 Sb TO 5 Cr / 3 Sb, which is the
one move BAT's shape asks for, and nap.LEVELS carries it.  So this file
has changed job rather than finished.  It asked the question, and now
that SHIPPED is the answer it CHECKS the answer: the demand arithmetic
below is unchanged and still derives 38.5% for Hard, reach() still
locates the nearest cell the two dials can build, and that cell is now
the one the model plays - which is the only form the claim can take that
a rename or a later re-peg cannot quietly break.  Run it after any NAP
ladder change and the three ways of pinning the shape are re-derived
from peg.py in front of you.

WHAT THE MOVE DID, measured at the published 20,004 games a cell in
napgrid.txt: Hard 35.4% -> 40.0%, shape error 12.0 -> 8.4, and Hard's
off figure -3.1 -> +1.5.  The demand was 38.5% and the nearest cell
overshoots it, because the board has no cell between 5/4's 35.4 and
5/3's 40.0; the miss is recorded in peg.DELIBERATE so that nobody reads
+1.5 as a rung wanting a tenth off.

AND THE 6.6 MEANT SOMETHING ELSE, found on 2026-11-30 when AoS was asked
the same question and peg.shape_floor() was written to answer it.  6.6 IS
NAP'S FLOOR - the best shape error this span allows, whatever the cells -
and not a prediction that one move would reach it.  Both readings fit the
sentence "that would halve the shape error, 12.0 to 6.6", only one is
what the formula says, and nothing computed the formula until the other
family needed it.  So the 8.4 is a rung sitting 1.8 above a bound, not a
promise broken: floor_error() derives the 6.6 and over_budget() puts the
whole 1.8 on the THIRD step, Hard to Nobulous at 18.2 against a target
17.3, which is the overshoot showing up in the one place it can.  The
first two steps are under their target steps, so NO FURTHER MOVE AT HARD
CAN HELP - the next point of shape would have to come from an END.

THE LEVEL QUESTION CLOSED ON 2026-11-27 AND THIS WAS THE OTHER HALF.  The
target is simulation/peg.py - BAT's great third on the normal wake, and
peg.py owns every figure - and the four rungs are pegged against it one at a
time.  NOBODY HAS EVER BEEN ASKED ABOUT THE GAPS BETWEEN THEM.  BAT's rungs
are the round limit 12/10/9/8, and a round is not worth the same at every
rung, so the target steps 20.1 / 11.9 / 17.3 - a big step, a small one, a
big one.  NAP STEPPED 14.5 / 14.6 / 13.6 AND AoS STILL STEPS
14.1 / 14.1 / 13.6: both tuned families were nearly even ladders, 12.0 and
11.9 points from the target's shape summed over the three steps, and nothing
chose that.  It is what pegging four rungs separately produces.  NAP now
steps 14.5 / 10.0 / 18.2 at 8.4, which is a shape somebody chose; AoS has
not been asked, and the same arithmetic would ask it the same question.

WHAT THIS FILE IS FOR, and it is not for shipping a ladder.  It turns the
question into something a table can answer in two sessions.  It does three
things: works out which rungs BAT's shape would move and to what, checks
whether a real (Credit goal, Setback count) cell exists at those values,
and measures the one reshaped ladder that turns out to be reachable - all
four tiers, six Apprentices - so the alternative can be PLAYED rather than
argued about.

SHAPE AND LEVEL ARE NOT INDEPENDENT, which is the first thing it prints and
the reason the question is smaller than it looks.  Three steps have two
degrees of freedom once the shape is fixed, so PINNING TWO RUNGS DETERMINES
THE OTHER TWO.  Pin the two ends and the shape demands Standard 47.1% -
0.1 above the 47% band floor, where the band is the only part of the target
external to this repository and the thing Standard is actually for.  Pin
Easy and Standard and the hard end is underdetermined; scaled off the first
step it wants Nobulous at 28.9%, seven points softer than a rung called
Nobulous has any business being.  PIN STANDARD AND NOBULOUS - the two rungs
that land, at -0.4 and +0.6 - and the shape demands exactly one move:

    HARD, FROM 35.4% TO 38.5%, WHICH IS HARD'S OWN TARGET.

So shape and level want the same thing at the only rung either of them can
still move, and the whole question reduces to whether Hard steps.  That
would halve the shape error, 12.0 to 6.6, and the 5.6 points left are the
FIRST step, which is Easy's deliberate gap and not a defect - see
peg.DELIBERATE.  It bought 8.4 rather than 6.6, for the reason at the top.

AND IT COST ONE SETBACK CARD OUT OF A DECK.  The run locates the cell at
5 Credits and 3 Setbacks, and napshape.txt is that run - a MEASURED claim,
which is why CLAIMS does not pin it the way it pins the arithmetic.  It
read 40.0% at 18,000 games a cell and the published grid read 40.0% at
20,004, so the cheap surface predicted the shipped figure exactly.
NOTHING WAS REPRINTED AND NOTHING WAS ADDED: the sixth printed Setback
card is still unspent, the Credit goals did not move at all, and every
"one more per Credit above the goal" line in the book and in the mod is
derived from the goal and reads the same as it did.

WHY IT HAD NEVER BEEN A CANDIDATE, and the caution was real.  HANDOFF.md
said Hard had never been moved for anything and that moving one middle rung
alone is what inverted the ladder on 2026-11-12.  That is exactly what
verdict() below checks rather than eyeballs: a solo ladder that stays
monotone, and Tier III below its own solo cell at every rung.  It also
prints EACH TIER AS A FRACTION OF ITS OWN SOLO CELL, which is the figure
that caught the 2026-11-27 Easy step after both the off column and the raw
campaign columns had passed it: at 2 Credits Easy's Tier II held 81% of its
own solo cell where the other three rungs hold 68 / 66 / 65, and a rung
nearer the target had stopped behaving like a rung.  A reshaped Hard has to
clear that bar too.

IT ALSO FLATTENED THE SETBACK AXIS IN THE MIDDLE, which is the one thing
against it that no percentage shows and the one thing still open.  The
ladder now reads 2 / 3 / 3 / 5 Setbacks, so Standard to Hard is a pure
CREDIT step and Hard to Nobulous a two-and-two jump.  Whether that reads as
a ladder at the table is a question for the table, and it is the question
to answer with the next two NAP sessions rather than with another run.

THE SAMPLES.  The surface is Prodigy alone at 3000 games, a hundred times
cheaper than the mean of six and about a point high at the soft end; it is
used to LOCATE a cell and never quoted as a figure.  The ladders are the
mean of six Apprentices at 3000 games each, 18,000 a cell, against the
published 20,004 in napgrid.txt - napends.py read 21.7 and 72.5 against a
published 21.8 and 72.5 at that sample, so it predicts to a tenth.  The
shipped ladder is measured here as well as quoted from peg.py, so the two
samples can be seen agreeing instead of being promised to.
"""
import statistics
import sys

import nap
import napends
import peg

NAMES = ("Easy", "Standard", "Hard", "Nobulous")
TIERS = ("none", "I", "II", "III")
SHIPPED = dict(nap.LEVELS)

# peg.py owns the shape arithmetic as of 2026-11-30 - see its
# shape_floor() - so this file calls it rather than keeping a second copy.
over_budget = peg.over_budget

# DERIVED, NOT TYPED - the whole point of peg.py.
TARGET = peg.house_tuple()
TARGET_STEPS = peg.ladder_steps(TARGET)
NAP_NOW = peg.LADDERS["NAP"][0]

# THE LADDER AS IT STOOD BEFORE THE MOVE, recorded because the argument
# this file makes is a COMPARISON and half of it is now history.  It is a
# dead figure by design and no owner reads it: peg.py owns the live
# ladder, and CLAIMS asserts both so that "12.0 -> 8.4" cannot rot into a
# sentence about ladders nobody plays.  Source: napgrid.txt as of
# 2026-11-27, whose Easy, Standard and Nobulous cells came back byte for
# byte in the 2026-11-30 re-run.
BEFORE = (64.5, 50.0, 35.4, 21.8)

# How near a demanded figure a real cell has to come to count as reachable.
# A tenth of the smallest target step, rounded: closer than this and the
# cell is the figure, further and the shape simply cannot be built.
REACH_TOL = 1.5


def shape_error(steps):
    """Summed distance from the target's three steps - the shape, not level.

    peg.shape_error is the owner and takes a LADDER; this takes STEPS,
    because the ladders measured here are built step-wise.  The two agree
    by construction, and CLAIMS asserts the figure either way.
    """
    return sum(abs(a - b) for a, b in zip(steps, TARGET_STEPS))


def floor_error():
    """The best shape error NAP's span allows, and WHERE 6.6 CAME FROM.

    Added 2026-11-30, after AoS was asked the same question this file
    asked and the answer turned out to be its floor.  peg.shape_floor has
    the arithmetic; the point for this file is that THE 6.6 ITS DOCSTRING
    PROMISED IS NAP'S FLOOR, not a prediction that one move would reach
    it.  Both readings fit the sentence "that would halve the shape error,
    12.0 to 6.6" and only one of them is what the formula says, which is
    why the measured 8.4 read as a disappointment rather than as a rung
    landing 1.8 above a bound nobody had computed.
      WHAT IS LEFT IS THE THIRD STEP.  over_budget() puts the whole 1.8 on
    Hard to Nobulous, 18.2 against a target 17.3 - the overshoot, in the
    one place it can show up - and the first and second steps are under
    their target steps, so no further move at Hard can help.
    """
    return peg.shape_floor(NAP_NOW)


# EVERY FIGURE THIS FILE'S DOCSTRING TYPES, AS A PREDICATE.  The docstring
# above argues from numbers, and peg.py exists because a typed number goes
# stale silently - its own step list was two ladders out of date when it was
# found.  So the arithmetic half of the argument is asserted here and fails
# loudly the moment a ladder moves.  The MEASURED half cannot be: the
# candidate cell is whatever the surface locates, which is why the docstring
# attributes it to the run rather than stating it.
CLAIMS = (
    ("the target steps 20.1 / 11.9 / 17.3",
     lambda: [round(v, 1) for v in TARGET_STEPS] == [20.1, 11.9, 17.3]),
    ("NAP's shape error was 12.0 before the move",
     lambda: round(shape_error(peg.ladder_steps(BEFORE)), 1) == 12.0),
    ("...and is 8.4 now, which is what the one move bought",
     lambda: round(shape_error(peg.ladder_steps(NAP_NOW)), 1) == 8.4),
    ("the move was Hard alone - the other three rungs did not budge",
     lambda: NAP_NOW[0] == BEFORE[0] and NAP_NOW[1] == BEFORE[1]
     and NAP_NOW[3] == BEFORE[3] and NAP_NOW[2] != BEFORE[2]),
    ("and the shipped cell IS the one the shape demands, 5 Cr / 3 Sb",
     lambda: SHIPPED["Hard"] == (5, 3)),
    ("Hard overshoots its own target by 1.5, and peg.py records why",
     lambda: round(NAP_NOW[2] - TARGET[2], 1) == 1.5
     and ("NAP", "Hard") in peg.DELIBERATE),
    # THIS CROSS-CHECK READ AoS's LIVE LADDER AND AoS MOVED, 2026-12-01:
    # Standard went 2/3/5/0 -> 1/4/5/0 and the 11.9 became 7.5. Rather
    # than retype the old figure here - a second copy of a ladder, which
    # is what peg.py exists to prevent - the claim now checks the thing
    # that is actually true of AoS and stays true: it is ON its floor,
    # which NAP is not. aosshape.py owns the before-and-after.
    ("AoS is ON its shape floor and NAP is 1.8 above its own",
     lambda: round(peg.shape_error(peg.LADDERS["AoS"][0]), 1)
     == round(peg.shape_floor(peg.LADDERS["AoS"][0]), 1)
     and peg.over_budget(peg.LADDERS["AoS"][0]) == []
     and round(shape_error(peg.ladder_steps(NAP_NOW))
               - floor_error(), 1) == 1.8),
    ("pinning the two ends asks Standard for 47.1%, 0.1 above the band floor",
     lambda: round(_demand_ends()[1], 1) == 47.1
     and 0.0 < round(_demand_ends()[1] - peg.BAND[0], 1) <= 0.1),
    ("pinning Standard and Nobulous asks Hard for its own target, 38.5%",
     lambda: round(_demand_mid(), 1) == round(TARGET[2], 1) == 38.5),
    ("the demanded 38.5% would have been 6.6, which no cell can build",
     lambda: round(shape_error(peg.ladder_steps(
         (NAP_NOW[0], NAP_NOW[1], _demand_mid(), NAP_NOW[3]))), 1) == 6.6),
    ("and the 5.6 points left over are the FIRST step, Easy's own gap",
     lambda: round(abs(peg.ladder_steps(NAP_NOW)[0] - TARGET_STEPS[0]), 1)
     == 5.6 and ("NAP", "Easy") in peg.DELIBERATE),
    ("6.6 was NAP'S FLOOR, which is why one move could not reach it",
     lambda: round(floor_error(), 1) == 6.6),
    ("and the 1.8 it sits above that floor is all the THIRD step",
     lambda: [(i, round(d, 1)) for i, d in over_budget(NAP_NOW)]
     == [(2, 0.9)]
     and round(shape_error(peg.ladder_steps(NAP_NOW)) - floor_error(), 1)
     == 1.8),
    ("peg.py owns the shape arithmetic and agrees with this file",
     lambda: round(peg.shape_error(NAP_NOW), 1)
     == round(shape_error(peg.ladder_steps(NAP_NOW)), 1)),
    ("pinning Easy and Standard wants Nobulous 28.9%, +7.7 off",
     lambda: round(_demand_soft()[3], 1) == 28.9
     and round(_demand_soft()[3] - TARGET[3], 1) == 7.7),
)


def _demand_ends():
    """BAT's shape with both ends pinned - the span is fixed, so both
    middle rungs follow."""
    span = NAP_NOW[0] - NAP_NOW[3]
    out = [NAP_NOW[0]]
    for s in TARGET_STEPS:
        out.append(out[-1] - span * s / sum(TARGET_STEPS))
    return tuple(out)


def _demand_mid():
    """BAT's shape with Standard and Nobulous pinned - only Hard moves."""
    sub = TARGET_STEPS[1:]
    return NAP_NOW[1] - (NAP_NOW[1] - NAP_NOW[3]) * sub[0] / sum(sub)


def _demand_soft():
    """BAT's shape scaled off the FIRST step - the hard end is otherwise
    underdetermined, since any scale holds the shape."""
    k = (NAP_NOW[0] - NAP_NOW[1]) / TARGET_STEPS[0]
    out = [NAP_NOW[0]]
    for s in TARGET_STEPS:
        out.append(out[-1] - k * s)
    return tuple(out)


def claims():
    """Assert the docstring against the live ladders.  Returns failures."""
    bad = [t for t, p in CLAIMS if not p()]
    for t in bad:
        print("  DOCSTRING STALE: %s" % t)
    if not bad:
        print("Docstring checked: %d typed figures re-derived from peg.py "
              "and agreed." % len(CLAIMS))
    return bad


def show(label, ladder):
    """One ladder against the target, on both axes at once."""
    st = peg.ladder_steps(ladder)
    print("%-34s %s" % (label, " / ".join("%5.1f" % v for v in ladder)))
    print("%-34s steps %s    shape %4.1f    off %s"
          % ("", " / ".join("%4.1f" % v for v in st), shape_error(st),
             " ".join("%+5.1f" % v for v in peg.off(ladder))))
    return st


def demanded():
    """What BAT's shape asks for, by which two rungs you refuse to move.

    Three steps, two free parameters: fixing the shape and two rungs fixes
    the ladder.  So this is not a search, it is arithmetic, and it is where
    the question gets small.
    """
    print("=" * 74)
    print("WHAT BAT'S SHAPE DEMANDS - three steps, two degrees of freedom")
    print("=" * 74)
    show("the target (BAT, great third)", TARGET)
    print("")
    show("NAP as it ships", NAP_NOW)
    print("")
    print("the target's step proportions: %s"
          % " / ".join("%.3f" % (s / sum(TARGET_STEPS))
                       for s in TARGET_STEPS))
    print("")
    out = {}

    # Pin the two ends: the span is fixed, so both middle rungs follow.
    out["ends"] = _demand_ends()
    show("pin EASY and NOBULOUS", out["ends"])
    print("%-34s Standard %.1f%% (%s) - and the band is what Standard is for"
          % ("", out["ends"][1], peg.in_band(out["ends"][1])))
    print("")

    # Pin Standard and Nobulous: only Hard is between them, so only Hard
    # moves, and Easy's step is left where the DELIBERATE call put it.
    out["mid"] = (NAP_NOW[0], NAP_NOW[1], _demand_mid(), NAP_NOW[3])
    show("pin STANDARD and NOBULOUS", out["mid"])
    print("%-34s Hard's own target is %.1f%%, so shape and level agree here"
          % ("", TARGET[2]))
    print("")

    # Pin Easy and Standard: the hard end is underdetermined - any scale
    # keeps the shape - so report the natural reading and why it fails.
    out["soft"] = soft = _demand_soft()
    show("pin EASY and STANDARD (scaled)", out["soft"])
    print("%-34s underdetermined: any scale holds the shape.  This one is"
          % "")
    print("%-34s off the FIRST step, and Nobulous lands %+.1f."
          % ("", soft[3] - TARGET[3]))
    print("")
    return out


def window(rung):
    """The cells a rung may legally hold, given the rungs either side of it.

    BOTH AXES OF THE LADDER ARE NON-DECREASING and that is not a taste:
    3/2, 4/3, 5/4, 7/5 climbs in Credits and in Setbacks together, so a
    harder rung may not ask for fewer Credits or deal fewer Setback cards
    than an easier one.  Without this a noisy surface will happily offer
    7 Credits and 1 Setback as a middle rung, because a percentage does not
    know which direction the cards went.  Outside the pair, napends.py's
    two printed limits still bind: six Setback cards exist, and every rung
    carries one for Tier I to swap out.
    """
    i = NAMES.index(rung)
    lo = SHIPPED[NAMES[i - 1]] if i else (1, napends.MIN_SETBACKS)
    hi = (SHIPPED[NAMES[i + 1]] if i + 1 < len(NAMES)
          else (max(g for g, _ in SHIPPED.values()) + 1,
                napends.PRINTED_SETBACKS))
    return ((lo[0], hi[0]),
            (max(lo[1], napends.MIN_SETBACKS),
             min(hi[1], napends.PRINTED_SETBACKS)))


def reach(value, games, bounds, rung):
    """Which real cells sit near a demanded figure, on Prodigy.

    A demanded percentage is not a rung until a (goal, Setbacks) pair
    produces it, and until that pair is one the ladder may hold - see
    window().  A cell another rung already ships is excluded outright: two
    rungs dealing the identical deck for the identical goal is one rung
    with two names, however near the figure it lands.
    """
    (glo, ghi), (slo, shi) = bounds
    taken = set(gs for n, gs in SHIPPED.items() if n != rung)
    here = SHIPPED[rung]
    found = []
    for g in range(glo, ghi + 1):
        for s in range(slo, shi + 1):
            if (g, s) in taken:
                continue
            d = abs(napends.cell(g, s, games=games) - value)
            # TIES GO TO THE SMALLER MOVE, and this is not tidiness.
            # 4 Cr / 5 Sb and 5 Cr / 3 Sb came out level at 0.7 on the
            # first run of this file and the plain sort took the first
            # of them, which hands Hard STANDARD'S Credit goal and
            # NOBULOUS'S Setback count at once - legal on both axes,
            # and a rung that borrows a number from each neighbour
            # rather than sitting between them. The question being
            # asked is what the SMALLEST change to the ladder's shape
            # costs, so a cell one step from the shipped one beats a
            # cell two steps away at the same distance from the
            # figure, and a nearer figure still beats both.
            # BUCKETED TO HALF A POINT, because the surface cannot tell
            # finer than that and the first attempt at this tie-break
            # rounded to a HUNDREDTH - so 4 Cr / 5 Sb at 0.69 away and
            # 5 Cr / 3 Sb at 0.73 never tied, the smaller-move rule never
            # fired, and the run picked the two-axis cell again. At 3000
            # Prodigy games one standard error is about 0.9, so a third
            # of a point of "nearer" is noise being sorted on.
            axes = (g != here[0]) + (s != here[1])
            steps = abs(g - here[0]) + abs(s - here[1])
            found.append((round(d * 2) / 2.0, axes, steps, g, s))
    found.sort()
    return [(d, g, s) for d, _, _, g, s in found]


def fractions(rows):
    """Each tier as a fraction of its own solo cell.

    The figure that caught the 2026-11-27 Easy step. Comparable across rungs
    where the raw campaign cells are not: a rung whose campaign tiers keep
    far more of their solo cell than the other three has stopped stepping
    like them, and no column of the off table shows it.
    """
    print("%-10s %-9s %s" % ("level", "goal/sb",
                             "".join("%10s" % ("tier " + t)
                                     for t in TIERS[1:])))
    for n in NAMES:
        solo = rows[n][0]
        print("%-10s %-9s %s"
              % (n, "", "".join("%9.0f%%" % (100.0 * v / solo)
                                for v in rows[n][1:])))


def ladder(label, cells, games):
    """Measure one ladder and say everything that has to be true of it."""
    print("")
    print("-" * 74)
    print(label)
    print("-" * 74)
    rows = napends.confirm([(n, cells[n]) for n in NAMES], games)
    ok = napends.verdict(rows, label.lower())
    print("")
    print("  each tier as a fraction of its own solo cell:")
    fractions(rows)
    solo = tuple(rows[n][0] for n in NAMES)
    print("")
    print("  shape error %.1f against the target's %s"
          % (shape_error(peg.ladder_steps(solo)),
             " / ".join("%.1f" % v for v in TARGET_STEPS)))
    return rows, ok


def main():
    games = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    print("NAP'S SHAPE AGAINST THE TARGET - %s, %s"
          % (peg.PEG_FAMILY, peg.PEG_COLUMN))
    print("Shipped %s.  %d games a cell on the ladders, six Apprentices."
          % (" / ".join("%d/%d" % SHIPPED[n] for n in NAMES), games * 6))
    stale = claims()
    print("")
    want = demanded()

    print("=" * 74)
    print("IS THE ONE MOVE REACHABLE?  Prodigy, %d games, to LOCATE a cell"
          % games)
    print("=" * 74)
    hard_want = want["mid"][2]
    bounds = window("Hard")
    near = reach(hard_want, games, bounds, "Hard")
    print("Hard is asked for %.1f%%, and may hold %d-%d Credits with %d-%d "
          "Setbacks" % ((hard_want,) + bounds[0] + bounds[1]))
    print("without passing a neighbour on either axis.  The nearest cells:")
    for d, g, s in near[:4]:
        tag = "   SHIPS Hard" if (g, s) == SHIPPED["Hard"] else ""
        print("  %d Cr / %d Sb   %6.1f%% on Prodigy   %4.1f away%s"
              % (g, s, napends.cell(g, s, games=games), d, tag))
    d, g, s = near[0]
    if d > REACH_TOL:
        print("")
        print("NOT REACHABLE: the nearest cell is %.1f away and the "
              "tolerance is %.1f." % (d, REACH_TOL))
        print("The shape cannot be built out of the cells this game has.")
        return 1
    print("")
    print("REACHABLE at %d Cr / %d Sb, %.1f away on Prodigy." % (g, s, d))
    print("")

    # And the other scenario's demand, stated against the same board, so
    # the reader can see WHY only one of the three is pursued.
    std_want = want["ends"][1]
    std_near = reach(std_want, games, window("Standard"), "Standard")
    print("For contrast, pinning the two ENDS asks Standard for %.1f%%:"
          % std_want)
    for dd, gg, ss in std_near[:3]:
        print("  %d Cr / %d Sb   %6.1f%% on Prodigy   %4.1f away"
              % (gg, ss, napends.cell(gg, ss, games=games), dd))
    print("  the nearest is %.1f away, tolerance %.1f - and %s."
          % (std_near[0][0], REACH_TOL,
             "it is out of band" if not
             peg.BAND[0] <= napends.cell(std_near[0][1], std_near[0][2],
                                         games=games) <= peg.BAND[1]
             else "it is in band"))
    print("")

    print("=" * 74)
    print("THE TWO LADDERS, MEASURED - %d games a cell" % (games * 6))
    print("=" * 74)
    base, base_ok = ladder("AS IT SHIPS", SHIPPED, games)
    print("")
    print("  peg.py publishes %s for this ladder, from %s."
          % (" / ".join("%.1f" % v for v in NAP_NOW), peg.LADDERS["NAP"][1]))
    print("  measured here %s - the two samples agree to %.1f."
          % (" / ".join("%.1f" % base[n][0] for n in NAMES),
             max(abs(base[n][0] - v) for n, v in zip(NAMES, NAP_NOW))))

    cand = dict(SHIPPED)
    cand["Hard"] = (g, s)
    rows, ok = ladder("HARD ON ITS OWN TARGET - %d Cr / %d Sb" % (g, s), cand,
                      games)

    what_to_play((g, s), ok)
    return 0 if base_ok and not stale else 1


def what_to_play(cell, ok=True):
    """How to put the candidate rung on a table tonight, derived.

    Separate from main() so it can be re-printed without re-measuring, and
    because the cheapest route to the candidate depends on which axis moved.
    """
    g, s = cell
    og, os_ = SHIPPED["Hard"]
    print("")
    print("=" * 74)
    print("WHAT TO PLAY")
    print("=" * 74)
    how = []
    if s != os_:
        how.append("%d Setback%s in the deck instead of %d"
                   % (s, "" if s == 1 else "s", os_))
    if g != og:
        how.append("a Credit goal of %d instead of %d" % (g, og))
    # ONCE THE CANDIDATE IS THE SHIPPED CELL there is nothing to set up,
    # and the sentence this used to build came out as "...with ." - the
    # cost of deriving prose from a difference that can be zero. It is a
    # real state now rather than a hypothetical one: the move landed on
    # 2026-11-30, so every run from here takes this branch until a later
    # re-peg moves Hard again.
    if not how:
        print("Standard, then Hard, then NOBULOUS - this cell SHIPS.")
        print("Nothing to set up: nap.LEVELS, rules/nap.html, NAP_DIFF in")
        print("tts/lua.lua and the mod's quick reference all deal %d Cr / "
              "%d Sb" % (g, s))
        print("at Hard, so pick Hard on the panel and play it.")
        return
    print("Standard, then Hard, then HARD AGAIN with %s." % " and ".join(how))
    print("")
    # If the candidate's deck is one the mod already deals, the whole
    # experiment is a rung already on the panel played to a different
    # number - no card is touched and nothing is reconfigured.
    twin = [n for n in NAMES if n != "Hard" and SHIPPED[n][1] == s]
    if twin and g != SHIPPED[twin[0]][0]:
        t = twin[0]
        print("AND THE THIRD GAME NEEDS NO SETUP AT ALL.  %d Setbacks is"
              % s)
        print("%s's own deck, so the candidate rung IS %s dealt and played"
              % (t, t))
        print("to %d Credits instead of %d.  Pick %s on the panel and sit"
              % (g, SHIPPED[t][0], t))
        print("the Final Exam one Credit late.  THE MOD NEVER ENFORCES THE")
        print("GOAL, IT ONLY PRINTS IT - all three places lua.lua reads")
        print("NAP_DIFF's first number write it into text (the setup line,")
        print("the Credit counter, the Preparation instruction) and the")
        print("deck depends on the SETBACK count alone.  The exam pool is")
        print("built from the Credits you actually earned, by subject, so")
        print("it is right without being told the goal.")
        print("")
        print("ONE THING TO WATCH, because it hands out a free die: the")
        print("Preparation panel will say 'one more per Credit ABOVE %d'."
              % SHIPPED[t][0])
        print("Read it as above %d.  Everything else can be ignored." % g)
        print("")
    print("THE QUESTION IS NOT WHICH CELL IS NEARER A NUMBER; both are")
    print("measured above.  It is whether the step up from Standard should")
    print("be SMALLER than the step up from Hard - which is what BAT's")
    print("shape says, and what pegging four rungs separately never")
    print("produced.  Play it and say which of the two felt like a ladder.")
    if not ok:
        print("")
        print("NOTE: the candidate FAILED a shape check above.  Read that")
        print("first - a reshaped ladder that inverts is not a candidate.")


if __name__ == "__main__":
    sys.exit(main())
