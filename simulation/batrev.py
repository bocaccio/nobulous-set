# -*- coding: utf-8 -*-
"""Build-a-Tyrant: the scavenged-Tyrant design. BAT'S MODEL OF RECORD.

Rules source: rules/bat.html, which adopted this design on 2026-11-20.
simulation/bat.py models the PRINTED game that preceded it and is
retired - it is where the card tables below are transcribed, and
nothing else in it describes BAT any more.

    python3 batrev.py one           # one complete seeded playthrough, named cards
    python3 batrev.py batch [n]     # seeded batch at all four difficulties
    python3 batrev.py assumptions   # the ruling log alone
    python3 batrev.py diagnose      # WHY each forced pass happened
    python3 batrev.py ladder        # the first proposal's 10/12/14/16
    python3 batrev.py graft         # reveal 1 graft vs 2
    python3 batrev.py attrition     # is running out of grafts the loss?
    python3 batrev.py directed      # R22, directing the attack, priced
    python3 batrev.py weak          # R22 vs R23 vs R24 for weak builds
    python3 batrev.py lab           # win rate by how well the lab went
    python3 batrev.py shape         # R25/R26, lowering the ceiling only
    python3 batrev.py flatten       # R27/R28, compressing the spread
    python3 batrev.py tiers         # the NRJ overlay modules, I/II/III
    python3 batrev.py hp            # pooled Rat Health, tuned

THIS IS NOT bat.py. bat.py models the PRINTED game and its figures are
calibrated; nothing here touches it. Card data is imported from it, because
those tables are the ones check_app_sync.py holds against
generator/build_bat.py.

PREMISE. The four Lab Rats scavenge an abandoned Tyrant that failed because
it could not be controlled, and build a Prototyrant they can direct. Each
Experiment gives the Prototyrant one part and the old Tyrant reclaims the
other. Eventually the old Tyrant wakes up.

WHAT THE REVISION CHANGES, STRUCTURALLY
  * EVERY Experiment grafts a part and reclaims a part, win or lose. Success
    only decides WHO CHOOSES. That makes the lab phase's stake "which parts"
    rather than "how many", which is the point of the redesign.
  * The clock is the Experiment deck, not the Splice count. Six dealt cards
    then a three-card packet holding the Wake-Up gives 6, 7 or 8 resolved
    Experiments at equal odds.
  * The old Tyrant's wall is its STARTING PARTS MINUS THE GRAFTS, so its size
    is set by difficulty and its composition by how the lab went.
  * In the battle a graft's Value CAPS the dice the Rats may commit and a
    Splice's Value is the damage Target. So losing an Experiment hands the
    Rats a smaller cap and the Tyrant a higher threshold - one roll, two
    penalties.

CARD SOURCE. generator/build_bat.py, via bat.py's transcribed tables. The
Experiment numbers there are ALREADY 3/4/5, matching the November 12
print-and-play; the "older generator has 2/3/4" warning in the handoff does
not apply to this tree, so there is nothing to reconcile.

-----------------------------------------------------------------------
THE CONFIGURATION THESE FIGURES ARE MEASURED THROUGH
-----------------------------------------------------------------------

    Experiment phase   dice stay PER-RAT; Red held by one Rat, set aside
                       after use, handed to a non-active Rat. Unchanged.
    Battle             dice POOLED; one PROTOTYRANT Health track
                       (SHARED_HP_START 12); an active Rat chosen every
                       round; Red on its own Experiment-phase rule, not
                       drawn from the pool, but EXHAUSTING when committed
                       rather than set aside (R21).
    PARTS_AT_SETUP is now 12/13/14/15, not the handoff's 10/14/18/22, and
    GRAFT_REVEAL is 2, not the handoff's 1. Both are measured below.

THE LADDER AS IT SHIPS. The brief is not an overall win rate any more: a
GREAT lab should still be a challenge at 40-50% on Standard and a POOR lab
should be close to hopeless, so the figures below are split into thirds by
the Prototyrant's total graft Value at Wake-Up. 2000 games a rung, seed 20.
RE-MEASURED 2026-12-17 AT COMMIT_MARGIN 0.5, with the 0.0 reading beside it
as the matched control - same harness, same games, same seed:

    rung         win%  poorW   midW greatW   wall  rnds  pass  near%
    Easy        43.5%  16.1%  43.7%  70.7%   6.05 11.21  4.97  23.2%
    Standard    22.8%   4.2%  16.3%  47.9%   6.07  9.78  4.29  24.1%
    Hard        16.4%   1.5%   7.5%  40.1%   6.06  8.90  3.78  23.1%
    Nobulous     6.5%   0.0%   2.2%  17.3%   6.06  7.98  3.38  19.4%

    the same run at 0.0, the threshold every earlier figure used:
    Easy        42.4%  14.3%  41.6%  71.2%   6.03 11.23  5.16  23.7%
    Standard    21.9%   1.7%  16.0%  47.9%   6.08  9.79  4.45  22.9%
    Hard        14.7%   0.6%   6.3%  37.1%   6.03  8.92  3.89  22.8%
    Nobulous     5.2%   0.0%   2.1%  13.7%   6.05  7.98  3.48  19.6%

THE OVERALL COLUMN RISES ON EVERY RUNG and the great third rises only at the
HARD END: -0.5 / 0.0 / +3.0 / +3.6. READ THE TOP TWO ROWS' DELTAS AS NOISE,
not as a result - 2,000 games a rung puts about 667 in each third, so a cell
here carries about +-1.9, and the 9,000-game sweep beside COMMIT_MARGIN
disagrees with this run at three of the four rungs (it has Easy +1.1,
Standard +2.6, Hard level and Nobulous +4.8). The two samples agree on ONE
thing, which is therefore the only claim this pair supports: the hard end
gains. BOTH ARE WRONG ABOUT THE SHAPE. simulation/batpeg_margin.txt settles
it at 20,000 games a rung - a FLAT +1.4 / +1.5 / +1.5 / +1.3 on the pegged
column, every rung gaining the same amount - so neither the 2,000-game pair
above nor the 9,000-game sweep beside COMMIT_MARGIN should be read for which
rung the change helps. That file is the authority; these two rank values.

AND THIS WHOLE TABLE MOVED FOR A SECOND REASON. The 0.0 row above does not
reproduce the row that stood here before 2026-12-17 either - that one read
Easy 65.0 / Standard 46.5 / Hard 37.1 / Nobulous 21.6 on the great third -
because the GAME has moved since it was written, through the R55 borrow
tier and the available-dice bag among others. So do not attribute the gap
between the old table and this one to the threshold: only the delta between
the two rows above is this dial's, and it is measured here on purpose.

Standard's great third is 47.9%, mid-band. The wall is 6 Splices against
about 7 grafts on every rung, because only the CLOCK changes - Easy 12
rounds, Standard 10, Hard 9, Nobulous 8, which is printed BAT's own limit.
near% is losses with one Splice still standing: 19-24%, so the clock stays
visible as a threat rather than a formality.

WHAT A POOR LAB IS WORTH, and the thing to decide: 4.2% on Standard. The
brief wants that grim, and it is - but it is grim from Wake-Up, not from
round 8. No battle-side dial changes it. Seven were priced (R22-R29) and
every one lifted the strong build more than the weak one, because
capability is worth more to whoever already has it. Conservation is why:
the wall is the complement of the grafts, so a poor lab faces a BIGGER
wall with a WEAKER Prototyrant and the battle cannot repair the lab. If a
poor lab should be live at 10-15%, the mechanism has to narrow what a bad
lab COSTS, inside the lab.

The round limit is also what stops a decided game being played out. Before
it, a doomed poor lab spent 12.9 rounds of a 14.4-round battle finding out.

How the deck size was found, HP swept against it on the Standard rung,
1500 games an arm, GRAFT_REVEAL 2:

    Proto HP   deck 11  deck 12  deck 13  deck 14  deck 15  deck 16
       9         73.9%    63.1%    48.7%    37.7%    25.8%    15.9%
      12         74.7%    63.4%    53.0%    38.8%    29.6%    19.5%
      15         75.2%    66.4%    51.2%    39.7%    29.8%    21.3%
      18         77.1%    64.3%    52.5%    39.5%    30.1%    19.9%

HP saturates by 12: Health sets the LEVEL, the deck builds the LADDER at
10-14 points a Splice. Read that sweep as DECK SIZE ONLY - it moves the
Standard rung's deck and leaves its Specimen pool at 6, so it understates
the real upper rungs, which carry 7 and 8 Specimens and therefore higher
Splice VALUES. The sweep says 29.6% for a 15-card deck; the Nobulous rung,
with its own mix, measures 25.1%. The four-rung batch is the authority.

-----------------------------------------------------------------------
THE NRJ TIERS AGAINST THIS STRUCTURE
-----------------------------------------------------------------------

The tiers are overlay modules, not difficulty: I Agenda, II Contamination,
III Exploitation, each including the ones before. bat.py models all three
for the printed game; this module now models them too (R32-R34), with two
Protocols re-expressed, three re-priced, and the Research Note's price
rewritten because the printed wording charges twice here.

`batrev.py tiers`, 4000 games a cell, seed 11, PROTO_HERO off, great third
over ALL games - and a tier must never make its own game easier. MEASURED
AT COMMIT_MARGIN 0.0 and not re-run since it moved to 0.5 on 2026-12-17, so
read the LEVELS as stale by a point or three; the ORDERING is what this
table is for and a threshold common to every cell cannot reverse it:

    rung        none      I     II    III (0 Notes)
    Easy       67.7%  60.2%  44.0%   44.0%
    Standard   44.3%  42.9%  25.3%   25.3%
    Hard       34.9%  33.0%  19.5%   19.5%
    Nobulous   17.6%  14.9%   6.8%    6.8%

Every rung steps down. Tier III equals Tier II at 0 Notes BY CONSTRUCTION:
nothing is claimed, so nothing is owed and nothing is cashed. That is the
whole of why the two columns match, and it stays true now that all six
rewards are written (R35b). It is NOT a lower bound - this block said it
was, on the reasoning that an unmodelled reward reads as a harder game,
and R35b measured the opposite: writing the other four made claiming
RELIABLE and the tier harder, because the price is what the conditions
gate. The price of claiming is the second table in that block.

THIS TABLE REPLACED ONE THAT NO LONGER REPRODUCED, 2026-12-08, and two of
the three reasons were defects in tiers() rather than drift:

  * IT NEVER SET PROTO_HERO. The old rows were measured while the default
    was False; the hero shipped on 2026-12-03 and the default went True, so
    a re-run silently measured the hero's battle - the same trap batpeg.py
    was rescued from that day, one file over. tiers() sets the pre-hero
    dials itself now, because peg.LADDERS["BAT"] is the pre-hero battle and
    a tier table is read against it.
  * IT CRASHED ON ITS TIER III ARMS, on an AttributeError, so the Research
    Note table below had no runnable reproducer at all. See last_committed
    in Game.__init__ for the path and why 0 cannot change a decision.
  * AND THE OLD EASY TIER II CELL WAS FIFTEEN POINTS HIGH - 56.2 against
    44.0 - which no dial reproduces, ATTACK_DICE_RIDERS included. Its wall
    Value was 21.5 where this run reads 22.5, so the parts mix moved under
    it: it is an older game, not a worse sample. It also made Easy look
    like the rung Tier II treated most gently, when Easy is at the HEAVY
    end of the step: -16.2 above, against -8.1 at Nobulous. Which of Easy
    and Standard is heaviest depends on the column - Standard is -17.6
    here and Easy the larger step on the pegged column batii.py uses - so
    the finding is the light end, not a ranking: in ABSOLUTE points
    Tier II compresses the rung ladder, taking about two and a half times
    as much from the easy end as from Nobulous. IN RELATIVE TERMS IT
    INVERTS - it leaves Easy about seven tenths of its tier I rate and
    Nobulous about half - and the cause of both is the FLOOR, not the lab:
    the lab deals EXPERIMENTS_DEALT cards at every rung, so Easy's longer
    clock buys rounds and not Experiments, and the Target rise and the
    failure rise are the same at all four rungs. Easy loses more points
    only because Easy had more to lose. batii.py section 4 measures it.

AND TIER II IS NOT A MODELLING FLOOR. batii.py prices it at Standard,
8000 games on each of three streams: -13.7 on the pegged column, and -14.8
on this table's own all-games column, against the -17.5 the old table
showed - which was one stream of 1200, and the missing points are that
draw. Mind which column a step is quoted on; the two are not comparable.
Of that -13.7:

    R2's EXPERIMENT TARGET, in the lab          about -11
    the wall                                    about -12
    ...of which the two COMPOUNDING             about  +8 of the overlap
    the dice a Splice rolls back                about  -2
    the exposed graft's own Value, paid BACK    about  +8
    the six Modifications' battle text, BACK    about  +7

So Value's "second job" - the attack dice - carries two points, the
smallest of the four by a factor of five, and the half nothing had named
is the lab: the Target is the combined Value of the top
two revealed parts minus the Experiment number, so six cards worth 4-5
raise the Target of every Experiment they turn up in, and the lab fails
20.9% of its attempts against 30.7%. The part COUNTS at Wake-Up barely
move - seven grafts against a six-Splice wall either way - which is what
hid it: the Rats arrive with the same parts, having failed half again as
often to get them, and a failure hands the old Tyrant the better part.
    THE TEXT IS A CREDIT THE STEP ALREADY INCLUDES, measured against the
control that charges the displacement rather than against Tier I. Crediting
it more generously shrinks the step and cannot explain it.

The price of a Research Note, Standard, NOTE_PRICE "choice", with TWO of
the six rewards modelled and 1500 games an arm - which is what this table
is, and no longer what the module does: all six are written as of
2026-12-11 and R35b has the figures that replace it. A claimed Note counts
for the finale whether or not it is cashed in, so HOARD is the campaign's
reading and SPEND is this game's.

AND THIS TABLE HAD NO RUNNABLE REPRODUCER UNTIL 2026-12-08, because
tiers() crashed before it printed - see last_committed in Game.__init__.
Now that it runs, the price measures about NOTHING: 25.3% at 0 Notes,
27.2% at 1 and 23.9% at 2, 4000 games an arm, where a third of 4000
carries about 1.4 of a point. The -7.5 and -10.6 this block reports below,
and the 46.5 / 39.0 / 28.4 row further down, are from the older game -
their baseline alone is 46.5 against today's 25.3. SO THE TIER III LOAN IS
CURRENTLY FREE, which is a defect of the same kind as a tier that makes its
own game easier, and it is the open item the Note's price already was.
RAISED, NOT RE-PRICED HERE: batii.py is about Tier II.

    AND IT CLOSED ON 2026-12-11, without re-pricing anything. The free
loan was never the price: it was that four of the six Notes printed
conditions this module could not reach, so an appetite of 2 bought 1.16
Notes and half the bill went unsent. Writing the four rewards made the
conditions live (R35b), and tiers() reads, 1500 games a cell on seed 11:

    0 / 1 / 2 Notes claimed, great lab, Standard
    before, two rewards written      26.2  27.2  24.6
    all six, cards as printed        26.2  21.0  19.0
    ...with R35c's condition         26.2  23.8  15.8
    ...and R35d's as well            26.2  25.0  21.0    <- today

The arm that used to RISE - 1 Note at 27.2 against 26.2 at none, a tier
making its own game easier, which is the thing the line at the end of
tiers() exists to catch - falls on both of the others. The third row is
Successful Integration's new condition (R35c) and is what this module
prints today; the second is the same run with SI_CONDITION "graft", the
card as it read until that afternoon. ONE SEED, so read the steps and not
the decimals - R35b and R35c both average three.

    Notes claimed        0        1        2
    hoard, great lab 29.0%    21.4%    20.2%
    spend, great lab 29.0%    28.0%    33.4%

HOARDING COSTS NEARLY WHAT THE RULEBOOKS ONCE ADVERTISED: -7.6 and then
-1.2 MORE, against the -6 and -9-more they printed to players until
2026-11-25. Hoarding is the figure to trust and the one the campaign is
priced on - but read the second number. The first Note lands; the second
costs almost nothing, because at this date it was nearly unclaimable. That
is R35b's defect showing up here a fortnight early, in a line that read
"-8.8" until 2026-12-11 by subtracting from the wrong place: "a second
about 9 more" is 9 off the FIRST Note, not off not claiming at all.

SPENDING IS WHERE THE TIER'S DILEMMA LEAKS. Modelled as printed - Unexpected
Resilience recovering ALL dice - claiming and spending read 37.6% and 40.0%
against 29.0% for not claiming at all, so the rational player claims both,
spends both, wins BAT MORE often and still arms the finale. The question
"how much of your own margin will you give up?" then has the answer "none".
Splitting the two rewards shows it is one card: Unexpected Resilience alone
is worth +13 points of great-lab, fired 0.81 times a game, because
"recover them all" was written for an unbounded battle and in a ten-round
one - where 17% of rounds open with nothing to roll - it turns a dead round
into a full-pool attack. Acceptable Losses alone is worth about nothing,
firing 0.20 times a game.

RESILIENCE_ALL = False scopes it to the battle's own economy, REC + 2 dice,
and that is the default. Claiming and spending ONE Note then reads 28.0%
against 29.0% - a loan, which is what the tier is for.

AND A CORRECTION, because two figures above were measured on ONE seed and
one of them was wrong. Averaged over seeds 11/23/47, 1500 games each:

    not claimed at all        31.9%
    hoard 1 / hoard 2         22.7% / 21.6%
    spend 1 / spend 2         29.6% / 30.7%

So spending is BELOW not claiming at both counts and the tier was already
a loan. The 33.4% that looked like Acceptable Losses funding itself was
seed noise: a third of 1500 games is 500, worth about 2.5 points a sigma.
The die price failed the same way - it read +4.2 on seed 11 and +0.6 over
five seeds, which is zero. Single-seed arms are not evidence in this model,
and a difference under about 5 points needs several seeds.

WHAT A PRICE IS WORTH HERE, then, with that caution applied:
    a pick            about 7 points of great-lab win rate, robust
    a banished die    0.6 +- 1.5 points - indistinguishable from free
The second is a consequence of the ten-round battle: bounding it made
ROUNDS scarce and left dice in surplus, since the Rats commit about 3.6 a
round and a pass refills the pool. Dice delivered when the pool is EMPTY
are still worth 6.6 points (that is Unexpected Resilience), so the dice
economy is lumpy rather than scarce - which is why a die is a bad price and
a well-timed handful of them is a good reward.

TIER III is the serious one, because both rulebooks print the price of a
Research Note - "claiming one costs the next Upgrade a completed Experiment
earns". What it should be WORTH is a different matter, and this module
quoted it wrongly for a fortnight: "about 6 points of win rate and a second
about 9 more" was attributed here to nrj.html, which does not say it and
cannot. The percentages came out of all four rulebooks on 2026-11-25
(eb35114, "the rules only, with the opining cut"), and since 2026-11-26
check_app_sync has enforced that no rulebook prints a measured win rate -
a check added because four files were citing rules/bat.html for a ladder it
does not contain. This was the same failure, one game over, and it went
unnoticed because the check guards the RULEBOOK side and nothing guarded
the citation. So read that figure as what it is: a price this project once
printed to players and withdrew, not a target anything is pegged to. There
is no published target for a Note's price today.
    Taken literally here the price is charged
TWICE, because the part the Prototyrant forfeits is a part the old Tyrant
reclaims. Standard, 2000 games a rung, great-lab win rate:

    Notes claimed        0        1        2     grafts -> wall
    literal (both)   46.5%    17.6%     3.0%     7->5, 6->8
    the choice        46.5%    39.0%    28.4%     7->7, 6->6

The literal reading costs 29 points and then 15 more, and at two Notes
BAT is a 1.2% game overall - which breaks the campaign, since NRJ is Tier
III only, requires BAT to be WON, and wants 2 Notes out of it for a finale
that reads 49% with a full pool against under 1% with none. Nobody pays
that. NOTE_PRICE = "choice" charges the thing the Rats actually won
instead: the next completed Experiment resolves as though it had failed,
so the old Tyrant takes the better part. Every count stays intact, and it
measures -7.5 then -10.6 against the rulebook's advertised -6 then -9. It
is the default for that reason.

TIER I is implemented with two Protocols re-expressed (R33) and three
re-priced. Standard rung, 1500 games an arm, great-lab win rate against a
46.8% baseline - a tier must INTERFERE, so every entry should be down.

THIS TABLE IS FROM THE SAME STALE RUN AS THE TIER II ONE ABOVE, AND ONE
CELL IN IT IS NOW A DESIGN PROBLEM. Re-run at 4000 games on the same seed,
pre-hero, every arm lands within about 3 points of its row except one:
QUESTIONABLE METHODOLOGY READS 18.8% AGAINST A 42.9% BASELINE, which is
-24 where the rest of the tier sits at -2. That is the magnitude this very
block records Independent Funding having had and being RE-PRICED for, and
it is now worn by a different card. It is raised and not touched here: the
figures below are what the cards were priced against, and what the card
should cost is Jon's call, not a re-measurement's.
  (The drift is not in these dials. The same three arms come back
identical from HEAD's copy of this file and from the working one, so R40
and R41 did not cause it; something between that run and 2026-12-03's
Tyrant Attack repoint did.)

    no module                  46.8%
    (random of the six)        44.8%    -2.0
    Independent Funding        41.4%    -5.4
    Questionable Methodology   42.0%    -4.8
    Accelerated Trials         42.6%    -4.2
    Cross-Contamination        42.8%    -4.0
    Questionable Procurement   46.0%    -0.8
    Shared Equipment Budget    47.8%    +1.0

Three of those numbers are the result of re-pricing, and the first draft
of each was a defect worth recording. Shared Equipment Budget modelled as
a flat +2 recovery was worth +20 points - a Tier I card making its own
game EASIER, which is exactly the defect nrj.html records NAP's Tier I
having had and being fixed for. It is an exchange, not a grant. Independent
Funding billing the printed two dice was worth -24 where the rest of the
tier sits at -5, because Targets of 4 or less are most of the deck and this
lab decides the battle; one die, from a Rat with dice to spare, puts it in
band. Questionable Procurement had lost its only drawback, since R2
replaced the blanket Specimen surcharge with the Target formula and the
3-Upgrade limit means nothing once the Prototyrant holds every graft.

Shared Equipment Budget still measures +1.0, which at 500 games a third is
inside noise of neutral but is the weakest card in the tier.

TIER II lands the right way round by itself. The six Unauthorized
Modifications are Value 4/4/5/4/5/4 against ordinary Upgrades' 2-4, so the
tier inflates the part pool's Value without changing the wall's COUNT - the
wall stays about 6 Splices and its total Value goes 19.5 -> 22.7. Their
ownership text needed the R34 rulings, because every clause reads "while
held" against a Rat.
    WHERE THAT INFLATION IS CHARGED IS NOT WHERE THIS BLOCK USED TO SAY.
It said Value favours the old Tyrant because a Splice's Value is both the
Target to meet in one blow and the dice it rolls back. The dice are worth
about a point: flatten them and the step does not move. The Value that
decides the tier is read in the LAB, in R2's Experiment Target, and the
rest is the wall - about half each, compounding. A forced pass does not
care what the Splice is worth either; the rate is flat at Value 3, 4 and 5.
batii.py is the measurement and the R40/R41 dials are what it uses.


-----------------------------------------------------------------------
WHAT ACTUALLY DECIDES THE BATTLE: GRAFT ATTRITION, NOT HEALTH
-----------------------------------------------------------------------

A destroyed graft leaves the Prototyrant for good (R15), so its seven
parts are spent at about one a round against a battle that runs twelve.
Run `batrev.py attrition`; 2000 games a rung, decks 12/13/14/15:

    rung        win%   naked%  atRound  win|naked  win|clad  rounds
    Easy       65.5%    37.0%     11.9       6.8%     99.8%   10.55
    Standard   52.7%    49.6%     12.3       5.1%     99.6%   12.16
    Hard       37.8%    63.7%     12.8       3.3%     98.3%   13.67
    Nobulous   24.9%    76.6%     13.5       2.8%     97.2%   14.66

RUNNING OUT OF GRAFTS IS THE LOSS CONDITION. A game that keeps one graft
to the end wins 97-100% of the time; a game that runs out wins 3-7%. The
whole ladder is the naked% column read backwards, and the Rats' Health is
a two-round epilogue once the last graft dies - which is exactly why the
HP dial saturated: Health is not what they are spending.

The experience that falls out of it is the one the brief asked for. The
question at Wake-Up is not "can I out-damage it" but "have I got enough
parts to outlast its wall", and the card that kills you is whichever
Specimen a failed Experiment handed over - in the seeded playthrough, a
Value-5 Splice that stood for eight rounds and was still standing when
the grafts ran out. The lab phase is where that is decided.

It also says where the remaining dials are. Graft COUNT is the lab's
length; graft SURVIVAL is its thresholds against the Tyrant's attack
sizes; and whether a destroyed graft can ever be recovered is an open
rules question, not a tuning one. The Health track's value was removing
the dice spiral, not being a resource.

-----------------------------------------------------------------------
WHERE THE FIRST ROUND OF TUNING LANDED
-----------------------------------------------------------------------

The forced passes were never the graft cap. Logging a cause for each one
gives colour 0.0%, cap 8.4%, pool 91.6% - they would still be forced with
no cap and no colour rule at all. The Rats fight with 3.69 available dice
against a Splice Target averaging 3.74 needed in ONE blow, and 2.62 dice a
round sit banished behind knocked-out Rats. Health and the dice pool were
the same resource, so a knockout cost four dice and bought the next one.

One Prototyrant Health track fixes it: banished dice 2.54 -> 0.02,
available 3.38 -> 4.68, rounds opening with nothing to roll 24% -> 18%,
forced passes 3.04 -> 1.85. At equal total Health it is roughly a wash on
win rate - pooling also recovers the overkill a per-Rat track wastes - so
the gain is in restored agency, not in survivability.

RED WAS MISSING FROM THE BATTLE ENTIRELY, against the handoff's "Red
counts toward the cap": all_dice() returned only each Rat's four personal
dice, so Red worked all through the lab and vanished at Wake-Up. What it
is worth depends entirely on whether it comes back by itself. Standard,
Proto HP 12, GRAFT_REVEAL 2, 2500 games an arm:

    arm                       deck 12  deck 13  deck 14  deck 15  deck 16
    Red set aside               68.0%    59.0%    44.8%    35.0%    23.8%
    Red exhausts (default)      63.0%    51.9%    39.8%    29.1%    19.5%
    Red absent                  60.7%    48.2%    35.6%    24.2%    17.7%

SET ASIDE, Red is worth about one whole Splice (+9.2 at deck 14) because
it is then the one die that never runs out: usable in 100% of rounds, and
forced passes fall 2.65 -> 1.63. EXHAUSTING, it is worth +4.2, usable in
67% of rounds and committed in 29% - a die with real downtime, which is
the point of the change. Folded into the shared pool instead of keeping
its own rule it was worth only +4.1, and for a worse reason: the pool can
spend it on any round, so no decision attaches to it.

NOTE FOR THE DESIGNER: the active-Rat choice is free and the sort prefers
whoever holds Red, so the HOLDER is activated every round regardless. The
handover rule therefore restricts nothing by itself - under the set-aside
reading Red was simply always in play. It is exhaustion, not the handover,
that gives Red downtime: the third of rounds it is unusable are rounds it
sits in the exhausted pool waiting for a recovery, and a recovery spent
getting Red back is a real choice against the dice it could have bought.
The handover still matters to the Experiment phase, where it stops one Rat
working every Experiment.

WHERE THE FORCED PASSES ENDED UP, deck 13, Proto HP 12, GRAFT_REVEAL 2:
    passes 5.72/game, forced 1.99, voluntary 3.73
    forced = 34.8% of passes and 16.3% of all rounds (from 44.2% / 21.5%)
    cause: colour 0.0%, cap 12.5%, pool 87.5%
    deck 14 reads 6.38 / 2.35 / 4.03 and 36.9% / 17.5%, same causes
17% of rounds still open with no available dice, so the pool is still the
binding constraint - but it is now a reason to pass, not a round with no
move in it. An exhausting Red costs 0.7 forced passes a game against the
set-aside reading: that is the price of giving it downtime.

The HP dial SATURATES near 9: deck 12 reads 51.7 / 55.6 / 58.6 / 60.7 at
HP 6/7/8/9 and then only 59.9 / 60.5 / 61.4 at 10/11/12. Above 9 the Rats'
problem is no longer survival, so Health sets the LEVEL and cannot build
the ladder. The ladder has to come from the deck, where one Splice is worth
13-15 points.

    pooled HP 12, starting decks 12/13/14/15, two grafts revealed:
        no Red at all:      62.1% / 48.5% / 38.3% / 26.8%
        Red, exhausting:    63.4% / 53.0% / 38.8% / 29.6%
    BAT's printed ladder, for comparison:
        60%   / 52%   / 39%   / 27%

An exhausting Red is worth about four points, which the SAME deck sizes
absorb - the set-aside reading was worth nine and moved every rung a whole
deck. Standard and Hard land on the printed ladder; Easy and Nobulous run
a few points generous, and the Specimen mix - held at 6 throughout these
sweeps - is the fine dial for that, since it moves Splice VALUES while the
deck size moves COUNTS. The first proposal moved both together, which
charged every rung twice.

-----------------------------------------------------------------------
RULINGS. Every one of these is a choice this module made, not printed text.
-----------------------------------------------------------------------

SETUP AND CLOCK
  R1  Tyrant's starting parts are sampled from 16 regular Upgrades plus
      5/6/7/8 randomly chosen Specimens (Easy..Nobulous), then the deck size
      10/14/18/22 is drawn from that pool. Reported as the regular/Specimen
      mix per difficulty.
  R2  Target = (combined Value of the two revealed parts) - (printed
      Experiment number), floored at 1. The old blanket Specimen surcharge is
      replaced by this, not stacked with it.
  R3  Cards that DISCARD or REPLACE Experiments (Performance Trial,
      Load-Bearing Trial's redraw, Controlled Failure) draw from the twelve
      Experiments not dealt, so the resolved-Experiment window stays 6-8 and
      the Wake-Up packet is never touched. Without this the clock moves and
      the window the handoff asks to preserve is lost.
  R4  The Tyrant's discard reshuffles into its deck on demand. If one card
      remains it is drawn first, then the discard is reshuffled for the
      second - so a part never fails to be revealed.

PART ASSIGNMENT
  R5  Success: the Rats choose the graft; the old Tyrant reclaims the other.
      Failure or a zero-dice pass: the old Tyrant takes the HIGHER-Value
      part, the Prototyrant gets the other. Ties go to the player.
  R6  Structural Stress Trial reveals a third part. The TARGET uses the two
      highest Values. On resolution one part is grafted, the old Tyrant
      reclaims the highest of the rest, and the leftover goes to the Tyrant's
      discard - so conservation holds (starting parts = wall + grafts).
  R7  Rapid Response Trial with no Green discards the stronger part before
      the Target is computed, so the Target is the single remaining part's
      Value minus the Experiment number. The discard is the Tyrant's.
  R8  Methodological Optimization: Target to 0, and the Prototyrant takes the
      WEAKER part while the Tyrant reclaims the stronger. That is the price.
  R9  Field Retrofit Trial swaps one of the PROTOTYRANT's grafts (no Rat owns
      parts any more) with a revealed part; Specimens cannot be swapped; the
      displaced graft goes to the Tyrant's discard.

LEGACY OWNERSHIP
  R10 The borrow restriction keyed to "Upgrades held by the active Rat" now
      reads the PROTOTYRANT's graft count, which is shared. The escalation
      shape is preserved; the per-Rat distinction cannot be.
  R11 Mottle's Specimen Adaptation counts the Prototyrant's Specimens.
      Experimental Subject needs only a Specimen REVEALED and is unchanged.
      NOT A RE-EXPRESSION ANY MORE, since 2026-12-11: THE CARD PRINTS THIS.
      It printed "for each Specimen Mottle holds" until then, and a Rat
      holds no part in this design - rules/bat.html's "which side holds it"
      names the carcass, the Prototyrant and the old Tyrant, and a Rat is
      none of the three. So this entry was not softening a referent the
      revision had moved; it was describing a model playing a DIFFERENT
      CARD from the one that printed, and it said so in a section called
      LEGACY OWNERSHIP without anyone reading it that way. R42 is what the
      candidate readings measured and why this one is the card.
  R12 Degraded Tissue Study's "reduce the Prototyrant's Health dial by 2" is
      a DOCUMENTED OMISSION: the revision has no Health dial. The card
      resolves as a plain Experiment number 5.

BATTLE
  R13 The Tyrant's six-die bag (2 Purple, 2 Blue, 1 Green, 1 Yellow) is
      carved out of the Rats' 16 before the shared pool is built, as the
      printed game does - the box holds 17 dice. Shortages substitute the
      next-strongest colour available.
  R14 Opening transition: available dice stay available, exhausted stay
      exhausted, then recover OPENING_RECOVERY (2) dice.
  R15 A revealed graft DEFENDS the incoming attack whether or not it breaks:
      it is discarded when the attack meets or exceeds its Value and survives
      otherwise. A Rat's Health is only reached when no graft is revealed, or
      by damage a card says cannot be absorbed.
  R16 Predatory Instinct targeted "the Rat holding the greatest total Upgrade
      Value", which no Rat now does. It targets the Rat with the most
      AVAILABLE dice - the nearest reading of "your finest work has attracted
      professional interest". Ties to the player.
  R17 Unstable Growth's second attack arrives with no fresh reveal, so if the
      first destroyed the exposed graft the second lands on the Rat.
  R18 Crushing Blow's 1 unabsorbable damage reaches the Rat past a graft; the
      remainder is put against the graft threshold as usual.
  R19 Banishment on breaking a Splice is OFF for the main run, per the
      handoff. BANISH_ON_BREAK turns it on.
  R20 A destroyed Splice still sets the counterattack's dice count, and its
      printed effect does NOT fire. A recovery pass still pays out when the
      graft survives.
  R23 PARTIAL DAMAGE (PARTIAL_DAMAGE, off). A blow that falls short stays
      on the exposed Splice and the Rats need only the remainder next time.
      The handoff says no partial damage, so this contradicts it on
      purpose. The retaliation still reads the Splice's printed Value.
  R24 SPEND THE GRAFT (SPEND_GRAFT, off). The active Rat may destroy the
      exposed graft to add its Value to the blow, closing a gap the dice
      could not. The part is gone for good and cannot defend that round's
      retaliation, so it is attrition the Rats choose rather than suffer.
  R25 CAP FLOOR (CAP_FLOOR, off). The dice cap is max(graft Value, floor),
      so a Value-2 graft stops meaning a two-dice round.
  R26 FLAT RETALIATION (SPLICE_ATTACK_DICE, off). The Tyrant rolls a fixed
      number of dice instead of the exposed Splice's Value, so a high-Value
      Splice is a harder TARGET without also being a bigger HITTER.

      R25 and R26 exist because a part's Value does THREE jobs at once -
      the Rats' dice cap, the Target they must meet in one blow, and the
      Tyrant's attack dice - so one lost Experiment charges them three
      times. Both dials are worth most to the weakest build.
  R22 DIRECT THE ATTACK. Before rolling, with a graft exposed, the active
      Rat may forgo that graft's ability and commit up to DIRECT_CAP (4)
      dice whatever the graft's Value, setting aside DIRECT_COST (1) further
      available die. The graft stays exposed and defends at its printed
      Value, with its soak text forgone. The tied-up die reaches the
      exhausted pool after this round's recovery, so only a later recovery
      pass reclaims it; attacks pay no recovery here, so that ordering is
      only future-proofing. Because the ability is forgone the hand is
      scored with no graft at all, which also frees Red from the printed
      either/or. A round that PASSES directs nothing: nothing is forgone
      and no die is tied up. DIRECT_ATTACK turns the whole rule off.
  R21 Red works in the battle as it does in the Experiment phase - only the
      active Rat commits it, only while that Rat holds it, it counts toward
      the graft's dice cap, and it then moves to a non-active Rat - with ONE
      difference: in the battle it EXHAUSTS rather than being set aside, so
      it has to be recovered like any other die. It is still never drawn
      from the shared pool, and shared_exhausted() reaches it so a recovery
      can return it. RED_SET_ASIDE_IN_BATTLE restores the lab reading.

  R32 THE OVERLAY MODULES ARE MODELLED, as TIER "none"/"I"/"II"/"III",
      each including the ones before. Tier II displaces MODS_DISPLACE (6)
      ordinary Upgrades for the 6 Unauthorized Modifications, so the part
      pool keeps its SIZE and gains Value. Tier I draws one of the 6
      Experimental Protocols at setup; PROTOCOL_PICK forces one.
  R33 TWO PROTOCOLS ARE RE-EXPRESSED, because they do not survive this
      structure as printed.
      Cross-Contamination's "reveal the top 3 Upgrades and Splice them into
      the Tyrant" would import three Splices from outside the starting deck,
      breaking conservation and adding three attacks the Rats do not have in
      a bounded battle. It now spoils the batch instead: the Rats lose the
      PICK on their next CONTAM_PICKS (3) completed Experiments, which puts
      the same parts in the old Tyrant's hands at a payable price.
      Questionable Methodology's "Splice the stronger one into the Tyrant"
      is nearly a dead card here, because that is what a FAILED Experiment
      already does. It now fires at Experiment number METHOD_FLOOR (5) and
      the old Tyrant reclaims the stronger revealed part AT ONCE, with a
      replacement revealed, so the Rats pick from a fresh pair with the best
      card already gone. Conservation holds: the part goes to the discard.
      The other four port directly - they move Targets, tax dice or add a
      Specimen, all of which still exist. Questionable Procurement's
      3-Upgrade-limit clause is moot, since the Prototyrant holds every
      graft; only its extra Specimen is modelled.
  R34 THE MODIFICATIONS' OWNERSHIP TEXT IS RE-EXPRESSED. Each reads "while
      held" against a RAT, and here grafts belong to the PROTOTYRANT and
      Health is one pooled track:
        Adrenal Gland     +3 damage; the Prototyrant's track starts 1 lower
        Bone Plating      soaks 2; a recovery pass pays 1 less while it is
                          the exposed graft (its -1 REC)
        Secondary Brain   +1 damage; Red may not be committed while it is
                          exposed, which is its "may not use the Red die"
        Extra Limbs       +1 damage; no borrowing at all once it is grafted
        Redundant Organs  soaks 1, and the first time the Prototyrant would
                          fall it holds at 1 and this part tears loose
        Hypermetabolism   a pass pays MOD_RECOVER_BONUS (2) more while it is
                          exposed; its per-Experiment cost is OMITTED

  R35 THE SIX RESEARCH NOTES, re-expressed where the revision deleted what
      they referred to. A Note is CLAIMED when its own condition fires -
      not banked at setup - and the bill falls due on the next COMPLETED
      Experiment, so claiming late is a bet that Wake-Up arrives first.
      MAX_UNPAID_DEBT (1) stops both Notes being claimed on the last
      Experiment for nothing. The proposed printed wording:

      Unexpected Resilience   condition unchanged. Reward scoped: "when
        there are no available dice, recover them all" reads the POOL in
        the battle, where dice are shared, and the active Rat in the lab.
        MODELLED. Spent 0.93 times a game and worth about nothing once
        scoped - 26.3% against the 26.9% of not claiming at all.
      Successful Integration  both halves were broken. "When a Rat holds a
        Specimen" has no owner now, so: "when the Prototyrant has a
        Specimen grafted". Its reward - ignore the +1 Target a Specimen
        adds - is VOID, because R2 replaced the blanket surcharge with
        Target = combined Value - Experiment number. Proposed instead:
        "once per game, treat a revealed Specimen as Value 2 for the
        Target", which is the same idea and worth 3 Target once.
        MODELLED, and the one card that moves this tier - see R35b. Its
        CONDITION was the problem, not its reward, and the condition is
        what changed on 2026-12-11: the card asks for a completed
        Experiment that GRAFTS a Specimen now. See R35c.
      Acceptable Losses       unchanged, and now the strongest Note in the
        deck: choosing which part is reclaimed after a failure REFUNDS a
        pick, which is exactly what a claim costs. MODELLED, and its
        condition is met in only 21% of games, so "strongest in the deck"
        is about its text and not its contribution.
      Cross-Species Compat.   reward broken - no Rat holds Upgrades and the
        grafts are already shared. Proposed: "once during the battle, also
        use the graft you set aside this round", which is a real reward now
        that two are revealed. MODELLED as the set-aside graft's DAMAGE and
        not its dice cap; needs GRAFT_REVEAL 2 or nothing is ever set
        aside. Met in 19% of games, spent in 6%.
      Controlled Failure      condition fine; a zero-dice pass still hands
        the old Tyrant the better part. The reward acquired a hidden cost,
        because the Experiment deck IS the clock and discarding a card
        pulls Wake-Up closer. Proposed: draw the replacement from the
        undealt reserve, as R3 does for Performance Trial, so the clock and
        the 6-8 window are untouched. MODELLED. Its CONDITION was what was
        wrong with it, not its reward: "deliberately committing zero
        dice" was met in 4% of games and 0% once the other five Notes
        competed for the appetite, because the move it asks for costs
        about five points and the reward is worth one. Changed on
        2026-12-11 to "Claim after failing 2 Experiments in a row", which
        the reward now follows from - fail twice and you may throw the
        next Experiment away. See R35d.
      Red Means Go            its reward says "rather than setting it
        aside", which is still true in the lab but not in the battle, where
        R21 has Red exhaust. Proposed second use: "once in the battle, Red
        is set aside instead of exhausting" - worth about a free die, and
        it teaches the rule. MODELLED, battle half only: the lab half is a
        NO-OP here, because recover() clears red_aside at the end of every
        Experiment, so a Red set aside in the lab is back before anyone
        wants it. Met in 15% of games and spent whenever claimed.

      ALL SIX ARE MODELLED AS OF 2026-12-11 (R35b). Until that day the
      other four were declared here and written nowhere, which was honest
      and harmless while the CARDS still printed the retired game's
      wording: a reward that is not implemented and a reward that cannot
      fire come to the same number. The overlay was transcribed to R33-R35
      that morning, so the cards began promising six rewards and the
      declaration stopped being harmless. NOTE_CARDS_ON and
      NOTE_REWARDS_ON set to ("Acceptable Losses", "Unexpected
      Resilience") restore every figure measured before it.

  R35b WHAT WRITING THE OTHER FOUR DID TO TIER III, and it is the
      OPPOSITE of what the omission log predicted. Standard, pre-hero,
      great third, seeds 11/23/47 at 1500 games each:

                            two rewards    all six
          not claimed           26.9%        26.9%
          hoard 1 / hoard 2     17.9/17.7    16.9/9.6
          spend 1 / spend 2     27.1/25.5    21.3/18.3
          Notes claimed, 2 arm   1.16         1.91

      THE PRICE GOT HARDER, NOT THE REWARDS STRONGER. A figure measured
      through two rewards was called a lower bound here, on the reasoning
      that unmodelled rewards make the game read harder than it is. That
      was wrong, and the claims column says why: with four of the six
      conditions unreachable the Rats could not FIND two Notes to claim -
      1.16 of an appetite of 2 - so half the price went uncharged. Six
      live conditions fill the quota (1.91), every claim costs a pick, and
      the tier bites.
          This is the first time the model has come near the price this
      project once published - "about 6 points of win rate and a second
      about 9 more", printed to players until 2026-11-25 and withdrawn,
      NOT something any rulebook says now. Hoarding reads -10.0 then -7.3
      MORE against -9.0 then -0.2 more before, where the second Note was
      nearly free because it was nearly unclaimable.
          AND BOTH HALVES OF THAT SENTENCE WERE WRONG WHEN FIRST WRITTEN,
      the citation and the arithmetic. It compared CUMULATIVE drops with
      an INCREMENTAL target: "a second about 9 more" is 9 off the first
      Note, not off not claiming at all. Every figure in this block is
      incremental now.

      ONE CARD DOES ALL OF IT. Each Note alone, with one Note of appetite,
      1500 games on each of the three seeds:

                                    claimed  spent   great
          Unexpected Resilience        0.98   0.93   26.3%
          Successful Integration       0.92   0.60   18.5%
          Acceptable Losses            0.21   0.05   27.3%
          Cross-Species Compat.        0.19   0.06   24.3%
          Controlled Failure           0.04   0.04   25.8%
          Red Means Go                 0.15   0.15   24.8%

      SUCCESSFUL INTEGRATION WAS A TRAP. Raised with Jon on 2026-12-11
      and changed on his word the same day; R35c has the condition that
      shipped and what choosing it cost. What follows is the card as it
      was printed until then, which is what SI_CONDITION "graft"
      restores. Its old condition - "Claim when the Prototyrant has a
      Specimen grafted" - is a BOARD STATE that is true
      in 92% of games, so it is not a condition at all: the Note is
      claimed, the pick is paid, and the reward (one Specimen read as
      Value 2, about 3 Target once) is worth a fraction of what a pick is
      worth here, which this file measures at about 7 points. Alone it
      costs 8.4 points of great lab. Drop that one card and the five
      others together move the tier by NOTHING - spend 2 reads 25.5% at
      1.31 claims, which is the old figure to the decimal. The fix is on
      the card, not in the model: a condition the board does not satisfy
      for free. R35c is the one that shipped.
          It is not the spending policy. SI_SPEND_AT 1 / 2 / 3 reads
      17.7 / 18.3 / 15.4, where 3 means never spending it, so the reward
      is worth something and the claim is worth less.

      TWO CONDITIONS ARE ALL BUT UNREACHABLE and are worth saying out
      loud rather than leaving in a firing column:
        Controlled Failure  met in 4% of games, and that figure was
          this module's own incapacity: attempt() could not commit zero
          dice on purpose at all. R35d gives the Rats the move and
          measures it. Deliberate passing is the worst play in the lab at
          every rate it happens, so the card asked about five points for
          a reward worth one and sat unclaimed. THE CONDITION WAS CHANGED
          the same day - "Claim after failing 2 Experiments in a row" -
          and the card is spent 0.10 times a game now.
        Red Means Go  met in 15%, and the printed conjunction - Red
          provides the completing success AND another Rat's die also
          contributed - is UNREACHABLE as this module's attempt() is
          ordered: it rolls Red only while short and borrows only while
          still short, so Red completing it means no borrow was asked
          for. Implemented as the table reading instead, that Red was
          NECESSARY to the total. See attempt().

  R35c SUCCESSFUL INTEGRATION'S CONDITION, changed on 2026-12-11 and the
      only card text any of R35b touched. Five candidates, Standard,
      pre-hero, great third, seeds 11/23/47 at 1500 games each, with the
      other five Notes live throughout:

          condition      none  spend1 spend2   hoard1 hoard2  claims
          graft         26.9%   21.3%  18.3%    16.9%   9.6%    1.92
          two_grafts    26.9%   22.9%  19.1%    17.7%  11.6%    1.68
          fail          26.9%   25.1%  19.9%    17.0%  11.3%    1.81
          success       26.9%   23.8%  18.7%    16.4%  11.0%    1.91
          integrate     26.9%   22.3%  17.5%    17.1%  10.3%    1.80

        graft       the card until today: the Prototyrant has a Specimen
                    grafted - a board state, true in 92% of games
        two_grafts  the same state with the bar at 2
        fail        after failing an Experiment that revealed a Specimen
        success     after completing one that revealed a Specimen
        integrate   after a Rat completes an Experiment AND grafts a
                    Specimen - what shipped

      THE WIN-RATE COLUMNS DID NOT DECIDE THIS AND COULD NOT. Every gap
      in that table is a point or two, and this module's own warning puts
      a third of 1500 games at about 2.5 points a sigma - 1.4 over three
      seeds. Six seeds on the two that mattered read +0.0 / +1.2 / -0.4 /
      -0.1 / +1.0 across the five arms, standard errors 0.4 to 0.8, so
      "integrate" does not re-price the tier. That is what made it safe
      to print: AGENTS.md says these numbers are simulation-calibrated,
      and this change leaves them where they were.

      WHAT DECIDED IT WAS THE CARD. Three reasons, none of them a
      percentage:
        * it is the card's own NAME. Successful Integration asks for a
          successful integration.
        * five of the six Notes print "Claim AFTER" and name an event.
          This was the only "Claim WHEN", and the only one a player could
          satisfy by doing nothing.
        * the condition costs a BOARD DECISION. On a success the Rats
          choose which revealed part to graft, so taking the Specimen can
          mean passing a stronger Modification - a real price, paid in
          the game's own currency, and self-tracking on the table because
          the grafted parts are face up in front of the Prototyrant.
      The claims column is where it shows: 1.92 falls to 1.80 at a
      two-Note appetite, so the second Note has to be earned.

      ONE EXPERIMENT OF LAG, declared: note_claim runs BEFORE assign(),
      which is where a graft happens and where Acceptable Losses' reward
      has to fire on the failure that triggered it. So si_earned is set in
      assign() and read on a later Experiment. At the table the claim is
      immediate. Reordering the turn to fix a one-Experiment delay would
      move Acceptable Losses, which is a worse trade.

  R35d CONTROLLED FAILURE, looked at on Jon's word after R35c and CHANGED
      on it the same evening. It now reads "Claim after failing 2
      Experiments in a row"; CF_CONDITION "pass" restores the printed
      card and every figure older than that. The card was DEAD rather
      than a trap, which is the opposite failure to Successful
      Integration's and wanted a different remedy. The investigation that
      found it follows, because the reasoning is the point and not the
      verdict.

      FIRST, THE 4% WAS THIS MODULE AND NOT THE CARD. "Claim after
      DELIBERATELY committing zero dice" asks for a move attempt() could
      not make: it commits whatever the active Rat holds and stops, so
      every zero-dice Experiment here was a FORCED pass, a Rat with
      nothing left. CF_PASS gives the Rats a deliberate one. The strictest
      possible version - pass only when the Target is out of reach on
      maximum rolls, Red and a borrow included - arises 0.01 times a game,
      so it settles nothing on its own, and CF_PASS "unlikely" is the test
      a player would really use: pass when the attempt is expected to fall
      short by CF_PASS_MARGIN.

      THEN THE ANSWER, AND IT IS FLAT. Standard, Tier none, so no Note can
      be claimed and nothing can flatter the move, seeds 11/23/47 at 1500
      games:

          pass policy          great   win%   passes/game
          never                48.0%  21.3%      0.00
          expected to fail     14.1%   4.8%      1.57
          ...by 1 or more      31.7%  12.4%      0.71
          ...by 2 or more      43.2%  18.2%      0.25
          ...by 3 or more      47.1%  20.6%      0.05

      Deliberate passing is the worst move in the lab, monotonically, at
      every rate it happens. Not because the dice are wasted - recover()
      pays the active Rat whether it committed or not, so a pass keeps
      less than it looks - but because the Experiment DECK IS THE CLOCK.
      A pass burns a turn, forfeits the graft, and under ZERO_DICE_NO_GRAFT
      lets the old Tyrant retain the better part permanently. Three costs
      for one saved handful of dice.

      SO THE CARD ASKS THE PLAYER TO PAY ABOUT FIVE POINTS FOR ONE. Chasing
      it with the same policy, the card alone and one Note of appetite:

          chasing it           met   great
          not at all            4%   25.8%
          margin 0             97%    4.0%
          margin 1             82%    8.8%
          margin 2             49%   17.2%
          margin 3             21%   23.7%

      Reaching it half the time costs 8.6 points of great lab. Its reward -
      discard a revealed Experiment, replace it from the undealt reserve -
      is worth about 1. There is no rate at which claiming this card is
      correct play, which is why it sits at 0% in the real deck rather
      than hurting anyone: a player simply never claims it. The deck ships
      six Research Notes and five of them are live.

      TWO ALTERNATIVE CONDITIONS MEASURED, reward untouched, under
      CF_CONDITION. The card alone, one Note of appetite:

          condition      met   spent   great     in the real deck
          pass (printed)  4%    0.04   25.8%     met 0%, great 17.5%
          all_in         93%    0.75   17.5%     met 56%, great 17.9%
          two_fails      40%    0.25   24.8%     met 18%, great 21.3%

        all_in     after committing every one of the active Rat's
                   available dice to an Experiment and failing it. MET IN
                   93% OF GAMES, which is Successful Integration's defect
                   exactly - a board state wearing an event's clothes -
                   and it costs 8.3 points. Measured so it could be ruled
                   out, and it is ruled out.
        two_fails  after failing two Experiments in a row. 40% solo, 18%
                   in the deck, about a point. This is the one that
                   behaves like a condition. Its theme is weaker: two
                   failures in a row is a failure that happened, not a
                   failure you controlled, and it leans on Acceptable
                   Losses' territory (three failures in one rotation).

      WHAT IS NOT MEASURED HERE is the third option, which is to leave the
      condition and pay for it: the pass costs about 5 points, so a reward
      worth 5 would make it a real move rather than a dead card. That is a
      design job and not a dial, because nothing in the current reward
      vocabulary is worth 5 points once a game. Jon took two_fails.

      THE DECK AS IT NOW SHIPS, both conditions changed (R35c and this
      one), Standard, pre-hero, great third, seeds 11/23/47 at 1500 games:

          arm                  great   claims    before R35c/R35d
          not claimed at all   26.9%     0.00    26.9%
          hoard 1 / hoard 2    16.5%  /  8.1%    16.9% /  9.6%
          spend 1 / spend 2    24.7%  / 21.3%    21.3% / 18.3%
          Notes claimed, 2 arm            1.87    1.92

      Monotone on both readings, which is the test tiers() ends on.
      SPENDING GOT CHEAPER - -2.3 and -5.7 against -5.6 and -8.6 - and
      that is the sixth reward finally arriving: Controlled Failure is
      spent 0.10 times a game where it was spent 0.00. The deck ships six
      live Notes for the first time.
          HOARDING, which is the campaign's reading and the figure to
      trust, costs 10.4 points and then 8.4 MORE. Against the 6-then-9-
      more this project printed to players until 2026-11-25, the SECOND
      Note is on target and the first is about four points steep. That is
      the open number, and it is a smaller one than it looked: the
      sentence this was first written against compared cumulative drops
      with an incremental target and read -18.8 for the second Note.
          THE TARGET ITSELF HAS NO STANDING, which is the larger finding.
      No rulebook prints a percentage - none of the four, by a rule
      check_app_sync has enforced since 2026-11-26 - so 6-and-9 is a
      withdrawn design intent and not a measurement anything is pegged
      to. Whether 10.4 is too steep is a design question with no external
      referent, and Jon's.
          HE ANSWERED IT ON 2026-12-11: leave it. R35e is the measurement
      that asked, and the price is CLOSED - not unexamined, not inherited,
      and no longer the open number at the end of this block.

      R35e  ...AND IT WAS ASKED, AND THE ANSWER IS NO. 2026-12-11.
      Jon asked for the first Note's price to come down. It cannot,
      and the reason is worth more than the attempt.
          THE EXISTING DIALS BRACKET IT BADLY. Hoarded, Standard,
      pre-hero, 1500 games a cell, seeds 11/23/47:

          price                       0      1      2    1st   2nd more
          the pick (shipped)      26.9%  16.5%   8.1%  -10.5      -8.3
          a banished die           26.9%  24.4%  23.7%   -1.8      -0.7
          two debts may stand      26.9%  17.0%   9.2%   -9.2      -7.8

      Seventeen dice go in the pool, so losing one is nearly nothing.
      There is no setting between them.
          SO A THIRD PRICE WAS BUILT, and it is the one the dial's own
      comment always described: charge the CHOICE alone. Losing the pick
      costs two things, not one - the Rats graft the worse part AND the
      better is retained for good, because assign() pays the debt with
      ok = False and `ok` is read again by BOTTOM_ON_SUCCESS. Charging
      only the first lands the first Note at -6.6, which is the withdrawn
      intent's -6 almost exactly.
          AND IT BREAKS THE RULE THIS MODULE ENDS ON. Spending one Note
      then reads 30.3% against 26.9% for not claiming at all: +3.3, the
      tier making its own game EASIER. That is the defect tiers() exists
      to catch and the one this morning's work removed, reappearing by
      the other door. Charging the choice alone for the FIRST Note only -
      which escalates, and is one line of Tier III rules rather than six
      new cards - reads 30.3% too, because it is the same first Note.

          spend 1 against not claiming     shipped  -2.3
                                        choice alone  +3.3
                                       first-only    +3.3

          THE PRICE IS NOT ARBITRARY, THEN: it is roughly the floor at
      which a Note still costs something to use. The rewards got MORE
      valuable this morning - four of the six fired for the first time,
      claims went 1.16 to 1.87 - so the price had to rise with them.
      6-and-9 was written for a deck in which two rewards of six did
      anything, and it does not describe this one.
          AND THE SHAPE THE INTENT WANTED IS ALREADY THERE, on the
      reading a player actually experiences. Hoarding decays, -10.5 then
      -8.3. SPENDING ESCALATES, -2.3 then -3.4 more, which is the
      6-then-9-more shape. The complaint was against the column nobody
      plays.
          DEBT_RECLAIMS STAYS, defaulting True, because the measurement
      should be reproducible and not retold. It is print-faithful by
      default - rules/bat.html retains the better Splice on a failure -
      and check_app_sync pins BOTH the routing line and the default, so
      the softer price cannot ship without the book changing with it.
      Fingerprinted against the previous commit: identical on all six
      cells, picks_lost and reclaimed included.
          AND JON LEFT IT AT 10.5 the same day, on these figures. The
      price is a decision now rather than a leftover, so a future run that
      finds it steep should re-read the spend column before re-opening it:
      that is where the cost of a Note is actually paid, and it is -2.3.

      tiers() prints 26.2 / 25.0 / 21.0 on seed 11, where the card as
      printed gave 26.2 / 23.8 / 15.8.

  R42 THE TWO MOTTLE CARDS, 2026-12-11, on Jon's word after he read an
      audit of all eight Lab Rat abilities against rules/bat.html. Four
      did not survive it; these two are the ones he took. NEITHER FIX
      TOUCHED A MODEL - one was a card catching up with the code and the
      other was the BOOK catching up with the card - so every figure in
      this file, in bathero.txt and in peg's BAT row stands unmoved.

      SIDE B, SPECIMEN ADAPTATION: the referent. See R11. The question was
      never whether to change it - "each Specimen Mottle holds" counts
      nothing a player can point at - but what it should count. Three
      readings, measured per Experiment MOTTLE RUNS, which is the
      denominator that matters because Mottle is one Rat of four and runs
      about 23% of them (so divide by 4.3 for a per-lab figure):

          reading                        extra dice   pays on
          grafted onto the Prototyrant         1.88     86.0%
          ...gated on "completes"              1.53     69.1%
          revealed this Experiment             0.57     49.4%
          ...gated on "completes"              0.40     35.7%
          Side A, for scale (flat +1)          0.49     49.4%

      AND THE OBVIOUS READING IS THE WRONG ONE. "Revealed this Experiment"
      is the bounded, tidy answer - 0 to 2, keyed to the same reveal Side A
      already reads - and it makes Side B A COPY OF SIDE A. 0.57 dice
      against 0.49, and on the ladder it is not even distinguishable:
      8000 games a cell, everything else Side A, hero on, great third,

          arm                      Easy   Stand    Hard   Nobul
          side A, as it ships     70.2%   52.1%   37.0%   18.5%
          side B, revealed only    +0.1    -0.0    -0.7    +0.1
          side B, grafted (R11)    +1.8    -0.5    +1.2    +2.9

      and the grafted reading holds its direction on two more seeds -
      +0.1 / +2.9 / +3.8 / +2.2 on seed 11 and +3.3 / +0.6 / +2.9 / +4.8
      on seed 47, each against its own Side A. Mean lift +1.3, +2.3 and
      +2.9: a real card of about the size of a Prototyrant face (+1.6 to
      +3.3), which is the only yardstick this set has for one side of a
      card. NOT A PLACEMENT - one shared stream an arm, ranking only, and
      the arms diverge as soon as a branch draws a different number of
      rolls, which is why three seeds and not one.

      A B side worth +0.1 on three rungs is not a choice, and Whiz & Mottle
      pick the Prototyrant's FACE with these sides - so a side nobody can
      tell apart from its twin costs the composition a real decision. The
      grafted reading RAMPS: nothing on the first Experiment, about three
      dice by the last, and 1.88 against Side A's flat 0.49 is four times
      the dice for +1.3 of win rate, because late-lab dice are pooled at
      Wake-Up anyway. That is the pair: A steady, B an engine that starts
      cold.
          "COMPLETES" WENT WITH IT. The word means a SUCCESS everywhere
      else in this set - the Research Notes are written on it and
      check_app_sync pins one of them to it - and recover() has never been
      gated on `ok`: lab step 9 recovers on a failure too, which is what
      the zero-dice Experiment is for. Side A of the same card already
      says "this turn". Keeping the word would have been a model change
      worth -0.35 dice an Experiment for no reason but the word.

      SIDE A, EXPERIMENTAL SUBJECT: not the card's fault. Its "+1 STR for
      that Experiment" is the one effect in the set that moves a Rat off
      STR 2, and rules/bat.html named STR EXACTLY ONCE - "STR 2 gives a
      second Strategy roll here too" - in the BATTLE, where Lab Rat
      abilities do not apply and the Rats have left the table. The lab
      phase never said it had Strategy rolls at all; the only hint was a
      parenthesis under Borrowing, "before either Strategy roll". So STR 3
      had no printed meaning and the clause was unplayable rather than
      weak, and the same hole swallowed Acute Hearing, Predatory Focus and
      Echo Bat, which all grant +1 STR in a battle where nothing is given
      a STR to add it to.
          THE MODEL ALREADY GRANTED THE ROLL, so the fix was one paragraph
      in the book and NOT a line here. attempt() does `phases += 1` for
      it, and it is nearly dead there for a reason that is the policy's and
      not the rule's: phase 0 commits avail[:99], so the bench is empty
      before the extra roll begins. Counted over 2000 games a rung, the
      clause is granted on 9.0% of Experiments and can reach a die on
      0.42% of them - the cap-2 Experiment, the only one that leaves
      anything behind. A player holding dice back gets the value the
      policy cannot.
          AND THIS IS WHY IT WAS NOT CUT. Deleting the branch to match a
      card that no longer printed it would have changed the stream in that
      0.42%, and bathero.py asserts the hero placement at TOL = 0.05 -
      exact to the printed decimal. A dead-on-arrival clause is not worth
      re-placing the hero at 20,000 games a cell a face. The book defines
      STR instead, the card stands, and nothing moves.

      WHAT THE AUDIT FOUND AND JON DID NOT TAKE, so it does not read as
      settled. THE TWO FIDGET ITEMS WERE TAKEN the next day and R43 below
      is what they came to: the "Strategy phase" / "Strategy roll" split
      on five cards, and "basic hit" with a lab that never priced a hit
      against a Crit. WHOSE DICE STEP 9 RECOVERS WAS TAKEN on
      2026-12-13 as well: see R45, which also carries a contradiction
      inside the book that was found while reading that step. THE HP
      EVERY RAT PRINTED WAS TAKEN the same day and is R46, the last
      wording item of the five, and PIERCING HORN'S DEFENSE BYPASS - the
      one the audit called a decision rather than a wording item - was
      taken that evening and is R47. What that leaves open here is TWO
      things and neither is a wording one. First, rules/bat.html promises
      a second Strategy roll in the BATTLE that this module does not
      implement and had not declared as an omission until that audit;
      closing it means re-placing the hero at 20,000 games a cell a face,
      since the dice cap is the binding constraint there. Second, added
      2026-12-13: the book says the Tyrant's bag holds six dice and never
      says WHICH six. R49 made that gap load-bearing by fixing the draw to
      the printed random one, so the composition this module invented -
      two purple, two blue, one green, one yellow - is now read by every
      attack instead of only its purple end.

      AND THE OVERLAP WITH ACCEPTABLE LOSSES was weighed and kept: three
      failures inside one four-Rat rotation against two in a row. Neither
      implies the other, and they measure 21% and 40% apart. The theme is
      the weaker half of this choice and was known when it was made - two
      failures in a row is a failure that happened, not one you
      controlled. What recommends it is that the REWARD now follows from
      the condition: fail twice and you may throw the next Experiment
      away.

      AND A BASELINE THAT NO LONGER REPRODUCES, found on the way: the
      multi-seed row further up this docstring - 31.9 not claimed, 22.7 /
      21.6 hoard, 29.6 / 30.7 spend - does NOT come back. The same dials,
      the same seeds and the same 1500 games read 26.9 / 17.9 / 17.7 /
      27.1 / 25.5 today, about 5 points lower across every arm, with the
      STEPS between arms intact. The 4000-game great-lab row above it
      (25.3 / 27.2 / 23.9) does reproduce - tiers() prints 26.2 / 27.2 /
      24.6 - so the model has not drifted and that one row was measured
      on a basis nothing here records. Treat it as HISTORICAL, like
      peg.py's BAT row since 2026-12-08, and read the table in this block
      instead. NOT CHASED FURTHER: it is a row, not a rule.

  R43 FIDGET'S TWO SIDES, 2026-12-12, on Jon's word after the same audit.
      TWO WORDS THAT WERE NOT IN THE GAME, and a card that could not be
      priced without one of them.

      "STRATEGY PHASE" WAS NEVER A TERM. Five cards used it - Resource
      Depletion Study, Reliability Trial, Jury-Rig, Open Audition and
      Standing Order - and not one of the four rulebooks had ever
      contained the phrase. R42's own note got this wrong in the
      reassuring direction: it said all four books say "Strategy roll",
      and in fact bat.html says it three times, nap.html five, aos.html
      once, and NRJ'S BOOK SAID IT NOWHERE. NRJ called the step "Strategy,
      twice" and named the two throws nothing, so The Steward's "take a
      third Strategy phase this session" asked for a third of something
      the book had no first of. All five cards say "Strategy roll" now,
      nrj.html names its two, and check_app_sync.py refuses the old word
      in any family while requiring the new one to be defined in the book
      of every family that prints it.

      "BASIC HIT" WAS NEVER A TERM EITHER, on Serrated Claws and on
      Fidget's Side B, and the lab was the one place in the set that did
      not price the faces. aos.html says "a hit is 1 success, a Crit is
      2", nrj.html the same, BAT's BATTLE says "every hit is 1 damage and
      every Crit is 2" - and BAT's LAB said only "Hits and Crits count
      toward the Target". Fine Tuning rerolls a basic hit and keeps the
      original if the reroll misses, so the hit already rolled is a floor
      and the whole card is the difference between a hit and a Crit: with
      that difference unprinted it was a reroll with no stated upside.
      The lab prices both now and defines the term, which Serrated Claws
      had been leaning on too. NO CARD TEXT CHANGED FOR SIDE B and none
      needed to - the defect was the book's, as Mottle A's was.

      WHAT THE TWO SIDES ARE WORTH, 2000 games a rung, hero on, all four
      rungs, denominator the Experiments FIDGET runs (17,124 of them):

        side A  Jury-Rig      granted on 23.2%, pays 0.99 a grant, 0.23
                              an Experiment - and 21.5% of those grants
                              had no miss to reroll, so the card as
                              PRINTED is worth about 0.18
        side B  Fine Tuning   granted on 19.2%, pays 0.17 a grant (1/6,
                              which is theory: every colour has exactly
                              one Crit face), 0.03 an Experiment

      SIDE A IS WORTH SEVEN TIMES SIDE B, and that is the finding. Both
      are once an Experiment, neither has a downside, and Side B was
      playable after the two words were fixed and still not worth taking
      for the lab - which is what R36 said before either word existed and
      why it raised the question rather than answering it. RAISED AGAIN
      HERE, and ANSWERED THE NEXT DAY: see R44. The figures in this block
      are the card as it stood on 2026-12-12 and are reproducible through
      FINE_TUNING = "reroll".
          A LADDER SWEEP CANNOT SETTLE A SIDE B. The gap between the
      candidates was 0.16 successes an Experiment and Mottle's sweep at
      8000 games a cell moved cells by 1 to 3 points between seeds, so the
      per-Experiment statistic above is the instrument and the win rate is
      not. That is why no ladder row appears in R44 either.

      AND THE JURY-RIG OVER-GRANT GOT A DIAL, not a fix: JURY_NEEDS_MISS,
      False, with the measured 21.5% beside it. jury_rig is Side A, the
      default, and therefore inside every published BAT figure, so paying
      it honestly would re-place the hero. The gate drops the gain and
      still consumes the roll, so the DEFAULT reproduces every figure
      exactly - tiers() reads 26.2 / 25.0 / 21.0, unchanged.
          IT IS NOT A FREE DIAL, which is the reason it is one. Turned on,
      the same 1500 games read 29.4 / 22.4 / 19.4: paying the card as
      printed takes about 0.05 successes an Experiment off Fidget, and
      that is enough to change which games reach the great third and to
      STEEPEN the tier's price (-7.0 then -3.0 a Note, against -1.2 then
      -4.0 shipped). So this is a difficulty change and not bookkeeping,
      and closing it properly means re-placing the hero and re-measuring
      the tier. MEASURED BEFORE IT WAS WRITTEN DOWN, after a first draft
      of this block asserted the two were equal on the reasoning that the
      stream does not move. The stream does not move; the OUTCOMES do.

  R44 FINE TUNING BECOMES A CERTAINTY, 2026-12-13, on Jon's word after
      reading R43's figures. The card now prints "Once per Experiment, one
      of Fidget's basic hits counts as a Crit."

      WHAT IT REPLACED, and why: "reroll one of Fidget's basic hits, and
      if the reroll misses retain the original". The hit already rolled
      was a floor, so the card paid +1 exactly when the reroll crit - one
      face in six on every colour - and R43 measured it at 0.03 successes
      an Experiment against Side A's 0.18 as printed. A seventh. The
      Prototyrant's face is read off the Rats' A/B composition, so a side
      nobody would pick does not merely sit there: it takes a real
      decision out of the composition.

      WHAT IT IS WORTH NOW, same harness, 2000 games a rung, hero on, per
      Experiment Fidget runs:

        side A  Jury-Rig      fires on 23.2%, pays 0.99 a grant, 0.23 an
                              Experiment as modelled and about 0.18 as
                              printed (R43: 21.5% of its grants have no
                              miss to reroll)
        side B  Fine Tuning   fires on 18.6%, pays 1.00 a grant exactly,
                              0.19 an Experiment

      SO THE TWO SIDES NOW COST THE SAME AND BUY DIFFERENT THINGS, which
      is the whole point of the pair. Side A is a gamble on a die that
      pays 0, 1 or 2 and fires whenever Fidget ends short; Side B is a
      certain +1 that needs a basic hit to already exist. The firing rates
      say it: A covers the Experiment where everything missed and B does
      not, B pays exactly when the dice were mediocre rather than bad. The
      4.6-point gap between 23.2% and 18.6% IS that difference and nothing
      else - both arms are "Fidget ended short", and only B also wants a 1
      on the table.
          THE "RETAIN THE ORIGINAL" CLAUSE WENT with the reroll, because a
      certainty has nothing to retain. The card is one sentence now.

      NOTHING PUBLISHED MOVED. RAT_ABILITY assigns Side A to every Rat, so
      no run here plays a B side unless that list is changed by hand:
      tiers() reads 26.2 / 25.0 / 21.0 before and after, and the hero
      placement bathero.py asserts at TOL = 0.05 never reaches this branch.
      The reroll survives as FINE_TUNING = "reroll", which is what every
      figure in R43 was measured through, and check_app_sync.py now holds
      the card's wording against the dial in both directions - the reroll
      arm included, so the dial cannot be quietly deleted.

  R45 WHOSE DICE THE RECOVERY STEP DRAWS FROM, 2026-12-13, the third
      finding of the Lab Rat audit and the last of its wording ones.

      STEP 9 GAVE THE NUMBER AN OWNER AND THE DICE NONE: "Recover dice
      equal to the active Rat's REC", and nothing after it. Six cards ride
      on that step without naming one either - Rapid Metabolism, Neural
      Overclock, Echo Bat, Regenerator Newt and both Mottle sides all say
      "recover N additional dice this turn" - so the one sentence that
      could have settled it was the one sentence that did not. Everywhere
      else in the set an owner IS named as soon as it is not the default:
      Whiz B says "one of Whiz's exhausted dice", Independent Funding says
      "the lender recovers 1 die", Bone Plating says "the active Rat
      recovers 1 less". The habit was there; the default was missing.

      THIS MODULE HAS ALWAYS DRAWN FROM THE ACTIVE RAT'S OWN, and the book
      says so now. MEASURED FIRST, because the other reading - any Rat's,
      freely chosen - is WEAKLY DOMINANT: the strict one wastes recovery
      whenever the active Rat has fewer exhausted dice than its REC, and
      the loose one never does, so it could only inflate. Over 2000 games
      a rung, per lab turn:

        recovery asks for          1.76 dice
        the active Rat can pay     1.72
        any Rat could have paid    1.75
        turns where it falls short 3.1%

      SO THE AMBIGUITY WAS WORTH 0.03 DICE A TURN. The active Rat has just
      committed, so it nearly always holds more exhausted dice than its
      REC, and the waste case is rare. A great-third sweep at 6000 games a
      cell on three seeds puts the loose reading +1.2/-0.4/+1.4/+2.0 then
      -0.7/+1.8/+0.6/+1.6 then +3.2/-3.3/+1.9/+0.4 - both signs, cells
      moving by 3, a mean inside its own noise. IT CANNOT RESOLVE 0.03
      DICE A TURN and the per-turn count can, which is the same lesson
      R43 and R44 record and the third time it has decided a question
      here. The wording fix was therefore free, and that is a finding
      about the rulebook rather than about the game.

      AND THE BOOK CONTRADICTED ITSELF ABOUT RED, found while reading the
      step above it. The lab sequence said "Exhaust the committed personal
      dice AND THE RED DIE"; the Red die section says "in the lab, after
      Red is used it is set aside RATHER THAN EXHAUSTED". Nothing had to
      be decided - the Red die section, this module and Red Means Go's
      reward ("rather than setting it aside") already agreed, and only the
      sequence disagreed, so the sequence was wrong.
          IT IS A WHOLE DIE A TURN, not a quibble. Red is communal and
      belongs to no workbench, so an EXHAUSTED Red sits in no Rat's
      exhausted dice and step 9 as now written would never bring it back:
      one use and Red is gone for the rest of the lab. Set aside, it
      returns at the next Experiment to a non-active Rat, which is what
      attempt() does (red_aside = True) and what recover() undoes
      (red_aside = False) at the end of every Experiment.

      check_app_sync.py pins all four: the book naming an owner, this
      module restricting to it, the sequence and the Red die section
      agreeing, and recover() being the thing that clears the set-aside.
      Six mutations, six caught, including both ways the model can widen.

  R46 THE HP EVERY LAB RAT PRINTED, 2026-12-13, the last wording finding
      the audit of 2026-12-11 left open. Every face printed a statline -
      "HP 1 | STR 2 | REC 2" on Rummage and Fidget, HP 2 on Whiz and
      Mottle - and nothing in the game read the first number. THE BOOK
      SAYS SO ITSELF, in the Wake-Up step that sets the Prototyrant's
      Health: "It is the Prototyrant's alone: there is no Health per Rat,
      and no Rat is ever knocked out." The card asserted a stat its own
      rulebook denied, on a card whose other two numbers are both live -
      STR is defined and Mottle's Side A moves it, and step 9 spends REC
      by name.

      IT CANNOT BE READ EVEN IN PRINCIPLE, which is what made this a
      wording fix and not a balance one. Damage only ever lands in the
      Tyrant battle, and the battle is the phase the Rats are not in:
      "Prototyrant fights alone: there is no active Rat". choose_rat()
      hands back rats[0] for every battle round once the hero fights, so
      apply_attack's `rat` is not a choice the game makes - there is no
      Rat for a blow to hit. A per-Rat Health track has no REFERENT here,
      not merely no value.

      MEASURED THREE WAYS FIRST, because "nothing reads it" is a claim.

      WHAT ENDS A BATTLE AT ALL, from whylose.py, 1200 games a cell a
      face, great third, shares of that third's LOSSES:

          rung         losses   health   clock
          Easy            415     5.8%    94.2%
          Standard        699     0.6%    99.4%
          Hard            912     0.1%    99.9%
          Nobulous       1176     0.0%   100.0%

      The clock decides it. Health decides 1.6% of Easy's games and 0.0%
      of Nobulous's, which is the figure R37 already rests on - it is why
      none of the four Prototyrant faces is a toughness face.

      WHAT THE PRINTED NUMBERS WOULD BE WORTH IF READ, 3000 games a cell,
      hero on, great third:

          pooled 12 (shipped, the book)   70.3 / 54.8 / 36.5 / 18.5
          per-Rat 1/1/2/2, READ           67.4 / 54.7 / 38.6 / 17.2
          pooled at the printed total 6   61.4 / 47.5 / 37.5 / 18.5

      The per-Rat arm moves cells -2.9 / -0.1 / +2.1 / -1.4 and across
      seeds 11 and 47 it moves them the OTHER way on Easy and Standard,
      so reading the cards is inside seed noise - which follows from the
      table above rather than surprising it. The printed TOTAL is a
      different story: pooling at 6 costs -8.9 and -7.2 on the two rungs
      Health can still reach, so SHARED_HP_START = 12 is a tuned number
      and not a sum of the cards. Nothing derives the 12 from them.

      AND A SHADOW TRACK INSIDE THE SHIPPED GAME, which changes nothing
      and so needs no arm: 4.63 damage a battle reaches Health over 2.75
      blows, and under the printed per-Rat numbers that knocks out 1.00
      Rat a battle, in 99.9% of battles, and ALL FOUR in 0.0% of them.
      Read literally the cards describe a game that banishes a quarter of
      the Rats' dice almost every battle and never once loses by it,
      because rats_beaten() needs all four down. Punishing and never
      decisive. That is the strongest reason the number is not merely
      inert but actively misleading.

      THE DIAL STAYS. RAT_HP is still imported and still assigned in
      Rat.__init__, and SHARED_HP = False still plays the handoff's
      per-Rat game - every figure published before 2026-11-19 was
      measured through it. The house rule is that a retired behaviour
      keeps its dial; what left is the PRINT, not the model.

      THE PRECEDENT IS THIS GAME'S OWN. The Health Track card was retired
      on 2026-11-23 as "the one component in BAT that existed only to
      hold a number", and build_bat.py's note under it says why: "two
      things showing one number is how the printed game's core Health and
      its Buff HP came to be confused for each other in the first place."
      A second Health STAT printed on a component is that same bug. There
      is one Health in BAT and it belongs to the Prototyrant.

      check_app_sync.py pins it as a PAIRING rather than a ban - no face
      prints HP AND the book still denies per-Rat Health - because the
      denial is what makes the absence right; it checks the tuple's shape,
      since a re-added HP goes back in front of STR where a search of the
      effect text would never see it; it holds the dial's assignment and
      both arms of the branch that reads it; and it asserts that the
      set's three OTHER character cards still print all three stats, so a
      pass that tidied HP off one of those would fail instead.

  R47 THE DEFENSE UPGRADE PIERCING HORN COULD NOT BYPASS, 2026-12-13.
      The card printed "Add +2 damage. If you roll a Yellow hit or Crit,
      bypass one Defense Upgrade when assigning this attack." It was the
      last of the three strings naming the card on the RATS' side that
      soaks a hit, and the only one rules/bat.html said needed a battle
      decision rather than a rename; Crushing Blow and Predatory Instinct
      were settled on 2026-12-03.

      THERE IS NOTHING TO BYPASS, and that is the decision. The clause
      fires on the Prototyrant's ATTACK. On that side the wall is the old
      Tyrant's one exposed Splice: a Value a blow must meet in a single
      hit, with no absorber behind it. SPLICE_SOAK does not exist and
      never did - GRAFT_SOAK is the only soak table in this module, and
      its comment says "Defence cards only" about the GRAFT side. The book
      agrees from the other end: a Splice's printed effect is "used only
      if it was not destroyed", which places it in the retaliation step,
      so even a Defense Splice the old Tyrant retains cannot reduce the
      blow coming at it. The referent was not missing from the model. It
      was missing from the GAME, exactly as per-Rat Health was in R46
      that same morning.

      AND THE SAME RULING SETTLED CRUSHING BLOW AND DISSOLVED THIS ONE,
      which is what took ten days to see. Crushing Blow is a Tyrant
      Attack and faces the Rats, so "the card that soaks a hit" is the
      exposed graft and there was a referent to name. Piercing Horn
      faces the other way. The three stale strings shared a referent and
      NOT a direction, and the 2026-12-03 note grouped them by the first.

      SIX DEFENSE SPLICES HAVE THE MIRROR OF THIS PROBLEM and were left
      alone: "reduce incoming damage" in the old Tyrant's hands would
      have to apply to the very blow that decides whether the card
      survives, and the book only lets a Splice's effect fire once it
      HAS survived. SPLICE_DAMAGE holds five Power cards and no Defense
      card for exactly that reason, and it is right not to. That is a
      question about a category, not about one card's clause.

      IT COULD NOT BE REAIMED EITHER, which is why this is a cut and not
      a reword. Damage above a Splice's Value is wasted - nothing chips,
      nothing carries over - so every attack-side reading of "bypass"
      collapses into "+1 damage", and that is a new card rather than a
      decision about this one.

      THE CONDITION WAS ALL BUT DEAD BESIDES. Instrumenting the commit
      loop over 23,358 real attacks in the great third:

        colour   committed   lands a success
        purple       83.2%            80.7%
        blue         53.5%            37.4%
        green        32.8%            19.8%
        yellow        5.2%             2.1%

      3.43 dice an attack. Yellow is the weakest die in the set and the
      old Tyrant takes one of the four at setup, so the rider's condition
      held in about one attack in fifty. A live rule firing at that rate
      would not have been worth a new mechanic.

      THE +2 IS UNTOUCHED AND IS LOAD-BEARING, 3,000 games a cell:

        arm                            Easy   Stand    Hard   Nobul
        shipped: Piercing Horn +2     70.3%   54.8%   36.5%   18.5%
        priced out to nothing         64.1%   47.4%   32.8%   15.0%
        delta                          -6.2    -7.4    -3.6    -3.5
        seed 11 delta                  -5.7    -6.1    -4.4    -3.0
        seed 47 delta                  -5.6    -8.0    -2.0    -3.4

      So nothing here is a dial: this module modelled the flat +2 and
      never the bypass, and cutting the clause makes the card and the
      model of record agree for the first time. coverage.py's FIDELITY
      list LOSES a reduction rather than relabelling one - Piercing Horn
      came off it, and Serrated Claws and Reinforced Jaw stay on it.

      WHAT IT LEAVES, recorded so it is not found again as news: two
      Power Splices at Value 3 both worth +2, one flat and one on "at
      least one Purple hit is applied", a condition met in 80.7% of
      attacks. Reinforced Jaw therefore averages about 1.6 against this
      card's 2.0 - roughly 0.4 damage an attack at equal Value. A balance
      question if it ever reads as one, and not what this change was.

      check_app_sync.py drops the name-keyed exemption the sweep carried
      for the clause and pins the decision across its three owners, with
      the card's text read through the same table the sweep reads so a
      renamed card cannot satisfy it, and with the +2 held in BOTH damage
      tables, since the card acts from either side of the lab.

  R48 WHAT A RETAINED SPLICE CAN ACTUALLY DO, 2026-12-13, found by
      pulling on R47's loose end. rules/bat.html said "A Splice that
      survived applies its effect as well", and SIXTEEN OF THE
      TWENTY-FOUR Splices and Specimens cannot fire on that side of the
      table at all. Eleven Splices and five Specimens are written for the
      hand that holds dice, a Health track and a recovery step; the old
      Tyrant has none of those. Only five can act on the Rats, and every
      one of them is a damage adder - Serrated Claws, Reinforced Jaw,
      Piercing Horn, Titanium-Toothed Mole, Voltaic Mantis - which is
      exactly SPLICE_DAMAGE and why that table has five entries and no
      Defense card in it. Three more could act in print and are not
      modelled: Tripwire Tendons, Evasive Reflexes and Ghost Gecko, which
      tax the Rats' dice or their next attack.

      THE DEFENSE SIX NEEDED A RULING AND NOT A SHRUG, which is what
      separates them from the other ten. A surviving Splice STAYS EXPOSED
      - battle_round reads self.splices[0] and only pop(0) on a break - so
      it is attacked again next round, and "reduce incoming damage by 2"
      has a live reading the book did not deny: the next blow against it.
      Measured on a patched copy of this module, 3,000 games a cell, hero
      on, great third, against a shipped 70.3 / 54.8 / 36.5 / 18.5:

        arm                                Easy   Stand    Hard   Nobul
        the reduction arms once it has survived a blow
          the three flat cards             -1.2    -3.3    +0.1    -0.4
          all six Defense cards            -1.8    -4.0    -0.8    +1.5
        the card is simply tougher, from the first blow
          the three flat cards             -9.7   -15.0    -4.2    -3.8
          all six Defense cards           -30.9   -27.6   -20.5    -9.8

      THE SAME CARD TEXT, READ TWO WAYS, DIFFERS BY UP TO TWENTY POINTS AT
      A RUNG. The trigger is worth more than the rule. So the book now
      denies it outright - "a Splice's own damage reduction never defends
      it, however many blows it has turned aside" - and the shipped ladder
      is the one the figures were measured through. Nothing changed here:
      there is no WALL_SOAK dial, because there is no behaviour to restore.

      NOT TAKEN, AND PRICED SO IT CAN BE. The mild reading costs about a
      point on average and would move BAT's |off| from 2.3 to 1.9 or 1.6.
      Three things argue against taking it on this pass: it is a NEW RULE
      and not a reading of an old one; it adds a state to the battle that
      the Armor section's "neither kind chips" reads against; and three of
      the six Defense cards are colour-keyed and modelled nowhere, so half
      the category would ship unmeasured. Model Chromatic Plating,
      Reactive Shell and Prismatic Tortoise first if this is ever wanted.
      The harness is scratch work, not committed; its whole content is the
      four lines of the table above plus the trigger, and rebuilding it is
      a patched copy of this file with a per-Splice bounce flag.

      AND NOTHING WAS COUNTING ANY OF THIS. coverage.py read BAT Splices
      and Specimens as `sum(1 for t in bat.UPGRADE_EFFECTS if t !=
      NO_EFFECT)` - non-zero tuples in the RETIRED module - and so
      certified 16 of 16 and 8 of 8 while the OMITTED list below said the
      conditional clauses are not modelled. Both are repointed at this
      module and read 5 of 16 and 3 of 8; the set's headline moved from
      "2 of 274 printed card effects are not modelled" to 18 of 274. That
      is the third time the same shape has been caught - the Research
      Notes on 2026-12-11 and the Rat abilities before them - and the
      first time it was found by asking a question about the CARDS rather
      than auditing the claim.

  R49 THE TYRANT WAS NEVER ROLLING ITS OWN BAG, 2026-12-13, found on the
      way to R50. rules/bat.html has always said the Tyrant "draws dice
      equal to the exposed Splice's Value - never more than its six - at
      random, without looking". This module took the first `draws` of
      TYRANT_BAG, IN BAG ORDER:

        TYRANT_BAG = purple, purple, blue, blue, green, yellow

      so the draw was purple-first every time. No wall part has a Value
      above 5 - Splices 2/3/4, Specimens 4, Modifications 4 and 5 - so the
      prefix never reached the sixth die at all. Measured over 111,859
      dice, the bag's own colours came up:

                        prefix        printed draw
          purple         59.5%            33.3%
          blue           40.5%            33.4%
          green           0.0%            16.6%
          yellow          0.0%            16.7%

      TWO OF THE FOUR COLOURS IN THE BAG WERE NEVER ROLLED, in any figure
      this project has published. The draw was also simply stronger than
      the printed one, by +24.1% of expected damage at Value 2, +17.2% at
      3 and +13.8% at 4, which is every Splice in the game.

      THE BOOK AND THE LAB BOTH ALREADY SAID "AT RANDOM", which is what
      makes this a bug and not a design question: playtest/dist/bat.js
      picks `bag[floor(random()*bag.length)]` per die. Its draw is WITH
      replacement where the book's is without - "never more than its six"
      is a cap that only means anything if the dice leave the bag - so
      the lab is slightly off too, but it reaches every colour and this
      module did not. The lab is frozen and owns no rule; it is cited
      here as corroboration, not as a source.

      Fixed to rng.sample without replacement. BAG_DRAW = "prefix"
      restores every figure published before today. Worth, on its own,
      +0.8 / -3.3 / -1.6 / +1.3 and |off| 2.3 -> 1.7.

      WHICH SIX, ANSWERED 2026-12-14 BY READING THE BOOK AGAIN. The
      paragraph that stood here said the book never says which six dice
      the bag holds and that the two purple, two blue, one green, one
      yellow was this module's invention. BOTH FALSE. rules/bat.html
      "Setting up the fight" step 3 prints "give 2 Purple, 2 Blue, 1
      Green and 1 Yellow to the old Tyrant", carved out of the Rats'
      combined pool - the exact multiset of TYRANT_BAG, which start_battle
      has always taken from the Rats' own dice. check_app_sync.py parses
      that sentence now and compares it with this list.

      The claim got here because every search was for the word "bag",
      and step 3 named six dice without naming the container. One word
      in the book closes that; the search habit is the lesson. A grep
      for the TERM finds the step that USES it, not the step that
      BUILDS it, and the building step is the one that holds the data.

      One step down from that, the printed SHORTAGE procedure took a
      banished die of the short colour where the code above took the
      best remaining colour. Found the same day and fixed in R51.

  R50 THE THREE COLOUR-KEYED DEFENCE CARDS, 2026-12-13, which R48 asked
      for by name. Six Defense cards exist; three reduce a flat amount
      and were modelled, and three reduce PER DIE OF A COLOUR and were
      modelled nowhere:

        Chromatic Plating   Blue and Green dice by 1 each
        Reactive Shell      Purple and Yellow dice by 1 each
        Prismatic Tortoise  two colours of your choice, 1 per die

      No flat GRAFT_SOAK entry can hold any of them, so GRAFT_SOAK_COLORS
      is a table of its own: a tuple is the colours the card names, an int
      is "that many of your choice". "By 1 each" is PER DIE and a die that
      dealt nothing cannot be reduced, so each die of a named colour is
      worth min(1, its own damage). The Tortoise's choice is made with the
      roll on the table - the card says "for this attack" - so it takes
      the best pair there.

      THE CARDS ARE DESIGNED EQUAL AND THE R49 BUG MADE ONE TWICE THE
      OTHER. Blue+Green is 4/6+3/6 expected hits a die and Purple+Yellow
      is 5/6+2/6: the same 7/6. What each actually soaked:

                             prefix     printed draw
          Chromatic Plating    0.88         1.03
          Reactive Shell       1.69         1.12
          Prismatic Tortoise   2.55         1.99

      Which is why R50 is not measurable on its own. On the broken draw it
      is worth +3.3 / -2.2 / -2.5 / -1.4 and makes the ladder WORSE,
      |off| 2.3 -> 3.5, because it pays Reactive Shell for purple the
      Tyrant should not have been rolling. On the printed draw the two
      together are +2.3 / -2.1 / +1.7 / +2.2:

          3,000 games a cell, hero on, great third
          shipped: bag prefix, cards inert    70.3  54.8  36.5  18.5   2.3
          R49 alone: drawn at random          71.1  51.5  34.9  19.8   1.7
          R49+R50: random draw, cards live    72.6  52.7  38.1  20.8   1.3
          R50 alone: prefix, cards live       73.6  52.5  34.0  17.1   3.5

      1.3 is the lowest |off| BAT has measured and it clears the 2.1 bar,
      on seeds 11 (1.7 -> 1.6) and 47 (2.7 -> 2.2) as well as on 20. READ
      THAT CAREFULLY: peg.HOUSE is BAT's OWN historical great third, so a
      BAT change scoring well against it is the game returning toward
      where it was measured and not an independent confirmation. The
      reason to take this change is that the book and the lab both print
      the rule; the ladder is the bonus, not the argument.

      AND IT MOVED THE TIER ROW, which no dial can hide and which is the
      one consequence worth chasing next. At 1,500 games the Tier III
      column went 26.2 / 25.0 / 21.0 -> 28.4 / 25.8 / 18.8, so THE PRICE
      OF CLAIMING A NOTE NEARLY DOUBLED: 0 Notes to 2 was -5.2 points and
      is now -9.6. The 10.5 Note price was settled on 2026-12-11 against
      the old battle, on the finding that every cheaper price makes the
      tier free money. It is not re-derived here - that is a calibration
      and this change is a bug fix - but it was settled against a battle
      in which the Tyrant rolled purple 59.5% of the time, and it should
      be re-measured before the next statement about what a Note costs.

      COLOR_SOAK = False restores the three cards to doing nothing in any
      hand, which is every figure published before today. The harness is
      scratch work, not committed; it is this file with the two dials
      flipped four ways plus a tally wrapped round color_soak.

  R51 THE BAG'S SHORTAGE PROCEDURE, 2026-12-14. Setup step 3's second
      sentence: if a colour is short - borrowing banished too many of
      them - the shortfall is made up with dice OF THAT COLOUR out of the
      banished set. start_battle took the best remaining colour by EV, of
      ANY colour, so a shortage gave the Tyrant a bag of the wrong
      COLOURS and not merely the wrong dice. With R50 live those colours
      are read by three Defence cards, which is what made it worth
      closing.

      IT CHANGES NO FIGURE, AND THAT IS THE RESULT. Over 3,600 battles
      under the old path the bag came out with the wrong colours in
      0.00 of them: borrowing does not banish three of one colour often
      enough to reach the branch. The ladder is identical to the decimal
      on three seeds -

          3,000 games a cell, hero on, great third
          shipped: best remaining colour      72.6  52.7  38.1  20.8   1.3
          R51: printed, that colour           72.6  52.7  38.1  20.8   1.3

      - and the same on seeds 11 and 47. So the ladder cannot verify this
      fix, and a forced probe is the only thing that can. Banishing dice
      by hand and calling start_battle:

          banished            printed            best_colour
          3 purple            2P 2B 1G 1Y        1P 3B 1G 1Y
          4 purple            2P 2B 1G 1Y        4B 1G 1Y
          4 yellow            2P 2B 1G 1Y        3P 2B 1G
          3 purple+4 yellow   2P 2B 1G 1Y        1P 4B 1G

      The printed rule rebuilds the bag as asked in every case; the old
      one never did. Note the third row: short of YELLOW, the weakest die
      in the game, the old path handed the Tyrant a THIRD PURPLE, the
      strongest. That is the shape of the bug - it upgraded the Tyrant
      exactly where the book compensates it.

      BAG_SHORTAGE = "best_colour" restores the old reading. It restores
      no NUMBER, because there is no number to restore; it is here to
      keep what the code used to do on the record and to give the check
      something to pin, not to reproduce a published figure. Said plainly
      because every other dial in this file does reproduce one.

      A banished die stays out: recovery reads shared_exhausted(), which
      selects zone == "exhausted" only, so "remove all other banished
      dice from the game" needs no separate step.

  R52 THE NOTE PRICE, RE-MEASURED AND UNCHANGED, 2026-12-14. 10.5 was
      settled on 2026-12-11 (R35d, R35e) against a battle in which the
      Tyrant rolled a purple-first PREFIX of its bag and the three
      colour-keyed Defence cards did nothing. R49 and R50 fixed both and
      moved the tier row, so HANDOFF.md said to re-measure before the
      next statement about what a Note costs. Done. THE PRICE STANDS.

      THE DIALS REPRODUCE THE PUBLISHED FIGURES, which had to be shown
      first - a re-measurement against a harness that cannot reproduce
      the old row measures the harness. Standard, pre-hero, great third,
      TIER III, seeds 11/23/47 at 1,500 games a seed, pooled:

          arm                         0  hoard1 hoard2 spend1 spend2
          published 2026-12-11     26.9    16.5    8.1   24.7   21.3
          reproduced on the dials  26.8    16.5    8.1   24.3   21.2
          the battle as it ships   27.7    15.7   10.1   24.5   19.7

      Worst cell 0.4 points apart, two of five exact, claims a game 1.87
      to the decimal. BAG_DRAW, COLOR_SOAK and BAG_SHORTAGE do what they
      promise. Worth saying plainly because batpeg.py no longer
      reproduces the peg it publishes, and that is the failure this
      check was guarding against.

      SPENDING COSTS MORE THAN IT DID, on the column R35e says the price
      is actually set by: -3.2 against not claiming at all, where it was
      -2.5. The rule is that claiming AND spending must not beat not
      claiming, and the margin went up rather than down. Both readings
      are still monotone, which is the test tiers() ends on.
          Hoarding reshaped without getting cheaper overall: the first
      Note costs -12.0 where it cost -10.3, the second -5.7 MORE where it
      cost -8.3 more, so cumulatively -17.6 against -18.7. R35e's "-10.5
      then -8.3" decay is now "-12.0 then -5.7".

      AND THE TWO CHEAPER PRICES R35e REFUSED STILL HAND THE RUNG A FREE
      POINT, which is the finding that actually closes this. R35e turned
      both down because spending one Note BEAT not claiming at +3.3. On
      the current battle, same conditions:

          price                       0  hoard1 hoard2 spend1 spend2  vs 0
          the pick (shipped)       27.7    15.7   10.1   24.5   19.7   -3.2
          the choice alone         27.7    21.3   18.7   32.8   30.6   +5.1
          the choice, first only   27.7    21.3   14.1   32.8   26.1   +5.1

      DO NOT READ +5.1 AGAINST +3.3 AS THE PRICE GETTING SAFER. The
      committed one-seed harness, price(), reads the same three arms on
      seed 11 at -2.6, +3.2 and +3.2, so the cheaper prices' margin is
      seed-sensitive at this sample size and the +3.3 published in R35e
      does not carry a stated seed basis. What is robust is the SIGN, on
      both bases and at both sample sizes: the shipped price costs
      something and the two cheaper ones pay the rung. The refusal stands
      as written; "further shut" would be reading decimals that are not
      there, which is what price()'s own header warns against.

      WITH THE HERO ON, reported separately because the price is set
      pre-hero - peg.LADDERS["BAT"] is pre-hero and a tier table is read
      against it, which is tiers()' own reasoning:

          arm                         0  hoard1 hoard2 spend1 spend2  vs 0
          2026-12-11 battle        26.7    17.2   10.5   22.4   16.6   -4.3
          the battle as it ships   24.8    17.8   11.0   23.3   18.3   -1.5

      THE HERO COLUMN IS THE ONE TO WATCH. It still costs something, so
      the rule holds on both readings, but the margin fell from -4.3 to
      -1.5 where the pre-hero margin rose. Nothing is wrong at -1.5 and
      nothing here acts on it; it is named so that the next person to
      move the battle knows which of the two columns is near the line.

      AND A CORRECTION TO THE RECORD, which price() proves outright.
      HANDOFF.md read the tiers() move (26.2/25.0/21.0 -> 28.4/25.8/18.8)
      as the cost of CLAIMING, and it is the cost of claiming AND
      SPENDING: NOTE_SPEND defaults True and tiers() does not touch it,
      so its "N Notes claimed" rows are the spend column. price() on seed
      11 prints the shipped arm as 28.4 / 15.0 / 9.6 / 25.8 / 18.8 - its
      0, spend1 and spend2 cells ARE 28.4 / 25.8 / 18.8, the tiers() row
      exactly, with the hoarded cells a different pair of numbers
      entirely. On three seeds the move is -5.6 -> -8.0 rather than
      -5.2 -> -9.6. It pointed the right way, at the right column, for
      the wrong stated reason.

      NO DIAL AND NO NEW CHECK, because nothing changed: there is no
      behaviour to restore and no new invariant to pin. The free-point
      rule cannot be gated anyway - it is a measurement, and
      check_app_sync is static - so it stays where it is, asserted
      inside price() and run by hand. DEBT_RECLAIMS' default and its
      routing line are already pinned there. The harnesses are scratch
      work, not committed: this file with the dials flipped, three seeds
      pooled, and a counter on rewards/rewards_spent.

  R53 THE LAB'S TEXTURE, 2026-12-14. Jon played the lab and reported it
      relaxed at Standard. It was, and not for the reason either of us
      first gave.

      THE MEAN WAS ALREADY RIGHT AND THE SHAPE WAS WRONG. Standard,
      3,000 games, the lab as it stood: mean Target 2.61 against a mean
      hand of 2.56 expected successes, so the Target sat on the dice.
      But the distribution was a ramp running DOWN from its own floor -

          Target        1     2     3     4     5     6
          share      26.6% 19.1% 18.8% 16.4% 10.6%  3.6%
          success    99.4% 95.9% 85.0% 62.0% 39.1% 19.0%

      Target 1 was a quarter of every Experiment played and essentially
      automatic; Target 3 or less was 64.5% of them at 85 to 99. The
      min-1 floor manufactured about 11 of those 26.6 points on its own,
      because the Experiment value (2 to 6, mean 4) was nearly as large
      as the combined Splice value (mean 6.6) and had the wider spread,
      so it was the dominant variance in the formula and it clipped.

      THE REC 2 RAT IS A TRAP, which is the part of the brief that was
      wrong. Jon's reading was that a high Target is cheap because you
      can route it to a REC 2 Rat. Sorting choose_rat on REC first costs
      13.6 points of great third at Standard, 51.9 -> 38.3, and drops
      Experiment success 80.3% -> 61.1%: the two REC 2 Rats then work
      every Experiment into exhaustion while the REC 1 pair sit on four
      fresh dice each. DICE IN HAND BEAT RECOVERY. Flat REC brackets what
      recovery is worth in aggregate - all-REC-1 43.3, all-REC-2 52.8 -
      so it is the TARGETING of it that does not pay. The shipped sort
      already takes a REC 2 Rat on 65% of Target 4+ as a tie-break, since
      rats[0..1] are the pair and max() keeps the first maximal element,
      so the only move a REC-aware player has left is taking a REC 2 Rat
      with FEWER dice, and that is the costly one. Measured with an
      UNCONDITIONAL preference, which over-applies the idea; the
      conditional version cannot be worth more than that tie-break.

      AND BORROWING WAS DEAD FOR THE BACK HALF OF EVERY LAB. The old
      table lost a colour per band, and the band is not a restriction at
      all: the Prototyrant takes a graft on a FAILED Experiment as well
      as a successful one, so the count rose by exactly 1 a turn -
      0.00, 1.00 ... 7.00, no variance over 3,000 games - and "Grafts
      held" was only ever the Experiment number. From Experiment 5 the
      rows allowed Green or Yellow alone, and those are exactly the
      colours nobody has available, because recovery takes the strong
      ones back first. A lendable die of an allowed colour existed 6 to
      17% of the time there, against a 26 to 27% want rate - the highest
      in the game.

      THREE THINGS CHANGED, each with a dial above that restores it.
      Measured at 2,000 games a cell, seeds 11/23/47 pooled, great
      third, against the HISTORICAL peg in peg.py - which is BAT's own
      frozen row, so it is a bar and not proof. The four figures are not
      retyped here: check_app_sync forbids a published ladder on one line
      in any file under simulation/ but peg.py, and this is exactly the
      file that forbidding is aimed at.

          arm                 Easy   Std  Hard   Nob  |off|  brw%  late%  T=1%
          as it ships now     72.6  51.5  36.6  18.8   1.84  24.1   32.4   7.1
          dials to 12-13      72.6  51.3  36.9  18.8   1.74   2.9    0.0  26.4
          cards back only     73.0  52.2  35.6  19.5   2.19  21.4   27.9  26.5
          table back only     71.0  49.8  35.8  18.1   1.73  12.7    5.6   7.3
          policy back only    71.0  50.8  37.4  17.3   1.48   6.5    0.2   7.3

      THE DIALS REPRODUCE THE PUBLISHED ROW EXACTLY - all four rungs,
      |off|, the borrow rate and the Target-1 share, to the decimal.
      That had to be shown before any of the rest means anything, and it
      is the check batpeg.py can no longer pass for the peg itself.

      AND batpeg AGREES, AT ITS OWN SAMPLE. The table above is hero-on
      and pooled over three seeds; batpeg is the PUBLISHED harness, is
      pre-hero and runs one seed, so it is the second opinion. Its header
      is explicit that a bare 3,000-game run is not the peg and that
      comparing one against the published row invents drift - which it
      did here first, reading the change as -3.6 at Standard. At 20,000 a
      rung, which IS the peg's sample:

          arm            wake    Easy   Std  Hard   Nob   |off|
          before R53   normal    71.2  48.7  37.7  18.3    1.52
          before R53   all       70.2  47.6  36.6  17.5    2.17
          after  R53   normal    72.2  49.9  36.4  18.5    1.75
          after  R53   all       71.8  49.2  36.1  18.2    1.97

      +0.23 on the normal-wake column and -0.20 on all games, which
      CROSSES INTO the 2.1 bar from outside it. Standard moved 48.7 ->
      49.9, toward the peg. Two harnesses, two sample bases and two hero
      settings put this change between -0.20 and +0.23 of |off|, so the
      0.10 above is not a lucky seed.
          DO NOT READ EITHER batpeg ROW AS THE PEG. It has not reproduced
      the committed row since 2026-12-08 and that gap is pre-existing and
      unrelated; what is being read here is the difference between two
      runs of the same harness.

      WHAT IT COST: 0.10 of |off|, 1.74 -> 1.84, still inside the 2.1
      bar and closer to the shipped row than either single-lever arm.
      The lab's texture turns out to be NEARLY FREE to tune, and the
      reason is conservation: the battle reads total graft Value, all 13
      carcass cards are grafted or retained either way, and a failed
      Experiment still grafts the worse Splice. Mean graft Value held at
      23.5 to 23.7 across every arm tried. What a Target change moves is
      WHICH Splice each side ends up with, not how much there is.

      THE LAB IT BUYS, same 3,000 games at Standard:

          Target        1     2     3     4     5
          share       7.4% 20.7% 35.1% 25.2%  6.9%
          success    98.4% 97.1% 87.0% 72.4% 53.8%
          borrow      0.1%  6.3% 21.3% 40.5% 58.4%

      The shares are over EVERY Experiment, so they sum to 95.3 and not
      to 100: Methodological Optimization sets the Target to 0 and is the
      other 4.7%, which attempt() passes without rolling.
          The mode is Target 3, Target 1 survives at 7.4% as the
      occasional reprieve Jon asked for by name, and Target 6 is retired.
      Borrowing is 23.9% overall and 32.0% from Experiment 5 on this
      basis - 32.4% on the pooled four-rung table above - against a brief
      of a quarter to a third. In the back half the Target sits within 0.15
      to 0.38 of the hand's expected successes, where it used to sit
      0.59 to 1.47 below. Banishment went from 0.01 to 0.31 dice a game,
      so the borrow is a cost and not a freebie.

      IT DOES NOT MAKE THE LAB HARDER AND IS NOT MEANT TO. Experiment
      success rose, 80.7% -> 84.6%, because borrowing closes the gaps the
      new Targets open. What rose much further is how many Experiments
      are a DECISION: 64.5% were at Target 3 or less at 85 to 99%, and
      now 67.2% are at Target 3 or 4 with a 21 to 41% chance the Rats
      reach for someone else's die. Arms that make the lab genuinely
      harder exist - four each of 2, 3 and 4, mean Target 3.38 - and
      cost 6 to 13 points of great third, which the battle would have to
      pay back in rounds. Not taken.

      WHAT THIS LEAVES OPEN. LAB_BORROW "short_best" is an UPPER bound on
      a player and "decisive" is the lower one; the truth is between, and
      no figure here can say where. Full-Spectrum Trial and Workspace
      Efficiency Study are the only two cards whose Target moved relative
      to the rest, from the middle of the old range into the harder half -
      Workspace Efficiency caps the attempt at two dice, so it is the one
      to watch at the table.

      AND IT BROKE THREE NRJ CARDS, which is the part worth copying down
      rather than the part worth being pleased about. Two Protocols read
      an Experiment's PRINTED value and both were written against a range
      of two to six:

          Accelerated Trials helped "printed Target 5+", which after the
          flattening is no Experiment at all.
          Independent Funding taxed "printed Target 4 or lower", which
          after the flattening is EVERY Experiment, so a conditional cost
          became an unconditional one.
          Controlled Failure's spend policy, CF_DISCARD_AT = 5, is model
          and not card, and stopped triggering for the same reason.

      THE TIER I TABLE SHOWED IT AS A COINCIDENCE, which is the thing to
      recognise next time: Accelerated Trials and Questionable
      Methodology printed byte-identical figures on all four columns.
      Two different cards agreeing to the decimal is what two no-ops look
      like, and no other output said anything was wrong.

      RETUNED TO THE SAME INTENT - Accelerated Trials to the dear half,
      Independent Funding to the cheap half, both now 10 of 20 where they
      were 8 and 12. THE TRIGGER ALONE WAS NOT ENOUGH: Accelerated Trials
      pays per firing, so firing more often made it a trap at its old
      price. Standard, 1,200 games a seed over three seeds, against the
      six-card baseline:

          cost          great third   vs baseline
          two dice            42.5          -4.2
          one die             46.8          +0.1
          none                54.8          +8.1

      where the card measured +2.3 before any of this. The cost is one
      die now; ACCEL_DICE is the dial. Five of the six Protocols then sit
      within 3.6 points of their pre-R53 figures, which is seed noise at
      this sample.

      AND NOTHING HELD A THRESHOLD AGAINST THE DECK IT READS. That is why
      one family's card change could kill another family's cards in
      silence - check_app_sync now asserts every Experiment-value
      threshold is a value the deck actually prints AND splits it, as
      reachability rather than as a pair of numbers, so a future re-spread
      fails here instead of going quiet.

      QUESTIONABLE METHODOLOGY IS AN OUTLIER AND WAS ALREADY ONE: -25.7
      of great third before R53, -28.0 after. The move is noise; the
      -25.7 is not. It is four times the next worst Protocol and it is
      not mine to fix in this change. RAISED, NOT ACTED ON.

      AND THE CARD MAY NOT MEAN WHAT THIS MODULE READS. It prints "From
      Experiment 5 on", while Accelerated Trials beside it says "printed
      Target 5+" - so the deck has a phrase for the value and this card
      does not use it. "From Experiment 5 on" reads naturally as the
      fifth Experiment of the lab, a turn and not a value. METHOD_READS
      ships at "value" because that is what every published Tier I figure
      was measured through, and "turn" is implemented beside it. ALSO
      RAISED, NOT DECIDED: the two readings are different cards, and
      which one is printed is Jon's call.

      AND THE TIER III ROW MOVED AND IS STILL MONOTONE, which is the one
      test R52 ends on. tiers() on seed 11 reads 23.6 / 21.0 / 15.6 of
      great third at 0, 1 and 2 Notes claimed, where it read 28.4 / 25.8 /
      18.8 before R53 - the whole row down about five points, which is the
      lab change propagating, and still decreasing. Claiming does not beat
      not claiming, so the free-point rule holds and the 10.5 price R52
      settled is not reopened by this. WORTH RE-READING ANYWAY before the
      next statement about what a Note costs: R52's own figures were
      measured through the pre-R53 lab.
          ONE SCARE ON THE WAY THERE, recorded because it looked like a
      bug and was not: with the NRJ Protocols still keyed to the old range
      the row came out 24.0 / 27.0 / 16.2, which is NOT monotone and reads
      exactly like a tier that pays you to claim. It was the dead cards,
      not the price.

  R54 TWO 2s AND TWO 5s BACK, 2026-12-14, hours after R53. Jon liked the
      3-and-4 centre and asked for a few 2s and 5s kept. The deck prints
      two 2s, eight 3s, eight 4s and two 5s.
          THE MEAN IS UNCHANGED at 3.5, which is why this is a small
      change and not a second re-tune: the Target's MEAN does not move
      either, only its tails. Every arm below has mean value 3.5, so the
      sweep reads variance alone.

          2s/3s/4s/5s      Easy   Std  Hard   Nob  |off| borrow%  T=1%  T>=5%
          0/10/10/0 (R53)  72.6  51.5  36.6  18.8   1.84   24.1    7.1    7.0
          1/9/9/1          72.3  51.6  37.7  18.9   1.50   24.9    9.0    9.2
          2/8/8/2 (ships)  71.5  48.7  37.0  18.1   1.82   25.7    9.0   11.0
          3/7/7/3          69.6  47.9  33.8  15.6   3.42   25.9   10.7   13.3

      2000 games a cell, seeds 11/23/47 pooled, great third. TWO OF EACH IS
      FREE and three is not: 3/7/7/3 costs 1.58 of |off| and leaves the 2.1
      bar, with Nobulous at 15.6 and Hard at 33.8. One of each reads BEST of
      the four at 1.50 - better than R53 and better than the 1.74 before it -
      but one card is not "a few", and 1.82 against 1.84 is no cost at all.
          A WARNING IN THAT TABLE. A single-seed Standard-only sweep ranked
      3/7/7/3 at 49.4 great third, which looks like a mild cost; the four-rung
      three-seed placement puts it 1.58 outside the bar. Rank with the cheap
      sweep, place with the full one - the shared-seed trap, again.

          POSITION-PRESERVING, like R53. The deck runs hardest Target to
      easiest, so the two cards at each end take the extreme, and the four
      that moved are the four that ORIGINALLY held that end: Baseline
      Calibration and Fine Motor Trial printed 2 before R53 and print 2
      again; Methodological Optimization and Degraded Tissue Study printed 6
      and now print 5. Nothing was promoted into an extreme it was not
      written for, and only 4 of the 20 values differ from R53.

          THE LAB AS IT NOW SHIPS. Standard, 3000 games, seed 11:

          Target     0     1     2     3     4     5     6
          share    5.1%  9.0% 19.5% 31.2% 24.4%  9.6%  1.2%
          success  100%  98.6% 96.3% 86.8% 72.9% 51.4% 35.1%
          borrow  23.3%  0.2%  5.8% 21.1% 40.1% 59.8% 67.7%

      mean Target 2.94, Experiment success 83.0%, borrow 25.2%, banished
      0.32 dice a game. Target 0 is Methodological Optimization, which sets
      the Target rather than subtracting from it.
          BORROWING SPREAD OUT, which R53 did not manage. By Experiment:
      0 / 18 / 22 / 15 / 24 / 34 / 37 / 28 per cent, against R53's
      0 / 20 / 25 / 17 / 26 / 38 / 41 / 31 concentrated the same way but
      from a flatter deck. The gap between Target and expected successes in
      hand runs -1.10 early and -0.08 to -0.28 late, so the lab tightens as
      the Rats wear down, which is the shape asked for.
          AGAINST THE BRIEF: a quarter to a third borrowing (25.2%), an
      occasional reprieve (Target 0 or 1 on 14.1% of Experiments), and the
      Target near the hand the rest of the time (Target 2 to 5 on 84.7%).
      Target 6 is back at 1.2% - about one Experiment in eighty, which is
      an event rather than a tier.

          THE DIAL GREW A THIRD READING. EXPERIMENT_SPREAD is "printed",
      "flat" or "2to6": the cards as they print, R53's ten 3s and ten 4s,
      and the four-each deck before either change. Both earlier states have
      published figures standing on them and the deck moved twice in one
      day, so both tables are frozen here rather than left in git.

          THE TWO NRJ PROTOCOLS WENT BACK TO RANGE WORDING, which is the
      happy half of R53's cross-family breakage. With four values there is a
      dear half and a cheap half again, so Accelerated Trials reads "printed
      Target 4+" and Independent Funding "printed Target 3 or lower" - their
      original shape, and a truer statement of what each card is for than
      naming one exact value. EACH STILL FIRES ON 10 OF THE 20, so no price
      moved: ACCEL_FLOOR_REV and FUNDING_CEIL are unchanged at 4 and 3, and
      the Tier I table has all six Protocols distinct (Accelerated Trials
      19.9/2.2/13.4/44.0, Independent Funding 20.6/2.0/12.8/47.0). Tier III
      is 26.8 / 23.4 / 14.0, still monotone, so R52's price is not reopened.

          AND TWO CHECKS HAD TO BE WIDENED, which is the part worth
      remembering. Both were written at R53 against a TWO-VALUE deck, where
      "the dear half" and "the maximum" are the same test:
        - the effect pairing read `== _exp_hi` / `== _exp_lo`. With four
          values Endurance Trial sitting at 4 rather than 5 is correct, so
          it now tests the HALF, split at the median card - plus a clause
          asserting each half really is ten of the twenty, because `>=` is
          vacuous against a flat deck.
        - the threshold check read `_accel_n == max(_deck)`, which would
          demand the card name the rarest value in the game. It now asserts
          a PARTITION: each fires on half the deck and the two halves cover
          it exactly.
      Twelve mutations were written against the widened set and all twelve
      were caught, including the two that matter - a deck flattened back
      (which trips the vacuity clause) and a deck whose cards and model
      agree while every effect sits on the wrong Target.

OMITTED CARD TEXT, declared rather than quietly dropped
  * NO LONGER OMITTED: ALL SIX RESEARCH NOTES' REWARDS are modelled as of
    2026-12-11, and coverage.py asserts a call site for each of them in
    THIS module and not only in retired bat.py. What that cost the tier,
    and the one card it turned out to be, is R35b. Tier III at 0 Notes
    claimed remains identical to Tier II by construction, since nothing is
    claimed and nothing is owed.
  * STILL NOT ASSERTED ANYWHERE: audit.py measures BAT through bat.py,
    the retired module, so its Research Note and Modification columns
    describe the printed game rather than the cards a player now reads.
    Its own docstring says a firing rate means nothing for a card
    coverage.py calls unimplemented; the converse holds here, and it is
    the open item. Repointing audit_bat means rewriting the four
    monkeypatches it hangs on bat.Game, which this module cannot do for
    it.
  * Each Protocol's secondary clause: Independent Funding's lender payout,
    Shared Equipment Budget's two-way exchange (modelled as a flat +2 on a
    completed Experiment against one die donated at setup), and
    Cross-Contamination's free first borrow of any colour.
  * Per-card battle effects for grafts and Splices beyond the damage and
    damage-reduction tables in GRAFT_DAMAGE / SPLICE_DAMAGE / GRAFT_SOAK /
    GRAFT_SOAK_COLORS. The remaining ones (reroll and recovery riders, a
    die the opponent exhausts, "remove a success from the opponent's next
    attack") are not modelled.
    COUNTED AT LAST, 2026-12-13: that was eleven of the sixteen Splices and
    five of the eight Specimens, and coverage.py says so by name since
    R48. It had certified 24 of 24 off the retired module while this very
    bullet declared the gap, which is the two files disagreeing in
    writing for weeks. NINE AND FOUR since R50 took the three colour-keyed
    Defence cards off the list the same day - those were never riders, only
    reductions no FLAT entry could hold.
  * Diagnostic Trial's look at the next Experiment: the policy has no
    lookahead to spend it on, as in bat.py.
  * Containment Failure's optional Target reduction is declined always.
  * Baseline Calibration's side flip: RAT_ABILITY assigns Side A to every
    Rat, so the flip is a no-op and no run here plays a B side unless that
    list is changed. The flip itself is still unmodelled as an EFFECT.
  * The battle's second Strategy roll. rules/bat.html's committing step
    says "STR 2 gives a second Strategy roll here too" and best_commit
    takes one roll to the cap; STR_PHASES is read in attempt() and
    nowhere else, so the lab has two rolls and the battle has one.
    Found by the Lab Rat audit of 2026-12-11 (R42) and undeclared until
    then. Closing it means re-placing the hero, since the cap is the
    binding constraint and a second roll at the cap changes every
    battle; it is a dial-and-measure job, not a wording one.
  * Rat abilities modelled: ALL EIGHT, as of 2026-12-01. Side A - Careful
    Borrower, Jury-Rig, Self-Sufficient, Experimental Subject. Side B -
    Tool Keeper, Fine Tuning, Prepared, Specimen Adaptation (per R11).
    Tool Keeper and Fine Tuning were added for the Prototyrant hero, whose
    face is read off the Rats' A/B composition - which turned two
    unmodelled B sides from flavour into ladder-relevant omissions.
    coverage.py had claimed 8/8 since long before they existed, on
    len(bat.RAT_SIDES), a count of PRINTED sides; it counts call sites in
    this module now. This log was right and the claim was wrong.
"""
import collections
import hashlib
import random
import sys

from dice import COLORS, EV, FACES, policy_value, roll
import bat
from bat import (EXPERIMENT_TARGETS, EXPERIMENT_EFFECT, UPGRADE_VALUES,
                 UPGRADE_NAMES, UPGRADE_CATS, SPECIMEN_NAMES, SPECIMEN_CATS,
                 SPECIMEN_VALUE, RAT_HP, RAT_REC, pick_order)

# ---------------------------------------------------------------- dials
# THE DECK IS THE SAME ON EVERY RUNG AND THE CLOCK IS THE LADDER (R30).
# The handoff proposed 10/14/18/22, which is a cliff - 84/39/6/0 measured -
# because the Rats' capacity to BREAK Splices is near constant while that
# scaled the requirement from 2 to 15. 12/13/14/15 was the next attempt,
# and once the battle has a ten-round limit even one card is too coarse: a
# deck card is a whole Splice, which is a whole attack out of ten rounds,
# worth 20-27 points of great-lab win rate. Deck 13 leaves a 6-Splice wall
# against about 7 grafts on every rung, so the battle has one shape and the
# rungs differ only in how long the Rats have. The Specimen pool trims 2-4
# points by moving the wall's VALUE without moving its count.
PARTS_AT_SETUP = {"Easy": 13, "Standard": 13, "Hard": 13, "Nobulous": 13}
SPECIMENS_IN_POOL = {"Easy": 5, "Standard": 7, "Hard": 7, "Nobulous": 8}
LEVELS = ("Easy", "Standard", "Hard", "Nobulous")

EXPERIMENTS_DEALT = 8      # six, then a three-card packet with the Wake-Up


def exp_value(exp):
    """An Experiment's printed value - the Target's subtrahend (R53).

    One reader for the table, so EXPERIMENT_SPREAD cannot be wired into
    some of the three call sites and not the others.
    """
    table = {"printed": EXPERIMENT_TARGETS,
             "flat": R53_FLAT_TARGETS,
             "2to6": PRE_FLAT_TARGETS}[EXPERIMENT_SPREAD]
    return table[exp]
WAKEUP_PACKET = 3
TARGET_FLOOR = 1
STR_PHASES = 2
# R43. JURY-RIG grants its reroll whenever Fidget ends an Experiment short,
# without checking that a MISS exists to reroll - and the card says "reroll
# one miss". Measured over 2000 games a rung: the reroll is granted on 23.2%
# of the Experiments Fidget runs and 21.5% of those grants had no miss, so
# roughly one grant in five is paid for nothing. SET THIS True to play the
# card as printed. It is False because jury_rig is Fidget's SIDE A, the
# default, and so is inside every published BAT figure: the gate skips the
# gain but still consumes the roll, which keeps the stream bathero.py
# asserts at TOL = 0.05 exactly where it is either way.
JURY_NEEDS_MISS = False
# R44. FINE TUNING, Fidget's Side B, pays a CERTAIN +1 as of 2026-12-13:
# "one of Fidget's basic hits counts as a Crit". "reroll" restores the
# card it replaced - "reroll one of Fidget's basic hits, retain the
# original if the reroll misses" - which is what every figure in R43 was
# measured through, and which is worth 1/6 of this one. The reroll reading
# consumes a die roll and this one does not, so the two do not share a
# stream; fine_tuning is Side B and inside no published figure, which is
# why that costs nothing.
FINE_TUNING = "crit"
OPENING_RECOVERY = 2       # dice recovered once at the transition
PASS_RECOVERY_BONUS = 2    # a recovery pass pays REC + 2
NO_GRAFT_CAP = 3           # dice cap with no graft revealed

# R22: DIRECT THE ATTACK. Without it the exposed graft's Value is a hard
# ceiling on the Rats' OWN dice, so a Value-2 graft against a Value-5
# Splice is not a decision, it is a lost round - and attrition() shows
# running out of grafts is the loss condition. Directing lets the active
# Rat forgo the graft's ability and commit up to DIRECT_CAP dice whatever
# the graft's Value, paying DIRECT_COST available dice that are tied up
# until a later recovery. The graft stays exposed and defends at its
# printed Value, so a fragile graft is being risked to force a break.
# DIRECT_MARGIN is the expected damage the directed route must BEAT the
# graft route by: 0.0 makes the policy greedy, which is the harshest test
# of whether the price is too low.
# Measured OFF: rescue 0.09 a round against luxury 1.08, and a point of win
# rate lost. R22 raises the dice CAP, and only 12% of forced passes are
# cap-caused. `batrev.py directed` reproduces that.
DIRECT_ATTACK = False
DIRECT_CAP = 4
DIRECT_COST = 1
DIRECT_MARGIN = 0.0

# TWO MORE WAYS A WEAK BUILD MIGHT GET THROUGH, both OFF by default and
# both aimed at the constraint R22 turns out to miss. R22 raises the DICE
# CAP, but only 12% of forced passes are cap-caused; 88% are the pool.
#
# PARTIAL_DAMAGE (R23) lets a blow that falls short stay on the exposed
# Splice, so several small blows can do what the Rats cannot do in one.
# That is what a weak build produces. The handoff says no partial damage,
# so this contradicts it on purpose and stays off until chosen.
#
# SPEND_GRAFT (R24) lets the active Rat destroy the exposed graft to add
# its Value to the blow, taking the retaliation bare. It hands graft
# attrition - which attrition() shows IS the loss condition - to the Rats
# as something they spend on purpose rather than something done to them.
PARTIAL_DAMAGE = False
SPEND_GRAFT = False

# TWO DIALS THAT LIFT THE FLOOR WITHOUT LIFTING THE CEILING. A part's Value
# currently does THREE jobs at once, and losing one Experiment charges the
# Rats for all three: the part they keep caps their dice, the part the old
# Tyrant takes sets the Target they must meet in one blow, AND sets how many
# dice it rolls back at them. These unhook the first and the third, so they
# are worth something to a Value-2 graft and nothing to a Value-5 one -
# which is what makes them compress the spread rather than raise it.
#
# CAP_FLOOR (R25): the dice cap is max(graft Value, CAP_FLOOR). 0 is off.
# SPLICE_ATTACK_DICE (R26): the Tyrant rolls this many dice instead of the
# exposed Splice's Value, so a high-Value Splice is a harder TARGET without
# also being a bigger HITTER. 0 is off.
CAP_FLOOR = 0
SPLICE_ATTACK_DICE = 0

# AND TWO THAT CAP WHAT A GREAT LAB CAN BE WORTH. The compounding runs on
# BOTH sides: a part's Value sets the Rats' dice cap and their graft's
# defence threshold, while the part the old Tyrant took sets its Target and
# its attack dice - and conservation means a great lab also leaves a weaker
# wall. One good Experiment improves four things at once. A floor dial
# (R25/R26) lifts the weakest build but lifts the strongest further, so the
# only way to compress the spread is to stop Value doing so many jobs on
# the RATS' side, leaving it to matter as the Target.
#
# CAP_FLAT (R27): every graft caps dice at this number whatever its Value.
# DEFENCE_FLAT (R28): every graft defends at this threshold whatever its
# Value. Both 0 for off; CAP_FLAT overrides R25.
CAP_FLAT = 0
DEFENCE_FLAT = 0

# LOSE_WHEN_NAKED (R29). A Prototyrant with no parts left is scrap: the
# battle ends there instead of playing on. attrition() prices what that
# throws away - a naked Prototyrant wins 3-7% - against what it saves,
# which is every round after the verdict. A poor lab that is going to lose
# currently plays 12.9 rounds of a 14.4-round battle to find out.
LOSE_WHEN_NAKED = False

# ROUND_LIMIT (R30). The printed game ends the battle after eight rounds;
# the handoff removed that. Putting a limit back is the one dial that does
# BOTH jobs the brief asks for, because it binds on the games that run
# long: a doomed lab stops slogging, and a great lab - which wins around
# round 10-12 - is pulled down toward the 40-50% the brief wants without
# needing a bigger deck to get there. 0 is off.
# THE LADDER ITSELF: the rounds the Rats get before the old Tyrant finishes
# them. Measured great-lab win rates are about 70 / 48 / 37 / 26, with
# Nobulous landing on printed BAT's own eight rounds. ROUND_LIMIT overrides
# the table when it is non-zero, which is what the sweeps use.
ROUND_LIMITS = {"Easy": 12, "Standard": 10, "Hard": 9, "Nobulous": 8}
ROUND_LIMIT = 0

# CLOCK_AWARE_PASS. With a round limit a recovery pass costs a CHANCE, not
# just tempo, so a policy that passes on expected damage alone throws the
# game away - and throws away more of it the shorter the limit is, which
# would bias every tempo comparison in favour of long battles. The rule:
# pass only while the rounds left would still be enough to break every
# Splice still standing. Off reproduces the figures measured before.
CLOCK_AWARE_PASS = True

# NRJ TIER III (R31). Both rulebooks print the price of a Research Note:
# "claiming one costs the next Upgrade a completed Experiment earns". In the
# PRINTED game that is one Upgrade off the Rats' pile, measured at about 6
# points of win rate for the first and 9 more for the second. In the
# REVISION the same words cost twice over, because conservation makes the
# wall the complement of the grafts: the part the Prototyrant does not get
# is a part the old Tyrant reclaims, so the Prototyrant is one part lighter
# AND the wall is one Splice heavier. One Splice of wall is worth about 27
# points of great-lab win rate in a ten-round battle.
#
# NOTES_CLAIMED is how many Notes the Rats bank; each forfeits the graft
# from the next completed Experiment. 0 is off.
NOTES_CLAIMED = 0
# R35: the two rewards this module implements, and how the Rats treat them.
# A claim is no longer free bookkeeping: the Note is claimed when its own
# condition fires, which is what creates the timing decision below.
#   Acceptable Losses     after another failure, the RATS choose which part
#                         the old Tyrant reclaims - it refunds a pick, the
#                         currency the price is charged in
#   Unexpected Resilience when there are no available dice, recover them
#                         all; scoped to the POOL in the battle, where the
#                         dice are shared, and to the active Rat in the lab
# NOTE_SPEND is the campaign's own question: a claimed Note counts for the
# finale whether or not it is cashed in, so "hoard" is what the Imposter
# scenario wants and "spend" is what this game wants.
#
# R35b, 2026-12-11: THE OTHER FOUR REWARDS ARE WRITTEN NOW. Until today
# the module declared them in the omission list and the CARDS printed the
# retired game's wording, so an unmodelled reward and a reward that could
# never fire came to the same number and the Tier III column was honest by
# accident. The overlay was transcribed to R33-R35 the same day, which
# ended that: the cards now promise six rewards and a figure measured
# through two of them describes a game nobody can buy.
#   THE PREDICTION THIS WAS WRITTEN ON WAS WRONG, and R35b has the
# numbers. Two unwritten rewards look like a LOWER bound - the game must
# be easier than measured, surely, once the cards start paying - and it is
# the other way round: the rewards were never the point, the CONDITIONS
# were, and four unreachable conditions meant the Rats could not find two
# Notes to claim. The price went uncharged. Six live conditions charge it.
#   NOTE_CARDS_ON is which Notes the Rats will claim and NOTE_REWARDS_ON
# is which rewards fire; both default to all six. Setting BOTH to
#   ("Acceptable Losses", "Unexpected Resilience")
# reproduces every Tier III figure measured before today. Two dials and
# not one because the CONDITIONS move the numbers on their own: appetite
# is capped at NOTES_CLAIMED, so a newly reachable condition can take the
# Note that one of the old two would have taken later, and the hoard arms
# shift even with every reward off.
NOTE_NAMES = ("Unexpected Resilience", "Successful Integration",
              "Acceptable Losses", "Cross-Species Compatibility",
              "Controlled Failure", "Red Means Go")
NOTE_CARDS_ON = NOTE_NAMES
NOTE_REWARDS_ON = NOTE_NAMES
# The four new rewards' policies. Each is a THRESHOLD and not a lookahead:
# the model has no way to ask whether a better chance is coming, which is
# the same limit Diagnostic Trial is declared under.
#   Successful Integration treats one revealed Specimen as Value 2 for the
# Target. SI_SPEND_AT is the Target saving it waits for; 1 spends it on
# the first Specimen seen, 3 holds out for the biggest.
SI_SPECIMEN_VALUE = 2
SI_SPEND_AT = 2
# SI_CONDITION is the CLAIM condition, and it is a dial because the printed
# one is a trap: "when the Prototyrant has a Specimen grafted" is a board
# state true in 92% of games, so the Note is claimed, the pick is paid and
# nothing was decided. It is also the only one of the six that reads
# "Claim WHEN" - the other five all read "Claim AFTER" and name an event.
#   "graft"      the printed card, and what every figure before 2026-12-11
#                was measured through
#   "two_grafts" the same state with the bar raised: 2 Specimens grafted
#   "fail"       after failing an Experiment that revealed a Specimen - the
#                Specimen's Value beat you, which is what the reward is
#                about, and an event like the other five
#   "success"    after completing one that revealed a Specimen
#   "integrate"  after a COMPLETED Experiment GRAFTS a Specimen, which is
#                the card's own name and the only candidate where the
#                condition costs a board decision: on a success the Rats
#                choose which revealed part to graft, so taking the
#                Specimen can mean passing a stronger Modification
#
# "integrate" IS THE PRINTED CARD AS OF 2026-12-11 and "graft" is what it
# said until that day; every Tier III figure older than it was measured
# through "graft", so that is the restore value. The candidate table and
# why this one won are in R35c.
SI_CONDITION = "integrate"
# R35d: A DELIBERATE PASS, and until 2026-12-11 this module had no such
# thing. Controlled Failure says "Claim after DELIBERATELY committing zero
# dice to an Experiment"; attempt() commits whatever the active Rat holds
# and stops, so every zero-dice Experiment here was a FORCED pass - a Rat
# with nothing left. The condition measured 4% of games, and that 4% was
# the model's incapacity rather than the card's difficulty. The two cannot
# be told apart without this dial.
#   ZERO_DICE_NO_GRAFT already prints what the move is for: "an unattended
# Experiment grafts NOTHING; the Tyrant retains the better card and the
# other goes to the bottom. It is a way to buy a recovery." So the trade
# is real and the game already supports it - spend dice for the weaker
# graft, or keep the dice and graft nothing.
#   "never"    attempt() as it was, and every BAT figure before this date
#   "hopeless" the Rats pass whenever the Target is out of reach even on
#              maximum rolls, Red and a borrow included - a general
#              policy, which asks whether passing is good play at all
#   "note"     the same test, but only while chasing Controlled Failure -
#              which is what isolates the CARD from the policy
#   "unlikely" the test a PLAYER would use: pass when the attempt is
#              expected to fall short by CF_PASS_MARGIN or more. "hopeless"
#              is the strictest pass there is and arises 0.01 times a game,
#              so it answers nothing on its own.
#   "unlikely_note"  "unlikely", but only while chasing the card
CF_PASS = "never"
CF_PASS_MARGIN = 1.0
# CF_CONDITION is Controlled Failure's CLAIM condition, a dial for the same
# reason SI_CONDITION is: the printed one asks for a move this lab punishes
# harder than any other. Candidates measured in R35d.
#   "pass"      the printed card: deliberately commit zero dice
#   "all_in"    after committing every one of the active Rat's available
#               dice to an Experiment and failing it
#   "two_fails" after failing two Experiments in a row - THE PRINTED CARD
#               as of 2026-12-11; "pass" is what it said until that day
#               and is the restore value for every older figure
CF_CONDITION = "two_fails"
#   Cross-Species Compatibility also uses the graft set aside this round,
# which is its DAMAGE and not its dice cap: the cap is one graft's Value,
# and making this a dice effect would price it in the battle's only scarce
# currency for a card that reads as a text effect. Needs GRAFT_REVEAL 2 -
# at 1 nothing is ever set aside and the card cannot fire at all.
CSC_SPEND_AT = 1
#   Controlled Failure discards a revealed Experiment whose number is this
# high and takes the replacement from the undealt reserve, so the clock is
# untouched (R3). It does NOT peek first: the replacement can be worse,
# which is what the card says.
CF_DISCARD_AT = 4           # R53: the deck's hard half is 4, not 5+
NOTE_SPEND = True
# ACCEPTABLE LOSSES KEEPS ITS PRINTED REWARD, and the story of why is worth
# keeping. Its reward - choose which part is Spliced after a failure -
# refunds a PICK, which is exactly what a claim costs, so on one seed the
# card looked self-funding: two Notes claimed and spent read +4.4 points
# against not claiming at all. Averaged over three seeds it reads -1.2, and
# the +4.4 was seed noise - the same mistake the die price produced. A third
# of 1500 games is 500, so a third moves about 2.5 points a sigma and single
# seeds are not evidence here.
#
# The re-expression written to fix it - "reveal a fresh pair; the old Tyrant
# still takes the better one" - measures 30.5/30.6 against the printed
# 29.6/30.7. No difference, because the card fires 0.2-0.3 times a game:
# its condition, three failures inside one four-Rat rotation, is rare. So
# the printed text stays, and NOTE_REWARD_REFUND False keeps the fresh-pair
# version for anyone who wants to try it.
#
# What actually fixed Tier III was scoping Unexpected Resilience, which took
# spending from +8.6/+11.0 to about -1. One card carried the whole leak.
NOTE_REROLL_BELOW = 3
NOTE_REFUND_GAP = 2
NOTE_REWARD_REFUND = True
# "Recover them ALL" was written for an unbounded battle. In a ten-round
# one where 17% of rounds open with nothing to roll, it turns a dead round
# into a full-pool attack and measured +13 points of great-lab win rate on
# its own - which is what made claiming a Note NET GOOD for BAT and
# deleted the tier's dilemma. RESILIENCE_ALL False scopes it to the
# battle's own recovery economy, REC + PASS_RECOVERY_BONUS dice.
RESILIENCE_ALL = False
# A debt falls due on the next COMPLETED Experiment, and Wake-Up may arrive
# first - so claiming late is a bet that the lab ends before the bill. That
# is a decision worth keeping, but one unpaid debt is the cap, or both Notes
# can be claimed on the last Experiment for nothing.
MAX_UNPAID_DEBT = 1
# NOTE_CLAIM_COST is the currency a CLAIM is paid in. "pick" is R31's
# re-expression and the default. "die" banishes one of the Rats' dice
# instead, which is the table-feasible answer to Acceptable Losses being
# self-funding: a banished die physically leaves the pool, so the component
# state IS the record - nothing to flip, nothing to remember - and the
# price is no longer the same currency as that card's reward. Banishment is
# printed BAT's own concept, so it adds no vocabulary.
NOTE_CLAIM_COST = "pick"
#
# NOTE_PRICE is HOW a claim is paid, because the printed wording charges
# twice in this structure. "both" is the literal reading: the Prototyrant
# forfeits the part and the old Tyrant reclaims it, so a graft is lost AND
# a Splice joins the wall - measured at 30 points of great-lab win rate for
# the first Note against the 6 the rulebooks advertised until 2026-11-25,
# when the percentages came out of all four. "choice" keeps every
# count intact and charges what the Rats actually won: the next completed
# Experiment resolves as though it had FAILED, so the old Tyrant takes the
# better part and the Prototyrant keeps the other. That is the rulebook's
# own intent - the Rats fight thinner for it - at about a quarter of the
# Value, and it leaves conservation untouched.
NOTE_PRICE = "choice"
# DEBT_RECLAIMS is whether paying a Note's debt ALSO hands the old Tyrant
# the part the Rats did not graft, permanently, instead of returning it to
# the bottom of the Carcass deck the way a success does.
#   True is what this module did from R31 until 2026-12-11, and it was not
# a decision: assign() pays the debt by setting ok = False, and `ok` is
# read twice further down - once to choose the graft, once by
# BOTTOM_ON_SUCCESS to decide whether the other part comes back. So the
# price NOTE_PRICE = "choice" exists to charge once charged twice, which
# is the very thing its own comment says "both" does and "choice" does
# not. Hoarding one Note cost 9.5 points of great-lab under it.
#   False charges the choice alone, as that comment always claimed: the
# old Tyrant picks which part is grafted, and the other goes to the bottom
# of the deck exactly as it would had the Rats picked. That is one
# sentence on a card and one fewer card on the Tyrant's wall.
#   IT APPLIES TO A NOTE'S DEBT ONLY. pick_debt is a SHARED counter: R33's
# Cross-Contamination writes CONTAM_PICKS of it too, and the first draft
# of this dial moved the 0-Note column by 0.6 points - a game with no
# Notes in it at all - because it was re-pricing contamination as well.
# The two are counted apart now and contamination is paid FIRST, so its
# price is exactly what it was.
#   TRUE IS WHAT THE RULES PRINT, and that is the reason it is still the
# default. rules/bat.html says a successful Experiment puts the Splice the
# Rats did not graft at the BOTTOM OF THE CARCASS DECK "where it can be
# revealed again", and a failed one has the old Tyrant retain the better
# "in a Retained Splices pile". "Gives up the pick" therefore already
# means the pile, on the cards and in the book. False is a RULES CHANGE
# and needs new wording on six cards; it is modelled here so the price can
# be read, not because the module disagrees with the game.
#   "after_first" charges the choice alone for the FIRST Note of a game
# and the printed price for every one after it. That is the only one of
# the three whose price ESCALATES, which is the shape the withdrawn
# intent had, and it is one line of Tier III rules rather than six new
# cards.
DEBT_RECLAIMS = True
BANISH_ON_BREAK = False    # R19: off for the main run
TYRANT_BAG = ["purple", "purple", "blue", "blue", "green", "yellow"]
# BAG_DRAW (R49): WHICH of those six the Tyrant rolls. rules/bat.html
# prints "at random, without looking", and this module took the first
# `draws` of the list in bag order until 2026-12-13 - purple first,
# every time. No wall part has a Value above 5, so that prefix never
# reached the yellow die at all. "random" is the printed procedure;
# "prefix" restores every figure published before that date.
BAG_DRAW = "random"
# BAG_SHORTAGE (R51): what happens when the Rats banished more of a colour
# than the bag asks for. rules/bat.html setup step 3 says to take dice of
# THAT COLOUR from the banished set; this module took the best remaining
# colour by EV, of any colour, until 2026-12-14 - a different bag and a
# harder Tyrant, because the colour the Rats run short of is rarely the
# strongest one. "printed" is the book; "best_colour" restores every
# figure published before that date.
# AND THE POOL IT CARVES FROM MOVED ON 2026-12-16. rules/bat.html step 3 now
# sweeps the Rats' dice "into two piles (available dice and exhausted dice),
# excluding banished dice" and takes the Tyrant's six out of the AVAILABLE
# one, falling back to the exhausted pile and then, through BAG_SHORTAGE
# below, to the banished set. batrev took any unbanished die until that day,
# so the BOOK was the owner that changed and this followed it.
#   MEASURED FIRST: -2.3 / -1.4 / +1.3 / -1.8 on the great third at 9,000
# games a rung, the sign flipping at Hard, which made it the weaker of the
# two R55 readings even before the control. DO NOT QUOTE 1.1 POINTS AS ITS
# COST - the 20,000-game control the same day puts this dial and
# BORROW_TIERS TOGETHER at 1.05, so this row was high too, and nothing has
# measured the halves apart at a sample that could tell them apart. See
# simulation/batpeg_r55.txt. "any" restores the combined-pool carve every
# BAT figure before 2026-12-16 was measured through.
BAG_SOURCE = "available"              # "available" | "any"


BAG_SHORTAGE = "printed"

ROUND_GUARD = 300          # genuine stalls are reported, not won or lost
# THE PASS THRESHOLD, and NOT a commitment size: the battle asks
# `want_pass = ... expect < need - COMMIT_MARGIN`, so a HIGHER value swings
# while expecting to fall SHORT of the Target and is therefore BOLDER. The
# comment that stood here, "extra expected damage the policy wants", reads
# as a commitment unless `wants` is taken in the old sense of LACKS, and
# that misreading inverted BAT's whole risk axis in playertypes.py until
# 2026-12-17.
#   RE-SITED 2026-12-17 from 0.0 to 0.5, swept at 9,000 games a rung -
# 3,000 of them in the great third, so about +-0.9 on each cell:
#     margin     -0.5    0.0    0.5    1.0    1.5    2.0    3.0
#     Easy       59.1   69.3   70.4   63.3   63.7   62.7   59.1
#     Standard   37.3   47.8   50.4   44.9   44.7   43.7   40.6
#     Hard       21.0   35.8   35.7   31.1   29.3   26.8   25.8
#     Nobulous    6.2   13.7   18.5   17.8   18.5   17.3   15.9
# ONE optimum, 0.5, at every rung. Hard is a tie inside the noise (35.8
# against 35.7) and the other three peak here, Nobulous by 4.8 points. An
# earlier pass at 2,000 games a cell put four DIFFERENT optima on the four
# rungs, and the clock-slack explanation built for that drift is withdrawn
# with it: at this sample there is no drift to explain.
#   AND THE SWEEP'S SHAPE IS WRONG TOO, re-measured at 20,000 games a rung
# the same day in simulation/batpeg_margin.txt. The gain is a FLAT
# +1.4 / +1.5 / +1.5 / +1.3 on the pegged column, not the lopsided one this
# sweep shows. DO NOT QUOTE +4.8 AT NOBULOUS - it is +1.3, and Hard is not
# level either. The sweep is kept because it is where 0.5 was CHOSEN and it
# ranks the seven values, which is what a sweep is good for; it is not the
# authority on what the change is worth, and nothing about the clock or
# about the hardest rung explains a lift that is the same size everywhere.
#   SO EVERY BAT FIGURE MEASURED BEFORE 2026-12-17 RAN AT 0.0, through a
# policy that passes more often than it should. The tables further down
# this docstring, in RESULTS.txt and in the batpeg*.txt files are 0.0
# figures unless they say otherwise; only the four-rung ladder at the top
# of this file has been re-measured here.
COMMIT_MARGIN = 0.5

# How many of the Prototyrant's grafts are revealed each battle round. 1 is
# the handoff's rule. 2 reveals two, uses and exposes one and sets the other
# aside until the pile reshuffles - so the card held back cannot be destroyed
# that round. 2 is the default because it is the closer fit to BAT's printed
# ladder (64/53/38/25 against 60/52/39/27, where 1 reads 65/49/37/23) and
# because it is the round's only real decision: which graft to spend and
# which to protect. Set it to 1 for the handoff's rule.
GRAFT_REVEAL = 2

# THE RATS' HEALTH, POOLED. In the battle the dice are already a shared pool,
# but Health is still per-Rat - so a knockout costs four dice as well as a
# Rat, and that is what turns one knockout into the next. 2.62 dice a round
# are sitting banished behind downed Rats, against 3.69 available.
# SHARED_HP pools Health the way the dice already pool: damage comes off one
# track, nobody goes down until it is empty, and every die stays in the pool
# for the whole battle. The printed total is sum(RAT_HP) = 6, so 6 is the
# neutral setting and the dial is what the simulation tunes.
# Note this makes the retargeting Attack cards - Adaptive Strike, Predatory
# Instinct - cosmetic, since all damage lands on the same track.
# JON, 2026-11-19: "Keep the separate dice pools during the experiment
# phase, but pool the dice and the hp during the battle... think of it as the
# base HP for the prototyrant." So this is not pooled RAT Health - it is the
# PROTOTYRANT's Health track, and the Rats ride it. The Experiment phase is
# untouched either way: nothing there damages Health, and lab dice stay
# per-Rat through self.available(rat).
# False restores the handoff's per-Rat 1/1/2/2 and every figure measured
# before this. 12 is where the sweep landed; the printed total is 6, and
# pooling also recovers the overkill a per-Rat track wastes.
SHARED_HP = True
SHARED_HP_START = 12

# RED IN THE BATTLE, WORKED AS IN THE EXPERIMENT PHASE. The handoff says
# "Red counts toward the cap", but
# Rats' four personal dice were the only thing all_dice() returned, so Red
# was used all through the lab and then vanished at Wake-Up. It is the
# strongest die in the game - EV 1.17 against Purple's 1.00 - and the battle
# pool averages under five available dice, so this was a material omission
# rather than a rounding one.
# RED_OR_ABILITY is the printed either/or: "the printed choice of Red or the
# graft ability", so committing Red forgoes the graft's damage text.
# Red keeps its own rule rather than joining the pool:
#   * only the ACTIVE RAT may commit it, and only while that Rat holds it
#   * it counts toward the graft's dice cap, so taking it costs a pooled die
#   * it EXHAUSTS when committed, like every other die, and has to be
#     recovered before its holder can commit it again
#   * afterwards it moves to a non-active Rat, as rules/bat.html has it
RED_IN_BATTLE = True
RED_OR_ABILITY = True
# RED_SET_ASIDE_IN_BATTLE. In the Experiment phase Red is SET ASIDE
# after use and is back the next turn. Carrying that into the battle,
# where every other die exhausts and recovery is the scarce resource,
# made Red the one die that never runs out - most of the +9.0 points it
# was worth. Off, Red EXHAUSTS like any other committed die and has to
# be recovered, so it is a resource with real downtime. True reproduces
# the figures measured before 2026-11-19.
RED_SET_ASIDE_IN_BATTLE = False

# R37. THE PROTOTYRANT'S FACE. Two double-sided cards give four faces, and
# which one is in play is READ OFF the Lab Rats' A/B composition rather
# than chosen: Rummage and Fidget pick the card (same side / different),
# Whiz and Mottle pick the face. Those are the statline pairs - Rummage
# and Fidget are HP 1 / REC 2, Whiz and Mottle are HP 2 / REC 1 - and the
# rule splits the sixteen compositions 4 / 4 / 4 / 4, which bucketing by
# the NUMBER of B sides cannot do (C(4,k) is 1, 4, 6, 4, 1).
#   EVERY GAME HAS A FACE, so the ladder is measured through the best one
# and the four have to be close in value. All four sit on a lever that
# BINDS - the commit colour, recovery, graft survival, the dice cap - and
# none of them touches Health: whylose.py counted the great third's losses
# at 0.0% Health on Hard and Nobulous, so a toughness face would be a dead
# card on half the ladder.
#   PH1 IS THE LOW FACE AND TWO REPLACEMENTS FAILED. As printed it waives
# the commit colour on every attack and lifts the ladder +4.2 / +1.6 /
# +3.3 / +1.6, against PH2's +3.3 and PH4's +2.8 at Standard; at Nobulous
# the four read 22.5 / 25.5 / 23.2 / 23.8, PH1 last by 3.0 points, which is
# 3.4 sigma on a pairwise difference and the one asymmetry this sample
# resolves. Measured instead as
#   a free Red die once a battle   +3.1 / +4.7 / +5.1 / +5.1
# it overshoots by half again, because there is one red die in seventeen,
# it rolls the best, and getting it back ready means committing it again
# next round - "one die" understates it twice over. Measured as
#   the Red/graft either/or suspended once   +1.6 / +1.2 / +1.8 / -0.3
# it reads too small, AND THAT FIGURE IS NOT USABLE: GRAFT_DAMAGE carries
# flat battle damage for 3 of the 16 Upgrades, so on 81% of grafts the
# trade PH1 would suspend costs the Rats nothing here and suspending it
# buys nothing. The printed card would be worth more than the model can
# see, by an amount the model cannot say - so it was rejected for being
# unmeasurable and not for the number.
#   AND DO NOT READ A SLOPE OFF THOSE ROWS. A lift per rung is the
# difference of two 20,000-game cells, so it carries 0.89 of a point of
# noise, and the max-minus-min of four perfectly flat estimates runs to
# 2.6 a fifth of the time - which is exactly PH1's. The measured spreads
# were 2.6 / 2.0 / 1.8 / 0.6 and not one clears the 95% line for a flat
# lift. What this sample resolves is a pairwise gap at one rung.
#   THE LADDER, RE-PLACED WITH A FACE IN PLAY. Every composition gets a
# face, so the figure the hero was placed at - PROTO_FACE None - is not the
# game, and the faces add +3.1 on average. THAT IS A LEVEL ERROR AND NOT A
# SHAPE ONE: the mean lift per rung is +3.4 / +2.6 / +3.4 / +2.9, a spread
# of 0.8 where four averaged cells carry about 0.45 of a point of noise
# apiece. A level error wants a uniform dial, so the Specimen table is the
# wrong instrument for it, and from 2026-12-02 it was paid out of the
# Wake-Up recovery instead, 4 -> 3, costing -2.1 / -2.9 / -2.7 / -4.5.
#   THE ATTACK DECK PAYS IT NOW, SINCE 2026-12-03, and the recovery has
# gone back to 4. See R39: two of the seven Tyrant Attacks stopped pushing
# Health - which whylose.py shows ends 0.0% of the great third's games at
# Hard and Nobulous - and now exhaust a die each, the lever 100% of
# unbreakable rounds are short of. That costs -2.5 / -2.6 / -3.0 / -2.9:
# 2.7 points on average against the Wake-Up step's own 3.1, at a spread
# of 0.6 against its 2.4. SLIGHTLY CHEAPER AND FAR FLATTER, which is the
# whole shape of the trade - the level came up about +1.4 and the shape
# error fell from 5.1 to 3.1. Take both rows off bathero.txt's own
# measured line and not off these rounded means: subtracting the rounded
# tuples reads -2.5 / -2.7 / -3.1 / -2.9, which is a tenth out at two
# rungs. The four faces then place against peg.HOUSE at
#   PH1   72.9 / 51.7 / 37.3 / 20.0      |off| 1.5   shape 3.5
#   PH2   73.1 / 54.1 / 40.0 / 23.0      |off| 2.4   shape 3.4
#   PH3   74.2 / 53.3 / 38.9 / 20.2      |off| 2.0   shape 4.7
#   PH4   73.3 / 53.0 / 39.5 / 20.5      |off| 1.8   shape 3.5
#   mean  73.3 / 53.0 / 38.9 / 20.9      |off| 1.5   shape 3.1
# with Standard in band at 53.0 and SPECIMENS_IN_POOL at 7 / 7 / 7 / 8 -
# the same table the faceless placement chose, so re-deriving it with a
# face in play did not move it. 20,000 games a cell, seed 20.
#   UNDER THE WAKE-UP PAYMENT THE SAME ROWS READ, face by face, PH1 75.2,
# 52.2, 37.6, 18.2; PH2 72.5, 52.9, 40.4, 21.1; PH3 73.8, 52.8, 39.5,
# 18.6; PH4 73.2, 53.2, 39.6, 19.2; and the mean 73.7, 52.8, 39.3, 19.3 at
# |off| 2.1 and shape 5.1. Written with commas on purpose: check_app_sync
# scrapes the rows above by their shape, and a second set in that format
# would be scraped as a competing claim.
#   THE RESIDUAL TILT WAS NOT CLOSABLE WITH THE DIALS BAT HAS, AND IT WAS
# NOT CLOSED WITH ONE. Under the Wake-Up payment Easy ran +3.2 and
# Nobulous -1.9; the paragraphs below are that argument and they still
# hold for a DIAL. What closed most of it was card text - the deck's cost
# is nearly flat where the Wake-Up step was steepest at the bottom - and
# Nobulous now reads -0.3 with shape 3.1 against 5.1. What is left is
# about +1.4 of LEVEL, mostly on Easy and Standard.
#   READ THE REST OF THIS BLOCK AS THE HISTORY IT IS. Easy was
# +3.2 and Nobulous -1.9, which IS a shape error and IS what
# SPECIMENS_IN_POOL is for - but on the hero that dial reads -1.7 / -1.3 /
# -0.8 across 5->6->7->8, so Easy at 7 is already past its useful part,
# and Nobulous 8 -> 7 reads +0.3, dead, and backwards besides: a setup
# column whose Specimen count FALLS as the difficulty RISES reads wrong
# however it measures. ROUND_LIMITS is the only other per-rung dial and a
# round is worth 7.7 to 16.2. The dial faded because the hero's binding
# constraint is the DICE POOL and a Specimen moves the wall's TARGET.
#   AND THAT TILT IS THE PAYMENT'S, NOT THE FACES'. Measuring the Wake-Up
# 4 arms properly - bathero.py section 2, which the scratch harness never
# kept - the faces are the best-SHAPED arm in the whole file: mean 75.8 /
# 55.7 / 42.0 / 23.8, shape 2.8, better than the no-face baseline's 3.7 and
# much better than the placement's 5.1. They are simply 4.2 points too high
# everywhere, exactly as the flat +3.4 / +2.6 / +3.4 / +2.9 lift says. What
# tilts the ladder is the PAYMENT: Wake-Up 4 -> 3 is one number, but its
# effect is -2.1 / -2.9 / -2.7 / -4.5, a spread of 2.4 and steepest at
# Nobulous, the rung already running harsh.
#     AND THAT SPREAD IS TWO STREAMS, WHICH IS WHY IT IS WRITTEN DOWN. One
# 20,000-game stream cannot carry it: a cost cell holds about 0.9 of a
# point, four flat estimates spread 2.4 or more about a fifth of the time,
# and a 4000-game ranking read the same cost at a spread of 0.8. So it was
# re-drawn on seed 77 - batpay.txt and batpay.seed77.txt - and came back
# -1.5 / -3.0 / -3.2 / -4.9. The two streams disagree on the middle rungs
# and agree on the only thing claimed here: Nobulous is taken harder than
# Easy, by 2.4 and 3.4, which is about 3 sigma on the mean of two. READ
# THAT AS THE METHOD AND NOT AS A FOOTNOTE - the direction survives two
# streams, the per-rung shape does not, and nothing above the Easy /
# Nobulous gap should be read off either row.
#   THE THREE ADD UP to within a
# rounding step - baseline +2.0 / +2.7 / +0.1 / -0.3, plus the lift, plus
# the cost, gives +3.3 / +2.4 / +0.8 / -1.9 against the placement's +3.2 /
# +2.4 / +0.8 / -1.9, Easy 0.1 out because every term is printed to one
# decimal - so "a level error wants a uniform
# dial" was right about the faces and wrong about the dial: ONE NUMBER IS
# NOT A FLAT EFFECT.
#   IT IS STILL THE ONLY DIAL WITH THE RANGE, which is why the tilt is
# recorded and not closed. Eight Specimen cards exist and the table is
# already 7 / 7 / 7 / 8, so the entire remaining travel is 8 / 8 / 8 / 8 -
# about -0.8 at three rungs and nothing at the fourth, against 4.2 to pay -
# and it would ADD tilt at the end that cannot move. Every other dial is a
# whole round or a whole deck card, 8 to 27 points a step. So the shape
# error above is the price of the only instrument that had four points in
# it.
#   AND THE FLATTER PAYMENT WAS LOOKED FOR - batpay.py, eight candidates,
# two streams - SO DO NOT LOOK AGAIN WITHOUT READING IT. The search found
# one that beats this payment on level AND shape, Wake-Up 3 plus all eight
# Specimens, and it was refused on 2026-12-02 because this payment already
# puts the hero at the same |off| as NAP and AoS. See the decision at the
# PROTO_HERO dials below: the gap left is the SET's gap.
#   AND CAP_FLOOR 4 -> 3 IS NOT THE ROUNDING ERROR THIS BLOCK CALLED IT.
# It said the move "fires on 3.7% of rounds", which is CAP_FLOOR 3's rate,
# not 4's: the exposed graft's Value is 2 about 3.7% of the time and 3
# about half the time, so the FLOOR AT 4 fires on roughly 54% of rounds and
# dropping it to 3 withdraws the floor from half the battle. batpay.py
# prices the move at 3.5 and 3.6 points on two streams - the best |off| of
# any candidate, 1.8 - and rejects it on SHAPE, 8.8 and 9.0, the worst
# figures in any BAT file, because a RECURRING cost is paid on Easy's
# 12-round clock half again as often as on Nobulous's 8. Right conclusion,
# wrong reason, and the wrong reason was a misread dial.
#   THE HERO IS PROTO_HERO AND THE FIGURES ABOVE HAVE A FILE BEHIND
# THEM. It was a harness monkeypatch of choose_rat, may_use_red and
# start_battle plus four dial assignments, re-typed in every scratch script
# that measured it, so nothing could hold a figure here to anything. See
# R38 for the dial and bathero.py for the re-derivation: it ASSERTS each
# row above and fails rather than drifting, and check_app_sync ties the
# rows to bathero.py's table and to HERO_PROVENANCE's file offline.
#   PROTO_HERO DEFAULTED OFF UNTIL 2026-12-03 and is on now, so the nine
# dials check_app_sync pins to the rulebook and the mod are read through
# _shipped() there rather than off the raw global. The hero
# moves three of them - the dice cap floor, the Wake-Up recovery and the
# Specimen table - and moves them through cap_floor(), opening_recovery()
# and specimens_in_pool(), never by reassigning the pinned global.
#   None is the shipped battle and every published figure was measured
# through it.
PROTO_FACE = None          # None | "PH1" | "PH2" | "PH3" | "PH4"
PROTO_FACES = ("PH1", "PH2", "PH3", "PH4")
assert PROTO_FACE is None or PROTO_FACE in PROTO_FACES

# R38. THE HERO: ONE RAT FIGHTS THE BATTLE. 20 Strong seats a hero against
# the boss, and the Prototyrant battle had no equivalent - four Rats took
# turns by the Experiment phase's sort, which is why the red die needed a
# holder, a set-aside rule and a hand-off. PROTO_HERO replaces all of that
# with one Rat and a seated die, and the Prototyrant's own dial becomes
# Buff HP rather than the red die's bookkeeping.
#   IT IS FOUR CHANGES AND NOT ONE, and all four are load-bearing:
#     * choose_rat returns the same Rat every battle round
#     * may_use_red drops the holder test, so the seated die is committable
#     * the four printed RECs become one number for the battle
#     * three economy dials move - see PROTO_HERO_* below
# THE SECOND IS NOT A BUFF BOLTED ON. With one Rat active forever,
# red_holder is by construction a NON-active Rat, so may_use_red's printed
# "only while that Rat holds it" is false on every single round and Red -
# the strongest die in the game, EV 1.17 against Purple's 1.00 - would be
# uncommittable for the whole battle. Seating it is what keeps the hero
# playing with a full pool, not what makes it strong.
#   THE SEATING IS GUARDED ON in_battle AND THE GUARD IS INERT, which is
# worth knowing rather than trusting. The harness that measured the R37
# figures dropped the holder test unguarded, so it read as loosening Red in
# the LAB phase too - but may_use_red has exactly two call sites,
# best_commit and battle_round, and both are battle code: the lab phase has
# its own Red path and never asks. The two forms measured +0.0 apart on
# every one of sixteen cells, EXACTLY and not within the noise, because
# where either is called they are the same function. The guard is in for
# readability and bathero.py asserts the equality, so a lab-phase call site
# added later breaks it instead of quietly moving a published figure.
#   REC IS FLATTENED IN start_battle AND SO ONLY IN THE BATTLE. The lab
# phase keeps the four printed RECs, which is what the A/B composition
# rule reads to pick the face: see R37.
#   AND IT IS NOT THE OTHER HERO. finale.py's HERO dial is NRJ's Imposter,
# and README's "hero axis" is the finale's hero cards; neither has anything
# to do with this. batpeg.py SETS the pre-hero dials itself before it
# measures, because this file's ladder is peg.LADDERS["BAT"] and the
# hero's is not - it ASSERTED them until 2026-12-03, which stopped being a
# guard and became a crash the day the hero shipped.
PROTO_HERO = True
PROTO_HERO_REC = 1               # battle REC, so a pass pays 1 + 2 = 3
PROTO_HERO_CAP_FLOOR = 4         # the exposed graft's Value is 2, 3 or 4
PROTO_HERO_OPENING_RECOVERY = 4  # the Wake-Up recovery; see R39
PROTO_HERO_SPECIMENS_IN_POOL = {"Easy": 7, "Standard": 7, "Hard": 7,
                                "Nobulous": 8}
#   THE RECOVERY WENT BACK TO 4 ON 2026-12-03, because the Attack deck
# now pays for the faces instead. R39 has the measurement: the deck's two
# dice riders cost what the Wake-Up step was costing, in the same currency,
# and the pair reads |off| 1.5 / shape 3.1 against the 2.1 and 5.1 this
# file carried until then. The hero's economy block consequently reads 4 at the Wake-Up and 3
# at the pass, which is no longer the same number in both places - the
# rulebook and the mod overlay both print it and check_app_sync pins all
# three to opening_recovery().
#   WHAT FOLLOWS IS THE 2026-12-02 DECISION AND IT STILL STANDS. batpay.py
# priced eight candidates against the cost peg.HOUSE asks for and found one
# that beats it on BOTH measures on BOTH streams - Wake-Up 3 plus all eight
# Specimens at every rung, |off| 1.5 and shape 4.3 against 2.1 and 5.1. It
# was REFUSED on 2026-12-02, and not for want of evidence:
#     shipped NAP                   |off| 4.2   shape 12.7  floor 9.9

#       (NAP re-measured 2026-12-10, the colour rule's gate lifting
#        on stored progress: |off| 2.1 -> 2.6 and shape 8.4 -> 10.0,
#        the floor falling 6.6 -> 5.8. It moved AWAY from the peg on
#        both measures, so the refusal rests on an easier comparison
#        than it did and not a harder one. AoS is still the tighter
#        of the two and the sentence below is written against it.)
#     shipped AoS                   |off| 3.8   shape 11.3  floor 11.3

#       (AoS re-measured 2026-12-09, flat fronts and a finale that
#        forgives two: |off| 2.1 -> 1.9, and it left its floor, which
#        it was the only family sitting on. RE-MEASURED 2026-12-15, the
#        Assembly offer cut six -> five: |off| 1.9 -> 1.6 and shape 6.7
#        -> 6.5 against a floor still at 6.1, moving towards the peg on
#        both. RE-MEASURED AGAIN THE SAME DAY, the nine Assembly backs
#        re-coloured so no two fronts read alike: |off| 1.6 -> 1.8 and
#        shape 6.5 -> 6.3 against a floor that ROSE to 6.3, so AoS is
#        back ON its floor and the two measures now point opposite
#        ways. Both of those moves are 0.2-point cell differences at
#        one seed and the change was measured free before it shipped -
#        see peg.py's AoS block.  RE-MEASURED A FOURTH TIME THE SAME
#        DAY and this one is a BUG FIX, not a design change: a
#        required-colour shortfall fails the whole finale stage, which
#        rules/aos.html has always printed. |off| 1.8 -> 2.1 and shape
#        6.3 -> 7.3 against a floor that rose with it, so AoS is still
#        on its floor and has moved AWAY from the peg on both measures.
#        THE SENTENCE BELOW CALLING AoS THE TIGHTER OF THE TWO IS NOW
#        WORTH 0.15, not the 0.42 it was worth this morning - 2.05
#        against NAP's 2.20. If NAP is ever re-measured upward by a
#        fifth of a point the comparison inverts and this refusal rests
#        on NAP instead, so check both before leaning on it. The refusal below rests on the hero
#        beating BOTH shipped families on BOTH measures, and it still
#        does: 1.5 and 3.1 against 2.1 and 7.3. ON LEVEL THAT IS AN
#        EASIER COMPARISON THAN THE 1.6 IT REPLACED, and the fix above
#        made it easier again on BOTH measures, so the refusal is
#        recorded as resting on shape, where the hero's margin is 3.2
#        points and not 0.3. RE-MEASURED A THIRD TIME THE SAME DAY,
#        the Build colours on the Assembly fronts re-paired so all six
#        pairings print: |off| 1.8 -> 1.8 and shape 6.3 -> 6.1 against
#        a floor that FELL to 6.1, so AoS is still on its floor and the
#        row above carries the new shape. Unlike the backs, Build
#        colours do feed the model, so that grid could have moved and
#        did not: every rung landed within 0.1. The hero's shape margin
#        is 3.0 points now and the refusal is unchanged.)
#     hero, as it ships             |off| 3.3   shape 5.3   floor 0.9
#   ALL NINE FIGURES ABOVE HAVE BEEN RE-READ TWICE, ON 2026-12-16 AND
# 2026-12-17, EACH TIME BECAUSE JON RE-PLACED THE TARGET. NOTHING WAS
# RE-MEASURED EITHER TIME and all three ladders are where they were; see
# peg.py or simulation/batpeg_margin.txt for the row, which is deliberately
# not typed again here. On level:
#     NAP   2.2 -> 5.0 -> 4.2       AoS   2.1 -> 4.5 -> 3.8
#     hero  1.5 -> 4.7 -> 3.3
#   AND THE CLAIM THAT ONLY THE LEVEL COLUMN MOVES WAS WRONG. This block
# said the shape and floor columns were untouched "because shape is read
# off a ladder's own span and does not care where the target sits". Shape
# error is measured against the TARGET'S steps, and shape_floor() is
# exactly (target span - family span), so BOTH columns move whenever the
# target does. They moved a long way on 2026-12-16 and nothing followed
# them, so all three shape/floor pairs above sat at the PRE-12-16 target's
# values for a day. What they really did:
#     NAP   shape 11.1 -> 13.0 -> 12.7     floor 5.9 -> 9.8 -> 9.9
#     AoS   shape  7.3 -> 11.2 -> 11.3     floor 7.3 -> 11.2 -> 11.3
#     hero  shape  3.1 ->  5.2 ->  5.3     floor 0.0 -> 0.8 -> 0.9
# THAT IS THIS BLOCK'S OWN ERROR and not a consequence of either
# re-placement, which is why it is corrected rather than dated.
#   THE 2026-12-02 REFUSAL IS UNAFFECTED AND ITS MARGIN IS WIDER. It rests
# on the hero beating both shipped families on both measures, and it does
# so by more than before: 3.3 and 5.3 against AoS's 3.8 and 11.3 and NAP's
# 4.2 and 12.7. The shape margin it is recorded as resting on is 6.0 points
# against AoS now, not the 3.0 written above.
#   WHY THE SECOND RE-PLACEMENT IMPROVED EVERY ROW: it was a FLAT lift of
# 1.4 points at each rung, batrev's own pass threshold having moved 0.0 ->
# 0.5, and all three ladders sit mostly ABOVE the target, so raising it
# closes the gap. A flat lift preserves the span - 53.2 -> 53.3 - and the
# steps sum to the span, so the floors moved a tenth. That is what
# distinguishes it from the 2026-12-16 move, which changed both at once.
#   AND THE REFUSAL'S OWN PREMISE INVERTED ON LEVEL. The sentence this
# table was built to support is "the hero beats BOTH shipped families on
# BOTH measures", and on level it now beats only one: 4.7 against NAP's 5.0
# but BEHIND AoS's 4.5. THE REFUSAL STILL STANDS, because it was recorded as
# resting on SHAPE - see the AoS block above, where the margin was
# deliberately moved onto shape when the level margin fell to 0.15 on
# 2026-12-15 - and on shape the hero's 3.1 still beats 7.3 and 11.1 by a
# wide margin. But the level half of the argument is gone, so do not quote
# it, and if the refusal is ever re-opened it has to be re-argued on shape
# alone or re-measured outright.
#   THESE THREE FIGURES SAY NOTHING ABOUT WHETHER THE RE-PEG WAS RIGHT.
# They all got worse because the peg moved, which is what re-placing a
# target does to everything measured against it; whether NAP and AoS come
# down to BAT or BAT goes back up to them is the open call, and peg.py's
# BAT block carries it.

# The hero was ALREADY at family standard when the arm was refused - 2.1 at
# shape 5.1, the row this table carried until 2026-12-03, and better shaped
# than either family that shipped. So the Specimen arm bought 0.6 of level
# past a bar NAP and AoS do not clear, and spent a printed clause of the
# "Questionable Procurement" Protocol and the Specimen pool's existence as
# a per-rung dial to do it.
#   THE REPOINT ONLY MADE THAT REFUSAL EASIER, which is why the row above
# is the hero as it SHIPS and not the hero as it was refused against. At
# 1.5 and shape 3.1 the arm's own 1.5 and 4.3 buy no level at all and are
# worse shaped. Be exact about the limit of that, though: the arm was
# measured through the OLD attack deck, so re-pricing it under R39 would
# need its own 20,000-game run. Nobody has run one, and the decision does
# not rest on it.
#   SO DO NOT TUNE THIS TABLE TO CLOSE A GAP TO peg.HOUSE. The gap is the
# set's own gap. batpay.py has the full search and the two streams.
# Where the figures the R37 block publishes can be re-derived. peg.py keeps
# its provenance the same way, and for the same reason: a figure in a
# comment with no file behind it cannot be checked and cannot be rerun.
HERO_PROVENANCE = "simulation/bathero.txt"


# THE THREE MOVED DIALS ARE READ THROUGH THESE AND NOWHERE ELSE, so there
# is one place to look for what the hero changes and the shipped dial keeps
# its published value as a module default - which matters because
# check_app_sync pins OPENING_RECOVERY to the rulebook and the mod.
def cap_floor():
    """R25's floor, as the hero or the shipped battle sets it."""
    return PROTO_HERO_CAP_FLOOR if PROTO_HERO else CAP_FLOOR


def opening_recovery():
    """R14's one-off recovery at the Wake-Up transition."""
    return PROTO_HERO_OPENING_RECOVERY if PROTO_HERO else OPENING_RECOVERY


def specimens_in_pool(level):
    """How many of the eight Specimens are seeded into the Splice deck.

    PARTS_AT_SETUP keeps its name: playtest/dist/bat_rules.js reads
    PARTS_DECK off it and check_app_sync pins that pairing, and the lab
    is frozen. A variable is not card text - the ten CARDS that still
    said "part" were fixed on 2026-12-13.
    """
    return (PROTO_HERO_SPECIMENS_IN_POOL if PROTO_HERO
            else SPECIMENS_IN_POOL)[level]

# Experiment titles, in the order generator/build_bat.py prints them,
# so the seeded playthrough can name its cards.
EXPERIMENT_NAMES = [
    "Baseline Calibration", "Fine Motor Trial",
    "Structural Stress Trial", "Contaminated Tissue",
    "Performance Trial", "Load-Bearing Trial",
    "Diagnostic Trial", "Rapid Response Trial",
    "Full-Spectrum Trial", "Workspace Efficiency Study",
    "Restricted Materials Trial", "Independent Performance Trial",
    "Resource Depletion Study", "Reliability Trial",
    "Reagent Exclusion Trial", "Containment Failure",
    "Endurance Trial", "Field Retrofit Trial",
    "Methodological Optimization", "Degraded Tissue Study",
]

RAT_NAMES = ["Rummage", "Fidget", "Whiz", "Mottle"]
# THE DEFAULT ASSIGNMENT IS SIDE A FOR EVERY RAT, and it is what every
# published figure in this repository was measured through. All eight
# abilities are implemented (see the omission log) - the four B sides are
# "tool_keeper", "fine_tuning", "prepared" and "specimen_adapt" - so a
# composition is played by changing this list and nothing else.
#   DO NOT CHANGE IT TO MEASURE ONE. Assign per Game instead, or every
# figure in the repository moves at once.
RAT_ABILITY = ["careful_borrower", "jury_rig", "self_sufficient",
               "experimental"]

# Flat, unconditional battle damage a graft adds when the Rats attack with
# it revealed. Everything not named here is modelled as Value only.
GRAFT_DAMAGE = {
    "Titanium-Toothed Mole": 3,
    "Voltaic Mantis": 2,
    "Piercing Horn": 2,
    "Reinforced Jaw": 2,       # printed "if a Purple hit is applied"
    "Serrated Claws": 1,
}
# The same, for a SURVIVING Splice's effect against the Rats (R20).
SPLICE_DAMAGE = {
    "Titanium-Toothed Mole": 3,
    "Voltaic Mantis": 2,
    "Piercing Horn": 2,
    "Reinforced Jaw": 2,
    "Serrated Claws": 1,
}
# Damage the graft subtracts from an incoming attack before the threshold
# check. Defence cards only.
GRAFT_SOAK = {
    "Ironback Beetle": 3,
    "Layered Carapace": 2,
    "Thickened Hide": 1,
}
# R50: the other three Defence cards, whose reduction is PER DIE OF A
# COLOUR and so cannot be a flat entry above. A tuple is the colours the
# card names; an int is "that many colours of your choice".
GRAFT_SOAK_COLORS = {
    "Chromatic Plating": ("blue", "green"),
    "Reactive Shell": ("purple", "yellow"),
    "Prismatic Tortoise": 2,
}
# COLOR_SOAK (R50): off restores every figure published before
# 2026-12-13, when these three did nothing in any hand.
COLOR_SOAK = True
# R34: the Modifications' battle text. Their ownership clauses are written
# for a RAT holding a card - "the holder may not borrow dice", "may not use
# the Red die", "has 1 less Health", "cannot be selected as active on
# consecutive turns" - and in this structure grafts belong to the
# PROTOTYRANT and Health is one pooled track. Rulings, narrowest first:
#   Adrenal Gland     +3 damage; the Prototyrant's track starts 1 lower
#   Bone Plating      soaks 2; the active Rat recovers 1 less on a pass
#   Secondary Brain   +1 damage; Red may not be committed while it is the
#                     exposed graft (the either/or it already had)
#   Extra Limbs       +1 damage; no borrowing while it is exposed
#   Redundant Organs  the first time the Prototyrant would fall, it holds
#                     at 1 and this part is destroyed instead
#   Hypermetabolism   recovery +2 on a pass while exposed; declared
#                     OMITTED on the lab side, where its cost sits
GRAFT_DAMAGE.update({
    "Adrenal Gland": 3,
    "Secondary Brain": 1,
    "Extra Limbs": 1,
})
SPLICE_DAMAGE.update({
    "Adrenal Gland": 3,
    "Secondary Brain": 1,
    "Extra Limbs": 1,
})
GRAFT_SOAK.update({
    "Bone Plating": 2,
    "Redundant Organs": 1,
})
MOD_NO_RED = "Secondary Brain"
MOD_NO_BORROW = "Extra Limbs"
MOD_PASS_PENALTY = "Bone Plating"
MOD_LAST_STAND = "Redundant Organs"
MOD_HP_COST = "Adrenal Gland"
MOD_RECOVER = "Hypermetabolism"
MOD_RECOVER_BONUS = 2

# A graft worth taking for its text even a point down on Value.
GRAFT_EFFECT_BONUS = dict((n, 1) for n in
                          list(GRAFT_DAMAGE) + list(GRAFT_SOAK))


def mod_text(name):
    """Is this part's R34 text live? True for everything but a
    Modification while MOD_TEXT is off. Every read of the damage, soak
    and drawback tables goes through here, so the dial cannot be
    half-applied - which is how PROTOCOL_EFFECTS used to gate one of
    the six and none of the other five.
    """
    return MOD_TEXT or name not in MOD_SET


def graft_damage(name):
    return GRAFT_DAMAGE.get(name, 0) if mod_text(name) else 0


def splice_damage(name):
    return SPLICE_DAMAGE.get(name, 0) if mod_text(name) else 0


def graft_soak(name):
    return GRAFT_SOAK.get(name, 0) if mod_text(name) else 0


def color_soak(name, rolled):
    """R50. What a colour-keyed Defence graft takes off this attack.

    `rolled` is the attack's dice as (colour, damage) pairs. The printed
    wording is "by 1 each" - per DIE, not per colour - and a die that
    dealt nothing cannot be reduced, so each die of a named colour is
    worth min(1, its own damage) and no more. Card bonuses are not dealt
    by dice and are not reducible here; Terrifying Roar sets hits to 0
    before this is read, and the floor at the call site keeps it there.
    """
    if not COLOR_SOAK or not mod_text(name):
        return 0
    spec = GRAFT_SOAK_COLORS.get(name)
    if spec is None:
        return 0
    if isinstance(spec, int):
        # "two colors of your choice ... for this attack": the choice is
        # made with the roll on the table, so it is the best pair there.
        per = {}
        for c, v in rolled:
            per[c] = per.get(c, 0) + min(1, v)
        return sum(sorted(per.values(), reverse=True)[:spec])
    return sum(min(1, v) for c, v in rolled if c in spec)


def graft_effect_bonus(name):
    return GRAFT_EFFECT_BONUS.get(name, 0) if mod_text(name) else 0


def has_modelled_text(name):
    """Does this part carry battle text this module actually resolves?
    False for a Modification with MOD_TEXT off, which is what makes
    forced_unmodelled honest under the dial.
    """
    return mod_text(name) and (name in GRAFT_DAMAGE or name in GRAFT_SOAK
                               or (COLOR_SOAK
                                   and name in GRAFT_SOAK_COLORS))

# ======================= THE NRJ OVERLAY MODULES ========================
# Tiers are not difficulty: I Agenda, II Contamination, III Exploitation,
# each including the ones before. bat.py models all three for the PRINTED
# game; these are the revisions this structure needs. R32-R34 record them.
TIER = "none"              # "none" | "I" | "II" | "III"
PROTOCOL_PICK = None       # force one Protocol by name, for pricing
MODS_DISPLACE = 6          # ordinary Upgrades the Modifications replace

# Tier II, from generator/build_nrj.py's MODS. Values 4-5 against ordinary
# Upgrades' 2-4, so the tier inflates the pool's VALUE without touching the
# wall's COUNT - and Value favours the old Tyrant, whose Splice Value is
# both the Target to meet in one blow and the dice it rolls back.
MOD_NAMES = ["Extra Limbs", "Secondary Brain", "Adrenal Gland",
             "Bone Plating", "Redundant Organs", "Hypermetabolism"]
MOD_VALUES = [4, 4, 5, 4, 5, 4]
MOD_CATS = ["Mobility", "Senses", "Power", "Defense", "Defense", "Senses"]
MOD_SET = frozenset(MOD_NAMES)

# R40: THE TWO DIALS THAT SPLIT TIER II INTO ITS HALVES, for batii.py.
# The tier does two things at once - it raises the part pool's VALUE and
# it adds six cards with battle TEXT - and until these existed neither
# could be measured on its own. Both default to the shipped tier, so no
# published figure moves.
#   MOD_TEXT False    the six print no battle text: no damage, no soak,
#                     no drawback, no last stand, no recovery, and no
#                     policy nod in graft_score. Tier II is its Value
#                     alone.
#   MOD_VALUE_FLAT n  every Modification is worth n instead of
#                     4/4/5/4/5/4. At 3, the ordinary Upgrades' mean,
#                     Tier II is its text alone.
MOD_TEXT = True
MOD_VALUE_FLAT = 0
# R41: AND THE ONE THAT SEPARATES THE TIER'S TWO TARGETS. A part's
# Value is read in four places - R2's EXPERIMENT Target in the lab, the
# Splice Value a blow must meet, the dice that Splice rolls back, and the
# exposed graft's dice cap - and only the first is a lab reading. Set this
# to n and a Modification counts as n for the Experiment Target alone,
# keeping its printed Value everywhere else. 0 is off: the printed Value is
# read everywhere, which is the shipped tier and the printed rule.
#   IT CARRIES ABOUT ELEVEN OF TIER II'S FOURTEEN POINTS, with the wall
# carrying the rest and the two compounding - batii.py section 3.
#   THIS COMMENT SAID "THE WHOLE OF THE STEP" UNTIL IT WAS MEASURED
# PROPERLY, and the reason is worth keeping: the first read of this dial
# was 150 games, where it moved the great third not at all and the lab's
# failure rate by ten points, which looked like a clean answer in the
# other direction. 150 games is 44 in a third and carries about 7 points.
# Nothing under three streams at a real sample is a finding in this model,
# and that is written down twice elsewhere in this file.
MOD_TARGET_VALUE = 0
# ...and the two that split it by WHO HOLDS THE PART. The same Value
# is the Splice a blow must meet and the dice that Splice rolls back
# when the old Tyrant holds it, and the exposed graft's dice cap, its
# destruction threshold and its R24 cash-in when the Prototyrant does.
# Conservation ties the two - the wall is the complement of the grafts
# - so a Value that rises rises on both sides at once, and the only
# way to see which side the tier is charged on is to hold one still.
MOD_WALL_VALUE = 0
MOD_GRAFT_VALUE = 0

# Tier I, from the same file's PROTOCOLS.
PROTOCOL_NAMES = ["Cross-Contamination", "Shared Equipment Budget",
                  "Accelerated Trials", "Questionable Procurement",
                  "Independent Funding", "Questionable Methodology"]

# R33: TWO PROTOCOLS DO NOT SURVIVE THE REVISION AS PRINTED.
#
# Cross-Contamination ("if that die is banished, reveal the top 3 Upgrades
# and Splice them into the Tyrant") would import three Splices from outside
# the starting deck. That breaks conservation - starting parts == wall +
# grafts - and adds three attacks the Rats do not have in a bounded battle.
# Re-expressed: the contamination costs the Rats their PICK on their next
# CONTAM_PICKS completed Experiments, which is the same penalty shape
# (parts the old Tyrant would not otherwise have had) at a payable price.
#
# Questionable Methodology ("Splice the stronger one into the Tyrant and
# reveal a replacement") is nearly a dead card here, because handing the
# old Tyrant the stronger part is what a FAILED Experiment already does.
# Re-expressed to keep its teeth: on a high-numbered Experiment the old
# Tyrant reclaims the stronger revealed part AT ONCE and a replacement is
# revealed, so the Rats choose from a fresh pair but the best card is
# already gone. Conservation holds, because the reclaimed part goes to the
# old Tyrant's discard like any other.
# TWO GRAFTS TO A BORROW ROW, 2026-11-26. The table narrows as the
# Prototyrant fills up, but it ran out of rows at three grafts and the
# machine finishes the lab holding six to eight - so from the fourth
# graft on it said Yellow only, for most of every game, and the rule
# had stopped responding to anything. Banding it over 0-1 / 2-3 / 4-5 /
# 6+ spends the same four rows across the whole range.
#
# OFF IS EVERY BAT FIGURE PUBLISHED BEFORE THAT DATE: the borrow
# restriction is the most valuable rule in this game (the POLICY alone
# measured 10 to 12 points on 2026-11-18), so loosening it moves the
# ladder BAT pegs - and NAP and AoS are pegged to BAT.
#   THIS NOTE USED TO SAY "set this False to reproduce 63.7 / 52.8 / 37.8 /
# 25.8", AND IT COULD NOT HAVE. Those four numbers were a composite of four
# configurations and three of them predate 2026-11-20, so no setting of any
# dial in this file reproduces them; see simulation/peg.py. What this dial
# does restore is the borrow table as it stood before 2026-11-26, which is
# worth +0.5 / +0.2 / +1.6 / -0.0.
BORROW_BANDS = True

# ----------------------------------------------------------------- R53
# THE LAB'S TEXTURE, 2026-12-14. Three dials, because three things moved
# and every BAT figure in this repository was measured through the other
# side of all three. Set all three to their second value and this module
# plays the lab as it stood on 2026-12-13.
#
# EXPERIMENT_SPREAD: the 20 printed Experiment values. "printed" reads the
# cards, which carry two 2s, eight 3s, eight 4s and two 5s since R54;
# "flat" is R53's ten 3s and ten 4s; "2to6" is four each of 2, 3, 4, 5 and
# 6, the deck before either change. The value is the Target's subtrahend
# and, at TIER "none",
# nothing else - the Protocols that read it do not fire there - so this
# is the lever that reshapes the phase without touching a graft's dice
# cap or a Splice's attack.
# THREE readings since R54, because the deck moved twice in one day and
# both earlier states have figures published against them. "printed" is
# whatever build_bat.py prints and bat.py carries; the other two are frozen
# here so nothing has to go hunting through git to reproduce a number.
EXPERIMENT_SPREAD = "printed"         # "printed" | "flat" | "2to6"
R53_FLAT_TARGETS = [3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
                    4, 4, 4, 4, 4, 4, 4, 4, 4, 4]
PRE_FLAT_TARGETS = [2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4,
                    5, 5, 5, 5, 6, 6, 6, 6]
# BORROW_STEPS: how many colours the restriction table takes away. "two"
# is the printed table, 0-3 grafts any colour and 4 or more no Purple;
# "four" is one colour lost per band. bat.BORROWABLE holds the printed
# one, so the dial carries the old rows here rather than there.
BORROW_STEPS = "two"                  # "two" | "four"
# ----------------------------------------------------------------- R55
# THE BOOK'S THIRD BORROW TIER, 2026-12-16. rules/bat.html printed a
# two-row table - 0-3 any colour, 4 or more no Purple - and Jon's
# revision made it three: 0-3 any colour, 4 or 5 no Purple, 6 OR MORE
# GREEN OR YELLOW ONLY. borrow_row() already bands 6+ into row 3, so the
# new row needs no new band, only new colours in the one the model
# already looks up there.
#   "two" IS EVERY BAT FIGURE IN THIS REPOSITORY. The third tier is a
# nerf and BAT is the peg NAP and AoS are measured against, so this ships
# at the table the ladder was placed through until a measured number says
# otherwise.
#   AND READ rules/bat.html's OWN COMMENT BEFORE TURNING IT ON. The
# four-band table was cut to two on 2026-12-14 (R53) for exactly this
# shape: "the late rows allowed Green or Yellow alone, and those are the
# colours a Rat does not have available, since recovery takes the strong
# ones back first. Borrowing was therefore unavailable through the whole
# back half of a lab, which is exactly where the Rats want it." The
# Prototyrant finishes the lab holding six to eight grafts, so row 3 is
# where most of every game's borrowing happens, and Green-or-Yellow-only
# is the row that was measured dead. This dial exists to price that
# again rather than to argue it.
#   ADOPTED 2026-12-16, after measuring: -1.8 / -1.8 / -0.6 / -0.9 on the
# great third at 9,000 games a rung, with borrowing down from 1.67 to 1.47 a
# game, which is how the dial was shown to reach the mechanism at all. The
# sign held on all four rungs, and bat.BORROWABLE now carries the printed
# three-tier table. "two" restores the two-tier reading every BAT figure
# before this date was measured through, by putting Blue back in row 3.
#   DO NOT QUOTE 1.3 POINTS AS ITS COST. That was the mean of the row above
# and the row was inside its own noise: the 20,000-game control run the same
# day puts THIS DIAL AND BAG_SOURCE TOGETHER at 1.05 points, less than
# either looked worth alone, and nothing has measured the halves at a sample
# that could tell them apart. See simulation/batpeg_r55.txt.

BORROW_TIERS = "three"                # "three" | "two"
PRE_THIRD_TIER_ROW = ["blue", "green", "yellow"]


PRE_TWO_STEP = {0: ["purple", "blue", "green", "yellow"],
                1: ["blue", "green", "yellow"],
                2: ["green", "yellow"],
                3: ["yellow"]}
# LAB_BORROW: WHEN to reach for one, which is a POLICY and not a rule -
# the book says what a Rat MAY borrow and never what it should.
# "decisive" was this module's only behaviour until today and it refuses
# any borrow that ONE allowed die cannot close on its own, which no
# player does: it borrowed on 2.9% of Experiments and 0.0% from
# Experiment 5 on. "short_best" takes the best allowed die whenever the
# attempt is short, which is what a table does.
#   IT IS AN UPPER BOUND ON A PLAYER, not the truth. It pays nothing for
# banishment, and a Yellow borrowed late misses four times in six, so the
# die is usually gone for the battle. "decisive" is the lower bound and a
# table sits between them. Read a borrow rate from here as a bracket.
#   JON'S OWN PLAY IS THE EVIDENCE THAT A PLAYER BORROWS AT ALL, reported
# 2026-11-18 and quoted in simulation/README.md: he holds a purple and a
# blue with "an occasional green or yellow for borrowing purposes". A Rat
# keeping weak dice FOR borrowing is not a Rat that borrows only when one
# die settles the Target, which is what "decisive" models.
LAB_BORROW = "short_best"             # "short_best" | "decisive"

# THE SPLICE ECONOMY, 2026-11-26. Before this every Experiment took BOTH
# revealed cards out of the Carcass deck and the Tyrant's pile reshuffled
# back in on demand (R4), so the deck never ran out and a card the Tyrant
# had reclaimed could be extracted again later. Three changes, all Jon's:
#
#   RETAIN_NO_RESHUFFLE  the Tyrant's pile is RETAINED - it never returns
#                        to the deck, so the deck can run dry
#   BOTTOM_ON_SUCCESS    on a SUCCESS the card the Rats did not graft goes
#                        to the BOTTOM of the Carcass deck instead, so a
#                        success costs the deck one card and a failure two
#   ZERO_DICE_NO_GRAFT   an unattended Experiment grafts NOTHING; the
#                        Tyrant retains the better card and the other goes
#                        to the bottom. It is a way to buy a recovery.
#
# AND RUNNING THE DECK DRY IS THE OLD TYRANT WAKING EARLY: the lab ends
# where it stands. lab_turn already returned False when it could not
# reveal two cards, so that path existed and R4's reshuffle was the only
# thing keeping it unreachable. self.early_wake records which wake it was,
# because the ladder is pegged to the NORMAL one.
#
# ALL THREE OFF IS EVERY BAT FIGURE PUBLISHED BEFORE THIS DATE.
RETAIN_NO_RESHUFFLE = True
BOTTOM_ON_SUCCESS = True
ZERO_DICE_NO_GRAFT = True
CONTAM_PICKS = 3
METHOD_FLOOR = 4           # printed Target at which it fires (R53)
# METHOD_READS: WHICH "5" THE CARD MEANT, and it is not settled. Questionable
# Methodology prints "From Experiment 5 on", while Accelerated Trials beside
# it says "printed Target 5+" - so the deck does have a phrase for the value,
# and this card does not use it. "From Experiment 5 on" reads naturally as
# the FIFTH Experiment of the lab, which is a turn and not a value, and this
# module has always read it as the value. Shipping "value" because that is
# what every published Tier I figure was measured through; "turn" is the
# reading the card's own words support. RAISED, NOT DECIDED - see R53.
METHOD_READS = "value"     # "value" | "turn"
PROTOCOL_EFFECTS = True    # off measures the tier as pool changes alone
TIER_RANK = {"none": 0, "I": 1, "II": 2, "III": 3}
ACCEL_FLOOR_REV = 4        # printed Target Accelerated Trials helps (R53)
# ACCEL_DICE: what the -1 Target costs. Two dice was priced against a
# trigger that fired on 8 of the 20 Experiments; with the deck flat the
# dear half is 10 of 20, so the same cost is paid more often - measured
# at +2.3 great third before R53 and -4.2 after, which turns a Protocol
# a player wants into one they do not. See R53.
ACCEL_DICE = 1             # two measured -4.2; see R53
FUNDING_CEIL = 3           # and the one Independent Funding taxes (R53)
# Independent Funding bills the printed TWO dice in bat.py, where it
# measures in band. Here Targets of 4 or less are most of the deck and the
# lab decides the battle, so two dice measured -24 points of great-lab win
# rate against -5 for the rest of the tier. One die, and only from a Rat
# with dice to spare - "the grant funds ambitious work only", so routine
# work by a nearly spent Rat is self-funded - puts it among them.
FUNDING_DICE = 1
FUNDING_SPARE = 3          # available dice the Rat must have to be taxed
# Shared Equipment Budget is an EXCHANGE, not a grant: a die goes into the
# Equipment pool at setup and a completed Experiment swaps dice back out of
# it. Modelled as +2 recovery it was worth +20 points, which is a Tier I
# card making its own game easier - the defect nrj.html records NAP's Tier I
# having had. The donated die now LEAVES the Rats' pool for the lab, and a
# completed Experiment buys back one.
# An exchange is not a grant: the die goes into the Equipment pool and a
# completed Experiment swaps dice with it, which nets to nothing in a model
# where dice of a colour are fungible. At +1 a completed Experiment it was
# still worth +10. At 0 the card is what it reads as: one die out of the
# Rats' pool for the lab.
SHARED_EQUIP_RECOVER_REV = 0
# Questionable Procurement shuffles in an extra Specimen, and its printed
# drawback - a Specimen counting against the holder's 3-Upgrade limit - has
# no meaning once the Prototyrant holds every graft. R2 also replaced the
# blanket Specimen surcharge with the Target formula, so the card was left
# as pure upside and measured +0.5. The surcharge comes back FOR THIS CARD
# ONLY, and only on an Experiment whose revealed parts are ALL Specimens -
# charging every Specimen was worth -17, which is a difficulty card rather
# than an interference one.
PROCURE_SURCHARGE = 1
PROCURE_ALL_SPECIMENS = True

ATTACK_NAMES = ["Overwhelming Mass", "Adaptive Strike", "Predatory Instinct",
                "Spliced Reflexes", "Terrifying Roar", "Crushing Blow",
                "Unstable Growth"]
ATTACK_COLORS = bat.ATTACK_COLORS

# R39. THE ATTACK DECK POINTED AT THE LEVER THAT KILLS, 2026-12-03.
#   The R38 block below had already reasoned its way here - "the hero's
# binding constraint is the DICE POOL and a Specimen moves the wall's
# TARGET" - and whylose.py is that claim measured rather than argued. It
# comes out stronger than the comment implies. In the great third on the
# normal wake, the clock takes 99.8% / 100% / 100% of the losses at
# Standard, Hard and Nobulous and Health takes 0.2% / 0.0% / 0.0%; a
# quarter of every battle round - 25.2 / 26.5 / 26.2 / 27.9 per hundred -
# cannot break its Splice at all, and in 100% of those the lever that was
# short is the POOL. Not the commit colour, which reads 0.0%. Not the dice
# cap, which reads 0.0% as well.
#   AND FOUR OF THE SEVEN ATTACK CARDS PUSHED HEALTH: Overwhelming Mass,
# Spliced Reflexes, Crushing Blow and Unstable Growth. Two of the seven did
# nothing whatever - they retargeted a Rat, in a battle the Prototyrant
# fights alone - and this is what they do instead. Terrifying Roar was
# already on the pool.
#   STRIPPING EVERY RIDER OFF ALL SEVEN moved the pegged column by
# -1.2 / -2.3 / -2.2 / -1.9, so the deck's whole text was worth about two
# points a rung - not nothing, but spent against a resource that ends 0.0%
# of the games at Hard and Nobulous. The repointed deck is worth
# -3.2 / -3.8 / -5.3 / -5.1 by the same measure: two cards roughly doubled
# what the whole deck does.
#   DO NOT TAKE THAT PAIR OF ROWS FROM A CHEAP SWEEP. A 1,200-game run that
# pooled the four faces BEFORE cutting the great third read the strip as
# +1.2 / -1.7 / -0.1 / -0.4 - the sign wrong at two rungs and the magnitude
# wrong at all four - and that figure stood in three files until it was
# re-measured at 20,000 with the thirds cut PER FACE, which is how bathero
# places a ladder. Both control rows then reproduced bathero.PLACED_MEAN
# exactly, which is what says the harness and not the arm was at fault.
#   ONE RIDER, ON TWO CARDS, AND DELIBERATELY NOT MORE. Heavier arms were
# measured and every one COMPRESSED the ladder: four of seven on dice read
# -6.9 / -9.3 / -6.0 / -2.7, because at Nobulous eight rounds against a
# six-Splice wall is already lost and more pressure has nothing left to
# take. Denying the recovery pass reads -17 to -21 and is not printable at
# any strength.
#   THE PAYMENT IS THE WAKE-UP GOING BACK TO 4, and the pair is better than
# either half. The riders cost and the recovery gives in the SAME currency,
# dice, but with different per-rung profiles, so what was a residual tilt
# the R38 block calls "not closable with the dials BAT has" largely closes:
# |off| 2.1 -> 1.5 and shape 5.1 -> 3.1, with Nobulous -1.9 -> -0.3. That
# is not a dial hunt of the kind batpay.py refused on 2026-12-02 - it is
# where the deck landed once it was pointed at the pool, and the level
# improvement is the by-product, not the aim.
ATTACK_DICE_RIDERS = True

# WHICH DIE A CARD TAKES, and the printed word for it. av[-1] is the last
# AVAILABLE die in all_dice() order, which sounds biased and is not: metered
# at the moment a card fires, over 2,000 games a rung, it takes a die of
# mean EV 0.733 against the available pool's own 0.720. So "drawn at
# random" is an honest description of this line and "the player chooses
# which die" - which Terrifying Roar printed until 2026-12-03 - is not:
# letting the player actually choose is worth about +0.6 to them on the
# pegged column, measured. THE CARDS MOVED TO THE MODEL AND NOT THE OTHER
# WAY, so every figure published before that day still stands, and "at
# random, without looking" is already this game's own phrase for what the
# old Tyrant does with its attack dice.
#   DO NOT SAMPLE THIS AT THE END OF A GAME. Read after play() returns,
# av[-1] is purple 95% of the time and looks like a card that always takes
# your best die. That is an artefact of what is left in the pool when a
# game ends, not of the line. whylose.py meters it where it fires.
ATTACK_EXH_CHOICE = "last"


def exh_pick(av, n):
    """The dice a card exhausts, in the order it takes them.

    "last" is what ships and what every published figure was measured
    through. "weakest" is the player-chooses reading, kept so the gap can
    be re-measured rather than re-argued.
    """
    if not av or n <= 0:
        return []
    if ATTACK_EXH_CHOICE == "weakest":
        return sorted(av, key=lambda d: EV[d.color])[:n]
    return av[-n:]


# ------------------------------------------------------------ card helpers
def part_value(card):
    if card[0] == "s":
        return SPECIMEN_VALUE
    if card[0] == "m":
        return MOD_VALUE_FLAT or MOD_VALUES[card[1]]
    return UPGRADE_VALUES[card[1]]


def part_name(card):
    if card[0] == "s":
        return SPECIMEN_NAMES[card[1]]
    if card[0] == "m":
        return MOD_NAMES[card[1]]
    return UPGRADE_NAMES[card[1]]


def part_cat(card):
    if card[0] == "s":
        return SPECIMEN_CATS[card[1]]
    if card[0] == "m":
        return MOD_CATS[card[1]]
    return UPGRADE_CATS[card[1]]


def is_specimen(card):
    return card[0] == "s"


def role_value(card, role):
    """A part's Value in the hands it is actually in. Identical to
    part_value unless one of the two role dials is set; see R41.
    """
    if card[0] == "m":
        if role == "wall" and MOD_WALL_VALUE:
            return MOD_WALL_VALUE
        if role == "graft" and MOD_GRAFT_VALUE:
            return MOD_GRAFT_VALUE
    return part_value(card)


def target_value(card):
    """The Value R2's combined Target reads. Identical to part_value
    unless MOD_TARGET_VALUE is set; see R41.
    """
    if card[0] == "m" and MOD_TARGET_VALUE:
        return MOD_TARGET_VALUE
    return part_value(card)


def graft_score(card):
    """Policy value of a part as a GRAFT: its dice cap plus a nod to text."""
    return part_value(card) + graft_effect_bonus(part_name(card))


class Die(object):
    __slots__ = ("color", "zone")

    def __init__(self, color):
        self.color = color
        self.zone = "available"


class Rat(object):
    def __init__(self, i):
        self.i = i
        self.name = RAT_NAMES[i]
        self.hp = RAT_HP[i]
        self.str_ = 2
        self.rec = RAT_REC[i]
        self.ability = RAT_ABILITY[i]
        self.dice = [Die(c) for c in COLORS]
        self.down = False


class Part(object):
    """A part once it is installed or reclaimed: Value plus identity.

    `role` is "graft" when the Prototyrant holds it and "wall" when the
    old Tyrant does, and it is read for one purpose only: R41's two
    dials, which are off, so every shipped Part is worth part_value.
    """
    __slots__ = ("value", "name", "cat", "card", "dmg", "role")

    def __init__(self, card, role="graft"):
        self.dmg = 0          # R23: damage standing on an exposed Splice
        self.role = role
        self.value = role_value(card, role)
        self.name = part_name(card)
        self.cat = part_cat(card)
        self.card = card


class Game(object):
    def __init__(self, difficulty="Standard", rng=None, log=None):
        self.diff = difficulty
        self.rng = rng or random.Random()
        self.log = log if log is not None else None
        self.stalled = False

        self.rats = [Rat(i) for i in range(4)]
        self.red = Die("red")
        self.red_holder = self.rng.choice(self.rats)
        self.red_aside = False

        # ---- R1: the old Tyrant's starting parts
        # ---- R32: which overlay modules are in play
        self.tier = TIER_RANK.get(TIER, 0)
        self.protocol = None
        if self.tier >= 1:
            self.protocol = (PROTOCOL_PICK if PROTOCOL_PICK is not None
                             else self.rng.choice(PROTOCOL_NAMES))
        extra_spec = (1 if self.protocol == "Questionable Procurement"
                      else 0)                      # the printed +1 Specimen
        want = min(8, specimens_in_pool(difficulty) + extra_spec)
        specs = self.rng.sample(range(8), want)
        ords = list(range(16))
        mods = []
        if self.tier >= 2:
            # Tier II displaces ordinary Upgrades one for one.
            drop = self.rng.sample(ords, min(MODS_DISPLACE, len(ords)))
            ords = [i for i in ords if i not in drop]
            mods = [("m", i) for i in range(len(MOD_NAMES))]
        pool = ([("u", i) for i in ords] + [("s", i) for i in specs]
                + mods)
        n = PARTS_AT_SETUP[difficulty]
        self.tyrant_deck = self.rng.sample(pool, min(n, len(pool)))
        self.rng.shuffle(self.tyrant_deck)
        self.setup_mix = (sum(1 for c in self.tyrant_deck if c[0] == "u"),
                          sum(1 for c in self.tyrant_deck if c[0] == "s"))
        self.tyrant_discard = []
        # R4: a reclaimed part goes to the old Tyrant's DISCARD and
        # recirculates. Holding them aside starved the 10-card Easy deck
        # and ended the lab early - it showed up as a Wake-Up at 5.00
        # Experiments instead of the 6-8 window, and as 0.15 of a part
        # missing from the conservation check.
        self.reclaimed = 0         # count only, for reporting
        self.unattended = 0       # zero-dice Experiments, which graft nothing
        self.grafts = []           # the Prototyrant's installed parts

        # ---- the Experiment clock
        deal = self.rng.sample(range(20), EXPERIMENTS_DEALT)
        packet = deal[EXPERIMENTS_DEALT - (WAKEUP_PACKET - 1):] + [None]
        self.rng.shuffle(packet)
        self.exp_deck = deal[:EXPERIMENTS_DEALT - (WAKEUP_PACKET - 1)] + packet
        self.exp_reserve = [i for i in range(20) if i not in deal]   # R3
        self.rng.shuffle(self.exp_reserve)
        self.wakeup_at = None
        # True when the lab ended because the Carcass deck could not
        # show two Splices. The ladder is pegged to the normal wake.
        self.early_wake = False
        self.experiments = 0
        # The lab side, for batii.py: the Target as the rules state it
        # (after a Protocol, before the active Rat's ability) and how
        # many attempts failed. Reporting only - nothing reads them.
        self.target_sum = 0
        self.exp_fails = 0

        # R35b claim conditions, written by attempt(): whether a borrowed
        # die was used, and whether Red's roll was NEEDED for the total.
        self.last_borrowed = False
        self.last_red_needed = False
        # R35b: did THIS Experiment reveal a Specimen? Written in lab_turn,
        # because note_claim runs before assign() and so cannot ask which
        # part was grafted - only which were on the table.
        self.last_parts_specimen = False
        # R35d: the two alternative readings of Controlled Failure.
        # last_all_in is "the active Rat committed everything it had";
        # fail_streak counts consecutive failed Experiments.
        self.last_all_in = False
        self.fail_streak = 0
        # R35b: has a completed Experiment ever grafted a Specimen? Set in
        # assign(), which runs AFTER note_claim, so under SI_CONDITION
        # "integrate" the claim lands one Experiment after the integration.
        # At the table you would claim at once; one Experiment of lag is
        # the price of not reordering the turn, and assign() is where
        # Acceptable Losses' reward has to fire on the failure that
        # triggered it.
        self.si_earned = False
        self.last_active = None
        # ZERO_DICE_NO_GRAFT's guard in assign() reads this, and until
        # 2026-12-08 only attempt() and start_battle() ever set it - so
        # `batrev.py tiers` DIED on its Tier III arms with
        # AttributeError, which is why the Research Note table in this
        # module's docstring had no runnable reproducer.
        #   THE PATH: attempt() returns at once when the Target is 0,
        # before it records what was committed, and Methodological
        # Optimization (R8) is the only thing that makes a Target 0.
        # If that Experiment is the FIRST of a game and a Note is
        # claimed on it, assign() flips ok to False to charge the debt
        # (R31, NOTE_PRICE "choice") and then reads a field nothing had
        # written. About 0.2% of Tier III games, so a cell of 1500 is a
        # coin flip and the seed decided whether the table printed.
        #   AND 0 CANNOT CHANGE A DECISION, which is why this is a fix
        # and not a dial: the guard it feeds also requires eff !=
        # "methodology", and a 0 Target only ever comes FROM
        # methodology - TARGET_FLOOR is 1 and every other adjustment
        # floors at it - so every game that used to crash here now
        # takes the branch it would have taken anyway.
        self.last_committed = 0
        self.banished = 0
        self.tool_kept = 0         # Rummage B: borrowed dice returned ready
        self.face_used = set()     # R37: which face effects are spent
        self.face_armed = None     # R37: armed for THIS round, not yet spent
        self.fine_tuned = 0        # Fidget B: basic hits rerolled
        self.fine_gain = 0         # ...and successes those rerolls won
        self.jury_fired = 0        # Fidget A: Jury-Rig rerolls granted
        self.jury_gain = 0         # ...and successes they won
        self.jury_dry = 0          # ...granted with NO miss to reroll
        self.shared_hp = SHARED_HP_START
        self.in_battle = False
        self.red_commits = 0
        self.red_rounds = 0        # battle rounds where Red was usable
        self.naked_round = None    # first round with no graft left to use
        self.directed_rescue = 0   # R22 used where the graft could not win
        self.directed_luxury = 0   # R22 used though the graft route was live
        self.direct_fee = 0        # dice tied up paying for R22
        self.grafts_spent = 0      # R24: grafts cashed in for damage
        self.clock_forced = 0      # attacks the round limit insisted on
        self.notes_owed = NOTES_CLAIMED   # R31: Notes still to be paid for
        self.round_limit = ROUND_LIMITS.get(difficulty, 0)
        if ROUND_LIMIT:
            self.round_limit = ROUND_LIMIT
        # R31/R33: debts the Rats pay out of future Experiments. A PICK debt
        # costs them the choice; notes_owed is the literal reading, which
        # costs the part itself.
        self.pick_debt = 0
        # ...of which this many came from a Note rather than from R33.
        self.note_debt = 0
        self.note_debts_paid = 0      # DEBT_RECLAIMS "after_first"
        if NOTE_PRICE == "choice":
            # R35: nothing is owed until a Note's condition fires and the
            # Rats take it. notes_to_claim below is the appetite.
            self.notes_owed = 0
        self.picks_lost = 0
        self.contaminated = False
        # R35. Under the revision a Note is CLAIMED when its condition
        # fires, not banked at setup, so notes_to_claim is the policy's
        # appetite and `claimed` is what actually happened.
        self.notes_to_claim = NOTES_CLAIMED if self.tier >= 3 else 0
        self.claimed = []
        self.rewards = []
        self.fail_window = []      # the four-Experiment rotation
        self.last_used_red = False
        self.rewards_spent = []
        self.equip_bonus = 0
        self.last_stand = False    # R34: Redundant Organs, once a game
        self.exposed = None        # the graft on show this battle round
        if PROTOCOL_EFFECTS and self.protocol == "Shared Equipment Budget":
            # One personal die into the common pool at setup; a completed
            # Experiment exchanges dice back out of it.
            donor = self.rng.choice(self.rats)
            spare = self.available(donor)
            if spare:
                spare[-1].zone = "equipment"      # out of both pools
            self.equip_bonus = SHARED_EQUIP_RECOVER_REV
        self.notes_paid = 0
        self.avail_sum = 0         # pooled dice available, summed
        self.no_dice_rounds = 0    # rounds that opened with nothing
        self.notes = []            # verbose playthrough lines

    # ------------------------------------------------------------- logging
    def say(self, fmt, *a):
        if self.log is not None:
            self.log.append(fmt % a if a else fmt)

    # ------------------------------------------------------- dice plumbing
    def available(self, rat):
        return [d for d in rat.dice if d.zone == "available"]

    def exhausted(self, rat):
        return [d for d in rat.dice if d.zone == "exhausted"]

    def all_dice(self):
        """The shared battle pool. RED IS NOT IN IT: it belongs to
        whichever Rat holds it and is committed by the active Rat under the
        Experiment phase's own rule, never drawn from the pool."""
        return [d for r in self.rats if not r.down for d in r.dice]

    def shared_available(self):
        return [d for d in self.all_dice() if d.zone == "available"]

    def shared_exhausted(self):
        ex = [d for d in self.all_dice() if d.zone == "exhausted"]
        # A Red that EXHAUSTS in the battle must be recoverable like
        # any other die, and it is not in all_dice() because it belongs
        # to its holder and not to the pool. It still never appears in
        # shared_available(): the holder commits it, nobody draws it.
        if (self.in_battle and not RED_SET_ASIDE_IN_BATTLE
                and self.red.zone == "exhausted"):
            ex.append(self.red)
        return ex

    def draw_part(self):
        """R4, as revised: the Carcass deck can run out.

        Under RETAIN_NO_RESHUFFLE the Tyrant's pile is RETAINED and never
        comes back, so returning None here is the old Tyrant waking early
        rather than an error - lab_turn ends the lab on it.
        """
        if not self.tyrant_deck:
            if RETAIN_NO_RESHUFFLE or not self.tyrant_discard:
                return None
            self.tyrant_deck = self.tyrant_discard
            self.tyrant_discard = []
            self.rng.shuffle(self.tyrant_deck)
        return self.tyrant_deck.pop()

    def wake_early(self, parts):
        """The Carcass deck could not show two Splices.

        Jon's ruling: that IS the old Tyrant waking up, early, and the lab
        ends where it stands. Any card already drawn goes back so that
        conservation holds - it is still on the carcass, and the wall is
        built from the deck and the Retained pile together.
        """
        for p in parts:
            self.tyrant_deck.insert(0, p)
        self.early_wake = True
        self.wakeup_at = self.experiments
        self.say("  the carcass is down to %d Splice(s) - the old Tyrant "
                 "wakes EARLY after %d Experiments.",
                 len(self.tyrant_deck), self.experiments)
        return False

    def next_experiment(self):
        """R3: replacements come from the undealt twelve."""
        if self.exp_reserve:
            return self.exp_reserve.pop()
        return None

    # =====================================================================
    # LAB PHASE
    # =====================================================================
    def lab_turn(self):
        """One Experiment. False once the Wake-Up card is turned."""
        if not self.exp_deck:
            return False
        exp = self.exp_deck.pop(0)
        if exp is None:                       # the Wake-Up card
            self.wakeup_at = self.experiments
            self.say("  Wake-Up turned after %d Experiments.", self.experiments)
            return False

        eff = EXPERIMENT_EFFECT.get(exp)
        name = EXPERIMENT_NAMES[exp]
        number = exp_value(exp)

        # R35b CONTROLLED FAILURE: discard a revealed Experiment and take
        # the replacement from the undealt reserve, so the Experiment deck -
        # which IS this game's clock - is not shortened. Blind, as printed:
        # the replacement is whatever the reserve shows, and can be worse.
        if (self.tier >= 3 and "Controlled Failure" in self.rewards
                and number >= CF_DISCARD_AT):
            alt = self.next_experiment()
            if alt is not None and self.spend_reward("Controlled Failure"):
                self.say("  Controlled Failure: %s (number %d) discarded "
                         "for %s (number %d) (R35b).",
                         EXPERIMENT_NAMES[exp], number,
                         EXPERIMENT_NAMES[alt], exp_value(alt))
                exp = alt
                eff = EXPERIMENT_EFFECT.get(exp)
                name = EXPERIMENT_NAMES[exp]
                number = exp_value(exp)
            elif alt is not None:
                self.exp_reserve.append(alt)      # not spent, not drawn

        # ---- reveal parts
        count = 3 if eff == "extra_upgrade" else 2        # R6
        parts = [p for p in (self.draw_part() for _ in range(count))
                 if p is not None]
        if len(parts) < 2:
            return self.wake_early(parts)
        if eff == "rereveal":                             # Contaminated Tissue
            self.tyrant_discard += parts
            parts = [p for p in (self.draw_part() for _ in range(count))
                     if p is not None]
            if len(parts) < 2:
                return self.wake_early(parts)

        # R33: Questionable Methodology, re-expressed. The old Tyrant
        # reclaims the stronger revealed part at once and a replacement is
        # revealed, so the Rats pick from a fresh pair with the best card
        # already gone. Conservation holds: it goes to the discard.
        _method_at = (self.experiments + 1 if METHOD_READS == "turn"
                      else number)
        if (PROTOCOL_EFFECTS and self.protocol == "Questionable Methodology"
                and _method_at >= METHOD_FLOOR and len(parts) >= 2):
            taken = max(parts, key=part_value)
            parts = [q for q in parts if q is not taken]
            self.reclaimed += 1
            self.tyrant_discard.append(taken)
            fresh = self.draw_part()
            if fresh is not None:
                parts.append(fresh)
            self.say("  Questionable Methodology: the old Tyrant takes %s [%d] at once (R33).", part_name(taken), part_value(taken))
            if len(parts) < 2:
                return self.wake_early(parts)

        rat = self.choose_rat()
        if rat is None:
            return False

        # Rapid Response Trial with no Green: R7
        dropped = None
        if eff == "need_green" and not any(
                d.color == "green" for d in self.available(rat)):
            dropped = max(parts, key=part_value)
            parts = [p for p in parts if p is not dropped]
            self.tyrant_discard.append(dropped)

        # ---- R2 / R6: the Target
        def _combined(cheap=None):
            tv = (lambda p:
                  SI_SPECIMEN_VALUE if p is cheap else target_value(p))
            if len(parts) >= 2:
                return sum(tv(p) for p in
                           sorted(parts, key=tv, reverse=True)[:2])
            return tv(parts[0])

        combined = _combined()
        # R35b SUCCESSFUL INTEGRATION: treat one revealed Specimen as Value
        # 2 for the Target. Re-sorted rather than subtracted, because a
        # Specimen cheapened to 2 can drop out of the top two entirely and
        # then the saving is smaller than its Value suggests.
        if self.tier >= 3 and "Successful Integration" in self.rewards:
            specs = [p for p in parts if is_specimen(p)]
            if specs:
                cheap = max(specs, key=target_value)
                save = combined - _combined(cheap)
                if (save >= SI_SPEND_AT
                        and combined - number - save >= TARGET_FLOOR
                        and self.spend_reward("Successful Integration")):
                    combined -= save
                    self.say("    Successful Integration: %s counts as %d, "
                             "Target -%d (R35b).",
                             part_name(cheap), SI_SPECIMEN_VALUE, save)
        target = max(TARGET_FLOOR, combined - number)
        spec_test = all if PROCURE_ALL_SPECIMENS else any
        if (PROTOCOL_EFFECTS and self.protocol == "Questionable Procurement"
                and spec_test(is_specimen(q) for q in parts)):
            target += PROCURE_SURCHARGE               # R33
        if eff == "methodology":                          # R8
            target = 0

        self.experiments += 1
        self.say("Experiment %d: %s (number %d)", self.experiments, name, number)
        self.say("  parts revealed: %s", ", ".join(
            "%s [%d]" % (part_name(p), part_value(p)) for p in parts))
        if dropped is not None:
            self.say("  no Green available - %s discarded before the Target (R7)",
                     part_name(dropped))
        self.say("  Target = %d combined - %d = %d%s", combined, number, target,
                 "  (Methodological Optimization reduces it to 0)"
                 if eff == "methodology" else "")
        self.say("  active Rat: %s  (available %s)", rat.name,
                 "/".join(d.color[0].upper() for d in self.available(rat))
                 or "none")

        if self.tier >= 3:
            self.resilience(rat)      # R35, before the dice are needed
        if PROTOCOL_EFFECTS:
            if (self.protocol == "Accelerated Trials"
                    and number >= ACCEL_FLOOR_REV):
            # printed: Target 5+ gets -1, paid for in two of the active
            # Rat's dice before the attempt
                target = max(TARGET_FLOOR, target - 1)
                paid = self.tax_dice(rat, ACCEL_DICE, "purple")
                self.say("  Accelerated Trials: Target -1, %d dice exhausted.", paid)
            elif (self.protocol == "Independent Funding"
                  and number <= FUNDING_CEIL
                  and len(self.available(rat)) >= FUNDING_SPARE):
                paid = self.tax_dice(rat, FUNDING_DICE, "blue")
                self.say("  Independent Funding: %d dice exhausted.", paid)
        self.target_sum += target
        self.last_parts_specimen = any(is_specimen(p) for p in parts)
        ok = self.attempt(rat, target, eff, parts)
        self.fail_streak = 0 if ok else self.fail_streak + 1
        if not ok:
            self.exp_fails += 1
        self.say("  -> %s", "SUCCESS" if ok else "FAILURE")
        if self.tier >= 3:
            self.note_claim(ok)                       # R35
        self.assign(parts, ok, eff)
        self.recover(rat, parts)
        self.last_active = rat
        # rules/bat.html: the Red die goes on a NON-ACTIVE Rat. Leaving it
        # pinned made the holder win the active-Rat sort every turn, so one
        # Rat worked all seven Experiments into exhaustion while the other
        # three stayed fresh - visible in the playthrough log as 'active
        # Rat: Rummage' seven times running.
        others = [r for r in self.rats if r is not rat and not r.down]
        if others:
            self.red_holder = max(others, key=lambda r: (
                len(self.available(r)),
                sum(EV[d.color] for d in self.available(r))))
        return True

    def choose_rat(self):
        up = [r for r in self.rats if not r.down]
        if not up:
            return None
        # R38: the hero fights the whole battle. `rounds` only exists once
        # start_battle has run and is already incremented by the time
        # battle_round asks, so this is false for every LAB turn and true
        # for every BATTLE round - the hero does not change who works the
        # Experiments. rats[0] and not up[0] because that is what was
        # measured, and the two are the same list while SHARED_HP is on:
        # the knockout at the end of resolve() returns before it fires.
        if PROTO_HERO and getattr(self, "rounds", 0) > 0:
            return self.rats[0]
        return max(up, key=lambda r: (
            r is self.red_holder and not self.red_aside,
            len(self.available(r)),
            sum(EV[d.color] for d in self.available(r))))

    def note_claim(self, ok):
        """R35: claim a Research Note whose condition has just fired.

        The printed conditions are nearly free - the printed model finds
        five of six firing in 73-98% of games - and that is deliberate:
        the decision this tier wants is the TRADE, not a scavenger hunt.
        What makes it a decision here is the timing, because the bill falls
        due on the next completed Experiment and Wake-Up may come first.
        """
        if not self.notes_to_claim or self.pick_debt >= MAX_UNPAID_DEBT:
            return
        self.fail_window.append(not ok)
        self.fail_window = self.fail_window[-4:]
        # R35b: all six printed conditions, in the order the Rats want them.
        # Unexpected Resilience first because scoping it still leaves it the
        # strongest of the six, then the two that refund what a claim costs,
        # then the rest. ONE Note an Experiment, as before.
        ready = []
        if ok and not self.last_used_red:
            ready.append("Unexpected Resilience")
        if sum(1 for f in self.fail_window if f) >= 3:
            ready.append("Acceptable Losses")
        if self.si_condition(ok):
            ready.append("Successful Integration")
        if ok and self.last_borrowed:
            ready.append("Cross-Species Compatibility")
        if ok and self.last_red_needed and self.last_borrowed:
            ready.append("Red Means Go")
        if self.cf_condition(ok):
            ready.append("Controlled Failure")
        for name in ready:
            if name not in NOTE_CARDS_ON or name in self.claimed:
                continue
            self.claimed.append(name)
            self.notes_to_claim -= 1
            if NOTE_CLAIM_COST == "die":
                self.banish_for_note()
            else:
                self.pick_debt += 1
                self.note_debt += 1
            if name in NOTE_REWARDS_ON:
                self.rewards.append(name)
            self.say("    Research Note claimed: %s. The next completed Experiment pays for it (R31/R35).", name)
            return

    def cf_condition(self, ok):
        """Controlled Failure's claim condition - see CF_CONDITION."""
        if CF_CONDITION == "all_in":
            return not ok and self.last_all_in
        if CF_CONDITION == "two_fails":
            return self.fail_streak >= 2
        return self.last_committed == 0

    def deliberate_pass(self, rat, avail, target, eff):
        """R35d: commit nothing ON PURPOSE - see CF_PASS.

        A Rat with no dice is a FORCED pass and is not this: it returns
        False there, so the two stay countable apart.
        """
        if CF_PASS == "never" or not avail:
            return False
        if CF_PASS in ("note", "unlikely_note"):
            # Only while the card is actually chaseable, which is what
            # makes this measure the CARD and not the policy.
            if (self.tier < 3 or not self.notes_to_claim
                    or "Controlled Failure" in self.claimed
                    or "Controlled Failure" not in NOTE_CARDS_ON
                    or self.pick_debt >= MAX_UNPAID_DEBT):
                return False
        # An UPPER bound on what the attempt could roll: every die its
        # best face, plus Red and a borrow where they are available. A cap
        # (max_two) only lowers it, so passing on this test never passes
        # on an Experiment that could have been made.
        solo = rat.ability == "self_sufficient"
        red_ok = (eff != "no_red" and self.red_holder is rat
                  and not self.red_aside and not solo)
        borrow_ok = eff != "no_borrow" and not solo
        if CF_PASS in ("unlikely", "unlikely_note"):
            # What the attempt is EXPECTED to roll. Phase 0 takes every
            # available die when there is no cap, so this is the whole
            # hand; Red and a borrow are counted at their own EV because
            # the loop only reaches for them while short.
            mean = sum(EV[d.color] for d in avail)
            if red_ok:
                mean += EV["red"]
            if borrow_ok:
                mean += EV["purple"]
            return mean + CF_PASS_MARGIN <= target
        # An UPPER bound on what the attempt could roll: every die its
        # best face, plus Red and a borrow where they are available. A cap
        # (max_two) only lowers it, so passing on this test never passes
        # on an Experiment that could have been made.
        top = 2 * len(avail) + (2 if red_ok else 0) + (2 if borrow_ok else 0)
        return top < target

    def si_condition(self, ok):
        """Successful Integration's claim condition - see SI_CONDITION."""
        specs = sum(1 for g in self.grafts if is_specimen(g.card))
        if SI_CONDITION == "two_grafts":
            return specs >= 2
        if SI_CONDITION == "fail":
            return not ok and self.last_parts_specimen
        if SI_CONDITION == "success":
            return ok and self.last_parts_specimen
        if SI_CONDITION == "integrate":
            return self.si_earned
        return specs >= 1

    def banish_for_note(self):
        """A claim paid in dice: the Rats give up their weakest.

        Self-tracking at the table, and it reaches the battle, because the
        Rats carry their surviving dice into it.
        """
        live = [d for r in self.rats for d in r.dice
                if d.zone in ("available", "exhausted")]
        if not live:
            return
        worst = min(live, key=lambda d: (EV[d.color],
                                        d.zone == "available"))
        worst.zone = "banished"
        self.banished += 1
        self.say("    the claim is paid in dice: a %s die is banished.",
                 worst.color)

    def spend_reward(self, name):
        """Cash a claimed Note in, once. Hoarding is the other option."""
        if not NOTE_SPEND or name not in self.rewards:
            return False
        self.rewards.remove(name)
        self.rewards_spent.append(name)
        return True

    def resilience(self, rat):
        """Unexpected Resilience: recover everything, once a game. In the
        battle the pool is shared, so the condition reads the POOL; in the
        lab it reads the active Rat, which is whose dice they are.
        """
        if "Unexpected Resilience" not in self.rewards:
            return False
        if self.in_battle:
            if self.shared_available():
                return False
            dice = self.shared_exhausted()
        else:
            if self.available(rat):
                return False
            dice = self.exhausted(rat)
        if not dice:
            return False
        if not self.spend_reward("Unexpected Resilience"):
            return False
        if not RESILIENCE_ALL:
            n = rat.rec + PASS_RECOVERY_BONUS
            dice = pick_order(dice, self.rng)[:n]
        for d in dice:
            d.zone = "available"
        self.regained += len(dice)
        self.say("    Unexpected Resilience: %d dice recovered (R35).",
                 len(dice))
        return True

    def holds_mod(self, name):
        """Is this Modification among the Prototyrant's installed parts?"""
        return any(g.name == name for g in self.grafts)

    def tax_dice(self, rat, n, first):
        """A Protocol's pre-attempt cost: exhaust n dice, `first` colour
        first, else the weakest. Billed BEFORE the attempt, because a cost
        charged afterwards bills dice the Rat has already spent.
        """
        av = self.available(rat)
        pick = [d for d in av if d.color == first][:n]
        if len(pick) < n:
            rest = sorted((d for d in av if d not in pick),
                          key=lambda d: EV[d.color])
            pick += rest[:n - len(pick)]
        for d in pick:
            d.zone = "exhausted"
        return len(pick)

    def borrow_row(self):
        """R10: the restriction reads the Prototyrant's graft count.

        BANDED 2026-11-26. One row per graft saturated at three, and the
        Prototyrant finishes the lab holding six, seven or eight - so the
        table was on its bottom row for most of every game and had
        stopped being a dial at all. Two grafts to a row spreads the same
        four colour rows over the range the count really covers:
        0-1 any colour, 2-3 no Purple, 4-5 no Purple or Blue, 6+ Yellow.
        BORROW_BANDS restores the one-per-graft reading that every BAT
        figure published before this date was measured through.
        """
        n = len(self.grafts)
        return min(3, n // 2 if BORROW_BANDS else n)

    def borrow_for(self, rat, need):
        if (PROTOCOL_EFFECTS and mod_text(MOD_NO_BORROW)
                and self.holds_mod(MOD_NO_BORROW)):
            return None                               # R34: Extra Limbs
        row = self.borrow_row()
        allowed = (bat.BORROWABLE if BORROW_STEPS == "two"
                   else PRE_TWO_STEP)[row]
        if BORROW_TIERS == "two" and row == 3:
            allowed = PRE_THIRD_TIER_ROW      # R55: Blue back in the 6+ row


        pool = [(o, d) for o in self.rats if o is not rat and not o.down
                for d in self.available(o) if d.color in allowed]
        if not pool:
            return None
        lender, die = max(pool, key=lambda od: EV[od[1].color])
        # R53. "decisive" refuses a borrow that cannot close the gap by
        # itself; "short_best" takes it anyway, because a die that covers
        # part of a shortfall still pays when the rest of the hand is
        # already on the table.
        if LAB_BORROW == "decisive" and EV[die.color] < need:
            return None
        return lender, die

    def attempt(self, rat, target, eff, parts):
        """Commit, roll, accumulate across Strategy phases."""
        if target <= 0:
            return True
        avail = pick_order(self.available(rat), self.rng)
        if self.deliberate_pass(rat, avail, target, eff):
            self.last_used_red = False
            self.last_borrowed = False
            self.last_red_needed = False
            self.last_committed = 0
            self.last_all_in = False
            self.say("    the Rats PASS: Target %d is out of reach and the"
                     " dice are kept (R35d).", target)
            return False

        cap = 2 if eff == "max_two" else 99
        if eff == "exclude_die" and avail:
            avail = avail[1:] if len(avail) > 1 else []

        phases = STR_PHASES
        if eff == "str_one" or eff == "no_phase_two":
            phases = 1
        if rat.ability == "experimental" and any(is_specimen(p) for p in parts):
            phases += 1                                   # Echo of +1 STR

        # Self-Sufficient: no borrow, no Red, Target -1
        solo = rat.ability == "self_sufficient"
        if solo:
            target = max(1, target - 1)

        used_red = False
        red_roll = 0
        borrowed = None
        successes = 0
        committed = []
        basics = []                # dice that rolled exactly 1, for R36
        missed = False             # any die missed at all, for R43

        for phase in range(phases):
            if successes >= target:
                break
            take = avail[:cap] if phase == 0 else avail[:1]
            avail = avail[len(take):]
            # colour requirements
            if phase == 0 and eff == "need_yellow" and not any(
                    d.color == "yellow" for d in take):
                target += 1
            if phase == 0 and eff == "three_colors":
                want = set()
                for d in take:
                    want.add(d.color)
                if len(want) < 3:
                    extra = [d for d in avail if d.color not in want]
                    take += extra[:3 - len(want)]
                    avail = [d for d in avail if d not in take]
            for d in take:
                d.zone = "exhausted"
                committed.append(d)
                v = roll(d.color, self.rng)
                if eff == "reroll_pb" and phase == 0 \
                        and d.color in ("purple", "blue") and v:
                    v = roll(d.color, self.rng)
                if v == 1:
                    basics.append(d)
                if v == 0:
                    missed = True
                successes += v
            if phase == 0 and not solo and eff != "no_red" \
                    and self.red_holder is rat and not self.red_aside \
                    and successes < target:
                used_red = True
                self.red_aside = True
                red_roll = roll("red", self.rng)
                if red_roll == 0:
                    missed = True
                successes += red_roll
            if phase == 0 and not solo and eff != "no_borrow" \
                    and successes < target:
                got = self.borrow_for(rat, target - successes)
                if got is not None:
                    borrowed = got
                    got[1].zone = "exhausted"
                    bv = roll(got[1].color, self.rng)
                    if bv == 0:
                        missed = True
                    successes += bv

        if rat.ability == "jury_rig" and successes < target:
            jg = roll(committed[0].color, self.rng) if committed else 0
            self.jury_fired += 1
            self.jury_gain += jg
            if not missed:
                self.jury_dry += 1
                if JURY_NEEDS_MISS:
                    jg = 0                        # the card had nothing to
                                                  # reroll; see R43
            successes += jg

        # R36/R44. FINE TUNING, Fidget's Side B: one of Fidget's own BASIC
        # hits counts as a Crit, which is a certain +1 - the hit is already
        # on the table and a Crit is 2 where a hit is 1. Fidget's OWN dice
        # only: Red is communal and a borrowed die belongs to its lender,
        # so neither is "Fidget's basic hit".
        #   THE DIAL IS THE CARD THIS REPLACED, measured at a seventh of
        # Side A: FINE_TUNING = "reroll" rerolls the hit under its own
        # floor, so the gain is max(0, reroll - 1) and pays only when the
        # reroll crits - one face in six on every colour including Red.
        # R44 has both sides' figures and why the pair now costs the same
        # and buys different things; R43 has the two undefined words that
        # had to be fixed in the book before either reading could be
        # played at all.
        if rat.ability == "fine_tuning" and successes < target and basics:
            if FINE_TUNING == "crit":
                gain = 1                          # a hit becomes a Crit
            else:
                gain = max(0, roll(basics[0].color, self.rng) - 1)
            self.fine_tuned += 1
            self.fine_gain += gain
            successes += gain

        if borrowed is not None:
            self.resolve_borrow(*borrowed, rat=rat)
        self.say("    committed %d dice%s%s -> %d successes vs %d",
                 len(committed), " + Red" if used_red else "",
                 " + borrow" if borrowed else "", successes, target)
        self.last_used_red = used_red        # R35 claim condition
        # R35b. Cross-Species Compatibility asks for a borrowed die and Red
        # Means Go asks that "Red provides the success that completes an
        # Experiment and another Rat's die also contributed".
        #   TAKEN AS A TABLE READING, NOT THIS LOOP'S ORDER. The loop rolls
        # Red only while short and borrows only while still short, so Red
        # completing the Target means no borrow was ever asked for and the
        # printed conjunction would be UNREACHABLE - the card would fire in
        # 0 games and the condition would look free when it is the model
        # that cannot express it. At the table the dice are committed
        # together and "which one completed it" is a matter of which you
        # point at last, so the honest test is that Red was NECESSARY: take
        # its roll away and the attempt fails.
        self.last_borrowed = borrowed is not None
        self.last_red_needed = used_red and (successes - red_roll) < target
        # ZERO_DICE_NO_GRAFT needs to tell an unattended Experiment from
        # one that was attempted and missed. Red counts as attending.
        self.last_committed = len(committed) + (1 if used_red else 0)
        # R35d: everything the active Rat HAD, which is its own dice -
        # Red is communal and a borrow belongs to its lender.
        self.last_all_in = bool(committed) and not self.available(rat)
        return successes >= target

    def resolve_borrow(self, lender, die, rat):
        miss = FACES[die.color].count(0) / 6.0
        bad = self.rng.random() < miss
        if bad and rat.ability == "careful_borrower":
            bad = self.rng.random() < miss
        if bad:
            die.zone = "banished"
            self.banished += 1
            if (PROTOCOL_EFFECTS and self.protocol == "Cross-Contamination"
                    and not self.contaminated):
                # R33: three Splices cannot be imported without breaking
                # conservation, so the batch is contaminated instead - the
                # Rats lose the pick on their next three Experiments.
                self.contaminated = True
                self.pick_debt += CONTAM_PICKS
                self.say("    Cross-Contamination: the batch is spoiled - the next %d picks are the old Tyrant's (R33).", CONTAM_PICKS)
        elif lender.ability == "tool_keeper":
            # R36. TOOL KEEPER, Rummage's Side B: a die lent out and not
            # banished comes back AVAILABLE rather than exhausted.
            # attempt() exhausted it before calling here, so this is the
            # surviving case, and it is keyed on the LENDER - the Rat whose
            # die it is - which this signature already carries. The borrower
            # is `rat`, and Careful Borrower above is keyed on that instead:
            # the two sides of Rummage's card act on opposite ends of a loan.
            die.zone = "available"
            self.tool_kept += 1

    def assign(self, parts, ok, eff):
        """R5/R6/R8/R9: one graft, one reclaim, leftovers to the discard."""
        if not parts:
            return
        # R31: a banked Research Note is paid by the next COMPLETED
        # Experiment, and in this structure the forfeited part is not
        # merely lost - the old Tyrant reclaims it, so it joins the wall.
        if ok and self.notes_owed:
            self.notes_owed -= 1
            self.notes_paid += 1
            for part in parts:
                self.reclaimed += 1
                self.tyrant_discard.append(part)
            self.say("    Research Note banked: the Prototyrant gets nothing, the old Tyrant takes both (R31).")
            return
        paying = False
        if ok and self.pick_debt:
            # R31 under NOTE_PRICE "choice", and R33's contamination: the
            # counts are untouched and the Rats simply lose the pick.
            self.pick_debt -= 1
            self.picks_lost += 1
            ok = False
            # CONTAMINATION IS PAID FIRST, so R33's price never moves: only
            # the debt left over after it is a Note's, and only that one
            # DEBT_RECLAIMS may soften.
            if self.note_debt > self.pick_debt:
                self.note_debt -= 1
                self.note_debts_paid += 1
                paying = True
            self.say("    a debt falls due: the old Tyrant picks this one.")
        if not ok and len(parts) >= 2:
            order = sorted(parts, key=part_value, reverse=True)
            if NOTE_REWARD_REFUND:
                # the printed reward: the Rats pick after all
                if (part_value(order[0]) - part_value(order[-1])
                        >= NOTE_REFUND_GAP
                        and self.spend_reward("Acceptable Losses")):
                    ok = True
                    self.say("    Acceptable Losses: the Rats pick after all (R35).")
            elif (part_value(order[-1]) < NOTE_REROLL_BELOW
                  and self.spend_reward("Acceptable Losses")):
                # R35 re-expressed: a fresh pair, the old Tyrant still
                # taking the better of it. Conservation holds - the
                # discarded pair goes to the old Tyrant's discard, exactly
                # as Contaminated Tissue's re-reveal does.
                self.tyrant_discard += parts
                fresh = [q for q in (self.draw_part(),
                                     self.draw_part()) if q is not None]
                self.say("    Acceptable Losses: %s salvaged for a fresh pair (R35).",
                         ", ".join(part_name(q) for q in parts))
                if len(fresh) < 2:
                    return
                parts = fresh
                order = sorted(parts, key=part_value, reverse=True)
                self.say("    fresh parts: %s", ", ".join(
                    "%s [%d]" % (part_name(q), part_value(q))
                    for q in parts))
        order = sorted(parts, key=part_value, reverse=True)
        # AN UNATTENDED EXPERIMENT GRAFTS NOTHING. The Tyrant retains the
        # better card and the other goes back to the bottom of the deck, so
        # the Rats lose the graft but not the card. It is the last-ditch
        # move: you spend an Experiment to buy a recovery.
        if ZERO_DICE_NO_GRAFT and not ok and not self.last_committed \
                and len(parts) >= 2 and eff != "methodology":
            self.reclaimed += 1
            self.tyrant_discard.append(order[0])
            for p in order[1:]:
                self.tyrant_deck.insert(0, p)
            self.unattended += 1
            self.say("    unattended: the old Tyrant retains %s [%d], "
                     "nothing is grafted.", part_name(order[0]),
                     part_value(order[0]))
            return
        if eff == "methodology":                           # R8
            graft = order[-1]
        elif ok:
            graft = max(parts, key=graft_score)            # Rats choose
        else:
            graft = order[-1]                              # Tyrant takes best
        rest = [p for p in parts if p is not graft]

        self.grafts.append(Part(graft))
        if ok and is_specimen(graft):
            self.si_earned = True        # R35b, SI_CONDITION "integrate"
        if rest:
            claim = max(rest, key=part_value)
            # ON A SUCCESS the card the Rats did not take is not reclaimed
            # at all - it goes to the BOTTOM of the Carcass deck and can be
            # revealed again. Only a FAILURE retains one permanently.
            soft = paying and (DEBT_RECLAIMS is False
                               or (DEBT_RECLAIMS == "after_first"
                                   and self.note_debts_paid == 1))
            if BOTTOM_ON_SUCCESS and (ok or soft):
                for p in rest:
                    self.tyrant_deck.insert(0, p)
            else:
                self.reclaimed += 1
                self.tyrant_discard.append(claim)
                for p in rest:
                    if p is not claim:
                        self.tyrant_discard.append(p)      # R6 leftover
        self.say("    graft -> Prototyrant: %s [%d]%s", part_name(graft),
                 part_value(graft),
                 ("   reclaimed by the old Tyrant: %s [%d]"
                  % (part_name(max(rest, key=part_value)),
                     part_value(max(rest, key=part_value)))) if rest else "")

        if eff == "retrofit" and ok:                       # R9
            mine = [g for g in self.grafts[:-1] if not is_specimen(g.card)]
            offer = [p for p in rest if not is_specimen(p)]
            if mine and offer:
                worst = min(mine, key=lambda g: g.value)
                best = max(offer, key=part_value)
                if part_value(best) > worst.value:
                    self.grafts.remove(worst)
                    self.grafts.append(Part(best))
                    self.tyrant_discard.append(worst.card)
                    # The swapped-IN part was already placed above -
                    # reclaimed, discarded, or (since 2026-11-26, on a
                    # success) returned to the BOTTOM OF THE CARCASS DECK -
                    # so it has to leave there or the card is duplicated
                    # and the wall gains 0.08 of a Splice a game. R9 only
                    # fires on a success, which is precisely the branch
                    # that now routes to the deck, so the deck is checked
                    # FIRST and this was measured breaking conservation in
                    # about 1 game in 60 before it was.
                    if best in self.tyrant_deck:
                        self.tyrant_deck.remove(best)
                    elif best in self.tyrant_discard:
                        self.tyrant_discard.remove(best)
                    else:
                        self.reclaimed -= 1
                    self.say("    Field Retrofit: %s swapped out for %s (R9)",
                             worst.name, part_name(best))

    def recover(self, rat, parts):
        n = rat.rec
        if rat.ability == "experimental" and any(is_specimen(p) for p in parts):
            n += 1
        if rat.ability == "specimen_adapt":
            n += sum(1 for g in self.grafts if is_specimen(g.card))   # R11
        if rat.ability == "prepared" and self.last_active is not rat:
            n += 1
        if self.equip_bonus and parts is not None:
            n += self.equip_bonus      # R33: exchange with the Equipment pool
        ex = self.exhausted(rat)
        for d in pick_order(ex, self.rng)[:n]:
            d.zone = "available"
        self.red_aside = False

    # =====================================================================
    # BATTLE
    # =====================================================================
    def start_battle(self):
        """R13/R14. The wall is starting parts minus grafts."""
        # Red joins the shared pool, available, before the opening recovery.
        self.in_battle = True
        self.red.zone = "available"
        # Carve the Tyrant's bag out of the Rats' dice.
        self.bag = []
        for want in TYRANT_BAG:
            pick = None
            # R55, BAG_SOURCE. "any" takes the first die of the colour
            # whose zone is not banished, available or exhausted alike,
            # which is what step 3 said until 2026-12-16 ("From this
            # combined pool") and what every BAT figure here was measured
            # through. "available" is Jon's revision: the carve comes out
            # of the AVAILABLE dice, and the exhausted pile is the first
            # fallback rather than an equal source.
            #   IT IS A NERF AND NOT A RESHUFFLE. The six dice leave the
            # shared pool either way; what changes is WHICH six. Taking an
            # exhausted die leaves the Rats an available one and taking an
            # available die leaves them an exhausted one, and the opening
            # recovery only turns a few of those round - so "available"
            # hands the Rats a poorer pool at the same count.
            zones = (("available", "exhausted") if BAG_SOURCE == "available"
                     else (None,))
            for zone in zones:
                for r in self.rats:
                    for d in r.dice:
                        if (d.color == want and d not in self.bag
                                and (d.zone == zone if zone
                                     else d.zone != "banished")):
                            pick = d
                            break
                    if pick:
                        break
                if pick:
                    break

            if pick is None and BAG_SHORTAGE == "printed":
                # R51, THE PRINTED PROCEDURE. Step 3's second sentence:
                # a colour the Rats banished too many of is made up with
                # dice OF THAT COLOUR from the banished set. The bag's
                # colour mix therefore survives whatever borrowing did
                # to the pool, which is what the three colour-keyed
                # Defence cards read off it (R50).
                for r in self.rats:
                    for d in r.dice:
                        if d.color == want and d.zone == "banished" \
                                and d not in self.bag:
                            pick = d
                            break
                    if pick:
                        break
            if pick is None:
                # Under the printed rule this is unreachable by
                # construction - the shortage EXISTS because the colour
                # was banished, so the banished set holds one - except
                # where a Rat never had that colour at all. Under
                # BAG_SHORTAGE = "best_colour" it is the whole procedure,
                # and it is what this module did until 2026-12-14: the
                # best remaining colour by EV, of any colour, which hands
                # the Tyrant purple where the book hands it yellow.
                left = [d for r in self.rats for d in r.dice
                        if d.zone != "banished" and d not in self.bag]
                if not left:
                    continue
                pick = max(left, key=lambda d: EV[d.color])
            self.bag.append(pick)
        for d in self.bag:
            d.zone = "tyrant"

        # R34: Adrenal Gland runs the Prototyrant one Health short, and
        # Redundant Organs is good for one save.
        if mod_text(MOD_HP_COST) and self.holds_mod(MOD_HP_COST):
            self.shared_hp -= 1
        self.last_stand = (mod_text(MOD_LAST_STAND)
                           and self.holds_mod(MOD_LAST_STAND))

        # R38: one Rat fights, so the four printed RECs stop being a
        # roster. Flattened HERE and not in Rat.__init__ so the lab phase
        # keeps them - the A/B composition rule reads the statline pairs
        # to pick the Prototyrant's face, and REC is half of each pair.
        if PROTO_HERO:
            for r in self.rats:
                r.rec = PROTO_HERO_REC

        # R14: recover once at the transition.
        for d in pick_order(self.shared_exhausted(),
                            self.rng)[:opening_recovery()]:
            d.zone = "available"
        self.opening_dice = len(self.shared_available())

        # The wall: undrawn parts plus everything reclaimed.
        wall = [Part(c, "wall")
                for c in self.tyrant_deck + self.tyrant_discard]
        self.rng.shuffle(wall)
        self.splices = wall
        self.graft_pile = list(self.grafts)
        self.rng.shuffle(self.graft_pile)
        self.attack_deck = list(range(7))
        self.rng.shuffle(self.attack_deck)
        self.attack_color = ATTACK_COLORS[self.attack_deck[-1]]   # seed
        self.rounds = 0
        self.passes = 0
        self.last_committed = 0
        self.forced_passes = 0
        self.regained = 0
        self.pass_graft_lived = 0
        self.unbreakable = 0
        # WHY a forced pass happened. Three problems wear the same face:
        #   "colour" the commit-colour rule cost them the reaching dice
        #   "cap"    the graft Value capped them, though the pool had enough
        #   "pool"   not enough dice existed at all, cap or no cap
        self.forced_why = collections.Counter()
        # ...and the same question asked of the SPLICE rather than of
        # the Rats: rounds faced, and rounds that could not be broken,
        # indexed by the front Splice's printed Value. batii.py reads
        # them; nothing else does.
        self.rounds_by_value = collections.Counter()
        self.unbreakable_by_value = collections.Counter()
        self.forced_unmodelled = 0
        self.graft_aside = []
        self.graft_picked = collections.Counter()
        self.gate = dict(
            grafts=len(self.grafts),
            graft_value=sum(g.value for g in self.grafts),
            splices=len(self.splices),
            splice_value=sum(s.value for s in self.splices),
            worst=max([s.value for s in self.splices] or [0]),
            dice=self.opening_dice)
        self.say("")
        self.say("WAKE-UP. Prototyrant holds %d grafts (total Value %d); "
                 "the old Tyrant holds %d Splices (total Value %d, biggest %d).",
                 self.gate["grafts"], self.gate["graft_value"],
                 self.gate["splices"], self.gate["splice_value"],
                 self.gate["worst"])
        self.say("Rats enter with %d available dice; commit colour seeded %s.",
                 self.opening_dice, self.attack_color)

    def draw_attack(self):
        if not self.attack_deck:
            self.attack_deck = list(range(7))
            self.rng.shuffle(self.attack_deck)
        return self.attack_deck.pop()

    def commit_dice(self, cap, allow_red=True):
        """Up to `cap` dice honouring the commit colour (one of it, or two of
        one other colour)."""
        avail = pick_order(self.shared_available(), self.rng)
        if not allow_red:
            avail = [d for d in avail if d.color != "red"]
        pick = avail[:cap]
        if not self.attack_color or any(d.color == self.attack_color
                                        for d in pick):
            return pick
        # R37 PH1, Matched Assembly: the commit colour is ignored for
        # this attack. Reaching here means `pick` does not hold the commit
        # colour, which is exactly when the rule costs the Rats something.
        if self.face_armed == "PH1":
            return pick
        swap = [d for d in avail if d.color == self.attack_color]
        if swap and pick:
            pick = pick[:-1] + swap[:1]
            return pick
        by = collections.Counter(d.color for d in pick)
        if any(v >= 2 for v in by.values()):
            return pick
        for c in COLORS:
            pair = [d for d in avail if d.color == c][:2]
            if len(pair) == 2:
                return (pick[:max(0, cap - 2)] + pair)[:cap]
        return pick

    def ceiling(self, dice, graft):
        """Most damage this exact set of dice could possibly roll.

        Prices the Red either/or, or the policy believes in a blow it cannot
        assemble and the forced-pass count goes soft.
        """
        return self._score(dice, graft, lambda c: max(FACES[c]))

    def expected(self, dice, graft):
        """Mean damage, with the same either/or applied."""
        return self._score(dice, graft, lambda c: EV[c])

    def _score(self, dice, graft, per_die):
        top = sum(per_die(d.color) for d in dice)
        if graft is None:
            return top
        if RED_OR_ABILITY and any(d.color == "red" for d in dice):
            return top
        return top + graft_damage(graft.name)

    def may_use_red(self, rat):
        """The Experiment phase's rule, unchanged: the active Rat commits Red
        only while it holds it and it is neither set aside nor spent.
        The zone test covers both readings - set aside leaves Red
        available, exhausting it does not.

        R38 SEATS RED AND DROPS THE HOLDER TEST. It has to: with one Rat
        active for the whole battle, red_holder is always one of the other
        three, so the printed test would be false on every round and the
        hero could never commit the strongest die in the game. The in_battle
        guard is inert - both call sites are battle code - and is here so
        the method reads as what it is; bathero.py asserts dropping it
        changes nothing.
        """
        if (self.exposed is not None and mod_text(MOD_NO_RED)
                and self.exposed.name == MOD_NO_RED):
            return False                              # R34: Secondary Brain
        if PROTO_HERO and self.in_battle:
            return (RED_IN_BATTLE and not self.red_aside
                    and self.red.zone == "available")
        return (RED_IN_BATTLE and self.red_holder is rat
                and not self.red_aside and self.red.zone == "available")

    def best_commit(self, cap, graft, target, rat):
        """THE RED CHOICE, made rather than stumbled into.

        Red counts toward the cap, so taking it costs a pooled die, and under
        RED_OR_ABILITY it also forfeits the graft's text - worth up to 3. A
        policy that simply grabbed its strongest dice committed Red every
        round it held it and LOST 7 points doing so, which would have read as
        "Red hurts the Rats" when the truth was that no choice was being
        made. So price both hands and keep the better: viability first, then
        mean damage.
        """
        best = None
        for use_red in ((False, True) if self.may_use_red(rat) else (False,)):
            pk = self.commit_dice(cap - 1 if use_red else cap)
            hand = list(pk) + ([self.red] if use_red else [])
            key = (self.ceiling(hand, graft) >= target,
                   self.expected(hand, graft))
            if best is None or key > best[0]:
                best = (key, hand)
        return best[1]

    def direct_option(self, avail, graft, need, rat):
        """R22. The directed attack: (pick, fee), or (None, None).

        Only with a graft exposed - directing is a way of using a graft
        BADLY, not of fighting without one - and only while the Rats can
        still set aside DIRECT_COST dice they did not commit. The graft's
        ability is forgone, which is why the hand is scored with no graft
        at all; that also frees Red from the printed either/or.
        """
        if not DIRECT_ATTACK or graft is None:
            return None, None
        pick = self.best_commit(DIRECT_CAP, None, need, rat)
        spare = [d for d in avail if d not in pick]
        if len(spare) < DIRECT_COST:
            return None, None
        return pick, spare[-DIRECT_COST:]

    def choose_graft(self, options, splice, rat):
        """Which revealed graft to use and expose.

        A graft does two jobs: its Value CAPS the dice the Rats may commit,
        and it is the threshold an incoming attack must meet to destroy it.
        A high Value is better at both, so the only reason to expose a low
        one is to keep the better card out of harm - worth doing exactly
        when the cheap one already gets the job done, because the card set
        aside cannot be destroyed this round.

        If no graft makes the blow viable the Rats are passing anyway and
        the cap is irrelevant, so expose whichever DEFENDS best - the
        highest threshold.
        """
        scored = []
        for g in options:
            pick = self.best_commit(g.value, g, splice.value, rat)
            ok = self.ceiling(pick, g) >= splice.value
            likely = self.expected(pick, g) >= splice.value
            scored.append((ok, likely, -g.value, g))
        if any(t[0] for t in scored):
            scored.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
        else:
            # -t[2] is the graft's Value: highest threshold first.
            scored.sort(key=lambda t: -t[2], reverse=True)
        use = scored[0][3]
        return use, [g for g in options if g is not use]

    def battle_round(self):
        self.rounds += 1
        # A destroyed graft never returns, so the Prototyrant's parts are a
        # ONE-WAY clock. Record the round it runs out: see attrition().
        if not self.grafts and self.naked_round is None:
            self.naked_round = self.rounds
        if LOSE_WHEN_NAKED and not self.grafts:
            self.say("")
            self.say("Round %d: the Prototyrant has no parts left. Scrap.",
                     self.rounds)
            self.rounds -= 1          # this round is never played
            return "loss"
        splice = self.splices[0]
        # R23: with partial damage the Rats need only the REMAINDER. Every
        # decision below reads `need`; the retaliation still reads the
        # Splice's printed Value, which sets its attack dice.
        need = splice.value - splice.dmg if PARTIAL_DAMAGE else splice.value
        self.rounds_by_value[splice.value] += 1
        # AN ACTIVE RAT EACH BATTLE TURN, chosen exactly as in the Experiment
        # phase - the sort prefers whoever holds Red, which is why Red moves
        # to a NON-ACTIVE Rat at the end of the round. This has to happen
        # before the graft decision: whether Red is available changes which
        # graft is worth exposing.
        rat = self.choose_rat()
        if rat is None:
            return False
        if len(self.graft_pile) < GRAFT_REVEAL:
            self.graft_pile += [g for g in self.grafts
                                if g not in self.graft_pile]
            self.graft_aside = []
            self.rng.shuffle(self.graft_pile)
        shown = []
        aside_now = []            # R35b: what Cross-Species may also use
        while self.graft_pile and len(shown) < GRAFT_REVEAL:
            shown.append(self.graft_pile.pop(0))
        if len(shown) > 1:
            graft, rest = self.choose_graft(shown, splice, rat)
            low = min(g.value for g in shown)
            self.graft_picked["low" if graft.value == low else "high"] += 1
            self.graft_aside += rest
            aside_now = list(rest)
            self.say("  revealed %s -> using %s [%d], %s set aside",
                     ", ".join("%s [%d]" % (g.name, g.value) for g in shown),
                     graft.name, graft.value,
                     ", ".join(g.name for g in rest))
        else:
            graft = shown[0] if shown else None

        self.exposed = graft                          # R34 reads this
        cap = graft.value if graft is not None else NO_GRAFT_CAP
        if graft is not None:
            if CAP_FLAT:
                cap = CAP_FLAT                                    # R27
            elif cap_floor():
                cap = max(cap, cap_floor())                       # R25
        # R37. Arm this round's face effect for the two that have to be
        # decided before the hand is priced. commit_dice is called
        # speculatively, so neither is SPENT here - see the end of the
        # round, where a round that passed gives it back.
        self.face_armed = (PROTO_FACE
                           if PROTO_FACE in ("PH1", "PH4")
                           and PROTO_FACE not in self.face_used
                           else None)
        if self.face_armed == "PH4":
            cap += 1                  # Improvised Frame: one more die
        if self.tier >= 3 and not self.shared_available():
            self.resilience(rat)                      # R35
        avail = pick_order(self.shared_available(), self.rng)
        self.avail_sum += len(avail)
        if not avail:
            self.no_dice_rounds += 1
        if self.may_use_red(rat):
            self.red_rounds += 1
        pick = self.best_commit(cap, graft, need, rat)
        ceiling = self.ceiling(pick, graft)
        viable = ceiling >= need
        expect = self.expected(pick, graft)

        # R22. Price the directed attack against the graft route and keep
        # the better: can it break at all first, then mean damage.
        dpick, dfee = self.direct_option(avail, graft, need, rat)
        use_direct = False
        if dpick is not None:
            dceil = self.ceiling(dpick, None)
            dexp = self.expected(dpick, None)
            if ((dceil >= need, dexp - DIRECT_MARGIN)
                    > (viable, expect)):
                use_direct = True
                graft_viable = viable
                pick = dpick
                ceiling = dceil
                viable = dceil >= need
                expect = dexp
        if not use_direct:
            dfee = []

        if not viable:
            self.unbreakable += 1
            self.unbreakable_by_value[splice.value] += 1
            cls_cap = DIRECT_CAP if use_direct else cap
            if self.ceiling(avail[:cls_cap], graft) >= need:
                why = "colour"
            elif self.ceiling(avail, graft) >= need:
                why = "cap"
            else:
                why = "pool"
            self.forced_why[why] += 1
            if graft is not None and not has_modelled_text(graft.name):
                # The card has printed battle text this module does not
                # model, so the real game might have resolved the round.
                self.forced_unmodelled += 1
        want_pass = (graft is not None
                     and (not viable
                          or expect < need - policy_value(
                              COMMIT_MARGIN, self))
                     and len(self.shared_exhausted()) > 0)
        if (want_pass and viable and self.round_limit and CLOCK_AWARE_PASS
                and self.round_limit - self.rounds < len(self.splices)):
            # No slack left: a pass can no longer be paid for. Swing.
            want_pass = False
            self.clock_forced += 1
        if want_pass and use_direct:
            # R22 is paid for on the attack. A round that passes directs
            # nothing, forgoes nothing and ties up no die.
            use_direct = False
            dfee = []
        self.say("")
        self.say("Round %d: graft %s [%d] / Splice %s [%d]  (colour %s)",
                 self.rounds, graft.name if graft else "none",
                 graft.value if graft is not None else cap,
                 splice.name, splice.value, self.attack_color)

        broke = False
        if want_pass:
            self.passes += 1
            if not viable:
                self.forced_passes += 1
            self.say("  RECOVERY PASS (%s): ceiling %d vs Target %d",
                     "no legal break" if not viable else "rational",
                     ceiling, need)
        else:
            dmg = 0
            if use_direct:
                if graft_viable:
                    self.directed_luxury += 1   # chosen with a live graft
                else:
                    self.directed_rescue += 1   # a forced pass, rescued
            used_red = any(d.color == "red" for d in pick)
            if used_red:
                self.red_commits += 1
            # R37 PH4, Improvised Frame: the additional die is thrown and
            # NOT exhausted. Raising the cap alone measured -0.9, because a
            # committed die is a spent die and the pool binds before the
            # cap does - the same reason CAP_FLOOR drove forced passes from
            # 2.53 to 3.40. Making the die free turns a cap effect into a
            # DICE effect, which is the only currency this battle pays in.
            free = pick[-1] if (self.face_armed == "PH4" and pick) else None
            # R35b RED MEANS GO. Its lab half - "place Red on a non-active
            # Rat instead of setting it aside" - is a NO-OP in this model,
            # because recover() clears red_aside at the end of every
            # Experiment anyway, so a Red set aside in the lab is back
            # before anyone could want it. The battle half is the whole
            # card here: Red is set aside instead of exhausting, and the
            # end of the round clears that, so it is a free Red next round.
            rmg = (self.tier >= 3 and "Red Means Go" in self.rewards
                   and any(d is self.red for d in pick)
                   and self.spend_reward("Red Means Go"))
            if rmg:
                self.say("  Red Means Go: Red is set aside, not exhausted"
                         " - it is back next round (R35b).")
            for d in pick:
                if d is free:
                    pass                      # stays available
                elif d is self.red and (RED_SET_ASIDE_IN_BATTLE or rmg):
                    self.red_aside = True     # set aside, not exhausted
                else:
                    d.zone = "exhausted"
                dmg += roll(d.color, self.rng)
            if (graft is not None and not use_direct
                    and not (used_red and RED_OR_ABILITY)):
                dmg += graft_damage(graft.name)
                # R35b CROSS-SPECIES COMPATIBILITY: also use the graft set
                # aside this round. Its TEXT, not its dice cap - see the
                # dial. Only where the graft route was taken at all, since
                # a directed attack uses no graft to double up on.
                # The spend is the LAST clause, so the card is not
                # cashed for a set-aside graft with nothing to add, and
                # the call is on ONE LINE: coverage.py looks for the
                # literal spend_reward("<printed name>"), and wrapping it
                # hid the site and read this deck 5 of 6.
                aside_dmg = max([graft_damage(g.name)
                                 for g in aside_now] or [0])
                if (self.tier >= 3 and aside_dmg >= CSC_SPEND_AT
                        and "Cross-Species Compatibility" in self.rewards
                        and self.spend_reward("Cross-Species Compatibility")):
                    dmg += aside_dmg
                    self.say("  Cross-Species Compatibility: the set-aside"
                             " graft adds %d damage (R35b).", aside_dmg)
            for d in dfee:
                d.zone = "aside"      # invisible to both pools this round
                self.direct_fee += 1
            # R24: cash the exposed graft in when the blow falls short and
            # its Value closes the gap. The part is gone and cannot defend.
            spent = None
            gname = graft.name if graft is not None else "no graft"
            if (SPEND_GRAFT and graft is not None and dmg < need
                    and dmg + graft.value >= need):
                spent = graft
                dmg += graft.value
                self.grafts = [g for g in self.grafts if g is not graft]
                self.grafts_spent += 1
                self.say("  SPEND %s [%d] for the break - the part is gone.",
                         graft.name, graft.value)
                graft = None
            self.say("  %s %d dice -> %d damage vs Target %d%s",
                     "DIRECT" if use_direct else "commit",
                     len(pick), dmg, need,
                     ("  (forgoing %s, %d die tied up)"
                      % (gname, len(dfee))) if use_direct else "")
            if PARTIAL_DAMAGE:
                splice.dmg += dmg
                dmg = splice.dmg
                if dmg < splice.value:
                    self.say("  %s holds at %d of %d.",
                             splice.name, dmg, splice.value)
            if dmg >= splice.value:
                broke = True
                self.splices.pop(0)
                self.say("  %s BREAKS.", splice.name)
                if BANISH_ON_BREAK:
                    av = self.shared_available() or self.shared_exhausted()
                    if av:
                        av[0].zone = "banished"
                        self.banished += 1
                if not self.splices:
                    self.say("  The last Splice is down. The Rats win.")
                    return "win"

        # R37. A face armed for this round is SPENT only if the Rats
        # actually attacked. A round that passed threw no hand, so the
        # waived colour and the extra die were never used and the effect
        # is still available - which is what "once per battle" means on a
        # card, and what a one-shot consumed inside commit_dice would have
        # got wrong, since best_commit prices two hands and throws one.
        if self.face_armed and not want_pass and self.face_armed != "PH1":
            # R37. PH1 IS STANDING AND IS NEVER SPENT - it arms every round
            # because it is never added here. Waiving the commit colour is
            # worth about 0.6 of a point an attack, so once a battle it
            # measured +0.6 against PH3's +2.6; over a battle's four or
            # five attacks it reaches the others. The four faces have to
            # match in VALUE, not in wording, so one standing face among
            # three one-shots is not a defect.
            self.face_used.add(self.face_armed)
        self.face_armed = None

        # ---- counterattack. R20: a destroyed Splice still sets the count.
        card = self.draw_attack()
        draws = min(SPLICE_ATTACK_DICE or splice.value, len(self.bag))
        drawn = (self.rng.sample(self.bag, draws) if BAG_DRAW == "random"
                 else self.bag[:draws])                            # R49
        rolled = [(d.color, roll(d.color, self.rng)) for d in drawn]
        hits = sum(v for _, v in rolled)
        if not broke:
            hits += splice_damage(splice.name)
        direct = 0
        target = rat
        if card == 0:
            hits += 3
        elif card == 1:
            if ATTACK_DICE_RIDERS:
                for d in exh_pick(self.shared_available(), 1):
                    d.zone = "exhausted"
                    self.say("  Adaptive Strike exhausts a %s die (R39).",
                             d.color)
            else:
                # THE PRE-2026-12-03 CARD, kept because the dial has to be
                # able to put it back. It is inert while SHARED_HP is on:
                # hurt() ignores the Rat it is handed, so `target` reaches
                # nothing, and neutering this branch and card 2's moved all
                # four rungs by exactly +0.00 over 8,000 games.
                up = [r for r in self.rats if not r.down]
                target = up[(up.index(rat) + 1) % len(up)]
                self.say("  Adaptive Strike retargets %s.", target.name)
        elif card == 2:
            if ATTACK_DICE_RIDERS:
                for d in exh_pick(self.shared_available(), 1):
                    d.zone = "exhausted"
                    self.say("  Predatory Instinct exhausts a %s die (R39).",
                             d.color)
            else:
                up = [r for r in self.rats if not r.down]
                target = max(up, key=lambda r: len(self.available(r)))  # R16
                self.say("  Predatory Instinct retargets %s (most dice, "
                         "R16).", target.name)
        elif card == 3:
            hits += len(self.splices)
        elif card == 4:
            hits = 0
            for d in exh_pick(self.shared_available(), 1):
                d.zone = "exhausted"
            self.say("  Terrifying Roar: no damage, one die exhausted.")
        elif card == 5:
            direct = 1
            hits = max(0, hits - 1)                                   # R18
        self.say("  Attack card: %s   incoming %d%s",
                 ATTACK_NAMES[card], hits,
                 " (+1 direct)" if direct else "")

        self.apply_attack(target, hits, graft, direct, passed=want_pass,
                          no_ability=use_direct, rolled=rolled)

        if card == 6 and not target.down:                             # R17
            second = sum(roll(d.color, self.rng) for d in self.bag[:2])
            self.say("  Unstable Growth attacks again for %d.", second)
            self.apply_attack(target, second, None, 0, passed=want_pass)

        # ---- recovery pass payout (R20)
        if want_pass:
            n = rat.rec + PASS_RECOVERY_BONUS
            if graft is not None and mod_text(graft.name):   # R34
                if graft.name == MOD_PASS_PENALTY:
                    n -= 1                            # Bone Plating, -1 REC
                elif graft.name == MOD_RECOVER:
                    n += MOD_RECOVER_BONUS            # Hypermetabolism
            if PROTO_FACE == "PH2" and "PH2" not in self.face_used:
                # R37 PH2, Flush Reserve: this pass pays 4 rather than 3.
                # Spent where it fires - a recovery pass happens once a
                # round and is never priced speculatively.
                #   IT PAID 5 UNTIL IT WAS MEASURED, and two dice on the
                # first pass came in at +5.5 points against PH3's +2.6 -
                # because a die in the pool early is worth about 2.4
                # points, so a two-dice face is a two-face design. One.
                n += 1
                self.face_used.add("PH2")
                self.say("  Flush Reserve: this pass recovers %d (R37).", n)
            n = max(0, n)
            got = pick_order(self.shared_exhausted(), self.rng)[:n]
            for d in got:
                d.zone = "available"
            self.regained += len(got)
            self.say("  recovered %d dice (REC %d + %d).",
                     len(got), rat.rec, PASS_RECOVERY_BONUS)

        # R22: the die tied up by a directed attack joins the EXHAUSTED
        # pool after this round's recovery, so it cannot be reclaimed until
        # a later recovery pass. Attacks pay no recovery in this model, so
        # the ordering only matters if that ever changes.
        for d in dfee:
            d.zone = "exhausted"

        # rules/bat.html: Red goes to a NON-ACTIVE Rat, and a Red that was
        # set aside comes back. In the Experiment phase recover() does this;
        # the battle has no recover(), so it happens here. Under the
        # default an exhausted Red does NOT come back here: it waits in
        # the exhausted pool for a recovery like every other die.
        self.red_aside = False
        others = [r for r in self.rats if r is not rat and not r.down]
        if others:
            self.red_holder = max(others, key=lambda r: (
                len(self.available(r)),
                sum(EV[d.color] for d in self.available(r))))

        if self.rats_beaten():
            return "loss"
        if not self.splices:
            return "win"
        return True

    def hurt(self, rat, n):
        """Put n damage on the Rats, pooled or per-Rat."""
        if not n:
            return
        if (SHARED_HP and self.last_stand and self.shared_hp - n <= 0
                and self.holds_mod(MOD_LAST_STAND)):
            # R34: Redundant Organs. The Prototyrant holds at 1 and the
            # part is destroyed instead, once.
            self.last_stand = False
            self.grafts = [g for g in self.grafts
                           if g.name != MOD_LAST_STAND]
            self.shared_hp = 1
            self.say("  Redundant Organs tears loose: the Prototyrant holds at 1 (R34).")
            return
        if SHARED_HP:
            self.shared_hp -= n
        else:
            rat.hp -= n

    def rats_beaten(self):
        if SHARED_HP:
            return self.shared_hp <= 0
        return all(r.down for r in self.rats)

    def apply_attack(self, rat, hits, graft, direct, passed,
                     no_ability=False, rolled=()):
        """R15: a revealed graft defends; a Rat is only reached without one.

        no_ability is R22: the Rats directed the attack, so the graft keeps
        its printed Value as a threshold but its soak text is forgone.
        """
        if direct:
            self.hurt(rat, direct)
        if graft is not None:
            if not no_ability:
                hits = max(0, hits - graft_soak(graft.name))
                hits = max(0, hits - color_soak(graft.name, rolled))
            thresh = DEFENCE_FLAT or graft.value            # R28
            if (hits >= thresh and PROTO_FACE == "PH3"
                    and "PH3" not in self.face_used):
                # R37 PH3, Welded Mounts: once a battle a graft that would
                # be destroyed is retained instead. Spent only when it actually
                # saves one, so a battle whose grafts all survive on their
                # own keeps it - which is the printed reading of "once per
                # battle" and not a per-battle discount.
                self.face_used.add("PH3")
                self.say("  Welded Mounts: %s should have broken and "
                         "is retained (R37).", graft.name)
                hits = max(0, thresh - 1)
            if hits >= thresh:
                self.grafts = [g for g in self.grafts if g is not graft]
                self.say("  graft %s destroyed (took %d vs threshold %d).",
                         graft.name, hits, thresh)
            else:
                self.graft_pile.append(graft)
                if passed:
                    self.pass_graft_lived += 1
                self.say("  graft %s holds (%d < %d).",
                         graft.name, hits, thresh)
        else:
            self.hurt(rat, hits)
            if hits:
                self.say("  no graft: %d to Health%s.", hits,
                         " (pool now %d)" % self.shared_hp if SHARED_HP
                         else " on " + rat.name)
        if SHARED_HP:
            return
        if rat.hp <= 0 and not rat.down:
            rat.down = True
            for d in rat.dice:
                if d.zone not in ("tyrant", "banished"):
                    d.zone = "banished"
            self.say("  %s is KNOCKED OUT.", rat.name)

    # =====================================================================
    def play(self):
        guard = 0
        while guard < 60:
            guard += 1
            if not self.lab_turn():
                break
        if self.wakeup_at is None:
            self.wakeup_at = self.experiments
        self.start_battle()
        if not self.splices:
            return "win"
        for _ in range(ROUND_GUARD):
            out = self.battle_round()
            if out in ("win", "loss"):
                return out
            if out is False:
                return "loss"
            if self.round_limit and self.rounds >= self.round_limit:
                self.say("")
                self.say("Round limit reached with %d Splices standing.",
                         len(self.splices))
                return "loss"
        self.stalled = True
        return "stall"


# ---------------------------------------------------------------- runners
def one(difficulty="Standard", seed=20):
    lines = []
    g = Game(difficulty, random.Random(seed), log=lines)
    print("=" * 72)
    print("ONE SEEDED PLAYTHROUGH - %s, seed %d" % (difficulty, seed))
    print("=" * 72)
    print("Old Tyrant's starting parts: %d  (%d regular / %d Specimen)"
          % (sum(g.setup_mix), g.setup_mix[0], g.setup_mix[1]))
    print("")
    out = g.play()
    for l in lines:
        print(l)
    print("")
    print("OUTCOME: %s after %d battle rounds" % (out.upper(), g.rounds))
    print("conservation check: starting parts %d = wall %d + grafts %d -> %s"
          % (sum(g.setup_mix), g.gate["splices"], g.gate["grafts"],
             "OK" if sum(g.setup_mix) == g.gate["splices"] + g.gate["grafts"]
             else "MISMATCH"))
    return out


def batch(games=4000, seed=20):
    print("REVISED STANDALONE BAT - seeded batch, %d games a difficulty\n"
          % games)
    print("%-10s %6s %6s %6s  %5s %5s  %5s %5s %5s %5s  %5s %5s %5s %5s"
          % ("rung", "win%", "KO%", "stall", "mix", "wake",
             "graft", "gV", "splic", "sV", "rnds", "pass%", "regn", "unbr"))
    for lvl in LEVELS:
        rng = random.Random(seed)
        n = collections.Counter()
        acc = collections.Counter()
        rounds, mixes = [], []
        for _ in range(games):
            g = Game(lvl, rng)
            out = g.play()
            n[out] += 1
            rounds.append(g.rounds)
            mixes.append(g.setup_mix[1])
            for k, v in g.gate.items():
                acc[k] += v
            acc["rounds"] += g.rounds
            acc["passes"] += g.passes
            acc["forced"] += g.forced_passes
            acc["regained"] += g.regained
            acc["unbreak"] += g.unbreakable
            acc["wake"] += g.wakeup_at
            acc["pass_lived"] += g.pass_graft_lived
        f = float(games)
        rs = sorted(rounds)
        print("%-10s %5.1f%% %5.1f%% %5.1f%%  %5.1f %5.2f  %5.2f %5.1f %5.2f "
              "%5.1f  %5.1f %5.1f%% %5.2f %5.2f"
              % (lvl, 100*n["win"]/f, 100*n["loss"]/f, 100*n["stall"]/f,
                 sum(mixes)/f, acc["wake"]/f,
                 acc["grafts"]/f, acc["graft_value"]/f,
                 acc["splices"]/f, acc["splice_value"]/f,
                 acc["rounds"]/f,
                 100*acc["passes"]/max(1.0, acc["rounds"]),
                 acc["regained"]/f, acc["unbreak"]/f))
        print("%-10s battle length p10/p50/p90 = %d/%d/%d  max %d   "
              "forced passes %.2f/game   graft survived a pass %.2f/game"
              % ("", rs[len(rs)//10], rs[len(rs)//2], rs[(9*len(rs))//10],
                 rs[-1], acc["forced"]/f, acc["pass_lived"]/f))
    print("\nmix = Specimens among the Tyrant's starting parts; wake = "
          "Experiments resolved before Wake-Up.")
    print("gV/sV = total graft and Splice Value at the gate; unbr = rounds "
          "where no legal commit could reach the exposed Splice.")



# ---------------------------------------------------------------- analyses
def sample(lvl, games, seed=11, parts=None, reveal=None):
    """Run one arm and return the aggregates these reports need."""
    global GRAFT_REVEAL
    old_parts, old_reveal = PARTS_AT_SETUP.get(lvl), GRAFT_REVEAL
    if parts is not None:
        PARTS_AT_SETUP[lvl] = parts
    if reveal is not None:
        GRAFT_REVEAL = reveal
    try:
        rng = random.Random(seed)
        a = collections.Counter()
        rounds, wins = [], 0
        for _ in range(games):
            g = Game(lvl, rng)
            out = g.play()
            wins += out == "win"
            a["stall"] += out == "stall"
            rounds.append(g.rounds)
            a["rounds"] += g.rounds
            a["passes"] += g.passes
            a["forced"] += g.forced_passes
            a["vol"] += g.passes - g.forced_passes
            a["attacks"] += g.rounds - g.passes
            a["splices"] += g.gate["splices"]
            a["broken"] += g.gate["splices"] - len(g.splices)
            a["unmodelled"] += g.forced_unmodelled
            a["red_rounds"] += g.red_rounds
            a["d_rescue"] += g.directed_rescue
            a["d_luxury"] += g.directed_luxury
            a["d_fee"] += g.direct_fee
            if g.naked_round is not None:
                a["naked"] += 1
                a["naked_round"] += g.naked_round
                a["win_naked"] += out == "win"
            a["red_commits"] += g.red_commits
            a["avail"] += g.avail_sum
            a["no_dice"] += g.no_dice_rounds
            for k, v in g.forced_why.items():
                a["why_" + k] += v
            for k, v in g.graft_picked.items():
                a["pick_" + k] += v
    finally:
        if old_parts is not None:
            PARTS_AT_SETUP[lvl] = old_parts
        GRAFT_REVEAL = old_reveal
    a["games"], a["wins"] = games, wins
    a["p50"] = sorted(rounds)[len(rounds) // 2]
    return a


def pass_line(a):
    f = float(a["games"])
    rnd = max(1.0, float(a["rounds"]))
    pas = max(1.0, float(a["passes"]))
    return ("%5.2f %5.2f %5.2f  %5.1f%% %5.1f%%"
            % (a["passes"] / f, a["forced"] / f, a["vol"] / f,
               100 * a["forced"] / pas, 100 * a["forced"] / rnd))


HEAD = "pass/g forced volun  %ofpas %ofrnd"


def diagnose(games=3000):
    print("WHY EACH FORCED PASS HAPPENED. Three problems wear one face:")
    print("  colour = the commit-colour rule cost them the reaching dice")
    print("  cap    = the graft Value capped them, though the pool had enough")
    print("  pool   = not enough dice existed at all, cap or no cap")
    print("%d games a rung, current rules, decks %s."
          % (games, "/".join(str(PARTS_AT_SETUP[l]) for l in LEVELS)))
    print("")
    print("%-10s %-34s %7s %6s %6s %7s"
          % ("rung", HEAD, "colour", "cap", "pool", "unmodl"))
    for lvl in LEVELS:
        a = sample(lvl, games)
        tot = max(1.0, float(a["why_colour"] + a["why_cap"] + a["why_pool"]))
        print("%-10s %-34s %6.1f%% %5.1f%% %5.1f%% %6.1f%%"
              % (lvl, pass_line(a),
                 100 * a["why_colour"] / tot, 100 * a["why_cap"] / tot,
                 100 * a["why_pool"] / tot,
                 100 * a["unmodelled"] / max(1.0, float(a["forced"]))))
    print("")
    print("Every ratio is accumulated per game, not got by dividing means.")
    print("unmodl = forced passes whose exposed graft has printed battle text")
    print("         this module does not model, so the real game might have")
    print("         resolved the round.")


def ladder(games=3000):
    print("TIGHTER LADDER: starting decks 10/12/14/16, combat unchanged.")
    print("This is the FIRST proposal, kept as a comparison arm; the dials")
    print("now ship at %s."
          % "/".join(str(PARTS_AT_SETUP[l]) for l in LEVELS))
    print("%d games an arm." % games)
    print("")
    print("%-12s %5s %7s %7s %7s %7s  %s"
          % ("rung (deck)", "wall", "win%", "attacks", "broken", "rounds",
             HEAD))
    for lvl, parts in zip(LEVELS, (10, 12, 14, 16)):
        a = sample(lvl, games, parts=parts)
        f = float(a["games"])
        print("%-12s %5.2f %6.1f%% %7.2f %7.2f %7.2f  %s"
              % ("%s (%d)" % (lvl, parts), a["splices"] / f,
                 100 * a["wins"] / f, a["attacks"] / f, a["broken"] / f,
                 a["rounds"] / f, pass_line(a)))
    print("")
    print("wall = Splices at Wake-Up. The questions: is a 5-Splice wall a")
    print("good Standard, and is 9 still too much for Nobulous?")


def hp_tune(games=2500):
    global SHARED_HP, SHARED_HP_START
    print("POOLED RAT HEALTH, TUNED. Two grafts revealed. %d games an arm."
          % games)
    print("Per-Rat 1/1/2/2 = 6 is the printed total. Pooling also recovers")
    print("the overkill a per-Rat track wastes, so 6 pooled is not 6 kinder.")
    print("")
    decks = (11, 12, 13, 14, 15)
    print("%6s  " % "HP" + "".join("%9s" % ("deck %d" % d) for d in decks)
          + "   forced")
    SHARED_HP = True
    try:
        for hp in (6, 8, 9, 10, 12):
            SHARED_HP_START = hp
            row, forced = [], 0.0
            for d in decks:
                a = sample("Standard", games, parts=d, reveal=2)
                row.append(100.0 * a["wins"] / a["games"])
                if d == 13:
                    forced = a["forced"] / float(games)
            print("%6d  " % hp + "".join("%8.1f%%" % v for v in row)
                  + "   %6.2f" % forced)
    finally:
        SHARED_HP = False
    row = []
    for d in decks:
        a = sample("Standard", games, parts=d, reveal=2)
        row.append(100.0 * a["wins"] / a["games"])
    print("%6s  " % "1122" + "".join("%8.1f%%" % v for v in row))
    print("")
    print("The dial saturates near 9: Health sets the LEVEL, the deck builds")
    print("the LADDER. With Red exhausting (R21), HP 12 and decks 12/13/14/15")
    print("read 63/53/39/30 against BAT's printed 60/52/39/27.")


def attrition(games=2000):
    """Is graft attrition the real battle clock, rather than Health?

    A destroyed graft leaves self.grafts for good (R15), so the
    Prototyrant's seven parts are spent at roughly one a round against a
    battle that runs twelve. Once they are gone there is no defender and
    the dice cap falls to NO_GRAFT_CAP.
    """
    print("GRAFT ATTRITION AS THE REAL BATTLE CLOCK.")
    print("A destroyed graft never comes back, so the Prototyrant's parts")
    print("are a one-way resource. This asks how often the Rats end the")
    print("fight naked: no graft to defend with, and a dice cap of %d."
          % NO_GRAFT_CAP)
    print("Decks %s, Proto HP %d, GRAFT_REVEAL %d, %d games a rung."
          % ("/".join(str(PARTS_AT_SETUP[l]) for l in LEVELS),
             SHARED_HP_START, GRAFT_REVEAL, games))
    print("")
    print("%-10s %7s %8s %9s %10s %9s %8s"
          % ("rung", "win%", "naked%", "atRound", "win|naked", "win|clad",
             "rounds"))
    for lvl in LEVELS:
        a = sample(lvl, games)
        f = float(a["games"])
        nk = max(1, a["naked"])
        cl = max(1, a["games"] - a["naked"])
        print("%-10s %6.1f%% %7.1f%% %9.1f %9.1f%% %8.1f%% %8.2f"
              % (lvl, 100.0 * a["wins"] / f, 100.0 * a["naked"] / f,
                 a["naked_round"] / float(nk),
                 100.0 * a["win_naked"] / nk,
                 100.0 * (a["wins"] - a["win_naked"]) / cl,
                 a["rounds"] / f))
    print("")
    print("naked% = games reaching a round with no surviving graft;")
    print("atRound = when it first happens; win|naked vs win|clad = the")
    print("win rate for games that do and do not get there.")


def directed(games=2000):
    """R22: can the Rats push a WEAK Prototyrant through a bad matchup?

    Without R22 the exposed graft's Value caps the Rats' own dice, so the
    build they assembled in the lab is the build they fight with. The
    questions the rule has to answer are whether a previously forced pass
    becomes a directed attack, whether weak builds win through that route,
    and whether directing becomes the DEFAULT - which would mean the price
    of one tied-up die is too low.
    """
    global DIRECT_ATTACK, DIRECT_MARGIN
    was_on, was_margin = DIRECT_ATTACK, DIRECT_MARGIN
    weak_at = 24          # gate graft Value; the mean is about 25.5
    print("R22, DIRECTING THE ATTACK. Standard, deck %d, Proto HP %d,"
          % (PARTS_AT_SETUP["Standard"], SHARED_HP_START))
    print("GRAFT_REVEAL %d, %d games an arm. weak = gate graft Value <= %d."
          % (GRAFT_REVEAL, games, weak_at))
    print("")
    print("%-20s %6s %7s %8s %8s %8s %7s %7s %7s"
          % ("arm", "win%", "win|wk", "win|str", "direct/g", "rescue",
             "luxury", "naked%", "rounds"))
    try:
        for name, on, margin in (("R22 off", False, 0.0),
                                 ("on, greedy", True, 0.0),
                                 ("on, margin 0.5", True, 0.5),
                                 ("on, margin 1.0", True, 1.0),
                                 ("on, margin 2.0", True, 2.0)):
            DIRECT_ATTACK, DIRECT_MARGIN = on, margin
            rng = random.Random(11)
            a = collections.Counter()
            for _ in range(games):
                g = Game("Standard", rng)
                out = g.play()
                won = out == "win"
                weak = g.gate["graft_value"] <= weak_at
                a["win"] += won
                a["weak"] += weak
                a["win_weak"] += won and weak
                a["rescue"] += g.directed_rescue
                a["luxury"] += g.directed_luxury
                a["naked"] += g.naked_round is not None
                a["rounds"] += g.rounds
            f = float(games)
            wk = max(1, a["weak"])
            st = max(1, games - a["weak"])
            print("%-20s %5.1f%% %6.1f%% %7.1f%% %8.2f %8.2f %7.2f %6.1f%%"
                  " %7.2f"
                  % (name, 100.0 * a["win"] / f, 100.0 * a["win_weak"] / wk,
                     100.0 * (a["win"] - a["win_weak"]) / st,
                     (a["rescue"] + a["luxury"]) / f, a["rescue"] / f,
                     a["luxury"] / f, 100.0 * a["naked"] / f,
                     a["rounds"] / f))
    finally:
        DIRECT_ATTACK, DIRECT_MARGIN = was_on, was_margin
    print("")
    print("rescue = directed where the graft route could not reach the")
    print("Splice at all, i.e. a round that would have been a forced pass.")
    print("luxury = directed although the graft route COULD have broken it;")
    print("if that dominates, one tied-up die is too cheap a price.")


def thirds_of(rows):
    """(poor, mid, great) win rates, split by graft Value at Wake-Up."""
    rows = sorted(rows, key=lambda t: t[0])
    n = len(rows)
    cut = n // 3
    th = (rows[:cut], rows[cut:n - cut], rows[n - cut:])
    return [100.0 * sum(1 for x in t if x[1]) / max(1, len(t))
            for t in th]


def tiers(games=1500):
    """The NRJ overlay modules against the revised structure (R32-R34).

    A tier must never make its game EASIER - nrj.html records NAP's Tier I
    doing exactly that and being fixed for it - so the test is that each
    rung's great-lab rate falls as the tiers stack.

    THE PRE-HERO DIALS ARE SET HERE, AND WERE NOT UNTIL 2026-12-08.
    This function was written while PROTO_HERO defaulted False, so the
    table in this module's docstring is the pre-hero game; the hero
    shipped on 2026-12-03 and the default went True, so a re-run
    measured the hero's battle instead and answered a different
    question without saying so. That is the same trap batpeg.py was
    rescued from the same day. Pre-hero is the right basis because
    peg.LADDERS["BAT"] is, and a tier table is read against it.

    AND THE COLUMN IS THE GREAT THIRD OVER ALL GAMES, early wake
    included - batpeg.py's "GREAT", not its "GREAT|nml", which is the
    pegged one and runs about a point higher. batii.py prints the
    normal-wake column, and the two must not be mixed in one sentence.
    """
    global TIER, PROTOCOL_PICK, NOTES_CLAIMED, PROTO_HERO, PROTO_FACE
    was = (TIER, PROTOCOL_PICK, NOTES_CLAIMED, PROTO_HERO, PROTO_FACE)
    PROTO_HERO, PROTO_FACE = False, None
    print("THE NRJ TIERS. Deck %d, rounds %s, Proto HP %d, GRAFT_REVEAL %d,"
          % (PARTS_AT_SETUP["Standard"],
             "/".join(str(ROUND_LIMITS[l]) for l in LEVELS),
             SHARED_HP_START, GRAFT_REVEAL))
    print("%d games a cell, seed 11, PROTO_HERO off. Tier III is shown at"
          % games)
    print("0 Notes claimed; the price of claiming is the second table.")
    print("greatW is the great third over ALL games, not the normal-wake")
    print("column peg.LADDERS[\"BAT\"] uses - see batii.py.")
    print("")
    print("%-10s %-7s %6s %6s %6s %6s   %5s %5s"
          % ("rung", "tier", "win%", "poorW", "midW", "greatW", "wall",
             "wallV"))
    try:
        for lvl in LEVELS:
            for tier in ("none", "I", "II", "III"):
                TIER = tier
                NOTES_CLAIMED = 0
                rng = random.Random(11)
                rows, wall, wallv = [], 0, 0
                for _ in range(games):
                    g = Game(lvl, rng)
                    out = g.play()
                    rows.append((g.gate["graft_value"], out == "win"))
                    wall += g.gate["splices"]
                    wallv += g.gate["splice_value"]
                r = thirds_of(rows)
                f = float(games)
                print("%-10s %-7s %5.1f%% %5.1f%% %5.1f%% %5.1f%%   %5.2f %5.1f"
                      % (lvl, tier,
                         100.0 * sum(1 for x in rows if x[1]) / f,
                         r[0], r[1], r[2], wall / f, wallv / f))
            print("")

        print("TIER I, BY PROTOCOL. Standard rung, one card forced each"
              " time.")
        print("%-26s %6s %6s %6s %6s"
              % ("protocol", "win%", "poorW", "midW", "greatW"))
        TIER = "I"
        for name in [None] + list(PROTOCOL_NAMES):
            PROTOCOL_PICK = name
            rng = random.Random(11)
            rows = []
            for _ in range(games):
                g = Game("Standard", rng)
                out = g.play()
                rows.append((g.gate["graft_value"], out == "win"))
            r = thirds_of(rows)
            print("%-26s %5.1f%% %5.1f%% %5.1f%% %5.1f%%"
                  % (name or "(random of the six)",
                     100.0 * sum(1 for x in rows if x[1]) / float(games),
                     r[0], r[1], r[2]))
        PROTOCOL_PICK = None

        print("")
        print("TIER III, THE PRICE OF A RESEARCH NOTE. Standard rung,"
              " NOTE_PRICE = %r." % NOTE_PRICE)
        print("%-26s %6s %6s %6s   %6s %6s"
              % ("arm", "win%", "poorW", "greatW", "grafts", "wall"))
        TIER = "III"
        for notes in (0, 1, 2):
            NOTES_CLAIMED = notes
            rng = random.Random(11)
            rows, gr, wl = [], 0, 0
            for _ in range(games):
                g = Game("Standard", rng)
                out = g.play()
                rows.append((g.gate["graft_value"], out == "win"))
                gr += g.gate["grafts"]
                wl += g.gate["splices"]
            r = thirds_of(rows)
            f = float(games)
            print("%-26s %5.1f%% %5.1f%% %5.1f%%   %6.2f %6.2f"
                  % ("%d Notes claimed" % notes,
                     100.0 * sum(1 for x in rows if x[1]) / f,
                     r[0], r[2], gr / f, wl / f))
    finally:
        TIER, PROTOCOL_PICK, NOTES_CLAIMED, PROTO_HERO, PROTO_FACE = was
    print("")
    print("A tier that RAISES its rung's great-lab rate is a bug, not a"
          " flavour.")


def flatten(games=1500):
    """Compress the spread by capping what a GREAT lab can be worth.

    Target: the great third at 40-50% with the poor third grim but alive.
    shape() shows the floor dials cannot get there - inside the 40-50%
    window the poor third never beats 4.2% - because they lift the ceiling
    further than the floor. These take the Rats' side of Value apart
    instead: a flat dice cap and a flat defence threshold.
    """
    global CAP_FLAT, DEFENCE_FLAT, SPLICE_ATTACK_DICE
    was = (CAP_FLAT, DEFENCE_FLAT, SPLICE_ATTACK_DICE,
           PARTS_AT_SETUP["Standard"])
    print("CAPPING WHAT A GREAT LAB IS WORTH. Standard rung, Proto HP %d,"
          % SHARED_HP_START)
    print("GRAFT_REVEAL %d, %d games an arm. Thirds by graft Value."
          % (GRAFT_REVEAL, games))
    print("")
    print("%-30s %7s %9s %9s %9s %8s"
          % ("arm", "win%", "poor 3rd", "mid 3rd", "great 3rd", "rounds"))
    arms = (("plain", 0, 0, 0),
            ("cap flat 3", 3, 0, 0),
            ("cap flat 4", 4, 0, 0),
            ("defence flat 4", 0, 4, 0),
            ("cap flat 4 + def flat 4", 4, 4, 0),
            ("cap flat 4 + def 4 + att 3", 4, 4, 3))
    try:
        for deck in (13, 14, 15, 16):
            PARTS_AT_SETUP["Standard"] = deck
            for name, cf, df, at in arms:
                CAP_FLAT, DEFENCE_FLAT, SPLICE_ATTACK_DICE = cf, df, at
                rng = random.Random(11)
                rows, rounds = [], 0
                for _ in range(games):
                    g = Game("Standard", rng)
                    out = g.play()
                    rows.append((g.gate["graft_value"], out == "win"))
                    rounds += g.rounds
                rows.sort(key=lambda t: t[0])
                n = len(rows)
                cut = n // 3
                thirds = (rows[:cut], rows[cut:n - cut], rows[n - cut:])
                r = [100.0 * sum(1 for _, w in t if w) / max(1, len(t))
                     for t in thirds]
                print("%-30s %6.1f%% %8.1f%% %8.1f%% %8.1f%% %8.2f"
                      % ("deck %d, %s" % (deck, name),
                         100.0 * sum(1 for _, w in rows if w) / n,
                         r[0], r[1], r[2], rounds / float(n)))
            print("")
    finally:
        (CAP_FLAT, DEFENCE_FLAT, SPLICE_ATTACK_DICE,
         PARTS_AT_SETUP["Standard"]) = was
    print("A dial that compresses shows a SMALLER great-to-poor ratio at the")
    print("same great-third rate. That is the brief: a great lab still hard,")
    print("a poor lab grim but not already decided.")


def shape(games=2000):
    """Can the GREAT third sit at 40-50% without the poor third at 2%?

    Deck size moves every third together and hits the poor one hardest, so
    on its own it buys the target rate at the cost of a hopeless floor. The
    floor dials (R25, R26) are worth most to the weakest build, so the two
    together should be able to lower the ceiling and lift the floor at once.
    """
    global CAP_FLOOR, SPLICE_ATTACK_DICE
    was = (CAP_FLOOR, SPLICE_ATTACK_DICE, PARTS_AT_SETUP["Standard"])
    print("SHAPING THE SPREAD. Standard rung, Proto HP %d, GRAFT_REVEAL %d,"
          % (SHARED_HP_START, GRAFT_REVEAL))
    print("%d games an arm. Thirds are by graft Value at Wake-Up." % games)
    print("")
    print("%-26s %7s %9s %9s %9s %8s"
          % ("arm", "win%", "poor 3rd", "mid 3rd", "great 3rd", "rounds"))
    arms = (("plain", 0, 0),
            ("cap floor 4", 4, 0),
            ("flat attack 3", 0, 3),
            ("flat attack 4", 0, 4),
            ("floor 4 + flat 3", 4, 3))
    try:
        for deck in (15, 16, 17, 18):
            PARTS_AT_SETUP["Standard"] = deck
            for name, floor, flat in arms:
                CAP_FLOOR, SPLICE_ATTACK_DICE = floor, flat
                rng = random.Random(11)
                rows, rounds = [], 0
                for _ in range(games):
                    g = Game("Standard", rng)
                    out = g.play()
                    rows.append((g.gate["graft_value"], out == "win"))
                    rounds += g.rounds
                rows.sort(key=lambda t: t[0])
                n = len(rows)
                cut = n // 3
                thirds = (rows[:cut], rows[cut:n - cut], rows[n - cut:])
                r = [100.0 * sum(1 for _, w in t if w) / max(1, len(t))
                     for t in thirds]
                print("%-26s %6.1f%% %8.1f%% %8.1f%% %8.1f%% %8.2f"
                      % ("deck %d, %s" % (deck, name),
                         100.0 * sum(1 for _, w in rows if w) / n,
                         r[0], r[1], r[2], rounds / float(n)))
            print("")
    finally:
        CAP_FLOOR, SPLICE_ATTACK_DICE, PARTS_AT_SETUP["Standard"] = was
    print("Read the great-3rd column against 40-50%, then the poor 3rd for")
    print("how hopeless a bad lab is. A dial that lifts the poor third more")
    print("than the great one is doing what the brief asks.")


def lab(games=2000):
    """Does the lab's outcome set the battle's difficulty, and where?

    The target: a GREAT lab should still be a challenge - 40-50% at
    Standard - and a POOR lab should be close to hopeless. So the number
    to tune against is not the overall win rate but the TOP THIRD's.

    Lab quality is the Prototyrant's total graft Value at Wake-Up. That one
    number carries both sides of every Experiment, because conservation
    makes the old Tyrant's wall the complement of it: parts taken plus
    parts reclaimed is the starting deck.
    """
    old = PARTS_AT_SETUP["Standard"]
    print("DID THE LAB DECIDE IT? Standard rung, Proto HP %d, GRAFT_REVEAL"
          % SHARED_HP_START)
    print("%d, %d games a deck. Games are split into thirds by the"
          % (GRAFT_REVEAL, games))
    print("Prototyrant's total graft Value at Wake-Up.")
    print("")
    print("%6s %7s %9s %9s %9s %9s %8s"
          % ("deck", "win%", "poor 3rd", "mid 3rd", "great 3rd", "cuts",
             "rounds"))
    try:
        for deck in (13, 14, 15, 16, 17):
            PARTS_AT_SETUP["Standard"] = deck
            rng = random.Random(11)
            rows, rounds = [], 0
            for _ in range(games):
                g = Game("Standard", rng)
                out = g.play()
                rows.append((g.gate["graft_value"], out == "win"))
                rounds += g.rounds
            rows.sort(key=lambda t: t[0])
            n = len(rows)
            cut = n // 3
            thirds = (rows[:cut], rows[cut:n - cut], rows[n - cut:])
            rates = [100.0 * sum(1 for _, w in t if w) / max(1, len(t))
                     for t in thirds]
            lo = thirds[0][-1][0] if thirds[0] else 0
            hi = thirds[2][0][0] if thirds[2] else 0
            print("%6d %6.1f%% %8.1f%% %8.1f%% %8.1f%% %5d/%-3d %8.2f"
                  % (deck, 100.0 * sum(1 for _, w in rows if w) / n,
                     rates[0], rates[1], rates[2], lo, hi,
                     rounds / float(n)))
    finally:
        PARTS_AT_SETUP["Standard"] = old
    print("")
    print("cuts = the graft-Value boundaries of the poor and great thirds.")
    print("The dial to read is the GREAT third: the brief wants it at 40-50%,")
    print("with the poor third far below it.")


def weak(games=2000):
    """Can a WEAK Prototyrant win, and by which mechanism?

    attrition() shows the loss condition is running out of grafts, and
    diagnose() shows 88% of forced passes are the dice POOL rather than the
    graft cap. So a rule that raises the cap (R22) is aimed at the 12%.
    These are the three candidates, priced against the same baseline and
    split by how good a build the lab produced.
    """
    global DIRECT_ATTACK, PARTIAL_DAMAGE, SPEND_GRAFT
    was = (DIRECT_ATTACK, PARTIAL_DAMAGE, SPEND_GRAFT)
    weak_at = 24          # gate graft Value; the mean is about 25.5
    print("WAYS A WEAK BUILD MIGHT GET THROUGH. Standard, deck %d, Proto"
          % PARTS_AT_SETUP["Standard"])
    print("HP %d, GRAFT_REVEAL %d, %d games an arm. weak = gate graft"
          % (SHARED_HP_START, GRAFT_REVEAL, games))
    print("Value <= %d, which is a bit under half of all games." % weak_at)
    print("")
    print("%-22s %6s %7s %8s %6s %7s %7s %7s"
          % ("arm", "win%", "win|wk", "win|str", "gap", "spent/g",
             "naked%", "rounds"))
    arms = (("baseline, none of it", False, False, False),
            ("R22 direct only", True, False, False),
            ("R23 partial only", False, True, False),
            ("R24 spend only", False, False, True),
            ("R22 + R23", True, True, False),
            ("R22 + R24", True, False, True),
            ("all three", True, True, True))
    try:
        for name, d, pa, sp in arms:
            DIRECT_ATTACK, PARTIAL_DAMAGE, SPEND_GRAFT = d, pa, sp
            rng = random.Random(11)
            a = collections.Counter()
            for _ in range(games):
                g = Game("Standard", rng)
                out = g.play()
                won = out == "win"
                wk = g.gate["graft_value"] <= weak_at
                a["win"] += won
                a["weak"] += wk
                a["win_weak"] += won and wk
                a["spent"] += g.grafts_spent
                a["naked"] += g.naked_round is not None
                a["rounds"] += g.rounds
            f = float(games)
            nw = max(1, a["weak"])
            ns = max(1, games - a["weak"])
            pw = 100.0 * a["win_weak"] / nw
            ps = 100.0 * (a["win"] - a["win_weak"]) / ns
            print("%-22s %5.1f%% %6.1f%% %7.1f%% %5.1f %7.2f %6.1f%% %7.2f"
                  % (name, 100.0 * a["win"] / f, pw, ps, ps - pw,
                     a["spent"] / f, 100.0 * a["naked"] / f,
                     a["rounds"] / f))
    finally:
        DIRECT_ATTACK, PARTIAL_DAMAGE, SPEND_GRAFT = was
    print("")
    print("gap = how much better a strong build does than a weak one. That")
    print("is the number the brief is about: a mechanism that lets a weak")
    print("Prototyrant win should SHRINK it without lifting the ceiling.")


def graft_choice(games=3000):
    print("GRAFT CHOICE: deck 14 on every rung, reveal 1 graft versus 2.")
    print("%d games an arm." % games)
    print("")
    print("%-14s %7s %7s %7s  %-34s %s"
          % ("arm", "win%", "attacks", "broken", HEAD, "low-Value chosen"))
    for lvl in LEVELS:
        for reveal in (1, 2):
            a = sample(lvl, games, parts=14, reveal=reveal)
            f = float(a["games"])
            tp = float(a["pick_low"] + a["pick_high"]) or 1.0
            extra = ("%5.1f%%" % (100 * a["pick_low"] / tp)) if reveal == 2                 else "     -"
            print("%-14s %6.1f%% %7.2f %7.2f  %-34s %s"
                  % ("%s, reveal %d" % (lvl[:8], reveal),
                     100 * a["wins"] / f, a["attacks"] / f,
                     a["broken"] / f, pass_line(a), extra))
    print("")
    print("Reveal 2: use and expose one graft, set the other aside until the")
    print("pile reshuffles - the card held back cannot be destroyed.")


def price(games=600):
    """R35e: what a Research Note costs, at each price this module can charge.

    THE RULE THIS ENDS ON is tiers()' rule read one column over: claiming
    and SPENDING a Note must not beat not claiming at all. A tier may be
    hard or generous; it may not hand the rung a free point. Every price
    cheap enough to bring the first Note near the withdrawn 6-point intent
    fails it, which is why DEBT_RECLAIMS still defaults True.

    AND THE 0-NOTE CELL IS THE OTHER TEST, checked here because nothing
    static can see it. pick_debt is shared with R33's Cross-Contamination,
    so a price that reads the counter instead of note_debt re-prices a
    game with no Notes in it. The first draft of DEBT_RECLAIMS did exactly
    that, and only this cell said so.
        IT IS A FINGERPRINT AND NOT A PERCENTAGE, because the first
    version of this test compared the two 0-columns as rates and MISSED
    the very mutation it was written for: the defect moves the rate about
    0.6 points, which is under a third of a game at this sample size. A
    hash of every outcome catches one changed game. Rates are for the
    rows below; the invariant above them is exact.

    THE REFERENCE ROW MOVED ON 2026-12-14 and this prints the new battle,
    not R35e's. R49 and R50 changed what the Tyrant rolls, so the figures
    in R35e are reachable from here only with BAG_DRAW = "prefix" and
    COLOR_SOAK = False. Re-measured at three seeds and 1,500 games in
    R52, the shipped price reads 27.7 / 15.7 / 10.1 / 24.5 / 19.7 and the
    two cheaper prices still hand the rung a free point, by +5.1 where
    they handed it +3.3. The price did not move; the row under it did.
    """
    was = (DEBT_RECLAIMS, TIER, NOTES_CLAIMED, NOTE_SPEND,
           PROTO_HERO, PROTO_FACE)
    globals()["PROTO_HERO"], globals()["PROTO_FACE"] = False, None
    globals()["TIER"] = "III"
    rows, prints = {}, {}
    print("THE PRICE OF A NOTE, %d games a cell, seed 11, Standard,"
          " pre-hero." % games)
    print("One seed: read the columns, not the decimals. R35e has the"
          " three-seed figures.")
    print("%-26s %7s %7s %7s %7s %7s"
          % ("price", "0", "hoard1", "hoard2", "spend1", "spend2"))
    for label, dial in (("the pick (shipped)", True),
                        ("the choice alone", False),
                        ("the choice, first only", "after_first")):
        globals()["DEBT_RECLAIMS"] = dial
        cells = []
        for notes, spend in ((0, False), (1, False), (2, False),
                             (1, True), (2, True)):
            globals()["NOTES_CLAIMED"], globals()["NOTE_SPEND"] = notes, spend
            rng = random.Random(11)
            out, h = [], hashlib.sha256()
            for _ in range(games):
                g = Game("Standard", rng)
                r = g.play()
                out.append((g.gate["graft_value"], r == "win"))
                if not notes:
                    h.update(("%s|%s|%s|%s;"
                              % (r, g.gate["graft_value"], g.picks_lost,
                                 g.reclaimed)).encode())
            if not notes:
                prints[dial] = h.hexdigest()[:16]
            cells.append(thirds_of(out)[2])
        rows[dial] = cells
        print("%-26s %6.1f%% %6.1f%% %6.1f%% %6.1f%% %6.1f%%"
              % tuple([label] + cells))
    (globals()["DEBT_RECLAIMS"], globals()["TIER"],
     globals()["NOTES_CLAIMED"], globals()["NOTE_SPEND"],
     globals()["PROTO_HERO"], globals()["PROTO_FACE"]) = was
    print("")
    bad = [k for k, v in prints.items() if v != prints[True]]
    print("NO NOTES, SO NO PRICE: the 0-Note games are %s (%s)."
          % ("IDENTICAL at every price" if not bad else
             "NOT identical - %r re-prices a game with no Notes in it, so "
             "the price is reading pick_debt and not note_debt" % bad,
             prints[True]))
    dead = [k for k, v in rows.items()
            if k is not True and v[1] == rows[True][1]]
    print("AND EVERY PRICE HERE IS A DIFFERENT PRICE: %s."
          % ("all three hoard columns differ" if not dead else
             "%r charges exactly what the shipped price charges, so the "
             "dial is not reaching the cards" % dead))
    free = [k for k, v in rows.items() if v[3] > v[0]]
    print("A TIER MAY NOT HAND ITS RUNG A FREE POINT: spending one Note"
          " beats not claiming at %s."
          % ("no price here" if not free else repr(free)))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "batch"
    if mode == "one":
        lvl = sys.argv[2] if len(sys.argv) > 2 else "Standard"
        one(lvl, int(sys.argv[3]) if len(sys.argv) > 3 else 20)
    elif mode == "assumptions":
        print(__doc__)
    elif mode == "diagnose":
        diagnose(int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
    elif mode == "ladder":
        ladder(int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
    elif mode == "price":
        price(int(sys.argv[2]) if len(sys.argv) > 2 else 600)
    elif mode == "tiers":
        tiers(int(sys.argv[2]) if len(sys.argv) > 2 else 1500)
    elif mode == "flatten":
        flatten(int(sys.argv[2]) if len(sys.argv) > 2 else 1500)
    elif mode == "shape":
        shape(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    elif mode == "lab":
        lab(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    elif mode == "weak":
        weak(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    elif mode == "directed":
        directed(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    elif mode == "attrition":
        attrition(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    elif mode == "graft":
        graft_choice(int(sys.argv[2]) if len(sys.argv) > 2 else 3000)
    elif mode == "hp":
        hp_tune(int(sys.argv[2]) if len(sys.argv) > 2 else 2500)
    else:
        batch(int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
