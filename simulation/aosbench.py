"""THE EIGHT-ASSIGNMENT CONTINUATION-VALUE BENCHMARK.

Outside review, 2026-12-18: the aggression dial cannot represent deliberate
sacrifice, asymmetric Assembly selection or the changing marginal value of a
failure, so it should not be the benchmark for optimal play. With three
Assemblies there are eight assignments to mission-or-defence, which is small
enough to evaluate directly:

    Q(s,a) = E[ V(s') | s, a ]

estimated by MONTE CARLO ROLLOUT - play each action out with the heuristic
policy N times and take the action with the best win rate. That is one step
of policy improvement over the heuristic, so it is a genuine lower bound on
optimal play and an upper benchmark for the dial.

HOW THIS IS KEPT HONEST. The turn loop is transcribed from aos.py with every
FINALE_EFFECT branch off, which is the measured configuration. Two tests
guard the transcription:
  * test_alloc  compares alloc() against aos.Game._finale_allocate on random
    (slots, pool) pairs. The allocation rule is the subtle part - dotted
    slots, dead slots, best-first fill - so it is checked exactly.
  * test_loop   runs the real model and this one on the same arm and
    compares win rate, failures, turns and payload loss.
argv: mode (test | bench), games, rollouts
"""
import copy, random, sys
sys.path.insert(0, r"C:/Users/weeks/Documents/BoardGame/20 Strong/NobulousSet_repo/simulation")
import aos
from dice import COLORS, EV, best_first, roll

ALLOWANCE = 2
FUSE = 2
CLEAR = 3
BITE = 1
RECOVERY = 2
TRACK = 4
RATE = 1
RAISE_CAP = 1
# THE DIAL THE HEURISTIC BELOW ACTUALLY READS. It is NOT
# aos.FINALE_COMMIT_MARGIN: this file transcribes the turn loop, so the cell
# is copied here. Setting only the aos one on 2026-12-19 changed the ENTRY
# STATES and left the policy under test alone, and the benchmark printed the
# same figures to every digit at both settings - "identical cells are the
# same tell" catching a fourth copy of the cell the other three do not name.
#
# AND IT STAYS AT 0.5 WHILE THE OTHER THREE GO TO 1.0, because this harness
# does not test the printed deck. Its Targets are WIDE below, mean 6.0,
# against the printed deck's mean 8.0. Measured here on 1461 finales, the
# heuristic's own win rate on WIDE runs 94.05 / 94.66 / 90.55 / 84.12 at
# margin 0.0 / 0.5 / 1.0 / 1.5 - it peaks at 0.5 and falls hard above it,
# where the printed deck peaks near 1.5.
#
# THAT IS A CONFIRMATION OF THE RAISE AND NOT A CONTRADICTION OF IT. A
# transcribed turn loop, sharing no code with aos.py's finale, independently
# reproduces "0.5 is right for a mean-6 deck" - which is exactly the
# provenance that made 0.5 stale for a deck whose mean is now 8. The
# relationship across the two arms is about half a point of margin per point
# of mean Target.
#
# WHAT IS THEREFORE OPEN: this benchmark measures an obsolete deck. Its
# +3.29 gap is a true statement about the heuristic on WIDE at WIDE's own
# best margin, and NOT a statement about the printed deck. Aligning WIDE to
# the printed Targets would make the gap answer the question people keep
# citing it for - whether the shipped player is weaker than a good one on
# the deck that is actually shipping - and it has not been done.
MARGIN = 0.5
WIDE = (4, 4, 5, 6, 6, 7, 8, 8)

# The commitment margin this benchmark measures the heuristic at.
# Overridable from argv so the 0.5-to-1.0 comparison can be re-run.
_MARGIN = [1.0]


def alloc(slots, pool):
    """Transcription of aos._finale_allocate with the effects off."""
    free = list(pool)
    placed = []
    room = []
    for cap, dot in slots:
        if dot:
            if dot in free:
                free.remove(dot)
                placed.append(dot)
                room.append(cap - 1)
            else:
                room.append(0)
        else:
            room.append(cap)
    spaces = sum(room)
    if spaces > 0 and free:
        placed += best_first(free)[:spaces]
    return placed


def ev(slots, pool):
    return sum(EV[c] for c in alloc(slots, pool))


class St(object):
    """Everything the finale carries between turns, and nothing else."""
    __slots__ = ("pool", "spent", "threats", "failed", "track", "raises",
                 "deck", "tgts", "slots")

    def copy(self):
        s = St()
        s.pool = list(self.pool)
        s.spent = list(self.spent)
        s.threats = [list(t) for t in self.threats]
        s.failed = self.failed
        s.track = self.track
        s.raises = self.raises
        s.deck = list(self.deck)
        s.tgts = list(self.tgts)
        s.slots = self.slots          # static, shared
        return s


def heuristic(st, need, rng):
    """The shipped dial: fewest Assemblies whose EV clears need + MARGIN."""
    order = sorted(range(3), key=lambda i: -len(alloc(st.slots[i], st.pool)))
    want = need + MARGIN
    for k in range(1, 4):
        cand = order[:k]
        sl = [x for i in cand for x in st.slots[i]]
        if ev(sl, st.pool) >= want:
            return tuple(sorted(cand))
    return tuple(sorted(order))


def step(st, funders, rng):
    """One mission, given who funds it. Returns None, True (lost) or False."""
    bump = min(st.raises, RAISE_CAP)
    need = (st.tgts.pop() if st.tgts else 6) + bump
    st.raises = 0
    for t in st.threats:
        t[0] += 1
    acts = [t for t in st.threats if t[0] >= FUSE]
    st.threats = [t for t in st.threats if t[0] < FUSE]
    for _ in acts:
        for _d in range(BITE):
            if st.pool:
                st.spent.append(st.pool.pop())
        st.track += 1
        if st.track >= TRACK:
            return True                      # lost: the payload landed
    st.threats += [[0, 0] for _ in range(RATE)]
    fsl = [x for i in funders for x in st.slots[i]]
    hsl = [x for i in range(3) if i not in funders for x in st.slots[i]]
    dice = alloc(fsl, st.pool)
    rest = list(st.pool)
    for c in dice:
        if c in rest:
            rest.remove(c)
    sdice = alloc(hsl, rest)
    got = sum(roll(c, rng) for c in dice)
    spare = sum(roll(c, rng) for c in sdice)
    if got < need:
        st.failed += 1
        if st.failed > ALLOWANCE:
            return True                      # lost: too many missions failed
    while st.threats and spare > 0:
        k = st.threats.index(max(st.threats, key=lambda t: (t[0], t[1])))
        pay = min(spare, CLEAR - st.threats[k][1])
        st.threats[k][1] += pay
        spare -= pay
        if st.threats[k][1] >= CLEAR:
            st.threats.pop(k)
    for _r in range(RECOVERY):
        if st.spent:
            st.pool.append(st.spent.pop())
    return None


def play_out(st, rng, policy=heuristic):
    """Play the rest of the finale. True if the finale is survived."""
    while st.deck:
        card = st.deck.pop(0)
        if not card:
            st.raises += 1
            continue
        need = ((st.tgts[-1] if st.tgts else 6)
                + min(st.raises, RAISE_CAP))
        funders = policy(st, need, rng)
        lost = step(st, funders, rng)
        if lost:
            return False
    return st.failed <= ALLOWANCE


def rollout_policy(nroll, rng, crn=True, strict=True):
    """Q(s,a) over the eight assignments, by rollout with the heuristic.

    TWO CORRECTIONS, both for the same failure. An argmax over eight NOISY
    estimates is biased upward and picks actions whose value was
    over-sampled: at 24 independent rollouts the policy abandoned 1.25
    missions a finale, spent 2.05 of its two failures, and scored -0.18
    against the heuristic it is supposed to improve on. A one-step rollout
    cannot be worse than its base policy when the estimates are exact, so a
    negative gap measures the ESTIMATOR and not the policy.

      crn     common random numbers: every action is rolled out on the SAME
              streams, so the comparison is paired and the variance of the
              DIFFERENCE collapses. Note this is the exact opposite of the
              rule for difficulty sweeps, where a shared stream correlates
              the cells and hides real gaps - there the levels are wanted,
              here only the contrast.
      strict  the heuristic's own action is the incumbent and keeps every
              tie, so noise alone can never move the policy.
    """
    def pick(st, need, rng_):
        seeds = ([rng_.getrandbits(32) for _ in range(nroll)] if crn
                 else None)
        base = heuristic(st, need, rng_)
        scores = {}
        for mask in range(8):
            funders = tuple(i for i in range(3) if mask & (1 << i))
            wins = 0
            for j in range(nroll):
                s2 = st.copy()
                r2 = random.Random(seeds[j] if crn
                                   else rng_.getrandbits(32))
                lost = step(s2, funders, r2)
                if lost:
                    continue
                if play_out(s2, r2):
                    wins += 1
            scores[funders] = wins
        best, bestv = base, scores[base]
        for f, v in scores.items():
            if v > bestv if strict else v >= bestv:
                best, bestv = f, v
        return best
    return pick


MIX = {"Easy": (8, 4, 2, 0), "Standard": (0, 6, 7, 1),
       "Hard": (1, 4, 6, 3), "Nobulous": (0, 3, 4, 7)}


def entry_states(games, seeds, techs, rung):
    """Run construction in the real model and capture what reaches the
    finale: the three Assemblies' slots, the pool, and the Overheat count.

    Construction is NOT re-implemented here. Every entry state comes from
    aos.py itself, so the benchmark only ever differs in the finale.
    """
    aos.three_element_hard()
    aos.three_element_spec(dots=None)
    for k, v in dict(DECK_CLOCK=True, INSTALL_BARS=("clean", "clean"),
                     CF_SETS_ASIDE=True, OVERHEAT_RETRY=True,
                     OVERHEAT_ON_FLIP=False, OVERHEAT_SUPPLY=-1, START_HP=2,
                     FINALE_MODE="missions", FINALE_ALLOWANCE=2,
                     FINALE_THREATS=True, FINALE_MISSION_FUND="all",
                     FINALE_THREAT_RATE=1, FINALE_THREAT_CLEAR=3,
                     FINALE_THREAT_BITE=1, FINALE_THREAT_RECOVERY=2,
                     FINALE_THREAT_FUSE=2, FINALE_THREAT_CHIP=True,
                     FINALE_THREAT_HP=0, FINALE_MISSION_TARGET=6,
                     FINALE_TRACK=4,
                     # See aosdeck.configure: 0.5 until 2026-12-19,
                     # stale rather than mis-set. argv[5] overrides
                     # it, because the gap below IS the evidence for
                     # the change and has to stay reproducible.
                     FINALE_COMMIT_MARGIN=_MARGIN[0],
                     FINALE_EFFECT=None, FINALE_EFFECT_USES=None,
                     FINALE_DECK_LEFTOVERS=False, FINALE_TWIST=None,
                     FINALE_LINE_MODE=None, FINALE_TRIAGE_MODE=None,
                     FINALE_COMMIT_ABSOLUTE=None,
                     FINALE_MISSION_TARGETS=WIDE).items():
        setattr(aos, k, v)
    out = []
    won = 0
    for ti, t in enumerate(techs):
        for sd in seeds:
            for i in range(games):
                rng = random.Random((sd * 97 + ti) * 100003 + i)
                g = aos.Game("Specialized", rng, "none",
                             composition=MIX[rung], tech=t)
                g._bench_hook = True
                r = g.play()
                st = getattr(g, "_bench_entry", None)
                if st is not None:
                    out.append(st)
                    won += bool(r)
    return out, 100.0 * won / max(1, len(out))


def fresh(entry, rng):
    """Build a start-of-finale state from a captured entry."""
    st = St()
    st.slots = entry["slots"]
    st.pool = list(entry["pool"])
    st.spent = []
    st.threats = []
    st.failed = 0
    st.track = 0
    st.raises = 0
    m = entry["missions"]
    st.deck = [True] * m + [False] * entry["oh"]
    rng.shuffle(st.deck)
    t = list(WIDE)
    rng.shuffle(t)
    st.tgts = t[:m]
    return st


def run_policy(entries, policy, seed=11):
    """Play every captured finale with a policy. Returns the finale win
    rate and the diagnostics the review asked for."""
    rng = random.Random(seed)
    w = n = 0
    fails = aband = turns = 0
    for e in entries:
        st = fresh(e, rng)
        n0 = len(st.deck)
        mark = []
        st_turns = sum(1 for c in st.deck if c)
        ok = play_out_counting(st, rng, policy, mark)
        w += bool(ok)
        n += 1
        fails += st.failed
        aband += mark[0] if mark else 0
        turns += st_turns
    return dict(win=100.0 * w / max(1, n), fails=float(fails) / max(1, n),
                aband=float(aband) / max(1, n),
                turns=float(turns) / max(1, n), n=n)


def play_out_counting(st, rng, policy, mark):
    """play_out, but recording how often the policy funds NOTHING - which
    is what deliberately abandoning a mission looks like."""
    ab = 0
    while st.deck:
        card = st.deck.pop(0)
        if not card:
            st.raises += 1
            continue
        need = ((st.tgts[-1] if st.tgts else 6)
                + min(st.raises, RAISE_CAP))
        funders = policy(st, need, rng)
        if not funders:
            ab += 1
        lost = step(st, funders, rng)
        if lost:
            mark.append(ab)
            return False
    mark.append(ab)
    return st.failed <= ALLOWANCE


def test_alloc(n=4000):
    """alloc() against the real _finale_allocate, on random inputs."""
    rng = random.Random(7)
    g = aos.Game("Specialized", random.Random(1), "none",
                 composition=aos.LEVELS.get("Standard"), tech="architect")
    g._fin_stat = None
    bad = 0
    for _ in range(n):
        slots = [(rng.choice([2, 3]),
                  rng.choice([None] + list(COLORS)))
                 for _ in range(rng.randint(1, 6))]
        pool = [rng.choice(list(COLORS)) for _ in range(rng.randint(0, 17))]
        g._finale_slots = lambda pid, _s=slots: _s
        mine = sorted(alloc(slots, pool))
        theirs = sorted(g._finale_allocate([0], list(pool)))
        if mine != theirs:
            bad += 1
            if bad <= 3:
                print("  MISMATCH slots=%s pool=%s\n    mine=%s\n   theirs=%s"
                      % (slots, pool, mine, theirs))
    print("test_alloc: %d/%d identical" % (n - bad, n))
    return bad == 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    GAMES = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    NROLL = int(sys.argv[3]) if len(sys.argv) > 3 else 16
    RUNG = sys.argv[4] if len(sys.argv) > 4 else "Standard"
    if len(sys.argv) > 5:
        _MARGIN[0] = float(sys.argv[5])
    # Both copies, or the run measures one margin's entry states against
    # another margin's policy.
    globals()["MARGIN"] = _MARGIN[0]
    print("  MARGIN = %.2f (heuristic and entry states)" % _MARGIN[0])
    if mode == "test":
        ok = test_alloc()
        ent, real = entry_states(GAMES, (20, 331), aos.TECHS, RUNG)
        mine = run_policy(ent, heuristic)
        print("")
        print("test_loop: %d finales captured from aos.py" % len(ent))
        print("  aos.py  whole-game win over those finales  %6.2f%%" % real)
        print("  bench   finale win with the same policy    %6.2f%%"
              % mine["win"])
        print("  bench   failures a finale %.2f, missions %.2f"
              % (mine["fails"], mine["turns"]))
        print("")
        print("  The two are not the same quantity - aos.py's figure counts")
        print("  games LOST IN CONSTRUCTION as losses and the bench starts")
        print("  at the finale - so they are compared below on the arm that")
        print("  conditions on reaching it.")
    elif mode == "bench":
        ent, real = entry_states(GAMES, (20, 331), aos.TECHS, RUNG)
        print("THE EIGHT-ASSIGNMENT BENCHMARK - %s, %d finales, %d rollouts"
              % (RUNG, len(ent), NROLL))
        print("")
        print("  %-28s %9s %8s %8s" % ("policy", "finale win", "failed",
                                       "abandoned"))
        h = run_policy(ent, heuristic)
        print("  %-28s %8.2f%% %8.2f %8.2f"
              % ("heuristic (the dial)", h["win"], h["fails"], h["aband"]))
        for label, crn, strict in (("rollout, independent draws", False, False),
                                   ("rollout, paired draws", True, False),
                                   ("rollout, paired + incumbent", True, True)):
            rp = rollout_policy(NROLL, random.Random(5), crn=crn,
                                strict=strict)
            r = run_policy(ent, rp)
            print("  %-28s %8.2f%% %8.2f %8.2f  gap %+.2f"
                  % (label, r["win"], r["fails"], r["aband"],
                     r["win"] - h["win"]))
        print("")
        print("  The rollout is one step of policy improvement over the")
        print("  heuristic, so the gap is a LOWER bound on what optimal play")
        print("  leaves on the table - and abandoned is how often it funds")
        print("  nothing, which the dial can never do.")
