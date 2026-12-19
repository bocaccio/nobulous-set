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
            FINALE_THREAT_CHIP=True, FINALE_THREAT_HP=0,
            FINALE_MISSION_TARGET=6, FINALE_TRACK=4,
            FINALE_COMMIT_MARGIN=0.5).items():
        setattr(aos, k, v)


def arm(name, drop=None):
    """Set the deck dials for one arm. drop=<clause> blanks that one card.

    drop reaches EVERY deck arm, not just the mean-6 one: the leave-one-out
    for Hard Shoulder has to come off deck8, because that is the deck the
    card is actually printed in.
    """
    aos.FINALE_MISSION_DECK = None
    aos.FINALE_MISSION_TARGETS = None
    if name == "targets":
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


def run(name, games, seeds, drop=None):
    configure()
    arm(name, drop)
    out, fired = {}, {}
    for rung, mix in MIX.items():
        wins = n = 0
        fin_n = fin_w = 0
        fails = track = comm = 0.0
        lost = stand = turns = 0.0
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
                        for k, v in st.items():
                            if k.startswith("c_"):
                                fired[k] = fired.get(k, 0) + v
        out[rung] = (100.0 * wins / n, 100.0 * fin_w / max(1, fin_n),
                     fails / max(1, fin_n), track / max(1, fin_n),
                     100.0 * lost / max(1, fin_n),
                     100.0 * stand / max(1.0, turns), fin_n)
    return out, fired


if __name__ == "__main__":
    what = sys.argv[1]
    games = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    drop = sys.argv[3] if len(sys.argv) > 3 else None
    if drop in ("none", "-", ""):
        drop = None            # a placeholder, so seeds can be argv[4]
    if drop and drop.startswith("keep="):
        # the "either" clause's own dial, so the choice can be swept
        aos.FINALE_EITHER_KEEP = int(drop.split("=")[1])
        print("  FINALE_EITHER_KEEP = %d" % aos.FINALE_EITHER_KEEP)
        drop = None
    seeds = (61, 907)
    if len(sys.argv) > 4:
        seeds = tuple(int(x) for x in sys.argv[4].split(","))
    res, fired = run(what, games, seeds, drop)
    print("  seeds %s" % (seeds,))
    print("ARM %s  games=%d a Technician a seed%s"
          % (what, games, "  drop=%s" % drop if drop else ""))
    print("  rung        win   finale  fails  track  lost%  stand%     n")
    for rung, (w, f, fl, tr, lo, sd, n) in res.items():
        print("  %-10s %6.2f  %6.2f  %5.2f  %5.2f  %5.1f  %5.1f  %5d"
              % (rung, w, f, fl, tr, lo, sd, n))
    if fired:
        print("  clause firings a finale:")
        tot = sum(res[r][6] for r in res)
        for k in sorted(fired):
            print("    %-12s %6.3f" % (k[2:], fired[k] / max(1, tot)))
