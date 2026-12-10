# -*- coding: utf-8 -*-
"""WHAT DOES FINF COST, AND WHAT DOES IT BUY? Measured 2026-12-10, at Jon's
ask: "the more I tweak NAP, the more this feels like an add-on rather than
an integral part of the game."

FINF is three cards numbered for the three Time Slots, and a setting chosen
once at setup that runs in two directions (rules/nap.html, "Following in
Nobulous' Footsteps"):

  Reduce 1/2/3    take that many of the three AT RANDOM, face up. Each is
                  spent once to remove a non-Final-Exam card from the slot
                  it is NUMBERED FOR, exhausting any dice stored on it.
  Increase 1/2/3  take that many AT RANDOM and shuffle them into the
                  Assignment deck. Drawn, each adds an Assignment to the
                  slot it names.

Standard is Reduce 1, and EVERY PUBLISHED NAP FIGURE IS AT REDUCE 1 -
napgrid.txt, RESULTS.txt, peg.py's row. So "remove FINF" is not a dial
this model already had: the measurement below adds one.

HOW REMOVAL IS MEASURED: finf="-0". level 0 means finf_uses 0,
finf_increase 0 and finf_cards empty, which is the game with the three
cards returned to the box. It is also STREAM-NEUTRAL - random.sample(pop,
0) consumes nothing - so every cell here is paired with its Reduce 1
counterpart on the same seed, card for card and roll for roll, and a
difference is the rule rather than the sample. Checked before the run
rather than assumed.

WHAT THIS FILE DOES NOT DECIDE. Removing FINF is a question about whether
a dial earns its printed cards, its rules section and its mod code, and a
number is only one input to that. The structural half is in the report
that goes with it: three cards, a rulebook section, 48 references in
tts/lua.lua, 10 checks, and a setup step.

Run from simulation/ so `import nap` resolves.
"""
import sys
import time

import nap

GAMES = 18000                 # 3,000 an Apprentice; predicts the published
APPS = nap.APPRENTICES        # 20,004-game grid to about a tenth
ORDER = ("Easy", "Standard", "Hard", "Nobulous")

# The shipped setting first, then removal, then the rest of the dial.
SETTINGS = ("-1", "-0", "-2", "-3", "+1", "+2", "+3")
LABEL = {"-0": "FINF removed, 3 cards in the box",
         "-1": "Reduce 1   (SHIPPED - every published figure)",
         "-2": "Reduce 2", "-3": "Reduce 3",
         "+1": "Increase 1", "+2": "Increase 2", "+3": "Increase 3"}


def ladder(finf, tier="none"):
    each = GAMES // len(APPS)
    out = []
    keep = (nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK)
    try:
        for level in ORDER:
            nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = nap.LEVELS[level]
            out.append(100.0 * sum(nap.run(a, finf, each, tier=tier)
                                   for a in APPS) / len(APPS))
    finally:
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = keep
    return out


def main():
    started = time.time()
    print("  WHAT FINF IS WORTH, mean of the six Apprentices, %d games a"
          % GAMES)
    print("  cell, no NRJ tier.  Every cell paired on the same seed.")
    print()
    print("  %-44s %8s %8s %8s %8s" % ("", "Easy", "Standard", "Hard",
                                       "Nobulous"))
    rows = {}
    for s in SETTINGS:
        rows[s] = ladder(s)
        delta = ("" if s == "-1" else "   " + " ".join(
            "%+5.1f" % (rows[s][i] - rows["-1"][i]) for i in range(4)))
        print("  %-44s %s%s"
              % (LABEL[s], " ".join("%7.1f%%" % x for x in rows[s]), delta))
        sys.stdout.flush()
    print()
    print("  The right-hand block is the change from Reduce 1, which is")
    print("  what every published NAP figure was measured through.")
    print()

    # The campaign columns for the two that matter, because a lever can be
    # worth nothing solo and something once NRJ is dealing its own cards.
    print("  AND ACROSS THE NRJ TIERS, shipped against removed:")
    print("  %-44s %8s %8s %8s %8s" % ("", "Easy", "Standard", "Hard",
                                       "Nobulous"))
    for tier in ("I", "II", "III"):
        keep = ladder("-1", tier)
        gone = ladder("-0", tier)
        print("  %-44s %s" % ("Tier %s, Reduce 1" % tier,
                              " ".join("%7.1f%%" % x for x in keep)))
        print("  %-44s %s   %s"
              % ("Tier %s, FINF removed" % tier,
                 " ".join("%7.1f%%" % x for x in gone),
                 " ".join("%+5.1f" % (gone[i] - keep[i]) for i in range(4))))
        sys.stdout.flush()
    print()
    print("  Finished in %.0fs." % (time.time() - started))


if __name__ == "__main__":
    main()
