# -*- coding: utf-8 -*-
"""DOES ANY ONE APPRENTICE'S TIER CELL STAND ABOVE ITS OWN SOLO CELL?

THE AXIS NOTHING ELSE SEES. The campaign's rule is that a tier must never
make its own game easier, and two harnesses assert it - napm.tier_inversions
and aosatt's tier guard - but BOTH READ A CELL, and NAP's cell is the mean of
the six Apprentices (napgrid.cell, and napm.cell says in as many words that it
must match). So an Apprentice whose Tier III stands above its own solo cell
passes every check in the tree while the mean reads clean. napgrid.py's own
per-Apprentice band check is the other half of the gap: it runs at STANDARD
with NO TIER, so it cannot see a tier either.

This is aostech.py's situation in NAP, and it was found the same way - by a
probe that measured one Apprentice and was mistaken for a cell. On 2027-01-01
a 2400-game read of PRODIGY alone put Nobulous Tier III at 24.04% against a
solo 21.79%, which is an inversion, and napgrid's own 3334 games an Apprentice
put THREE of the six above their solo cells. None of it survived a sample that
could resolve it. See napapp.txt.

IT IS A RULE GUARD AND NOT AN ACCEPTED-STATE GUARD, which is the one place it
differs from aostech.py. That file pins a spread Jon accepted, at the figures
he accepted it at, because a spread is a design property somebody has to rule
on. An inversion is not: rules/nrj.html states the tiers make the game harder,
so there is no figure to bless and nothing to pin. The guard asserts the rule
and prints the table; it deliberately does NOT pin a margin, because the two
Apprentices nearest the line read +0.3 and +1.0 on two seeds and a pin on a
figure that moves by 0.7 between seeds is peg.noise_band's own false-positive
story over again.

THE RUNG IS NOBULOUS because that is where the margin is thin: the mean
margins are about 12.6 / 8.8 / 7.2 at Easy, Standard and Hard and about 0.5 at
Nobulous. SO THE GUARD CANNOT SEE AN INVERSION AT THE OTHER THREE RUNGS, and
that limit is the price of running in a minute and a half rather than six. The
full reading takes the rungs as arguments.

ONE STREAM PER GAME, so every tier of an Apprentice plays the SAME games.
nap.run() draws a whole cell from ONE random.Random, which pairs the first
game and nothing after it - once a tier consumes a different amount of
randomness every later game diverges. Seeding per game is what makes a
solo-against-tier comparison readable, and it costs nothing: the figures match
napgrid's in expectation, they are simply not the same sequence of games.
That also makes peg.noise_band CONSERVATIVE here, since it treats the two
cells as independent; there is no general way to say by how much, which is
why the band is used as it stands rather than discounted.

  python napapp.py check                 the guard, ~72,000 games, ~90s
  python napapp.py prove                 feed the guard bent tables only
  python napapp.py <games> [rungs...]    the full reading

argv[1] games an Apprentice a tier; argv[2:] the rungs, default Nobulous.
Run from simulation/ so `import nap` resolves.
"""
import random
import sys

import nap
import peg

GUARD_GAMES = 3000
GUARD_SEED = 20          # napgrid's own, so the solo column is comparable
GUARD_RUNG = "Nobulous"
SIGMA = 3.0


def cells(rung, games, seed=GUARD_SEED):
    """{(Apprentice, tier): win%} at one rung, one stream per game.

    The rng seed carries the Apprentice and the game index and NOT the tier,
    so an Apprentice's four tier columns are the same games played under
    different overlays.
    """
    keep = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
    nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[rung]
    out = {}
    try:
        for ai, app in enumerate(nap.APPRENTICES):
            for tier in nap.TIERS:
                w = 0
                for i in range(games):
                    rng = random.Random((seed * 7919 + ai * 104729)
                                        * 100003 + i)
                    if nap.Game(app, "-1", rng, tier).play():
                        w += 1
                out[(app, tier)] = 100.0 * w / games
            sys.stdout.write(".")
            sys.stdout.flush()
    finally:
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = keep
    return out


def inversions(cel, games, sigma=SIGMA):
    """THE GUARD. No Apprentice's tier may stand above its own solo cell.

    IT CATCHES GROSS INVERSIONS AND NOT FINE ONES. At 3000 games the band is
    about 3.9 points, so the +1.0 Lab Rat reads on one seed would pass - and
    should, since it reads +0.3 on another. The printed table is where a
    consistent small tilt is read, by a human, across arms; that is the
    division of labour peg.noise_band's docstring sets out and this file keeps.
    """
    slack = peg.noise_band(games, sigma)
    bad = []
    for app in nap.APPRENTICES:
        solo = cel[(app, "none")]
        for tier in nap.TIERS[1:]:
            win = cel[(app, tier)]
            if win > solo + slack:
                bad.append("%s tier %s wins %.1f%% against its own solo "
                           "%.1f%% (band %.1f)"
                           % (app, tier, win, solo, slack))
    return bad


def prove():
    """Feed the guard a flat table and two bent ones, so its silence means
    something. Proved to reject rather than assumed to, and proved at BOTH
    EDGES - a guard shown only a gross case says nothing about where it sits.
    """
    out = []
    n = GUARD_GAMES
    flat = dict(((a, t), 20.0) for a in nap.APPRENTICES for t in nap.TIERS)
    if inversions(flat, n):
        out.append("the guard complains about a flat table")
    band = peg.noise_band(n, SIGMA)
    for d, want in ((band * 0.5, False), (band * 2.0, True)):
        for app, tier in ((nap.APPRENTICES[0], "III"),
                          (nap.APPRENTICES[4], "I")):
            bent = dict(flat)
            bent[(app, tier)] = 20.0 + d
            if bool(inversions(bent, n)) is not want:
                out.append("the guard %s %s tier %s standing %.1f above its "
                           "solo cell (band %.1f)"
                           % ("misses" if want else "fires on", app, tier,
                              d, band))
    # A LOWER tier cell is the whole point and must never complain.
    sunk = dict(flat)
    sunk[(nap.APPRENTICES[2], "II")] = 20.0 - band * 4.0
    if inversions(sunk, n):
        out.append("the guard complains about a tier BELOW its solo cell")
    return out


def table(rung, games, seed=GUARD_SEED):
    """The printed arm. THE TABLE IS THE POINT; the assertion catches only
    the gross case."""
    band = peg.noise_band(games, SIGMA)
    print("  %s  %d Cr / %d Sb.  %d games an Apprentice a tier, seed %d."
          % ((rung,) + nap.LEVELS[rung] + (games, seed)))
    print("  two cells of this size differ by up to %.1f points on noise"
          " alone, so read a" % band)
    print("  smaller gap as nothing.  One stream per game, so an"
          " Apprentice's four columns")
    print("  are the same games under different overlays.")
    sys.stdout.write("  ")
    cel = cells(rung, games, seed)
    print()
    print("  %-14s %8s %8s %8s %8s   %8s"
          % ("Apprentice", "no NRJ", "Tier I", "Tier II", "Tier III",
             "III - none"))
    for app in nap.APPRENTICES:
        row = [cel[(app, t)] for t in nap.TIERS]
        print("  %-14s %7.1f%% %7.1f%% %7.1f%% %7.1f%%   %+8.1f"
              % ((app,) + tuple(row) + (row[3] - row[0],)))
    means = [sum(cel[(a, t)] for a in nap.APPRENTICES) / len(nap.APPRENTICES)
             for t in nap.TIERS]
    print("  %-14s %7.1f%% %7.1f%% %7.1f%% %7.1f%%   %+8.1f"
          % (("MEAN = the cell",) + tuple(means) + (means[3] - means[0],)))
    worst = max(nap.APPRENTICES,
                key=lambda a: max(cel[(a, t)] - cel[(a, "none")]
                                  for t in nap.TIERS[1:]))
    gap = max(cel[(worst, t)] - cel[(worst, "none")] for t in nap.TIERS[1:])
    print()
    print("  nearest the line: %s, %+.1f against its own solo cell"
          % (worst, gap))
    return cel


def main():
    args = sys.argv[1:]
    if args and args[0] == "prove":
        bad = prove()
        for line in bad:
            print("  FAIL %s" % line)
        print("napapp.prove: %d failed" % len(bad))
        sys.exit(len(bad))

    guard = not args or args[0] == "check"
    games = GUARD_GAMES if guard else int(args[0])
    rungs = [GUARD_RUNG] if guard else (args[1:] or [GUARD_RUNG])
    for r in rungs:
        if r not in nap.LEVELS:
            print("no such rung: %s" % r)
            sys.exit(2)

    bad = []
    if guard:
        # The guard proves itself before it measures anything: a silent
        # assertion nobody has seen reject is not evidence.
        bad += prove()
        for line in bad:
            print("  FAIL %s" % line)
        print("guard proved to reject: %s"
              % ("NO - see above" if bad else "yes, both edges"))
        print()

    for r in rungs:
        cel = table(r, games)
        found = inversions(cel, games)
        for line in found:
            print("  FAIL %s" % line)
        if not found:
            print("  ok  no Apprentice's tier stands above its own solo"
                  " cell at %s." % r)
        bad += found
        print()
        sys.stdout.flush()

    print("%d failure(s)" % len(bad))
    sys.exit(len(bad))


if __name__ == "__main__":
    main()
