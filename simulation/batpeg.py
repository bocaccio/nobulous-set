# -*- coding: utf-8 -*-
"""THE PEG, RE-MEASURED FROM BAT AS IT SHIPS - AND ON THE RIGHT COLUMN.

TWO THINGS WERE WRONG WITH 63.7 / 52.8 / 37.8 / 25.8, not one.

IT IS A COMPOSITE, not a measurement.  No BAT output file in the repository
contains those four numbers as a row:

  Easy      63.7  supply.txt's BANKING table, whose Standard reads 56.1
  Standard  52.8  batrev_batch.txt, GRAFT_REVEAL 2, DECKS 12/13/14/15
  Hard      37.8  batrev.py's own lab-quality table, and its attrition run
  Nobulous  25.8  the HP sweep's deck-15 / HP-9 cell, which batrev.py's
                  docstring itself warns to "read as DECK SIZE ONLY"

AND IT IS THE WRONG COLUMN.  On 2026-11-20 BAT adopted the scavenged-Tyrant
design and its BRIEF changed with it: the game stopped being judged on an
overall win rate at all.  HANDOFF.md says so in as many words - "Standard's
great third, 46.5%, is the figure the design is pegged to... Do not read the
overall column against the old band: that band was set for an overall win
rate and this ladder is not one."  The figures are split into thirds by the
Prototyrant's total graft Value at Wake-Up, because a GREAT lab should still
be a fight and a POOR one close to hopeless.

So NAP and AoS have spent six days pegged to BAT's OVERALL column, measured
under a difficulty scheme BAT replaced, while BAT's own design pegs itself to
its GREAT third.  That is a category error and not a drift: the two columns
are not the same quantity, and BAT's overall column today is around 22% at
Standard - which is not a number anything should be pegged to.

THE COMPARABLE COLUMN IS THE GREAT THIRD, because it is the one BAT's brief
names and the only one with a band-sized value in it.  Both are printed here
so the choice stays visible, and both are split by which wake ended the lab:
difficulty is pegged mostly to the NORMAL wake (Jon, 2026-11-26).

Conservation is asserted on every game: starting parts = wall + grafts.
"""
import collections
import random
import sys

import batrev
import peg

# THE PEG IS 20000 GAMES A RUNG AND THIS DEFAULT IS NOT - PASS IT.
# A bare `python batpeg.py` runs 3000 and is NOT the peg: the great third is
# a third of the games, so at 3000 Easy reads 64.5 where 20000 reads 68.5.
# Comparing a bare run against the published row invents a six-point drift
# that looks exactly like a harness bug. That cost an hour on 2026-12-08.
#
# AND AS OF 2026-12-08, `batpeg.py 20000` NO LONGER REPRODUCES batpeg.txt.
# It returns 68.5 / 46.6 / 35.8 / 18.6 against the committed 70.5 / 50.4 /
# 38.5 / 21.2 - off -2.0 / -3.8 / -2.7 / -2.6, three rungs past the 2.1 bar.
# batii.py section 4a agrees to the decimal, so this is the GAME having moved
# (the likely cause is the 2026-12-03 Tyrant Attack repoint, which moved the
# PRE-HERO battle too and was never followed by a re-run), not a bug here.
#
# STILL DO NOT OVERWRITE batpeg.txt - BUT THE COLUMN IS NO LONGER FROZEN.
# Jon made the design call on 2026-12-16 and re-placed the target through two
# rules he had measured first: the borrow table's third tier and the Tyrant's
# bag carved from the available dice, about 1.05 points between them against
# a matched control at this sample - NOT the 1.3 and 1.1 they read apart at
# 9,000 games, which were both inside their own noise. peg.LADDERS["BAT"]

# now reads out of simulation/batpeg_r55.txt - go there or to peg.py for the
# four figures, which are deliberately not typed again here - and this script
# with those rules in it is what reproduces them.

#   batpeg.txt IS UNTOUCHED AND STAYS THAT WAY, which is the half of the
# 2026-12-02 argument that survived whole: 70.5 / 50.4 / 38.5 / 21.2 is a row
# nothing else can produce, and overwriting the file would have been the one
# unrecoverable part of this change. A NEW FILE WAS WRITTEN BESIDE IT instead.
# If you re-place the target again, do the same: a new file, never this one.
#   AND THE PREDICTION CAME TRUE, so do not read NAP's and AoS's figures as
# fresh defects. Re-pegging put them at 4.98 and 4.48 against the 2.1 bar -
# the 2026-12-02 refusal said 3.8 and 4.2, against a target that has since
# drifted further - and NEITHER FAMILY HAS BEEN RE-MEASURED OR RE-TUNED. The
# gap is the set's, it was always there, and the old target was holding it
# still rather than closing it. Which way it closes is the next call.

G = int(sys.argv[1]) if len(sys.argv) > 1 else 3000

# Everything that would reproduce an older reading has to be ON, i.e. at its
# shipped value, or this measures a game nobody plays.  Asserted rather than
# assumed, because every one of these is a dial whose whole purpose is to be
# turned off, and the file this replaces was measured through four of them.
# PROTO_HERO AND PROTO_FACE ARE IN HERE BECAUSE THIS FILE SETS THE PEG.
# peg.LADDERS["BAT"] is what NAP's and AoS's level and shape work closed
# against, and it is BAT's great third through the SHIPPED battle. Measured
# with the Prototyrant hero on instead, this script would quietly re-peg the
# whole set - the hero's own row is three points clear at Easy - and every
# other family's offsets would move without anything being re-measured. See
# bathero.py for the hero's ladder, which is a different measurement.
SHIPPED = dict(RETAIN_NO_RESHUFFLE=True, BOTTOM_ON_SUCCESS=True,
               ZERO_DICE_NO_GRAFT=True, BORROW_BANDS=True,
               CLOCK_AWARE_PASS=True, ROUND_LIMIT=0)
for k, v in sorted(SHIPPED.items()):
    got = getattr(batrev, k)
    assert got == v, "%s is %r, not the shipped %r" % (k, got, v)

# THE TWO HERO DIALS ARE SET HERE, NOT ASSERTED, AND THAT IS THE DIFFERENCE
# BETWEEN A PEG THAT REPRODUCES AND ONE THAT DOES NOT.
#   They were in the dict above until 2026-12-03, asserted alongside the six.
# That was right while PROTO_HERO defaulted False: the assert said "nobody
# has left a harness switched on". The hero SHIPPED that day and the default
# went True, and the assert stopped being a guard and became a crash - this
# script died on line one and the peg the whole set is measured against had
# no runnable reproducer, which is exactly the failure peg.py's provenance
# check exists to prevent and could not see, being offline.
#   THE SIX ABOVE STAY ASSERTED. They have no shipped-on counterpart: each
# is a sweep's dial whose only legitimate value here is the one it ships
# with, so finding one moved means a harness leaked and the right answer is
# to stop rather than to paper over it. The two below are different in kind:
# peg.LADDERS["BAT"] IS the pre-hero battle by decision - see peg.py - so
# this file has to ASK for that battle rather than demand the module already
# be in it.
PRE_HERO = dict(PROTO_HERO=False, PROTO_FACE=None)
for k, v in sorted(PRE_HERO.items()):
    setattr(batrev, k, v)

print("THE PEG RE-MEASURED - %d games a rung, seed 20, batch() shape." % G)
print("batrev.py as it ships: PARTS_AT_SETUP %s, SPECIMENS_IN_POOL %s,"
      % (sorted(set(batrev.PARTS_AT_SETUP.values())),
         [batrev.specimens_in_pool(l) for l in batrev.LEVELS]))
print("ROUNDS %s, GRAFT_REVEAL %d, WAKEUP_PACKET %d.  Thirds are split by "
      "graft Value" % ([batrev.ROUND_LIMITS[l] for l in batrev.LEVELS],
                       batrev.GRAFT_REVEAL, batrev.WAKEUP_PACKET))
print("at Wake-Up, by batrev.thirds_of, which is how BAT's own brief reads "
      "the game.")
print("")
print("%-10s %7s %7s %7s %7s %8s %7s %6s %6s"
      % ("rung", "overall", "poor", "mid", "GREAT", "GREAT|nml", "early%",
         "rnds", "wall"))
print("-" * 76)

great, overall, great_nml = {}, {}, {}
for lvl in batrev.LEVELS:
    rng = random.Random(20)
    rows, rows_nml = [], []
    n = collections.Counter()
    bad = 0
    for _ in range(G):
        g = batrev.Game(lvl, rng)
        res = g.play()
        if sum(g.setup_mix) != g.gate["splices"] + g.gate["grafts"]:
            bad += 1
        won = res == "win"
        rows.append((g.gate["graft_value"], won))
        if not g.early_wake:
            rows_nml.append((g.gate["graft_value"], won))
        else:
            n["early"] += 1
        n["win"] += bool(won)
        n["rounds"] += g.rounds
        n["wall"] += g.gate["splices"]
    assert not bad, "%s: conservation broken in %d games" % (lvl, bad)
    poor, mid, grt = batrev.thirds_of(rows)
    grt_n = batrev.thirds_of(rows_nml)[2]
    great[lvl], overall[lvl], great_nml[lvl] = grt, 100.0 * n["win"] / G, grt_n
    print("%-10s %6.1f%% %6.1f%% %6.1f%% %6.1f%% %7.1f%% %6.1f%% %5.2f %5.2f"
          % (lvl, overall[lvl], poor, mid, grt, grt_n,
             100.0 * n["early"] / G, float(n["rounds"]) / G,
             float(n["wall"]) / G))

OLD = (63.7, 52.8, 37.8, 25.8)
print("")
print("BAT's GREAT third, normal wake: %s"
      % " / ".join("%.1f" % great_nml[l] for l in batrev.LEVELS))
print("BAT's GREAT third, all games:   %s"
      % " / ".join("%.1f" % great[l] for l in batrev.LEVELS))
print("BAT's OVERALL column:           %s"
      % " / ".join("%.1f" % overall[l] for l in batrev.LEVELS))
print("The composite this replaces:    %s"
      % " / ".join("%.1f" % v for v in OLD))
print("")
print("THE 20 STRONG COMMUNITY BAND is 47-57%, mean 53.0%, and it was set "
      "for an")
print("OVERALL win rate.  Standard reads:")
for label, col in (("great third, normal wake", great_nml),
                   ("great third, all games", great),
                   ("overall", overall)):
    v = col["Standard"]
    where = ("inside" if 47.0 <= v <= 57.0
             else "%.1f below" % (47.0 - v) if v < 47.0
             else "%.1f above" % (v - 57.0))
    print("  %-26s %5.1f%%   %s the band" % (label, v, where))
print("")
# THE SET'S OTHER TWO LADDERS, READ FROM peg.py AND NOT RETYPED. Five of
# the eight figures that stood here as literals were stale by 2026-12-01 -
# NAP's Hard stepped on 2026-11-30 and AoS's Standard on 2026-12-01, each
# with its neighbours re-measured - and they were printing into the very
# file peg.LADDERS["BAT"] names as its own provenance.
print("THE SET'S OTHER TWO LADDERS, as peg.py holds them:")
for _name in sorted(peg.LADDERS):
    if _name == peg.PEG_FAMILY:
        continue
    _figs, _rel, _how = peg.LADDERS[_name]
    print("  %-4s %s   %s"
          % (_name, " / ".join("%.1f" % v for v in _figs), _rel))
