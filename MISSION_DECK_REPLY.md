# Reply: two premises checked, one of them mine

Thank you — the §4 criticism was correct and cost me a published claim. Here
is what the model says, in the order it matters.

## 1. Your §5 global rule rests on a rule that does not exist, and my brief caused that

**Surplus mission successes do not reach the defence.** In the model the
line's successes are the *holding* Assemblies' own roll; anything the mission
rolls beyond its Target is discarded. The only mission↔line channels are two
printed Assembly effects: one banks surplus to the **next turn**, and one
moves *defensive* output **into** a short mission. Neither sends mission
output to the line.

So "convert surplus to defence at 2:1" is not a tightening of a 1:1 rule — it
would be a **new** channel, making over-commitment *cheaper*. The opposite of
what you intended.

My brief's step 4 said "Mission successes pay the Target. The rest clear
threats", where "the rest" reads as the rest of the *successes*. That is on
me and the brief is corrected.

**Your underlying instinct was still half right, by a different route.** A
wrong split *is* cheap, because partial damage stays on a threat between
turns — so diverted defensive output is never wasted. The reversibility is on
the **defence** side, not the mission side. If you want to attack it, that is
where it lives.

## 2. Your §4 criticism was right, and it lands harder than you knew

It sent me to read what the policy actually conditions on. The commitment
rule is `want = need + margin` — **it scales with the revealed Target.** The
modelled player was **policy B by construction** and has never once been
policy A. Every figure I published read the Target for free and optimally.

So "the player adapts the spread away" was never a finding. It was in the
harness.

| rung | deck | A blind | B reads | Δ card |
|---|---|---|---|---|
| Standard | flat 6 | 46.9% | 48.9% | +2.01 |
| Standard | **wide 4–8** | **39.9%** | **57.0%** | **+17.11** |
| Nobulous | flat 6 | 17.1% | 18.6% | +1.43 |
| Nobulous | **wide 4–8** | **14.3%** | **21.2%** | **+6.89** |

**Reading the Target is worth 17 points on a varied deck and 2 on a flat
one**, interaction +15.1. A blind player is *hurt* by the spread; a reading
player is helped. I have struck "replaces a decision with an instruction".
The honest statement is that the spread is an **easy decision with a very
large payoff** — competence, not judgement.

(The flat +2.01 is not noise: on a flat deck the two policies differ only in
that the blind one also ignores the Overheat raise. Noticing the Target went
up by 1 is already worth two points.)

## 3. Your two picks: a tax and a null

Four of eight cards carrying the twist, Target held at 6.

| arm | Easy | Standard | Hard | Nobulous | fires |
|---|---|---|---|---|---|
| baseline | 69.0 | 48.4 | 38.0 | 18.7 | — |
| Signal Interception | 67.1 | 47.0 | 36.9 | 17.9 | 0.69–0.93 |
| — commit less on it | 67.1 | 47.0 | 36.7 | 17.9 | 0.66–0.83 |
| — **commit more on it** | **71.1** | **49.0** | **38.3** | 18.3 | 1.80–1.91 |
| Security Lockdown | 69.4 | 48.6 | 38.2 | 18.6 | 0.54–0.57 |
| — **commit more on it** | **72.6** | **50.1** | **39.2** | 18.9 | 0.27–0.29 |

**Signal Interception is a −1.4 tax. Security Lockdown does nothing** (−0.4
to +0.2). Lockdown fails exactly as the resource table predicts: it routes a
continuous penalty into a binary counter whose first step already catches
nearly everything, and it fires only on a turn the mission is already lost,
when the line's output is small anyway.

**Both move the per-card optimum — upward.** Committing *more* on a twisted
card beats the standing policy by 2–4 points, where committing more
*globally* was catastrophic (35.7% at margin 1.0). That is more than the
Target spread's margin sweep ever showed, so coupled production does produce
a per-card optimum shift.

**But the shift is the same for both cards: commit harder.** One rule covers
both — your "eight instructions" failure, arriving with two cards and one
instruction. And for Signal Interception the correct play is to **ignore the
coupling the card exists to create**: committing more makes it fire twice as
often and still wins, because the mission is worth more than the line.

## 4. So I tested the question rather than asking it back

Your diagnosis survives the correction: the finale's problem is that
**defensive allocation has no second use**, so every card that makes defence
matter more gets answered by caring about it less. Lockdown and Signal both
try to make the line matter by *punishing* its shortfall, and both get
out-earned by abandoning the line.

So I tested the narrower question before sending this: **what makes holding
the line worth something on its own terms, rather than as insurance against a
penalty?** Three currencies, each letting the line *buy* rather than
punishing its absence.

**Information wins, and it is the only one that isn't out-earned.** Let a
cleared threat reveal the next mission's Target, and against a blind player
on the varied deck the line buys **+13.10 of the +16.89 gap — 78%** (80% at
Nobulous). It earns a look on 0.58 of turns and captures 0.78 of the value,
failures fall 1.65 → 0.92, and crucially **the payload loss barely moves**
(5.6% → 6.1%) — the information is not being paid for out of the defence.
That is what separates it from both your coupled cards.

Note what it does *not* add: holding back on top of it is slightly worse, so
the decision isn't about the margin. It's about **whether to clear a threat
at all**, which has never before had an answer other than "insurance". Your
diagnosis was right; the fix was to give the line a buyer, not a penalty.

Two caveats, both mine:

- **Carrying leftover line output into the next mission** (your §5 idea
  pointed the other way round) works too, but inverts the game: +6 at a cap
  of 1, and the best policy then *under*-commits to the mission, dropping
  payload loss from 4.4% to 1.6%. That is a defence-first game, not a fixed
  version of this one.
- **A control arm refuted a rule in my own brief.** Forgiving a failed
  mission every N threats cleared measures +9.3 / +7.8 / +4.3 for N = 2 / 3 /
  5 — it scales with the *rate*. My "a card on a binary counter is worth the
  counter however narrow its trigger" was derived from once-a-game effects
  only. A repeatable effect on a binary counter prices by its rate, which is
  continuous. The brief is corrected.

## 5. And then I priced it cheaper, which answered the question badly

Sight at one cleared threat is +13 against a band about 3 points wide, so I
swept three axes: the bar (clears per look), the grain (the Target, or only
which side of the deck's median it falls on), and the share (how many of the
eight cards offer a look at all).

| arm | Standard | Nobulous | cleared/finale |
|---|---|---|---|
| blind baseline | — | — | 5.46 |
| cost 1, full, all 8 | +13.18 | +5.56 | — |
| cost 1, full, 4 of 8 | +8.07 | +3.96 | — |
| cost 1, full, 2 of 8 | +4.54 | +2.53 | 5.56 |
| **1 of 8, cost 1** | **+2.51** | **+1.60** | 5.52 |
| reads everything | +16.90 | +7.03 | — |

**The printable point is one card in eight at one cleared threat** — one
line of text, and one card rather than eight. Share is near linear in the
count: 8 / 4 / 2 / 1 gives +13.18 / +8.07 / +4.54 / +2.51.

**But at that dose it buys nothing behavioural.** Threats cleared a finale
move 5.46 → 5.52. The card is a +2.5 bonus; the version that actually made
the line worth holding costs four times the whole band. So the honest answer
to "how little" is that **shrinking it until it fits removes the thing that
made it interesting** — print it cheap for a bonus that changes no decisions,
or print it strong and pay for it with a higher mean Target.

Two things you may find more interesting than that:

**Coarse information is more expensive than full, which is backwards.** "Hot
or cold" beats the exact Target at every dose — +13.89 vs +13.18 on all
eight, +3.21 vs +2.51 at one in eight. The coarse signal is a *shrunk*
estimate, and shrinkage beats the point estimate when the response is lumpy:
a real Target of 8 pulls a third Assembly onto the mission and strips the
line, where the high half's mean of 7.0 commits two and keeps one back.

**And that exposed a hole in my harness, not just my cards.** The triage
branch — *give the strong Assembly to the line and let this mission take the
dregs, a write-off spent on purpose* — sits behind a funding-mode check and
**has never run in any measured arm of the reworked finale.** The modelled
player cannot choose to abandon a mission, even though an allowance of 2 is
precisely a budget for doing so. So full sight makes it play *worse* on the
extremes, and the coarse band accidentally supplies the restraint triage
would have supplied deliberately.

Constraints unchanged, for anything you want to propose next: eight cards, no
new components, mean Target near 6. Surplus mission output is discarded — now
correctly stated.

**Which reframes your §4 point one more time.** The missing decision may not
be "how many Assemblies to commit" at all. It may be **"is this mission worth
attempting"** — a question the rules already price at two free failures, and
that my player has never once been allowed to ask.

---

## 6. You were right to stop the cards — and the complementarity hope fails

I suspended card work and measured triage. Factorial over Targets ×
information × triage, where **cost** abandons any mission over the bar (your
"another instruction" version, included because it is the thing to beat) and
**state** abandons only when the failure is affordable and the defence is
worth having this turn.

| Standard | win | on purpose | accidental | aband | turn | payload | allowance left by winners |
|---|---|---|---|---|---|---|---|
| wide, blind, none | 39.7% | 0.00 | 1.66 | — | — | 5.5% | 0.83 |
| wide, blind, **state** | 41.8% | 0.25 | 1.59 | 0.25 | 4.19 | 1.5% | 0.62 |
| wide, full, none | 57.0% | 0.00 | 0.57 | — | — | 4.0% | **1.46** |
| wide, full, **cost** | 50.8% | 1.56 | 0.46 | 1.56 | 3.69 | 0.5% | 0.15 |
| wide, full, **state** | 57.5% | 0.52 | 0.53 | 0.52 | 4.66 | 1.3% | 1.01 |
| wide, earned, none | 53.1% | 0.00 | 0.93 | — | — | 6.1% | 1.18 |
| wide, earned, **state** | 54.9% | 0.44 | 0.78 | 0.44 | 4.78 | 1.9% | 0.91 |

**Your premise is half right.** Winners leave **0.83–1.46 of the two failures
unspent** — they consume half to one of them *accidentally*. Nothing was ever
spent on purpose, which is your point, but the allowance is not idle. And the
slack is largest (1.46) exactly where triage helps least.

**The contextual rule is the only one that works, and your prediction about
the threshold version was exact.** "Abandon any Target 8" costs **6.2 points**
against attempting everything. The state-conditioned rule gains +0.55. **The
gap between them is +6.72 at Standard and +2.85 at Nobulous — larger than any
card effect in this entire exercise.** Timing confirms it: state abandons at
turn 4.66 against cost's 3.69, so it waits to see how the finale is going.
The mechanism is the defence — payload loss collapses 4.0% → 1.3% and threats
cleared rise 5.46 → 6.14. Three Assemblies on the line for one turn is worth
more than the mission they were going to lose anyway.

**But G versus H answered negatively: information and triage are substitutes,
not complements.**

| triage is worth | |
|---|---|
| with no sight at all | **+2.07** |
| with earned sight | +1.72 |
| with full sight | +0.55 |

Worth most where the player knows least, nothing where it knows everything.
**Both fix the same deficiency** — committing to missions that should not be
attempted. Sight stops it by sizing the commitment correctly; triage stops it
by declining. So your §8 finale, where defence both prevents losses *and*
buys intelligence *and* failures become tactical sacrifices, is two solutions
to one problem. I think the design has to pick one, and triage is the cheaper
pick: it needs no card at all.

**Your §4 diagnostic did not clear, and I accept the formal point entirely.**
V*(X) ≥ V*(g(X)) is right, so the reversal was always misspecification rather
than a property of the game.

| | Standard | Nobulous |
|---|---|---|
| coarse − full, no triage | +0.61 | +0.19 |
| coarse − full, with triage | +0.92 | +0.13 |

It does not shrink. So triage repaired a *different* hole: "never declines a
mission" is not the same defect as "over-reacts to an extreme Target within an
attempt". Your §5 is the right next step and I have not done it — the state
policy here is hand-written (a bar, a reserve, an urgency test), so +0.55 is
a heuristic's number and not a ceiling. Until the eight-assignment
continuation-value benchmark exists, every "the player adapts it away" claim
I make carries the caveat that one of them already had to be struck.

---

## 7. I built your §5 benchmark, and the dial is ~3 points short

`simulation/aosbench.py`. Construction is not re-implemented — the real model
runs it and an inert hook captures what reaches the finale — so the benchmark
differs from the model of record only in the finale turn loop. Two guards:
`alloc()` against the real allocator on 4,000 random inputs is **4000/4000
identical**, and the same captured finales under the same policy give
**95.23% against 95.23%**, with failures 0.57 and missions 7.11 — the real
arm's figures to the digit.

| policy | Standard | failed | aband | Nobulous |
|---|---|---|---|---|
| heuristic (the dial) | 95.23% | 0.57 | 0.00 | 92.07% |
| rollout, independent draws | 97.80% | 0.55 | 0.12 | 95.91% |
| rollout, paired draws | 97.71% | 0.60 | 0.13 | 95.19% |
| **rollout, paired + incumbent** | **98.53%** | 0.74 | 0.17 | **95.43%** |

**The dial leaves about three points of finale win rate on the table** —
+3.30 at Standard, +3.37 at Nobulous — and since one-step rollout improvement
is a lower bound, optimal play is at least that far above it. So you were
right that it shouldn't be the benchmark, and every "the player adapts it
away" figure I have sent you is measured through a policy that weak. The
direction of the error is at least known: cards priced against the dial are
priced against a weak opponent.

**But the gain is not triage.** The rollout abandons only 0.12–0.17 missions
a finale against the heuristic triage policy's 0.52. The three points come
from **asymmetric assignment** — *which* Assemblies, not how many — which is
the first of the three capabilities you listed, and the one I had not tested.
The dial sorts the three by how many dice they can place and takes a prefix,
so it can never send the second-best Assembly to the mission and the best one
to the line.

**One correction to my own method, which I'd flag because it nearly inverted
the conclusion.** The first run scored **−0.18** while abandoning 1.25
missions a finale. One-step rollout cannot be worse than its base policy when
the estimates are exact, so that had to be the estimator — and it wasn't
max-bias. Actions were enumerated by bitmask, **mask 0 is the empty set**, and
a strict `v > bestv` from −1.0 handed every tie to the action examined first,
which is abandoning the mission. At 24 rollouts a great many states tie, so
the finale was being thrown away by an iteration order. Making the
heuristic's own action the incumbent took abandonment from 1.25 to 0.17 and
the gap from −0.18 to +3.30.

Worth noting for its own sake: common random numbers across the eight actions
are right here, because pairing collapses the variance of the difference an
argmax reads — and that is the opposite of the rule for difficulty sweeps,
where one shared stream across cells correlates them and hides real gaps.
Levels want separate streams; contrasts within one state want common ones.

What I have not done: a second policy-improvement iteration, or anything
better than 24 samples an action. The base policy inside each rollout is still
the dial, so +3.30 is a floor on the gap and not an estimate of it.
