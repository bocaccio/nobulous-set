"""Do the eight mission cards' CLAUSES earn their art, on top of the Target
spread the deck already carries?

Three arms, nested so each adds one thing:
  A  uniform   flat Target 6, no clauses      - the stack of eight 6s
  B  targets   the deck's eight Targets       - spread only
  C  deck      Targets AND clauses            - the designed deck
C - B is what the printed text buys. B - A is already known to be large.

deck7/targets7 are the same arms with every Target raised by one, which is
the cut that landed; deck8 is deck7 with Hard Shoulder in Emergency
Reroute's slot, i.e. the deck the draft rulebook prints. Pass a clause as
argv[3] for a leave-one-out against whichever arm you named.
"""
import os, random, sys
sys.path.insert(0, r"C:\Users\weeks\Documents\BoardGame\20 Strong\NobulousSet_repo\simulation")
import aos

MIX = {"Easy": (8, 4, 2, 0), "Standard": (0, 6, 7, 1),
       "Hard": (1, 4, 6, 3), "Nobulous": (0, 3, 4, 7)}
DECK = aos.MISSION_DECK_V1
TARGETS = tuple(t for t, _c in DECK)


def configure():
    aos.three_element_hard()
    aos.three_element_spec(dots=None)
    for k, v in dict(
            DECK_CLOCK=True, INSTALL_BARS=("clean", "clean"),
            CF_SETS_ASIDE=True, OVERHEAT_RETRY=True, OVERHEAT_ON_FLIP=False,
            OVERHEAT_SUPPLY=-1, START_HP=2, FINALE_MODE="missions",
            FINALE_ALLOWANCE=2, FINALE_THREATS=True,
            FINALE_MISSION_FUND="all", FINALE_THREAT_RATE=1,
            FINALE_THREAT_CLEAR=3, FINALE_THREAT_BITE=1,
            FINALE_THREAT_RECOVERY=2, FINALE_THREAT_FUSE=2,
            # CHIP OFF SINCE 2026-12-24, AND IT IS A COMPONENT DECISION
            # BEFORE IT IS A DIFFICULTY ONE. True left part-damage on a
            # threat, so a threat held 0, 1 or 2 of a 3-point clear - three
            # states, which no card face can show, so the kit printed a
            # double-sided damage chit. Jon: "There should be no chits.
            # Only cards, the 20 dice, and the dial chip." False removes
            # the STATE rather than shrinking it: a threat is cleared
            # outright in one turn or not at all.
            #   MEASURED BEFORE IT WAS TAKEN, four rungs, simulation/
            # aosrow.txt. Against the peg this reads 69.9 / 46.3 / 36.0 /
            # 14.1, mean |off| 1.67 against the 2.1 bar, where chip True
            # read 1.25 - so it costs 0.42 and still passes. It also makes
            # the payload BITE HARDER, 6.0% of games against 4.2%, which is
            # the opposite of what dropping a component usually costs. The
            # alternative that keeps the chit off by cutting the clear cost
            # to 2 is worse on both counts: 1.75 and 1.9%.
            #   THE REFERENCE CELL IN AGENTS.md MOVED 279 -> 270 WITH THIS.
            # Every reworked-finale figure recorded before 2026-12-24 was
            # measured at chip True; aos.FINALE_THREAT_CHIP reproduces them.
            FINALE_THREAT_CHIP=False, FINALE_THREAT_HP=0,
            FINALE_MISSION_TARGET=6, FINALE_TRACK=4,
            # 0.5 until 2026-12-19. IT WAS NOT MIS-SET, IT WAS STALE:
            # fitted on 2026-12-17 against a Target-6 deck, before every
            # Target went up by one and before the payload track existed.
            # Re-swept on the printed deck the curve peaks at 1.5 and falls
            # off a cliff at 1.75 (-1.96) and 2.0 (-6.00), and the cliff is
            # the payload track crossing its loss threshold, not a policy
            # discontinuity - the commitment moves smoothly across it. 1.0
            # is the part of the gain that replicates on both seed pairs
            # (+0.96 and +0.73 at Easy); past it one pair gives +0.71 and
            # the other +0.14. Sitting below the argmax is deliberate: the
            # loss is asymmetric and the cliff moves when a Target does.
            # THE WRITE-OFF, ON since 2026-12-21. "card" and not "state":
            # both older modes bar on the Target and the dearest card in the
            # deck carries the highest one, so a Target bar abandons Point
            # of No Return first and spent 53 of 58 write-offs on it. Bar 7
            # is an interior optimum, worth about +1.0 point of whole-game
            # win, replicated on two seed pairs. The rungs below were
            # re-placed against it.
            FINALE_TRIAGE_MODE="card", FINALE_TRIAGE_BAR=7.0,
            # THE NINTH MISSION, settled 2026-12-22. The deck holds eight
            # cards and a trio of three three-element backs asks nine; the
            # code used to fall back to the bare base Target with no clause,
            # which is a tied-easiest card carrying no text. All three
            # answers are worth about a tenth of a point, so this was chosen
            # on structure: "reshuffle" is the only one that does not change
            # how often its own case arises. See aosninth.txt.
            FINALE_NINTH="reshuffle",
            FINALE_COMMIT_MARGIN=1.0).items():
        setattr(aos, k, v)


def arm(name, drop=None):
    """Set the deck dials for one arm. drop=<clause> blanks that one card.

    drop reaches EVERY deck arm, not just the mean-6 one: the leave-one-out
    for Hard Shoulder has to come off deck8, because that is the deck the
    card is actually printed in.
    """
    aos.FINALE_MISSION_DECK = None
    aos.FINALE_MISSION_TARGETS = None
    if name == "uniform7":
        # The flat deck AT THE PRINTED TARGETS. "uniform" is flat 6, which
        # was the right control before every Target went up by one and the
        # wrong one after: comparing a flat 6 against a spread of 6-10
        # charges the spread for the raise as well as for the spread.
        aos.FINALE_MISSION_TARGET = 7
    elif name == "targets":
        aos.FINALE_MISSION_TARGETS = TARGETS
    elif name == "targets7":
        aos.FINALE_MISSION_TARGETS = tuple(t + 1 for t in TARGETS)
    elif (name in ("deck", "deck7", "deck9", "deck10", "absorb")
            or name.startswith("deck8")):
        d = DECK
        if (name.startswith("deck7") or name.startswith("deck8")
                or name in ("deck9", "deck10")):
            d = tuple((t + 1, c) for t, c in d)
        if name.startswith("deck8") or name in ("deck9", "deck10"):
            # the printed deck: Hard Shoulder in Emergency Reroute's slot
            d = tuple((t, ("noadvance" if c == "reroute" else c))
                      for t, c in d)
            if name == "deck8":
                assert d == aos.MISSION_DECK_V3, d
            if name == "deck9":
                d = aos.MISSION_DECK_V4
            if name == "deck10":
                d = aos.MISSION_DECK_V5
        if name == "absorb":
            d = tuple((t, ("absorb" if c == "reroute" else c))
                      for t, c in d)
        if "~" in name:
            # deck8~<old>=<new> - swap ONE card's clause and leave its
            # Target and every other card alone. The baseline for such a
            # swap is deck8 with <old> dropped, which for the two dead
            # cards IS the base deck to every digit, so no extra arm is
            # needed to read the difference.
            _o, _n = name.split("~")[1].split("=")
            assert any(c == _o for _t, c in d), "no %s in this deck" % _o
            d = tuple((t, (_n if c == _o else c)) for t, c in d)
        if name.startswith("deck8@"):
            # retarget:<clause>:<Target> - move ONE card's Target and leave
            # the rest alone. This is how a no-op clause is told apart from
            # an unimplemented one: blind and floor2 both reproduce the base
            # deck to every digit, and a predicate that cannot distinguish
            # "did nothing here" from "does nothing ever" is the predicate
            # this project keeps being burned by. Move the card off the
            # coincidence and the clause has to either bite or be dead.
            _c, _t = name.split("@")[1].split(":")
            d = tuple(((int(_t) if c == _c else t), c) for t, c in d)
        if drop is not None:
            assert any(c == drop for _t, c in d), "no %s in this deck" % drop
            d = tuple((t, (None if c == drop else c)) for t, c in d)
        aos.FINALE_MISSION_DECK = d


_MARGIN = [None]


def run(name, games, seeds, drop=None):
    configure()
    if _MARGIN[0] is not None:
        aos.FINALE_COMMIT_MARGIN = _MARGIN[0]
    arm(name, drop)
    out, fired = {}, {}
    for rung, mix in MIX.items():
        wins = n = 0
        fin_n = fin_w = 0
        dear_n = 0.0
        fails = track = comm = 0.0
        lost = stand = turns = 0.0
        braced = brace_fund = 0.0
        for sd in seeds:
            for ti, t in enumerate(aos.TECHS):
                for i in range(games):
                    rng = random.Random((sd * 97 + ti) * 100003 + i)
                    g = aos.Game("Specialized", rng, "none",
                                 composition=mix, tech=t)
                    w = g.play()
                    n += 1
                    wins += bool(w)
                    st = getattr(g, "_fin_stat", None)
                    if st:
                        fin_n += 1
                        fin_w += bool(w)
                        fails += st["fails"]
                        track += st["track"]
                        comm += st["committed"]
                        lost += st["lost_track"]
                        stand += st["standing"]
                        turns += st["turns"]
                        dear_n += st["dear_n"]
                        braced += st["braced"]
                        brace_fund += st["brace_fund"]
                        for k, v in st.items():
                            if k.startswith("c_"):
                                fired[k] = fired.get(k, 0) + v
        out[rung] = (100.0 * wins / n, 100.0 * fin_w / max(1, fin_n),
                     fails / max(1, fin_n), track / max(1, fin_n),
                     100.0 * lost / max(1, fin_n),
                     100.0 * stand / max(1.0, turns), fin_n,
                     braced / max(1, fin_n),
                     brace_fund / max(1.0, dear_n),
                     comm / max(1.0, turns))
    return out, fired


if __name__ == "__main__":
    what = sys.argv[1]
    games = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    drop = None
    for tok in (sys.argv[3].split("+") if len(sys.argv) > 3 else []):
        if tok in ("none", "-", ""):
            continue           # a placeholder, so seeds can be argv[4]
        if tok.startswith("margin="):
            # THE CONTROL FOR FINALE_COMMIT_BRACE. If the GLOBAL margin is
            # also monotone then the brace is not about the dear card at
            # all - it is the policy under-committing everywhere, leaking
            # in through the one card the dial happens to touch.
            # configure() sets this dial, so the override lands after it.
            _MARGIN[0] = float(tok.split("=")[1])
            print("  FINALE_COMMIT_MARGIN = %.2f" % _MARGIN[0])
        elif tok.startswith("brace="):
            # FINALE_COMMIT_BRACE: teach the commitment to read Point of No
            # Return. configure() does not touch it, so this sticks.
            aos.FINALE_COMMIT_BRACE = float(tok.split("=")[1])
            print("  FINALE_COMMIT_BRACE = %.2f" % aos.FINALE_COMMIT_BRACE)
        elif tok.startswith("dear="):
            # THE SECOND CONTROL. Point the brace at a card whose failure
            # costs ONE of the allowance. If bracing any card buys the same,
            # the brace is about the Target and not about the double cost.
            aos.FINALE_DEAR_CLAUSES = (tok.split("=")[1],)
            print("  FINALE_DEAR_CLAUSES = %s" % (aos.FINALE_DEAR_CLAUSES,))
        elif tok.startswith("keep="):
            # the "either" clause's own dial, so the choice can be swept
            aos.FINALE_EITHER_KEEP = int(tok.split("=")[1])
            print("  FINALE_EITHER_KEEP = %d" % aos.FINALE_EITHER_KEEP)
        else:
            drop = tok
    seeds = (61, 907)
    if len(sys.argv) > 4:
        seeds = tuple(int(x) for x in sys.argv[4].split(","))
    res, fired = run(what, games, seeds, drop)
    print("  seeds %s" % (seeds,))
    print("ARM %s  games=%d a Technician a seed%s"
          % (what, games, "  drop=%s" % drop if drop else ""))
    print("  rung        win   finale  fails  track  lost%  stand%"
          "  fund      n")
    for rung, (w, f, fl, tr, lo, sd, n, br, bf, fu) in res.items():
        print("  %-10s %6.2f  %6.2f  %5.2f  %5.2f  %5.1f  %5.1f  %5.3f  %5d"
              % (rung, w, f, fl, tr, lo, sd, fu, n))
    if any(res[r][8] for r in res):
        # What the brace BOUGHT: Assemblies funding a dear mission. The
        # denominator is the dear card's own REVEALS, not every finale, so
        # the figure is comparable against an unbraced arm.
        print("  brace: fired a finale / Assemblies a dear mission")
        for rung in res:
            print("    %-10s %6.3f  %6.3f" % (rung, res[rung][7],
                                              res[rung][8]))
    if fired:
        print("  clause firings a finale:")
        tot = sum(res[r][6] for r in res)
        for k in sorted(fired):
            print("    %-12s %6.3f" % (k[2:], fired[k] / max(1, tot)))
