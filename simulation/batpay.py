"""WHAT COULD PAY FOR THE PROTOTYRANT'S FACES, AND WITH WHAT SHAPE?

    python batpay.py                  # 4000 games a cell - RANKING, not placing
    python batpay.py 20000            # the published sample, the shortlist
    python batpay.py 20000 --seed 77  # the shortlist on a SECOND stream

THE PROBLEM, from bathero.py section 2. With a face in play and the Wake-Up
recovery left at 4, the four faces average

    75.8 +5.3   55.7 +5.3   42.0 +3.5   23.8 +2.6      |off| 4.2  shape 2.8

which is the best-SHAPED arm anywhere in BAT's files - better than the
no-face baseline's 3.7 - and simply too high. So the ladder needs a payment
worth about four points, and the payment it got was the Wake-Up recovery,
4 -> 3, which cost

    -2.1        -2.9        -2.7        -4.5           spread 2.4
    -1.5        -3.0        -3.2        -4.9           spread 3.3  (seed 77)

and left |off| 2.1 but shape 5.1. THE PAYMENT TILTED THE LADDER - on both
streams, which is the only reason that sentence is here. It is one number,
but one number is not a flat effect: a ONE-OFF recovery is worth more where
the dice are tightest, which is the hard end, so it took most where the
ladder was already harsh. The two rows disagree on the middle rungs by more
than a point, so READ ONLY THE EASY / NOBULOUS GAP off them: 2.4 and 3.4,
about 3 sigma on the mean of two.

WHAT THE LADDER ACTUALLY WANTS is peg.HOUSE minus that row:

    -5.3        -5.3        -3.5        -2.6           spread 2.7

A payment that takes MORE at Easy and LESS at Nobulous - the opposite tilt
to the one it got. That is an unusual shape for a difficulty dial, and the
reason to expect it from anything RECURRING: Easy runs a 12-round clock
against Nobulous's 8, so a cost paid every round is paid half again as
often at the easy end. A one-off is paid once wherever you are.

SO THE CANDIDATES ARE SORTED BY THAT, NOT BY SIZE

  recurring, so expected Easy-heavy
    the battle pass pays 2 instead of 3     PROTO_HERO_REC 1 -> 0
    no graft CHOICE, one revealed           GRAFT_REVEAL 2 -> 1
    the dice cap floor                      PROTO_HERO_CAP_FLOOR 4 -> 3
    the no-graft cap                        NO_GRAFT_CAP 3 -> 2
  one-off or per-rung, expected flat or hard-heavy
    the Wake-Up recovery                    the incumbent, for comparison
    the Prototyrant's Health                SHARED_HP_START 12 -> 10
    a round off every clock                 ROUND_LIMITS -1 at every rung

TWO DIALS ARE NOT IN HERE because they are LAB dials and would move the
GATE rather than pay for the battle: TARGET_FLOOR is read only in
lab_turn and STR_PHASES only in attempt, so either would change which
third of games the great third IS. PASS_RECOVERY_BONUS is not in here
either, for a subtler version of the same reason - it is read in
resilience(), a Tier III reward that fires in both phases - so the battle
pass is moved through the hero's own REC, which start_battle flattens and
the lab never sees.

AND THE SECOND STREAM IS NOT OPTIONAL FOR THE TILT COLUMN. This file and
bathero.py both run SEED 20 at 20,000 games, so the incumbent's cost row
coming back as bathero.py's -2.1 / -2.9 / -2.7 / -4.5 is the same
arithmetic twice and not a confirmation of anything. A cost cell carries
about 0.9 of a point at this sample, so a spread of 2.4 across four of them
is inside what four flat estimates produce on their own about a fifth of
the time - and the 4000-game ranking above read the same cost at a spread
of 0.8. SO RE-DRAW IT ON ANOTHER SEED BEFORE WRITING 'the payment tilts the
ladder' ANYWHERE: two streams that agree settle it, one stream printed
twice does not.
    IT WAS RE-DRAWN AND IT HELD. `--seed 77`, in batpay.seed77.txt beside
this file's batpay.txt: the incumbent costs -1.5 / -3.0 / -3.2 / -4.9
there, the Easy / Nobulous gap is 3.4 against seed 20's 2.4, and the
ordering of all three payments is unchanged. SO THE DOUBT WAS RIGHT AND THE
CLAIM WAS TOO - a one-stream shape is not evidence, and re-drawing it is
what turns it into evidence. It would have been just as wrong to retract
the tilt on the 4000-game row, which is a NOISIER sample and not a second
opinion; that row carries about 1.0 a cell and settles nothing either way.

WHAT THE TWO STREAMS PICKED, at 20,000 games, |off| then shape:

    payment                      seed 20        seed 77
    cap floor 4 -> 3             1.8  8.8       1.8  9.0
    Wake-Up 4 -> 3               2.1  5.1       2.4  6.0
    Wake-Up 3 + all 8 Specimens  1.5  4.3       1.9  4.9

The Specimen arm beats the incumbent on BOTH measures on BOTH streams, by
about 0.5 of level and 0.9 of shape each time, and cap floor 4 -> 3 has the
best level anywhere and the worst shape in any BAT file - which is what a
RECURRING cost does to a ladder whose Easy clock is 12 rounds against
Nobulous's 8. AND THE SPECIMEN ARM CARRIES ITS OWN CONTROL: the hero's
Specimen table is ALREADY 8 at Nobulous, so 8/8/8/8 changes nothing at that
rung by construction, and the measured Nobulous cost is -4.5 and -4.9 - the
incumbent's own figure on each stream, to the decimal. The three rungs it
does change moved -0.9 / -0.7 / -0.8 and -1.1 / -0.1 / -0.7 against the
incumbent. Each is about a sigma alone; six of six the same sign with the
inert rung measuring inert is a structural prediction satisfied.
    AND IT WAS NOT ADOPTED. Jon's call, 2026-12-02: the Wake-Up recovery
stays the hero's whole payment and the Specimen pool stays 7/7/7/8. THE
REASON IS NOT IN THIS FILE'S TABLE, it is in what the set already ships:

    ladder                      |off|   shape   shape floor
    shipped NAP                   2.1     8.4           6.6
    shipped AoS                   2.1     7.5           7.5
    hero, Wake-Up recovery only   2.1     5.1           0.0
    hero, + all 8 Specimens       1.5     4.3           0.0

THE HERO WITH THE INCUMBENT ALONE IS ALREADY AT FAMILY STANDARD - the same
|off| 2.1 as both shipped families, to the decimal, and better shaped than
either of them. So the Specimen arm buys 0.6 of level past a bar NAP and
AoS do not clear, and pays for it with a printed card clause and with the
Specimen pool's whole existence as a per-rung dial: BAT's "Questionable
Procurement" Protocol prints "Shuffle 1 additional random Specimen into the
Upgrade deck", which at 8/8/8/8 batrev's own min(8, ...) caps away at every
rung instead of only at Nobulous. Its SECOND clause - the first Specimen not
counting against the 3-Upgrade limit - is untouched, so the Protocol is
halved and not killed, and whether halving it moves its measured
-3.1 / -3.2 / -4.2 is a question for protocols.py and is not answered here.
    AND THE FACES ARE NOT DRAWN YET, which is the other half of the call. A
payment is priced against four specific faces; PH1 is still the low one with
two rejected replacements behind it, so a face that moves in drafting
re-opens this whole file. DO NOT RE-RUN THIS SEARCH UNTIL THE FOUR FACES ARE
FINAL - and when they are, re-run it rather than assuming this ordering
survived them. check_app_sync holds the hero to the family-standard row
above, so a re-tune that drifts the hero worse than NAP or AoS fails there
instead of going quiet.

NOTHING IS PICKED HERE. The table is printed in full, with each cost read
against the wanted row, so the choice is made on the numbers and not on an
argmin. A cheap sweep RANKS; it never places - every arm shares one random
stream and diverges after its first changed decision, so the ordering is
worth more than any single figure in it.
"""
import random
import sys

import batrev
import peg

SEED = 20
# bathero.py section 2, 20,000 games a cell: the mean of the four faces with
# the Wake-Up recovery still at 4, which is the ladder needing payment.
CONTROL = (75.8, 55.7, 42.0, 23.8)


def wanted():
    """peg.HOUSE minus the control: the cost the ladder is asking for."""
    return [peg.HOUSE[l] - CONTROL[i] for i, l in enumerate(peg.LEVELS)]


# Each arm is (label, kind, {module attribute: value}). Everything is set on
# batrev and restored afterwards, so an arm is a dial change and nothing
# else - no monkeypatching, no second code path.
ARMS = [
    ("control: Wake-Up 4", "-", {}),
    ("pass pays 2 not 3", "recurring", {"PROTO_HERO_REC": 0}),
    ("one graft, no choice", "recurring", {"GRAFT_REVEAL": 1}),
    ("cap floor 4 -> 3", "recurring", {"PROTO_HERO_CAP_FLOOR": 3}),
    ("no-graft cap 3 -> 2", "recurring", {"NO_GRAFT_CAP": 2}),
    ("Wake-Up 4 -> 3", "one-off", {"PROTO_HERO_OPENING_RECOVERY": 3}),
    ("Buff HP 12 -> 10", "one-off", {"SHARED_HP_START": 10}),
    ("a round off every clock", "per-rung",
     {"ROUND_LIMITS": {"Easy": 11, "Standard": 9, "Hard": 8, "Nobulous": 7}}),
    # The incumbent plus the only dial that has about ONE point in it, which
    # is what the incumbent turns out to be short by. All eight Specimens at
    # every rung, so the Specimen pool stops being a per-rung dial at all.
    ("Wake-Up 3 + all 8 Specimens", "both",
     {"PROTO_HERO_OPENING_RECOVERY": 3,
      "PROTO_HERO_SPECIMENS_IN_POOL": {"Easy": 8, "Standard": 8, "Hard": 8,
                                       "Nobulous": 8}}),
]

# AT THE PUBLISHED SAMPLE ONLY THESE RUN, because a 20,000-game ladder is
# about eight minutes and ranking has already thrown the rest out. The
# control is in the list as a REPRODUCTION CHECK: it has to come back as
# bathero.py's Wake-Up 4 row to the decimal, or this file's harness and
# that one's disagree and neither can be trusted.
SHORTLIST = ("control: Wake-Up 4", "Wake-Up 4 -> 3", "cap floor 4 -> 3",
             "Wake-Up 3 + all 8 Specimens")
CONTROL_AT_20K = (75.8, 55.7, 42.0, 23.8)


def ladder(face, games, dials, seed=SEED):
    """One four-rung ladder, the hero on, with `dials` applied."""
    # Every arm starts from Wake-Up 4 - the ladder BEFORE the incumbent
    # payment - because that is what each candidate is being asked to pay
    # for. The shipped value is saved and put back like any other dial.
    was = {"PROTO_FACE": batrev.PROTO_FACE, "PROTO_HERO": batrev.PROTO_HERO,
           "PROTO_HERO_OPENING_RECOVERY":
               batrev.PROTO_HERO_OPENING_RECOVERY}
    for k in dials:
        was.setdefault(k, getattr(batrev, k))
    batrev.PROTO_HERO, batrev.PROTO_FACE = True, face
    batrev.PROTO_HERO_OPENING_RECOVERY = 4
    for k, v in dials.items():
        setattr(batrev, k, v)
    try:
        out = []
        for lvl in peg.LEVELS:
            rng, nml = random.Random(seed), []
            for _ in range(games):
                g = batrev.Game(lvl, rng)
                res = g.play()
                if not g.early_wake:
                    nml.append((g.gate["graft_value"], res == "win"))
            out.append(batrev.thirds_of(nml)[2])
        return tuple(out)
    finally:
        for k, v in was.items():
            setattr(batrev, k, v)


def main(games=4000, seed=SEED):
    want = wanted()
    print(__doc__.strip())
    print("")
    print("%d games a cell, seed %d, mean of the four faces at every rung,"
          % (games, seed))
    print("great third on the normal wake. %s"
          % ("THE PUBLISHED SAMPLE." if games >= 20000
             else "NOT THE PUBLISHED SAMPLE:"))
    if games < 20000:
        print("a cell here carries about %.1f of a point and a cost about"
              % (0.63 * (20000.0 / games) ** 0.5 / 2.0))
        print("%.1f, so rank the shapes and re-run the winner at 20000."
              % (0.63 * (20000.0 / games) ** 0.5 / 2.0 * 1.41))
    print("")
    print("  %-26s %s %8s" % ("THE COST THE LADDER WANTS",
                              " ".join("%13s" % l for l in peg.LEVELS),
                              "spread"))
    print("  %-26s %s %8.1f"
          % ("peg.HOUSE minus the control", " ".join("%+13.1f" % x
                                                     for x in want),
             max(want) - min(want)))
    print("")
    hdr = ("  %-26s %-10s %s %7s  %5s %6s %s"
           % ("arm", "kind", " ".join("%12s" % l for l in peg.LEVELS),
              "spread", "|off|", "shape", "band"))
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))

    arms = [a for a in ARMS if games < 20000 or a[0] in SHORTLIST]
    base, rows = None, []
    for label, kind, dials in arms:
        figs = tuple(sum(ladder(f, games, dials, seed)[i]
                         for f in batrev.PROTO_FACES) / 4.0
                     for i in range(4))
        if base is None:
            base = figs
            if games >= 20000 and seed == SEED:
                bad = [(peg.LEVELS[i], CONTROL_AT_20K[i], figs[i])
                       for i in range(4)
                       if abs(figs[i] - CONTROL_AT_20K[i]) > 0.05]
                assert not bad, (
                    "batpay's control does not reproduce bathero.py's "
                    "Wake-Up 4 row: %s"
                    % "; ".join("%s wants %.1f, got %.1f" % b for b in bad))
                print("  %-26s %-10s reproduces bathero.py's Wake-Up 4 row "
                      "exactly." % ("", ""))
        cost = [figs[i] - base[i] for i in range(4)]
        offs = [figs[i] - peg.HOUSE[l] for i, l in enumerate(peg.LEVELS)]
        rows.append((label, kind, figs, cost, offs))
        print("  %-26s %-10s %s %7.1f  %5.1f %6.1f %s"
              % (label, kind,
                 " ".join("%+12.1f" % x for x in cost),
                 max(cost) - min(cost),
                 sum(abs(o) for o in offs) / 4.0, peg.shape_error(figs),
                 "in" if "in band" in peg.in_band(figs[1]) else "out"))
        sys.stdout.flush()
    print("")
    print("  (the control's own cost row is zero by construction; its")
    print("   |off| %.1f and shape %.1f are the ladder being paid for)"
          % (sum(abs(o) for o in rows[0][4]) / 4.0,
             peg.shape_error(rows[0][2])))
    print("")

    print("HOW CLOSE EACH COST COMES TO THE ONE THE LADDER WANTS. The first")
    print("column is the mean miss per rung, which is what a payment is for;")
    print("the second is how much of the miss is TILT rather than level, and")
    print("is the whole reason this sweep exists.")
    print("")
    print("  %-26s %10s %10s %10s"
          % ("arm", "mean miss", "tilt miss", "size"))
    print("  " + "-" * 60)
    for label, kind, figs, cost, offs in rows[1:]:
        miss = [cost[i] - want[i] for i in range(4)]
        lvl = sum(miss) / 4.0
        tilt = [m - lvl for m in miss]
        print("  %-26s %9.1f %10.1f %10.1f"
              % (label, sum(abs(m) for m in miss) / 4.0,
                 sum(abs(t) for t in tilt) / 4.0,
                 -sum(cost) / 4.0))
        sys.stdout.flush()
    print("")
    print("READ THE TILT COLUMN FIRST. A payment whose SIZE is wrong can be")
    print("re-dosed or combined; a payment whose TILT is wrong cannot be")
    print("fixed by using less of it, because less of it tilts less AND pays")
    print("less in the same proportion. That is what went wrong with the")
    print("Wake-Up recovery, and it is why 'one number' and 'flat effect'")
    print("are not the same claim.")
    print("")
    print("AND A DIAL WHOSE COST IS NEAR ZERO IS NOT A CHEAP PAYMENT, it is")
    print("a dead dial: it cannot pay for anything at any dose. Check the")
    print("size column before reading anything into its tilt, because the")
    print("tilt of a cost that rounds to nothing is noise with a sign.")
    return 0


if __name__ == "__main__":
    _a = sys.argv[1:]
    _seed = SEED
    if "--seed" in _a:
        _i = _a.index("--seed")
        _seed = int(_a[_i + 1])
        del _a[_i:_i + 2]
    sys.exit(main(int(_a[0]) if _a else 4000, _seed))
