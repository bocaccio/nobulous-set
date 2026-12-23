"""Re-cut the four AoS mixes against the DESIGNED mission deck.

Two stages, because one shared random stream across cells correlates them:
  sweep  - cheap, one seed, ranks all 456 legal 14-card mixes
  place  - the four picked, on seeds the pick was NOT made on
Never place from the sweep's own numbers.
"""
import os, random, sys
sys.path.insert(0, r"C:\Users\weeks\Documents\BoardGame\20 Strong\NobulousSet_repo\simulation")
import aos, peg

MIXES = [(r, s, u, v) for r in range(9) for s in range(9)
         for u in range(9) for v in range(9) if r + s + u + v == 14]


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
            FINALE_COMMIT_MARGIN=1.0,
            FINALE_MISSION_TARGETS=None,
            # V2 UNTIL 2026-12-21, which re-cut the ladder against a deck
            # nobody plays: V2 is the Target-6 deck from before every Target
            # went up by one, before the payload track, and with three of
            # the printed clauses absent. The docstring said "the DESIGNED
            # mission deck" and was right when it was written.
            FINALE_MISSION_DECK=aos.MISSION_DECK_V5).items():
        setattr(aos, k, v)


def measure(mix, games, seeds):
    wins = n = 0
    fin_n = fin_w = 0
    for sd in seeds:
        for ti, t in enumerate(aos.TECHS):
            for i in range(games):
                rng = random.Random((sd * 97 + ti) * 100003 + i)
                g = aos.Game("Specialized", rng, "none",
                             composition=mix, tech=t)
                w = g.play()
                n += 1
                wins += bool(w)
                if getattr(g, "_fin_stat", None):
                    fin_n += 1
                    fin_w += bool(w)
    return (100.0 * wins / n, 100.0 * fin_w / max(1, fin_n), fin_n)


if __name__ == "__main__":
    configure()
    mode = sys.argv[1]
    if mode == "sweep":
        shard, nshard = int(sys.argv[2]), int(sys.argv[3])
        games = int(sys.argv[4]) if len(sys.argv) > 4 else 40
        for k, mix in enumerate(MIXES):
            if k % nshard != shard:
                continue
            w, f, _n = measure(mix, games, (1301,))
            print("%d %d %d %d  %.2f  %.2f" % (mix + (w, f)), flush=True)
    else:
        games = int(sys.argv[2]) if len(sys.argv) > 2 else 400
        sds = tuple(int(x) for x in sys.argv[3].split(","))
        picks = [tuple(int(x) for x in a.split(",")) for a in sys.argv[4:]]
        names = ["Easy", "Standard", "Hard", "Nobulous"]
        figs = []
        print("PLACEMENT - %d games a Technician a seed, seeds %s"
              % (games, sds))
        print("  rung        mix            win   finale     peg    off")
        for nm, mix, pg in zip(names, picks, peg.house_tuple()):
            w, f, n = measure(mix, games, sds)
            figs.append(w)
            print("  %-10s %-12s %6.2f  %6.2f  %6.2f  %+5.2f"
                  % (nm, str(mix), w, f, pg, w - pg))
        off = peg.off(tuple(figs))
        print("  |off| mean  %.2f   shape %.2f"
              % (sum(abs(x) for x in off) / 4.0, peg.shape_error(tuple(figs))))
