"""Is a CLEAN FINALE something a player can be asked for?

The Covert Sensor Array is kept between games on a condition that names a
STAGE - `rules/nrj.html` "build it and run its stage clean", `rules/aos.html`
"run its stage - Erase the Audit Trail - with no failed element" - and the
mission rework has no stages. The draft's nearest replacement is "build it
into your trio and complete the finale with no failed mission", and the
fourth prerequisite recorded that its achievability had never been measured.
This measures it, against the condition it replaces.

THE REPLACEMENT CHANGES THE QUANTIFIER, NOT THE THRESHOLD. The old condition
asks for ONE unit clean out of three stages; the new one asks for EVERY unit
clean out of about 7.1 missions. Both say "clean", so the rewording reads
like a translation and is a different kind of condition:

    stage clean, per stage          about 80 in 100, flat across the rungs
    no failed mission, shipped      about 12 in 100
    no failed mission, no write-off about 29 in 100
    AT MOST ONE, shipped            about 54 in 100
    AT MOST ONE, no write-off       about 69 in 100   <- ADOPTED 2026-12-22

So "no failed mission" is between two and a half and six and a half times
harder depending on how the player plays, and no Target or allowance move
recovers that - the factor is the unit count. JON ADOPTED "AT MOST ONE
FAILED MISSION" on 2026-12-22 off these figures, which settles prerequisite
4. It is recorded in rules/aos_mission_draft.html and rules/AoS_REWORK.md and
is NOT printed anywhere a player can read: rules/aos.html and rules/nrj.html
still carry the stage wording, because the stages game is what is printed. Missions succeed at about 87 each, 0.87 ** 7.1 is
about 37, and the MEASURED rate is about 29: failures are positively
correlated, because an eroded pool makes every later mission worse, so the
real condition is harder still than the naive product.

AND SOFTENING HALVES THE WRITE-OFF TENSION RATHER THAN REMOVING IT. Under
"no failed mission" any write-off at all disqualifies (29 against 12,
seventeen points). Under the adopted "at most one" the player gets one free
and the policy spends 0.42-0.49 of it on average, so about half of finales
qualify while still using it: 69 against 54, fourteen points.

AND THE WRITE-OFF IS THE REAL DECISION HERE. The shipped policy spends the
failure allowance on purpose (FINALE_TRIAGE_MODE "card", worth about +1.0
point of whole-game win), and every write-off is a failed mission, so
chasing the Array means giving that up: 29 against 12 on retention, for
about 0.7 of a point of win rate. That is a genuine choice, and it is a
choice about whether to PURSUE the condition rather than how to meet it -
playing more conservatively once pursuing it is worth only about 2 points
(margin 1.5), and past that (margin 2.0) it loses win rate for nothing.

THE CONDITION BARELY SCALES WITH THE RUNG, which the old one did not either:
clean finale runs 29.7 / 28.9 / 28.4 / 25.7 across a ladder whose win rate
runs 70 to 18. A retention condition that is nearly difficulty-independent
is a design choice, not a defect - but it should be a deliberate one.

THE DESIGN SPACE HAS EXACTLY THREE POINTS, which is why `two%` is here: a
finale is lost on the THIRD failure, so "at most two failed missions" is
"complete the finale" with nothing added. 0, 1 and 2 are the whole choice,
and only 1 is a condition at all.

Arms (argv[1]):
  shipped   the module default policy: write-off card@7, margin 1.0
  nowrite   write-off OFF, margin 1.0  - never abandons on purpose
  m15       write-off OFF, margin 1.5
  m20       write-off OFF, margin 2.0  - playing FOR the clean finale
  stages    the SHIPPED game, for the condition being replaced: the
            per-stage clean rate, which is what "run its stage clean" asks

argv[2] games a technician a rung, argv[3] seed. Output in aosclean.txt is
400 a technician a rung - 9,600 games an arm a seed - on seeds 61 and 211.

THE `stages` ARM DOUBLES AS THE HARNESS CHECK, because it runs the shipped
game whose ladder is published: it reads 68.0 / 50.7 / 39.9 / 25.8 and
66.8 / 48.5 / 39.0 / 24.4 against peg.LADDERS["AoS"]'s 66.3 / 49.8 / 38.2 /
24.3, within about a point at every rung. It is NOT a paired arm against the
other four: the rework is a different game with a different deck size, so
the comparison is "what the condition asks of a player today" against "what
it would ask after the rework", not a controlled A/B of one clause.
"""
import random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")

if ARM == "stages":
    # The shipped game, untouched: aos.LEVELS, FINALE_MODE "stages".
    MIX = dict(aos.LEVELS)
    # Record every stage's failed-element count. The three stages are the
    # three Assembly backs, and the Array names ONE of them, so the figure
    # the old condition asks for is the per-STAGE clean rate, not the
    # whole-finale one.
    _orig = aos.Game.run_program
    def run_program(self, kind, pid, face, *a, **k):
        out = _orig(self, kind, pid, face, *a, **k)
        if kind == "Advanced":
            n = out
            if n < 0:          # abandoned: every element counts failed
                n = len(aos.PROGRAM_TARGETS["Advanced"]["front"][pid])
            self._stages = getattr(self, "_stages", [])
            self._stages.append(n)
        return out
    aos.Game.run_program = run_program
else:
    import aosdeck
    aosdeck.configure()
    aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
    MIX = dict(aosdeck.MIX)
    if ARM == "shipped":
        pass                                   # the module default
    elif ARM == "nowrite":
        aos.FINALE_TRIAGE_MODE = None
    elif ARM == "m15":
        aos.FINALE_TRIAGE_MODE = None; aos.FINALE_COMMIT_MARGIN = 1.5
    elif ARM == "m20":
        aos.FINALE_TRIAGE_MODE = None; aos.FINALE_COMMIT_MARGIN = 2.0
    else:
        raise SystemExit("unknown arm " + ARM)

print("ARM %s  games=%d/tech/rung  seed=%d  triage=%s@%s  margin=%s"
      % (ARM, G, SEED, aos.FINALE_TRIAGE_MODE, aos.FINALE_TRIAGE_BAR,
         aos.FINALE_COMMIT_MARGIN))
print("%-9s %7s %7s %7s %7s %7s %7s %7s %7s %7s" % (
    "rung", "win%", "finales", "finwin%", "clean%", "cl|win%", "one%",
    "two%", "aband", "fails"))

rows = {}
for ri, rung in enumerate(RUNGS):
    mix = MIX[rung]
    wins = fin = finwin = clean = one = two = 0
    aband = fails = 0.0
    stage_n = stage_clean = stage_one = 0
    for ti, t in enumerate(aos.TECHS):
        for i in range(G):
            rng = random.Random((SEED * 97 + ti * 7 + ri) * 100003 + i)
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=t)
            won = bool(g.play())
            wins += won
            if ARM == "stages":
                st = getattr(g, "_stages", None)
                if st:
                    fin += 1
                    finwin += won
                    stage_n += len(st)
                    stage_clean += sum(1 for n in st if n == 0)
                    stage_one += sum(1 for n in st if n <= 1)
                    if all(n == 0 for n in st):
                        clean += won
                    if sum(st) <= 1:
                        one += won
                    if sum(st) <= 2:
                        two += won
            else:
                s = getattr(g, "_fin_stat", None)
                if s is not None:
                    fin += 1
                    finwin += won
                    fails += s["fails"]
                    aband += s["abandoned"]
                    if s["fails"] == 0:
                        clean += won
                    if s["fails"] <= 1:
                        one += won
                    if s["fails"] <= 2:
                        two += won
    n = float(G * len(aos.TECHS))
    row = dict(win=100.0 * wins / n, fin=fin,
               finwin=100.0 * finwin / fin if fin else 0.0,
               clean=100.0 * clean / fin if fin else 0.0,
               clwin=100.0 * clean / finwin if finwin else 0.0,
               one=100.0 * one / fin if fin else 0.0,
               two=100.0 * two / fin if fin else 0.0,
               aband=aband / fin if fin else 0.0,
               fails=fails / fin if fin else 0.0,
               stage=100.0 * stage_clean / stage_n if stage_n else 0.0,
               stage1=100.0 * stage_one / stage_n if stage_n else 0.0)
    rows[rung] = row
    print("%-9s %7.2f %7d %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f %7.2f"
          % (rung, row["win"], fin, row["finwin"], row["clean"],
             row["clwin"], row["one"], row["two"], row["aband"],
             row["fails"]))

if ARM == "stages":
    print()
    print("%-9s %8s %8s" % ("rung", "stage%", "stage<=1"))
    for rung in RUNGS:
        print("%-9s %8.2f %8.2f"
              % (rung, rows[rung]["stage"], rows[rung]["stage1"]))
print("DONE %s" % ARM)
