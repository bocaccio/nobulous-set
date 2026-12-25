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

MIX = {"Easy": (8, 4, 2, 0), "Standard": (0, 6, 7, 1),
       "Hard": (1, 4, 6, 3), "Nobulous": (0, 3, 4, 7)}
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
    print(HEAD)
    line("queue (printed)", "Standard")
    for n in (2, 3, 4, 5, 6, 7, 8):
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


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "rung"
    {"rung": by_rung, "size": by_size, "track": by_track,
     "gaps": by_gaps, "empty": by_empty}[what]()
