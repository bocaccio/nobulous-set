# -*- coding: utf-8 -*-
"""DOES NRJ WANT BAT'S SHAPE AS WELL AS BAT'S LEVEL?

    python nrjshape.py              # the arithmetic, no games
    python nrjshape.py cells        # re-measure Hard's reachable cells

THE THIRD AND LAST FAMILY TO BE ASKED, 2026-12-01.  napshape.py closed it
for NAP on 2026-11-30 (Hard stepped, 12.0 -> 8.4) and aosshape.py closed
it for AoS the next day (Standard stepped, 11.9 -> 7.5, which is its
floor).  NOTHING HERE SHIPS.  The answer is of a different kind from the
other two, and the part that matters is a RULES question, not a number.

FIRST, THE QUESTION IS ILL-POSED FOR MOST OF NRJ, and saying so is half
the answer.  "NRJ" is the campaign supplement and it covers two different
things:

  * THE TIER STRUCTURE - Tier I / II / III overlaying NAP, AoS and BAT.
    These have NO declared win-rate aim anywhere in the repository. What
    they have is STRUCTURAL constraints: monotone, every tier below its
    own solo cell, Tier III above Tier II, and "a tier standing above its
    solo cell is the one shape a tier may never have" (nap.py). A shape
    error is the summed distance between a ladder's steps and A TARGET'S
    steps, so with no target step list there is no shape question here at
    all. It would have to be invented first, and inventing a target to
    measure against is the failure peg.py exists to prevent.
  * THE IMPOSTER FINALE - four difficulties with an explicit four-rung
    aim. This is the one NRJ ladder the question can be put to, and the
    rest of this file is about it. simulation/nrj.py is SUPERSEDED (its
    own docstring says so); finale.py is the shipping model.

AND THE FINALE IS NOT PEGGED TO BAT, BY DECISION.  It aims at
50 / 40 / 30 / 20 and not at the 47-57% community band, because a finale
is replayed on its own and the band was set for a campaign game.
peg.UNPEGGED records it, with that reason, so that nobody applies HOUSE or
BAND to it by reflex - peg.py said nothing at all about the finale until
this file was written. So "the shape question" splits in two, and the two
readings have different answers:

READING ONE - BAT'S SHAPE.  THERE IS NO MOVE IN IT, and the arithmetic
says so without a single game being played.  The finale steps
9.1 / 6.6 / 10.9 against BAT's 20.1 / 11.9 / 17.3, which scores 22.7 -
AND ITS FLOOR AGAINST BAT IS ALSO 22.7.  over_budget() is empty: every
step is already at or under its BAT step, which is the equality case.
The whole 22.7 is the SPAN, 26.6 against 49.3. So asking the finale for
BAT's shape is not asking it to rearrange anything; it is asking it to
stop being a 50/40/30/20 ladder and become a 49-point one. That is a
re-peg, not a shape move, and it is refused here on the grounds already
recorded in peg.UNPEGGED. THE 22.7 IS NOT A DEFECT and should never be
quoted as one.

READING TWO - ITS OWN SHAPE, which is the real question.  Against its own
even 10 / 10 / 10 the finale scores 5.2 with a floor of 3.4, so

    1.8 POINTS ARE AVAILABLE, AND THE WHOLE 1.8 IS STEP THREE.

Hard to Nobulous is 10.9 where the aim allows 10.0.  Steps one and two
are 9.1 and 6.6, both under.  So the only shape question the finale has
is whether HARD AND NOBULOUS COME 0.9 POINTS CLOSER TOGETHER, and the
ends are not part of it.

WHICH GIVES HARD A WINDOW, and it is not derived the way AoS's was - the
budget here is so small that only one rung can carry it.  Holding the
other three still, Hard must fall by between 0.9 and 3.4 points to put
every step at or under its aim: 29.6% to 32.1%.  Hard reads 33.0%.
AND HARD'S OWN AIM, 30.0%, IS INSIDE THAT WINDOW, so shape and level want
the same thing at the same rung - the NAP Hard situation for the third
time, and the third time it has been the rung in third place.

SO EVERYTHING TURNS ON WHETHER A CELL EXISTS AT 29.6% TO 32.1%, and that
is decided by a rule whose CODE AND COMMENT DO NOT AGREE.  In
generator/check_app_sync.py, "no rung starts with nothing the opening
window can apply":

    the code     all(c[0] < 4 and c[1] < 4 ...)
                 -> y <= 3 AND g <= 3. Every rung keeps a yellow AND a
                    green. Dice cap 14, and (3,3,4,4) is the ONLY spread
                    at 14.
    the comment  "a rung that exhausts all four yellow AND all four
                 green begins holding only the red die"
                 -> only y = 4 AND g = 4 is harmful. Cap 15, with SEVEN
                    spreads at 14 and two at 15.

THE CODE IS STRICTER THAN THE HARM IT CITES.  The attention opens on
Yellow with a Yellow+Green window; a rung that empties all four green
while keeping yellows still has something to apply, so the described
harm - session 1 skipped rather than hard - needs BOTH colours gone.
The stronger rule may still be the one wanted, and it is the one the
ladder was cut under and the one that ships. But it is not free, because
IT IS WHAT DECIDES THIS QUESTION:

  UNDER THE CODE'S RULE THERE IS NO MOVE.  (3,3,4,4) is the only 14-dice
  spread, 14 is the cap, and a rung cannot take FEWER dice to get harder.
  So Hard's only remaining axis is Health, whose step there is 10.9 -
  33.0% at 4 HP, 22.1% at 3 - which is TWELVE TIMES the 0.9 needed. The
  1.8 is then granularity and not a design choice, exactly as NAP's +1.5
  overshoot is, and it should be recorded the same way.

  UNDER THE COMMENT'S RULE FIVE CELLS REACH IT.  Measured at the
  published 30,000 games a cell, every 14-dice spread lands 31.6% to
  32.2% and five of them are inside the window. See CELLS below.

AND THE FIVE ARE NOT INTERCHANGEABLE, which no win rate shows.  Three
empty all four GREEN and two empty all four YELLOW, and the attention
wheel OPENS on yellow - so the two that empty yellow are the more
dangerous pair whatever they measure. If the rule ever loosens, the cell
to take is (3,4,4,3) at 31.9%: it empties green rather than yellow, it is
ONE DIE moved from purple to green off the shipped spread, and it sits
1.2 points inside the window with room to spare.

BUT IT WOULD BREAK THE SHARED DICE ROW, and that is a real cost the
arithmetic cannot see.  The top three rungs deal the same (3,3,4,4) today
and that is deliberate: the table's story is that the dice run out and
after that it costs you Health. Giving Hard a spread of its own tells a
muddier story for 0.9 points of shape and 1.1 of level.

THE SAMPLE.  finale.run(seed=, START_TIRED=(y,g,b,p), HEALTH=n) at
GAMES=6000 over SEEDS=(11,23,47,101,7) is 30,000 games a cell, about 21
seconds, and it is the published sample - section 8 of finale.txt uses
exactly it. The harness reproduced the shipped Hard at 33.0% to the
tenth, which is the control. run() reseeds per call like aos.run, so
every cell plays one shared stream, but it averages FIVE of them, which
is what the AoS study did not have.
"""
import sys

import finale
import peg

# DERIVED, NOT TYPED - peg.py owns the finale's aim and its measurement,
# and finale.py owns the cells. Nothing about the ladder is written here.
AIM, FINALE, SRC, HOW, WHY = peg.UNPEGGED["NRJ finale"]
SHIPPED = dict(finale.LADDER)
HEALTH = dict(finale.LADDER_HEALTH)
NAMES = ("easy", "standard", "hard", "nobulous")

# THE ARITHMETIC BELONGS TO peg.py AND IS CALLED, NOT COPIED - the same
# rule napshape.py and aosshape.py follow, and the reason peg's three
# functions took an optional target on 2026-12-01: the finale is measured
# against its own aim, and a second copy of the arithmetic with a
# different constant in it is exactly the failure peg.shape_floor's
# docstring forbids.
floor_error = peg.shape_floor
over_budget = peg.over_budget
shape_error = peg.shape_error

POOL = 4           # four dice of each colour; the single red is never taken

# HARD'S REACHABLE CELLS, measured at the published 30,000 games a cell by
# `python nrjshape.py cells` and published in nrjshape.txt. Typed here so
# the claims can assert them; re-run the mode to re-derive.
CELLS = {(2, 4, 4, 4): 31.7, (3, 3, 4, 4): 33.0, (3, 4, 3, 4): 31.6,
         (3, 4, 4, 3): 31.9, (4, 2, 4, 4): 32.1, (4, 3, 3, 4): 32.2,
         (4, 3, 4, 3): 32.0, (3, 4, 4, 4): 27.3, (4, 3, 4, 4): 27.1}

# The cell to take IF the rule ever loosens - green rather than yellow,
# one die off the shipped spread. Nothing ships on it today.
CANDIDATE = (3, 4, 4, 3)


def strict(c):
    """The rule check_app_sync.py's CODE enforces: keep a yellow AND a green."""
    return c[0] < POOL and c[1] < POOL


def loose(c):
    """The rule its COMMENT argues for: only both colours gone is harmful."""
    return not (c[0] >= POOL and c[1] >= POOL)


def spreads(ok, total=None):
    """Every (y,g,b,p) the given rule permits, optionally at one total."""
    return sorted(c for c in (
        (y, g, b, p)
        for y in range(POOL + 1) for g in range(POOL + 1)
        for b in range(POOL + 1) for p in range(POOL + 1))
        if ok(c) and (total is None or sum(c) == total))


def cap(ok):
    """The most dice a rung may exhaust under the given rule."""
    return max(sum(c) for c in spreads(ok))


def window():
    """The win rates HARD may hold to put the finale on its own floor.

    Derived from the other three rungs held still: every step at or under
    its aim step. Hard is the only rung that can carry this budget - it
    is the only one both of the over-budget step's neighbours - so unlike
    aosshape.window() this takes no rung argument.
    """
    aim = peg.ladder_steps(AIM)
    lo = FINALE[1] - aim[1]          # Standard - Hard <= aim step two
    hi = FINALE[3] + aim[2]          # Hard - Nobulous <= aim step three
    return (lo, hi)


def available():
    """How far the finale is above its own floor, and against BAT."""
    return (shape_error(FINALE, AIM) - floor_error(FINALE, AIM),
            shape_error(FINALE) - floor_error(FINALE))


CLAIMS = (
    # ---------------------------------------------- the question's framing
    ("the finale is NOT in peg.LADDERS, because it is not pegged to HOUSE",
     lambda: "NRJ" not in peg.LADDERS
     and not any("finale" in k.lower() for k in peg.LADDERS)
     and "NRJ finale" in peg.UNPEGGED),
    ("...and its aim is 50 / 40 / 30 / 20, not the 47-57% band",
     lambda: AIM == (50.0, 40.0, 30.0, 20.0)
     and not (peg.BAND[0] <= AIM[3] <= peg.BAND[1])),
    ("the live ladder is 48.7 / 39.6 / 33.0 / 22.1",
     lambda: FINALE == (48.7, 39.6, 33.0, 22.1)
     and SRC == "simulation/finale.txt"),

    # ------------------------------------------- reading one: BAT's shape
    ("against BAT the finale scores 22.7 AND its floor is 22.7",
     lambda: round(shape_error(FINALE), 1) == 22.7
     and round(floor_error(FINALE), 1) == 22.7),
    ("...so nothing is over budget against BAT and there is no move in it",
     lambda: over_budget(FINALE) == []
     and round(available()[1], 1) == 0.0),
    ("...and the whole 22.7 is the span, 26.6 against 49.3",
     lambda: round(FINALE[0] - FINALE[3], 1) == 26.6
     and round(sum(peg.ladder_steps(peg.house_tuple())), 1) == 49.3
     and round(49.3 - 26.6, 1) == 22.7),

    # ------------------------------------------ reading two: its own shape
    ("against its own aim it scores 5.2 with a floor of 3.4",
     lambda: round(shape_error(FINALE, AIM), 1) == 5.2
     and round(floor_error(FINALE, AIM), 1) == 3.4),
    ("...leaving 1.8 available and not a tenth more",
     lambda: round(available()[0], 1) == 1.8),
    ("exactly one step breaks its aim step, the THIRD one, by 0.9",
     lambda: [(i, round(d, 1))
              for i, d in over_budget(FINALE, target=AIM)] == [(2, 0.9)]),
    ("the aim steps evenly, 10 / 10 / 10, where BAT does not",
     lambda: [round(v, 1) for v in peg.ladder_steps(AIM)] == [10.0] * 3
     and [round(v, 1) for v in peg.ladder_steps(peg.house_tuple())]
     == [20.1, 11.9, 17.3]),

    # ----------------------------------------------------- Hard's window
    ("Hard's window to reach the floor is 29.6% to 32.1%",
     lambda: [round(v, 1) for v in window()] == [29.6, 32.1]),
    ("...and Hard's own aim of 30.0% is INSIDE it, so shape and level agree",
     lambda: window()[0] <= AIM[2] <= window()[1]),
    ("...where Hard reads 33.0%, which is 0.9 above the top",
     lambda: FINALE[2] == 33.0
     and round(FINALE[2] - window()[1], 1) == 0.9),

    # ------------------------------------------------- and the rule decides
    ("the code's rule caps the dice at 14",
     lambda: cap(strict) == 14),
    ("...where (3,3,4,4) is the ONLY spread, so Hard has no dice move",
     lambda: spreads(strict, 14) == [(3, 3, 4, 4)]
     and SHIPPED["hard"] == (3, 3, 4, 4)),
    ("...leaving only Health, whose step at Hard is 10.9",
     lambda: HEALTH["hard"] == 4 and HEALTH["nobulous"] == 3
     and SHIPPED["nobulous"] == SHIPPED["hard"]
     and round(FINALE[2] - FINALE[3], 1) == 10.9),
    ("...which is twelve times the 0.9 the shape wants",
     lambda: round((FINALE[2] - FINALE[3])
                   / over_budget(FINALE, target=AIM)[0][1]) == 12),
    ("the comment's rule caps them at 15 and allows seven spreads at 14",
     lambda: cap(loose) == 15 and len(spreads(loose, 14)) == 7),
    ("every cell measured is one the comment allows and the code refuses,"
     " bar the shipped one",
     lambda: all(loose(c) for c in CELLS)
     and [c for c in CELLS if strict(c)] == [(3, 3, 4, 4)]),
    ("FIVE cells land inside the window and every one of them is non-strict",
     lambda: sorted(c for c, v in CELLS.items()
                    if window()[0] <= v <= window()[1])
     == [(2, 4, 4, 4), (3, 4, 3, 4), (3, 4, 4, 3), (4, 2, 4, 4),
         (4, 3, 4, 3)]
     and not any(strict(c) for c, v in CELLS.items()
                 if window()[0] <= v <= window()[1])),
    ("...and the shipped spread is the EASIEST at 14 dice, by keeping both",
     lambda: CELLS[SHIPPED["hard"]]
     == max(v for c, v in CELLS.items() if sum(c) == 14)),
    ("the candidate empties GREEN, not the yellow the wheel opens on",
     lambda: CANDIDATE[1] == POOL and CANDIDATE[0] < POOL
     and window()[0] <= CELLS[CANDIDATE] <= window()[1]),
    ("...and is one die off the shipped spread, purple to green",
     lambda: sum(abs(a - b) for a, b
                 in zip(CANDIDATE, SHIPPED["hard"])) == 2
     and sum(CANDIDATE) == sum(SHIPPED["hard"])),
    ("...but it would break the dice row the top three rungs share",
     lambda: SHIPPED["standard"] == SHIPPED["hard"] == SHIPPED["nobulous"]
     and CANDIDATE != SHIPPED["standard"]),

    # THE ARITHMETIC IS peg'S BY IDENTITY, not by agreement, which is a
    # stronger claim than napshape.py and aosshape.py can make - they
    # keep a shim taking a step list, this file passes ladders straight
    # through. check_app_sync.py's one-owner check wants to see peg's
    # version CALLED and not merely named, so this claim calls it.
    ("peg.py owns the shape arithmetic and this file only aliases it",
     lambda: shape_error is peg.shape_error
     and floor_error is peg.shape_floor
     and over_budget is peg.over_budget
     and round(peg.shape_error(FINALE, AIM), 1) == 5.2
     and round(peg.shape_error(FINALE), 1) == 22.7),

    # -------------------------------------- and the tiers have no question
    ("nothing in peg declares an aim for the campaign TIERS",
     lambda: len(peg.UNPEGGED) == 1
     and all("tier" not in k.lower() for k in peg.UNPEGGED)
     and all("tier" not in k.lower() for k in peg.LADDERS)),
)


def claims():
    """Assert the docstring against the live modules.  Returns failures."""
    bad = [t for t, p in CLAIMS if not p()]
    for t in bad:
        print("  DOCSTRING STALE: %s" % t)
    if not bad:
        print("Docstring checked: %d typed figures re-derived from peg.py, "
              "finale.py and agreed." % len(CLAIMS))
    return bad


def report():
    """The arithmetic, no games."""
    aim = peg.ladder_steps(AIM)
    print("NRJ's one ladder with an aim: the Imposter finale.")
    print("  aim      %s   steps %s"
          % (" / ".join("%.0f%%" % v for v in AIM),
             " / ".join("%.1f" % v for v in aim)))
    print("  reads    %s   steps %s"
          % (" / ".join("%.1f%%" % v for v in FINALE),
             " / ".join("%.1f" % v for v in peg.ladder_steps(FINALE))))
    print("  off      %s"
          % " / ".join("%+.1f" % (g - a) for g, a in zip(FINALE, AIM)))
    print("")
    for label, tgt in (("its own aim", AIM), ("BAT (peg.HOUSE)", None)):
        e = shape_error(FINALE, tgt) if tgt else shape_error(FINALE)
        f = floor_error(FINALE, tgt) if tgt else floor_error(FINALE)
        ob = over_budget(FINALE, target=tgt)
        print("  against %-16s shape %4.1f   floor %4.1f   available %4.1f"
              % (label, e, f, e - f))
        print("      over budget: %s"
              % ([(i, round(d, 1)) for i, d in ob] or
                 "none - ON THE FLOOR, so there is no move in this reading"))
    lo, hi = window()
    print("")
    print("  HARD'S WINDOW to put the ladder on its own floor: %.1f%% to "
          "%.1f%%" % (lo, hi))
    print("  Hard reads %.1f%%, which is %.1f above the top; its aim of "
          "%.0f%% is inside." % (FINALE[2], FINALE[2] - hi, AIM[2]))
    print("")
    print("  THE RULE DECIDES IT:")
    for name, ok in (("code   (keeps a yellow AND a green)", strict),
                     ("comment(only both gone is harmful)", loose)):
        print("    %s  cap %d dice, %d spread(s) at 14"
              % (name, cap(ok), len(spreads(ok, 14))))
    print("")
    print("    %-12s %4s %8s %8s %s"
          % ("y  g  b  p", "n", "win", "strict?", "in window?"))
    for c in sorted(CELLS, key=lambda k: (sum(k), CELLS[k])):
        print("    %-12s %4d %7.1f%% %8s %s"
              % ("%d  %d  %d  %d" % c, sum(c), CELLS[c],
                 "yes" if strict(c) else "NO",
                 "YES" if lo <= CELLS[c] <= hi else ""))
    print("")
    print("  Under the code's rule NO MOVE EXISTS - Health's step at Hard "
          "is %.1f." % (FINALE[2] - FINALE[3]))
    print("  Under the comment's, %d cells reach it; %s at %.1f%% is the "
          "one to take."
          % (sum(1 for c, v in CELLS.items() if lo <= v <= hi),
             "%d/%d/%d/%d" % CANDIDATE, CELLS[CANDIDATE]))
    print("  NOTHING HERE SHIPS. The rule is a question for Jon.")


def cells(games=None):
    """Re-measure every 14- and 15-dice spread at Hard's Health."""
    hp = HEALTH["hard"]
    kw = {} if games is None else {"games": games}
    lo, hi = window()
    print("Hard at HP=%d, %s games x %d seeds, window %.1f%%-%.1f%%"
          % (hp, games or finale.GAMES, len(finale.SEEDS), lo, hi))
    out = {}
    for c in [c for c in spreads(loose) if sum(c) in (14, 15)]:
        v = sum(finale.run(seed=sd, START_TIRED=c, HEALTH=hp, **kw)
                for sd in finale.SEEDS) / len(finale.SEEDS)
        out[c] = v
        print("    %-12s %4d %7.1f%% %8s %s"
              % ("%d  %d  %d  %d" % c, sum(c), v,
                 "yes" if strict(c) else "NO",
                 "YES" if lo <= v <= hi else ""), flush=True)
    drift = [(c, CELLS[c], v) for c, v in out.items()
             if c in CELLS and abs(CELLS[c] - v) > 0.05]
    if drift:
        print("  TYPED CELLS HAVE DRIFTED: %s" % drift)
    return out


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == "cells":
        bad = claims()
        cells(int(argv[1]) if len(argv) > 1 else None)
        return 1 if bad else 0
    report()
    print("")
    return 1 if claims() else 0


if __name__ == "__main__":
    sys.exit(main())
