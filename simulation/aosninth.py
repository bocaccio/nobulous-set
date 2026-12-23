"""WHAT HAPPENS ON THE NINTH MISSION?

The printed mission deck holds EIGHT cards. Missions equal the element count
across the three Assembly backs, five of which carry two elements and four
carry three, so a trio of three three-element backs asks NINE. The draft
rulebook's open list raises this and nothing in the design answers it.

THE CODE HAS ALWAYS ANSWERED IT, SILENTLY AND GENEROUSLY. When the deck runs
out, `base = tgts.pop() if tgts else FINALE_MISSION_TARGET` falls back to the
bare base Target with NO CLAUSE - on the printed deck a tied-easiest card
carrying no text at all. Every rework figure published before 2026-12-22 was
measured through that. FINALE_NINTH now names the choice:

  target     the fallback as it stands - base Target, no clause
  reshuffle  the discard comes back and the ninth is a real card again
  cap        the deck IS the demand: a trio facing more than it holds
             simply faces the deck

argv[1] arm, argv[2] games a technician a rung, argv[3] seed.

HOW OFTEN IT ARISES is the first thing worth knowing, and it is rarer than
the shape of the deck suggests: about 1.9% of finales, against the 4.8% a
uniform trio of three backs would give. The player picks AWAY from
three-element backs, because on seven of the nine the slot count forecasts
the back length - the effect HANDOFF.md records under the flat-fronts work.

    missions asked, Standard:  6 at 20.1,  7 at 51.6,  8 at 26.2,  9 at 2.1

So this decides one mission in a fiftieth of finales, and the measurement
below is mostly about confirming that the choice is CHEAP rather than about
ranking the three. Read the conditional column (win% | ninth), not the
overall one: the arms differ in 2% of games, so an overall difference is
noise at any sample this harness can afford.

AND IT FOUND A BUG THAT WAS NOT THE NINTH MISSION. Pricing the arms in one
process gave 272 / 279 / 279, and the same arm run first and third gave 272
and 279 - the mode was irrelevant. three_element_hard() was NOT IDEMPOTENT:
it read PROGRAM_REQS to find each card's ringed element BEFORE rewriting
PROGRAM_REQS into three slots, so the first call ringed element 0 on the two
cards whose printed dot sat in the fourth slot - via `next(..., 0)` finding
no dot at all - and a second call ringed the right one. Fixed 2026-12-22 by
capping the dots first, which is the order three_element_spec() uses and
whose comment explains exactly this hazard, two functions down.
  THE REFERENCE CHECK IN AGENTS.md WAS ALREADY RIGHT and did not move: it
configures once PER GAME, so it had always been in the converged state. What
moved is every harness that configures ONCE - aosdeck, aosmix, aosbench,
aosclean - from 272 to 279 on that cell. A check that disagreed with the
harness it checks is how this surfaced at all.
"""
import random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")

aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
assert ARM in aos.FINALE_NINTHS, ARM
aos.FINALE_NINTH = ARM

print("ARM %s  games=%d/tech/rung  seed=%d  deck=%d cards  base=%d"
      % (ARM, G, SEED, len(aos.MISSION_DECK_V5), aos.FINALE_MISSION_TARGET))
print("%-9s %7s %7s %7s %7s %8s %9s %9s" % (
    "rung", "win%", "finales", "finwin%", "ninths", "ninth%", "win|9th%",
    "win|<=8%"))

tot = {}
for ri, rung in enumerate(RUNGS):
    mix = aosdeck.MIX[rung]
    wins = fin = finwin = nine = ninewin = eightwin = 0
    for ti, t in enumerate(aos.TECHS):
        for i in range(G):
            rng = random.Random((SEED * 97 + ti * 7 + ri) * 100003 + i)
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=t)
            won = bool(g.play())
            wins += won
            s = getattr(g, "_fin_stat", None)
            if s is None:
                continue
            fin += 1
            finwin += won
            if s["missions"] > len(aos.MISSION_DECK_V5):
                nine += 1
                ninewin += won
            else:
                eightwin += won
    n = float(G * len(aos.TECHS))
    rest = fin - nine
    print("%-9s %7.2f %7d %7.2f %7d %8.2f %9.2f %9.2f" % (
        rung, 100.0 * wins / n, fin, 100.0 * finwin / fin if fin else 0.0,
        nine, 100.0 * nine / fin if fin else 0.0,
        100.0 * ninewin / nine if nine else 0.0,
        100.0 * eightwin / rest if rest else 0.0))
    tot[rung] = (nine, ninewin)

n9 = sum(v[0] for v in tot.values())
w9 = sum(v[1] for v in tot.values())
print("POOLED ninths %d  win|ninth %.2f" % (n9, 100.0 * w9 / n9 if n9 else 0.0))
print("DONE %s" % ARM)
