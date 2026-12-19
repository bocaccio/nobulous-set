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

## 4. The sharpened question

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

So the live question is now a quantitative one: **sight at one cleared threat
is worth +13 and carry at a cap of 1 is worth +6, against a difficulty band
about 3 points wide.** How little can the line be allowed to buy and still be
worth holding? A bar of two cleared threats, sight on the Target's *colour*
rather than its number, or a look at the deck's order rather than its next
card are all cheaper than what I tested, and none is priced.

Constraints unchanged: eight cards, no new components, mean Target near 6.
Surplus mission output is discarded — now correctly stated.
