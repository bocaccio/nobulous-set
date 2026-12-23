"""THE REPRINT MANIFEST: exactly which Program cards change, and to what.

Jon approved the three-element cut on 2026-12-22, measured in aoselem.txt.
Until that day the proposal existed ONLY as a runtime mutation applied by
aos.three_element_hard() and aos.three_element_spec(), which is why
check_app_sync.py - an AST walk over the source - reported 0 failures while
the draft and the cards described different games. A source walk cannot see a
runtime mutation.

THIS SCRIPT TURNS THE MUTATION INTO A LIST A PERSON CAN READ AND A CHECK CAN
COMPARE. It prints, card by card, the printed front Targets, dots and
Overheated back against the ones the approved cut produces, and names every
card that changes. Run it with no argument to print the manifest; run it with
"check" to assert the generator still prints what this manifest calls the
"before" column, which is the guard that was missing.

AND THE ASSIGNMENT IS NOT FREE, WHICH THIS FILE FIRST GOT WRONG. On the
morning of 2026-12-22 it said the permutation was "free for flavour", because
every card in a class carries the same multiset and so "no card in a class is
harder than another". THAT IS TRUE ON THE REGULATED FRONT AND FALSE ON THE
OVERHEATED BACK, and it was wrong again about the ordering. Two measured
corrections, both made the same day:

  * WHICH TARGET CARRIES THE DOT is worth about NINE POINTS of Standard win
    rate (aosdot.py). The back is the front with +1 on the RINGED element and
    the ring is the colour dot, so the Target under the dot decides what the
    Overheated face asks. Under the index assignment the Volatile backs came
    out as three different multisets - {3,4,5}, {2,5,5} and {2,4,6} - and a
    6 is a far steeper ask than bumping a 2 to a 3.
  * AND THE ORDER OF THE OTHER TWO is worth about one point (aosorder.py),
    first caught as 2675 wins against 2744 out of 6000 ON IDENTICAL SEEDS,
    which a pure relabelling cannot produce. Elements resolve in order and
    the model's per-element decisions key on which elements are still
    unresolved - the Architect moves dice "between unresolved elements", the
    Engineer picks "up to 2 elements", and a clean-bar failure ends the run
    early. I did not isolate which channel dominates; the effect is measured,
    the mechanism is not.

SO THE ADOPTED RULE, and there is no free parameter left in it:

    THE COLOUR DOT KEEPS ITS PRINTED SLOT AND CARRIES THE CLASS'S LOWEST
    TARGET. THE OTHER TWO TARGETS FILL THE REMAINING SLOTS ASCENDING.

That pins one back multiset per class - Specialized {3,3,3}, Unstable
{3,3,4}, Volatile {3,4,5} - which makes "no card in a class is harder than
another" true on BOTH faces, keeps the largest Overheated Target at 5 rather
than printing a 6, and measured the only arm under the 2.1 bar on both seeds.

IT COSTS THREE MORE CARDS THAN THE FLOOR: 24, not 21. The three Specialized
Programs that already print three elements do not carry their dot on their
lowest Target, so pinning the dot moves their numbers too. All three classes
reprint entire.
"""
import ast, copy, io, os, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos

GEN = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "generator", "aos.py")
DECKS = ("Routine", "Specialized", "Unstable", "Volatile")


def generator_rows():
    """The printed cards, read from generator/aos.py as source.

    An AST walk, like check_app_sync.py's, because importing the generator
    renders cards. This is the PRINTED column by definition.
    """
    tree = ast.parse(io.open(GEN, encoding="utf-8").read())
    out = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        name = node.targets[0].id if isinstance(node.targets[0], ast.Name) else ""
        if name in ("ROUTINE", "SPECIALIZED", "UNSTABLE", "VOLATILE"):
            rows = []
            for row in node.value.elts:
                t = ast.literal_eval(row)
                rows.append((t[0], list(t[1]), t[2]))
            out[name.capitalize()] = rows
    return out


def adopt(cut_t, cut_r):
    """Apply the adopted rule over three_element_hard()'s index assignment.

    The dot keeps its printed slot and carries the class's lowest Target; the
    other two fill the remaining slots ascending. Routine is untouched, which
    the identity test below keeps true without naming it.
    """
    for deck in DECKS:
        # Only the classes the cut rewrote to ONE three-element multiset.
        # Routine keeps its mixed 3- and 4-element fronts and is skipped by
        # that test alone, without being named.
        widths = set(len(f) for f in cut_t[deck]["front"])
        if widths != {3}:
            continue
        ms = sorted(cut_t[deck]["front"][0])
        if any(sorted(f) != ms for f in cut_t[deck]["front"]):
            continue
        lo, rest = ms[0], ms[1:]
        fronts, backs = [], []
        for row in cut_r[deck]:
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
        cut_t[deck]["front"] = fronts
        cut_t[deck]["back"] = backs


def main():
    printed_t = copy.deepcopy(aos.PROGRAM_TARGETS)
    printed_r = copy.deepcopy(aos.PROGRAM_REQS)
    aos.three_element_hard()
    aos.three_element_spec(dots=None)
    cut_t, cut_r = aos.PROGRAM_TARGETS, aos.PROGRAM_REQS
    rows = generator_rows()
    adopt(cut_t, cut_r)

    if len(sys.argv) > 1 and sys.argv[1] == "check":
        # THE GUARD THAT WAS MISSING: the generator must still print what the
        # "before" column says. If someone edits generator/aos.py, this fails
        # and the manifest has to be re-derived rather than silently rotting.
        bad = 0
        for deck in DECKS:
            for i, (nm, tg, mk) in enumerate(rows[deck]):
                if list(printed_t[deck]["front"][i]) != tg:
                    print("STALE %s %s: generator %s, manifest before %s"
                          % (deck, nm, tg, printed_t[deck]["front"][i]))
                    bad += 1
        print("%d stale row(s)" % bad)
        return bad

    print("THE REPRINT MANIFEST - 21 cards, approved 2026-12-22")
    print("=" * 72)
    print("front/back Targets and the colour dots, printed against the cut.")
    print("A card is listed as CHANGED when its element COUNT moves; a card")
    print("whose count holds but whose Targets move is listed as RETARGETED.")
    print()
    total = changed = retarget = 0
    for deck in DECKS:
        print("-- %s %s" % (deck, "-" * (68 - len(deck))))
        for i, (nm, tg, mk) in enumerate(rows[deck]):
            pf = list(printed_t[deck]["front"][i])
            cf = list(cut_t[deck]["front"][i])
            pb = list(printed_t[deck]["back"][i])
            cb = list(cut_t[deck]["back"][i])
            pd = [c for c in printed_r[deck][i] if c]
            cd = [c for c in cut_r[deck][i] if c]
            total += 1
            if len(pf) != len(cf):
                tag = "CHANGED  "
                changed += 1
            elif pf != cf or pd != cd:
                tag = "RETARGET "
                retarget += 1
            else:
                tag = "         "
            print("  %s%-30s %-14s -> %-12s" % (tag, nm, pf, cf))
            if tag != "         ":
                print("  %s%-30s back %-9s -> %-12s dots %s -> %s"
                      % (" " * 9, "", pb, cb, pd or "-", cd or "-"))
        print()
    print("%d cards: %d change element count, %d retargeted, %d untouched"
          % (total, changed, retarget, total - changed - retarget))
    print()
    print("THE ASSIGNMENT ABOVE IS THE ADOPTED RULE, NOT A FREE CHOICE.")
    print("The dot keeps its printed slot and carries the class's lowest")
    print("Target; the other two fill the remaining slots ascending. Both")
    print("halves were measured - the dot is worth ~9 points of Standard win")
    print("rate and the ordering ~1 - after this file first called them free.")
    print("One back multiset per class, so no card in a class is harder than")
    print("another on EITHER face, and no Overheated Target above 5.")
    print()
    for deck in DECKS:
        bs = sorted(set(tuple(sorted(b)) for b in cut_t[deck]["back"]))
        print("  %-13s back multiset(s) %s" % (deck, bs))
    print()

    # AND THE FREE ASSIGNMENT IS WORTH A CARD. A card that already prints
    # three elements in the right multiset needs no reprint at all - give it
    # the permutation it already carries. The index assignment above does not
    # bother, so it reprints one card for nothing.
    print("THE COST: the floor, and what the adopted rule costs above it")
    print("-" * 72)
    floor = 0
    for deck in DECKS:
        # A DECK THE CUT DOES NOT TOUCH COSTS NOTHING. Routine is not in the
        # cut at all, and an earlier version of this block charged it two
        # cards by assuming every deck was rewritten to one multiset.
        if printed_t[deck]["front"] == cut_t[deck]["front"]:
            print("  %-13s not in the cut, 0 of %d"
                  % (deck, len(rows[deck])))
            continue
        want = sorted(cut_t[deck]["front"][0])
        keep = []
        for i, (nm, tg, mk) in enumerate(rows[deck]):
            if len(tg) == len(want) and sorted(tg) == want:
                keep.append(nm)
        n = len(rows[deck])
        must = sum(1 for i, (nm, tg, mk) in enumerate(rows[deck])
                   if len(list(cut_t[deck]["front"][i])) != len(tg)
                   or sorted(tg) != want)
        floor += must
        print("  %-13s multiset %-10s %d of %d need reprinting"
              % (deck, tuple(want), must, n))
        if keep and must < n:
            print("  %-13s already right, keep as printed: %s"
                  % ("", ", ".join(keep)))
    print()
    print("  FLOOR %d cards - what the element count alone forces." % floor)
    print("  THE ADOPTED RULE REPRINTS %d, which is %d more: pinning the dot"
          % (changed + retarget, changed + retarget - floor))
    print("  to the lowest Target moves the three Specialized Programs that")
    print("  already print three elements but do not dot their lowest. All")
    print("  three classes in the cut reprint entire. That is the price of")
    print("  one back multiset per class, and it was taken deliberately.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
