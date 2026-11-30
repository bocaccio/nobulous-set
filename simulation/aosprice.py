# -*- coding: utf-8 -*-
"""WHAT A PROGRAM REWARD IS WORTH, which is the price every Backdoor
Routine is sold against and the one number nobody has measured.

aos.py prices the six cards GROSS - fork +6.2, garbage +5.8, root +1.6,
diag +1.4, escalate +1.0, sniff +0.0 - and says in as many words that
those figures were "measured with claiming free, which it is not" and
that "four of the six do not cover that cost at all". Four of six being
declined every game is then not a surprise, it is arithmetic with one
term missing. This measures the missing term.

    python price_backdoor.py [games]
"""
import statistics
import sys

import aos

GAMES = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
CARDS = [("fork", "Resource Fork", "recover 2 exhausted dice"),
         ("garbage", "Garbage Collection", "recover 1 die of each of 2"),
         ("root", "Root Access", "1 failed element succeeds, finale"),
         ("diag", "Diagnostic Port", "reroll one Strategy roll"),
         ("escalate", "Privilege Escalation", "ignore one Limitation"),
         ("sniff", "Packet Sniffer", "look at the next Limitation")]


def run(games, **dials):
    """Tier III at Standard, the mean of the Technicians, with dials set.

    aos.run is the module's own entry point and takes the Technician, so
    nothing here reconstructs a Game loop that aos.py already owns.
    """
    old = {k: getattr(aos, k) for k in dials}
    for k, v in dials.items():
        setattr(aos, k, v)
    try:
        return statistics.mean(
            100.0 * aos.run("Specialized", games=games, seed=20, tier="III",
                            tech=t)
            for t in aos.TECHS)
    finally:
        for k, v in old.items():
            setattr(aos, k, v)


print("AoS Tier III at Standard, %d games a Technician, %d of them."
      % (GAMES, len(aos.TECHS)))
print("")

never = run(GAMES, BACKDOOR_CLAIM="earned", BACKDOOR_WHEN="never")
print("decline everything                     %5.1f%%   the floor" % never)

free = run(GAMES, BACKDOOR_CLAIM="earned", BACKDOOR_WHEN="always",
           BACKDOOR_COSTS_REWARD=False)
paid = run(GAMES, BACKDOOR_CLAIM="earned", BACKDOOR_WHEN="always",
           BACKDOOR_COSTS_REWARD=True)
print("claim everything, claiming FREE        %5.1f%%   %+.1f" %
      (free, free - never))
print("claim everything, claiming PAID        %5.1f%%   %+.1f" %
      (paid, paid - never))
print("")
print("SO TWO PROGRAM REWARDS COST %.1f POINTS, and one costs %.1f."
      % (free - paid, (free - paid) / 2.0))
print("That is the bar every Routine is sold against.")
print("")

value = run(GAMES, BACKDOOR_CLAIM="earned", BACKDOOR_WHEN="value")
print("claim only what beats a Reward         %5.1f%%   %+.1f   (ships)"
      % (value, value - never))
print("")
print("EACH CARD ON ITS OWN, claimed whenever its condition is met and")
print("paid for, against the same floor:")
print("")
print("  %-22s %-34s %7s %7s" % ("card", "reward", "net", "gross"))
GROSS = {"fork": 6.2, "garbage": 5.8, "root": 1.6,
         "diag": 1.4, "escalate": 1.0, "sniff": 0.0}
for key, name, reward in CARDS:
    one = run(GAMES, BACKDOOR_CLAIM="earned", BACKDOOR_WHEN="always",
              BACKDOOR_ORDER=(key,), BACKDOOR_CLAIMS=1,
              BACKDOOR_COSTS_REWARD=True)
    print("  %-22s %-34s %+6.1f %+7.1f"
          % (name, reward, one - never, GROSS[key]), flush=True)
print("")
print("Gross figures are aos.py's own, measured 2026-11-06 at 6000 games")
print("a cell with claiming free. Net is measured here with it charged.")
