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

AND THAT LAST SENTENCE WAS WRONG, 2027-01-01. It answers something precise.
`python aosship.py <four|three> 1500 61 attrition` runs the same two arms
through the ending the book now carries, and reports BOTH PHASES, because
the cut acts on construction and the product cannot say so:

  rung      want    REACH four/three      FIN four/three   product   |off|
  Easy      84.3    74.0 -> 83.3  +9.3   99.3 -> 99.4 +0.1  73.5 -> 82.8
  Standard  69.4    56.8 -> 78.3 +21.5   97.3 -> 98.5 +1.2  55.3 -> 77.1
  Hard      60.2    44.4 -> 67.6 +23.2   88.5 -> 91.6 +3.1  39.3 -> 61.9
  Nobulous  42.1    28.2 -> 54.6 +26.4   54.4 -> 60.2 +5.8  15.3 -> 32.8
  mean |off| against the house peg          3.77 -> 20.41,  bar 2.10

THE CONTROL REPRODUCES aosatt.py's OWN PHASES TABLE to within 1.6 points of
REACH and 1.4 of FIN at every rung (73.2/99.2, 55.6/97.4, 42.8/87.1,
27.9/55.6 there against 74.0/99.3, 56.8/97.3, 44.4/88.5, 28.2/54.4 here).
THAT IS LOOSER THAN THE 0.7 THIS FILE CLAIMS FOR ITS STAGES CONTROL and it
is said rather than hidden: 1500 games a technician against that table's
800. The effect measured is 9 to 26 points, six to sixteen times the
control's own disagreement, so the finding survives the slack. A tighter
reading needs peg.py's sample.

THE CUT IS 95 PER CENT CONSTRUCTION, which is the mechanism and was the
prediction. REACH moves 9 to 26 points and FIN 0.1 to 5.8 - and the FIN
lift is REAL and grows down the ladder, because easier elements mean fewer
Overheated Programs and an Overheated Program pays 2 where a Regulated one
pays 3. That only matters where the finale is a loss condition at all,
which is the bottom two rungs.

AND IT IS NOT SMALLER HERE THAN IT WAS THROUGH STAGES - it is slightly
bigger. +7.4 / +18.0 / +19.0 / +18.3 there, mean 15.6; +9.3 / +21.8 / +22.6
/ +17.5 here, mean 17.8. So the hope that an ending with teeth would absorb
an 18-point construction cut is simply false: the attrition finale is EASIER
than stages at the top two rungs, so there is less there to absorb it.

SO THE REPRINT CANNOT BE PRINTED INTO THIS ENDING EITHER, and the reason has
changed. It is no longer "the ending is uncalibrated" - it is that the cut
is the RIGHT DIRECTION AND ABOUT TWICE THE RIGHT SIZE. Against the rule of
2026-12-17 construction should reach 84.3 / 69.4 / 60.2 / 42.1 and the
shipped cards reach 74.0 / 56.8 / 44.4 / 28.2, which is the 11-to-17-point
deficit aosatt.py names. The cut reaches 83.3 / 78.3 / 67.6 / 54.6: EASY
LANDS THE RULE ALMOST EXACTLY, at -1.0, and the other three OVERSHOOT by
+8.9, +7.4 and +12.5.

AND IT IS THE FIRST CHANGE MEASURED ANYWHERE HERE THAT MOVES THE PHASE
BALANCE THE RIGHT WAY. FIN minus REACH goes +25.3 / +40.5 / +44.1 / +26.2 to
+16.1 / +20.2 / +24.0 / +5.6 - halved at three rungs and nearly closed at
Nobulous. No finale dial can do that (by_stdfin: both printed dials are
exhausted and neither is placeable), no Program mix can (by_stdmix: every
cell that lands the peg makes the balance worse), and no finale-side tier
can (by_assembly: the ceiling is what the finale has left to lose). THE
CHANNEL THAT WORKS IS THE BUILD FRONT, and this cut is the only thing that
has ever been measured down it.

SO THE OPEN QUESTION IS ITS SIZE AND NOT ITS DIRECTION. That Easy lands on
the rule while the others overshoot says the cut is correctly sized for one
rung and oversized for three - which points at a PARTIAL cut (fewer than 24
cards, or fewer than three classes) rather than at the mixes, since a mix
re-cut was already measured as making the balance worse. NOTHING IS PLACED
AND NOTHING HERE IS A SWEEP: these are two arms, and a partial cut is a
design with 24 cards' worth of choices in it, not a dial.
"""

import random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, peg

# ONE ARM PER PROCESS, WHICH IS THE WHOLE REASON THIS TAKES argv. The cut is
# a MUTATION of aos.PROGRAM_REQS with no inverse - there is no
# restore_three_element() - so two arms in one interpreter would measure the
# cut twice or not at all. A separate process is the only reset that exists.
ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ENDING = sys.argv[4] if len(sys.argv) > 4 else "stages"
assert ARM in ("four", "three"), ARM
assert ENDING in ("stages", "attrition"), ENDING
if ARM == "three":
    aos.three_element_hard()
    aos.three_element_spec(dots=None)

# THE CUT FIRST, THEN THE ENDING. three_element_hard() reads PROGRAM_REQS to
# find each card's ringed element before rewriting it; aosatt.configure()
# touches only FINALE_* dials. They do not overlap, and this is the order
# aosreprint.py applies them in, so the two files cannot disagree.
if ENDING == "attrition":
    import aosatt
    aosatt.configure()
    GAME = aosatt.Game
    FIRST = lambda rung: rung          # aosatt.run()'s own first argument
else:
    GAME = aos.Game
    FIRST = lambda rung: "Specialized"

print("ARM %s, %s ending (module defaults otherwise)  games=%d/tech  seed=%d"
      % (ARM, ENDING, G, SEED))
print("  %-9s %6s %8s %7s %9s" % ("rung", "win%", "REACH", "FIN", "product"))
figs = []
for rung in ("Easy", "Standard", "Hard", "Nobulous"):
    w = n = fin = 0
    for ti, t in enumerate(aos.TECHS):
        rng = random.Random(SEED * 1000 + ti)
        for _ in range(G):
            g = GAME(FIRST(rung), rng, "none",
                     composition=aos.LEVELS[rung], tech=t)
            won = g.play()
            w += bool(won)
            # BOTH ENDINGS AT ONCE, off aos.play()'s own call site: it sets
            # _finale_cat after the build check and before it dispatches on
            # FINALE_MODE, so the attribute exists for exactly the games that
            # reached a finale. aosatt.reached_finale() is the same predicate.
            reached = hasattr(g, "_finale_cat")
            fin += reached
            n += 1
            assert not (won and not reached), \
                "won without reaching a finale: the probe is wrong"
    reach = 100.0 * fin / n
    cond = 100.0 * w / max(1, fin)
    figs.append(100.0 * w / n)
    # REACH x FIN is the win rate by construction, so printing it is an
    # arithmetic check on the probe and not a third measurement: if the two
    # phase columns do not multiply back to the win column, _finale_cat is
    # not counting what this script thinks it counts.
    assert abs(reach * cond / 100.0 - 100.0 * w / n) < 1e-6, "phases do not multiply"
    print("  %-9s %6.2f %7.1f%% %6.1f%% %8.2f"
          % (rung, 100.0 * w / n, reach, cond, reach * cond / 100.0))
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
