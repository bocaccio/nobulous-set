# The AoS finale draft kit

> **RETIRED ON 2026-12-26. THE CARDS THIS DESCRIBES NO LONGER EXIST.**
> Jon's call, in as many words: "get rid of all the old stuff." The five
> `AoSD_*` decks, `generator/build_aosdraft.py`,
> `rules/aos_finale_draft.html` and `AoS_Finale_Draft_Kit.pdf` were all
> deleted, and the attrition finale took their place on the table -
> `generator/build_aosfinale.py`, five `AoSF_*` decks and a book of its
> own, `aos_finale_attrition.html` - which was itself retired on
> 2026-12-27 when the finale was folded into [`aos.html`](aos.html).
>
> This file is kept as the ARGUMENT, not as a component list: it is where
> the mission finale was measured, and the figures in it are still the only
> measured figures any AoS finale has. Nothing below is a thing you can
> print. The design that replaced it is
> [`AoS_FINALE_ATTRITION_V2.md`](AoS_FINALE_ATTRITION_V2.md).

A playable draft of the **reworked finale**, so it could be judged at the
table instead of in a grid. Nothing in the shipped game was touched: it was
four decks named `AoSD_*`, and `rules/aos.html` still describes the
stages finale that the Program mix was calibrated for.

> **A SUCCESSOR DESIGN EXISTS AND IS NOT THIS ONE.**
> [`AoS_FINALE_ATTRITION_V2.md`](AoS_FINALE_ATTRITION_V2.md), 2026-12-26,
> is where that design currently stands;
> [`AoS_FINALE_ATTRITION.md`](AoS_FINALE_ATTRITION.md) is its first draft
> and is superseded where the two disagree. In it dice deplete, threats
> are a timer that can only be delayed, Programs carry into the finale
> with two uses each, winning means completing *every* mission, and
> Health - not an empty dice pool - is the other way to lose. **Nothing
> implements it**: no rule, mix or model, and its cards are rendered by
> `generator/build_aosfinale.py` into no registry at all. This kit is
> unaffected and stays exactly as it is. If you change one of them, say
> in your commit which one, because they disagree about the win
> condition, about what dice are, and about what construction hands
> forward.

Built by `generator/build_aosdraft.py`. Print
`generator/out/AoSD_Kit_PnP.pdf` (10 pages), or the four per-deck
`AoSD_*_PnP.pdf` files.

**The rules are `rules/AoS_Finale_Draft_Kit.pdf`**, built from
`rules/aos_finale_draft.html` by `rules/build.py`. That book is what a
player reads; this note is why the kit is shaped the way it is, and what
is still open about it. The one thing both of them say is the mission
deck, and `build_aosdraft.py` holds the book's table against the cards so
the two cannot drift.

## Why this is playable with the cards in the box

The finale resolves the **three Assembly backs**, and neither the
three-element cut nor anything else in the rework changes
`PROGRAM_TARGETS["Advanced"]["back"]`. The trio you flip over is the trio
already printed. What the 24-card reprint buys is the difficulty of the
*construction phase* that reaches the finale - `aosship.py` measures it at
18 points - not the finale's own shape, which is what this kit is for.

## What is in it

| Deck | Cards | What it is |
|---|---|---|
| Missions | 8 | The mission deck. Target and one complication each. |
| Standing Threats | 4 | Double-sided: **Approaching** / **Imminent**. |
| Payload | 3 | A face-up stack. Advancing it discards the top card. |
| Reference | 5 | The turn (2), Winning, Assembly uses (2). |

From 20 Strong: the 17 unit dice. **Nothing else** - the kit prints cards
and asks for dice, and needs no chit, token or marker of any kind. That is
the set's rule, given on 2026-12-24: *"There should be no chits. Only
cards, the 20 dice, and the dial chip."* The kit was the only place in the
repository that broke it, in two ways, and both are fixed below.

In the TTS mod the four decks are in the **AoS box**, labelled `Draft
Missions`, `Draft Threats`, `Draft Payload` and `Draft Reference`. No *setup* deals them, on purpose; the draft
finale button does.

### Why a threat is a card with two faces and not a track

Measured over 8,000 finale games: a standing threat's fuse reads 0 on
67.5% of turns and 1 on 32.5%, and **never 2** - it activates in the step
it reaches the end of its fuse and leaves the table in that same step. Two
states is the whole range, so two faces carry it with no track and no
marker.

Damage **used to** persist - 42% of standing threats carried damage once
the line had been spent, and 31.5% of turns carried it over - and that is
exactly why it needed a chit: it read 0, 1 or 2 of a 3-point clear, three
states, and the card's two faces were already the fuse. A rotation gives
one more bit, not two.

**So the state went rather than the component.** `FINALE_THREAT_CHIP` is
False since 2026-12-24: 3 damage clears a threat and the three must arrive
in **one turn**, otherwise none of it sticks. There is nothing to mark.

The price was measured across all four rungs before it was taken, and it
is small and partly in the right direction: **69.9 / 46.3 / 36.0 / 14.1,
mean |off| 1.67** against the 2.1 bar where the carrying version read 1.25
- so it costs 0.42 and still passes - and the payload **bites harder**,
killing 6.0% of games against 4.2%. The alternative that also retires the
chit, keeping carried damage and cutting the clear to 2 (one point of
damage is a single bit, which a rotation can show), is worse at both:
1.75 and 1.9%.

**And the decision survives it** - measured 2026-12-24,
`simulation/aosline.txt`, because a level figure cannot answer a question
about whether a choice exists. What prices a decision is the gap between
playing it well and not playing it at all, so the printed policy was run
against the two that refuse to read the board: fund with **all** three
every turn, and fund with exactly **one** and always hold two.

| | Easy | Std | Hard | Nob |
|---|---|---|---|---|
| reading the board is worth, damage carries | +13.2 | +9.5 | +6.5 | +3.0 |
| **reading the board is worth, one turn or nothing** | **+11.7** | **+8.1** | **+5.7** | **+2.7** |

Eight points at Standard, against a whole difficulty budget of 2.1. The
*shape* of the choice did not move either: the policy still commits two
Assemblies on 63% of turns, one on 26%, three on 3% and writes the mission
off on 8% - within a tenth of a point of the carrying version - and the
best commitment margin is **interior at 1.5** under both rules, so the
Target is still worth reading closely and the right play is unchanged.

What the rule actually costs is **thrown-away output**: 50.7% of the line's
successes now buy nothing, against 45.5%. And it charges that to the player
who is reading. Funding with all three loses **exactly 0.0** at every rung -
it has no holders, so the clearing rule cannot touch it - always-hold-two
loses 0.1 to 0.2, and the printed policy loses 0.3 to 1.5. **A rule that
wastes small outputs taxes skilled play specifically**, which is the same
shape as a ladder-compressing cost one level down.

One thing the sweep turned up, **asked and declined on 2026-12-24**: the
best commitment margin is 1.5 and the kit plays at **1.0**, worth about a
point at Standard under both rules. A sweep cell is a candidate, never a
placement, the mixes were calibrated around the printed value, and a point
bought by re-cutting a calibrated mix is not a point. Recorded as settled
rather than open, because any later margin sweep reproduces the same cell
and would otherwise raise the same proposal again.

At most 3 threats stand at once (3.5% of turns); the fourth threat card
is margin.

## At the table in Tabletop Simulator

Set up AoS, then press **Start the Draft Finale** - the second button on
the finale row, in the Mission cards' own colour. It clears the Program
deck and both piles, deals the four decks, and says the turn in chat.
Pressing it takes the shipped **Start the Finale** off the panel as well:
you play one ending.

It cannot do the two things the script cannot see - which three
Assemblies you built, and how many elements their backs show - so turning
the trio over and cutting the Mission deck to that number is still by
hand, and the chat says so.

## Setting up a finale, and the turn

Both are in the book - `rules/AoS_Finale_Draft_Kit.pdf`, "Setting up a
finale in two minutes" and "The turn" - and they are deliberately not
repeated here. A procedure written in two places is a procedure that
disagrees with itself eventually, and the book is the copy a player has
in front of them.

Why a finale can be set up without playing a construction phase at all:
sampling what actually reaches it at Standard (`aosbench.entry_states`),
the modal entry is **7 missions, no Overheat cards, the full 17-dice
pool** - so that state is worth starting from rather than earning, when
the thing under test is the ending.

## What to look at

The rework exists to answer these. They are the questions worth holding in
mind, not a checklist:

- **Is the commit decision real?** Mission or line, per Assembly, every
  turn. **The model says yes** - reading the board is worth +11.7 / +8.1 /
  +5.7 / +2.7 points over a policy that refuses to, and the choice splits
  two Assemblies / one Assembly 63% / 26% of turns rather than settling on
  an answer (`simulation/aosline.txt`). What a model cannot tell you is
  whether it *feels* like a decision at the table, or merely like
  arithmetic you are obliged to redo every turn.
- **Does the payload bite?** It is the second loss condition, and the
  reason holding the line can ever pay. **It kills 6.0% of games** at
  Standard, up from 4.2% while damage still carried, so it is not
  decoration. Whether it bites *visibly* - whether you feel it coming - is
  the open half.
- **Do the eight missions read as eight different jobs?** Their Targets
  are the calibrated part - facing a 5 and facing a 9 should feel
  different. The complications are there for texture and are worth about
  12 points of win rate against the Targets' 26.
- **Do the Assembly alternative uses earn their text?** Those nine are
  explicitly drafts. Two earlier ones could not be priced at all and were
  removed rather than reworded.

## What is still open

- **The nine Assembly alternative uses are drafts.** They are on a
  reference card, not reprinted onto the Assembly cards, for that reason.
- **The mission deck's Targets and text were never jointly designed.** The
  eight Targets were calibrated while two of the slots were worth nothing.
  They balance; they were not jointly designed.
- **The payload is a stack of three cards**, face up, the top one showing
  how many advances it still absorbs; advancing discards the top card, and
  an advance with none to discard loses the game. The count is
  `aos.FINALE_TRACK - 1`, read off the configured model. It replaces a
  five-cell track and *a token of your own*, which was the second thing
  the kit asked for that the set does not print. The height of the stack
  and the printed number say the same thing deliberately: the pile can be
  rebuilt from the faces, and counted without reading them.
- **Six Overheat cards is a cap, and the cap is not measured.** They are
  printed now, inside `AoSD_Missions` and on the Mission back, because
  the mechanic is entirely *when* one surfaces and a card you can pick
  out of a face-down deck tells you every rise before it lands. (A
  Program card turned to its Overheated face cannot serve: its other
  face is Regulated, not the Mission back.) What a game earns is NOT
  capped - `OVERHEAT_SUPPLY = -1` under `aosdeck.configure()`, and over
  1500 games a rung the worst finale carried 14 at Standard and 26 at
  Hard. Six covers 97.2 / 94.1 / 89.3% of Standard / Hard / Nobulous
  finales, and the mean is only 0.35 / 0.77 / 1.21 / 1.63, so the cap
  binds in about the heaviest tenth - which are precisely the games
  where a bad construction phase is supposed to make a hard ending.
  Capping there may be exactly backwards, and nothing has measured it.
- **The dice pool is not a resource in the finale.** Bite 1 a threat
  activation against Recover 2 a turn, with 0.81 activations in a whole
  finale, leaves a low-water mark of 16.01 of 17; recovery 2 and recovery
  0 return *the same 565 wins of 1200 on identical seeds*. The pool is
  reachable - bite 3 with no recovery is -5.1 points - it is just never
  reached, so step 8 of the turn is ceremony. Either the bite rises, the
  recovery falls, or the step goes.
- **Eight mission cards is nearly the whole deck.** A trio asks 6-9
  missions (7 typically, 9 in 2.1% of finales), and the deck is dealt down
  to that count, so one finale faces about nine tenths of the deck and two
  in a row face almost the same jobs. A ninth card costs about a point of
  whole-game win whatever Target it carries - 46.1% at Target 7 against
  the printed deck's 47.3%, 46.9% at 6 and 46.0% at 8, 1500 games on
  shared seeds - so the objection is not cost. It needs a name, a
  complication, a reading of the Target spread the deck was calibrated on
  (mean 7.0, held exactly only by a third 7), and the two `8 -` literals
  in `aos.py`'s twist and foresee lists.
- **Not placed against the difficulty peg.** The reworked cell reads about
  72.0 / 49.6 / 37.9 / 18.8, mean |off| 1.18-1.46 against the shipped
  game's 3.75 - but that is the model's figure, not a played one, and the
  modelled player still falls 4.7-7.3 points short of a one-step
  improvement on its own policy.
