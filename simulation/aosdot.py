"""WHICH TARGET CARRIES THE COLOUR DOT - and the assignment is NOT free.

I wrote on 2026-12-22 that the permutation assignment was free for flavour,
because "no card in a class is harder than another". THAT IS TRUE ON THE
REGULATED FRONT AND FALSE ON THE OVERHEATED BACK. The back is the front with
+1 on the RINGED element, and the ring is the colour dot, whose slot comes off
the printed card - so the Target standing under the dot decides what the back
asks. Across Volatile it ranges from 2 to 5, and the backs come out as three
different multisets:

    front [2,4,5] dot on the 2  ->  back {3,4,5}
    front [2,5,4] dot on the 5  ->  back {2,4,6}   a SIX on one element
    front [2,4,5] dot on the 4  ->  back {2,5,5}

An element must be filled to its own Target and holds at most Target+1 dice,
so a 6 is a far steeper ask than bumping a 2 to a 3. The cards are equal on
one face and unequal on the other.

AND THE FIX IS THE ASSIGNMENT ITSELF. Put the dot on the SAME Target value on
every card in a class and every back carries the same multiset, which makes
"no card in a class is harder than another" true on both faces - plainly the
intent. Choosing permutations so that a chosen value lands on the dotted slot
is always possible, so this costs nothing but the choice.

SO THE REAL DECISION IS WHICH VALUE, and it is a difficulty choice, not a
flavour one: dot the LOW Target and the back barely moves; dot the HIGH one
and the Overheated face grows a number nothing else in the set prints. This
measures all three against the index assignment that was in the manifest.

argv[1] arm: index / low / mid / high. argv[2] games a technician a rung,
argv[3] seed.
"""
import random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck, peg

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")
RANK = {"low": 0, "mid": 1, "high": 2}
CUT = ("Specialized", "Unstable", "Volatile")


def dot_slot(row):
    """The ringed slot, read exactly as three_element_hard() reads it."""
    return next((j for j, c in enumerate(row[:3]) if c), 0)


def reassign(deck, rank):
    """Put the rank-th Target of the class multiset under every dot.

    The permutation is otherwise free, so the remaining values fill the other
    slots in ascending order - a deterministic choice that keeps the output
    reproducible. Only the DOTTED slot is being decided here.
    """
    ms = sorted(aos.PROGRAM_TARGETS[deck]["front"][0])
    v = ms[min(rank, len(ms) - 1)]
    rest = sorted(ms)
    rest.remove(v)
    fronts, backs = [], []
    for row in aos.PROGRAM_REQS[deck]:
        k = dot_slot(row)
        f = [None, None, None]
        f[k] = v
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


aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
if ARM != "index":
    for d in CUT:
        reassign(d, RANK[ARM])

print("ARM %s  games=%d/tech/rung  seed=%d" % (ARM, G, SEED))
for d in CUT:
    bs = sorted(set(tuple(sorted(b)) for b in aos.PROGRAM_TARGETS[d]["back"]))
    print("  %-12s fronts %s  BACK MULTISETS %s"
          % (d, sorted(set(tuple(sorted(f)) for f in aos.PROGRAM_TARGETS[d]["front"])), bs))
print("%-9s %8s %8s %9s" % ("rung", "win%", "finales", "finwin%"))

figs = []
for ri, rung in enumerate(RUNGS):
    mix = aosdeck.MIX[rung]
    wins = fin = finwin = 0
    for ti, t in enumerate(aos.TECHS):
        for i in range(G):
            rng = random.Random((SEED * 97 + ti * 7 + ri) * 100003 + i)
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=t)
            won = bool(g.play())
            wins += won
            if getattr(g, "_fin_stat", None) is not None:
                fin += 1
                finwin += won
    n = float(G * len(aos.TECHS))
    figs.append(100.0 * wins / n)
    print("%-9s %8.2f %8d %9.2f"
          % (rung, 100.0 * wins / n, fin, 100.0 * finwin / fin if fin else 0.0))

off = peg.off(tuple(figs))
print("off     %s" % (tuple("%+.2f" % v for v in off),))
print("mean|off| %.2f   shape %.2f"
      % (sum(abs(v) for v in off) / 4.0, peg.shape_error(tuple(figs))))
print("DONE %s" % ARM)
