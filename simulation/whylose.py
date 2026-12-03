# -*- coding: utf-8 -*-
"""WHAT ACTUALLY KILLS THE PROTOTYRANT, by rung and by face.

batrev.py and HANDOFF.md have both cited "whylose.py" since the hero was
designed - for the claim that the great third loses 0.0% of its games to
Health at Hard and Nobulous, which is why every one of the four Prototyrant
faces sits on a lever that BINDS rather than on toughness.  THE FILE DID NOT
EXIST.  The figure was measured in a scratch script that was never kept, so
two files in the tree pointed at a reproducer nobody could run; this is that
reproducer, written 2026-12-03.  Same lesson as batpeg.py a day earlier: a
number with no runnable source is a number on trust.

IT READS THE COLUMN THE DESIGN IS PEGGED ON - the GREAT third on the normal
wake, split by the Prototyrant's total graft Value at Wake-Up exactly as
batrev.thirds_of does - and it reads the SHIPPED battle, hero on, averaged
over the four faces the way bathero.py places the ladder.  The overall
column is printed beside it because it is a different quantity and the two
get confused.

A LOSS HAS EXACTLY THREE CAUSES and play() distinguishes them by order:

  health   battle_round returned "loss" - rats_beaten(), so shared_hp <= 0
  clock    the round limit was reached with a Splice still standing
  no-rat   choose_rat() returned None.  Unreachable while the hero fights,
           because it hands back rats[0] from the first battle round on;
           printed anyway, so that a dial that resurrects it is visible.

Health is tested first because play() tests it first, so a game that would
have run out of rounds anyway still reports the blow that landed.

  python whylose.py [games-per-cell-per-face]      default 2000
"""
import collections
import random
import sys

import bathero
import batrev

G = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
SEED = 20

# The shipped battle, named rather than assumed.  PROTO_HERO defaults True
# since 2026-12-03 and this asserts rather than sets it: unlike batpeg.py,
# which has to ASK for the pre-hero game because the peg is that game, this
# script's whole subject is the battle as it ships.  If the default ever
# moves back, this should stop rather than quietly measure the old one.
assert batrev.PROTO_HERO is True, "PROTO_HERO is off: this measures the "
assert batrev.SHARED_HP is True, "SHARED_HP is off: the causes below assume "


def cause(game, res):
    """Why this game ended, read off the state play() left behind."""
    if res != "loss":
        return res
    if game.shared_hp <= 0:
        return "health"
    if game.round_limit and game.rounds >= game.round_limit:
        return "clock"
    return "no-rat"


def great_normal(rows):
    """The top third by graft Value at Wake-Up, normal wake only.

    batrev.thirds_of returns RATES and this needs the games themselves, so
    the split is repeated here - same sort, same n // 3 cut, so a change
    there has to be mirrored here.  Asserted below against thirds_of on the
    same rows rather than trusted.
    """
    rows = sorted(rows, key=lambda t: t[0])
    cut = len(rows) // 3
    return rows[len(rows) - cut:]


def meter_exh(games):
    """What a card actually takes when it exhausts a die.

    THREE PRINTED CARDS SAY "drawn at random" and this is the line behind
    them: batrev.exh_pick returns av[-1], the last AVAILABLE die in
    all_dice() order, which sounds like it must be biased and is not. The
    test is the one the printed word makes: the mean EV of the die taken
    against the mean EV of the pool it was taken from, metered WHERE THE
    CARD FIRES rather than at the end of a game - read after play()
    returns, av[-1] is purple 95% of the time, which is an artefact of
    what is left when a game ends and fooled one pass of this work.
      Terrifying Roar printed "The player chooses which die" until
    2026-12-03, and that is the reading this does NOT support: a player
    would give up the die they can most afford, which is worth about +0.6
    to them on the pegged column.
    """
    taken, pool = collections.Counter(), collections.Counter()
    real = batrev.exh_pick

    def spy(av, n):
        out = real(av, n)
        for d in av:
            pool[d.color] += 1
        for d in out:
            taken[d.color] += 1
        return out

    batrev.exh_pick = spy
    try:
        rng = random.Random(SEED)
        for lvl in batrev.LEVELS:
            for _ in range(games):
                batrev.Game(lvl, rng).play()
    finally:
        batrev.exh_pick = real
    t = max(1, sum(taken.values()))
    q = max(1, sum(pool.values()))
    ev_t = sum(batrev.EV[c] * n for c, n in taken.items()) / t
    ev_q = sum(batrev.EV[c] * n for c, n in pool.items()) / q
    print("WHAT A CARD TAKES WHEN IT EXHAUSTS A DIE - %d draws over %d "
          "games a rung." % (t, games))
    print("  taken     %s"
          % "  ".join("%s %.1f%%" % (c, 100.0 * taken[c] / t)
                      for c in sorted(taken)))
    print("  available %s"
          % "  ".join("%s %.1f%%" % (c, 100.0 * pool[c] / q)
                      for c in sorted(pool)))
    print("  mean EV taken %.3f against the pool's own %.3f, gap %+.3f - "
          "%s" % (ev_t, ev_q, ev_t - ev_q,
                  "'drawn at random' is honest"
                  if abs(ev_t - ev_q) < 0.05
                  else "TOO WIDE: the cards print 'drawn at random'"))
    assert abs(ev_t - ev_q) < 0.05, (
        "exh_pick takes a die of mean EV %.3f from a pool of %.3f. Three "
        "Tyrant Attack cards print 'drawn at random' and that is now a "
        "lie - either the line changed or the cards have to." % (ev_t, ev_q))
    return ev_t, ev_q


def run(face, riders=True):
    out = {}
    was = (batrev.PROTO_FACE, batrev.ATTACK_DICE_RIDERS,
           batrev.PROTO_HERO_OPENING_RECOVERY)
    batrev.PROTO_FACE = face
    batrev.ATTACK_DICE_RIDERS = riders
    if not riders:
        # THE GAME THIS CHANGE WAS DIAGNOSED IN. R39 points two Attack
        # cards at the dice pool and pays for them out of the Wake-Up
        # recovery, so reading the old diagnosis means putting BOTH back -
        # the riders off and the recovery down to 3. Otherwise this arm is
        # a game nobody ever played.
        batrev.PROTO_HERO_OPENING_RECOVERY = 3
    try:
        for lvl in batrev.LEVELS:
            rng = random.Random(SEED)
            rows, allrows = [], []
            for _ in range(G):
                g = batrev.Game(lvl, rng)
                res = g.play()
                allrows.append((g.gate["graft_value"], res == "win"))
                if not g.early_wake:
                        rows.append((g.gate["graft_value"], res == "win",
                                 cause(g, res), g))
            top = great_normal(rows)
            # The cut this file makes is the cut batrev makes, or the column
            # is not the one anything else in the set is talking about.
            mine = 100.0 * sum(1 for r in top if r[1]) / max(1, len(top))
            theirs = batrev.thirds_of([(a, b) for a, b, _, _ in rows])[2]
            assert abs(mine - theirs) < 1e-9, (lvl, mine, theirs)
            n = collections.Counter(r[2] for r in top)
            # WHY A ROUND COULD NOT BREAK THE SPLICE, straight off batrev's
            # own counter: the lever that was short.  This is the question a
            # deck pointed at the clock has to answer - a rider that pushes
            # a lever nothing is short of buys the Tyrant nothing.
            w = collections.Counter()
            for r in top:
                w.update(r[3].forced_why)
                w["rounds"] += r[3].rounds
                w["unbreakable"] += r[3].unbreakable
            out[lvl] = (mine, 100.0 * sum(1 for r in allrows if r[1]) / G,
                        n, len(top), w)
    finally:
        (batrev.PROTO_FACE, batrev.ATTACK_DICE_RIDERS,
         batrev.PROTO_HERO_OPENING_RECOVERY) = was
    return out


def main():
    faces = (None,) + batrev.PROTO_FACES
    print("WHY THE GREAT THIRD LOSES - %d games a cell a face, seed %d, "
          "normal wake." % (G, SEED))
    print("Shares are of the LOSSES in that third, not of its games.")
    print("")
    tables = {}
    for face in faces:
        tables[face] = run(face)
    # BOTH DENOMINATORS, because they are four points apart in words and
    # thirty in value, and a reader who takes one for the other reads this
    # deck as half-pointed rather than not pointed at all. "of losses" is
    # the share of the games this third LOST; "of games" is the share of
    # all of its games, which is what a sentence like "the clock takes
    # 62% at Hard" is claiming.
    print("%-10s %7s %7s %7s   %-17s %-17s"
          % ("rung", "great", "overall", "losses",
             "health  of loss/game", "clock   of loss/game"))
    print("-" * 76)
    for lvl in batrev.LEVELS:
        # The mean over the four PRINTED faces, which is how bathero.py
        # places the ladder: every composition gets one, so no single face
        # and certainly not PROTO_FACE None is the shipped game.
        cells = [tables[f][lvl] for f in batrev.PROTO_FACES]
        grt = sum(c[0] for c in cells) / len(cells)
        ovr = sum(c[1] for c in cells) / len(cells)
        tot = sum(sum(c[2][k] for k in ("health", "clock", "no-rat"))
                  for c in cells)
        share = {}
        for k in ("health", "clock", "no-rat"):
            share[k] = 100.0 * sum(c[2][k] for c in cells) / max(1, tot)
        games = sum(c[3] for c in cells)
        print("%-10s %6.1f%% %6.1f%% %7d    %5.1f%% / %5.1f%%    %5.1f%% / "
              "%5.1f%%"
              % (lvl, grt, ovr, tot,
                 share["health"], 100.0 * sum(c[2]["health"] for c in cells)
                 / max(1, games),
                 share["clock"], 100.0 * sum(c[2]["clock"] for c in cells)
                 / max(1, games)))
        if share["no-rat"]:
            print("%-10s   no-rat losses: %.1f%% of losses - choose_rat "
                  "returned None, which the hero should make unreachable"
                  % ("", share["no-rat"]))
    print("")
    print("PER FACE, the same column - great third, normal wake:")
    print("%-10s %-22s %7s %8s %8s"
          % ("rung", "face", "great", "health", "clock"))
    print("(health and clock here are shares of that cell's LOSSES.)")
    print("-" * 62)
    for lvl in batrev.LEVELS:
        for f in batrev.PROTO_FACES:
            grt, _ovr, n, _k, _w = tables[f][lvl]
            tot = max(1, n["health"] + n["clock"] + n["no-rat"])
            print("%-10s %-22s %6.1f%% %7.1f%% %7.1f%%"
                  % (lvl, f, grt, 100.0 * n["health"] / tot,
                     100.0 * n["clock"] / tot))
    print("")
    # THE COLUMN THIS FILE READS IS THE COLUMN THE HERO WAS PLACED ON, or
    # the causes above are a split of somebody else's games. bathero.py's
    # PLACED_MEAN is the same quantity measured independently at 20,000
    # games a face, so the two have to agree inside sampling error; they
    # are not compared anywhere else, and the thirds cut is repeated by
    # hand in great_normal() above, which is exactly the kind of copy that
    # drifts. A gap here means one of the two stopped reading the mean over
    # the four faces, the normal wake, or the top third.
    mine = tuple(sum(tables[f][l][0] for f in batrev.PROTO_FACES) / 4.0
                 for l in batrev.LEVELS)
    gap = max(abs(a - b) for a, b in zip(mine, bathero.PLACED_MEAN))
    print("AGAINST bathero.PLACED_MEAN, which is this column at 20,000 "
          "games a face:")
    print("  here            %s"
          % " / ".join("%.1f" % v for v in mine))
    print("  bathero         %s"
          % " / ".join("%.1f" % v for v in bathero.PLACED_MEAN))
    print("  widest gap      %.1f point(s)%s"
          % (gap, "" if gap <= 2.0 else "   <-- TOO WIDE, see the note in "
             "whylose.py: the two are not reading the same column"))
    print("")
    print("AND WHAT THE ROUND WAS SHORT OF, when it could not break the "
          "Splice at all.")
    print("Per 100 battle rounds in that third, averaged over the four "
          "faces. `colour` means")
    print("the commit colour was the binding constraint, `cap` the dice "
          "cap, `pool` the dice")
    print("themselves - batrev's own forced_why, counted where it is "
          "raised.")
    print("")
    print("%-10s %8s %9s %8s %8s %8s"
          % ("rung", "rounds", "unbreakable", "colour", "cap", "pool"))
    print("-" * 62)
    for lvl in batrev.LEVELS:
        cells = [tables[f][lvl][4] for f in batrev.PROTO_FACES]
        rnds = sum(c["rounds"] for c in cells)
        def per(k):
            return 100.0 * sum(c[k] for c in cells) / max(1, rnds)
        print("%-10s %8d %8.1f%% %7.1f%% %7.1f%% %7.1f%%"
              % (lvl, rnds, per("unbreakable"), per("colour"), per("cap"),
                 per("pool")))
    print("")
    print("AND THE SAME TABLE BEFORE THE REPOINT OF 2026-12-03 - the deck's")
    print("dice riders off and the Wake-Up recovery back at 3, which is the")
    print("game this change was diagnosed in. batrev R39 and HANDOFF.md")
    print("both cite these figures; they are kept runnable here rather than")
    print("quoted from a scratch script, which is how the hero's own peg")
    print("lost its reproducer a day earlier.")
    print("")
    before = dict((f, run(f, riders=False)) for f in batrev.PROTO_FACES)
    print("%-10s %7s %7s %7s   %-17s %-17s"
          % ("rung", "great", "overall", "losses",
             "health  of loss/game", "clock   of loss/game"))
    print("-" * 76)
    for lvl in batrev.LEVELS:
        cells = [before[f][lvl] for f in batrev.PROTO_FACES]
        tot = sum(sum(c[2][k] for k in ("health", "clock", "no-rat"))
                  for c in cells)
        games = sum(c[3] for c in cells)
        print("%-10s %6.1f%% %6.1f%% %7d    %5.1f%% / %5.1f%%    %5.1f%% / "
              "%5.1f%%"
              % (lvl, sum(c[0] for c in cells) / 4.0,
                 sum(c[1] for c in cells) / 4.0, tot,
                 100.0 * sum(c[2]["health"] for c in cells) / max(1, tot),
                 100.0 * sum(c[2]["health"] for c in cells) / max(1, games),
                 100.0 * sum(c[2]["clock"] for c in cells) / max(1, tot),
                 100.0 * sum(c[2]["clock"] for c in cells) / max(1, games)))
    print("")
    print("%-10s %8s %9s %8s %8s %8s"
          % ("rung", "rounds", "unbreakable", "colour", "cap", "pool"))
    print("-" * 62)
    for lvl in batrev.LEVELS:
        cells = [before[f][lvl][4] for f in batrev.PROTO_FACES]
        rnds = sum(c["rounds"] for c in cells)
        print("%-10s %8d %8.1f%% %7.1f%% %7.1f%% %7.1f%%"
              % (lvl, rnds,
                 100.0 * sum(c["unbreakable"] for c in cells) / max(1, rnds),
                 100.0 * sum(c["colour"] for c in cells) / max(1, rnds),
                 100.0 * sum(c["cap"] for c in cells) / max(1, rnds),
                 100.0 * sum(c["pool"] for c in cells) / max(1, rnds)))
    print("")
    metered = meter_exh(max(400, G // 4))
    print("")
    print("PROTO_FACE None is printed nowhere above: it is the no-face "
          "control, not a game anyone plays.")


if __name__ == "__main__":
    main()
