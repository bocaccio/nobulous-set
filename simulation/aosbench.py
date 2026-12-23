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
# 1 until 2026-12-20, against aos.FINALE_MISSION_RAISE_CAP = 2. A
# transcription error, not a choice: it made every Overheat rise in this
# harness half what the model charges. Found while aligning the deck.
RAISE_CAP = 2
# THE DIAL THE HEURISTIC BELOW ACTUALLY READS. It is NOT
# aos.FINALE_COMMIT_MARGIN: this file transcribes the turn loop, so the cell
# is copied here. Setting only the aos one on 2026-12-19 changed the ENTRY
# STATES and left the policy under test alone, and the benchmark printed the
# same figures to every digit at both settings - "identical cells are the
# same tell" catching a fourth copy of the cell the other three do not name.
MARGIN = 1.0
# THE WRITE-OFF POLICY, transcribed from aos._triage. Off by default here as
# it is there, so this file keeps measuring the shipped dial until the dial
# changes. The rollout has ALWAYS been able to abandon - mask 0 funds
# nothing - so with this off the two policies differ in their ACTION SETS
# and not only in their choices, and the gap counts that difference.
# THE NINTH MISSION, transcribed from aos.FINALE_NINTH. BASE was a bare
# literal 6 at the pop site in reveal() and nothing compared it against
# aos.FINALE_MISSION_TARGET - the same shape of hole RAISE_CAP sat in for
# this file's whole life. Both are in test_constants now.
BASE = 6
NINTH = "reshuffle"
TRIAGE_MODE = "card"
TRIAGE_BAR = 7.0
TRIAGE_RESERVE = 1
TRIAGE_LATE = 2
DEAR = ("costs2",)

# THE DECK THIS BENCHMARK TESTS. Until 2026-12-20 it was WIDE below: eight
# bare Targets of mean 6.0, from before every Target went up by one, and
# with no card text at all. That mattered more than it looks. The clause set
# was measured on 2026-12-19 to be worth about twelve points of win rate at
# Easy, and what it mostly buys is PROTECTION FROM OVER-FUNDING - Precision
# Extraction and Open Ground are brakes. So a benchmark on bare Targets
# measures the heuristic where its worst habit is unchecked, and its gap to
# a rollout is not the shipped game's gap.
PRINTED = aos.MISSION_DECK_V5
WIDE = (4, 4, 5, 6, 6, 7, 8, 8)      # the legacy arm, kept reproducible

# Every clause the transcribed loop below implements. The deck is checked
# against this, so a clause added to aos.py and not to this file FAILS here
# instead of being silently ignored - which is how WIDE went stale.
IMPLEMENTED = ("cap1", "nopurple", "payload", "nothreat", "noadvance",
               "delay", "repair", "costs2", None)

DECK = [PRINTED]                     # argv[6] "wide" selects the old arm

# The commitment margin this benchmark measures the heuristic at.
# Overridable from argv so the 0.5-to-1.0 comparison can be re-run.
_MARGIN = [1.0]


def deck_pairs():
    """(Target, clause) pairs for the arm under test."""
    d = DECK[0]
    if d is WIDE:
        return tuple((t, None) for t in WIDE)
    for _t, c in d:
        assert c in IMPLEMENTED, "clause %r is not transcribed here" % (c,)
    return tuple(d)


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
                 "deck", "tgts", "claus", "slots")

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
        s.claus = list(self.claus)
        s.slots = self.slots          # static, shared
        return s


def fund_pool(st, clause):
    """The pool the COMMITMENT is sized against. aos.py passes fpool into
    _finale_commit, so the ordering of Assemblies and the EV both see the
    restricted pool, not the whole one."""
    if clause == "nopurple":
        return [c for c in st.pool if c != "purple"]
    return st.pool


def legal(clause, n=3):
    """The assignments the CARD permits, as (mask, funders) pairs.

    cap1 is a rule and not a preference, so it binds the rollout too. In
    aos.py it is a clamp inside _finale_commit because the heuristic is the
    only chooser there; here a second policy enumerates actions and would
    otherwise be allowed to break the card.
    """
    out = []
    for mask in range(1 << n):
        funders = tuple(i for i in range(n) if mask & (1 << i))
        if clause == "cap1" and len(funders) > 1:
            continue
        out.append((mask, funders))
    return out


def triage(st, need, clause=None):
    """Is this mission worth attempting at all? See aos._triage."""
    if TRIAGE_MODE is None:
        return False
    if need <= TRIAGE_BAR:
        return False
    if st.failed >= ALLOWANCE:
        return False
    if TRIAGE_MODE == "cost":
        return True
    if TRIAGE_MODE == "card" and clause in DEAR:
        # The bar is a proxy for "expensive to ATTEMPT" and on this deck it
        # reads as "expensive to LOSE": the dear card carries the highest
        # Target. Measured 2026-12-21, "state" at bar 8 spent 53 of its 58
        # write-offs on it.
        return False
    # aos.py sets _fin_left BEFORE decrementing, so it COUNTS THE MISSION
    # being decided; reveal() has already popped this one, so the +1 is what
    # makes the two agree. An off-by-one here would silently shift the
    # reserve by a whole mission.
    left = len(st.tgts) + 1
    reserve = TRIAGE_RESERVE if left > TRIAGE_LATE else 0
    if ALLOWANCE - (st.failed + 1) < reserve:
        return False
    urgent = any(t[0] >= FUSE - 1 for t in st.threats)
    pressed = st.track >= TRACK - 2
    return bool(urgent or pressed)


def heuristic(st, need, rng, clause=None):
    """The shipped dial: fewest Assemblies whose EV clears need + MARGIN."""
    if triage(st, need, clause):
        return ()
    pool = fund_pool(st, clause)
    order = sorted(range(3), key=lambda i: -len(alloc(st.slots[i], pool)))
    want = need + MARGIN
    hi = 1 if clause == "cap1" else 3
    for k in range(1, hi + 1):
        cand = order[:k]
        sl = [x for i in cand for x in st.slots[i]]
        if ev(sl, pool) >= want:
            return tuple(sorted(cand))
    return tuple(sorted(order[:hi]))


def reveal(st, rng=None):
    """Everything aos.py does BEFORE it asks the policy.

    THE ORDER MATTERS AND IT USED TO BE WRONG HERE. aos.py advances the
    threats, resolves activations and lets the new threat arrive, and only
    then calls _finale_commit - so the commitment is sized against a pool
    that activations have already eaten. This file used to ask the policy
    first and bite afterwards, which handed the heuristic up to BITE dice
    per activation that the model never gives it.

    Returns (need, clause, lost).
    """
    bump = min(st.raises, RAISE_CAP)
    if not st.tgts and NINTH == "reshuffle" and st.deck is not None:
        # See aos.FINALE_NINTH: the discard comes back, so the ninth mission
        # is a real card again. `rng` is optional ONLY because the unit tests
        # below call reveal() on hand-built states that never exhaust the
        # deck; both real call sites pass one, so the shuffle is faithful
        # exactly where it is measured.
        more = list(deck_pairs())
        if rng is not None:
            rng.shuffle(more)
        st.tgts = [t for t, _c in more]
        st.claus = [c for _t, c in more]
    base = st.tgts.pop() if st.tgts else BASE
    clause = st.claus.pop() if st.claus else None
    st.raises = 0
    if clause == "delay":
        # "Set aside on reveal; resolved after the last mission." It goes to
        # the far end of pop(), and this turn faces whatever was next. Its
        # clause does not come back with it.
        if st.tgts:
            st.tgts.insert(0, base)
            st.claus.insert(0, None)
            base = st.tgts.pop()
            clause = st.claus.pop()
        else:
            clause = None              # nothing left to swap with
    if clause == "repair" and st.track > 0:
        st.track -= 1
    if clause == "payload":
        st.track += 1
        if st.track >= TRACK:
            return None, clause, True
    need = base + bump
    if clause != "noadvance":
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
            return None, clause, True
    if clause != "nothreat":
        st.threats += [[0, 0] for _ in range(RATE)]
    return need, clause, False


def resolve(st, funders, need, clause, rng):
    """The rest of the mission, given who funds it. True if the finale is
    lost."""
    if clause == "cap1":
        funders = tuple(funders[:1])
    pool = fund_pool(st, clause)
    fsl = [x for i in funders for x in st.slots[i]]
    hsl = [x for i in range(3) if i not in funders for x in st.slots[i]]
    dice = alloc(fsl, pool)
    rest = list(st.pool)               # the LINE may still use purple
    for c in dice:
        if c in rest:
            rest.remove(c)
    sdice = alloc(hsl, rest)
    got = sum(roll(c, rng) for c in dice)
    spare = sum(roll(c, rng) for c in sdice)
    if got < need:
        st.failed += 1
        if clause == "costs2":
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
        need, clause, lost = reveal(st, rng)
        if lost:
            return False
        funders = policy(st, need, rng, clause)
        if resolve(st, funders, need, clause, rng):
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
    def pick(st, need, rng_, clause=None):
        seeds = ([rng_.getrandbits(32) for _ in range(nroll)] if crn
                 else None)
        base = heuristic(st, need, rng_, clause)
        scores = {}
        for _mask, funders in legal(clause):
            wins = 0
            for j in range(nroll):
                s2 = st.copy()
                r2 = random.Random(seeds[j] if crn
                                   else rng_.getrandbits(32))
                if resolve(s2, funders, need, clause, r2):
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


def test_constants():
    """Every transcribed constant against the dial it copies.

    THIS IS THE GUARD THAT WAS MISSING. RAISE_CAP sat at 1 against
    aos.FINALE_MISSION_RAISE_CAP = 2 for as long as this file has existed,
    halving every Overheat rise here, and nothing compared them. Run it
    AFTER entry_states has configured the module, because the cell under
    test is the configured one and not aos.py's import-time defaults.
    """
    pairs = [("ALLOWANCE", ALLOWANCE, "FINALE_ALLOWANCE"),
             ("FUSE", FUSE, "FINALE_THREAT_FUSE"),
             ("CLEAR", CLEAR, "FINALE_THREAT_CLEAR"),
             ("BITE", BITE, "FINALE_THREAT_BITE"),
             ("RECOVERY", RECOVERY, "FINALE_THREAT_RECOVERY"),
             ("TRACK", TRACK, "FINALE_TRACK"),
             ("RATE", RATE, "FINALE_THREAT_RATE"),
             ("RAISE_CAP", RAISE_CAP, "FINALE_MISSION_RAISE_CAP"),
             ("MARGIN", MARGIN, "FINALE_COMMIT_MARGIN"),
             ("TRIAGE_MODE", TRIAGE_MODE, "FINALE_TRIAGE_MODE"),
             ("TRIAGE_BAR", TRIAGE_BAR, "FINALE_TRIAGE_BAR"),
             ("TRIAGE_RESERVE", TRIAGE_RESERVE, "FINALE_TRIAGE_RESERVE"),
             ("TRIAGE_LATE", TRIAGE_LATE, "FINALE_TRIAGE_LATE"),
             ("DEAR", DEAR, "FINALE_DEAR_CLAUSES"),
             ("BASE", BASE, "FINALE_MISSION_TARGET"),
             ("NINTH", NINTH, "FINALE_NINTH")]
    bad = [(n, mine, d, getattr(aos, d)) for n, mine, d in pairs
           if mine != getattr(aos, d)]
    for n, mine, d, theirs in bad:
        print("  CONSTANT MISMATCH %-10s here %s, aos.%s %s"
              % (n, mine, d, theirs))
    print("  test_constants: %d/%d agree with aos.py"
          % (len(pairs) - len(bad), len(pairs)))
    return not bad


def test_clauses():
    """Does each printed clause ACT in this loop?

    Written as predicates on the functions themselves, not as a count of
    entries in a table: a clause that is dealt and then ignored passes any
    test that only asks whether the deck contains it.
    """
    def st_at(track=0, threats=(), pool=("purple", "green", "green"),
              tgts=(8, 5), claus=(None, None)):
        st = St()
        st.slots = [((3, None),), ((3, None),), ((3, None),)]
        st.pool = list(pool)
        st.spent = []
        st.threats = [list(t) for t in threats]
        st.failed = 0
        st.track = track
        st.raises = 0
        st.deck = []
        st.tgts = list(tgts)
        st.claus = list(claus)
        return st

    checks = []
    # cap1 restricts the ACTION SPACE, for both policies.
    checks.append(("cap1 narrows the actions",
                   len(legal("cap1")) == 4 and len(legal(None)) == 8))
    checks.append(("cap1 clamps the heuristic",
                   len(heuristic(st_at(), 9, random.Random(1), "cap1")) == 1))
    checks.append(("cap1 clamps a policy that ignores it",
                   resolve(st_at(), (0, 1, 2), 99, "cap1",
                           random.Random(1)) is None))
    # nopurple takes the strongest die off the MISSION only.
    checks.append(("nopurple hides purple from the commitment",
                   "purple" not in fund_pool(st_at(), "nopurple")
                   and "purple" in fund_pool(st_at(), None)))
    # payload and repair move the track at reveal, in opposite directions.
    st = st_at(claus=(None, "payload"))
    reveal(st)
    checks.append(("payload advances the track", st.track == 1))
    st = st_at(track=2, claus=(None, "repair"))
    reveal(st)
    checks.append(("repair moves it back", st.track == 1))
    st = st_at(track=0, claus=(None, "repair"))
    reveal(st)
    checks.append(("repair does nothing at zero", st.track == 0))
    # nothreat and noadvance act on the threat list.
    st = st_at(claus=(None, "nothreat"))
    reveal(st)
    checks.append(("nothreat lets none arrive", st.threats == []))
    st = st_at(threats=([0, 0],), claus=(None, "noadvance"))
    reveal(st)
    checks.append(("noadvance holds a standing threat",
                   st.threats[0][0] == 0))
    st = st_at(threats=([0, 0],), claus=(None, None))
    reveal(st)
    checks.append(("and it advances without the clause",
                   any(t[0] == 1 for t in st.threats)))
    # delay faces a different Target and goes to the far end.
    st = st_at(tgts=(8, 5), claus=(None, "delay"))
    need, clause, _ = reveal(st)
    checks.append(("delay faces the next card instead",
                   need == 8 and clause is None and st.tgts == [5]))
    # costs2 spends two of the allowance on a failure.
    st = st_at(pool=(), claus=(None, "costs2"))
    st.failed = 1
    resolve(st, (), 99, "costs2", random.Random(1))
    checks.append(("costs2 spends two", st.failed == 3))
    st = st_at(pool=(), claus=(None, None))
    st.failed = 1
    resolve(st, (), 99, None, random.Random(1))
    checks.append(("and one without it", st.failed == 2))
    # RAISE_CAP is read, and it is the model's.
    st = st_at(claus=(None, None))
    st.raises = 5
    need, _c, _l = reveal(st)
    checks.append(("the Overheat rise caps at the model's value",
                   need == 5 + RAISE_CAP))

    # THE WRITE-OFF POLICY. Predicates on triage() and on the heuristic that
    # calls it, because a dial that is read and then ignored passes any test
    # that only checks the dial's value.
    g = globals()
    keep = (TRIAGE_MODE, TRIAGE_BAR)
    try:
        g["TRIAGE_MODE"] = None
        checks.append(("off, the heuristic funds something",
                       heuristic(st_at(), 9, random.Random(1)) != ()))
        g["TRIAGE_MODE"] = "cost"
        g["TRIAGE_BAR"] = 8.0
        checks.append(("cost abandons above the bar",
                       heuristic(st_at(), 9, random.Random(1)) == ()))
        checks.append(("cost funds at the bar",
                       heuristic(st_at(), 8, random.Random(1)) != ()))
        # The last permitted failure is never spent on purpose.
        st = st_at(); st.failed = ALLOWANCE
        checks.append(("neither mode spends the last failure",
                       heuristic(st, 11, random.Random(1)) != ()))
        g["TRIAGE_MODE"] = "card"
        hotc = st_at(track=0, threats=((FUSE - 1, 0),))
        checks.append(("card abandons a plain mission",
                       heuristic(hotc, 9, random.Random(1), "nothreat") == ()))
        checks.append(("card refuses to abandon the dear one",
                       heuristic(hotc, 9, random.Random(1), "costs2") != ()))
        g["TRIAGE_MODE"] = "state"
        quiet = st_at(track=0, threats=())
        checks.append(("state holds its fire when nothing presses",
                       heuristic(quiet, 9, random.Random(1)) != ()))
        hot = st_at(track=0, threats=((FUSE - 1, 0),))
        checks.append(("state abandons to meet an urgent threat",
                       heuristic(hot, 9, random.Random(1)) == ()))
        pressed = st_at(track=TRACK - 2, threats=())
        checks.append(("state abandons on an advanced payload",
                       heuristic(pressed, 9, random.Random(1)) == ()))
        # THE RESERVE, and the pair differs only in how many missions are
        # left: both press, so a wrong answer here is the reserve and not
        # the urgency gate. The first draft of this pair left the pressure
        # out and failed on the gate while claiming to test the reserve.
        late = st_at(tgts=(), claus=(), track=TRACK - 2)
        late.failed = ALLOWANCE - 1
        checks.append(("state spends the reserve on the last mission",
                       triage(late, 9) is True))
        early = st_at(tgts=(8, 5, 6), claus=(None, None, None),
                      track=TRACK - 2)
        early.failed = ALLOWANCE - 1
        checks.append(("state keeps the reserve while missions remain",
                       triage(early, 9) is False))
    finally:
        g["TRIAGE_MODE"], g["TRIAGE_BAR"] = keep

    for name, ok in checks:
        if not ok:
            print("  CLAUSE CHECK FAILED: %s" % name)
    print("  test_clauses: %d/%d clause predicates hold"
          % (sum(1 for _n, ok in checks if ok), len(checks)))
    return all(ok for _n, ok in checks)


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
                     FINALE_LINE_MODE=None,
                     # FOLLOWS THIS MODULE. Pinned to None until
                     # 2026-12-21, which would have made the write-off
                     # policy measurable in the heuristic and not in the
                     # captured finales - two different games compared
                     # against each other.
                     FINALE_TRIAGE_MODE=TRIAGE_MODE,
                     FINALE_TRIAGE_BAR=TRIAGE_BAR,
                     # FOLLOWS THIS MODULE too, so the captured finales and
                     # the rollout face the same ninth mission.
                     FINALE_NINTH=NINTH,
                     FINALE_TRIAGE_RESERVE=TRIAGE_RESERVE,
                     FINALE_TRIAGE_LATE=TRIAGE_LATE,
                     FINALE_COMMIT_ABSOLUTE=None,
                     FINALE_MISSION_TARGETS=(WIDE if DECK[0] is WIDE
                                             else None),
                     FINALE_MISSION_DECK=(None if DECK[0] is WIDE
                                          else DECK[0])).items():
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
    # Target and clause travel together, so the one shuffle that decides the
    # order decides both - the same construction as aos.py's.
    pairs = list(deck_pairs())
    rng.shuffle(pairs)
    pairs = pairs[:m]
    st.tgts = [t for t, _c in pairs]
    st.claus = [c for _t, c in pairs]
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
        need, clause, lost = reveal(st, rng)
        if lost:
            mark.append(ab)
            return False
        funders = policy(st, need, rng, clause)
        if not funders:
            ab += 1
        if resolve(st, funders, need, clause, rng):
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
    if len(sys.argv) > 6 and sys.argv[6] == "wide":
        DECK[0] = WIDE                 # the legacy arm, for comparison only
    # argv[7] = <mode>@<bar>, e.g. card@7 - the write-off policy. It has to
    # reach BOTH copies for the same reason the margin does.
    if len(sys.argv) > 7 and sys.argv[7] != "none":
        _m, _, _b = sys.argv[7].partition("@")
        globals()["TRIAGE_MODE"] = _m
        if _b:
            globals()["TRIAGE_BAR"] = float(_b)
    # Both copies, or the run measures one margin's entry states against
    # another margin's policy.
    globals()["MARGIN"] = _MARGIN[0]
    print("  MARGIN = %.2f (heuristic and entry states)" % _MARGIN[0])
    print("  TRIAGE = %s bar %.1f" % (TRIAGE_MODE, TRIAGE_BAR))
    print("  DECK   = %s" % ("WIDE, bare Targets (legacy)"
                             if DECK[0] is WIDE else "the printed deck"))
    if mode == "test":
        ok = test_alloc()
        ok = test_clauses() and ok
        ent, real = entry_states(GAMES, (20, 331), aos.TECHS, RUNG)
        # After entry_states, because the cell under test is the configured
        # one and not aos.py's import-time defaults.
        ok = test_constants() and ok
        mine = run_policy(ent, heuristic)
        print("")
        print("test_loop: %d finales captured from aos.py" % len(ent))
        print("  aos.py  whole-game win over those finales  %6.2f%%" % real)
        print("  bench   finale win with the same policy    %6.2f%%"
              % mine["win"])
        print("  bench   failures a finale %.2f, missions %.2f"
              % (mine["fails"], mine["turns"]))
        print("")
        print("  THESE TWO ARE DIRECTLY COMPARABLE, and this is the")
        print("  transcription test. entry_states keeps a game only when")
        print("  aos.py reached the finale, and for such a game the")
        print("  whole-game result IS the finale result - so the two lines")
        print("  are the same quantity measured by two separate loops.")
        print("  gap %+.2f points" % (mine["win"] - real))
        print("")
        print("  (An earlier version of this note said they were NOT the")
        print("  same quantity, because construction losses were in the")
        print("  first. They are not: the hook fires inside the finale.")
        print("  The note was discouraging the one comparison that")
        print("  validates this file.)")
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
        print("  nothing. The dial could not do that until 2026-12-21;")
        print("  with TRIAGE_MODE set it can, and the two policies then")
        print("  differ in their CHOICES and not in what they may do.")
        print("  Finale win here carries about +/-1.0 point at 1461")
        print("  finales, so a cross-loop split under about 2 points is")
        print("  noise: size a policy change on the whole-game sweep,")
        print("  which runs 19200 games a rung, and use this for the bound.")
