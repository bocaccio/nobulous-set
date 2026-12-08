# -*- coding: utf-8 -*-
"""WHAT BAT'S NRJ TIER II COSTS, AND WHERE IT IS CHARGED.

    python batii.py                  # 2500 games a seed x 3 seeds, ranking
    python batii.py 8000             # the sample the steps are published at
    python batii.py 8000 ladder      # section 4 alone
    python batii.py 20000 repro      # section 4a, the check against batpeg

THE QUESTION, from HANDOFF.md section 10: "BAT's NRJ Tier II is a 17-point
step at Standard - 45.5% to 28.0%, great-lab, the biggest single thing in
the tier table.  Partly real: the Modifications inflate Splice Value, and
Value is the damage Target AND the old Tyrant's attack dice, so one card
does two jobs.  Partly a modelling floor: that inflation reaches the old
Tyrant in full while the Modifications' benefits to the Rats are flattened
into damage and soak numbers.  Tier II is the next thing worth pricing
properly."

THE STEP IS REAL.  IT IS NOT A MODELLING FLOOR.  AND IT IS CHARGED IN TWO
PLACES, ONE OF WHICH NOTHING IN THIS REPOSITORY HAD NAMED.

A part's Value is read in FOUR places, not two: R2's Experiment Target in
the lab, the Splice Value a blow must meet, the dice that Splice rolls back,
and - on the other side of conservation - the exposed graft's dice cap, its
destruction threshold and its R24 cash-in.  Hold one still at a time, in the
control and in the tier alike, and the -14.5 at Standard comes apart:

    the Value a Modification is read at        tier I   tier II     step
    everywhere, as they ship                    43.9%     30.2%     -13.7
    3 for R2's EXPERIMENT TARGET only           43.9%     41.9%      -2.0
    3 in the WALL only                          43.9%     50.5%      +6.5
    3 as a GRAFT only                           43.9%     22.6%     -21.3
    3 for the Target AND in the wall            43.9%     54.1%     +10.2
    attack dice flat at 4 for every Splice      41.1%     29.5%     -11.7

  R2'S EXPERIMENT TARGET CARRIES ABOUT ELEVEN POINTS OF IT, and that is the
  half nothing had named.  The Target is the combined Value of the top two
  revealed parts minus the Experiment number, so six cards worth 4-5 where
  ordinary Upgrades are 2-4 raise the Target of every Experiment they turn
  up in.  The mean Target goes 2.58 -> 3.14 and the lab fails 20.9% -> 30.7%
  of its attempts.  THE TIER IS HALF-CHARGED BEFORE THE BATTLE STARTS.

  THE WALL CARRIES THE OTHER HALF, AND THE TWO COMPOUND.  Neutralising the
  wall alone is worth +20.2 while neutralising it after the Target is
  already neutral is worth +12.2, so about eight points of the step exist
  only because both happen at once: a harder lab fails more often, a failure
  hands the old Tyrant the better part, and the wall it builds out of them
  is worth more per Splice than the Prototyrant's grafts are.

  THE ATTACK DICE ARE WORTH ABOUT TWO POINTS.  Value's "second job" in the
  published diagnosis is the smallest of the four by a factor of five, and
  the spread across the three streams on that row is 0.3, so this is not a
  thin measurement - it is a small effect.

  AND THE GRAFT SIDE PAYS BACK ABOUT EIGHT.  Rule a Modification Value 3
  once the Prototyrant holds it and the step goes to -21.3, because a
  high-Value graft caps more dice, survives a bigger hit and cashes in for
  more.  The inflation is not one-sided; it is just worth more to the wall
  than to the grafts.

THE MODELLING FLOOR IS NOT THERE.  Section 2 charges the displacement - the
six ordinary Upgrades the tier removes, of which about 1.9 carry battle text
of their own - and against THAT control the six Modifications' own text is
worth about +7 points to the Rats.  The text is a CREDIT the step already
includes.  Crediting it more generously would shrink the step; it cannot
explain it.

THE LEVER, IF ONE IS WANTED, IS THE PRINTED VALUE, and the step is roughly
linear in it at about ten points of great-lab per point on all six cards -
the only lever there is, since the six cards, their count and the
one-for-one displacement are all printed in rules/nrj.html.
Section 5 prices four candidates.  NONE IS A CHANGE TO MAKE WITHOUT JON:
two move a printed Value, which `generator/build_nrj.py`, `rules/nrj.html`
and `tts/lua.lua` all carry, and two are rules rulings.

WHICH COLUMN, AND ON WHAT BASIS.  Every figure here is the GREAT THIRD ON
THE NORMAL WAKE through the PRE-HERO battle, which is what
`peg.LADDERS["BAT"]` is and what `batpeg.py` sets by hand before it
measures.

  THE PUBLISHED TIER TABLE IS ON NEITHER BASIS EXACTLY, and could not be
  reproduced.  `batrev.tiers()` never set PROTO_HERO at all: it was written
  while the default was False, so its rows are pre-hero, and the hero
  shipped on 2026-12-03 and the default went True, so a re-run today
  measures the hero's battle and answers a different question without
  saying so - the same trap `batpeg.py` was rescued from the same day, one
  file over.  It also prints the great third over ALL games where the peg
  uses the normal wake, which is about a point apart.  Both are fixed in
  `tiers()`; this file prints the pegged column.

  AND READ THE STEPS, NOT THE LEVELS, off a ranking run.  A great third is
  a third of the sample.  Section 4a is the reproduction check at peg's own
  seed and sample: the no-module column has to come back as `batpeg.txt`'s
  GREAT|nml row to the decimal, or this harness and that one disagree and
  neither can be trusted.  Every arm shares the three streams, so a STEP
  between two arms is far tighter than either level.
"""
import collections
import random
import sys
import time

import batrev
import peg

# The three streams. Single-seed arms are not evidence in this model and a
# difference under about 5 points needs several - batrev.py's own correction
# of 2026-11-06, on these seeds.
SEEDS = (11, 23, 47)

# The seed and sample peg.LADDERS["BAT"] is measured at, for 4a.
PEG_SEED = 20
PEG_GAMES = 20000
# ...and its figures are READ FROM peg.py, never typed here. Four of a
# published ladder's figures on one line is what check_app_sync.py hunts
# for under simulation/, because a copy goes stale at the moment of a
# re-peg and the copies that go quietly wrong are the ones in the files
# being re-measured. This line is the whole reason that check exists.
PEG_BAT_NORMAL = peg.LADDERS[peg.PEG_FAMILY][0]

# THE PEG'S BASIS, not the module defaults. peg.LADDERS["BAT"] is the
# shipped battle with the Prototyrant hero OFF, by decision, and a tier
# table read against that ladder has to stand on the same ground. The
# hero's own ladder is a different measurement - see bathero.py.
PRE_HERO = dict(PROTO_HERO=False, PROTO_FACE=None)

LEVELS = ("Easy", "Standard", "Hard", "Nobulous")


def arm(lvl, games, seed, dials):
    """One cell. `dials` is set on batrev and restored afterwards, so an arm
    is a dial change and nothing else - no monkeypatching, no second code
    path. Win rates are the great third on the NORMAL wake; the lab figures
    are over every game, because the lab is played either way.
    """
    was = dict((k, getattr(batrev, k)) for k in dials)
    for k, v in dials.items():
        setattr(batrev, k, v)
    try:
        rng = random.Random(seed)
        rows, rows_all = [], []
        a = collections.Counter()
        unbr_by_value = collections.Counter()
        rounds_by_value = collections.Counter()
        for _ in range(games):
            g = batrev.Game(lvl, rng)
            res = g.play()
            a["exp"] += g.experiments
            a["fails"] += g.exp_fails
            a["target"] += g.target_sum
            # BOTH COLUMNS, because the published tier table is the other
            # one: batpeg.py's GREAT counts every game and its GREAT|nml
            # drops the early wake, and the two are about a point apart.
            rows_all.append((g.gate["graft_value"], res == "win"))
            if g.early_wake:
                a["early"] += 1
                continue
            rows.append((g.gate["graft_value"], res == "win"))
            a["wins"] += 1 if res == "win" else 0
            a["grafts"] += g.gate["grafts"]
            a["graft_value"] += g.gate["graft_value"]
            a["splices"] += g.gate["splices"]
            a["splice_value"] += g.gate["splice_value"]
            a["rounds"] += g.rounds
            a["unbreakable"] += g.unbreakable
            unbr_by_value.update(g.unbreakable_by_value)
            rounds_by_value.update(g.rounds_by_value)
        n = float(max(1, len(rows)))
        poor, mid, great = batrev.thirds_of(rows)
        return dict(
            great=great, mid=mid, poor=poor,
            great_all=batrev.thirds_of(rows_all)[2],
            overall=100.0 * a["wins"] / n,
            kept=len(rows), games=games,
            early=100.0 * a["early"] / float(games),
            target=a["target"] / float(max(1, a["exp"])),
            failrate=100.0 * a["fails"] / float(max(1, a["exp"])),
            # PER GAME, not per arm: section 4 uses it to test whether the
            # rung-dependent step is "more Experiments to charge" (it is
            # not - this is flat across the rungs, EXPERIMENTS_DEALT being
            # a constant). over_seeds averages any numeric key.
            exp_per_game=a["exp"] / float(games),
            grafts=a["grafts"] / n, splices=a["splices"] / n,
            per_graft=a["graft_value"] / max(1.0, a["grafts"]),
            per_splice=a["splice_value"] / max(1.0, a["splices"]),
            pot=(a["graft_value"] + a["splice_value"]) / n,
            rounds=a["rounds"] / n,
            unbr=100.0 * a["unbreakable"] / float(max(1, a["rounds"])),
            unbr_by_value=unbr_by_value, rounds_by_value=rounds_by_value,
            rows=rows, rows_all=rows_all)
    finally:
        for k, v in was.items():
            setattr(batrev, k, v)


_CACHE = {}


def over_seeds(lvl, games, dials, seeds=SEEDS):
    """An arm on every stream, averaged, keeping the per-seed great thirds so
    a spread prints beside the mean.

    EVERY ARM SHARES THE SEEDS, so the streams are correlated and a STEP
    between two arms is tighter than either level - which is the only reason
    a ranking sample can settle a step at all. Repeat calls are cached,
    because the control appears in five sections and re-rolling it would be
    both slow and, worse, a second opinion it is not.
    """
    d = dict(PRE_HERO)
    d.update(dials)
    key = (lvl, games, seeds, tuple(sorted(d.items())))
    if key in _CACHE:
        return _CACHE[key]
    acc = [arm(lvl, games, s, d) for s in seeds]
    out = {}
    for k, v in acc[0].items():
        if isinstance(v, collections.Counter):
            c = collections.Counter()
            for x in acc:
                c.update(x[k])
            out[k] = c
        elif k in ("rows", "rows_all"):
            out[k] = [r for x in acc for r in x[k]]
        else:
            out[k] = sum(x[k] for x in acc) / float(len(acc))
    out["seeds"] = [x["great"] for x in acc]
    out["spread"] = max(out["seeds"]) - min(out["seeds"])
    _CACHE[key] = out
    return out


def sigma(games, seeds=SEEDS):
    """A great third is a third of the games that woke normally, and about
    89% of them do once a module is in play."""
    kept = games * len(seeds) * 0.89 / 3.0
    return 100.0 * (0.25 / kept) ** 0.5


# ============================== the arms ==============================
# Tier I is the control for the STEP, because the tiers stack: Tier II is
# Tier I plus the Modifications. It is NOT the control for the text - see
# section 2, which is the whole reason "neither" is in the list.
CONTROL = ("tier I (control)", dict(TIER="I"))
SHIPS = ("tier II, as it ships", dict(TIER="II"))

DECOMPOSE = [
    CONTROL,
    SHIPS,
    ("  VALUE only, no text", dict(TIER="II", MOD_TEXT=False)),
    ("  TEXT only, Value 3", dict(TIER="II", MOD_VALUE_FLAT=3)),
    ("  neither", dict(TIER="II", MOD_TEXT=False, MOD_VALUE_FLAT=3)),
]

# Only Value moves. All six cards and all their text stay in every arm, so
# this is the tier's own dial and not a different tier.
CURVE = [
    CONTROL,
    ("all six Value 3", dict(TIER="II", MOD_VALUE_FLAT=3)),
    ("all six Value 4", dict(TIER="II", MOD_VALUE_FLAT=4)),
    ("ships: 4/4/5/4/5/4", dict(TIER="II")),
    ("all six Value 5", dict(TIER="II", MOD_VALUE_FLAT=5)),
]

# WHICH OF VALUE'S FOUR JOBS CARRIES THE STEP. Flatten one in BOTH arms and
# what survives is the step that job was not carrying. The graft row is the
# one to read twice: it makes the tier WORSE, which is how a reader can see
# that the inflation is not one-sided.
JOBS = [
    ("everywhere, as they ship", {}),
    ("3 for the EXPERIMENT TARGET", dict(MOD_TARGET_VALUE=3)),
    ("3 in the WALL", dict(MOD_WALL_VALUE=3)),
    ("3 as a GRAFT", dict(MOD_GRAFT_VALUE=3)),
    ("3 for the Target and the wall", dict(MOD_TARGET_VALUE=3,
                                           MOD_WALL_VALUE=3)),
    ("attack dice flat at 4", dict(SPLICE_ATTACK_DICE=4)),
]

REPAIRS = [
    SHIPS,
    ("the two 5s print as 4s", dict(TIER="II", MOD_VALUE_FLAT=4)),
    ("all six print Value 3", dict(TIER="II", MOD_VALUE_FLAT=3)),
    ("Value 4 for the Target only", dict(TIER="II", MOD_TARGET_VALUE=4)),
    ("Value 3 for the Target only", dict(TIER="II", MOD_TARGET_VALUE=3)),
]


def head(n, title):
    print("")
    print("=" * 72)
    print("%s. %s" % (n, title))
    print("=" * 72)


def section1(games):
    head(1, "THE STEP IS NOT THE THIRDS SPLIT")
    print("The great third is the top third BY GRAFT VALUE, and the tier")
    print("moves Value - so the cut moves with it, and the two arms' great")
    print("thirds could be different populations rather than different")
    print("games. That one objection would have made the whole step an")
    print("artifact, so it is measured rather than argued about: re-cut the")
    print("same games with no cut at all.")
    print("")
    a = over_seeds("Standard", games, CONTROL[1])
    b = over_seeds("Standard", games, SHIPS[1])
    print("  %-30s %8s %8s %8s" % ("cut by", "tier I", "tier II", "step"))
    print("  %-30s %7.1f%% %7.1f%% %+8.1f"
          % ("graft Value (as published)", a["great"], b["great"],
             b["great"] - a["great"]))
    print("  %-30s %7.1f%% %7.1f%% %+8.1f"
          % ("nothing (the overall column)", a["overall"], b["overall"],
             b["overall"] - a["overall"]))
    print("")
    print("  The overall column halves as well, so there is a real game")
    print("  behind the step and not a moved boundary.")
    print("")
    print("  IT DOES MEAN A LAB-SIDE DIAL IS PARTLY CONDITIONED AWAY,")
    print("  though, and section 3 has to be read with that in mind: the")
    print("  great third is defined by lab quality, so a dial that changes")
    print("  how often the lab fails moves games BETWEEN thirds as well as")
    print("  moving the win rate inside one. batpay.py made the same point")
    print("  about TARGET_FLOOR and kept it out of its candidate list.")


def section2(games):
    head(2, "VALUE, TEXT, AND THE DISPLACEMENT NOBODY WAS CHARGING")
    print("Tier II does three things at once. It REMOVES six ordinary")
    print("Upgrades, ADDS six cards worth 4-5 where ordinary Upgrades are")
    print("2-4, and gives those six battle TEXT. MOD_TEXT and MOD_VALUE_FLAT")
    print("(R40) take the last two away one at a time.")
    print("")
    print("  %-24s %8s %8s %7s  %6s %9s" %
          ("arm", "great", "step", "spread", "exTgt", "lab fail%"))
    base, out = None, {}
    for label, dials in DECOMPOSE:
        m = over_seeds("Standard", games, dials)
        out[label.strip()] = m
        if base is None:
            base = m["great"]
        print("  %-24s %7.1f%% %+8.1f %7.1f  %6.2f %8.1f%%"
              % (label, m["great"], m["great"] - base, m["spread"],
                 m["target"], m["failrate"]))
    n = out["neither"]["great"]
    t = out["TEXT only, Value 3"]["great"]
    v = out["VALUE only, no text"]["great"]
    s = out["tier II, as it ships"]["great"]
    print("")
    print("  READ 'neither' FIRST, BECAUSE IT OUGHT TO BE THE CONTROL AND")
    print("  IS NOT. Six Value-3 cards with no text, standing in for six")
    print("  ordinary Upgrades, should leave the game where tier I left it.")
    print("  It does not, and the reason is that five of the sixteen")
    print("  ordinary Upgrades carry battle text of their own - Piercing")
    print("  Horn, Reinforced Jaw, Serrated Claws, Layered Carapace and")
    print("  Thickened Hide - so displacing six at random takes about 1.9")
    print("  of them out of the game. The other text-carrying parts are")
    print("  SPECIMENS - Voltaic Mantis, Ironback Beetle, Titanium-Toothed")
    print("  Mole - and the tier does not displace those, which is why the")
    print("  count is five and not seven. It was written as seven here")
    print("  until the three lists were actually intersected.")
    print("")
    print("  AND THE TEXT IS PRICED OFF THE PAIR THAT DIFFERS IN THE TEXT")
    print("  ALONE, which is the only pair that prices it:")
    print("    at Value 3,  'TEXT only' over 'neither'        %+.1f" % (t - n))
    print("    at the printed Values, ships over 'VALUE only' %+.1f" % (s - v))
    print("    against tier I, which prices nothing of the kind %+.1f"
          % (s - n))
    print("  The third row is the displacement and the Value inflation")
    print("  wearing the text's name, and it is the shape of reasoning the")
    print("  'modelling floor' came from. THE TEXT IS A CREDIT THE STEP")
    print("  ALREADY INCLUDES: crediting it more generously shrinks the")
    print("  step and cannot explain it.")
    return out


def section3(games):
    head(3, "WHICH OF VALUE'S FOUR JOBS CARRIES THE STEP")
    print("A part's Value is read in four places: R2's Experiment Target in")
    print("the lab, the Splice Value a blow must meet, the dice that Splice")
    print("rolls back, and - on the far side of conservation, since the wall")
    print("is the complement of the grafts - the exposed graft's dice cap,")
    print("its destruction threshold and its R24 cash-in. Hold one still at")
    print("a time, in the control and the tier alike (R41).")
    print("")
    print("  %-32s %8s %8s %8s %7s" %
          ("a Modification is read at Value", "tier I", "tier II", "step",
           "spread"))
    for label, dials in JOBS:
        a = over_seeds("Standard", games, dict(dials, TIER="I"))
        b = over_seeds("Standard", games, dict(dials, TIER="II"))
        print("  %-32s %7.1f%% %7.1f%% %+8.1f %7.1f"
              % (label, a["great"], b["great"], b["great"] - a["great"],
                 b["spread"]))
    print("")
    print("  THE EXPERIMENT TARGET AND THE WALL CARRY IT, ABOUT HALF EACH,")
    print("  AND THEY COMPOUND. The attack dice - Value's 'second job' in")
    print("  the published diagnosis - carry about a point. The graft side")
    print("  pays about eight points BACK, which is why holding a")
    print("  Modification's graft Value down makes the tier worse.")
    print("")
    print("  %-24s %7s %10s %9s %9s %8s" %
          ("", "exTgt", "lab fail%", "n_grafts", "V/graft", "V/splc"))
    for label, dials in (CONTROL, SHIPS):
        m = over_seeds("Standard", games, dials)
        print("  %-24s %7.2f %9.1f%% %9.2f %9.2f %8.2f"
              % (label, m["target"], m["failrate"], m["grafts"],
                 m["per_graft"], m["per_splice"]))
    print("")
    print("  THE PART COUNTS BARELY MOVE, which is what hid the lab half.")
    print("  The Rats reach Wake-Up holding about the same seven grafts")
    print("  against the same six-Splice wall. They reach it having FAILED")
    print("  half again as often, and a failure hands the old Tyrant the")
    print("  better part, so the wall's Value per Splice climbs faster than")
    print("  the Prototyrant's does. That is the compounding, in one line.")
    print("")
    print("  AND A FORCED PASS DOES NOT CARE WHAT THE SPLICE IS WORTH:")
    m = over_seeds("Standard", games, SHIPS[1])
    print("    %7s %10s %13s %8s" % ("Value", "rounds", "unbreakable",
                                     "rate"))
    for v in sorted(m["rounds_by_value"]):
        r, u = m["rounds_by_value"][v], m["unbr_by_value"][v]
        print("    %7d %10d %13d %7.1f%%" % (v, r, u, 100.0 * u / max(1, r)))
    print("  The rate is flat across the Values the tier introduces, so the")
    print("  wall does not work by presenting unbreakable Splices. It works")
    print("  by presenting MORE Value to get through in the same ten")
    print("  rounds, and the clock is what runs out - whylose.py.")


def section3b(games):
    head("3b", "THE CURVE, SO A REPAIR CAN BE SIZED")
    print("Only Value moves; all six cards and all their text stay.")
    print("")
    print("  %-24s %8s %8s %7s  %6s %9s" %
          ("arm", "great", "vs I", "spread", "exTgt", "lab fail%"))
    base = None
    for label, dials in CURVE:
        m = over_seeds("Standard", games, dials)
        if base is None:
            base = m["great"]
        print("  %-24s %7.1f%% %+8.1f %7.1f  %6.2f %8.1f%%"
              % (label, m["great"], m["great"] - base, m["spread"],
                 m["target"], m["failrate"]))
    print("")
    print("  About ten points of great-lab per point of Value on all six")
    print("  cards, and the shipped mix of two 5s and four 4s sits where")
    print("  its mean says it should. THE TIER HAS NO OTHER DIAL: its six")
    print("  cards are printed, their count is printed, and the one-for-one")
    print("  displacement is printed in rules/nrj.html.")


def section4a(games=PEG_GAMES, seed=PEG_SEED):
    head("4a", "THE REPRODUCTION CHECK")
    print("The no-module column, on peg's own seed and sample - 20000")
    print("games at seed 20, which is what batpeg.txt was measured at.")
    print("A MISS HAS THREE CAUSES AND NOT TWO: this harness is wrong,")
    print("batpeg.py is wrong, or BATPEG.TXT IS STALE because batrev's")
    print("game moved under it. On 2026-12-08 it was the third, so do")
    print("not read a miss as a reason to distrust either harness until")
    print("batpeg.py has been RE-RUN - and re-run it as")
    print("`batpeg.py 20000`, because its G DEFAULTS TO 3000 and a bare")
    print("run is not the peg: at 3000 games Easy reads 64.5 against")
    print("68.5 at 20000, which is a four-point artifact of the sample")
    print("and looks exactly like a harness bug. That cost an hour.")
    print("")
    print("  %-10s %9s %11s %8s %8s" % ("rung", "batii", "batpeg.txt", "off",
                                        "early%"))
    worst = 0.0
    for i, lvl in enumerate(LEVELS):
        m = arm(lvl, games, seed, dict(PRE_HERO, TIER="none"))
        off = m["great"] - PEG_BAT_NORMAL[i]
        worst = max(worst, abs(off))
        print("  %-10s %8.1f%% %10.1f%% %+8.1f %7.1f%%"
              % (lvl, m["great"], PEG_BAT_NORMAL[i], off, m["early"]))
    print("")
    print("  worst cell off by %.1f - %s"
          % (worst, "REPRODUCED" if worst <= 0.15 else
             "NOT reproduced; read no level in this file as a placement"))
    if worst > 0.15:
        print("")
        print("  AND THE STEPS ARE STILL GOOD. A level is a placement and")
        print("  needs the peg; a STEP is two arms on one shared stream and")
        print("  needs only that they were measured together, which every")
        print("  arm in this file was. Sections 1-3 and 5 are steps.")


def section4(games):
    head(4, "THE TIER LADDER, ON THE PEG'S BASIS")
    print("Pre-hero, normal wake, so these rows can be read against")
    print("peg.LADDERS[\"BAT\"]. Tier III is at 0 Notes and equals Tier II by")
    print("construction - only the Note's price is modelled, not its reward")
    print("- so every Tier III cell is a lower bound and the II->III column")
    print("says nothing. That is R31's business, not this file's.")
    print("")
    print("  %-10s %s" % ("rung", " ".join("%9s" % t for t in
                                           ("none", "I", "II", "III@0"))))
    cells = {}
    for lvl in LEVELS:
        row = []
        for tier in ("none", "I", "II", "III"):
            m = over_seeds(lvl, games, dict(TIER=tier))
            cells[(lvl, tier)] = m
            row.append(m["great"])
        print("  %-10s %s" % (lvl, " ".join("%8.1f%%" % x for x in row)))
    print("")
    print("  THE STEPS, which is what three shared streams can settle:")
    print("  %-10s %9s %9s %26s" % ("rung", "none->I", "I->II",
                                    "I->II on each seed"))
    for lvl in LEVELS:
        a, b = cells[(lvl, "I")], cells[(lvl, "II")]
        per = [y - x for x, y in zip(a["seeds"], b["seeds"])]
        print("  %-10s %+9.1f %+9.1f %26s"
              % (lvl, a["great"] - cells[(lvl, "none")]["great"],
                 b["great"] - a["great"],
                 " ".join("%+.1f" % p for p in per)))
    print("")
    print("  AND THE SAME STEP ON THE COLUMN THE PUBLISHED TABLE USED, so")
    print("  the two can be compared instead of contradicting each other:")
    a, b = cells[("Standard", "I")], cells[("Standard", "II")]
    print("  %-34s %9s %9s %8s" % ("Standard, I -> II", "tier I", "tier II",
                                   "step"))
    print("  %-34s %8.1f%% %8.1f%% %+8.1f"
          % ("great third, normal wake (pegged)", a["great"], b["great"],
             b["great"] - a["great"]))
    print("  %-34s %8.1f%% %8.1f%% %+8.1f"
          % ("great third, all games (published)", a["great_all"],
             b["great_all"], b["great_all"] - a["great_all"]))
    print("  %-34s %8.1f%% %8.1f%% %+8.1f"
          % ("...as published, 1200 games, seed 11", 45.5, 28.0, -17.5))
    print("  SO THE '17-POINT STEP' IS ABOUT FIFTEEN ON ITS OWN COLUMN AND")
    print("  about fourteen on the pegged one. The missing three points are")
    print("  the single-seed draw, not a change in the game: 1200 games is")
    print("  400 in a third, which carries about 2.5 of a point, and this")
    print("  run is twenty times the sample on three streams.")
    print("")
    print("  A TIER MUST NEVER MAKE ITS OWN GAME EASIER, and Tier I is the")
    print("  one to watch: it is the smallest module in the set, and the")
    print("  published table measured it at 1200 games on one seed, which")
    print("  is inside this model's own noise floor for anything under")
    print("  about five points. Its sign is printed above on three streams.")
    print("")
    print("")
    print("  TIER II IS THE ONE RUNG-DEPENDENT STEP IN THE SET'S overlays,")
    print("  and the obvious explanation is WRONG, so it is measured here")
    print("  rather than argued. The guess was that Easy has more lab to")
    print("  be charged the extra Target on. It has not: the lab deals")
    print("  EXPERIMENTS_DEALT cards at every rung, so Easy's longer clock")
    print("  buys ROUNDS, not Experiments, and the lab is hit the SAME")
    print("  amount everywhere:")
    print("")
    print("  %-10s %8s %8s %8s %8s %8s"
          % ("rung", "exp/gm", "rounds", "dTarget", "dfail%", "II/I"))
    for lvl in LEVELS:
        a, b = cells[(lvl, "I")], cells[(lvl, "II")]
        print("  %-10s %8.2f %8.2f %+8.2f %+7.1f%% %8.2f"
              % (lvl, b["exp_per_game"], b["rounds"],
                 b["target"] - a["target"],
                 b["failrate"] - a["failrate"],
                 b["great"] / max(0.1, a["great"])))
    print("")
    print("  SO THE CAUSE IS THE FLOOR, NOT THE LAB. Every rung takes the")
    print("  same damage; what differs is how much win rate there is left")
    print("  to lose. Read the last column and the ranking INVERTS - Tier")
    print("  II leaves Easy about seven tenths of its tier I rate and")
    print("  Nobulous about half - so in RELATIVE terms Tier II is")
    print("  harshest at Nobulous, and the absolute step is largest at")
    print("  Easy only because Easy had the most to give up. Both are")
    print("  true and they answer different questions; a repair sized off")
    print("  the absolute column alone will overcorrect the easy end.")


def section5(games):
    head(5, "WHAT A REPAIR WOULD COST, IF ONE IS WANTED")
    print("NOT changes to make here. Two move a printed Value - which")
    print("generator/build_nrj.py, rules/nrj.html and tts/lua.lua all carry")
    print("- and two are rules rulings. They are priced so the choice is")
    print("informed, with the incumbent in the list.")
    print("")
    ctrl = over_seeds("Standard", games, CONTROL[1])
    print("  %-30s %8s %8s  %6s %9s" %
          ("candidate", "great", "vs I", "exTgt", "lab fail%"))
    print("  %-30s %7.1f%% %8s  %6.2f %8.1f%%"
          % ("tier I (control)", ctrl["great"], "-", ctrl["target"],
             ctrl["failrate"]))
    for label, dials in REPAIRS:
        m = over_seeds("Standard", games, dials)
        print("  %-30s %7.1f%% %+8.1f  %6.2f %8.1f%%"
              % (label, m["great"], m["great"] - ctrl["great"], m["target"],
                 m["failrate"]))
    print("")
    print("  THE RULES CANDIDATES BUY THE LAB HALF AND LEAVE THE WALL HALF,")
    print("  which is the point of having measured them apart. 'A")
    print("  Modification counts as Value 3 for the Experiment Target'")
    print("  leaves every printed Value alone - the card still reads Value")
    print("  5, still caps five dice as a graft, still takes five to break")
    print("  as a Splice, still rolls five back - and takes the step to")
    print("  about -3. Whether a player should have to hold two Values for")
    print("  one card in their head is Jon's call and probably a no.")
    print("")
    print("  THE PRINT CANDIDATES BUY BOTH HALVES AT ONCE and are the")
    print("  blunter, cleaner option: the two 5s printing as 4s is one")
    print("  stroke on two cards.")
    print("")
    print("  WHETHER ANYTHING SHOULD BE SPENT IS A DESIGN QUESTION AND NOT")
    print("  A MEASUREMENT. rules/nrj.html calls Tier II 'the pressure")
    print("  peak' in as many words, so a big step is the printed intent;")
    print("  what nothing in the repository says is HOW big. The constraint")
    print("  that does bite is the campaign's - NRJ is Tier III only and")
    print("  requires BAT to be WON - so the gate the finale sits behind is")
    print("  this column, and section 4 is where to read it.")


SECTIONS = [("1", section1), ("2", section2), ("3", section3),
            ("3b", section3b), ("4", section4), ("5", section5)]


def main(games=2500, which="all"):
    print(__doc__.strip())
    print("")
    print("%d games a seed, seeds %s, great third on the normal wake,"
          % (games, "/".join(str(s) for s in SEEDS)))
    print("pre-hero. A great third carries about %.1f of a point here, so a"
          % sigma(games))
    print("LEVEL under about %.1f apart is not apart - a STEP between two"
          % (3 * sigma(games)))
    print("arms on the same three streams is tighter. %s"
          % ("THE PUBLISHED SAMPLE." if games >= 8000 else "RANKING ONLY."))
    t0 = time.time()
    if which == "repro":
        section4a(games)
    else:
        for key, fn in SECTIONS:
            if which in ("all", key):
                fn(games)
        if which == "all":
            section4a()
    print("")
    print("%.0fs" % (time.time() - t0))


if __name__ == "__main__":
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 2500
    w = sys.argv[2] if len(sys.argv) > 2 else "all"
    main(g, "4" if w == "ladder" else w)
