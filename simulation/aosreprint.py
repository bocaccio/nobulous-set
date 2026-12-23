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

WHAT IT CANNOT DECIDE, and deliberately leaves open: WHICH permutation goes on
WHICH named card. three_element_hard() assigns them by index - card i takes
permutation i % 6 - and that is arbitrary. The multiset is what was measured,
and every card in a class carries the same one, so the model is INDIFFERENT to
the assignment: that is the whole point of "no card in a class is harder than
another". The assignment is therefore free for flavour, and should be chosen
to suit each card's name rather than left at an index. aosreprint.txt lists
the model's arbitrary choice as a starting point, not as a result.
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


def main():
    printed_t = copy.deepcopy(aos.PROGRAM_TARGETS)
    printed_r = copy.deepcopy(aos.PROGRAM_REQS)
    aos.three_element_hard()
    aos.three_element_spec(dots=None)
    cut_t, cut_r = aos.PROGRAM_TARGETS, aos.PROGRAM_REQS
    rows = generator_rows()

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
    print("THE PERMUTATION ASSIGNMENT ABOVE IS ARBITRARY AND FREE.")
    print("three_element_hard() assigns permutation i % 6 to card i. Every")
    print("card in a class carries the same multiset, so the model cannot")
    print("tell one assignment from another - which is the point of the cut.")
    print("Choose the assignment for flavour when the cards are redrawn.")
    print()

    # AND THE FREE ASSIGNMENT IS WORTH A CARD. A card that already prints
    # three elements in the right multiset needs no reprint at all - give it
    # the permutation it already carries. The index assignment above does not
    # bother, so it reprints one card for nothing.
    print("THE FLOOR: what the reprint costs if the assignment is chosen well")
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
    print("  FLOOR %d cards. The index assignment above reprints %d, so it"
          % (floor, changed + retarget))
    print("  spends %d card(s) for nothing: a card that already prints the"
          % (changed + retarget - floor))
    print("  right three numbers should simply keep them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
