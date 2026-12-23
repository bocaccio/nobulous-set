"""THE OVERHEATED BRANCH, re-measured under today's cell - and there are THREE
branches, not two.

PREREQUISITE 1 IS ALREADY SETTLED, which rules/AoS_REWORK.md section 1 does
not say: aos.py line 2502 records "JON CHOSE RETRY ON 2026-12-18", with the
default left False on purpose because aos.run() models the SHIPPED game. The
section still reads as an open question. It is not.

BUT THE SECTION'S TABLE IS MISLABELLED, and that part is real. Its "damaged"
row is OVERHEAT_RETRY=False, and that branch does NOT install the card - it
falls through to prog["status"] = "aside", which LOSES it. The only install
site in aos.py sits behind the INSTALL_BARS gate, so under
("clean", "clean") a Program that failed one element on the Overheated face
cannot install at all. The row measures "the card is lost", not "the card
installs damaged".

SO THE REGISTER'S RECOMMENDED OPTION IS A THIRD BRANCH, and it IS
expressible: INSTALL_BARS = ("clean", "nocat") is exactly "a one-failure
Overheated run installs". It was never measured as the Overheated question
because it was filed as an install-bar question - and it is the same arm that
aoselem.py measured this morning for the reprint.

  retry    OVERHEAT_RETRY=True,  bars ("clean","clean")  - chosen 18 Dec
  lost     OVERHEAT_RETRY=False, bars ("clean","clean")  - the mislabelled row
  damaged  OVERHEAT_RETRY=False, bars ("clean","nocat")  - the register's pick

AND THE PER-TECHNICIAN SPREAD is what "what the rework must not quietly
break" asks for by name, so every arm reports all six, not a mean. The
section records the architect at 40.1% at Standard on one branch and 44.5% on
the other - both under the 47 floor - and says "the mean hides this at both".

argv[1] arm, argv[2] games a technician a rung, argv[3] seed.
"""
import ast, io, random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck, peg

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ARMS = {"retry": (True, ("clean", "clean")),
        "lost": (False, ("clean", "clean")),
        "damaged": (False, ("clean", "nocat"))}
assert ARM in ARMS, ARM
RETRY, BARS = ARMS[ARM]
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")
CUT = ("Specialized", "Unstable", "Volatile")
BAND_LO = 47.0

aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
aos.OVERHEAT_RETRY = RETRY
aos.INSTALL_BARS = BARS

# TODAY'S ADOPTED PERMUTATION RULE, or this measures a cell nobody chose: the
# dot keeps its printed slot and carries the class's lowest Target, the other
# two ascending. See aosreprint.py.
for deck in CUT:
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

print("ARM %-8s retry=%-5s bars=%s  games=%d/tech/rung  seed=%d"
      % (ARM, RETRY, BARS, G, SEED))
print("%-9s %7s | %s | %6s %6s"
      % ("rung", "mean", " ".join("%7s" % t[:7] for t in aos.TECHS),
         "spread", "oh/g"))

figs = []
worst = []
for ri, rung in enumerate(RUNGS):
    mix = aosdeck.MIX[rung]
    per, oh = [], 0.0
    for ti, tech in enumerate(aos.TECHS):
        w = 0
        for i in range(G):
            rng = random.Random((SEED * 97 + ti * 7 + ri) * 100003 + i)
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=tech)
            if g.play():
                w += 1
            oh += g.overheat_cards
        per.append(100.0 * w / G)
    mean = sum(per) / len(per)
    figs.append(mean)
    worst.append((rung, min(per), aos.TECHS[per.index(min(per))]))
    print("%-9s %7.2f | %s | %6.2f %6.2f"
          % (rung, mean, " ".join("%7.2f" % v for v in per),
             max(per) - min(per), oh / (G * len(aos.TECHS))))

off = peg.off(tuple(figs))
print("off %s  mean|off| %.2f  shape %.2f"
      % (tuple("%+.2f" % v for v in off),
         sum(abs(v) for v in off) / 4.0, peg.shape_error(tuple(figs))))
print("WEAKEST TECHNICIAN BY RUNG (the mean hides this):")
for rung, lo_, who in worst:
    flag = "  <-- under the %.0f floor" % BAND_LO if (rung == "Standard" and lo_ < BAND_LO) else ""
    print("  %-9s %-10s %6.2f%s" % (rung, who, lo_, flag))
print("DONE %s" % ARM)
