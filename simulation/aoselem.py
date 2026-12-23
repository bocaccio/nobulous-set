"""THREE ELEMENTS OR FOUR - and is the reprint avoidable?

The draft rulebook assumes Unstable and Volatile Programs carry THREE
elements with their difficulty in the Targets; generator/aos.py prints FOUR.
The draft calls this open and says "the sync check says so". IT DOES NOT:
check_app_sync.py walks simulation/aos.py as an AST, so it compares the
generator against aos.py's IMPORT-TIME tables - which still print four and
therefore agree. The three-element cut exists only as a runtime mutation
applied by three_element_hard() and three_element_spec(), and nothing in the
repository compares the CONFIGURED rework against the cards.

WHAT THE CUT ACTUALLY TOUCHES, measured rather than assumed:
  * The Assembly backs are UNCHANGED, so the mission count is still 6-9 and
    the finale work of the last few days is unaffected either way.
  * TWENTY-ONE PROGRAM CARDS change element count, not sixteen: Unstable 8,
    Volatile 8, and five of the eight Specialized (printed 3/4/3/4/3/4/4/4).
    Specialized also has its dots capped. three_element_spec() is as
    unprinted as three_element_hard() and the draft's open item names only
    two of the three classes.

AND THERE IS A NO-REPRINT OPTION NOBODY HAS MEASURED. three_element_hard()'s
docstring says the cut was Jon's call "against the alternative of loosening
the install bar on the Overheated face" - and INSTALL_BARS' own comment calls
("clean", "nocat") THE REWRITE, keeping ("clean", "clean") only "so the cost
of that cliff can be measured rather than asserted". The rework harnesses are
configured with ("clean", "clean"). So the two fixes are SUBSTITUTES for the
same deficiency - a clean bar multiplying over elements - and the question is
which one the set pays for:

  arm        elements  Overheated bar   what it costs
  3-clean    three     clean            21 cards reprinted. The incumbent;
                                        every rework figure uses it.
  4-nocat    four      nocat            NOTHING PRINTED. A rules change.
  4-clean    four      clean            the control: the game as the cards
                                        stand, which is why something had
                                        to change at all.
  3-nocat    three     nocat            both, to see whether they stack.

argv[1] arm, argv[2] games a technician a rung, argv[3] seed.
"""
import copy, random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos, aosdeck, peg

ARM, G, SEED = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")
ARMS = {"3-clean": (3, "clean"), "4-nocat": (4, "nocat"),
        "4-clean": (4, "clean"), "3-nocat": (3, "nocat")}
assert ARM in ARMS, ARM
ELEMS, BAR = ARMS[ARM]

# The printed tables, before configure() mutates them.
PRINTED = (copy.deepcopy(aos.PROGRAM_TARGETS), copy.deepcopy(aos.PROGRAM_REQS))
aosdeck.configure()
aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
if ELEMS == 4:
    # Put the PRINTED cards back, in place: aos.py's functions close over the
    # module globals by name, so rebinding would work, but mutating keeps any
    # other holder of the dict honest.
    for live, orig in ((aos.PROGRAM_TARGETS, PRINTED[0]),
                       (aos.PROGRAM_REQS, PRINTED[1])):
        live.clear()
        live.update(copy.deepcopy(orig))
aos.INSTALL_BARS = ("clean", BAR)

print("ARM %s  elements=%d  bars=%s  games=%d/tech/rung  seed=%d"
      % (ARM, ELEMS, aos.INSTALL_BARS, G, SEED))
print("  element counts: " + "  ".join(
    "%s %s" % (k, sorted(set(len(x) for x in aos.PROGRAM_TARGETS[k]["front"])))
    for k in ("Routine", "Specialized", "Unstable", "Volatile")))
print("%-9s %8s %8s %9s %9s" % ("rung", "win%", "finales", "finwin%", "reached%"))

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
    print("%-9s %8.2f %8d %9.2f %9.2f"
          % (rung, 100.0 * wins / n, fin,
             100.0 * finwin / fin if fin else 0.0, 100.0 * fin / n))

off = peg.off(tuple(figs))
print("house   %s" % (peg.house_tuple(),))
print("off     %s" % (tuple("%+.2f" % v for v in off),))
print("mean|off| %.2f   shape %.2f   Standard %s"
      % (sum(abs(v) for v in off) / 4.0, peg.shape_error(tuple(figs)),
         peg.in_band(figs[1])))
print("DONE %s" % ARM)
