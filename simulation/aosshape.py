# -*- coding: utf-8 -*-
"""DOES AoS WANT BAT'S SHAPE AS WELL AS BAT'S LEVEL?

    python aosshape.py            # 400 games a Technician on the surface
    python aosshape.py 800        # slower, tighter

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
    ("AoS's shape error is 11.9",
     lambda: round(shape_error(peg.ladder_steps(AOS_NOW)), 1) == 11.9),
    ("AoS's span is 41.8 against the target's 49.3",
     lambda: round(AOS_NOW[0] - AOS_NOW[3], 1) == 41.8
     and round(sum(TARGET_STEPS), 1) == 49.3),
    ("so no AoS ladder with these ends can score better than 7.5",
     lambda: round(floor_error(AOS_NOW), 1) == 7.5),
    ("which leaves 4.4 points available and not a tenth more",
     lambda: round(shape_error(peg.ladder_steps(AOS_NOW))
                   - floor_error(AOS_NOW), 1) == 4.4),
    ("exactly one step breaks its target step, the MIDDLE one, by 2.2",
     lambda: [(i, round(d, 1)) for i, d in over_budget(AOS_NOW)]
     == [(1, 2.2)]),
    ("Standard's route runs 46.3% to 50.1%",
     lambda: [round(v, 1) for v in window(AOS_NOW, "Standard")[:2]]
     == [46.3, 50.1]),
    ("...and the BAND clips its bottom by 0.7, leaving 47.0% to 50.1%",
     lambda: round(peg.BAND[0] - window(AOS_NOW, "Standard")[0], 1) == 0.7
     and window(AOS_NOW, "Standard")[1] <= peg.BAND[1]),
    ("...so only the TOP of it beats where Standard ships, +1.9 to -0.3",
     lambda: round(AOS_NOW[1] - TARGET[1], 1) == 1.9
     and round(window(AOS_NOW, "Standard")[1] - TARGET[1], 1) == -0.3
     and abs(peg.BAND[0] - TARGET[1]) > abs(AOS_NOW[1] - TARGET[1])),
    ("Hard's route runs 40.4% to 41.9%, every cell of it +1.9 or worse",
     lambda: [round(v, 1) for v in window(AOS_NOW, "Hard")[:2]]
     == [40.4, 41.9]
     and round(window(AOS_NOW, "Hard")[0] - TARGET[2], 1) >= 1.9),
    ("...where Hard lands today, at -0.3",
     lambda: round(AOS_NOW[2] - TARGET[2], 1) == -0.3),
    ("the class-floor ruling still holds in aos.LEVELS, so the ends are pinned",
     lambda: all(SHIPPED[n][1] >= 1 and SHIPPED[n][2] >= 1 for n in NAMES)),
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
        rows.append((m, w, da, lo - REACH_TOL <= w <= hi + REACH_TOL,
                     da <= ship_da + 0.05))
        print("  %-10s %6.1f%%  deal-again %5.1f%%  %s"
              % ("%d/%d/%d/%d" % m, w, da,
                 "IN WINDOW" if lo - REACH_TOL <= w <= hi + REACH_TOL
                 else ""), flush=True)
    inside = [r for r in rows if r[3] and r[4]]
    inside.sort(key=lambda r: abs(r[1] - TARGET[NAMES.index(rung)]))
    return rows, inside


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


def main():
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
        clip = (max(win[0], peg.BAND[0]), min(win[1], peg.BAND[1]))
        if clip != win:
            print("%-9s THE BAND CLIPS IT to %.1f%% - %.1f%%: %s"
                  % ("", clip[0], clip[1],
                     "the band pins Standard and nothing else"
                     if rung == "Standard" else "outside Standard the band "
                     "says nothing, so this is a guide"))
        routes[rung] = clip if rung == "Standard" else win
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
        rows, inside = reach(rung, routes[rung], games)
        print("")
        if not inside:
            over = [r for r in rows if r[3] and not r[4]]
            print("  NOTHING REACHABLE at %s: %d of %d cells land in the "
                  "window" % (rung, len([r for r in rows if r[3]]), len(rows)))
            if over:
                print("  and %d of those are refused for re-dealing more "
                      "often than the rung does." % len(over))
            continue
        print("  REACHABLE at %s.  The nearest to its own target, of the %d "
              "in window:" % (rung, len(inside)))
        for m, w, da, _, _ in inside[:4]:
            print("    %-10s %6.1f%%  %+5.1f off target  deal-again %5.1f%%"
                  % ("%d/%d/%d/%d" % m, w, w - TARGET[NAMES.index(rung)], da))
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
