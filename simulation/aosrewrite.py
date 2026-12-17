"""Jon's construction rewrite of 2026-12-17, priced piece by piece.

THE PROPOSAL, in his words: get rid of rounds; a Regulated Program that
fails one element flips and goes back in the deck rather than installing;
a Catastrophic Failure removes the card from the game and costs 1 Health;
an Overheated Program that fails is paid for in DICE - "burn the
allocation".

ONE SEED FOR EVERY ARM, so the arms are correlated and this RANKS them.
It does not place a rung: a placement needs the four rungs at the
published game counts and its own seed. See the note in README.md on
shared-seed sweeps.

    python aosrewrite.py [games-per-technician]
"""
import sys
import random

sys.path.insert(0, __file__.rsplit("aosrewrite.py", 1)[0] or ".")
import aos

GAMES = int(sys.argv[1]) if len(sys.argv) > 1 else 400
BASE = dict(aos.LEVELS)
# NO PEG TUPLE HERE. peg.py owns every published ladder and
# check_app_sync.py fails any simulation module that types one on a line;
# the Standard figure is quoted in the header text below and nowhere else.

# Every dial this file touches, at its shipped value, so an arm states only
# what it changes and nothing leaks from the arm before it.
SHIPPED = dict(DECK_CLOCK=False, INSTALL_BARS=None, CF_SETS_ASIDE=False,
               OVERHEAT_BURN="off", INSTALL_REQUIRES="nocat",
               RECOVERY_DELTA=0)

# The install ladder Jon asked for, with the Overheated face asking for
# LESS than the Regulated one - see INSTALL_BARS in aos.py for why the
# asymmetry is the whole design.
LADDER = dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "nocat"),
              CF_SETS_ASIDE=False)
# Deck sizes, as mixes in Standard's own character: mostly Specialized and
# Unstable, no Volatile. Eight is the most any one class can supply.
MIX = {10: (1, 4, 5, 0), 12: (1, 5, 6, 0), 14: (2, 6, 6, 0),
       16: (2, 7, 7, 0), 18: (2, 8, 8, 0), 20: (4, 8, 8, 0)}


def setcfg(**kw):
    cfg = dict(SHIPPED)
    cfg.update(kw)
    for k, v in cfg.items():
        setattr(aos, k, v)


def cell(mix, rung="Standard", **kw):
    """One cell: win rate and the three numbers that say where it went."""
    aos.LEVELS[rung] = mix
    setcfg(**kw)
    rng = random.Random(20)
    n = GAMES * len(aos.TECHS)
    wins = hp0 = nofin = 0
    inst = ran = 0.0
    for t in aos.TECHS:
        for _ in range(GAMES):
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=t)
            wins += bool(g.play())
            ran += g.ran
            inst += sum(1 for ix in g.offer for c in (g.slots[ix] or [])
                        if c is not None)
            if g.hp <= 0:
                hp0 += 1
            elif len(g.built()) < aos.BUILD_TARGET:
                nofin += 1
    aos.LEVELS.update(BASE)
    return (100.0 * wins / n, inst / n, ran / n,
            100.0 * hp0 / n, 100.0 * nofin / n)


HEAD = ("%-38s %5s %7s %8s %6s %7s %8s"
        % ("", "deck", "win", "installs", "ran", "HP0", "no-trio"))


def table(title, rows):
    print(title)
    print(HEAD)
    for name, size, kw in rows:
        w, i, r, h, nf = cell(MIX[size], **kw)
        print("%-38s %5d %6.1f%% %8.2f %6.2f %6.1f%% %7.1f%%"
              % (name, size, w, i, r, h, nf))
        sys.stdout.flush()
    print()


def main():
    print("JON'S CONSTRUCTION REWRITE - Standard only, %d games per"
          " Technician" % GAMES)
    print("(%d a cell), mean of the six, seed 20 for every arm. The peg is"
          " 46.6%%." % (GAMES * 6))
    print("6 Build slots have to be filled. 'ran' is Programs put in front"
          " of the player.\n")

    table("THE PIECES, one at a time, on the shipped 10-card deck", [
        ("SHIPPED - three rounds, nocat install", 10, {}),
        ("the deck clock ALONE", 10, dict(DECK_CLOCK=True)),
        ("as written: clean/clean, CF removes", 10,
         dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "clean"),
              CF_SETS_ASIDE=True)),
        ("...softened to clean/nocat", 10,
         dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "nocat"),
              CF_SETS_ASIDE=True)),
        ("...and CF flipping as printed", 10, LADDER),
    ])

    table("HOW BIG THE DECK HAS TO BE to buy the ladder back", [
        ("the ladder, deck %d" % s, s, LADDER) for s in sorted(MIX)
    ])

    table("THE BURN, on the base that is not already dead (deck 14)", [
        ("no burn", 14, LADDER),
        ("burn HALF the allocation", 14, dict(LADDER, OVERHEAT_BURN="half")),
        ("burn ALL of it - Jon's call", 14, dict(LADDER, OVERHEAT_BURN="all")),
    ])

    table("AND WHETHER REC PAYS FOR IT", [
        ("half + REC 4", 14, dict(LADDER, OVERHEAT_BURN="half",
                                  RECOVERY_DELTA=1)),
        ("all  + REC 4", 14, dict(LADDER, OVERHEAT_BURN="all",
                                  RECOVERY_DELTA=1)),
        ("half + REC 4, deck 16", 16, dict(LADDER, OVERHEAT_BURN="half",
                                           RECOVERY_DELTA=1)),
        ("all  + REC 4, deck 16", 16, dict(LADDER, OVERHEAT_BURN="all",
                                           RECOVERY_DELTA=1)),
        ("half + REC 5, deck 14", 14, dict(LADDER, OVERHEAT_BURN="half",
                                           RECOVERY_DELTA=2)),
        ("all  + REC 5, deck 14", 14, dict(LADDER, OVERHEAT_BURN="all",
                                           RECOVERY_DELTA=2)),
    ])


if __name__ == "__main__":
    main()
