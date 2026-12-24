# The AoS finale draft kit

A playable draft of the **reworked finale**, so it can be judged at the
table instead of in a grid. Nothing in the shipped game is touched: this is
five new decks named `AoSD_*`, and `rules/aos.html` still describes the
stages finale that the Program mix was calibrated for.

Built by `generator/build_aosdraft.py`. Print
`generator/out/AoSD_Kit_PnP.pdf` (10 pages), or the five per-deck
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
| Threat damage | 3 | Double-sided chits, 1 / 2. One per standing threat. |
| Payload | 1 | The five-cell track. |
| Reference | 5 | The turn (2), Winning, Assembly uses (2). |

From 20 Strong: the 17 unit dice, and a token of your own to mark the
payload.

In the TTS mod the five decks are in the **AoS box**, labelled `Draft
Missions`, `Draft Threats`, `Draft Threat Damage`, `Draft Payload Track`
and `Draft Reference`. No *setup* deals them, on purpose; the draft
finale button does.

### Why a threat is a card with two faces and not a track

Measured over 8,000 finale games: a standing threat's fuse reads 0 on
67.5% of turns and 1 on 32.5%, and **never 2** - it activates in the step
it reaches the end of its fuse and leaves the table in that same step. Two
states is the whole range, so two faces carry it with no track and no
marker.

Damage is the one thing that needs a marker, because it **persists**: 42%
of standing threats carry damage once the line has been spent, and 31.5%
of turns carry it over. It reads 0, 1 or 2 and never 3, since 3 clears the
threat - so one double-sided chit per threat covers every state the game
can show. At most 3 threats stand at once (3.5% of turns); the fourth
threat card is margin.

## At the table in Tabletop Simulator

Set up AoS, then press **Start the Draft Finale** - the second button on
the finale row, in the Mission cards' own colour. It clears the Program
deck and both piles, deals the five decks, and says the turn in chat.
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
  turn. If one of them is obviously right most turns, the finale is a
  procedure and the rework has not done its job.
- **Does the payload track bite?** It is the second loss condition, and the
  reason holding the line can ever pay. If it never gets past step 1, it
  is decoration.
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
- **The payload marker** is any token. A proper component has not been
  designed.
- **Not placed against the difficulty peg.** The reworked cell reads about
  72.0 / 49.6 / 37.9 / 18.8, mean |off| 1.18-1.46 against the shipped
  game's 3.75 - but that is the model's figure, not a played one, and the
  modelled player still falls 4.7-7.3 points short of a one-step
  improvement on its own policy.
