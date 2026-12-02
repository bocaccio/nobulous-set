"""THE PROTOTYRANT HERO'S LADDER, re-derived from the module's own dial.

    python bathero.py             # 20,000 games a cell, the published sample
    python bathero.py 2000        # a smoke run; the asserts stand down

This is batrev.HERO_PROVENANCE's script. Every figure the R37 and R38
blocks publish about the hero is re-measured here and ASSERTED against what
those comments claim, so a comment cannot go stale quietly: re-run this and
it fails rather than drifting. peg.provenance() holds the three family
ladders the same way and for the same reason.

WHY IT EXISTS AT ALL. The hero was a harness monkeypatch of choose_rat,
may_use_red and start_battle plus four dial assignments, re-typed in every
scratch script that measured it, and PROTO_FACE was the only part of it
inside batrev. So nothing in the repository could hold the placement to
anything, and nothing could reproduce it without the scratch file.
PROTO_HERO is now a module dial; this file proves the dial IS the harness.

FOUR SECTIONS, AND THEY ARE NOT THE SAME MEASUREMENT

  1  THE PLACEMENT, at the hero as it now ships - Wake-Up recovery 3. The
     mean of the four faces is the row BAT is placed on, because every
     composition gets a face and which one is READ OFF the Rats' A/B sides.
  2  THE LIFT THE PAYMENT ANSWERED, at Wake-Up 4. The faces were measured
     BEFORE the recovery was paid down, and that measurement is what said
     the error was a LEVEL one - the mean lift flat across the four rungs -
     and so that the per-rung Specimen table was the wrong instrument.
     Section 1 cannot show it, because by then the payment has been made.
  3  THE SAME LIFT AT THE SHIPPED SETTING, which is NOT the same number,
     because the faces and the Wake-Up recovery are paid in the same
     currency and interact. No direction is claimed here; the table says
     which way and by how much. It is not a contradiction either way: the
     placement in section 1 was measured directly, never predicted from a
     lift.
  4  THE INERT GUARD. may_use_red's in_battle guard is asserted to change
     nothing, exactly rather than within the noise - see R38.

READ THE SPREADS CAUTIOUSLY. One cell at 20,000 games carries 0.63 of a
point; a difference of two cells carries 0.89, so the max-minus-min of four
PERFECTLY FLAT lift estimates runs to 2.6 about a fifth of the time. A
four-rung spread near 2 is not evidence of a slope. Averaging the four
faces drops a cell to about 0.45, which is why the mean row is the one the
level-versus-shape question was answered on.
"""
import random
import sys

import batrev
import peg

SEED = 20
TOL = 0.05                 # the comments print one decimal, so this is exact
TOL_ROUND = 0.15           # ...except a lift, which is a rounded difference

# Section 1. The hero as it ships: PROTO_HERO's own dials, Wake-Up 3.
PLACED = {
    None: (70.0, 52.4, 36.7, 17.2),
    "PH1": (75.2, 52.2, 37.6, 18.2),
    "PH2": (72.5, 52.9, 40.4, 21.1),
    "PH3": (73.8, 52.8, 39.5, 18.6),
    "PH4": (73.2, 53.2, 39.6, 19.2),
}
PLACED_MEAN = (73.7, 52.8, 39.3, 19.3)

# Section 2. Wake-Up 4, where the faces were measured. None means the R37
# block does not print that cell, so there is nothing to hold it to - the
# figures it DOES print are the no-face control, PH1 in full, the whole
# Nobulous column, and PH2's and PH4's Standard through their lifts.
PRE_PAYMENT = {
    None: (72.5, 53.1, 38.6, 20.9),
    "PH1": (76.6, 54.7, 41.9, 22.5),
    "PH2": (None, 56.4, None, 25.5),
    "PH3": (None, None, None, 23.2),
    "PH4": (None, 55.9, None, 23.8),
}
PRE_PAYMENT_MEAN = (75.8, 55.7, 42.0, 23.8)
PRE_PAYMENT_MEAN_LIFT = (3.4, 2.6, 3.4, 2.9)
# What the Wake-Up recovery cost to pay for the faces, 4 -> 3, on the row
# that matters. It is the difference of the two mean rows above and below,
# so it is arithmetic on measured figures and not a measurement of its own -
# but it is the reason the placement's shape is worse than the lift's.
PAYMENT_COST = (-2.1, -2.9, -2.7, -4.5)


def unguarded_red(self, rat):
    """may_use_red exactly as the harness patched it: no in_battle guard.

    The shipped dial guards the seating on in_battle. Both call sites -
    best_commit and battle_round - are battle code, so the guard cannot
    matter, and section 4 asserts that rather than asserting it in prose.
    The day a lab-phase call site appears, this stops agreeing.
    """
    if (self.exposed is not None
            and self.exposed.name == batrev.MOD_NO_RED):
        return False
    if batrev.PROTO_HERO:
        return (batrev.RED_IN_BATTLE and not self.red_aside
                and self.red.zone == "available")
    return (batrev.RED_IN_BATTLE and self.red_holder is rat
            and not self.red_aside and self.red.zone == "available")


def ladder(face, games, wakeup=None, red=None):
    """One four-rung ladder through the module dial, nothing else patched."""
    was = (batrev.PROTO_FACE, batrev.PROTO_HERO,
           batrev.PROTO_HERO_OPENING_RECOVERY, batrev.Game.may_use_red)
    batrev.PROTO_HERO = True
    batrev.PROTO_FACE = face
    if wakeup is not None:
        batrev.PROTO_HERO_OPENING_RECOVERY = wakeup
    if red is not None:
        batrev.Game.may_use_red = red
    try:
        out = []
        for lvl in peg.LEVELS:
            rng, nml = random.Random(SEED), []
            for _ in range(games):
                g = batrev.Game(lvl, rng)
                res = g.play()
                if not g.early_wake:
                    nml.append((g.gate["graft_value"], res == "win"))
            out.append(batrev.thirds_of(nml)[2])
        return tuple(out)
    finally:
        (batrev.PROTO_FACE, batrev.PROTO_HERO,
         batrev.PROTO_HERO_OPENING_RECOVERY,
         batrev.Game.may_use_red) = was


def row(label, figs):
    offs = [figs[i] - peg.HOUSE[l] for i, l in enumerate(peg.LEVELS)]
    print("  %-26s %s  %5.1f %6.1f"
          % (label,
             " ".join("%6.1f%%%+6.1f" % (figs[i], offs[i]) for i in range(4)),
             sum(abs(o) for o in offs) / 4.0, peg.shape_error(figs)))
    sys.stdout.flush()


def lift_row(label, lifts):
    print("  %-26s %s %8.1f"
          % (label, " ".join("%+13.1f" % x for x in lifts),
             max(lifts) - min(lifts)))
    sys.stdout.flush()


def head(title):
    hdr = ("  %-26s %s  %5s %6s"
           % (title, " ".join("%13s" % l for l in peg.LEVELS),
              "|off|", "shape"))
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    return hdr


def check(label, got, want, strict, tol=TOL):
    """Hold a comment to its figures - but only at the published sample."""
    if not strict:
        return
    bad = [(peg.LEVELS[i], want[i], got[i]) for i in range(4)
           if want[i] is not None and abs(got[i] - want[i]) > tol]
    assert not bad, (
        "%s does not reproduce what the module claims: %s"
        % (label, "; ".join("%s wants %.1f, got %.1f" % b for b in bad)))


def mean_of(table):
    return tuple(sum(table[f][i] for f in batrev.PROTO_FACES) / 4.0
                 for i in range(4))


def main(games=20000):
    strict = games >= 20000
    print(__doc__.strip())
    print("")
    print("%d games a cell, seed %d, great third on the normal wake."
          % (games, SEED))
    print("PROTO_HERO's dials: REC %d, cap floor %d, Wake-Up recovery %d,"
          % (batrev.PROTO_HERO_REC, batrev.PROTO_HERO_CAP_FLOOR,
             batrev.PROTO_HERO_OPENING_RECOVERY))
    print("Specimens %s, pass bonus %d - so a recovery pass pays %d."
          % (" / ".join("%d" % batrev.PROTO_HERO_SPECIMENS_IN_POOL[l]
                        for l in peg.LEVELS),
             batrev.PASS_RECOVERY_BONUS,
             batrev.PROTO_HERO_REC + batrev.PASS_RECOVERY_BONUS))
    print("peg.HOUSE = %s, BAT's great third - peg.py owns it."
          % " / ".join("%.1f" % peg.HOUSE[l] for l in peg.LEVELS))
    if not strict:
        print("")
        print("SMOKE RUN: the reproduction asserts stand down below 20,000")
        print("games a cell, because the published figures are that sample.")
        print("Section 4 still asserts, because its claim is an EQUALITY")
        print("and not a measurement.")
    print("")

    # ---------------------------------------------------------- section 1
    print("1. THE PLACEMENT, at PROTO_HERO as it ships.")
    print("")
    head("arm")
    now = {}
    for face in (None,) + batrev.PROTO_FACES:
        now[face] = figs = ladder(face, games)
        row(face or "no face (hero baseline)", figs)
        check(face or "no face", figs, PLACED[face], strict)
    mean = mean_of(now)
    print("")
    row("mean of the four faces", mean)
    check("the mean row", mean, PLACED_MEAN, strict)
    print("  %-26s band at Standard: %s;  over budget: %s"
          % ("", peg.in_band(mean[1]),
             ", ".join("step %d by %.1f" % (i + 1, x)
                       for i, x in peg.over_budget(mean))
             or "none - on the shape floor"))
    print("")
    print("Easy runs generous and Nobulous harsh, and that residual is a")
    print("SHAPE error - which is what the Specimen table is for. R37 says")
    print("why it is not closable with the dials BAT has: on the hero the")
    print("dial reads -1.7 / -1.3 / -0.8 across 5->6->7->8, so Easy at 7 is")
    print("past its useful part, and Nobulous 8 -> 7 reads +0.3, dead, and")
    print("backwards besides - a Specimen count that FALLS as difficulty")
    print("RISES reads wrong on a printed table however it measures.")
    print("")

    # ---------------------------------------------------------- section 2
    print("2. THE LIFT THE PAYMENT ANSWERED, at Wake-Up 4 - the hero as it")
    print("   stood BEFORE the faces were paid for. This is the measurement")
    print("   that decided which dial pays, and section 1 cannot show it.")
    print("")
    head("arm (Wake-Up 4)")
    pre = {}
    for face in (None,) + batrev.PROTO_FACES:
        pre[face] = figs = ladder(face, games, wakeup=4)
        row(face or "no face (hero baseline)", figs)
        check("%s at Wake-Up 4" % (face or "no face"), figs,
              PRE_PAYMENT[face], strict)
    pre_mean = mean_of(pre)
    print("")
    row("mean of the four faces", pre_mean)
    check("the mean row at Wake-Up 4", pre_mean, PRE_PAYMENT_MEAN, strict)
    print("")
    print("  %-26s %s %8s"
          % ("the lift each face buys", " ".join("%13s" % l
                                                for l in peg.LEVELS),
             "spread"))
    for face in batrev.PROTO_FACES:
        lift_row(face, [pre[face][i] - pre[None][i] for i in range(4)])
    pre_lift = [pre_mean[i] - pre[None][i] for i in range(4)]
    print("")
    lift_row("mean lift", pre_lift)
    check("the mean lift", pre_lift, PRE_PAYMENT_MEAN_LIFT, strict,
          tol=TOL_ROUND)
    print("")
    print("THAT IS THE WHOLE ARGUMENT FOR THE WAKE-UP AND AGAINST THE")
    print("SPECIMEN TABLE. A spread of %.1f across four AVERAGED cells, each"
          % (max(pre_lift) - min(pre_lift)))
    print("carrying about 0.45 of a point, is a LEVEL error - and a level")
    print("error wants one number, not BAT's only per-rung dial. Do not read")
    print("a slope off the four per-face rows above it: each of those is a")
    print("difference of two single cells, so it carries 0.89, and four")
    print("perfectly flat estimates spread 2.6 a fifth of the time.")
    print("")

    # ---------------------------------------------------------- section 3
    print("3. THE SAME LIFT AT THE SHIPPED SETTING, which is not the same.")
    print("")
    print("  %-26s %s %8s"
          % ("arm", " ".join("%13s" % l for l in peg.LEVELS), "spread"))
    lift_row("mean lift, Wake-Up 4", pre_lift)
    post_lift = [mean[i] - now[None][i] for i in range(4)]
    lift_row("mean lift, Wake-Up 3", post_lift)
    lift_row("difference",
             [post_lift[i] - pre_lift[i] for i in range(4)])
    print("")
    big = max(range(4), key=lambda i: abs(post_lift[i] - pre_lift[i]))
    print("THE TWO ROWS ARE NOT THE SAME MEASUREMENT, and the difference is")
    print("biggest at %s, %+.1f. That is what paying for dice with dice"
          % (peg.LEVELS[big], post_lift[big] - pre_lift[big]))
    print("looks like: the faces and the Wake-Up recovery are the same")
    print("currency, so what one is worth depends on how much of the other")
    print("the Rats already have. Each row carries about 0.63 of a point and")
    print("their difference about 0.89, so read nothing below that.")
    print("")
    print("IT IS NOT A REASON TO DOUBT SECTION 1 - that row was measured at")
    print("the shipped setting directly and never predicted from a lift. It")
    print("IS a reason never to place a ladder by adding a lift to a")
    print("baseline, which is the arithmetic this table refutes.")
    print("")
    print("AND THE PRICE OF THE PAYMENT, which is the same two mean rows")
    print("subtracted the other way round - what Wake-Up 4 -> 3 cost.")
    print("")
    print("  %-26s %s %8s"
          % ("arm", " ".join("%13s" % l for l in peg.LEVELS), "spread"))
    cost = [mean[i] - pre_mean[i] for i in range(4)]
    lift_row("Wake-Up 4 -> 3", cost)
    check("the payment's cost", cost, PAYMENT_COST, strict, tol=TOL_ROUND)
    print("")
    print("THE PAYMENT IS ONE NUMBER AND ITS EFFECT IS NOT FLAT: spread %.1f,"
          % (max(cost) - min(cost)))
    print("steepest at Nobulous, which is the rung already running harsh. So")
    print("THE PLACEMENT'S RESIDUAL TILT IS THE PAYMENT'S AND NOT THE FACES'.")
    print("The faces at Wake-Up 4 are the best-SHAPED arm in this file -")
    print("shape %.1f, better than the no-face baseline's %.1f - and simply"
          % (peg.shape_error(pre_mean), peg.shape_error(
              tuple(pre[None][i] for i in range(4)))))
    print("%.1f points too high everywhere; paying that down with the only"
          % (sum(pre_mean[i] - peg.HOUSE[l]
                 for i, l in enumerate(peg.LEVELS)) / 4.0))
    print("dial that HAS four points in it traded shape %.1f for shape %.1f."
          % (peg.shape_error(pre_mean), peg.shape_error(mean)))
    print("")
    print("THAT IS NOT AN ARGUMENT FOR A FINER DIAL, because there is not")
    print("one. Eight Specimen cards exist and the table is already 7/7/7/8,")
    print("so the whole remaining range is 8/8/8/8 - worth about -0.8 at")
    print("three rungs and nothing at the fourth, against the 4.2 that needs")
    print("paying, and it would ADD tilt at the end that cannot move. Every")
    print("coarser dial moves 8 to 27 points a step. The tilt is the price of")
    print("the only instrument with the range, and it is recorded rather than")
    print("closed.")
    print("")

    # ---------------------------------------------------------- section 4
    small = min(games, 2000)
    print("4. THE INERT GUARD, at %d games a cell. may_use_red guards the"
          % small)
    print("   seating on in_battle; both call sites are battle code, so the")
    print("   guard cannot matter. This asserts it EXACTLY, which a priced")
    print("   difference could never do.")
    print("")
    print("  %-26s %s" % ("face", " ".join("%13s" % l for l in peg.LEVELS)))
    worst = 0.0
    for face in batrev.PROTO_FACES:
        a = ladder(face, small)
        b = ladder(face, small, red=unguarded_red)
        d = [b[i] - a[i] for i in range(4)]
        worst = max(worst, max(abs(x) for x in d))
        print("  %-26s %s" % (face, " ".join("%+13.1f" % x for x in d)))
        sys.stdout.flush()
        assert not any(d), (
            "dropping may_use_red's in_battle guard moved %s: %s - a "
            "lab-phase call site has appeared, so R38's claim that the "
            "guard is inert is no longer true and the R37 figures were "
            "measured through the wider rule" % (face, d))
    print("")
    print("Sixteen cells, every one exactly 0.0. The guard is documentation")
    print("that the model enforces, which is the only kind worth writing.")
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 20000))
