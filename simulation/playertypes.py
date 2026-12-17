"""WHO is at the table, on two axes, one class per rung.

    python playertypes.py            # the AoS diagonal, 400 games a cell
    python playertypes.py 1200
    python playertypes.py 400 all    # every game, every rung (slow)

JON, 2026-12-17: "a combination of propensity for risk taking and
strategic optimization. Players who will gravitate toward easy mode should
be more risk averse and play with only moderate optimization strategies.
Players who want to play at the Nobulous level should have minimal risk
aversion and be able to play optimally in the majority of cases. This
essentially becomes a mixture model... the validation is then along the
diagonal rather than in columns."

### Why this is not players.py

`players.py` holds FIVE ARCHETYPES on ONE axis - how much a player over- or
under-commits dice - measured at Standard and Nobulous. It is the record of
the 2026-10-27 retune and it stays. This file asks a different question:
each rung is built for a KIND of player, so the figure that matters for a
rung is the one ITS player gets. Read down a column with one policy and
Easy reports what an expert does on Easy, which is not what Easy is for.

### The two axes

  risk  0.0 maximally averse ... 1.0 maximally bold. It moves the
        commitment margin AWAY from the shipped optimum in the direction
        that buys safety at a cost.
  opt   the probability of making the right call on any given decision.
        This is the MIXTURE: with probability `opt` the player commits the
        shipped optimum, and otherwise their disposition shows.

So a high-`opt` player is near-strategic whatever their risk axis says,
because their disposition only surfaces when they fail to optimize. That is
the intended reading of "plays optimally in the majority of cases", and it
is why the top class is close to - but not the same as - the policy every
other tool in this package runs.

### THE RISK AXIS POINTS OPPOSITE WAYS BETWEEN GAMES

In NAP, NRJ and BAT, buying safety means committing MORE dice than the
Target needs, so aversion is a POSITIVE margin. In AoS it cannot be:
Target + 1 is a RULES cap, so there is nothing heavier to commit and
aversion is simply "always fill to the cap", which is the default. An
AoS player's risk shows on the OTHER side - filling BELOW the cap to keep
dice - so its margin goes negative as the player gets bolder. This is the
same asymmetry that leaves three of players.py's five profiles with no AoS
entry at all, and it is a fact about the games, not about the model.

AoS also carries the one policy lever that the cap does not pin:
`PUNT_MODE`, declining a Program that fits no open slot. Recognising that
is a judgement, so `PUNT_CHANCE` is driven by `opt` rather than by risk.

### BAT'S COLUMN HERE MEASURED THE WRONG GAME, 2026-12-17

The first version of this file ran `bat.py` and read a WIN RATE. Both are
wrong and its BAT figures - 90.3 / 88.5 / 83.2 / 72.6 on the diagonal - are
VOID. `rules/bat.html` adopted the scavenged-Tyrant design on 2026-11-20
and `batrev.py` is BAT's model of record; `bat.py` models the battle that
design replaced, which is why RESULTS.txt's BAT grid says so at the top of
itself. AND BAT IS NOT PEGGED TO A WIN RATE AT ALL: the ladder is thirds by
the Prototyrant's graft Value at Wake-Up, and Standard's GREAT THIRD, 46.5%,
is the figure the design answers to. A win rate off the retired model is not
comparable to anything published.

The monotonicity that measurement did establish is a property of the
MIXTURE and still holds - rows ordered careful -> sharp on all four rungs at
12,000 games a cell, +/-0.37 - so the instrument does separate players where
a commitment margin is uncapped. It just says nothing about the BAT that
ships. `players.py` has the same stale import, and its BAT column is
equally the retired battle.

### AND ON THE MODEL OF RECORD, BAT DOES NOT VALIDATE THIS INSTRUMENT

Re-pointed at batrev and the great third, 6,000 games a cell (so 2,000 in
the third, +/-0.86 to +/-1.12 points), each class against ITS rung's
optimum:

    player      Easy   Standard   Hard   Nobulous
    careful    70.9%     49.2%   31.6%     18.2%
    steady     69.2%     49.0%   36.2%     18.1%
    bold       68.5%     46.9%   38.0%     18.6%
    sharp      71.4%     48.0%   34.6%     18.2%

NOT MONOTONIC. `careful` tops Standard, `bold` tops Hard, and Nobulous is
FLAT inside one standard error. The diagonal is 70.9 / 49.0 / 38.0 / 18.2,
and Standard sits against the pegged 46.5%, so the harness is sound even
though the ordering is not.

THE GREAT THIRD IS POLICY-INSENSITIVE NEAR THE OPTIMUM, and that is the
reason. It conditions on the best third of setups by graft Value at
Wake-Up - the games already going well - so how precisely they are played
matters less than it does over all games. The sweep shows the curve going
flat above +1.0 at Nobulous (18.3 / 19.7 / 19.4 at +1.0 / +1.5 / +2.5),
which is why no class separates there. Sensitivity is not uniform: Hard
spreads 6.4 points and is the one rung where play quality clearly shows.

SO THE EARLIER MONOTONIC RESULT WAS DOUBLY AN ARTIFACT - the retired model
AND a single global optimum, which together made every deviation cost
uniformly. Separation in the real BAT would have to be measured on
something other than the pegged figure, and whether that is worth having is
open.

### The four classes, and the rung each is for

  careful   Easy      averse, moderately optimized
  steady    Standard  somewhat averse, decently optimized
  bold      Hard      little aversion, strongly optimized
  sharp     Nobulous  minimal aversion, near-optimal

VALIDATE ON THE DIAGONAL: careful at Easy, steady at Standard, bold at
Hard, sharp at Nobulous. A column is a player on the wrong rung.
"""
import sys
import time

import aos
import batrev
import nap
import nrj
import table

GAMES = int(sys.argv[1]) if len(sys.argv) > 1 else 400
ALL_GAMES = len(sys.argv) > 2 and sys.argv[2] == "all"
RUNGS = ("Easy", "Standard", "Hard", "Nobulous")

# The shipped optimum each game's margin is defined against.
OPTIMUM = {"nap": -1, "nrj": 2, "bat": 0.0, "aos": 0}

# AND BAT'S OPTIMUM DRIFTS BY RUNG, measured 2026-12-17 on the model of
# record against the GREAT THIRD: 0.0 / 0.0 / +0.5 / +1.5. At Nobulous the
# shipped global 0.0 reads 13.7% where +1.5 reads 19.7% - six points, about
# four standard errors. Standard's 47.9% at 0.0 sits against the pegged
# 46.5%, which is what validates this harness where the retired model's win
# rates never could.
#
# SO "OPTIMAL" IS NOT ONE NUMBER IN BAT, and a player who commits heavily is
# NEARER right on the hard rungs, not further. The mixture below therefore
# measures each class against ITS RUNG'S optimum; using one global value
# would have scored the careful player as wrong at Nobulous when they were
# closer to correct than the shipped policy.
BAT_OPTIMUM = {"Easy": 0.0, "Standard": 0.0, "Hard": 0.5, "Nobulous": 1.5}

# How far the margin moves at risk 0.0, by game. Positive buys safety by
# over-committing; AoS is NEGATIVE because its cap means safety is the
# default and boldness is what costs dice. See the module docstring.
AVERSE = {"nap": 4, "nrj": 3, "bat": 1.0, "aos": 0}
# AoS IS ZERO IN BOTH DIRECTIONS: it has no risk axis. Target + 1 is a
# rules cap so nothing heavier can be committed, and filling BELOW the cap
# is not boldness but an error - FILL_MARGIN -1 measured -30 points on
# 2026-12-17, because at exactly Target every die has to succeed and the
# +1 is load-bearing rather than slack. A "bold" AoS player built from a
# negative margin is strictly dominated, which would invert the ladder: the
# Nobulous player is meant to be the BEST player, not the one who deviates
# most. AoS risk is expressed through PUNT_MODE instead - declining a
# Program you have judged not worth funding, which is what separates a
# deliberate risk from a mistake.
BOLD = {"nap": 0, "nrj": -1, "bat": -0.5, "aos": 0}

# `opt` SPANS WIDELY ON PURPOSE. The first version ran 0.55 to 0.95 and
# every row landed inside noise, because a deviation taken only 45% of the
# time collapses toward the optimum: players.py's cautious player commits
# BAT at 1.6 ALWAYS, where careful at opt 0.55 commits 1.53 not even half
# the time. The classes have to be separable before a diagonal means
# anything, so the bottom class optimizes barely a third of the time.
CLASSES = [
    # name,      rung,        risk, opt
    ("careful",  "Easy",      0.15, 0.35),
    ("steady",   "Standard",  0.40, 0.60),
    ("bold",     "Hard",      0.70, 0.80),
    ("sharp",    "Nobulous",  0.90, 0.95),
]


def mixed(game_key, risk, opt):
    """The mixture: the optimum with probability `opt`, else disposition.

    Returned as a callable because `policy_value` hands a dial the Game, so
    the draw happens per decision rather than per game - which is the point
    of a mixture over a single shifted margin.
    """
    span = AVERSE[game_key] * (1.0 - risk) + BOLD[game_key] * risk
    if game_key == "bat":
        # Per-rung optimum; see BAT_OPTIMUM.
        def margin(g):
            best = BAT_OPTIMUM.get(getattr(g, "diff", "Standard"), 0.0)
            return best if g.rng.random() < opt else best + span
    else:
        best = OPTIMUM[game_key]
        def margin(g):
            return best if g.rng.random() < opt else int(round(best + span))
    return margin


def profile(risk, opt):
    """The per-game dials for one class."""
    return {
        "nap": {"COMMIT_MARGIN": mixed("nap", risk, opt)},
        "nrj": {"COMMIT_MARGIN": mixed("nrj", risk, opt)},
        "bat": {"COMMIT_MARGIN": mixed("bat", risk, opt)},
        # AoS: the margin goes NEGATIVE as the player gets bolder, and the
        # punt is gated by optimization rather than by risk.
        "aos": {"FILL_MARGIN": mixed("aos", risk, opt),
                "PUNT_MODE": "flip", "PUNT_CHANCE": opt},
    }


MODULES = {"nap": nap, "aos": aos, "bat": batrev, "nrj": nrj}


def apply(prof):
    saved = {}
    for key, mod in MODULES.items():
        for attr, value in prof.get(key, {}).items():
            saved[(key, attr)] = getattr(mod, attr)
            setattr(mod, attr, value)
    return saved


def restore(saved):
    for (key, attr), value in saved.items():
        setattr(MODULES[key], attr, value)


def aos_at(rung, games):
    per = max(100, games // len(aos.TECHS))
    return 100.0 * sum(aos.run(rung, per, tier="none", tech=k)
                       for k in aos.TECHS) / len(aos.TECHS)


def bat_at(rung, games):
    """BAT's GREAT THIRD - the figure the design is pegged to, 46.5% at
    Standard - not a win rate, and off batrev, the model of record."""
    import random
    rng = random.Random(20)
    out = []
    for _ in range(games):
        g = batrev.Game(rung, rng)
        r = g.play()
        out.append((g.gate["graft_value"], r == "win"))
    return batrev.thirds_of(out)[2]


def nap_at(rung, games):
    nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = table.NAP_LEVELS[rung]
    try:
        each = max(100, games // len(table.NAP_APPS))
        return 100.0 * sum(nap.run(a, "-1", each) for a in table.NAP_APPS) \
            / len(table.NAP_APPS)
    finally:
        nap.CREDITS_TO_LEAVE, nap.SETBACKS_IN_DECK = table.NAP_LEVELS["Standard"]


RUNNERS = [("AoS", aos_at), ("BAT", bat_at), ("NAP", nap_at)]


def matrix(name, runner, games):
    print("%s - rows are players, columns are rungs; the DIAGONAL is the"
          " validation" % name)
    print("  %-9s %9s %9s %9s %9s   %s"
          % ("player", "Easy", "Standard", "Hard", "Nobulous", "own rung"))
    for cname, own, risk, opt in CLASSES:
        saved = apply(profile(risk, opt))
        try:
            cells = [runner(r, games) for r in RUNGS]
        finally:
            restore(saved)
        marks = ["%8.1f%%%s" % (c, "*" if r == own else " ")
                 for c, r in zip(cells, RUNGS)]
        print("  %-9s %s  %7.1f%%" % (cname, " ".join(marks),
                                      cells[RUNGS.index(own)]))
        sys.stdout.flush()
    print()


if __name__ == "__main__":
    t0 = time.time()
    for name, runner in (RUNNERS if ALL_GAMES else RUNNERS[:1]):
        matrix(name, runner, GAMES)
    print("%d games a cell, %.0fs" % (GAMES, time.time() - t0))
