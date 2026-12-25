"""THE THREAT ROW - does Jon's 2026-12-24 proposal make a finale?

The shipped draft's threats are a QUEUE: one arrives a turn, carries a
two-state fuse, and is cleared or goes off. Measured that day it does not
escalate at all - four identical cards, flat rate, flat fuse, flat bite -
and 53% of turns have no threat standing, so on half the turns "hold the
line" has nothing to hold against.

The row is the other shape. Every threat is on the table at setup; the
line resolves them left to right; a card flips at the end of each turn;
when the row is all flipped the payload advances and the row grows.

WHAT THIS HARNESS IS FOR, and it is not placing a rung. A standalone
sketch already said the row size is a clean dial - 62/53/42/33% cleared at
3/4/5/6 cards - but it sampled the line output the QUEUE produces, with a
player who had no reason to feed a line that was half the time idle. The
question here is the one that sketch could not ask: what does the whole
game do when the player can REALLOCATE against a row that is always worth
shooting at.

    python aosrow.py            the row against the queue, by rung
    python aosrow.py size       row size, at the printed track
    python aosrow.py track      track length, at the printed row
    python aosrow.py gaps       the proposal as written vs the repair
    python aosrow.py empty      what an emptied row should mean
    python aosrow.py live       track x cards-a-cycle: level AND liveness
    python aosrow.py cost       clear cost x track - the same axis, twice
    python aosrow.py peg        THE CANDIDATES, four rungs, against the peg

READ `live` AND `peg` TOGETHER AND NOTHING ELSE AS A VERDICT. A difficulty
dial here saturates by switching the mechanic OFF - a track long enough to
reach the peg is a track on which the payload kills nobody - so an arm's
level means nothing without its payload share beside it. And one rung is
not the ladder: `row 4, t4, clear 2` is -2.2 at Standard and passes the bar
at 1.75 across four rungs.

EVERY ARM SHARES ITS SEEDS with every other, so differences are paired and
the ranking is worth more than any single figure. Nothing here places a
cell: see aosmix.py's own note, and take candidates from a sweep, never
numbers.
"""
import collections
import random
import statistics
import sys

import aos
import aosdeck
import peg

# THE REWORK'S OWN MIXES, imported and not copied. These are not
# aos.LEVELS: the shipped game builds a different number of Programs, so a
# row of this file's figures is about the reworked game only.
MIX = aosdeck.MIX
# THE PEG, DERIVED AND NEVER TYPED. peg.house_tuple() is the target; its
# own comment says there is nothing there for a hand to copy out of step,
# and check_app_sync.py enforces that by refusing any simulation/*.py but
# peg.py carrying all four figures on one line - which is how the first
# version of this file was caught. Note what peg.py says about the row it
# publishes: BAT's own |off| is zero by construction, the shipped NAP and
# AoS ladders are 4.25 and 3.75 out, and whether to re-peg is Jon's open
# call. An arm that lands in band here is in band against a target the
# SHIPPED game misses.
PEG = peg.house_tuple()
BAR = 2.1          # the bar all three shipped families were placed against
GAMES = 1500
SEED = 60000


# THE DIALS THIS FILE OWNS, and why they are listed here. aosdeck.configure()
# sets the reworked finale's dials and KNOWS NOTHING ABOUT THE ROW - it was
# written before the row existed - so an arm that does not name a row dial
# INHERITS THE PREVIOUS ARM'S. The first version of this file had exactly
# that bug: every rung's "queue (printed)" baseline read the row of 6 from
# the arm before it, to the decimal, and the tell was a queue line and a row
# line agreeing on five figures at once. Two identical cells are always the
# same tell, and it is never "the dial did nothing".
ROW_DEFAULTS = dict(FINALE_THREAT_MODE="queue", FINALE_ROW_N=4,
                    FINALE_ROW_ADD=1, FINALE_ROW_GAPS=False,
                    FINALE_ROW_EMPTY="done")


def arm(**kw):
    """Configure the reworked finale, then apply this arm's dials."""
    aosdeck.configure()
    aos.FINALE_MISSION_DECK = aos.MISSION_DECK_V5
    for k, v in ROW_DEFAULTS.items():
        setattr(aos, k, v)
    for k, v in kw.items():
        assert hasattr(aos, k), k
        setattr(aos, k, v)


def run(rung, games=GAMES, seed=SEED):
    comp = MIX[rung]
    stats = []
    res = collections.Counter()
    wins = 0
    orig = aos.Game._finale_threatened

    def hook(self, adv, _o=orig):
        r = _o(self, adv)
        stats.append(dict(self._fin_stat))
        res["payload" if self._fin_stat["lost_track"]
            else ("win" if r else "missions")] += 1
        return r

    aos.Game._finale_threatened = hook
    try:
        for i in range(games):
            wins += bool(aos.Game(rung, random.Random(seed + i), "none",
                                  composition=comp,
                                  tech="architect").play())
    finally:
        aos.Game._finale_threatened = orig
    return wins, games, stats, res


def line(label, rung, **kw):
    arm(**kw)
    w, n, s, res = run(rung)
    if not s:
        return
    k = lambda f: statistics.mean(x[f] for x in s)
    m = len(s)
    print("%-26s %5.1f%%  %6.2f %6.2f %6.2f  %5.1f%% %5.1f%%  %5.1f%%"
          % (label, 100.0 * w / n, k("ticks"), k("cleared"), k("track"),
             100.0 * sum(x["row_end"] for x in s) / m,
             100.0 * res["payload"] / m, 100.0 * res["missions"] / m))


HEAD = ("%-26s %6s  %6s %6s %6s  %6s %6s  %6s"
        % ("arm", "game", "ticks", "clrd", "track", "row 0", "payld", "miss"))


def by_rung():
    print("THE ROW AGAINST THE QUEUE, by rung. 'row 0' is how often the")
    print("line emptied the row; 'payld' and 'miss' are the two deaths.")
    for rung in MIX:
        print("\n%s" % rung)
        print(HEAD)
        line("  queue (printed)", rung)
        for n in (3, 4, 5, 6):
            line("  row of %d" % n, rung,
                 FINALE_THREAT_MODE="row", FINALE_ROW_N=n)


def by_size():
    print("ROW SIZE at the printed four-step track, Standard.")
    print("A ROW OF 0 IS THE CEILING - the reworked finale with no threat")
    print("half at all - and it is what makes the track sweep legible: a")
    print("long track does not reach it, so the row is still costing")
    print("missions there even when the payload has stopped killing anyone.")
    print(HEAD)
    line("queue (printed)", "Standard")
    for n in (0, 2, 3, 4, 5, 6, 7, 8):
        line("row of %d" % n, "Standard",
             FINALE_THREAT_MODE="row", FINALE_ROW_N=n)


def by_track():
    print("TRACK LENGTH at a row of 4, Standard. The standalone sketch said")
    print("a four-step track cannot run out in a seven-turn finale.")
    print(HEAD)
    for t in (2, 3, 4, 5):
        line("track %d" % t, "Standard",
             FINALE_THREAT_MODE="row", FINALE_ROW_N=4, FINALE_TRACK=t)


def by_gaps():
    print("THE PROPOSAL AS WRITTEN vs the repair. False: the tick fires when")
    print("every REMAINING card is flipped, so a cleared card is also a turn")
    print("of clock. True: a marker walks the original row over the gaps.")
    print(HEAD)
    for n in (3, 4, 5, 6):
        for g in (False, True):
            line("row %d, gaps %s" % (n, g), "Standard",
                 FINALE_THREAT_MODE="row", FINALE_ROW_N=n,
                 FINALE_ROW_GAPS=g)


def by_empty():
    print("WHAT AN EMPTIED ROW MEANS. 'done' ends the threat half; 'refill'")
    print("lays a fresh row and makes the threats a tax with no end.")
    print(HEAD)
    for n in (3, 4, 5):
        for e in ("done", "refill"):
            line("row %d, %s" % (n, e), "Standard",
                 FINALE_THREAT_MODE="row", FINALE_ROW_N=n,
                 FINALE_ROW_EMPTY=e)


def ladder(label, **kw):
    """One arm's four rungs, and its |off| against the peg."""
    got = []
    extra = []
    for i, rung in enumerate(("Easy", "Standard", "Hard", "Nobulous")):
        arm(**kw)
        w, n, s, res = run(rung)
        got.append(100.0 * w / n)
        extra.append((statistics.mean(x["ticks"] for x in s) if s else 0.0,
                      100.0 * res["payload"] / max(1, len(s))))
    off = list(peg.off(got))      # peg.py owns the comparison too
    mean = sum(abs(o) for o in off) / 4.0
    print("%-20s %s  | %s | %5.2f %s  tick %.2f  payld %4.1f%%"
          % (label,
             " ".join("%5.1f" % g for g in got),
             " ".join("%+5.1f" % o for o in off),
             mean, "PASS" if mean <= BAR else "fail",
             sum(e[0] for e in extra) / 4.0,
             sum(e[1] for e in extra) / 4.0))
    return mean


def by_live():
    """Standard only: where is the level, and is the payload still alive?

    THE TENSION THIS IS FOR. The track length that lifts the row to the peg
    may be the length at which the payload stops killing anyone - and a
    second loss condition that never fires is the FINALE_ROW_GAPS result
    over again. So read the win rate and the payload share together, and
    treat an arm with the right level and a dead payload as a FAILURE.
    """
    print("TRACK against ROW_ADD, Standard only. ADD is how many cards a")
    print("completed cycle adds; 0 means the row never grows, which keeps")
    print("the ticks coming without making each cycle longer.")
    print("Peg at Standard is %.1f." % PEG[1])
    print(HEAD)
    for t in (4, 5, 6, 7):
        for add in (0, 1, 2):
            line("track %d, add %d" % (t, add), "Standard",
                 FINALE_THREAT_MODE="row", FINALE_ROW_N=4,
                 FINALE_TRACK=t, FINALE_ROW_ADD=add)


def by_cost():
    """Standard only: the clear cost, which is a rule and not a component."""
    print("CLEAR COST against TRACK, Standard only. 3 is printed.")
    print("Peg at Standard is %.1f." % PEG[1])
    print(HEAD)
    for c in (2, 3, 4):
        for t in (4, 5, 6):
            line("clear %d, track %d" % (c, t), "Standard",
                 FINALE_THREAT_MODE="row", FINALE_ROW_N=4,
                 FINALE_TRACK=t, FINALE_THREAT_CLEAR=c)


def by_peg():
    """The candidates, across all four rungs, against the peg.

    CANDIDATES ONLY. by_live and by_cost rank cheaply at one rung; this
    verifies the few that survived. Never read a cell out of those sweeps
    as a placement - see aosmix.py's note.
    """
    print("CANDIDATES against the peg %s, bar %.1f mean |off|."
          % (" / ".join("%.1f" % p for p in PEG), BAR))
    print("%-20s %s  | %s | %5s %s"
          % ("arm", "  Easy  Std Hard  Nob", " Easy  Std Hard  Nob",
             "|off|", ""))
    ladder("queue (printed)")
    # Track 4 is the only length where the payload still kills anyone, and
    # clear 2 is the only cost there that comes near the peg - it also
    # reproduces the QUEUE'S OWN payload share, 4.3%, which is the right
    # yardstick for "the second loss condition is as alive as it was".
    for t in (4, 6):
        ladder("row 4, track %d" % t,
               FINALE_THREAT_MODE="row", FINALE_ROW_N=4, FINALE_TRACK=t)
    ladder("row 4, t4, clear 2",
           FINALE_THREAT_MODE="row", FINALE_ROW_N=4, FINALE_TRACK=4,
           FINALE_THREAT_CLEAR=2)
    ladder("row 4, t5, clear 2",
           FINALE_THREAT_MODE="row", FINALE_ROW_N=4, FINALE_TRACK=5,
           FINALE_THREAT_CLEAR=2)
    ladder("row 4, t4, gaps",
           FINALE_THREAT_MODE="row", FINALE_ROW_N=4, FINALE_TRACK=4,
           FINALE_ROW_GAPS=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "rung"
    {"rung": by_rung, "size": by_size, "track": by_track,
     "gaps": by_gaps, "empty": by_empty, "live": by_live,
     "cost": by_cost, "peg": by_peg}[what]()
