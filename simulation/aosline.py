"""DOES THE COMMIT DECISION SURVIVE THE ALL-OR-NOTHING LINE?

The kit's threat damage stopped persisting on 2026-12-24, so the set could
go on printing cards and nothing else: 3 damage clears a threat and the
three must arrive in ONE TURN. aosrow.txt measured what that costs in
LEVEL - 0.42 of mean |off|, and a payload that bites harder. It says
nothing about the thing the rulebooks then flagged as open:

    holding the line for one or two successes now pays NOTHING, so is
    "fund the mission or hold the line" still a decision every turn, or
    has it collapsed into "always fund"?

A LEVEL MEASUREMENT CANNOT ANSWER THAT. A game can be exactly as hard with
the choice removed - see [[variance-is-upside]], a flat margin curve is not
an absent decision, and its converse. What prices a decision is the gap
between playing it well and not playing it at all, which is an INTERVAL and
not a number: [[price-against-two-policies]].

    policy  ALL   every Assembly funds the mission, nobody ever holds.
                  FINALE_COMMIT_ABSOLUTE huge, so no subset clears `want`
                  and _finale_commit falls through to its default.
    policy  ONE   exactly one Assembly funds, the other two always hold.
                  FINALE_COMMIT_ABSOLUTE 0, so k=1 clears on the first try.
    policy  READ  the printed policy: commit the FEWEST Assemblies whose
                  expected successes clear the Target by FINALE_COMMIT_MARGIN.

READ beats both ends by the value of reading the board. If that spread
collapses when damage stops carrying, the decision went with it.

    python aosline.py           the spread, chip ON against chip OFF
    python aosline.py mix       what the policy actually commits, by turn
    python aosline.py margin    is the optimum INTERIOR, or at a corner?

AND MIND WHAT "ALL" MEANS HERE. It is not a straw man: committing all three
is the right answer on a hard Target, and ONE is right on an easy one. The
question is whether CHOOSING still pays once the line's small outputs are
worthless.
"""
import collections
import random
import statistics
import sys

import aos
import aosdeck
import peg

MIX = aosdeck.MIX
PEG = peg.house_tuple()
GAMES = 1500
SEED = 70000

POLICIES = (
    ("ALL  (never hold)", dict(FINALE_COMMIT_ABSOLUTE=999.0)),
    ("ONE  (always hold 2)", dict(FINALE_COMMIT_ABSOLUTE=0.0)),
    ("READ (printed)", dict()),
)
# The dials this file sets, so an arm that names none inherits nothing from
# the arm before it. aosdeck.configure() does not know FINALE_COMMIT_ABSOLUTE
# is being swept here - the same trap aosrow.py fell into on its baseline.
DEFAULTS = dict(FINALE_COMMIT_ABSOLUTE=None, FINALE_COMMIT_MARGIN=1.0)


def arm(chip, **kw):
    aosdeck.configure()
    aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
    aos.FINALE_THREAT_CHIP = chip
    for k, v in DEFAULTS.items():
        setattr(aos, k, v)
    for k, v in kw.items():
        assert hasattr(aos, k), k
        setattr(aos, k, v)


def run(rung, games=GAMES, seed=SEED):
    """Play a rung and capture every finale's stats, plus the line's waste."""
    comp = MIX[rung]
    stats, spare_in, spare_used = [], [], []
    o_thr, o_hold = aos.Game._finale_threatened, aos.Game._finale_hold

    def hold(self, threats, spare, spent, pool, _o=o_hold):
        was = self._fin_stat["cleared"]
        r = _o(self, threats, spare, spent, pool)
        spare_in.append(spare)
        spare_used.append((self._fin_stat["cleared"] - was)
                          * aos.FINALE_THREAT_CLEAR)
        return r

    def thr(self, adv, _o=o_thr):
        r = _o(self, adv)
        stats.append(dict(self._fin_stat))
        return r

    aos.Game._finale_hold, aos.Game._finale_threatened = hold, thr
    wins = 0
    try:
        for i in range(games):
            wins += bool(aos.Game(rung, random.Random(seed + i), "none",
                                  composition=comp, tech="architect").play())
    finally:
        aos.Game._finale_hold, aos.Game._finale_threatened = o_hold, o_thr
    tot = float(sum(spare_in)) or 1.0
    return wins, games, stats, 100.0 * (1 - sum(spare_used) / tot)


def spread(chip):
    """The three policies, four rungs, and the width between the ends."""
    print("\nDAMAGE %s" % ("CARRIES (the old rule)" if chip
                           else "DOES NOT CARRY (printed since 2026-12-24)"))
    print("%-22s %s  | %5s  %s" % ("policy", "  Easy  Std Hard  Nob",
                                   "|off|", "line waste"))
    got = {}
    for label, kw in POLICIES:
        row, waste = [], []
        for rung in ("Easy", "Standard", "Hard", "Nobulous"):
            arm(chip, **kw)
            w, n, _s, ws = run(rung)
            row.append(100.0 * w / n)
            waste.append(ws)
        got[label] = row
        off = list(peg.off(row))
        print("%-22s %s  | %5.2f  %5.1f%%"
              % (label, " ".join("%5.1f" % g for g in row),
                 sum(abs(o) for o in off) / 4.0,
                 sum(waste) / len(waste)))
    read = got["READ (printed)"]
    print("%-22s %s" % ("READ - best end",
                        " ".join("%+5.1f" % (r - max(a, b)) for r, a, b
                                 in zip(read, got["ALL  (never hold)"],
                                        got["ONE  (always hold 2)"]))))
    print("%-22s %s" % ("ALL - ONE (the ends)",
                        " ".join("%+5.1f" % (a - b) for a, b
                                 in zip(got["ALL  (never hold)"],
                                        got["ONE  (always hold 2)"]))))
    return got


def by_spread():
    print("THE VALUE OF THE DECISION is READ minus the better of the two")
    print("ends. A decision that has collapsed shows a figure near zero at")
    print("every rung: the board stopped being worth reading.")
    a = spread(True)
    b = spread(False)
    print("\nWHAT THE RULE CHANGE DID TO IT, rung by rung:")
    for label in (lab for lab, _k in POLICIES):
        print("%-22s %s" % (label, " ".join("%+5.1f" % (y - x) for x, y
                                            in zip(a[label], b[label]))))


def by_mix():
    """What the policy COMMITS, turn by turn.

    A MEAN IS NOT EVIDENCE HERE. "1.60 of 3" is what a policy that always
    commits 1.6 would print and also what a 40/60 split of 1 and 2 would,
    and only the second is a decision. So this counts the turns.
    """
    print("HOW MANY ASSEMBLIES THE PRINTED POLICY COMMITS, per finale turn.")
    print("0 is a mission written off on purpose. A policy that has stopped")
    print("choosing reads as one column at or near 100%.")
    print("%-24s %7s %7s %7s %7s %7s  %7s"
          % ("arm", "0", "1", "2", "3", "turns", "waste"))
    for rung in ("Easy", "Standard", "Hard", "Nobulous"):
        print(" %s" % rung)
        for chip in (True, False):
            arm(chip)
            hist = collections.Counter()
            o_c = aos.Game._finale_commit

            def commit(self, adv, pool, need, threats, failed, clause=None,
                       _o=o_c):
                f, h = _o(self, adv, pool, need, threats, failed, clause)
                hist[len(f)] += 1
                return f, h

            aos.Game._finale_commit = commit
            try:
                _w, _n, _s, waste = run(rung)
            finally:
                aos.Game._finale_commit = o_c
            tot = float(sum(hist.values())) or 1.0
            print("  %-22s %6.1f%% %6.1f%% %6.1f%% %6.1f%% %7d  %6.1f%%"
                  % ("damage carries" if chip else "one turn or nothing",
                     100 * hist[0] / tot, 100 * hist[1] / tot,
                     100 * hist[2] / tot, 100 * hist[3] / tot,
                     int(tot), waste))


def by_margin():
    """Is the best commitment INTERIOR? An optimum at a corner is a tuition
    fee and not a dilemma - see [[monotone-dial-is-a-bug-report]]."""
    print("FINALE_COMMIT_MARGIN swept, Standard. The printed value is 1.0.")
    print("An interior optimum means the Target is worth reading closely;")
    print("a best at either end means the policy should stop reading it.")
    print("%-10s %8s %8s" % ("margin", "chip ON", "chip OFF"))
    for m in (-2.0, -1.0, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0):
        out = []
        for chip in (True, False):
            arm(chip, FINALE_COMMIT_MARGIN=m)
            w, n, _s, _ws = run("Standard")
            out.append(100.0 * w / n)
        print("%-10.1f %7.1f%% %7.1f%%" % (m, out[0], out[1]))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "spread"
    {"spread": by_spread, "mix": by_mix, "margin": by_margin}[what]()
