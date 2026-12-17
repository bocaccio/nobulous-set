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

# EVERY DIAL THIS FILE TOUCHES, so an arm states only what it changes and
# nothing leaks from the arm before it.
#
# THAT SENTENCE WAS A PROMISE AND NOT A TEST, and it was false for one run:
# the first version of this list left the three FINALE_ESCALATION dials out,
# so the arm after "spread, the whole count, per 2" ran at PER = 2 as well
# and three modes printed byte-identical rows. The tell was the output -
# "own" and "own_spread" cannot agree to a tenth of a point on a three-
# element stage - and the fix is the assert in setcfg(), which makes a dial
# that is not listed here fail loudly instead of leaking quietly.
#
# AND THE VALUES ARE READ OFF THE MODULE rather than restated, so a shipped
# default that moves cannot leave a stale copy here saying otherwise.
TOUCHED = ("DECK_CLOCK", "INSTALL_BARS", "CF_SETS_ASIDE", "OVERHEAT_BURN",
           "INSTALL_REQUIRES", "RECOVERY_DELTA", "FINALE_ESCALATION",
           "FINALE_ESCALATION_PER", "FINALE_ESCALATION_CAP",
           "OVERHEAT_RETRY", "OVERHEAT_RETRY_LIMIT", "CF_COSTS_HP")
SHIPPED = dict((k, getattr(aos, k)) for k in TOUCHED)

# The install ladder Jon asked for, with the Overheated face asking for
# LESS than the Regulated one - see INSTALL_BARS in aos.py for why the
# asymmetry is the whole design.
LADDER = dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "nocat"),
              CF_SETS_ASIDE=False)
# Deck sizes, as mixes in Standard's own character: mostly Specialized and
# Unstable, no Volatile. Eight is the most any one class can supply.
MIX = {10: (1, 4, 5, 0), 12: (1, 5, 6, 0), 14: (2, 6, 6, 0),
       16: (2, 7, 7, 0), 18: (2, 8, 8, 0), 20: (4, 8, 8, 0)}
# Jon's Overheat-card ruleset, 2026-12-17: clean to install on EITHER face,
# a Catastrophic Failure retires the card, and a single failed element on
# the Overheated face puts an OVERHEAT CARD in the finale deck and sends the
# Program back to be faced again. See OVERHEAT_RETRY in aos.py.
RETRY = dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "clean"),
             CF_SETS_ASIDE=True, OVERHEAT_RETRY=True)


def setcfg(**kw):
    # See TOUCHED: a dial an arm sets but SHIPPED does not reset is a dial
    # that leaks into every arm after it.
    unlisted = sorted(k for k in kw if k not in SHIPPED)
    assert not unlisted, ("not in TOUCHED, so it would leak into the next"
                          " arm: %s" % ", ".join(unlisted))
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
    # OH/3 and the finale's own win rate: the deferred consequence is keyed
    # to the Overheated parts that REACH the finale, and how many do is
    # itself an outcome of the install bar - see the note in aosrewrite.txt.
    over = fin_n = fin_w = 0.0
    for t in aos.TECHS:
        for _ in range(GAMES):
            g = aos.Game("Specialized", rng, "none", composition=mix, tech=t)
            w = bool(g.play())
            wins += w
            ran += g.ran
            inst += sum(1 for ix in g.offer for c in (g.slots[ix] or [])
                        if c is not None)
            built = g.built()
            if g.hp <= 0:
                hp0 += 1
            elif len(built) < aos.BUILD_TARGET:
                nofin += 1
            if g.hp > 0 and len(built) >= aos.BUILD_TARGET:
                fin_n += 1
                fin_w += w
                over += sum(1 for ix in built[:aos.BUILD_TARGET]
                            for v in g.slots_over.get(ix, ()) if v)
    aos.LEVELS.update(BASE)
    return (100.0 * wins / n, inst / n, ran / n,
            100.0 * hp0 / n, 100.0 * nofin / n,
            over / max(1.0, fin_n), 100.0 * fin_w / max(1.0, fin_n))


HEAD = ("%-38s %5s %7s %8s %6s %7s %8s %6s %7s"
        % ("", "deck", "win", "installs", "ran", "HP0", "no-trio",
           "OH/3", "finale"))


def table(title, rows):
    print(title)
    print(HEAD)
    for name, size, kw in rows:
        w, i, r, h, nf, ov, fw = cell(MIX[size], **kw)
        print("%-38s %5d %6.1f%% %8.2f %6.2f %6.1f%% %7.1f%% %6.2f %6.1f%%"
              % (name, size, w, i, r, h, nf, ov, fw))
        sys.stdout.flush()
    print()


def main():
    print("JON'S CONSTRUCTION REWRITE - Standard only, %d games per"
          " Technician" % GAMES)
    print("(%d a cell), mean of the six, seed 20 for every arm. The peg is"
          " 46.6%%." % (GAMES * 6))
    print("6 Build slots have to be filled. 'ran' is Programs put in front"
          " of the player.")
    print("OH/3 is Overheated parts among the six installed in the three"
          " BUILT Assemblies;")
    print("'finale' is the share of games reaching the finale that win"
          " it.\n")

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

    table("THE CONSEQUENCE DEFERRED INTO THE FINALE instead, on the"
          " shipped install bar", [
        ("shipped bars + deck clock, no consequence", 10,
         dict(DECK_CLOCK=True)),
        ("own, +1 per TWO Overheated parts", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="own",
              FINALE_ESCALATION_PER=2)),
        ("own, +1 per Overheated part", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="own")),
        ("own_spread, +1 each", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="own_spread")),
        ("spread, the whole count, per 2", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="spread",
              FINALE_ESCALATION_PER=2)),
        ("spread, the whole count", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="spread")),
        ("first, the whole count, per 2", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="first",
              FINALE_ESCALATION_PER=2)),
        ("first, the whole count", 10,
         dict(DECK_CLOCK=True, FINALE_ESCALATION="first")),
    ])

    table("AND THE SAME DIAL UNDER THE INSTALL LADDER, which starves it",
          [
        ("the ladder, deck 14, no consequence", 14, LADDER),
        ("own, +1 per Overheated part", 14,
         dict(LADDER, FINALE_ESCALATION="own")),
        ("spread, the whole count", 14,
         dict(LADDER, FINALE_ESCALATION="spread")),
    ])

    table("THE OVERHEAT-CARD RULESET - a failed Overheated run adds a card"
          " to the finale deck", [
        ("deck 10", 10, RETRY),
        ("deck 12", 12, RETRY),
        ("deck 14", 14, RETRY),
        ("deck 16", 16, RETRY),
        ("deck 14, the CF costs the card only", 14,
         dict(RETRY, CF_COSTS_HP=False)),
        ("deck 16, the CF costs the card only", 16,
         dict(RETRY, CF_COSTS_HP=False)),
        ("deck 12, at most 1 retry a card", 12,
         dict(RETRY, OVERHEAT_RETRY_LIMIT=1)),
        ("deck 14, at most 2 retries a card", 14,
         dict(RETRY, OVERHEAT_RETRY_LIMIT=2)),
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
