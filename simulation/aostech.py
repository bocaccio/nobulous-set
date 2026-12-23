"""IS THE PER-TECHNICIAN SPREAD REAL, OR IS IT THE SAMPLE SIZE?

rules/AoS_REWORK.md's prerequisite 1 reports a spread of "4.1-9.4 points, the
architect weakest and the debugger strongest at every rung on both branches",
and says the architect reads 40.1% at Standard - "seven points under the 47%
band". That is named as something the rework must not quietly break, so it had
better be a real effect.

AT 400 GAMES A TECHNICIAN IT CANNOT BE TOLD FROM NOISE. One technician's win
rate near 50% has a standard error of sqrt(.25/400) = 2.5 points, and the
expected RANGE of six such samples is about 2.9 standard errors - roughly
SEVEN POINTS - with no real difference between them at all. aosover.py
measured 5.5 to 11.5, which is exactly that. It also did NOT reproduce the
claimed ordering: at Standard on one seed the OPTIMIZER was weakest at 45.00
with the architect at 50.00, and on the other the architect was weakest.

So this measures Standard alone with enough games to separate a real gap from
a sampling one, on INDEPENDENT seeds, and prints the noise baseline beside
the observed range so the two can be compared rather than eyeballed.

JON ACCEPTED THE SPREAD ON 2026-12-22, at 8.77 points with the weakest
technician at 47.58 - so it is a design property of the game and not a defect.
IT IS ACCEPTED AT THOSE FIGURES AND NOT IN GENERAL, which is what `check`
below is for: nothing else in the repository can see this axis, because every
rung's MEAN is in band and the mean is what the ladder reads. A later change
that widens the spread or drops a technician under the floor would otherwise
pass every check in the tree.

  python aostech.py check         the guard, ~12,000 games, about a minute
  python aostech.py <games> <seeds...>   the full reading

argv[1] games a technician a seed, argv[2:] the seeds.
"""
import math, random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck

# THE ACCEPTED STATE, 2026-12-22. Measured at 4000 games a technician on
# seeds 61, 211 and 977 - see aosover.txt for the table.
ACCEPTED_RANGE = 8.77
ACCEPTED_WEAKEST = 47.58
FLOOR = 47.0
# The guard runs 2000 a technician on one seed, where a technician's standard
# error is 1.1 points and six of them range about 3.2 from sampling alone. So
# the tolerances below are NOT precision: they are the accepted figures plus
# that sampling width, and a failure means something moved by more than a
# cheap run can explain away. Re-measure with the full reading before acting
# on one.
GUARD_GAMES = 2000
GUARD_SEED = 61
RANGE_TOL = 3.2
FLOOR_TOL = 1.1

CHECK = len(sys.argv) > 1 and sys.argv[1] == "check"
G = GUARD_GAMES if CHECK else int(sys.argv[1])
SEEDS = [GUARD_SEED] if CHECK else ([int(x) for x in sys.argv[2:]] or [61])
CUT = ("Specialized", "Unstable", "Volatile")

aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
aos.OVERHEAT_RETRY = True                      # the branch Jon chose, 2026-12-18
for deck in CUT:                               # today's adopted permutation rule
    ms = sorted(aos.PROGRAM_TARGETS[deck]["front"][0])
    lo, rest = ms[0], ms[1:]
    fronts, backs = [], []
    for row in aos.PROGRAM_REQS[deck]:
        k = next((j for j, c in enumerate(row[:3]) if c), 0)
        f = [None, None, None]
        f[k] = lo
        it = iter(rest)
        for j in range(3):
            if f[j] is None:
                f[j] = next(it)
        b = list(f)
        b[k] += 1
        fronts.append(f)
        backs.append(b)
    aos.PROGRAM_TARGETS[deck]["front"] = fronts
    aos.PROGRAM_TARGETS[deck]["back"] = backs

mix = aosdeck.MIX["Standard"]
print("Standard, retry, adopted assignment. %d games a technician a seed, "
      "seeds %s" % (G, SEEDS))
print("%-10s %s %9s" % ("technician",
                        " ".join("%8s" % ("seed %d" % s) for s in SEEDS),
                        "pooled"))

tot = {}
for ti, tech in enumerate(aos.TECHS):
    row = []
    wins = n = 0
    for si, seed in enumerate(SEEDS):
        w = 0
        for i in range(G):
            rng = random.Random((seed * 7919 + ti * 104729) * 100003 + i)
            if aos.Game("Specialized", rng, "none", composition=mix,
                        tech=tech).play():
                w += 1
        row.append(100.0 * w / G)
        wins += w
        n += G
    tot[tech] = 100.0 * wins / n
    print("%-10s %s %9.2f" % (tech, " ".join("%8.2f" % v for v in row),
                              tot[tech]))

vals = sorted(tot.values())
rng_obs = vals[-1] - vals[0]
n_all = G * len(SEEDS)
se = 100.0 * math.sqrt(0.25 / n_all)
# Expected range of k standard normals, k=6: about 2.9 sigma.
print()
print("observed range %.2f points" % rng_obs)
print("standard error a technician %.2f points (%d games each)" % (se, n_all))
print("range expected from NOISE ALONE with six technicians: about %.2f"
      % (2.9 * se))
print("so the spread is %s"
      % ("REAL - it exceeds what sampling explains"
         if rng_obs > 2.0 * 2.9 * se else
         "NOT SEPARABLE from noise at this sample size"
         if rng_obs < 1.5 * 2.9 * se else
         "LARGER than noise, but not by a wide margin"))
order = sorted(tot, key=tot.get)
print("weakest %s %.2f   strongest %s %.2f"
      % (order[0], tot[order[0]], order[-1], tot[order[-1]]))
print("under the %.1f floor: %s"
      % (FLOOR, ", ".join("%s %.2f" % (t, tot[t]) for t in order if tot[t] < FLOOR)
         or "none"))

if CHECK:
    print()
    print("GUARD against the state accepted 2026-12-22 "
          "(range %.2f, weakest %.2f):" % (ACCEPTED_RANGE, ACCEPTED_WEAKEST))
    bad = []
    if rng_obs > ACCEPTED_RANGE + RANGE_TOL:
        bad.append("the spread widened to %.2f, over %.2f"
                   % (rng_obs, ACCEPTED_RANGE + RANGE_TOL))
    if tot[order[0]] < FLOOR - FLOOR_TOL:
        bad.append("%s fell to %.2f, under %.2f"
                   % (order[0], tot[order[0]], FLOOR - FLOOR_TOL))
    for line in bad:
        print("  FAIL %s" % line)
    if not bad:
        print("  ok  spread %.2f, weakest %s %.2f"
              % (rng_obs, order[0], tot[order[0]]))
    print("%d failure(s)" % len(bad))
    sys.exit(len(bad))
print("DONE")
