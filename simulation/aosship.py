"""WHAT THE THREE-ELEMENT REPRINT WOULD DO TO THE SHIPPED STAGES GAME.

The cut is approved for the REWORK (aoselem.txt, 2026-12-22). This script
answers the question that decides WHEN it can be printed: rules/aos.html, the
TTS mod and the print-and-play all describe the STAGES game, whose ladder was
calibrated with four-element Programs. Measured, not asserted - 72,000 games
an arm:

  rung       four (printed)   three (the cut)   published
  Easy               66.98             74.39        66.3
  Standard           49.29             67.26        49.8
  Hard               37.69             56.64        38.2
  Nobulous           23.93             42.18        24.3
  mean|off|           3.23             16.87

  THE CONTROL ARM REPRODUCES THE PUBLISHED LADDER within 0.7 of a point at
  every rung, so the other arm is measured by a harness that gets the known
  cell right.

THE REPRINT BREAKS THE SHIPPED GAME: +18 points at Standard, Hard and
Nobulous alike, which leaves Nobulous at 42 per cent - easier than Standard
is today. The four-element cards are not an oversight the rework corrects,
they are the calibration of the game currently in the box.

SO THE REPRINT CANNOT BE PRINTED BEFORE THE REWORK REPLACES THE STAGES
FINALE. They are one change, not two, and the cut must not be written into
generator/aos.py while rules/aos.html still describes stages.

THAT GATE CAME OFF ON 2026-12-27 AND THE ARGUMENT DID NOT COME WITH IT.
rules/aos.html describes the ATTRITION finale now, so the condition written
above is simply no longer true - but the 18 points were measured THROUGH
the stages ending, and nothing models the attrition one. So the reprint is
no longer blocked by this file and is no longer justified by it either:
every figure here is about an ending the book has stopped describing. What
would re-open the question honestly is simulation/aosatt.py, WHICH EXISTS
SINCE 2026-12-27 - and its first reading is that the attrition finale is
itself 2.81 to 3.89 off the peg against a 2.10 bar. So the ending this cut
would ship into is not calibrated, and re-measuring an 18-point Program cut
against a finale out by 3 to 6 points answers nothing. The reprint waits on
the finale landing.
"""

import random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, peg

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
if ARM == "three":
    aos.three_element_hard()
    aos.three_element_spec(dots=None)
print("ARM %s (shipped stages game, module defaults otherwise)  games=%d/tech  seed=%d"
      % (ARM, G, SEED))
figs = []
for rung in ("Easy", "Standard", "Hard", "Nobulous"):
    w = n = 0
    for ti, t in enumerate(aos.TECHS):
        rng = random.Random(SEED * 1000 + ti)
        for _ in range(G):
            if aos.Game("Specialized", rng, "none",
                        composition=aos.LEVELS[rung], tech=t).play():
                w += 1
            n += 1
    figs.append(100.0 * w / n)
    print("  %-9s %6.2f" % (rung, 100.0 * w / n))
# READ THE LADDER, DO NOT TYPE IT. check_app_sync.py refuses any file under
# simulation/ but peg.py that carries all four of a published ladder's
# figures on one line, because that is what a printed ladder looks like and
# it goes stale the day the family is re-measured. This script tripped that
# check on 2026-12-22 and the check was right.
print("  published %s ladder %s"
      % ("AoS", " / ".join("%.1f" % v for v in peg.LADDERS["AoS"][0])))
print("  off from house peg %s  mean|off| %.2f"
      % (tuple("%+.2f" % v for v in peg.off(tuple(figs))),
         sum(abs(v) for v in peg.off(tuple(figs))) / 4.0))
print("DONE %s" % ARM)
