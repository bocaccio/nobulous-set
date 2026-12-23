"""THE ORDER OF THE UNDOTTED TARGETS IS NOT FREE EITHER.

Two claims of mine failed on 2026-12-22, both of the same shape - "the model
cannot tell these cards apart". It can.

  1. WHICH TARGET CARRIES THE DOT is worth about nine points of Standard win
     rate (aosdot.py): the Overheated back is the front with +1 on the RINGED
     element, so the Target under the dot decides what the back asks.
  2. AND THE ORDER OF THE OTHER TWO is worth about one. Measured first as
     2675 wins against 2744 out of 6000 on IDENTICAL seeds, which a pure
     relabelling could not produce.

WHY AN ELEMENT IS NOT A NUMBERED SLOT. The mats are labelled "Element 1" to
"Element 4" and carry no colour or character, which is what made the
relabelling argument look safe. But ELEMENTS RESOLVE IN ORDER, and the
technician abilities act on the ones NOT YET RESOLVED - the Architect's
Reconfigure "moves up to 2 allocated dice between unresolved elements", the
Debugger swaps a die "before rolling an element". A large Target met LAST can
still be rescued by dice moved off the elements already settled; the same
Target met FIRST cannot. Order is a real design variable, not a label.

Arms, with the dot pinned to the class's low Target in all of them:
  asc      the two free slots ascending
  desc     descending - the steep element met LAST
  printed  whichever order is closer to what the card prints today

argv[1] arm, argv[2] games a technician a rung, argv[3] seed.
"""
import ast, io, random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck, peg

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
assert ARM in ("asc", "desc", "printed"), ARM
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")
CUT = ("Specialized", "Unstable", "Volatile")
GENPATH = r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/generator/aos.py"

aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5

_t = ast.parse(io.open(GENPATH, encoding="utf-8").read())
GEN = {}
for _n in _t.body:
    if isinstance(_n, ast.Assign) and isinstance(_n.targets[0], ast.Name) \
            and _n.targets[0].id in ("SPECIALIZED", "UNSTABLE", "VOLATILE"):
        GEN[_n.targets[0].id.capitalize()] = [ast.literal_eval(r) for r in _n.value.elts]

for deck in CUT:
    ms = sorted(aos.PROGRAM_TARGETS[deck]["front"][0])
    lo, rest = ms[0], ms[1:]
    fronts, backs = [], []
    for i, req in enumerate(aos.PROGRAM_REQS[deck]):
        k = next((j for j, c in enumerate(req[:3]) if c), 0)
        f = [None, None, None]
        f[k] = lo
        free = [j for j in range(3) if f[j] is None]
        if ARM == "asc":
            order = list(rest)
        elif ARM == "desc":
            order = list(reversed(rest))
        else:
            ptg = list(GEN[deck][i][1])
            pr = [ptg[j] if j < len(ptg) else 0 for j in free]
            order = sorted(rest, reverse=(pr[0] > pr[1]))
        for j, v in zip(free, order):
            f[j] = v
        b = list(f)
        b[k] += 1
        fronts.append(f)
        backs.append(b)
    aos.PROGRAM_TARGETS[deck]["front"] = fronts
    aos.PROGRAM_TARGETS[deck]["back"] = backs

print("ARM %s  games=%d/tech/rung  seed=%d" % (ARM, G, SEED))
for d in CUT:
    print("  %-12s %s" % (d, aos.PROGRAM_TARGETS[d]["front"]))
figs = []
for ri, rung in enumerate(RUNGS):
    mix = aosdeck.MIX[rung]
    wins = 0
    for ti, tech in enumerate(aos.TECHS):
        for i in range(G):
            rng = random.Random((SEED * 97 + ti * 7 + ri) * 100003 + i)
            if aos.Game("Specialized", rng, "none", composition=mix, tech=tech).play():
                wins += 1
    n = float(G * len(aos.TECHS))
    figs.append(100.0 * wins / n)
    print("  %-9s %6.2f" % (rung, 100.0 * wins / n))
off = peg.off(tuple(figs))
print("  off %s  mean|off| %.2f  shape %.2f"
      % (tuple("%+.2f" % v for v in off),
         sum(abs(v) for v in off) / 4.0, peg.shape_error(tuple(figs))))
print("DONE %s" % ARM)
