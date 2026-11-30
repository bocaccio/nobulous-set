# -*- coding: utf-8 -*-
"""Which TWO Backdoor Routines a player should actually claim.

BACKDOOR_WORTH ships as ("fork", "garbage"), chosen off the gross
figures in aos.py - which that file says in as many words were
"measured with claiming free, which it is not". Net of the Program
Reward it costs, the single-card run puts Root Access first and
Resource Fork near zero. This checks the pairs rather than assuming
the singles add up.
"""
import itertools
import statistics
import sys

import aos

GAMES = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
KEYS = ("fork", "garbage", "root", "diag", "escalate", "sniff")


def run(games, **dials):
    old = {k: getattr(aos, k) for k in dials}
    for k, v in dials.items():
        setattr(aos, k, v)
    try:
        return statistics.mean(
            100.0 * aos.run("Standard", games=games, seed=20, tier="III",
                            tech=t)
            for t in aos.TECHS)
    finally:
        for k, v in old.items():
            setattr(aos, k, v)


floor = run(GAMES, BACKDOOR_WHEN="never")
print("AoS Tier III at Standard, %d games a Technician, %d of them."
      % (GAMES, len(aos.TECHS)))
print("floor, claiming nothing: %.1f%%" % floor)
print("")
print("  %-22s %7s %8s" % ("pair claimed", "Tier III", "vs floor"))
rows = []
for a, b in itertools.combinations(KEYS, 2):
    v = run(GAMES, BACKDOOR_WHEN="value", BACKDOOR_WORTH=(a, b))
    rows.append((v, a, b))
for v, a, b in sorted(rows, reverse=True):
    ship = "   <- ships" if (a, b) == ("fork", "garbage") else ""
    print("  %-22s %6.1f%% %+8.1f%s"
          % ("%s + %s" % (a, b), v, v - floor, ship), flush=True)
