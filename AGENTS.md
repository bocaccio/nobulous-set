# Working on The Nobulous Set

Read `HANDOFF.md` and `README.md` before making changes.

## Authoritative sources

- Card text and card construction live in `generator/build_*.py`.
- Player-facing rules live in `rules/*.html`; the PDFs are generated output.
- Full print-and-play files are built into `print-and-play/` by `deploy.py`
  and are gitignored and unpublished: Jon keeps them on his own machine.
  They are 20.8 MB, jsdelivr refuses a package over 50 MB, and nothing in
  the mod or the lab loads them. Rebuild them rather than looking for them;
  do not add them back to the tree or publish them anywhere.
- The browser playtest lab lives in `playtest/dist/`. IT IS FROZEN as of
  2026-11-25 and is NOT an owner of any rule. Do not update it when a rule,
  a card or a ladder changes, and do not bump its `?v=` token. The table is
  where the game is played now; keeping a fourth interface current for every
  rule was work for something nobody used. What it plays is the game as it
  stood that day, and IT NO LONGER RUNS WHOLE: its NAP Time Slots deck
  renders nothing as of 2026-12-10, because `suite.js` names
  `NAP_SlotsFINF_TTS.png` for the Time Slot sprites and not only for FINF,
  and that sheet went when the FINF cards did. Expect more of this. The
  lab hardcodes sheet names and cell counts that `deploy.py --prune`
  deletes the moment a deck is renamed or dropped, so any such change
  takes another of its decks with it.

  IT WAS NOT PROTECTED, deliberately. Keeping that sheet would need a
  literal filename inside `EXTRA_IMAGES = _tts_images()`, which is
  derived from the mod precisely so a dropped deck needs no edit here -
  `deploy.py` says that is what makes `--prune` safe - plus an
  `ASSET_KEEP` entry against that tuple's own written advice. A broken
  deck in the one surface this project decided not to maintain is the
  cheaper of the two. If you ever do want a sheet kept, put it in a new
  named keep-list with the reason attached rather than in `_tts_images()`.
- `images/` and the card/rule copies under `playtest/dist/assets/` are generated
  or deployment output. Do not treat copied assets as masters.

## Safety and workflow

- Do not casually change card text, targets, or rules wording. The existing
  numbers were simulation-calibrated; raise suspected design errors first.
- Preserve unrelated user edits and create a Git checkpoint before substantial
  work.
- Keep BAT, NAP, AoS and NRJ card data synchronized across the three owners
  that are still live: the generators, the rule sources and the TTS mod.
- IF YOU EVER DO UNFREEZE THE LAB, serve it with `python playtest/serve.py`
  from the repository root and never with `python -m http.server`: that
  sends no cache headers, so the browser caches `index.html`, and since
  that file names every `?v=` token a cached copy pins you to an old build
  however often you bump them. The symptom is a feature that is simply
  absent with no error, which reads exactly like code that was never
  written. The same trap caught a real bug on 2026-11-25, from the other
  side: the AoS lab had been throwing on load for days because a `const`
  was read above its own declaration, and nothing said so.
- THE MOD LOADS ITS ART FROM jsdelivr, so a rebuilt asset is broken for the
  table until it is pushed. The table overlays are named by content hash, so
  regenerating one RENAMES it and the mod then asks for a file that is not on
  `main` yet - TTS answers a 404 by opening the Custom Tile dialog over a
  blank face, which reads as a broken object and not as a missing file.
  `check_app_sync.py` cannot see this: it is offline, and every local
  invariant holds.
- SO BUILD THE MOD PINNED TO THE COMMIT, after pushing, and the whole class
  of problem goes away:

  ```bash
  git push && cd tts && python build_mod.py --ref "$(git rev-parse HEAD)" --install
  python check_published.py        # 0 missing, 0 serving older bytes
  ```

  A `@<sha>` URL is immutable, so jsdelivr serves it at once and caches it
  for good; `NobulousSet.json` is gitignored, so rebuilding after the commit
  does not dirty the tree, and a save built against an older commit goes on
  working.
- AND `--install`, OR THE BUILD NEVER REACHES THE TABLE. `build_mod.py`
  writes `tts/NobulousSet.json`; TTS loads `NobulousSet.json` out of its
  own Saves folder (`~/Documents/My Games/Tabletop Simulator/Saves`, or
  `TTS_SAVES`), and nothing carried the one to the other until
  2026-12-08. That day the mod was rebuilt, pushed and checked - 76
  URLs, 0 missing, 0 serving older bytes - and the table went on
  running the previous day's script, so a fix shipped that morning was
  reported broken that evening. The code was right and the file TTS
  read was a day old. It reads exactly like code that was never
  written, which is the frozen lab's cache trap from the other side,
  and `check_published.py` cannot see it: it checks what the CDN
  serves, not which save was loaded. `--install` keeps the file it
  replaces as a dated `.bak` beside it, because TTS WRITES that same
  file when a game is saved into the slot.
- AND THEN LOAD IT IN TTS. A session already running keeps the script
  it loaded with; installing the file does not reach it.
- WHY NOT `@main`: jsdelivr resolves a BRANCH to a commit and caches that
  resolution for hours, and the purge API clears the FILE, not the mapping.
  Measured 2026-11-12: `@main` served a rulebook two commits old while
  `@<sha>` served the right bytes and `raw.githubusercontent` agreed with
  the tree. `?v=` does not help either - it defeats TTS's own cache, which
  is what it is for, and jsdelivr keys on the path. `check_published.py`
  compares Content-Length rather than settling for a 200 for exactly this
  reason; `--purge` clears a file but cannot fix a stale branch.

## Useful commands

```bash
# Rebuild rule PDFs after editing rules HTML
cd rules && python build.py

# Rebuild a card family, then merge PnP output
cd generator
python build_bat.py   # or build_nap.py / build_aos.py / build_nrj.py
python pack.py

# Promote out/ into images/, playtest/dist/assets/ and print-and-play/,
# and cut release/tts (scaled for TTS) and release/print (300 DPI)
cd generator
python deploy.py --prune --release

# Check the generators, the rules and the mod still agree
# (exit code = failures; the lab was dropped from it on 2026-11-25)
cd generator && python check_app_sync.py
python check_cards.py

# Audit the print-and-play PDFs THEMSELVES, cell by cell (~6 minutes).
# Run it after a deck is added, renamed or dropped: the checks above
# compare one source against another and cannot see a card that never
# reached the page.
cd generator && python audit_pnp.py        # exit code = failures; do NOT pipe it

# Check the AoS technician spread, which NO LADDER CHECK CAN SEE: every rung's
# MEAN is in band and the mean is what the ladder reads, so a change that
# drops one technician out of band passes everything else. Jon accepted the
# spread at 8.77 points with the weakest at 47.58 on 2026-12-22, AT THOSE
# FIGURES and not in general - this is what holds him to them. ~1 minute.
cd simulation && python aostech.py check

# Check the NAP per-Apprentice spread UNDER A TIER, which no tier guard can
# see: napm.tier_inversions and aosatt's both read a CELL, and NAP's cell is
# the MEAN of the six Apprentices - so one Apprentice inverting passes
# everything. napgrid.py's own per-Apprentice check runs at Standard with NO
# tier, which is the other half of the gap. It proves its own guard before it
# measures. Nobulous only; ~90 seconds.
cd simulation && python napapp.py check

# Where Final Examination Day is actually lost: step 3, the knowledge wall.
# Knowledge is paid from CREDITS (a paper's own subject first, then any
# other, dice only as a fallback above NAPM_DIE_RESERVE) - arm_shape's
# kcred/kdice print the SPEND and cannot ask whether a row could be paid at
# all. The "at perfect alignment" column is the ceiling no play, deal or
# policy can beat, so a row short of it is short by arithmetic. ~3 seconds.
cd simulation && python napm.py knowledge 600

# Check the generator still prints what the reprint manifest calls "before"
# (the three-element cut lives as a RUNTIME MUTATION, so check_app_sync.py
#  cannot see it at all - see the paragraph below the commands)
cd simulation && python aosreprint.py check

# What the approved reprint does to the ending the book NOW carries. One arm
# per process: the cut mutates aos.PROGRAM_REQS and has no inverse. Reports
# REACH and FIN separately, because the cut acts on construction and the
# product cannot say which phase moved. ~3 minutes an arm.
cd simulation && python aosship.py four 1500 61 attrition
python aosship.py three 1500 61 attrition

# Check the mod's baked URLs resolve - AFTER pushing, BEFORE loading in TTS
cd tts && python check_published.py

# Check the MODELS still match the cards (exit code = stale claims)
cd simulation && python coverage.py   # is every printed effect implemented?
python audit.py                       # does every card reach the table and fire?

# Check the ATTRITION FINALE's model - the ending the book describes.
# check() is seconds; the measuring arms are tens of minutes.
cd simulation && python aosatt.py check    # exit code = failures
python aosatt.py shape 300                 # where the games are lost, by rung
python aosatt.py policy 400                # what reading the board is worth
python aosatt.py peg                       # the four rungs, 1500 a technician
python aosatt.py dead                      # the empty-stack endgame: NOT a dead end
python aosatt.py pace                      # how long a finale is, and how forced
python aosatt.py grind                     # five candidate clocks; one survives
python aosatt.py floor                     # the ratchet floor; it deletes the payload
python aosatt.py phases 800                # BOTH PHASES, both endings, against sqrt(peg)
python aosatt.py stdmix                    # can Standard's mix close its +6.4? yes, and no
python aosatt.py stdfin                    # the finale dials at Standard; both exhausted

# Check the AoS MISSION finale, which the inert check cannot see at all:
# aos.run uses FINALE_MODE "stages", so no change to the mission code can
# move it in either direction. Expect 270/600 (255 with the write-off off).
# IT READ 279/275 UNTIL 2026-12-24, when FINALE_THREAT_CHIP went False in
# aosdeck.configure() so the kit could stop printing a damage chit. Every
# reworked-finale figure recorded before that day was measured at chip
# True; setting aos.FINALE_THREAT_CHIP reproduces them.
cd simulation && python -c "import aos, aosdeck, random; print(sum(bool((aosdeck.configure(), setattr(aos,'FINALE_MISSION_DECK',aos.MISSION_DECK_V5), aos.Game('Specialized', random.Random(40000+i), 'none', composition=(0,6,7,1), tech='architect').play())[-1]) for i in range(600)))"
```

THAT CHECK CALLS `configure()` ONCE PER GAME, which every harness does once,
and on 2026-12-22 the difference between the two was the only thing in the
repository that could see a real bug. `three_element_hard()` read
`PROGRAM_REQS` to find each card's ringed element BEFORE rewriting
`PROGRAM_REQS` into three slots, so it was NOT IDEMPOTENT: the first call
ringed element 0 on the two cards whose printed dot sits in the fourth slot -
through `next(..., 0)` finding no dot at all - and a second call ringed the
right one. The check read 279 throughout because it had always been in the
converged state; `aosdeck`, `aosmix`, `aosbench` and `aosclean` read 272 on
that same cell. Every local invariant held, `check_app_sync.py` and
`coverage.py` passed, and nothing else compared the two.

AND MIND WHAT IT CANNOT SEE EITHER. 600 games is about 360 finales, so a dial
that acts on a rare branch is invisible to it: `FINALE_NINTH`, adopted
2026-12-22, reads 279 and 275 under EVERY one of its three settings because
the ninth mission arises in 1.9% of finales. A reference cell blind to a dial
is not a check on it. `aosbench.py test` is where the mission dials are
actually guarded, constant by constant, and it is cheap - run it after
touching any of them.

So DO NOT "simplify" that one-liner to hoist the `configure()` out of the
loop. A check written in a different idiom from the code it guards is not
redundancy - here the idiom WAS the test. If you ever do move it, assert
that `configure()` is idempotent instead, which it now is.

A CHECK THAT WALKS SOURCE CANNOT SEE A RUNTIME MUTATION. `check_app_sync.py`
reads `simulation/aos.py` as an AST, so it compares the generator against the
model's IMPORT-TIME tables. The AoS three-element cut is applied at run time
by `three_element_hard()` and `three_element_spec()`, and for weeks the
sync check read 0 failures while `rules/aos_mission_draft.html` claimed in as
many words that "the sync check says so". It did not. Nothing compared the
CONFIGURED rework against the cards until `aosreprint.py` was written on
2026-12-22. Before citing a check as evidence two owners agree, ask what it
reads: the source, the live module, or the published artifact - three
different claims.

AND THE THREE-ELEMENT REPRINT IS APPROVED, UNGATED AND UNJUSTIFIED. Jon
took it on 2026-12-22; it is 24 cards, listed in `simulation/aosreprint.txt`.
The gate was "do not write it into `generator/aos.py` while `rules/aos.html`
still describes the stages finale", and that condition STOPPED BEING TRUE on
2026-12-27 - the book describes the attrition finale now.
  THE CONDITION LIFTING IS NOT THE ARGUMENT ARRIVING. `aosship.py` measures
the cut making the shipped game 18 points easier at Standard, Hard and
Nobulous alike, leaving Nobulous at 42% against a published 24.3 - ALL OF IT
MEASURED THROUGH THE STAGES ENDING, which is the ending the book no longer
carries. So the reprint is no longer blocked by that file and is no longer
supported by it either. It waited on `simulation/aosatt.py`, WHICH EXISTS
SINCE 2026-12-27 - and the first thing that model says is that the attrition
finale is 3.89 off the peg under the rulebook's own advice and 2.81 under
the best policy found, against a 2.10 bar. So the ending the reprint would
ship into is not calibrated yet, and re-measuring an 18-point Program cut
against a finale whose own ladder is out by 3 to 6 points answers nothing.
The reprint waits on the finale landing, not on another rulebook change and
not on the model existing.
  AND THAT LAST CLAIM IS FALSIFIED, 2027-01-01 - IT ANSWERS SOMETHING
PRECISE. `aosship.py` takes an ending argument now (`python aosship.py
<four|three> 1500 61 attrition`, one arm per process because the cut is a
mutation with no inverse) and reports BOTH PHASES, since the cut acts on
construction and a product cannot say so:

    rung      want    REACH four/three       FIN four/three    product
    Easy      84.3    74.0 -> 83.3   +9.3   99.3 -> 99.4 +0.1  73.5 -> 82.8
    Standard  69.4    56.8 -> 78.3  +21.5   97.3 -> 98.5 +1.2  55.3 -> 77.1
    Hard      60.2    44.4 -> 67.6  +23.2   88.5 -> 91.6 +3.1  39.3 -> 61.9
    Nobulous  42.1    28.2 -> 54.6  +26.4   54.4 -> 60.2 +5.8  15.3 -> 32.8
    mean |off| against the house peg           3.77 -> 20.41,  bar 2.10

  THE CUT IS 95 PER CENT CONSTRUCTION, which is the mechanism. REACH moves 9
to 26 points and FIN 0.1 to 5.8 - and that small FIN lift is real and GROWS
DOWN THE LADDER, because easier elements mean fewer Overheated Programs and
an Overheated Program pays 2 successes where a Regulated one pays 3. It can
only matter where the finale is a loss condition at all, which is the bottom
two rungs.
  AND IT IS NOT SMALLER HERE THAN THROUGH STAGES, it is slightly bigger:
+7.4 / +18.0 / +19.0 / +18.3 there against +9.3 / +21.8 / +22.6 / +17.5 here.
The hope that an ending with teeth would absorb an 18-point construction cut
is false, because the attrition finale is EASIER than stages at the top two
rungs - there is less there to absorb it.
  SO IT STILL CANNOT BE PRINTED, AND THE REASON HAS CHANGED. It is no longer
"the ending is uncalibrated". It is that THE CUT IS THE RIGHT DIRECTION AND
ABOUT TWICE THE RIGHT SIZE: against the rule of 2026-12-17 construction
should reach 84.3 / 69.4 / 60.2 / 42.1, the shipped cards reach 74.0 / 56.8
/ 44.4 / 28.2, and the cut reaches 83.3 / 78.3 / 67.6 / 54.6 - EASY LANDS
THE RULE AT -1.0 and the other three OVERSHOOT by +8.9, +7.4 and +12.5.
  AND IT IS THE FIRST CHANGE MEASURED ANYWHERE HERE THAT MOVES THE PHASE
BALANCE THE RIGHT WAY. FIN minus REACH goes +25.3 / +40.5 / +44.1 / +26.2 to
+16.1 / +20.2 / +24.0 / +5.6. No finale dial can do that (`stdfin`: both
printed dials exhausted, neither placeable), no mix can (`stdmix`: every
landing cell makes the balance worse), and no finale-side tier can
(`assembly`: the ceiling is what the finale has left to lose). THE CHANNEL
THAT WORKS IS THE BUILD FRONT and this cut is the only thing ever measured
down it.
  SO THE OPEN QUESTION IS ITS SIZE, NOT ITS DIRECTION, and Easy landing
while three rungs overshoot points at a PARTIAL cut - fewer than 24 cards,
or fewer than three classes - rather than at the mixes, which were already
measured as the wrong lever. NOTHING IS PLACED: these are two arms, not a
sweep, and a partial cut is a design with 24 cards' worth of choices in it.
  AND THE CONTROL IS LOOSER THAN THIS FILE'S USUAL AND SAYS SO. It
reproduces `aosatt.py`'s own phases table to within 1.6 points of REACH and
1.4 of FIN rather than the 0.7 the stages control claims, because it runs
1500 games a technician against that table's 800. The effect is six to
sixteen times the control's own disagreement, so the finding survives the
slack; a tighter reading needs `peg.py`'s sample.

AND THE MISSION DRAFT BOOK IS RETIRED, 2026-12-30, Jon's call - AND IT HAD
BEEN SHIPPING. `rules/AoS_Rulebook_MISSION_DRAFT.pdf` is deleted and
`rules/build.py` no longer builds it; `rules/aos_mission_draft.html` STAYS as
a design document beside `AoS_REWORK.md`, with a retired banner on its cover.
`deploy.py` PROMOTES `rules/*.pdf` BY LISTING, which nobody had looked for, so
from the day it joined `BOOKS` the draft rode into `release/print` and
`playtest/dist/assets` beside the four real books: a reader opening the
release folder found TWO AoS rulebooks, and the longer one (5,984 words
against 3,898) asked for the double-sided Assembly cards that left the print
on 2026-12-27. BOTH HALVES ARE OUT OF DATE IN OPPOSITE DIRECTIONS - its
finale is the mission deck the attrition ending replaced, its construction
half the three-element reprint that is approved and unprinted.
  AND THE CHECK FLIPPED RATHER THAN WENT. `check_app_sync.py` held that
`build.py` still knew how to rebuild the draft, because a draft outside
`BOOKS` is a draft nobody rebuilds. THAT ARGUMENT NEEDS A PDF TO GO STALE:
with no book built from it the HTML is a design document, so the check now
asserts the retirement instead - no registration, no PDF, HTML still there -
and all three arms were proved to reject. A GUARD WHOSE PREMISE DIES IS
TURNED AROUND, NOT DELETED.
  AND IT CAUGHT ITS OWN COMMENT FIRST. The replacement comment in `build.py`
quoted the retired key AND its value verbatim to explain what had gone, which
is a registration as far as a substring is concerned - this file's own AoSD
sweep lesson firing from the other side, and the only reason it was found in
a minute is that the check was written before the comment was read back. When
you explain a retirement, name the key WITHOUT the punctuation that makes it
a registration.

THE DRAFT KIT BELOW IS GONE, AND EVERYTHING AFTER THIS PARAGRAPH ABOUT IT
IS HISTORY. Jon retired it on 2026-12-26 - "get rid of all the old stuff" -
and the ATTRITION FINALE took its place at the table. Deleted outright:
`generator/build_aosdraft.py`, `rules/aos_finale_draft.html`,
`rules/AoS_Finale_Draft_Kit.pdf` and all five `AoSD_*` decks, in the
generator, `tts/decks.py`, `tts/lua.lua` and every sheet under `images/`.
What stands in their place is `generator/build_aosfinale.py` ->
`AoSF_Assemblies` (8), `AoSF_CovertAssembly` (1), `AoSF_Missions` (8),
`AoSF_Threats` (5, duplex) and `AoSF_Payload` (3), with `Start the Finale`
on the AoS panel - `startAttritionFinale` - as the button.
`rules/AoS_FINALE_ATTRITION_V2.md` is the design.
  THE BOOK IS `rules/aos.html` ITSELF, SINCE 2026-12-27. It was
`rules/aos_finale_attrition.html` -> `rules/AoS_Finale_Attrition.pdf`, a
fifth Custom_PDF in the AoS bag under the key `AoSF`, for as long as this
was a DRAFT ending beside the shipped stages one - and for that whole time
the book filed under `AoS Rules` described an ending no button had started.
Both files are deleted, `RULES_NICK` is four entries again, and
`STATE.draft` / `DRAFT_BOOK` / `rulesLabel`'s AoSF arm are all gone with
them. A second book is the right shape for a draft ending BESIDE a shipped
one and the wrong shape for THE ending.

AND `AoSF_Assemblies` IS THE GAME'S ASSEMBLY DECK SINCE 2026-12-27, not
the finale's. Jon: "the one-sided assembly cards are the cards that should
be used during the construction phase. They show the effects that would be
available for use during the finale, so players can decide which effects
they want to work for when installing programs. The old double-sided cards
are not of use for anything anymore." So `setupAoS` deals them, the finale
hands nothing over, and the nine-card face-up SWAP STACK that stood at
`AOSF_ASSEMBLY_X` for one day is gone with its constant. THE SWAP WAS
ALWAYS BY HAND because the script never saw an install and does not know
which three Assemblies are built or which Programs sit on which; a trade it
cannot perform is a trade that should not need performing.

AND A DECK TAKES ON AN INDEX INVARIANT THE MOMENT A SETUP DEALS IT.
`build_mod.py` nicknames a deck's cards `'<card> N'` by POSITION, so a
card's index in `build_aosfinale.py`'s `ASSEMBLIES` is the name
`tts/lua.lua` calls it by - and `setupAoS` drops `'Assembly 4'` at Tier III
to seat the Covert card. That table had been in its OWN order since it was
written (the five unchanged designs, then the three v2 wanted a third Build
slot for) and nothing noticed, because while these were kit cards NOTHING
ADDRESSED ONE BY NAME. `'Assembly 4'` would have been the Articulated Arm,
so Tier III would have dealt the standard Sensor Array AND the Covert one.
`_assert_shipped_fronts()` holds the ORDER now and not just the slots, and
`check_app_sync.py` makes the same claim from outside so it fails without
WeasyPrint. A table that is only read is free to be in any order; a table
that is DEALT is a table of names.

AND THE TWO DOUBLE-SIDED DECKS ARE GONE FROM THE PRINT, 2026-12-27.
`AoS_Assemblies` and `NRJ_AoS_CovertAssembly` left `tts/decks.py` on
2026-12-26 - THAT MANIFEST IS WHAT FILLS THE BAG - and for one day
`check_app_sync.py` exempted those two keys BY NAME from "is in
tts/decks.py", in `OFF_THE_TABLE`, because the print had not caught up:
`build_aos.py` still rendered both sheets, `pack.py` still put them in the
AoS and NRJ booklets, and `rules/aos.html` still described the double-sided
cards and the stages ending that READ THEIR BACKS.
  THE WHOLE OF THAT IS NOW UNDONE IN ONE CHANGE, which is how it had to go:
`build_aos.py` renders neither (the `assembly_front` / `assembly_back` calls
are gone, `aos_faces.py` is KEPT beside the model), `pack.py` lists the five
`AoSF_*` decks instead - four under AoS, the Covert under NRJ - the sheets
are pruned from `images/`, `CARD_MANIFEST.txt` and `catalog.json` are
rebuilt, `OFF_THE_TABLE` is back to `AoS_ElementMats` alone, and the AoS
booklet is 16 pages. AoS counts 69 cards now, not 53.
  WHAT IT DID NOT ANSWER IS THE LADDER. 66.3/49.8/38.2/24.3 was measured
through the stages finale, which is now the ending NOTHING DESCRIBES, and
NOTHING MODELS THE ATTRITION ONE. That is the open question the rewrite
left behind, and it is bigger than the one it closed.
  AND IT RETIRED A SETUP RULE. `aos.html` said the unoffered Assemblies go
back "without turning them over", because a back was a set of finale
Targets. A single-sided card has nothing to protect, so the clause is gone
and setup step 4 says instead that each card shows its Build slots AND the
finale effect it grants - which is the POINT of the change (the effect is
readable while you build) and not a side effect of it.

AND ROW3 IS ONE ROW OF FIVE SERVING TWO PHASES, SINCE THE SAME DAY. Jon
asked for "5 slots for the threat cards" and a landscape space "to the left
of the assembly cards" for the payload, and both are in `aosBoxes()` now -
which is the painted felt AND the snap points, so `make_template.py` has to
be re-run and the mod rebuilt after either moves.
  THE THREAT ROW TAKES THE ELEMENT MATS' OWN PITCH, `aosThreatX(k) =
aosMid(k, AOS_MATS)` for k = 1..5: the four mat spaces and one more at
14.65. NOT `aosMid(k, 5)`. A centred row of five sits at INTEGER multiples
of `AOS_COL` and four mats at HALF-integer ones, so the two interleave at
half a card's pitch - which is why the row came down THROUGH the mats on
2026-12-26, and why painting both would print nine overlapping rectangles
across one row for the whole game. Sharing the mats' pitch is the only
thing that lets ONE row of boxes serve both phases; the price is a fifth
box construction leaves empty.
  AND THE PAYLOAD LEFT THE TOP ROW. It was `aosCol(5)`/`aosCol(6)`, a space
with nothing beside it to read it against; at `AOS_TECH_X` on ROW2, lifted
by `AOS_WIDE_LIFT` so a landscape space's top edge is level with the
portrait ones, it joins the column this table already has down its left
edge and clears the offer row by five units.
  BOTH SPACES ARE PAINTED THOUGH CONSTRUCTION NEVER FILLS THEM, which is
the one thing this table has said no to before - see `napSnaps`, where a
snap with nothing to land on it printed a box on the mat for a card that
had left the game. The difference is that EVERY AoS game now ends in this
finale, so the spaces are always reached; what an empty one does in the
meantime is tell a player the ending is coming. The reverse - cards
arriving on unpainted felt - is what got reported.

READ THE REST OF THIS SECTION FOR ITS LESSONS, NOT ITS FILE NAMES. Every
paragraph below about the kit records a real failure and the shape of it
repeats; the components it names no longer exist. Three of those lessons
were earned AGAIN on the day it was replaced, which is the argument for
leaving them here: the threat row had to be dealt BY NAME because the rule
says "rightmost" (`lineUp`, not `spread`, which centres on world x=0 and is
not even AoS's end of the table); the new Assembly deck was written with
`card='Assembly'` and collided with `AoS_Assemblies`' own card nicknames on
a table where both are out at once - `check_app_sync.py` now counts distinct
deck keys per nickname, which is the only thing that would ever have said
so; and the first leftover sweep searched these files for the substring
"AoSD" and failed instantly, because `decks.py`, `lua.lua` and
`build_mod.py` all EXPLAIN what the kit was and why it went. A substring
cannot tell a comment from a registration, so that check reads the tables.

AND WHAT IS PRINTED IS NOT WHAT THE DESIGN SAYS, in one place that matters.
v2's Assembly table gives Control Array, Power Regulator and Load Frame a
THIRD Build slot. The cards carry the SHIPPED two-slot fronts instead -
`_assert_shipped_fronts()` in `build_aosfinale.py` holds them to
`aos.ASSEMBLIES` at import - because Jon said the same day that "the
construction phase stays as previously designed", and a card asking three
Programs takes one more out of a deck of ten however it is described. THE
COST IS THAT THREE EFFECTS ARE UNPRICED: Fine Control, Steady Current and
Reinforce were designed against that premium. v2 says so at the top now.
That is also what SINGLE-SIDED means here - the Build front is untouched and
the finale effect takes the place of the advanced back, so a player swaps
eight cards at the finale and builds exactly as the calibrated game does.

AND `audit_pnp.py` HAD BEEN RED SINCE THE KIT EXISTED, which nobody had
noticed because the command in this file pipes it through `tail` and a
pipe's exit code is `tail`'s, not the script's. It exits with the number of
failures; run it with the pipe and you always see 0. Ten complaints for the
AoSD decks, twelve for the AoSF ones, all three of a kind: a kit deck is in
no `pack.GAMES`, in no `CARD_MANIFEST.txt`, and its backs were made by a
script the `make_back` sweep never scanned. THE FIRST TWO WERE A NAMED
EXEMPTION - `KIT_PREFIXES` / `is_kit()`, exempt from the two REGISTRY
questions and from nothing else, still audited cell by cell and still
colour checked - and the third was fixed honestly by putting
`build_aosfinale.py` in the scan. A check that is permanently red is a check
nobody reads, which is how this one got to twelve.
  `KIT_PREFIXES` IS `()` SINCE 2026-12-27. The decks stopped being a kit:
they are in `pack.GAMES`, `CARD_MANIFEST.txt` and `catalog.json`, so the
audit asks them the two registry questions like any other deck. The
comment is kept with its history, because the history is the argument for
ever naming an exemption - and an exemption that outlives its reason is
how a deck ends up printed and unprintable.
  AND `check_cards.py` STILL CANNOT SEE THEM, which is a real hole and is
named in that file. It stubs `gen` and imports the four build scripts,
which render ON IMPORT; `build_aosfinale.py` renders under
`if __name__ == '__main__'`, so the loop collects nothing from it. Its
faces get `build_aosfinale.verify()` (each card's words on its own page)
and `audit_pnp.py` (cell by cell, backs colour checked); what nothing asks
is `check_cards.py`'s own ink pass. Closing it means extracting that
script's card-HTML construction into a function the loop can call.

AND THE FINALE SECTION WAS CUT A FIFTH ON 2026-12-30, Jon's call, after an
audit found `aos.html` at 3,898 words and 6 pages against ~2,350 and 3 for
every other book in the set - its finale alone 1,650 words, 42% of the book,
against BAT's whole Tyrant battle at 814. It is 1,306 now and the book is 5
pages, so `_PAGES` came down with it.
  WHAT WENT WAS PROSE AND NOT RULES, and the licence was that BOTH book
checks passed untouched across the cut: `build_aosfinale._book_check` pins
eight mission texts, nine Assembly effects and six numbers, and
`aosatt.check` pins the turns-the-row-gives row and the gaining threshold -
so every sentence either of them holds is a sentence the trim could not
reach. Four things came out: a four-paragraph framing passage that restated
the numbered steps below it, two sidebars that re-did arithmetic already in
the step above them, the hand-worked derivation of the 10 / 7 / 5 / 4 row
that `aosatt.turns_before_loss()` derives anyway, and the paragraph
explaining why the payload stack needs no marker - which is an argument for
`AoS_FINALE_ATTRITION_V2.md` and not an instruction to a player. Three rules
that were only in the framing moved into the steps that do the work, rather
than going with it.
  A PAGE BUDGET IS A CEILING ON PROSE AND NOT ON RULES. Lower it when the
prose goes, or it stops being a budget and becomes a record of how long the
book happens to be.
  AND `Carrying AoS forward` WENT 404 WORDS TO 333 THE SAME DAY, against
BAT's 113 and NAP's 70 for the same job. It is longer than theirs for a
REASON - the ninth Assembly has setup rules no other game's section has to
carry - so what came out was the commentary around it and one structural
fault: the Backdoor Routine's claim limit was in one paragraph and what a
claim is FOR was in another, with the Covert Sensor Array's paragraph
between them, so a reader met the limit, then a different card, then the
point. BAT and NAP tell a Routine's whole life in one paragraph and this
one does now. The sidebar kept its RULING - which NRJ cards still act in
the finale - and lost the three-clause proof of it, which is in this file.
The book stayed at 5 pages, so `_PAGES` did not move again.

AND AoS HAS ONE FINALE BUTTON, SINCE 2026-12-27. It had two for three
days - `Start the Finale` and `Attrition Finale` side by side - and Jon's
report was "There are two finale buttons". `FINALE.AoS` points at
`startAttritionFinale` now and `DRAFT_FINALE` is gone, which puts the row
back exactly where it was before the kit. `startAdvanced` IS REACHED BY
NOTHING AND IS KEPT: it is the stages ending, the one `rules/aos.html`
describes and `simulation/aos.py` models, so it is the only AoS finale any
measurement in this repository is about. `test_setup.py` calls it directly
for that reason - an unreachable function with no test is one nobody can
bring back. THE PRICE WAS THAT THE TABLE DID NOT PLAY WHAT THE SHIPPED
RULEBOOK SAID, and that gap closed on 2026-12-27 when `aos.html` was
rewritten around the attrition finale. `startAdvanced` is still kept, and
the reason is now only the second half: it is the ending
`simulation/aos.py` models and the Program mixes were calibrated against,
so it is the only AoS finale any measurement here is about. The book no
longer describes it.

AND NOTHING COMPARED TWO SETUPS' POSITIONS UNTIL THAT DAY EITHER. Every
assertion about a deal asked what ONE call put where - right cards, right
order, right spacing, right row - so when the attrition finale laid five
threats at `aosMid(k, 5)` across a ROW3 that already held four element mats
at `aosMid(k, 4)`, the row came down INTERLEAVED with the mats, alternating
all the way across, and 2845 assertions passed. The report was "the
overlay". `test_setup.py` now asserts that no two objects sit inside one
painted box of each other, and that window caught a second one the same
minute: the Covert card was offset from its stack by `AOS_COL`, a COLUMN
pitch used as a ROW gap, so it lay across the deck above it.

AND THE ROW HAD TO COME FROM SOMEWHERE. This table has exactly three rows
and the felt is 36.1 deep, so at the 10.3 pitch there is no fourth; the book
says "Keep the machine. Your Assemblies stay on the table", which spends
ROW2. ROW3 is the only row construction is finished with - nothing in this
finale funds a Program - so `aosAttritionBoxes()` puts the four element mats
back in the box and the five threats take the width. The threats still land
on BARE FELT, because painting five boxes at `aosMid(k, 5)` over four at
`aosMid(k, 4)` would print nine overlapping rectangles across one row for
the whole game. That is a real limit of this table, not an oversight.

AND NRJ NOW STOPS AT THE END OF CONSTRUCTION. Checked 2026-12-27, and it is
structural rather than a tuning question. Every tier acts on a PROGRAM being
run element by element: Tier I's agendas constrain dice across elements,
Tier II's Corrupted Limitations are revealed "before committing
required-color dice", and Tier III's claims are all "after completing a
Program". The stages finale ran its Advanced Programs through the SAME path
- `run_program("Advanced", ...)` in `simulation/aos.py` - so all of it
reached the ending. The attrition finale has no Programs-as-rows, no
elements and no Limitations: a Program is spent for a flat 3 or 2
successes. FOUR CONSEQUENCES, each checkable:

  - `Root Access` is the ONLY NRJ card whose text names the finale, and its
    reward was "treat one failed element as successful". There are no
    elements, so it COULD NOT BE SPENT. BOTH HALVES OF THAT ARE NOW UNDONE -
    the card gained "or mission" on 2026-12-27 and `aosatt.py` implements
    the mission clause since 2027-01-01 - so read this bullet as the
    diagnosis that led there and not as the state of things. It is the one
    NRJ card that reaches this ending.
  - `Resource Fork` and `Garbage Collection` recover dice, which the stages
    finale measured as LITERALLY INERT - recovery 2 and recovery 0 gave the
    same 565 wins of 1200 on identical seeds. Dice deplete by design here,
    so both swing from worthless-at-the-ending to genuinely useful, which
    pushes against the restraint the campaign is scored on.
  - The six Corrupted Limitations never act after construction at all.
  - The Covert Sensor Array's finale face is a BYTE-FOR-BYTE DUPLICATE of
    the Sensor Array's - same "Early Warning", same "Flip 2 Imminent threats
    to Approaching" - so Tier III's signature Assembly has no distinct
    ending. That reverses the nine-distinct decision of 2026-12-15, which
    was measured at +1.76 to an experienced player.

AND TWO OF THOSE CARDS WERE REWRITTEN ON 2026-12-27, on Jon's word. ONE
WORD WENT ONTO `Root Access`: "treat one failed element **or mission** as
successful". The element clause is untouched DELIBERATELY - `simulation/aos.py`
implements this card at `deck == "Advanced"` and prices it at +1.6 against a
Tier II trough of 28.2%, so rewording that half would throw away the only
measurement the card has, and the mission clause is unmeasurable anyway
because nothing models this finale. Its IMPOSTER clause is a third text
again ("Treat one missed die as a Crit", in `build_nrj.py`'s `imp_ftr`) and
was never affected.

AND THE COVERT SENSOR ARRAY GOT ITS OWN ENDING BACK. `generator/aos.py` says
what that card is - "the same design as the card it displaces, so Tier III's
build problem is the base game's; only the finale stage it becomes differs" -
so a finale face is not one of its properties, it is the WHOLE of it. The
attrition version printed "Early Warning" and the Sensor Array's text byte
for byte, which deleted the card in the only phase it was ever different in.
It is "Erase the Audit Trail - Return 1 Program removed from the game to its
Assembly, Overheated" now: the one effect of the nine that undoes a
PERMANENT loss, which is what a finale built on attrition has and the stages
one did not.
  AND THAT EFFECT COSTS 22 POINTS OF FINALE AT NOBULOUS, measured 2026-12-31,
the first time anything in this repository ran AoS with a tier set. The
Covert card DISPLACES the standard Sensor Array, and the two do not do the
same job: "Early Warning" flips 2 Imminent threats to Approaching, which is
ROW CONTROL, and "Erase the Audit Trail" returns a Program. Give the Covert
card Early Warning back and Nobulous FIN goes 32.8% to 55.1% with REACH
unmoved at 16.9% - so the swap touches the finale and only the finale - and
at Hard 81.9% to 87.8%. THE GRADIENT IS THE MECHANISM: dFIN reads -1.0 /
-2.0 / -5.7 / -20.7 up the ladder, which is exactly where the threat row is
a loss condition at all, since the row is INERT at Easy and Standard. Trading
row control for Program recovery is free where the row does nothing and
ruinous where it is the clock, so Tier III wins 5.5% of Nobulous games
against 14.7% at no tier.
  THE ARGUMENT FOR THE EFFECT WAS THEMATIC AND IS STILL THE ONLY ARGUMENT
FOR IT. "The one effect of the nine that undoes a permanent loss, which is
what a finale built on attrition has" is a claim about fit, not about the
ladder, and nothing measured it. NOTHING IS PLACED - this is a printed card
and a ruling, and a guard is not a licence to re-cut one. What it says is
that the nine-distinct decision of 2026-12-15 and the attrition rewrite of
2026-12-26 have an interaction at the hard end that NEITHER was measured
against.

AND THE NRJ TIERS ARE GUARDED SINCE 2026-12-31, in `simulation/napm.py` and
`simulation/aosatt.py`, ported from `batrev.py`'s `tiers()` - which had been
the ONLY harness here that ever asserted the campaign's own rule that a tier
must never make its own game easier. Three things came out of the port:
  THE MEASURE IS NOT ALWAYS THE WIN RATE. Final Examination Day reads 0.0% at
every rung, so a win-rate comparison between two tiers is 0.0 against 0.0,
and an assertion that cannot fail is not an assertion. NAP's guard reads
REACH instead, which is where its tiers act anyway. AoS can afford all three
columns and NEEDS all three: a published rung is the PRODUCT of the phases,
so a tier that made construction harder and the ending easier would net out
to nothing in the win column while having broken the rule in one phase.
  A FIXED SLACK CRIED WOLF ON THE FIRST RUN. At a flat 2.0 points the NAP
guard reported Nobulous Tier II reaching 54.0% against 49.3%, and the gap did
not reproduce - +2.0 at 2400 games on the same seed and -2.5 on another. The
band is computed from the sample now (`peg.noise_band`, shared because two
harnesses needed it and neither should own it), and `prove_tiers()` proves
BOTH EDGES in each file: inside the band must pass, outside must fail. The
limit is written down rather than hidden - at 600 games a cell the band is
8.7 points, so BAT's own historical +1.0 would pass. batrev.py's tiers() is a
HUMAN READING A TABLE, and a human who sees a consistent tilt across several
arms is doing something no per-cell test can do.
  AND THE TIERS DO NOT STACK, which the table says and no assertion could.
AoS reads I / II / III within 2 points of each other at Easy, Standard and
Hard - 63.2 / 62.2 / 63.9, then 43.7 / 41.2 / 43.2, then 25.3 / 25.6 / 25.1 -
over a dial that is CUMULATIVE by definition, each tier including the ones
before it. Tier II and Tier III between them add twelve cards and buy about
nothing for three rungs of four, because all three modules tax the SAME PHASE:
every Tier II Corrupted Limitation is allocation geometry across element
positions, and every Tier III Backdoor CLAIM CONDITION reads a Program run
element by element, so neither can act after construction. Only Tier I
crosses the boundary, and only through the Overheat ring - three of its six
Agendas reach the attrition finale untouched. That is
substitutes-not-complements at the level of a whole campaign axis.
  THE GUARD FOUND NO INVERSION AND THE TABLE FOUND THE COVERT CARD. A tier
standing BELOW its solo cell breaks no rule, so the assertion is silent and
right. KEEP A PRINTED ARM BESIDE EVERY ASSERTION.

AND `_book_check` HELD NO ASSEMBLY EFFECT AT ALL until that day, which is how
the duplicate survived. It read the missions and the six numbers - the parts
carrying NUMBERS - so the book's "does the same thing" and the card's
duplicated text agreed perfectly about a card that had been deleted. It now
asserts nine effects, nine names, nine texts and NO REPEATS, and was proved
to reject a duplicated text, a duplicated name and an effect the book never
mentions. A CHECK THAT READS ONLY THE NUMBERS CANNOT SEE A CARD LOSE ITS TEXT
TO ANOTHER CARD.

AND THE TWO CARRYOVERS WERE PRINTED AND UNIMPLEMENTED UNTIL 2027-01-01, in
both new finale models at once, and NOTHING IN THE REPOSITORY WAS RED. AoS's
`Root Access` prints "treat one failed element or mission as successful";
`aos.py` spends the charge at `deck == "Advanced"` and the attrition ending
runs no Advanced Program, so a Routine claimed in construction arrived at the
boundary held and sat there. NAP's four Devious Opportunities print
"Final Exam:" and are spent inside `nap.final_exam()`, which `napm.Day`
replaces WHOLESALE. In both cases the card was right, the ending really is
the one the card names, every registry agreed, and THE MODEL SIMPLY HAD NO
CODE. This is `reachable-not-just-registered` one layer down: the player can
reach the component and the MODEL cannot.
  AND `coverage.py` SAID BOTH WERE MODELLED, correctly, against real call
sites in a phase the table does not play. That is the hole that let it sit:
"write a coverage claim as a predicate that a NAME cannot satisfy" was
satisfied - these were call sites, not table entries - and the call sites
were IN THE WRONG GAME. Both predicates now ask the ending THE BUTTON DEALS,
and fall 6 to 2 and 5 to 4 when it stops reading the card. A CLAIM SATISFIED
IN THE WRONG PHASE IS THE SAME CLASS OF ERROR AS A CLAIM SATISFIED BY A NAME.
  NOTHING WAS REWORDED, which is the finding and the reason this was a model
fix rather than a reprint. NAP's nine papers ARE the twelve examinations -
same names, same restriction clauses, read live through `nap.EXAM_NEED` - so
"one exam's Target" is one paper's Target and "one exam's printed
restriction" is one paper's rule. `nap.ignore_worth()` was EXTRACTED rather
than copied, because the clauses are not the only thing with one owner: so is
the policy that reads them. Proved pure over all fifteen rules either
function can see.
  WHAT THEY ARE WORTH. Root Access is +1.4 / +1.1 / +5.3 / +5.3 of AoS FIN at
tier III and halves a finale's failed missions (0.20 to 0.07 at Easy, 0.58 to
0.33 at Nobulous); it arrives in 38-72% of finales and is SCARCEST WHERE IT IS
WORTH MOST, since claiming needs Optimal Implementation on two elements. NAP's
four are worth nothing at the printed REC - no rung wins there, so the win
column cannot move - and +2.7 / +1.7 / +2.0 / +2.7 at the live REC 12, which
is this file's own rule that a dial measured in a game nobody wins has not
been measured. Both arms were run at BOTH, and `unfin` falls at the printed
REC (1.54 to 1.50, 2.05 to 1.92), which is how a zero should be read: they
act, and the day is beyond them.
  AND HOLDING ROOT ACCESS IS THE WORSE POLICY, which is not obvious. `last`
keeps the charge for the failure that would end the game and therefore
usually never spends it at all - 0.01 to 0.06 a finale against `spend`'s 0.10
to 0.16 - because at the hard rungs the game ends some other way, the payload
or the grind, while the charge is being saved. `spend` buys a MISSION and the
win condition is every mission; `last` buys a life where lives are not the
binding constraint. The default is `spend`, which is `aos.py`'s own idiom for
this card and `spend_backdoor()`'s default: the rulebook teaches no policy
here, so the model follows the owner that already had one.
  ONE STREAM PER GAME, AND THAT IS WHAT MAKES EITHER ARM READABLE. Both files
play a cell off one Random, so a finale consuming a different amount of
randomness moves every LATER game's construction - the first `carry` arm read
REACH 61.7 / 64.3 / 64.7 across three settings of a dial that cannot touch
construction. Seeded per game, REACH (AoS) and `reach` (NAP) are identical
down every block BY CONSTRUCTION, which turns them into the control: the only
column left that can move is the one the dial owns.
  AND A NOTE WAS TURNED AROUND RATHER THAN DELETED. `aosatt.py`'s comment
above `tier_cells()` said "a tier's effect on the FIN column is expected to be
nil, and a FIN column that moves is either the player reallocating or a bug" -
a claim about a hole in the model wearing the clothes of a claim about the
cards. It now predicts that tier III and tier III ALONE lifts FIN, which is a
prediction that can fail. Tier III's dFIN went -1.0 / -2.0 / -5.7 / -20.7 to
+0.1 / +0.2 / +1.6 / -18.9, so the carryover recovers about a tenth of what
the Covert Sensor Array costs at Nobulous. No tier stands above its own solo
cell in either phase; the guard is still silent and still right.
  AND A HALF-CLAUSE IS INHERITED AND NAMED RATHER THAN FIXED QUIETLY. Raid
the Supply Cabinet printed a second half that returned a whole colour at once;
`nap.final_exam()` implements the first half only and the exam day implements
exactly what it does, so the second half was unmodelled in both and every NAP
figure here was measured that way. IT WAS RETIRED ON 2027-01-01 RATHER THAN
IMPLEMENTED, and naming it is what made that the easy call: a clause no figure
was ever measured through can be cut for free, and this one had ALSO become a
duplicate of the exam day's own step 2. Name the half-clause and the decision
about it gets made; leave it unnamed and it ships for another month.

AND TIER III ON THE ASSEMBLIES IS ANSWERED, 2027-01-01, AND THE ANSWER IS NO.
It was the strongest of the three re-cut proposals - by WHAT a tier touches
rather than by WHEN it acts - because since the cards went single-sided an
Assembly is THE ONLY OBJECT IN BOTH PHASES and the game already prints one
Tier III Assembly swap. `aosatt.py assembly` blanks each card's finale effect
and leaves its Build front alone, which is the CEILING of a swap: a
replacement whose effect is merely worse costs less. Blanking ALL NINE at
tier III reads +0.0 / -2.8 / -14.4 / -34.9 of FIN, so at EASY IT IS EXACTLY
NOTHING - 62.9% against 62.9% - and at Standard 1.1 points of win rate
against a 6.1-point band. A Tier III built on Assembly swaps adds nothing at
the two rungs where Tier II and Tier III already add nothing, which is the
complaint it was proposed to fix.
  AND IT GENERALISES PAST THE PROPOSAL. The channel's ceiling at each rung is
bounded by what the finale has left to lose: FIN is 99.2 / 98.0 / 86.4 / 43.6
at tier III, so NO FINALE-SIDE TIER CAN LADDER THIS GAME. Same root as
`stdfin` and `phases`, and not an argument about Assemblies. SO THE ASSEMBLIES
ARE THE RIGHT OBJECT AND THE FINALE EFFECT IS THE WRONG HALF OF THEM - the
other half is the Build front, and construction is 11 to 17 points TOO HARD at
every rung, so it cannot be made harder either. One phase with nothing left to
take away and one with no room to add.
  AND THE COVERT SENSOR ARRAY IS MEASURED AT LAST, which sharpens 2026-12-31
rather than repeating it. "Erase the Audit Trail" is worth -0.1 / -0.4 / -1.6
/ -2.3, the third cheapest effect in the game, against Early Warning's -15.6
at Nobulous. The card does not trade row control for a weaker kind of value;
it trades a 15.6-point effect for a 2.3-point one. NOTHING IS PLACED - it is a
printed card and a ruling - but a re-cut now has a price list to cut against.
  AND THE ROW-CONTROL EFFECTS ARE SUBSTITUTES. With the Sensor Array
displaced at tier III the LOAD FRAME becomes the dearest card in the game,
-19.3 at Nobulous against -12.3 at no tier, and the nine SUB-ADD: -34.9
together against -41.4 summed. A swap of several row effects compounds rather
than adds, so a design cut from the single-card column would over-charge
itself.
  AND A SWAP MAKES A PALETTE TIER-DEPENDENT IN BOTH DIRECTIONS, which this
arm got wrong ONCE IN EACH BLOCK before it was fixed. At no tier the Covert
card is not in the game; at tier III the standard Sensor Array is the card it
displaces. Blanking a card nobody holds reads +0.0 for a structural reason,
and the arm printed one such zero beside eight real ones at no tier and
another beside nine at tier III - the same lesson about reading a zero, twice,
in one harness, in opposite directions. THE `ALL` ROW WAS RIGHT THROUGHOUT,
because blanking a card nobody holds changes nothing, so no total was
corrupted and nothing went red. `pool()` derives the list from `aos.py`'s own
offer rule now instead of naming cards.
  AND WHAT IT WOULD HAVE COST TO BUILD WAS IN THE GUARDS, not in a guess:
every additional Tier III Assembly is another allowed look-alike pair in
`check_app_sync.py` - which pins `_dups == [("Covert Sensor Array", "Sensor
Array")]` and says any OTHER collision is a duplicate option - and another
`dropCard(asm, 'Assembly N')` by INDEX in `tts/lua.lua`. Both generalise
cleanly from the Covert card, a replacement being a forgery of the card it
displaces with the two never in one offer, so the design IS coherent. It is
coherent and worth nothing at half the ladder.

AND THE COVERT SENSOR ARRAY HAS AN IMPOSTER CLAUSE SINCE 2027-01-01, Jon's
call - AND THE BOOK HAD BEEN RIGHT ALL ALONG. `rules/nrj.html` lets a Tier III
AoS player retain "2 Routine / Covert Array", so this card could always reach
the Imposter scenario. FOUR OWNERS DISAGREED WITH IT AND NOTHING WAS RED: no
clause was printed on the card, `build_nrj.IMP` had no entry, so
`finale.CLAUSE_WORTH` had none either, and `finale.tier3_names()` builds the
AoS pool out of `BACKDOOR` ALONE - so the seventh card the rulebook names
could never be dealt into a Research Pool at all. Every check passed because
every check asked whether the six Routines agreed with EACH OTHER.
  THE CLAUSE IS THE THIRD MEMBER OF A TRIPLE THE RULES ALREADY HAD. A retained
card answers a just-deployed Exhibit OF ITS OWN DOMAIN; `Nobulous Owes You One`
licences its way past the DOMAIN and `Privilege Escalation` past the TIMING.
The third way that rule strands you is that the card is already GONE, and
nothing covered it - which is the same job this card does in AoS, where it is
the one effect of the nine that undoes a permanent loss. It reads "Return a
different card you have spent to your Research Pool. It no longer grants its
Imposter clause."
  NAMELESS IS OVERHEATED, and it needed no new state. `Card(game, value)` with
no name is what the `CLAUSES = False` control already builds, and
`CLAUSE_WORTH.get(name, _nil)` prices it at zero without being told - so the
value comes back and the text does not, which is the AoS face's own word for
what it gives back.
  AND "A DIFFERENT CARD" IS WHERE THE DECISION IS, which `audit.py` caught. The
first wording let the card return ITSELF - legal, since by the time the clause
resolves it is on the spent pile like any other - and it fired in 100% of the
sessions it was spent in. AN EFFECT THAT CAN NEVER BE DEAD IS A FLAT BONUS:
spend it, take it back, it is a card worth 4 and nothing was decided.
"A different" is `Controlled Failure`'s own word for the same exclusion, so it
is the set's vocabulary and not a new one. It STILL reads bit 100% and now for
the opposite reason - `CARD_PICK` "clause" scores it 0.0 with an empty pile, so
the POLICY waits for it to work. Both halves are asserted directly rather than
read off the firing rate, because one rate cannot tell those two apart.
  WHAT IT MEASURES, 2000 games a seed over 8 seeds. `COVERT_IN_POOL = False`
reproduces the published model EXACTLY - 48.99% against 48.99%, gap 0.00 -
which is what licenses the rest, and is why that dial acts in `research()`
where the Pool is DEALT and not in `tier3_names()`, which runs once at import.
A dial that only reads at import is a dial `run()` cannot set.

    the seventh card in the pool, net                +0.86
    forced into the hand, against the other six AoS clauses:
      Covert Sensor Array                            +4.37
      Resource Fork                                  +2.24
      Garbage Collection                             +0.67
      Root Access                                    +0.34
      Diagnostic Port                                -1.60
      Privilege Escalation                           -2.06
      Packet Sniffer                                 -2.23
    choosing which domain comes back                  +0.51

  IT IS THE STRONGEST CLAUSE IN THE SET BY A DISTANCE, and that is a design
question rather than a finding to tune away. The other seventeen span -2.23 to
+2.24 and this one is nearly double the best of them, because `CARD_VALUE` is 2
and returning a card is worth a whole second card - nothing else in the set buys
one. NOTHING IS PLACED: the card is printed as asked and the number is reported.
  AND +4.37 BESIDE +0.86 IS THE SHAPE OF THE ANSWER AND NOT TWO NUMBERS. Forced,
it is the best card in the game; dealt, it arrives 2/7 of the time in one game of
three, so the SET barely moves. A CLAUSE CAN BE TOO STRONG AS A CARD AND INVISIBLE
AS A LADDER, and only the forced arm can see the first.
  AND `coverage.py` WOULD HAVE READ 18 OF 18 FOR EVER. Its denominator was
`build_nrj.IMP`, so the nineteenth clause was never asked about - this file's own
name-counting lesson ONE LAYER OUT, since the count was derived honestly from a
set that was missing a card. `_imp_names()` reads both generators now, reports 19
of 19, and was PROVED to fall to 18 with `NOT PLAYED` when only the call site is
removed and the `CLAUSE_WORTH` entry is left standing - which is the whole point
of a predicate a name cannot satisfy.
  AND A PRINTED CARD CHANGED, so this one needs the whole chain: `build_aosfinale.py`,
then `deploy.py --prune --release`, then `build_mod.py --ref <sha> --install` AFTER
pushing, then `check_published.py`, then load it in TTS.

AND ALL SIX DEVIOUS OPPORTUNITIES WERE REVISED ON 2027-01-01, TEXT ONLY, Jon's
call. Every name, colour dot, Target and the four-bank/two-resolve split is
UNTOUCHED - the names key `finale.CLAUSE_WORTH` and `build_nrj.py`'s own `IMP`
table, the Targets hold Tier III at 81-88% of its own solo cell - and NO RULE
MOVED, because `rules/nrj.html` and `rules/nap.html` describe the MECHANIC and
neither quotes a card.
  THE CARDS NAMED A MOMENT THE RULEBOOK NO LONGER HAD. `rules/nap.html` was
rewritten around Final Examination Day on 2026-12-30 and says "strategy roll"
fourteen times and the cards' own word for it NOT ONCE - while the SAME CARDS'
Imposter clauses in `IMP` have used the book's word since they were written. One
face, two names for one kind of moment, which is the Master Adept hub's fault of
2026-12-30 in a second deck. Nothing in the generator reads two strings of one
face against each other.
  AND "REDUCE ITS TARGET" HAD LOST ITS ANTECEDENT. A roll has no Target in this
ending; examinations do, and one strategy roll allocates successes among THREE
of them. The card named a quantity that had stopped existing, and every check
passed, because no check compares a card's pronoun against the thing it points
at.
  THE ONE DESIGN CHANGE IS A KNOWLEDGE CLAUSE. All four exam coupons acted at
step 4 or later and this day is lost at STEP 3 - pay the whole row's knowledge
in full before a die is rolled, or forfeit at 1 Health each - with every death
an Evaluation and two thirds of them in the Morning, the period no recovery can
reach. Not one of the four could be spent on it. Nobulous Owes You One now can,
as an alternative to its target cut, with `NAPM_OWED` choosing.
  AND IT IS INERT IN THE SHIPPED EXAM, WHICH IS WHY IT WAS SAFE. `nap.py` has
no knowledge step, so the clause names nothing there. PROVED RATHER THAN
ARGUED: the same probe on HEAD's `nap.py` and the working copy reads Nobulous
none 21.79% / III 24.04% in BOTH, identical to the decimal over 2400 games a
cell, and the diff is twelve comment lines and no code. That is what protects
NAP's published Tier III, recorded as clearing its own solo cell by 0.2 points.
  THE REVISION IS VALUE-NEUTRAL TO WITHIN HALF A POINT: the four are worth
+3.3 / +2.0 / +1.7 / +2.7 at `NAPM_REC` 12 against +2.7 / +1.7 / +2.0 / +2.7
before it. READ THAT AS THE POINT. A text revision that moved the ladder would
have been a balance change wearing a rewrite's clothes.
  AND TWO OF ITS OWN NEW GUARDS CAUGHT THE WRITING OF THEM. The retired-phrase
ban fired twice on `build_nrj.py`'s new COMMENTS, which quoted the retired
wording verbatim to explain what had gone - this file's own `build.py` lesson
of 2026-12-30, earned again the same week - and then A THIRD TIME, when the
inertness guard read the word "knowledge" anywhere in `nap.py` and went red on
a comment added to `nap.py` saying the clause is inert there. It reads
`inspect.getsource(nap.Game.final_exam)` with comments stripped now. NAME THE
THING WITHOUT THE PUNCTUATION THAT MAKES IT A REGISTRATION, AND POINT A GUARD
AT THE CODE AND NOT THE FILE.
  AND A SWEEP MUST CARRY ITS DIAL THROUGH EVERY `configure()`. The two-arm
assertion set `NAPM_OWED` outside `_coup` and that helper's own `configure()`
put it straight back, so both arms read an identical (5, 13) and the dial
looked INERT when it was being overwritten. `aosrow.py`'s baseline inheritance
running the other way - there an arm that named nothing inherited the last
arm's dials, here an arm that named something had it taken away.
  AND THE HISTORICAL QUOTES WERE LEFT ALONE. `HANDOFF.md` and
`simulation/RESULTS.txt` quote the old text inside dated findings about a
defect since fixed, so the quotes are accurate AS HISTORY. Rewriting a dated
record to match today's card falsifies the record; the place for the new text
is the current section.
  AND THAT LOOSE END IS CLOSED, 2027-01-01 - THE GRID REPRODUCES AND THE
COMMENT DOES NOT. An ad-hoc probe had read NAP Nobulous Tier III at 24.04%
against a solo 21.79%, a tier ABOVE its own solo cell, where `napgrid.txt`
records 21.1% / 21.3%. `napgrid.cell()` IS THE MEAN OF THE SIX APPRENTICES and
the probe was PRODIGY ALONE at 2400 games, where `peg.noise_band` is 4.33
points. Re-run through that cell() - imported, not transcribed - the Nobulous
row reads 21.3 / 20.8 / 14.8 / 21.1, all four cells to the decimal. A PROBE
THAT MEASURES ONE APPRENTICE HAS NOT MEASURED A CELL.
  AND THE MARGIN IS WIDER THAN RECORDED. At 20,004 games an Apprentice on two
independent seeds - 120,024 a cell, band 1.50 - the mean reads -0.5 and -0.6
against the grid's -0.2, and NOT ONE of the six stands above its own solo cell
outside the band; Prodigy's own +1.6 at the grid's sample becomes -0.3 and
-0.8. Opportunist and Lab Rat sit fractionally above at BOTH seeds, inside the
band both times, which is the consistent small tilt a printed table can see and
no per-cell assertion can.
  WHAT WAS STALE WAS `simulation/nap.py`'s OWN COMMENT, which said "20.6
against a solo 21.8, so it clears its own solo cell by 1.2 points" - the
FINF-era row of 2026-11-30, still in `napgrid.txt` marked "FINF Reduce 1".
FINF left the game on 2026-12-10 and the comment quoted a pre-FINF pair as the
live margin, in the present tense, in the module the grid is measured from. A
FIGURE IN A COMMENT HAS NO DATE ON IT: a re-measure that moves a published row
has to go and find the prose that quotes it.
  AND THE PER-APPRENTICE AXIS UNDER A TIER WAS GUARDED BY NOTHING, which is
`aostech.py`'s situation in NAP and the reason that file exists:
`napm.tier_inversions` and `aosatt`'s guard both read a CELL, NAP's cell is the
six-Apprentice mean, and `napgrid.py`'s own per-Apprentice band check runs at
STANDARD with NO TIER. An Apprentice that really did invert passed everything.
`simulation/napapp.py` is that guard, written the same day - `python napapp.py
check`, Nobulous, 3000 games an Apprentice a tier, ~90 seconds, 0 failures.
  IT IS A RULE GUARD AND NOT AN ACCEPTED-STATE ONE, which is where it parts
company with `aostech.py`. That file pins a spread Jon BLESSED, at his figures,
because a spread is a design property somebody must rule on. An inversion is
not - `rules/nrj.html` says the tiers make the game harder - so there is no
figure to bless and the guard PINS NO MARGIN. Which Apprentice sits nearest the
line does not even reproduce: Slacker at +1.0 in the guard's own run, Prodigy at
+1.6 in the grid's, Opportunist and Lab Rat at 20,004. A pin on a figure that
moves between seeds is `peg.noise_band`'s own false-positive story again.
  AND IT SEEDS PER GAME where `nap.run` draws a whole cell from ONE Random -
which pairs the first game and nothing after it, since a tier consuming a
different amount of randomness moves every later game. So an Apprentice's four
tier columns are the SAME GAMES under different overlays. The figures match
`napgrid`'s in expectation and are not the same sequence, and the band stays
undiscounted because `peg.noise_band` says there is no general way to price the
pairing.
  WHAT IT CANNOT SEE is an inversion at Easy, Standard or Hard - it reads
Nobulous alone, where the margin is thin (about 0.5 against 12.6 / 8.8 / 7.2) -
and anything under about 3.9 points at its own sample. The full reading takes
the rungs as arguments. `simulation/napapp.txt` has the figures.

AND THE BOOK WAS STILL NAMING THE OLD BUTTON - "Press Start the Attrition
Finale" - an hour after that label stopped existing. `_book_check` is
positive-only and the phrase was in no list, so nothing said so. Same family
as the payload-stack leftover one paragraph up: when a label changes, grep
the prose for it.

AND THE FINALE REFUNDS HEALTH, which is the ladder-compressing shape this
repository already has a name for. Setup says "If your Health is below 3,
raise it to 3", so every Health cost construction charged - including the
ones NRJ's tiers charge - is wiped at the boundary. It sits oddly beside
v2's own claim that "overheating in construction is a real price now": what
carries forward is Program state and nothing else. `aosatt.py` can measure
it now - `python aosatt.py dials` has an HP-floor arm and a pool arm, since
the 17 dice come back at the boundary too - and NOBODY HAS SWEPT EITHER. A
refund that nothing has measured is still a refund.

AND IT IS MODELLED SINCE 2026-12-27 - `simulation/aosatt.py`, beside
`aos.py` and not a dial inside it, with `simulation/aosatt.txt` for the
figures. `aos.py` cannot represent this ending: dice do not deplete, there is
no REC, threats are cleared rather than delayed, Programs never reach the
finale, and the win condition is a failure allowance. So the model
SUBCLASSES `aos.Game` and overrides ONE method, `_finale_missions`, which
`play()` reaches at the construction boundary when `FINALE_MODE` is
"missions" - the one dial `play()` dispatches on and nothing else reads. That
keeps CONSTRUCTION the shipped phase rather than a copy of it, which matters
because the Assembly cards went single-sided with the shipped Build fronts,
and `aosatt.check()` proves it by running both classes on one seed and
asserting the same machine gets built.
  `build_aosfinale.py` STILL TYPES ITS NUMBERS, and that stays right: the
components shipped before the model, so the design document owns them and
`aosatt.check()` now compares all six against the generator's own constants,
the eight mission Targets against its table, and asserts nine distinct
effects. Two typed copies that nothing compares is how a component and its
model drift.

AND THE FIRST THING THE MODEL SAID WAS THAT THE BOOK'S ADVICE LOSES - SO THE
BOOK WAS CORRECTED AND RE-MEASURED, both on 2026-12-27. 24,000 games an arm,
all six technicians:

    PRINTED: corrected, flip 4          72.6 / 54.5 / 37.7 / 15.8   |off| 2.86
    the same book at flip 3             72.6 / 54.4 / 39.4 / 18.6   |off| 3.02
    the retired sidebar, flip 3         73.4 / 52.7 / 32.1 / 13.1   |off| 3.94

EACH LINE IS MEASURED AGAINST THE ONE BELOW IT. The advice was corrected and
then THREAT_FLIP went 3 to 4, both on 2026-12-27, and no arm crosses the two:
there is no corrected-book-at-the-old-price-with-the-old-advice cell because
nobody ever played that game.

The correction is worth 7.3 points at Hard and 5.5 at Nobulous, and it PUTS
THE PAYLOAD BACK: 6.9% of finales against 1.2%, while Health falls from
20.7% to 4.2%. What the old advice did was spend dice on the row, arrive at
every mission short and pay 1 HP from a floor of 3.
  AND THE WHOLE OF WHAT IS LEFT IS STANDARD, +6.3 - two thirds of the mean on
its own, against Easy +1.6, Hard +3.2 and Nobulous +0.9. One rung, not a
ladder, and it points at the Standard mix 1/4/5/0 that `aosshape.py` set for
SHAPE on 2026-11-30 THROUGH THE STAGES ENDING. A finale dial cannot reach it.
  READ |off| TO ABOUT HALF A POINT AND NO FINER: the same arm on the same
stream reads 3.02 over 1500 games a technician and 2.55 over the first 600 of
them.

The bar is 2.10, so ALL THREE arms fail it, and THE FLIP PRICE BOUGHT PACING
AND NOT A LADDER - 2.86 against 3.02 is inside the half a point |off| can be
read to, so treat the mean as unchanged. What it moved is the hard end and the
second loss condition: Hard +3.2 to +1.5, Nobulous +0.9 to -1.9 (the bottom
rung is now marginally HARDER than its peg), payload deaths 6.9% of finales to
10.3%, Health unmoved at 4.1%. STANDARD DID NOT MOVE AT ALL, +6.3 to +6.4, so
it is now the whole of the miss on its own. THE ARITHMETIC BEHIND THE CORRECTION IS
INDEPENDENT OF THE MEASUREMENT: two flips put two cards back and step 6
turns one straight to Imminent, so a two-flip turn is +1 card of runway for
a whole turn spent - break-even on time before the eight dice it costs. The
book's "Two or more is what moves the clock" was the wrong threshold; three
flips is the first turn that gains, and three flips is 9 successes.
  THE SIDEBAR IS FIXED, SAME DAY, on Jon's word - the sentence and not step
6. `aos.html` teaches the three-flip threshold now and tells the player to
SPEND the payload rather than hold the row; `build_aosfinale.py` pins that
sentence to 3 x `THREAT_FLIP` and `aosatt.check()` bans "treads water",
"Two or more is what moves the clock" and "turns of runway" outright, since
a positive phrase check cannot see a leftover. THE MODEL'S DEFAULT PLAYER
FOLLOWS THE CORRECTED BOOK, and that is the rule and not a preference: the
headline figure of a game is the game as its own rulebook teaches it, so the
default moved because the BOOK moved. Re-defaulting to the better arm instead
would have taken |off| from 3.94 to 2.81 without changing one card, which is
clearing a check by tuning the player.
  AND THE BOOK'S ARITHMETIC WAS WRONG TWO PARAGRAPHS DOWN. "The first cycle
is seven turns of runway and the last is four" confuses a cycle with the
whole row: at Standard the first cycle is THREE turns, the last is one, and
seven is the total. `aosatt.turns_before_loss()` derives the row - 10 / 7 /
5 / 4 - from the ratchet, the payload depth and the rung's Approaching
count, and `check()` holds the book to it. Both guards were PROVED to reject
a regression rather than assumed to, which is this repository's own standard
for a retied check.
  AND THE ROW IS NOT DECORATION - THE ADVICE KILLS IT. Under the sidebar the
payload takes 0.5% of finales and Health 21.0%; under either sane policy the
payload takes 5.8 to 10.1% and Health 3.6 to 5.4%. Defending the row trades
a payload death for a Health death at about four to one against, because a
stack of three payload cards is three advances THE GAME ALLOWS YOU TO SPEND
and buying one back early buys a card you were never going to need.
  SO THE DEFAULT PLAYER STILL FOLLOWS THE BOOK, deliberately. Making
`ATT_THREAT_WHEN = "last"` the default would take |off| from 3.89 to 2.81
without changing one card, which is clearing a check by tuning the player.
The headline figure of a game is the game as its own rulebook teaches it,
and the gap is the finding.

AND WHAT IS ACTUALLY OUT OF BAND IS ONE RUNG, which the flip price confirmed
from the other side: at the printed 4 the other three rungs read +1.6, +1.5
and -1.9 and Standard reads +6.4, so a change that moved the hard end by 2 to 3
points left Standard exactly where it was. Under the best policy found at the
retired price Easy, Hard and Nobulous landed at +1.7, +2.8 and +0.7 - inside
the bar - and STANDARD WAS +6.0.

AND STANDARD IS THE FINALE AND NOT THE MIX, measured 2026-12-27 by
`aosatt.py phases`, which is the FIRST THING IN THIS REPOSITORY TO CHECK THE
RULE OF 2026-12-17 - both phases about as hard, each near sqrt(the rung),
because a published rung is the PRODUCT of the two. Every AoS harness before
it reported the product. 800 games a technician a rung, both endings through
ONE probe (`hasattr(g, "_finale_cat")`, which `aos.play()` sets after the
build check and before it dispatches on `FINALE_MODE`):

    stages, the ending the peg was placed through
    rung       peg    want   REACH    FIN   product  balance
    Easy      71.0   84.3    73.4   89.4     65.6     +15.9
    Standard  48.1   69.4    57.0   87.5     49.8     +30.5
    Hard      36.2   60.2    43.5   86.2     37.5     +42.7
    Nobulous  17.7   42.1    29.2   83.9     24.5     +54.8

    attrition at the printed flip 4
    Easy      71.0   84.3    73.2   99.2     72.6     +26.0
    Standard  48.1   69.4    55.6   97.4     54.1     +41.8
    Hard      36.2   60.2    42.8   87.1     37.3     +44.3
    Nobulous  17.7   42.1    27.9   55.6     15.5     +27.7

THE STAGES COLUMN REPRODUCES THE PUBLISHED LADDER - 65.6 / 49.8 / 37.5 / 24.5
against 66.3 / 49.8 / 38.2 / 24.3, within 0.7 - which is the control that
licenses the rest. REACH is the same under both endings to within 1.5 points,
which is the second: construction IS the same phase, so FIN is the only thing
that moved.
  SO STANDARD'S +6.4 IS ARITHMETIC. The peg was placed through an 87.5%
finale and this one is 97.4%: 57.0 x 0.875 = 49.9 and 55.6 x 0.974 = 54.2.
  AND THE STAGES FINALE WAS NOT A LADDER AT ALL - 89.4 / 87.5 / 86.2 / 83.9,
a 5.5-point spread, a flat tax rather than a second phase. The attrition
finale IS one, 99.2 / 97.4 / 87.1 / 55.6 over 43.6 points, but it only grows
teeth at the BOTTOM TWO RUNGS and at the top two it is EASIER than what it
replaced. That is the trade the rework made and nothing could see it while
every harness reported the product.
  AND THE RECORDED FIGURE DOES NOT REPRODUCE: `aos.py:367` says the stages
finale was won by "94%" of the games reaching it and the live model says
84-89%. The model reproduces the published ladder; the comment does not
reproduce. Read the model.
  AND CONSTRUCTION IS 11 TO 17 POINTS TOO HARD AT EVERY RUNG UNDER BOTH
ENDINGS - REACH 73 / 57 / 43 / 28 against a wanted 84 / 69 / 60 / 42 - so the
rule has never been satisfied anywhere on this ladder, and the fix direction
is the OPPOSITE of the one a peg miss suggests.

AND THE MIX CAN LAND THE PEG, AND SHOULD NOT. `aosatt.py stdmix` over twenty
cells: FIN sits at 95.5 to 98.4% across ALL of them, over a range that moves
the product by 26 points, so THE MIX CANNOT TOUCH THE FINALE - at Standard the
product is construction's figure. 0/5/3/2 reads -2.8 and 1/3/4/2 -3.4, and
both put VOLATILE INTO STANDARD where this ladder has never dealt it;
0/2/8/0 reads +1.4 without Volatile and is eight Unstable Programs out of ten.
EVERY LANDING CELL MAKES THE BALANCE WORSE, by 3 to 8 points, because the only
phase a mix moves is the one already too hard. And the hardness ordering is
not the obvious one: Unstable drives it and SPECIALIZED SOFTENS (0/6/4/0 reads
+8.6, easier than shipped, on two more Specialized), because Specialized is
the colour carrier and buys fewer re-deals.

AND THE FINALE'S OWN DIALS ARE EXHAUSTED AT STANDARD. `aosatt.py stdfin`: the
rung has exactly two and BOTH ARE PRINTED - the mission count ("three at Easy,
six at Nobulous", 3/4/5/6 of eight printed missions) and how many threats
start Approaching (4/3/2/1). 7 missions lands at +0.2 AND halves the phase gap
to +25.8, 1 Approaching lands at +0.8 at +32.3 - the finale lever moves BOTH,
which is the shape of the right answer - and NEITHER IS PLACEABLE: 7 at
Standard is more than Hard's 5 and Nobulous's 6, and 1 sets Standard equal to
Nobulous. The free values do nothing (5 missions is 0.7 points; 2 Approaching
makes it easier).
  BECAUSE AT STANDARD NONE OF THE FINALE'S THREE LOSS PRESSURES REACHES THE
RUNG: 0.00 threat turns a finale and a payload killing 0.0% of games at Easy
AND Standard, with Health taking 2.5%. What is left is the mission count, and
it has to pass Nobulous's before it bites.
  AND THE DIAL IS SET AGAINST THE PHASE'S OWN LENGTH. A Standard finale runs
4.2 turns and starts with 3 Approaching, so the first advance cannot arrive
before turn 3 and the stack absorbs three: a game that short can NEVER spend
the payload. `ATT_APPROACH` runs 4 at Easy down to 1 at Nobulous - THE MOST
RUNWAY WHERE THE FINALE IS SHORTEST - so the easy rungs are precisely the ones
guaranteed never to meet the mechanism. That is the thing to change, and it is
a rulebook line and five cards' worth of setup text, not a dial. NOTHING IS
PLACED: this is a diagnosis. That points at the Standard mix, 1/4/5/0, which
`aosshape.py` moved for SHAPE on 2026-11-30 THROUGH THE STAGES ENDING, and
not at any finale dial. Read the printed arm's -3.4 and -4.5 at the hard end
as the advice and not the game.

AND HALF THE GAME IS STILL CONSTRUCTION: 50.2% of games reach the finale at
all, by rung 74.1 / 53.9 / 44.0 / 27.2. A finale dial moves at most half of
each figure.

AND THE EMPTY-STACK ENDGAME IS NOT A DEAD END, though this file said it was
for about an hour on 2026-12-27. The claim was that once the last payload card
is discarded the row stands at its floor of 1, so every turn not spent on the
row advances a payload with nothing to discard and NO FURTHER MISSION CAN EVER
BE ATTEMPTED - making the third advance the real deadline. `aosatt.py dead`
counts it: Hard completes 1.17 missions after the stack empties against 0.11
skip-Advances, and 72.0% of the finales that reach the state go on to WIN, so
the completions are not being bought by Momentum or the Hard Shoulder.
  THE STEP THAT WAS WRONG IS "ONE FLIP". A survival turn aims at 3 successes,
commits 4 dice worth 1.167 each and KEEPS EVERY HIT, so it expects 4.67 and
reaches 6 often enough to flip TWO cards - which leaves the row a card up and
buys a turn to work in. The arithmetic of a single flip was right; the
inference assumed the policy buys exactly what it aims at. READ WHAT A POLICY
DOES, NOT WHAT IT AIMS AT.
  AND THE SAME MISTAKE MIS-READ A ZERO AS EVIDENCE. The survival-flip dial is
inert - 1, 2 and 3 read 72.5 / 53.6 / 39.2 / 17.9, 72.5 / 53.7 / 38.6 / 17.7
and 72.5 / 53.6 / 38.9 / 18.3 - and that was reported as CONFIRMING the dead
end, since a second flip would buy a working turn if progress were possible.
It is inert for the opposite reason: the policy already overshoots. Same zero,
wrong reason, offered as proof.

AND WHAT IS LEFT OF IT IS PACING, WHICH IS A REAL AND OPEN PROBLEM.
`aosatt.py pace`, 500 games a technician: a finale runs 3.12 / 4.21 / 6.61 /
20.53 turns, of which 0.00 / 0.01 / 1.73 / 15.79 come after the stack empties
- 76.9% of a NOBULOUS finale - and 96% OF THOSE TURNS HAVE NO DECISION IN
THEM, the row at its floor of 1 meaning a mission turn loses outright. The
bottom rung plays a finale five times the length of Standard's whose last
three quarters are forced.
  AND IT IS AN EQUILIBRIUM, NOT EXHAUSTION. A survival turn commits 4 dice and
step 5 recovers REC = 3, which predicts 1 net die a turn; Nobulous loses 0.20,
because `take()` commits only what the pool holds, so a thinning pool thins the
commitment while recovery stays flat and the two MEET. The price is why that is
survivable: a flip costs 3 successes and the four weakest dice in the game are
worth 3.33, so treading water is affordable at ANY pool size down to four dice.
The margin is a third of a success.
  THE DESIGN READING IS A MISSING CLOCK. v1 of the attrition design ended a
game on an empty pool and called REC "enough to cover holding threat and no
more", which is exactly what REC does FOR EVER; v2 removed that loss condition
on the good grounds that no 20 Strong game ends on an empty pool, and NOTHING
TOOK ITS PLACE. The payload was the clock and it is spent by definition before
the grind begins; treading water costs no Health.

AND FOUR OF FIVE CANDIDATE CLOCKS FAILED AND THE FIFTH SHIPPED. `aosatt.py
grind` at 400 games a technician, `after`/`forced` at Nobulous, measured at
the retired price (so the first line is flip 3 and reads 2.58, not 2.86):

    printed               72.1 / 53.5 / 39.7 / 17.3  2.58   7.5%  16.42  96.1%
    REC 2 (whole finale)  70.1 / 48.7 / 31.0 /  8.8  3.90  13.0%   8.31  97.3%
    REC 1 (whole finale)  65.2 / 36.5 / 18.1 /  3.8 12.35  14.0%   1.43  94.4%
    full row costs 1 HP   72.1 / 53.5 / 42.2 / 20.1  3.72   0.0%  14.90  95.6%
    flip costs 4          72.1 / 53.3 / 37.0 / 15.0  2.45  10.6%  10.95  98.0%
    flip costs 5          72.1 / 53.4 / 37.4 / 13.8  2.86  11.8%   5.85  99.1%

REC is a whole-finale dial answering a last-act problem - REC 2 halves the
grind for 8.5 points at Nobulous, REC 1 ends it and takes the game. THE HEALTH
ARM DELETES THE PAYLOAD, the ratchet floor for the third time: 0.0% against
7.5% while Health deaths hold at 4.1%, and it barely shortens the grind.

SO JON TOOK FLIP 4 ON 2026-12-27, and it is a PRINTED NUMBER: the five
`AoSF_Threats` cards, `rules/aos.html` and `simulation/aosatt.py` all carry 4
now, so `aosatt.py grind`'s "printed" line IS flip 4 and 3 is the retired arm.
Measured at 800 games a technician, the Nobulous last act falls from 15.79
turns to 11.78 and from 76.9% of the finale to 71.2%, and the payload gets
STRONGER. A quarter shorter, and the question of whether the phase TERMINATES
is closed: four yellows make 3.33 and can no longer pay.
  BUT `forced` NEVER MOVED - 96.1 / 98.0 / 99.1% as the price rises in that
sweep, and 98.3% at the shipped 4. Every arm changes how LONG the last act is
and none puts a decision in it, because what makes those turns forced is the
ratchet floor and lifting that deletes the payload. SHORTER TEDIUM IS NOT
PLAY, so 11.78 forced turns at Nobulous is still table time nobody has
defended, and the remaining move is structural - something other than the row
for a last-act turn to do.
  AND THE PRICE WAS COUPLED TO THE BOOK, which is why this was a reprint and
not a dial. `THREAT_FLIP` is on five cards and `rules/aos.html`'s sidebar
DERIVES its threshold from it, so the sentence reads 12 successes now. THE
THRESHOLD ITSELF DID NOT MOVE - which flip count gains time is arithmetic
about the RATCHET, n flips against one Advance leaving n-1 cards, and that
holds at any price - so only the number changed, plus a clause saying a pool
that can no longer raise four is out of road. `build_aosfinale.py` pins both
sentences BOTH WAYS now: it asserts the book states the price and the
threshold, AND it reads the number back out of each sentence and compares it,
because a positive phrase check cannot see the sidebar left saying 9 beside a
new 12. All three regressions were proved rejected rather than assumed to be.

AND THE RATCHET FLOOR ITSELF DELETES THE FEATURE, which is why it is not the
answer to the above: it is "never fewer than 1", and at floor 2 the row stops
filling, so the payload kills 0.3% of games against 7.3% and |off| goes from
2.46 to 4.34 (500 games a technician). It moves Hard and Nobulous alone, so it
widens the ladder at the bottom. The printed 1 is right and the ugly coupling
is the whole mechanism - `FINALE_ROW_GAPS` over again.

AND THE ROW IS INERT AT THE TOP OF THE LADDER, under the corrected book as
under the old: 0.00 threat turns a finale at Easy AND at Standard, and a
payload that kills nobody at either. Five threat cards, the ratchet, the
stack, the three Assembly effects that turn cards and two of the eight
mission clauses are components those two rungs never use. The correction did
not make the row matter there - it stopped the player wasting dice on
something that never did.

AND THE PROGRAM IS THE MISSION, not "about a third" of it. v2 says "dice pay
roughly two thirds of a typical mission and a Program the other third";
taking the Programs away reads 56.0 / 13.5 / 1.1 / 0.1. The Assembly effects
carry the HARD END and only the hard end, -15.6 and -13.7 at Hard and
Nobulous against -0.7 and +1.2 at Easy and Standard.
  AND THE BOOK PRINTED THAT WRONG CLAIM UNTIL 2026-12-30, in as many words,
as the opening line of "Attempting a mission" - so the one sentence telling a
player what a Program is worth told them it was a third. It is gone; what is
left is the rule it was wrapped around, "Spending a Program is optional". A
MEASURED-FALSE SENTENCE IN A RULEBOOK IS WORSE THAN NO SENTENCE, and nothing
could have caught this one: every check on that book asks whether it agrees
with the CARDS, and no card prices a Program against a mission.

AND TWO POLICY BUGS CAME OUT OF ITS OWN CHECKS, both the shapes this file
already names. The Long Haul set itself aside FOR EVER once it was the last
mission - 137 finales of 256 ended in no state at all, neither won nor lost -
because "attempt it after all other missions" is the half of the clause that
makes it finite. And the first policy GROUND THE ROW for ever: it committed
whenever time was short, bought one flip with a thin pool, Advance took it
straight back, and time was short again. 22.7 threat turns a finale at Hard
and 41.2 at Nobulous against 3.9 at Standard - a figure that grows without
bound as the rung gets harder is a policy that cannot act, not a game that
is hard, which is "triage never runs" from the other side.

THE REWORKED FINALE WAS PLAYABLE AS A DRAFT KIT, and it was deliberately
NOT in the shipped registry. `generator/build_aosdraft.py` renders five
`AoSD_*` decks - the mission deck, the standing threats, their damage chits,
the payload track and the reference cards - which the shipped game has none
of, plus `generator/out/AoSD_Kit_PnP.pdf` and `rules/AoS_FINALE_DRAFT_KIT.md`.
It touches no shipped deck, rule or mix, so `rules/aos.html` still describes
the stages finale its Program mix was calibrated for, and the gate above is
untouched. The finale can be played with the cards in the box because it
resolves the Assembly BACKS, which no part of the rework changes.

AND IT HAS A RULEBOOK SINCE 2026-12-24 - `rules/aos_finale_draft.html` ->
`rules/AoS_Finale_Draft_Kit.pdf`, three pages, which is the book to play
from and the thing to hand anyone who has pressed the button. It shipped
for a day without one, and the report was "it is unclear how the finale
works". SAME FAMILY AS THE MISSING BUTTON, one step on: the kit was
reachable and not legible. Every check asks whether the owners agree about
a component, and `test_setup.py` now asks whether a player can reach it -
none asks whether a player can be TOLD WHAT TO DO WITH IT, and a component
nobody can play reads as a broken component however correct it is.
`rules/AoS_FINALE_DRAFT_KIT.md` is the argument and what is open; the book
is the procedure, and setup and the turn live in ONE of them.

AND THE OVERHEAT CARDS ARE IN THE MISSION DECK, not a deck of their own.
The Overheat count is the only thing the finale knows about how
construction went - `self.overheat_cards`, +1 to the next Target capped at
+2 - and for its first days every owner printed the rule and NO CARD
EXISTED. The book told players to use a Program card turned to its
Overheated face, which cannot work: a Program card's other face is
Regulated, not `CardBack_AoSD_Mission`, so it is plainly visible in a
face-down deck and the whole mechanic is WHEN one surfaces. Six are
printed since 2026-12-24, rendered into `AoSD_Missions` AFTER the eight
missions, so the sheet is one deck with one back.

SIX IS A CAP AND THEREFORE A RULE. What a game earns is unbounded
(`OVERHEAT_SUPPLY = -1`); measured over 1500 games a rung, the worst
finale carried 14 at Standard and 26 at Hard, against means of 0.35 /
0.77 / 1.21 / 1.63 and 62-87% of finales carrying none. Six covers 97.2 /
94.1 / 89.3%. "One per Overheated Program, to a maximum of six" binds in
about the heaviest tenth of games - which are the games where a bad
construction phase is meant to make a hard ending, so the cap may be
exactly backwards. Nothing has measured it.

AND A DECK OF TWO KINDS NAMES ITS OWN CARDS. `build_mod.py` nicknames a
deck's cards `'<card> N'` positionally, so an Overheat card was
`Mission 9`; `tts/decks.py` now carries a `names` list for
`AoSD_Missions`, `build_mod.py` publishes `DRAFT_OVERHEAT` out of it, and
`startDraftFinale` drops those cards home by iterating that list, because
a cold start uses none and the script cannot see how construction went.
THREE THINGS FOLLOW, each a real hole before it was plugged: a `names`
list must be exactly `count` long or `build_mod.py` refuses; every base
name in it needs a `HOME` entry, because `homeBox` strips the trailing
number and `putHome` then does NOTHING AT ALL, silently, for a card with
no box; and the Lua must iterate the published list and not a typed 6, or
it is the `RULES_NICK` tuple again. `test_setup.py` asserts the deal
leaves eight cards and that six went home; `check_app_sync.py` holds the
four owners together and IMPORTS `tts/decks.py` to do it - the one module
exempt from this file's walk-don't-import rule, because it renders
nothing.

AND THE FINALE'S DICE POOL IS NOT A RESOURCE at the printed numbers, so do
not tune it as one. A threat activation exhausts `FINALE_THREAT_BITE` = 1
and step 8 recovers `FINALE_THREAT_RECOVERY` = 2, against 0.81 activations
in a WHOLE finale: the low-water mark averages 16.01 of 17 and 42% of
finales never lose a die. Measured 2026-12-24, recovery 2 and recovery 0
give THE SAME 565 wins of 1200 on identical seeds - not a small difference,
the same games. The pool IS reachable (bite 3 with no recovery is -5.1
points), it is simply never reached. What binds the allocation is 17 dice
against an 18-22 capacity, which is a constraint on WHERE dice go and never
on how many you hold. Nor does construction hand the pool back: the finale
carries `self.available` over, and it is the full 17 in 82-88% of entries
at every rung because an element returns its dice when it resolves.

AND THE THREAT ROW IS MODELLED, DEFAULTED OFF. `FINALE_THREAT_MODE = "row"`
in `simulation/aos.py` is Jon's 2026-12-24 alternative to the kit's threat
queue: every threat on the table at setup, resolved left to right at 3
successes each, one card flipping at the end of each turn, and a row gone
entirely to its flipped side advancing the payload, adding a card and
turning back. `simulation/aosrow.py` is its harness. The whole of steps 1
and 2 is GUARDED rather than rewritten, so the default "queue" reproduces
the shipped figures exactly - the reference cell above reads 279, and all
four rungs are identical to the commit before on 4800 games. NOTHING IS
PRINTED FROM IT. The kit still deals four queue threats, and no rule, card
or mix moved.

AND THE ROW SIZE IS NOT A DIFFICULTY DIAL, which is what the model was
written to find out. Rows of 2 to 8 cards move the rate at which the line
empties the row from 85% to 40% - the subgame plainly getting harder - and
the whole-game win rate NOT AT ALL: 43.9 / 41.8 / 43.0 / 43.2 / 41.7 /
42.0 / 42.9%, no trend over a dial that quadrupled the work. The player
reallocates. Payload deaths hold at 8-11% while mission deaths climb from
14.8 to 17.3%, so the two loss conditions trade and the total stands
still. THE REALLOCATION IS DIRECTLY VISIBLE and not an inference: the
write-off rate per finale runs 0.45 / 0.64 / 0.71 / 0.75 at rows of 2 / 4
/ 6 / 8 against the queue's 0.43, so the player is buying the line with
missions they abandon on purpose. The row really is outrunning the line -
the share of turns where more successes would have cleared it goes 32% to
81% over that same range - and the GAME does not notice. What does move it is the TRACK LENGTH: 24.7 / 35.7 / 43.0 / 46.5%
at 2 / 3 / 4 / 5 steps, about seven points a step. A standalone sketch of
the subgame alone had predicted 62 / 53 / 42 / 33% from the row size, and
it was measuring a player who could not respond.

AND WHAT IT IS INSTEAD IS A LADDER-COMPRESSING COST. Across all four rungs
the row is flat in its own size and uniformly WORSE than the queue, by an
amount that shrinks as the game gets harder: Easy 71.0 against 64.5-65.5,
Standard 47.1 against 41.7-43.2, Hard 37.1 against 33.4-34.1, Nobulous
14.5 against 12.7-13.4 - so -5.9 / -4.7 / -3.4 / -1.4 points, and the
ladder narrows from 56.5 points to 52.4. A Nobulous player is already
losing to the missions and barely notices another burden; an Easy player
had slack and the row eats it. That is the refund shape again from the
other side.

AND THE LEVER IS THE CLEAR COST, NOT THE TRACK, which reverses what this
file said when the track sweep was read at Standard alone. Lengthening the
track does lift the row to the peg - 24.7 / 35.7 / 43.0 / 46.5 / 48.2 /
48.5% at 2 / 3 / 4 / 5 / 6 / 7 steps - but it SATURATES, and it saturates
by turning the payload off: at track 6 the payload kills 0.2% of games
against the printed queue's 4.2%, so the second loss condition stops being
one. `FINALE_ROW_ADD` is inert too (44.0 / 43.0 / 43.9 at 0 / 1 / 2 cards a
cycle). THE COST IS THE SAME AXIS TRAVERSED THE OTHER WAY - at track 6
every clear cost reads about 48%, and at track 4 the cost moves the game
45.9 / 43.0 / 39.6% at 2 / 3 / 4 - which is the substitutes lesson, not two
dials.

SO THE CELL THAT PASSES IS ROW 4, TRACK 4, CLEAR 2: 70.3 / 45.9 / 36.8 /
14.2, mean |off| 1.75 against the 2.1 bar, with the payload still killing
3.8% of games against the queue's 4.2%. **In band AND alive**, at the
PRINTED track, with no Program mix re-cut. It also simplifies the
components rather than complicating them - a card can hold only 1 damage
at cost 2, so the two-faced chit becomes a plain marker. Read it as a
candidate and not a placement: five arms pass the bar at 1.57 to 1.82 and
1500 games cannot resolve that spread, so placing needs peg.py's own
sample. The queue still wins on level (1.25), so nothing here argues the
row is better calibrated - only that it can be made to fit. The case for
the row is that the line always has a target and the commit decision is
continuous; it is not a ladder argument.

AND THE NO-THREAT CEILING IS 50.7%, pinned directly with a row of zero
cards, which is what makes the track reading legible. At track 6 the row
still costs 2.4 points - mission deaths 15.7% against 11.7% - so a long
track does not make the threats decoration, it turns them from a LOSS
CONDITION into a pure tax on the line. The track length is the dial that
chooses which of those two the threats are. (The payload still advances
0.50 steps a game with no threats at all, from the reroute clause, so it
is not purely threat-driven even then.)

AND A THIRD FINALE IS WRITTEN DOWN, IMPLEMENTED BY NOTHING - AND REVISED
THE SAME DAY, so read the V2 paragraph below before acting on any of it.
`rules/AoS_FINALE_ATTRITION.md`, Jon's design of 2026-12-26: dice DEPLETE
(20 Strong's own premise, which both existing finales had stopped
honouring - 42% of finales never lose a die), REC returns a fixed number
each turn and is meant to cover holding threat and no more, so all real
progress is net depletion. Threats become a five-card timer that can only
be delayed, never cleared, with the rung setting how many start Approaching
and a ratchet that takes one away each cycle, floored at 1. Programs carry
into the finale with TWO uses - Regulated at full value, Overheated at -1,
then gone - so overheating in construction costs half a Program where today
it nudges a Target by +1. Winning means completing EVERY mission before the
payload or the dice run out; the failure allowance goes.

NOTHING IMPLEMENTS ANY OF IT. No card, rule, deck, mix or model, and
`aos.py` cannot represent it as dials: dice do not deplete, there is no
REC, threats are cleared rather than delayed, and Programs do not reach the
finale at all. It is a new model beside `aos.py`, not a guard inside
`_finale_*`. The draft kit is UNAFFECTED and stays as it is. The two
designs disagree about the win condition, about what dice are and about
what construction hands forward, so a change to either must say which one
it is changing. THE DOCUMENT CARRIES NO MEASURED FIGURE, deliberately:
every number in it is arithmetic from its own rules or unset, and the four
it most needs - REC, the flip price, starting dice and the element-to-
mission mapping - are all unset. Its own "what to measure first" list is
the place to start, and the flip price is the one that decides whether the
ladder still has a top end.

AND ITS V2 RETIRES THE PREMISE THE PARAGRAPH ABOVE IS BUILT ON.
`rules/AoS_FINALE_ATTRITION_V2.md` is where that design currently stands,
from a later conversation the same day; v1 is the argument behind it and is
superseded wherever the two disagree. THE DICE LOSS CONDITION IS GONE - an
empty pool passes the turn, and Health is the second loss condition instead,
1 HP a failed mission - because the core rulebook, Solar Sentinels, Too Many
Bones and Tanglewoods Red all state ONE general loss, Health below 1, and
none of them makes an empty pool one. So the thing v1 opens by calling
"20 Strong's own premise" is not how 20 Strong actually ends a game, and
depletion still bites, through failed missions rather than a pool check.
Mission count is the RUNG's, 3 to 6, and no longer tied to the advanced
element count; a Program pays 3 Regulated and 2 Overheated and is OPTIONAL,
so running out of Programs is expensive rather than fatal; and the
Assemblies go SINGLE-SIDED with the effect printed on the face, three of
eight asking a third Program. That last one reverses the 2026-12-09 removal
of three-slot fronts, and v2 says so itself, noting that
`restore_big_fronts()` measured REPEATED-colour third slots and its figures
therefore do not transfer - so it is re-opened, not re-settled, and
`aosbuild.py` owns the sweep. V2 also STOPS BEING SHAREABLE: it replaces the
advanced Assembly backs and the six Overheat cards, where the draft kit was
built to touch nothing, so the shipped stages finale cannot use these cards
and the kit is NOT a migration path. Every item in it is marked [DECIDED] or
[PROPOSED], which is better provenance than v1 carries, and its "worth N
dice" figures are arithmetic at 0.77 successes a die, not measurements.

AND `generator/build_aosfinale.py` RENDERS IT, INTO NO REGISTRY. It builds
`AoSF_Assemblies`, `AoSF_CovertAssembly` and `AoSF_Missions` - 8, 1 and 8
faces - and holds its OWN card table on purpose, because `aos.ASSEMBLIES`
still carries the backs the shipped finale resolves and `check_app_sync.py`
reads it. It appears in no `pack.GAMES`, no `tts/decks.py`, no manifest and
no mix, which is why every check passes without knowing it exists. RENDER IT
TO `NOBULOUS_CARD_OUT` WHILE IT IS A DRAFT: `deploy.py` promotes whatever it
finds in `generator/out/` by `os.listdir`, so rendering these decks into the
normal place puts them in the shipping trees on the next run, and the
paragraph above about `--prune` says how hard that is to take back. It has
no `verify()` of its own; the faces were read back by hand on 2026-12-26 and
each card's words were on its own page, but the next edit to those strings
has nothing guarding it, and these cards carry more prose per face than the
kit's did.

THE SET PRINTS CARDS, THE 20 DICE AND THE DIAL CHIP - NOTHING ELSE. Jon
set that on 2026-12-24 and the shipped games already held to it: aos.html's
"overheat marker" is the RING PRINTED ON THE PROGRAM, not a component. The
AoS draft kit was the only thing in the repository that broke it, in two
ways, and BOTH WERE IN ITS OWN RULEBOOK rather than hidden - the components
table listed "Double-sided chits, 1 / 2", and the open-questions list said
in as many words "the payload marker is any token. A proper component has
not been designed." A kit can be correct in every owner, pass every check,
and still ask the player for something the set does not make.

SO THE DAMAGE STATE WENT, NOT THE CHIT. A threat held 0, 1 or 2 of a
3-point clear - three states, and the card's two faces are already the
fuse, so a rotation gives one more bit and not two. `FINALE_THREAT_CHIP`
is False in `aosdeck.configure()` now: 3 damage clears a threat and the
three must ARRIVE IN ONE TURN, otherwise none of it sticks. Measured over
four rungs before it was taken (`simulation/aosrow.txt`): 69.9 / 46.3 /
36.0 / 14.1, mean |off| 1.67 against the 2.1 bar where the carrying
version read 1.25 - 0.42 of level, still passing - and THE PAYLOAD BITES
HARDER for it, killing 6.0% of games against 4.2%. The other way to retire
the chit, keeping carried damage and cutting the clear to 2 so one point
is a single bit, is worse at both: 1.75 and 1.9%. IT DOES STILL HOLD A
DECISION, measured the same day in `simulation/aosline.py` - see the
paragraph below, because a level figure cannot answer that question.

AND A LEVEL FIGURE CANNOT TELL YOU A DECISION IS STILL THERE. "Is it still
a choice?" is not "is it still as hard?", and the AoS kit needed both
answered about the same rule. What prices a decision is the gap between
playing it well and NOT PLAYING IT AT ALL, which is an interval and not a
number: `aosline.py` runs the printed policy against the two that refuse to
read the board - fund with ALL three every turn, and fund with exactly ONE
and always hold two. Reading the board is worth +11.7 / +8.1 / +5.7 / +2.7
under the printed rule against +13.2 / +9.5 / +6.5 / +3.0 under the one it
replaced. Eight points at Standard, against a whole difficulty budget of
2.1, so the decision is not close to gone.

AND THE SHAPE OF IT DID NOT MOVE AT ALL, which is the part a win rate hides.
The policy still commits two Assemblies on 63% of turns, one on 26%, three
on 3% and writes the mission off on 8% - within a tenth of a point of the
carrying version at every rung - and `FINALE_COMMIT_MARGIN` still peaks
INTERIOR, at 1.5 under both rules. An optimum at a corner would have been a
tuition fee rather than a dilemma; it is neither. A MEAN WOULD HAVE HIDDEN
THIS: "1.60 Assemblies of 3" is what a collapsed policy prints and also what
a 26/63 split of one and two prints, and only the second is a choice. Count
the turns, never average them.

AND THE RULE TAXES SKILLED PLAY SPECIFICALLY. Funding with all three loses
EXACTLY 0.0 at every rung - it has no holders, so the clearing rule cannot
reach it, which is also the control proving the harness isolates the rule -
always-hold-two loses 0.1 to 0.2, and the printed policy loses 0.3 to 1.5.
What it costs is thrown-away output: 50.7% of the line's successes now buy
nothing against 45.5%. A rule that wastes SMALL outputs is a rule that
charges the player who is reading the board, which is the ladder-compressing
shape one level down.

AND THE PRINTED COMMITMENT MAY BE HALF A STEP TIMID. That sweep's best cell
is `FINALE_COMMIT_MARGIN` 1.5 and the kit plays at 1.0, worth about a point
at Standard under both rules. It is a sweep cell, so it is a candidate and
never a placement, and the mixes were calibrated around the printed value.
JON LEFT IT AT 1.0 ON 2026-12-24, asked directly. So this is a CLOSED
question and not an open one: do not re-open it on the strength of the same
sweep, which any later margin sweep will reproduce. A point at Standard
bought by re-cutting a calibrated mix is not a point.

AND THE PAYLOAD IS A STACK, BECAUSE A TRACK NEEDS A MARKER. Three cards
face up, the top one showing how many advances it still absorbs; advancing
discards the top card, and an advance with none to discard loses the game.
The count is `aos.FINALE_TRACK - 1` read off the CONFIGURED model, never
typed. The height of the stack and the printed number say the same thing
deliberately - the pile can be rebuilt from the faces and counted without
reading them - which a track with a borrowed token could not do either way.
`build_aosdraft.py` asserted `not aos.FINALE_THREAT_CHIP` at import, and
its `_book_check` held the two sentences that decided what was in the box:
"arrive in <b>one turn</b>" and "<b>3</b> showing". `build_aosfinale.py`
carries the same idiom against `rules/aos.html` - it was the finale's own
book until 2026-12-27 - over six typed numbers, all eight mission texts and
all nine Assembly effects, and it was proved SENSITIVE to each of them
rather than assumed to be: move any one and the render refuses.

AND A PHRASE CHECK IS POSITIVE-ONLY, SO IT CANNOT SEE A LEFTOVER.
`_book_check` asserts the book SAYS each sentence a dial owns; nothing
asserts it does not ALSO say the sentence that dial replaced. So when the
payload became a stack the kit book described it twice, two sections apart
and disagreeing - "The track prints five cells: Start, three steps, and the
fourth step" above "The payload is a stack" - and every check passed, the
new phrases all being present. A player reading in order met the retired
component first. WHEN A COMPONENT CHANGES, GREP THE PROSE FOR THE OLD ONE'S
VOCABULARY: the new description gets ADDED, and only the writer removes the
old. `AoS_FINALE_DRAFT_KIT.md` was still naming two mod decks that no longer
exist by the same mechanism.

AND DO NOT LET A PHRASE ENCODE WHERE A LINE WRAPPED. `_book_check` searched
raw HTML, so `'at most two failed\n  missions'` carried the book's own
indentation into the test and re-flowing that paragraph would have failed it
for nothing. Phrases are matched whitespace-collapsed now, and are written
naturally. The same change retied the win condition: it was
`'the payload <b>not at step %d</b>' % FINALE_TRACK`, and a stack has no
cell to name, so it is now the ordinal advance that finds nothing left to
discard. A retied guard is worth proving sensitive - this one was checked
to reject "third" and "fifth" - because a phrase that no longer mentions
the dial is a check that passes whatever the dial does.

AND `deploy.py --prune` CANNOT DROP A DECK YOU ONLY STOPPED RENDERING. It
prunes the shipping trees against `generator/out/`, and the four
`AoSD_Damage_*` files were still sitting there because `build_aosdraft.py`
had merely stopped writing them. Worse, `images/` is kept against the MOD's
baked URLs, so the sheets survived a second prune until `build_mod.py` was
re-run off the cleaned `tts/decks.py`. THE ORDER IS: delete from `out/`,
rebuild the mod, then `--prune`. Nothing warns you; the sheets simply stay.

AND DERIVE THE PEG, NEVER TYPE IT. `aosrow.py`'s first version carried the
four target figures as a literal and `check_app_sync.py` failed with "no
file but peg.py carries a published ladder on one line" - a check this file
had never documented, and one that reads as a mystery until you find it at
`check_app_sync.py:8178`. It is right: `peg.py` says of its own `HOUSE`
dict "DERIVED, NEVER TYPED... there is nothing here for a hand to copy out
of step", and it exposes `house_tuple()` and `off()` for exactly this.
Import them. The same goes for the rework's difficulty mixes, which are
`aosdeck.MIX` and are NOT `aos.LEVELS` - the shipped game builds a
different number of Programs, so a figure measured at one family's mixes
says nothing about the other's.

AND `FINALE_ROW_GAPS` DELETES THE FEATURE IT REPAIRS. The objection to the
row on sight is that a cleared card leaves the row, the row's unflipped
count is also the clock, so clearing a card shortens your own deadline -
a rule that punishes trying. The repair is a marker that walks the
ORIGINAL row and steps over the gaps, so a cycle is always as long as the
row was laid out. Measured, it takes ticks from 1.2 to 0.2, the payload
from killing 9-11% of games to 0.0%, and the win rate to a flat 48.0-48.3%
- ABOVE the 47.1% of the queue it was meant to improve on. With the clock
no longer shortening, the row is always cleared before it ticks and the
second loss condition never fires. The ugly coupling was the whole
mechanism. Measure the version WITHOUT an interaction before repairing it.

AND A HARNESS THAT SWEEPS DIALS OWNS ITS OWN DEFAULTS. `aosdeck.configure()`
predates the row and names none of its dials, so `aosrow.py`'s first
version let an arm that passed no row dial inherit the previous arm's, and
every rung's "queue (printed)" baseline silently reported the row of 6 that
ran before it. The tell was a baseline line and an arm line agreeing on
five figures to the decimal. `ROW_DEFAULTS` is applied before every arm's
kwargs now. The BASELINE arm is where this lands first, because it is the
arm that names nothing.

AND A DRAFT BOOK NOT IN `rules/build.py`'s `BOOKS` IS A BOOK NOTHING
CHECKS. Both drafts were rendered by hand in a shell until that day, so
neither got the footer-orphan question, neither was rebuilt by `python
build.py`, and nothing would have noticed its HTML moving ahead of its PDF
- `AoS_Rulebook.pdf` shipped a version behind its own HTML on 2026-11-25
for exactly that reason. They are in `BOOKS` now, and deliberately NOT in
`check_app_sync.py`'s `_PAGES`, its credit sweep or its PDF-matches-HTML
comparison: those name the four books the set ships, a draft has no page
budget to hold, and a draft describes rules no card prints.

AND THE BOOK IS ON THE TABLE SINCE 2026-12-24, as a fifth Custom_PDF.
`RULES_NICK` IS KEYED BY BOOK AND NOT BY GAME - `IMP` was never a fifth
game, and `AoSD` is the kit's book in the AoS box - so `RULES_BOX` in
`build_mod.py` says which bag each one goes home to. A key taken for a
box name files a book into a bag that does not exist, and the only
symptom is `deckOut` finding nothing and saying MISSING RULEBOOK at the
moment the player presses the button. `STATE.draft` says which ending was
started, because `refreshPanel` reloads the corner from `rulesWanted()`
on EVERY call - a difficulty click would otherwise swap the kit's book
back to the shipped one, so the feature would work once and then undo
itself.

AND A TABLE IS NOT THE LIST THAT PUBLISHES IT. `RULES_NICK` gained its
fifth entry and the Lua block that writes it into the mod went on
iterating `('BAT', 'NAP', 'AoS', 'IMP')`, a tuple typed in `build_mod.py`.
So the fifth book was BUILT, BOXED AND PUBLISHED and the script it was
built for had no name for it: `showRules` returned on its first line and
the draft finale dealt five decks under the shipped AoS rules. Every
object was right. THIS IS THE KIT'S OWN BUG FOR THE THIRD TIME - no
button, no rulebook, then a rulebook with no name - and the shape never
changes: a component is correct in every owner and a player cannot get
at it. When you add a row to a table, grep for the lists that enumerate
it; `test_setup.py` caught this one and `check_app_sync.py` agreed.

THE MISSION TEXT HAS THREE OWNERS NOW, and two checks hold it. The names
and complications live in `build_aosdraft.py`'s `MISSIONS`, in
`rules/aos_mission_draft.html` and in the kit book's table; the Targets
come from `simulation/aos.py`'s `MISSION_DECK_V5`, which is a
comprehension over a comprehension, so NOTHING THAT WALKS SOURCE CAN
RESOLVE IT. `_book_check()` in `build_aosdraft.py` holds the pairing with
the model live, and refuses to render a deck until the book agrees;
`check_app_sync.py` holds the names and texts out of that literal dict, so
a reworded card fails without WeasyPrint. Put a model number in that book
and put it in `_book_check`'s phrase list in the same change.

AND IT HAS ITS OWN BUTTON ON THE TABLE - `startDraftFinale` in
`tts/lua.lua`, beside `Start the Finale` and sharing `STATE.finale`, so
only one ending can be started. IT SHIPPED FOR ONE DAY WITHOUT ONE, and
what that cost is the lesson: the five decks were in the AoS box, every
registry agreed, `check_app_sync.py` read 0 failures, and Jon pressed
`Start the Finale` expecting the missions, got the stages finale it has
always run, and reported it as NOTHING HAPPENING. Nothing was broken.
The missing thing was an affordance, and no check in this repository
looks for one - they all ask whether the owners agree about a component,
never whether a player can reach it. A component that ships with no way
to reach it reads as a broken component, and the report you get is a bug
report. `tts/test_setup.py`'s `draft_finale_assertions` now asserts
reachability as well as dealing, which is the only kind of check that
would have caught it.

AND THE MOD HAS AN `onSave` NOW, since 2026-12-23. It had none from the
first commit: `STATE` came back as its table literal every time TTS
rebuilt the table - a save, a rewind, the autosave - so `STATE.game` came
back nil, and `onLoad`'s `refreshPanel` draws the game's own rows only
`if CHAR_LIST[g]` and `if FINALE[g]`. A reloaded table with a whole game
still spread on the felt therefore offered NO finale button and NO
character button. SAME SURFACE AS THE MISSING DRAFT BUTTON: nothing
visible is wrong, the only wrong thing is an absent control, and an
absent control is indistinguishable from a feature nobody wrote. That is
why it survived so long, and why `lua.lua`'s comment above `dialSet` had
been admitting the dial's share of it since 2026-12-07 without anyone
following it to the panel.

A nil DEFAULT IS AN INVISIBLE KEY, and it is the trap in that fix.
`STATE = { game = nil, ... }` means the key does not EXIST in the table,
so `for k, v in pairs(STATE)` never yields `game` - the one field the
whole feature is for. `restoreState` merges the save over the literal
key by key and then copies `game` BY NAME; any future field defaulting
to nil needs the same line. `save_state_assertions` in
`tts/test_setup.py` reads the literal out of `lua.lua` as SOURCE for
exactly this reason - a harness that enumerated the live table would
assert every field but the broken one - and it fails if a key stops
round-tripping or a new nil-defaulted one appears.

THE PANEL'S FIT AND GAP ARE IN `tts/test_setup.py`, NOT `check_app_sync.py`,
whatever the comment above `btnDiff` implies. `Panel.overflowing` and
`Panel.overlaps` are the assertions; all `check_app_sync.py` does is
assert that those two still exist in that file. So a panel button whose
label outgrows its bubble fails only in a suite somebody RUNS - and that
suite needs a rebuilt `NobulousSet.json`, which it refuses to run
without. `Start the Draft Finale` is 22 glyphs in a bubble sized for 16,
and it is the pair that goes first if either ever stops fitting.

THEY ARE IN `pack.py`'s `GAMES` SINCE 2026-12-27, and the price named here
was paid rather than dodged. Being in `GAMES` makes `check_app_sync.py`
require each deck in `catalog.json`, `CARD_MANIFEST.txt` AND `tts/decks.py`
- and `catalog.json` is written by `build_catalog.py` into
`playtest/dist/`, the frozen lab. Tried on 2026-12-23 it failed with "every
deck pack.py prints is a deck that exists", so the kit merged its own
booklet with pypdf instead and these decks were to join `pack.GAMES` in the
same change that rewrote `rules/aos.html`. That is this change.
  SO `build_catalog.py` WAS RUN AND THE FROZEN LAB'S CATALOG MOVED UNDER
IT. That is the cost: `playtest/dist/catalog.json` now lists eleven AoS
decks and no `AoS_Assemblies`, and the lab hardcodes sheet names, so expect
its AoS deck viewer to be another casualty beside the NAP Time Slots one.
The alternative was a booklet a player cannot print, which is worse. The
kit's own `AoSF_Kit_PnP.pdf` merge is gone from `build_aosfinale.py`.

AND A CARD CAN RENDER AND STILL BE WRONG. `render_deck` returns how many
faces it built, and on 2026-12-23 that was 3 while two of the three cards
were broken: the turn sequence overflowed its card and the last four steps
were simply gone, and the winning text overflowed onto the NEXT card and
printed across the top of an unrelated face. `.card` is `position:absolute`
with `overflow:hidden`, and WeasyPrint answers an overflow by PAGINATING it,
not by clipping - so a card holding too much spills onto its neighbour. An
unclosed `<div>` does the same thing from the other side: it nests the
following cards inside an absolute box and they all collapse onto one page,
which is how the Reference deck first rendered 1 face for 3 cards.
`build_aosdraft.py`'s `verify()` renders the faces, reads the text back with
`pdftotext` and asserts each card's own words reached its own page. Nothing
else in the generator sees any of this. Its first version also had a "this
token is on a page that did not ask for it" arm, which fired on honest
shared vocabulary - "threats advance" is both a step of the turn and three
words of Rapid Approach's prose - and was removed: overflow is caught anyway,
because text that spills forward is MISSING from its own page.

AND CONFIGURE BEFORE READING A NUMBER OFF THE MODEL. `aos.py`'s module-level
`FINALE_*` are the SHIPPED stages game's defaults: `FINALE_TRACK` is 0 there,
and the payload card first printed its START cell as the losing one because
it read that straight. `aosdeck.configure()` sets the reworked cell and is
idempotent, so a build script that prints the rework's numbers calls it and
then asserts them.

AND WHICH PERMUTATION GOES ON WHICH CARD IS NOT FREE, whatever this file said
first. The Overheated back is the front with +1 on the RINGED element, so the
Target under the colour dot decides what that face asks - worth ~9 points of
Standard win rate (`aosdot.py`) - and the order of the other two is worth ~1
(`aosorder.py`), caught as 2675 wins against 2744 out of 6000 on IDENTICAL
seeds. Elements resolve IN ORDER and the techs act on the UNRESOLVED ones, so
a numbered mat is not a free label. The adopted rule: THE DOT KEEPS ITS
PRINTED SLOT AND CARRIES THE CLASS'S LOWEST TARGET, THE OTHER TWO ASCENDING.
That gives one back multiset a class, caps the Overheated Target at 5 where a
6 would otherwise print, and costs 3 cards over the 21-card floor.

AND NAP'S ENDING IS THE MASTER ADEPT SINCE 2026-12-28, which is the AoS
move of the day before. It shipped that morning as the SECOND of two,
behind an `Ending` toggle with the shipped Final Exam armed by default;
Jon pressed the finale button, got the Final Exam and reported the finale
as broken. IT WAS NOT. The table's own saved state said so - `ending`
"Final Exam", `napm` false, `finale` true - and the deal code, the decks
and the book were all correct. `FINALE.NAP` points at
`startMasterAdept` now, the toggle is gone with `STATE.ending` and
`STATE.napm`, and the corner follows `STATE.finale`.
  `startExam` IS REACHED BY NOTHING AND IS KEPT, exactly as
`startAdvanced` is. It is the ending `rules/nap.html` describes, the one
`simulation/nap.py` models, and the one `nap.LEVELS` and the
64.7/50.2/41.2/21.3 ladder were measured through - so it is the only NAP
finale any figure here is about. `test_setup.py` calls it directly for
that reason, and everything that block asserts is a rule nothing else
covers: the sweep that spares the Completed Credits pile, the face-down
deal, and the Time Slot cards it keeps out.
  AND THE PRICE IS THE ONE AoS PAID FOR THREE WEEKS: the table no longer
plays what the shipped NAP rulebook describes. That gap is open
DELIBERATELY, and it is not the AoS situation in reverse - `aos.html` had
gone stale and `nap.html` has NOT. The Master Adept is a draft with 7
[PROPOSED] items and nothing modelling it, so rewriting the book around it
would throw the ladder away without putting one back. THE OPEN QUESTION IS
WHICH WAY THAT CLOSES: model the Master Adept and rewrite `nap.html`, or
put the Final Exam back on the button. Until one of them happens, a second
book in the NAP box is the shape AGENTS.md itself calls wrong for THE
ending, and it is carried knowingly.


AND THE ENDING IS FINAL EXAMINATION DAY SINCE 2026-12-29, Jon's revision of
the whole structure. Nine of the twelve examinations are dealt FACE DOWN
into a 3 x 3 grid, one row beside each Time Slot card, AT RANDOM - no
format rule, no subject rule, no redeal, and three cards never seen. A row
is revealed when its period comes up, its LEFTMOST card's dot recovers
EVERY exhausted die of that colour, and the whole row's knowledge must be
paid before a single die is rolled. Three strategy rolls a slot, nine a
day. Victory is SURVIVAL - at least 1 Health after three periods - and not
passing every paper.
  THE CARDS ALREADY FIT IT, which is why this was a rules change and not a
reprint. The twelve print knowledge 4 / 3 / 2 by format (sums 16 / 12 / 8)
against targets 6 / 7 / 8, which IS the revision's own table - a Written
dearer and easier, a Practical cheaper and harder, a Demonstration between
- and their dots are ALREADY three each of Blue, Yellow, Purple and Green
with no Red, the exact distribution it asks for. Nothing was designed for
it: the dots are the shipped Final Exam's own, held to `simulation/nap.py`
by `_assert_shipped()`. AN INVARIANT THAT ARRIVES FOR FREE IS STILL
UNGUARDED, so it has a check of its own now, proved to reject a Red dot and
a colour gone to two. The faces gained a label on the dot and nothing else,
because a decorative swatch became a mechanic and an unlabelled mark cannot
ask to be acted on.
  AND THE DOT DOES TWO JOBS DELIBERATELY. The revision calls the recovery
colour independent of a card's execution requirements, and two cards'
restrictions name the colour their own dot shows - Unexpected Policy Debate
asks Purple on a Purple dot, Council Recognition Drill Blue on a Blue.
Nothing is lost by letting it be both: every restriction SPELLS its colour
out in words, so the dot is never the only place a clause is written.
  THE TIME SLOT CARDS COME BACK, and the sweep went by RETIRING ITS REASON
rather than by overruling the rule - the third position on those three
cards in four days, and the first that cannot expire. The sweep stood on
the deal: one row of four meant Afternoon and Evening headed rows with
nothing beside them. Three rows of three gives all three a period to label,
which is Jon's own argument of 2026-11-30 for keeping them out of the
shipped exam, reaching the opposite answer because the deal moved under it.
A RULE WHOSE REASON MOVED IS NOT A RULE THAT FLIPPED.
  AND `EXHAUST_ORDER` WENT (2, 1, 3) TO (3, 2, 1), which closes the open
question the bullet below used to carry: the revision prices Standard after
roll 3, Hard after 2 and 3, Nobulous after all three, and the 2026-12-28
layout sketch had implied the same thing. A picture is not a game number
and a numbers table is. IT IS ALSO THE BETTER-FORMED ORDER - clearing a
slot early skips the turns you never reach, so the LATEST penalty is the
most avoidable: the lightest rung's single die is the one most often
dodged and the hardest rung's first can never be. Severity and avoidability
scale together out of one column.
  AND THE FOUR POSITIONS ARE NAMED, NOT NUMBERED. They read AFTER STR PHASE
1 / 2 / 3 and EVALUATION; the card said ROTATION 1 to 4 and left the player
to map a number onto a moment, which is a lookup, which is a reference card.
  THEY SAID AFTER ROLL N FOR A DAY AND A HALF, and the turn moved under them
on 2026-12-30: a position now holds up to STR commit-and-roll steps, so
"after roll 1" named the FIRST OF SEVERAL THROWS INSIDE a position rather
than the position's own end. A player following it turns the card up to
three times where the game turns it once, which spends the period in a
third of the time. A CLOCK THAT NAMES THE WRONG MOMENT IS WORSE THAN ONE
THAT NAMES A NUMBER. Jon's words were "rotate after each STR phase" and
they are the card's words now, in the book as well, since a card label and
the book that explains it are one owner - four places in the book, one of
which `_RETIRED` caught after the other three were edited by hand.
  AND THE HUB SAID THE OLD MOMENT FOR TWO MINUTES LONGER. The four edges
were renamed and the one line in the MIDDLE of the card telling a player
when to turn still read TURN A QUARTER AFTER EACH ROLL - the card
contradicting itself across 20mm, with every check green, because nothing
in the generator reads two strings of ONE FACE against each other. It does
now: `verify()` renders the hub and asserts it names the same moment as
the blocks. THE RENDERED FACE IS WHERE A CARD'S TWO HALVES MEET, so a
check that reads only tables cannot see them disagree.
`_RETIRED` bans the word "Rotation" from the book outright, because a
position with two names is a position described twice. Evaluation is now
1 Health PER UNFINISHED examination rather than a flat toll every fourth
turn, so a slot cleared clean costs nothing - that is what pays for early
completion without a separate reward.
  AND THE OVERLAY IS A 3 x 4 GRID, which is Jon's own reading of it and the
one that makes the layout fall out. The nine papers take the RIGHT-HAND
three Assignment spaces of every row and the Master Adept takes the LEFT
one, starting in the Morning and MOVED DOWN A ROW BY THE PLAYER at the end
of each period; the Time Slot cards keep their own column further left
again, outside the painted spaces - Jon, 2026-12-29, asked directly,
because "put the time slot cards back" has two live readings and this file
had already spent a commit on the wrong one. ASKING COST ONE ROUND TRIP AND
GUESSING COST A COMMIT, which is the whole of that lesson.
  SO THE ADEPT CARD CARRIES TWO STATES AT ONCE: which way up it is says how
much of the period is spent, which ROW it sits in says which period you are
in, and the spaces below it are how much day is left. For one commit it sat
beside the MIDDLE row on the reasoning that an examiner presides over the
whole day. It does not preside over the day; it walks through it - and
nothing in `startMasterAdept` follows it down, because nothing there knows
a period has ended.
  AND TWELVE PAINTED SPACES HOLD TEN CARDS, which is what makes the empty
ones legible. Nine papers and one examiner leave the left slots of the
Afternoon and the Evening free, and those are not gaps in the layout - they
are where the card is going. `test_setup.py` asserts exactly that set, and
it is the only assertion of the three that would catch the grid running
over the Adept's column or the Adept landing in a grid cell: each of the
others checks one group's own positions and both would pass with ten cards
on nine spaces.
  AND `NAPM_FORMATS` / `NAPM_SUBJECT` WENT, `NAPM_PER_ROW` CAME. Those two
published tables existed so the deal could put three named stacks on the
felt with all four subjects guaranteed; a random grid needs none of it, so
`startMasterAdept` shuffles and takes nine off the top. `napm_formats()` is
`napm_grid()` now and is KEPT for its assertions - twelve cards, four
subjects, three formats, four of each - because that is the only reading of
build_napmaster.py's card table a machine without WeasyPrint's GTK
libraries can do. A published table nothing reads is a leftover; a
validator whose return value is one number is not.
  AND THE ARITHMETIC IS PART ANSWERED SINCE 2026-12-30, BY HAND, out of
`simulation/dice.py`'s own faces - purple 1.0, blue 0.83, green 0.67, yellow
0.5, red 1.17, so the whole 17-dice pool thrown once is 13.2 successes and
17.6 if every die rerolls. `simulation/napm.py` STILL DOES NOT EXIST; none of
this is modelled, and all of it is arithmetic anyone can redo.
  THE FIRST PASS SAID THE DAY WAS HALF SHORT. REC once at the end of a time
slot, two of the three useful, gives the day about 27 successes against the
nine papers' 63. THE SECOND PASS, after Jon set the turn (see below), reads
43.8, or 54.5 with rerolls. Most of the gap closed on a rule and not a
number.
  AND THE MORNING IS THE PROOF THAT RECOVERY ALONE CANNOT DO IT. Recovery
returns only dice that are ALREADY EXHAUSTED, and at the top of the day
almost nothing is - so the Morning is the best period this game will ever
have, and it is 13.2 (11.7 after parking knowledge) against a row that asks
21. No recovery rule reaches a period that starts full. A COMPLETION-GATED
recovery is worse than that: it pays when you finish a paper and nothing when
you are behind, so the slot that most needs dice is the one that cannot
trigger it. That was the first shape proposed and it is why REC went
per-turn instead.
  AND THE TARGETS ARE WHERE THE REST OF IT IS. Nine papers ask 63 at the
printed 6 / 7 / 8, 36 at 3 / 4 / 5 and 27 at the 2 / 3 / 4 the cards carried
until 2026-12-29 - and 27 is the one-REC-a-slot budget almost exactly, which
is why that table fit. The move to 6 / 7 / 8 was made so the restriction
clauses LIFTED VERBATIM from the shipped Final Exam would mean something
again, and it doubled the success side while the pool, REC, knowledge and
`HP_START` = 2 all stood still. THAT IS A VICE AND NOT A SLIDER: the clauses
want 6 to 8 and the pool wants 3 to 4. Nothing is placed; this is a
diagnosis.
  AND HEALTH CANNOT ABSORB THE SHORTFALL. `HP_START` is 2, capped at 3, and
Evaluation costs 1 per unfinished examination - so one Evaluation two papers
short ends the game. "Survival, not passing every paper" is not a softer bar
at this Health; it is the same bar.
  AND THE TURN IS COMMIT, ROLL, SWEEP, REC, ROTATE, SINCE 2026-12-30, Jon's
call. One STRATEGY ROLL holds up to STR commit-and-roll steps; at the end of
it every die committed to a PAPER is exhausted and REC runs; then the Master
Adept turns a quarter and the next strategy roll begins. Three a slot, nine a
day, so REC fires NINE times where the book had it once at the end of a slot.
  THE SWEEP IS WHAT MAKES REC WORTH ANYTHING. A die sitting committed on a
paper is not exhausted, so without the end-of-turn sweep REC finds an empty
pool and recovers nothing. The two sentences are one rule and have to move
together.
  AND STR BUYS INFORMATION, NOT VOLUME. More commits inside a turn does not
add dice - you cannot commit what you do not hold - so the day's budget is
set by how often REC fires and how much is available between firings. What
the split buys is seeing what one commitment bought before deciding the next,
which is the apprenticeship's own texture. Do not reach for STR as a
difficulty dial on this ending.
  AND KNOWLEDGE IS THIS FINALE'S STORED PROGRESS. Knowledge dice are parked,
not exhausted, the sweep does not take them, and they return AVAILABLE when
their paper leaves the row. That is the apprenticeship's stored-dice carve-out
("exhaust the NON-STORED dice you committed"), and it is the reason the sweep
can be written as bluntly as it is.
  AND SPECIAL RECOVERY STAYS AT THE TOP OF THE PERIOD, asked and answered the
same day. The obvious tidy is to move it to the end, where the apprenticeship
has it - and that is wrong, because the apprenticeship's recovery is
STEERABLE ONLY BECAUSE YOU CHOSE THE COLOUR: step 1 reveals two Assignments,
you pick one as Primary, and that pick sets the dial. The decision lives in
the choosing and the recovery is its payoff. This finale DEALS the row, so
the same timing would hand the player the dump-one-colour line with no choice
paying for it; leaving the colour unknown until it arrives makes spreading
exhaustion across colours the live decision instead. ALSO the Evening's would
be dead, since nothing after the last Evaluation uses dice. SAME COMPONENT,
DIFFERENT INFORMATION STRUCTURE, SO THE SAME TIMING WOULD BE A DIFFERENT GAME.
  AND THE ADEPT'S DIE IS THE PLAYER'S CHOICE, which the book did not say and
badly needed to: the one place that names an exhaust ORDER is Preparation's
Credit shortfall, "Red, Purple, Blue, Green, Yellow, looping", four lines
above. A player reading in order imports it, the game picks for them from the
same end every time, and the spread-your-colours decision is gone. The row is
face up when the choice is made, which is what makes it an informed one.
  THREE OF THOSE ARE PINNED IN `_book_check` AND THREE RETIRED PHRASES BAN
THE OLD TURN, all six proved to reject rather than assumed to. NONE OF THE
THREE IS A NUMBER ON A CARD, which is exactly why they are pinned: the day's
whole dice budget rests on REC firing nine times and on the sweep feeding it,
and lose either sentence and this becomes a different game that no card, no
count and no assertion anywhere would disagree with.

  AND THE GRID TURNS A FIXED MIX INTO A DRAW. The format stacks always put
one of each in front of the player, so a live set always cost about 9
knowledge for about 21 successes. A random row can be three Writtens - 13
knowledge to prepare for 18 successes, near-unpayable without forfeiting
twice - or three Practicals, about 5 knowledge for 24 successes in three
rolls. The two tails fail for OPPOSITE reasons, so one constraint cannot
fix both, and "completely randomized" is the revision's own word.
  AND CREDITS CAP AT ABOUT FOUR. Everything committed is released at the end
of every slot, completed or discarded, so the same Credits are re-spent
each period and what matters is how many can be fielded in one morning, not
how many were earned. Beyond that they are dead for knowledge - which makes
the aligned/other SPREAD the dial that rewards studying broadly, and the
level merely how many you need.

AND IT IS THE FINAL EXAM, THE MASTER ADEPT IS THE EXAMINER. Jon,
2026-12-28, the day it shipped: "The Master Adept is the one administering
the final exam. The cards should have Final Exam on the back (and the
label). The card that gets rotated is missing." The first build had named
the whole ending after the examiner and had printed no rotating card at
all - the book moved a dial chip along a track, which is a COMPONENT THE
SET DOES NOT MAKE, and the design document had said so in as many words
about supplemental knowledge while quietly asking for one here.
  THE LABEL COULD NOT BE 'FINAL EXAMS'. The shipped `NAP_FinalExams`
already answers to both `Final Exams` and `Final Exam`, and
`check_app_sync.py` refuses two decks one nickname, so the TTS deck is
`Final Examinations` and the cards are `Examination N`. The printed back
and every card's subtitle say Final Exam; only the mod's label cannot.
That constraint is invisible on the card itself, so the deck's own
comment in `tts/decks.py` is where it is written down.

AND THE ROTATING CARD IS THE CARD, 2026-12-28. Jon: "Master Adept card
rotates. There should be two double-sided cards (one side for each
difficulty level)." So `NAPM_MasterAdept` is DUPLEX, `back='unique'`,
2 cards over 4 rungs - card 1 Easy over Standard, card 2 Hard over
Nobulous, which is RUNGS order as fronts 0,2 over backs 1,3. Each side
prints only its own rung's exhaust pattern and Credit values, so the card
in front of a player describes their game and no other, and the dial chip
is gone: the finale prints inside `components-are-cards` with no token.
  A (CARD, FACE) PAIR IS NOT A DECK TO DEAL. `startMasterAdept` takes ONE
card by nickname and sends the rest of the deck home. Dealing the pile
would put two cards and three wrong rungs on the felt, which is
`duplex-deck-faces` exactly - the back IS a game face, so there is no
state in which dealing it whole is right.
  AND NOTHING COMPARED THE PAIRING UNTIL THE SAME DAY. An off-by-one face
deals a player somebody else's difficulty AND EVERY COUNT ON THE TABLE
STILL READS RIGHT: one Adept card, nine examinations, three stacks. So
`check_app_sync.py` reads `build_napmaster.py`'s RUNGS and holds
`tts/lua.lua`'s `NAPM_ADEPT_CARD` / `NAPM_ADEPT_FACE` against it, and
`test_setup.py` deals all four rungs and asserts the pair; both were
proved to reject a swapped face and a wrong card rather than assumed to.
  AND THE BOOK'S OLD COMPONENT WENT INTO `_RETIRED`. A positive phrase
check cannot see a chip-and-track description sitting two sections above
the new one - the AoS payload shipped described twice, disagreeing, with
every check green - so when a component changes, its vocabulary goes in
that tuple in the same edit.

AND THE CARD IS LAID OUT ROUND ITS OWN CENTRE, SINCE THE SAME DAY. Jon's
sketch: a Rotation block on each of the four EDGES, a circular hub holding
what the rung is worth, the diagonals drawn corner to corner so each block
owns a quarter of the face, and no header band at all. Whichever edge is
at the top is the current Rotation.
  WHAT IT REPLACED IS THE ARGUMENT FOR IT. The first build printed a
four-row TABLE with a Rotation number in each corner, and all four rows
were equally legible at every moment - so the card did not change when the
game did, which is the one thing a clock has to do. A card you turn should
look different after you turn it.
  AND IT TOOK THREE GOES TO PLACE A MARK ON A CARD WITH NO CLEAR BORDER.
Edge MIDPOINTS put the top mark through the middle of the title; walking
the border clockwise put mark 4 under the title's first letter AND
accent-on-accent, invisible; `gen.HDR_STYLES` grew a `'rot'` entry
reserving 7.4mm at both ends so `title_cls` and `hdr_fit` measured the
header that card actually had. All of that was in service of keeping the
house header on a card that turns, and the answer was that it should not
have one: a band along one edge is a title for Rotation 1 and clutter for
the other three. `'rot'` is retired.
  THE CARD IS LANDSCAPE AND NOT SQUARE, which is the real constraint on
the wording: the top and bottom blocks have 84.9mm of edge and the left
and right ones 59.5mm, so every Rotation has to fit the SHORT pair. That
is why a Rotation reads `EXHAUST 1 DIE` and not the book's "Exhaust 1
available die".
  AND THE HUB USES THE BOOK'S WORDS, not the sketch's. The sketch labelled
the second Credit column GENERAL and the book says "any other Credit", so
the card says OTHER. A card that names a quantity differently from the
book is how a rule ends up with two vocabularies and one of them
unexplained - the same failure as a card losing its text to another card,
one size down.
  AND THE HUB HOLDS TWO CELLS SINCE 2026-12-30, not three. It printed
ALIGNED, OTHER and DIE, and DIE was `KNOWLEDGE_DIE` - the one number of the
three that is the SAME AT EVERY RUNG. A card printed per rung should carry
what the rung changes; a constant sitting beside two dials reads as a third
dial the player has to check, and every face spent space saying 1. THE
NUMBER DID NOT GO, IT MOVED: `rules/nap_finale_master.html` states what a
committed die is worth and `_book_check` now holds that sentence, which is
the format Targets of 2026-12-29 run the other way - a number that leaves a
card and is in no rulebook is a number nobody can look up. Proved sensitive
rather than assumed: take the phrase out and the render refuses.
  AND `verify()` COMPARES WITH THE SPACING TAKEN OUT NOW. Rotated text
extracts fine, but a LETTER-SPACED word does not: the hub prints STANDARD
tracked out and `pdftotext` returns "S TA N D A R D", while NOBULOUS
beside it at the same size and tracking comes back whole. That is font
metrics and nothing a card could be wrong about, and the question that
check asks - did this card's words reach ITS OWN PAGE - is unaffected,
because an overflowed face is still missing from its page however it is
spaced.

AND A CLAUSE CARRIES THE TARGET IT WAS WRITTEN FOR, 2026-12-29. The twelve
examinations keep the shipped Final Exam's restrictions VERBATIM, and the kit
printed them against format Targets of 2 / 3 / 4 where the shipped cards run
5 to 8. Every clause holding a NUMBER therefore stopped meaning what it says:
"commit at least 4 dice" against a Practical 4 IS the Target, "at least 5
dice" overshoots it, "at least 3 different colors" against a Written 2 asks
more dice than the card asks successes, and one Yellow Crit worth 3 was three
quarters of an exam from a single die at one chance in six. Jon read two of
those straight off the printed cards; `rules/NAP_FINALE_MASTER_ADEPT.md`'s own
open questions 4 and 5 had said the same thing in advance and nobody acted on
them. A COPIED CLAUSE IS A MEASUREMENT IN DISGUISE: it was priced somewhere,
and the price does not come with it.
  SO THE TARGETS WENT BACK, Jon's call, asked which side should give:
`FORMAT_SUCCESSES` is 6 / 7 / 8, the shipped Target of each format collapsed
to one number, so seven of the twelve now ask exactly what their original
asked and the rest are within 1 - a nine-card draw of 63 successes against
the shipped draw's ~62. The clauses are untouched. THE PRICE IS THE DESIGN'S
OWN BUDGET, "27 successes and 27 knowledge", which was the premise of the
cut: the success side is 63 now and the knowledge side is untouched, so the
two are no longer the same size, and nothing models either.
  AND THE BOOK DID NOT STATE THOSE NUMBERS AT ALL, which is why they could
move from 2 / 3 / 4 with every check green: a number printed on twelve cards
and nowhere in the rulebook is a number a player cannot check and
`_book_check` cannot hold. One sentence in `rules/nap_finale_master.html`
now says what each format asks, derived from `FORMAT_SUCCESSES`, and it was
proved to reject each of the three numbers drifting and the sentence going.
  AND ONE CLAUSE FOLLOWS ITS DOT NOW. Council Recognition Drill printed a
BLUE dot and asked for a Purple die - the one card of the twelve whose
contribution clause named a colour its own dot does not, which Jon also read
off the card. It asks for Blue. The SHIPPED original prints the same
mismatch, so this is a deliberate divergence from it rather than a typo
fixed: the dot cannot move, `_assert_shipped()` holding it against
`simulation/nap.py`, and the rule the generator already states for
Unexpected Policy Debate is that a clause follows the card's own dot. Blue
is also the harder ask, hitting on four faces of six against purple's five.

AND A DECK CUT TO ONE CARD IS A CORPSE, 2026-12-29. `startMasterAdept`
took the rung's card out of the two-card deck and then called
`putHome(adept)` on the handle - and TTS destroys a deck the moment a take
leaves one card in it, respawning that last card under the CARD's own GUID.
So the put filed nothing, silently, and the other rung's card sat at `OFF`,
dead centre of the near edge: Jon's "one of the adept cards is appearing at
the bottom of the table". The deal now records every card's GUID before the
take and files the leftovers a STEP LATER by GUID, asking for the deck's own
GUID too - at two cards the deck is gone and the spare is loose, at three or
more the deck survives with the spares inside it, and `getObjectFromGUID`
answers nil for whichever is not there, so one block covers both and a third
rung pair needs no edit.
  AND THE STUB HAD KEPT THAT CARD INSIDE A LIVE DECK since it was written,
which is why 2880 assertions passed over a deal that left a card on the
felt. `World.collapse` models the destruction and `Obj.takeObject` honours
it. IT IS ON FOR THE WHOLE SUITE SINCE THE SAME DAY, on Jon's word, and
turning it on cost 64 assertions across six setups - every one of them a
real thing the table does that nothing here could see:

  - `moveN` filed a corpse whenever it left a remainder of ONE, so NAP left
    a Setback standing in the air at every rung. THIS WAS THE ONE CASE
    `lua.lua` HAD WRITTEN DOWN AND DECLINED TO FIX, on the grounds that the
    alternative duplicated a FINF card - and FINF left the game on
    2026-12-10, so the reason had expired and nothing said so. A refusal
    with a reason attached needs re-reading when the reason dies.
  - `deckOut`'s `setName` is REFUSED on a deck TTS built in the same frame,
    so a rebuilt deck was nameless; `CARD_NAME['']` is nil, the label was
    '', every `label .. ' ' .. i` missed, and `column` dealt NOTHING AND
    SAID NOTHING - three Time Slots became none on the second setup of a
    session, and the nameless deck was one no box would take. `cardLabel`
    reads the CARDS rather than the container now.
  - `snapFirst` hunted the card a deal leaves behind BY POSITION, within
    6.0 of a slot a rebuilt deck can never reach, so Time Slot 1, Lab Rat 1
    and Element Mat 1 sat in the staging band. It takes the kept card's
    GUID now, which `column` and `lineUp` know because they deal from the
    far end back precisely so card one is the one left standing.
  - and the stub would file a DESTROYED deck into a bag, which TTS cannot
    do: what came back out was an empty husk under the dead deck's
    nickname, counting as a card of a family that was really in the bag -
    four Apprentices in a game that has three.

WHAT IS LEFT IS ONE CARD UNDER TOTAL REFUSAL. With every put refused
nothing can be filed anywhere, so the last card of a character stack - the
one TTS respawns loose - stays at `OFF`. It DOES NOT ACCUMULATE (the same
single card at 8, 14 and 24 presses, where the bug that assertion was
written for stacked one per press), one working press clears it through
`deckOut`'s own table sweep, and the realistic 1-in-3 and 1-in-2 refusal
loads leave the band clean. So that assertion dropped from "nothing" to "at
most one", with the clearing press asserted beside it.
  FIVE OF THE SIX FIXES WERE PROVED by putting the old line back and
counting: 44, 12, 8, 8 and 3 failures. THE SIXTH WAS NOT AND WAS REMOVED -
a deferred second `setName` in `deckOut` read 0 either way, because
`putHome`'s `nameIt` already waits that refusal out. A guard no test can
reject is a guard nobody can trust.

AND THE BUTTON SAYS `Start the Final Exam` AGAIN, WHICH IS NOT A REVERT.
The retired `Ending` toggle's button said that while dealing the shipped
exam; this one says it because the ending IS the Final Exam. It read
`Start the Master Adept` for one day, which named the examiner and not the
thing being started.

WHAT THE MASTER ADEPT IS, as a parallel kit that touches no shipped deck,
rule, mix or model:

  - `generator/build_napmaster.py` -> `NAPM_Examinations` (12) and
    `NAPM_MasterAdept` (2, DOUBLE-SIDED), both landscape, plus
    `out/NAPM_Kit_PnP.pdf`. `NAP_FinalExams` IS UNTOUCHED. The twelve are
    the shipped twelve reclassified into Written / Practical /
    Demonstration, three per subject, with knowledge costs 4/2/3 and
    successes 6/7/8 - 2/4/3 until Jon moved the targets back on
    2026-12-29, see "a clause carries its target" below.
  - `EXHAUST_ORDER` IS (3, 2, 1), AND IT WAS AN OPEN QUESTION FOR A DAY.
    It read (2, 1, 3) - Standard on Rotation 2, Hard adding 1, Nobulous
    adding 3 - while Jon's layout sketch of 2026-12-28 showed a HARD card
    costing on Rotations 2 and 3, a different order. The sketch was read
    as a LAYOUT sketch and the tuple left alone, on the grounds that
    nothing models this finale and a game number does not move on the
    strength of a picture. The 2026-12-29 revision states the same order
    as a NUMBERS TABLE, which is not a picture, so it moved. See the
    block above for why it is also the better-formed order.
  - `rules/nap_finale_master.html` -> `rules/NAP_Finale_Master_Adept.pdf`,
    the FIFTH Custom_PDF, in the NAP box under the key `NAPM`.
  - `rules/NAP_FINALE_MASTER_ADEPT.md` is the design, 21 [DECIDED] and 7
    [PROPOSED]. `simulation/napm.py` DOES NOT EXIST.
  - On the panel: `Start the Master Adept`, the one button on the finale
    row. An `Ending  <name>` toggle sat on the LAST row for one day and
    is the lesson below.

AND A CHOICE ON ANOTHER ROW IS A CHOICE NOBODY MAKES. The toggle was put
on the Pack-up row rather than beside the finale button, because that row
holds exactly one control and a second had been reported once already -
"There are two finale buttons", 2026-12-27. Both halves of that placement
were wrong:

  - IT WAS THREE ROWS FROM THE THING IT GOVERNED, next to Pack up, while
    every other cycling dial on this panel - `Difficulty`, `NRJ Tier`,
    `Apprentice` - sits in the middle block. A dial filed with the
    furniture does not read as a dial.
  - AND THE BUTTON WENT ON LYING. `FINALE[g][1]` is a fixed string, so
    the button read `Start the Final Exam` whatever the toggle said. Even
    a player who found the control got no confirmation from the one
    place they were about to press.

SO THE REPORT WAS "still wrong" WITH NOTHING WRONG IN ANY OWNER. That is
the fourth time this project has shipped a component every check agreed
about and no player could reach - no button, then no rulebook, then a
rulebook the script had no name for, now a control nobody would find. The
three before it were things that were ABSENT; this one was PRESENT and
unreadable, which is worse, because there is nothing missing to notice.
WHEN A CONTROL CHOOSES WHAT ANOTHER CONTROL WILL DO, THE SECOND ONE SAYS
SO IN ITS LABEL - or there is no choice to make.

AND NOTHING IN THE REPOSITORY COULD HAVE CAUGHT IT. `test_setup.py`
asserted the toggle existed, that it was NAP's alone, that it cycled both
ways, that its label fit its bubble, and that each setting dealt the right
ending. Every one passed. A panel harness can check that a control is
there and that it works; it cannot check that the row it sits on is the
row a player looks at. THE TABLE IS STILL THE ONLY TEST OF AN AFFORDANCE.

AND THE DEAL IS ONE ROW, NOT ONE STACK A ROW, since the day after it
shipped. READ THIS PARAGRAPH FOR ITS LESSONS AND NOT ITS LAYOUT: the
2026-12-29 revision deals a 3 x 3 grid and the one-row deal it argues
about is gone, along with `napMasterSlotX`'s `k + 1` offset and the Time
Slot sweep. What it records that still holds is that a coordinate
assertion deriving from the function under test is a tautology, that the
snap list is the only second owner of a position, and that a rule left
standing on a dead reason is a rule nobody has decided. It dealt a stack into the first Assignment space of each of the
three Time Slot rows - the shipped exam's own shape, where Morning,
Afternoon and Evening say which exam is which - and Jon's report was "The
TTS NAP finale doesn't work". His layout: "remove the time slot cards, in
the leftmost slot of the top row put the adept card and place the three
exam stacks in the next three slots". So `napMasterBoxes()` is
`napExamBoxes()` plus the three Time Slot spaces, which `clearBoxes`
sweeps home - it has always handled their lock - and `napMasterSlotX(k)`
is `ASSIGN_X + (k + 1) * ASSIGN_PITCH`, slot 0 for the reference pair and
1 to 3 for the stacks.
  THE EXAM KEEPS THAT COLUMN OUT AND THIS ENDING PUTS IT AWAY, and the two
differ because the DEAL does: the exam puts one card in each of the three
rows so every Time Slot card labels a paper, and this finale puts the
reference card and all three stacks in ONE row, so Afternoon and Evening
would head rows with nothing beside them. A layout inherited from the phase
next door is not a layout - and neither is a rule inherited from it.
  AND THAT SENTENCE IS JON'S CALL OF 2026-12-29, not a derivation. The
sweep began as GEOMETRY: the row started at `ASSIGN_X` itself, so nine
cards ran straight through the column, which is the 2026-12-28 report. When
the row moved one space right the collision went and the sweep was left
standing on a dead reason; asked which way it should fall, Jon said remove
them. It is the same three boxes it always was, now resting on something
that cannot expire.
  AND THE WHOLE ROW MOVED ONE SPACE RIGHT ON 2026-12-29, Jon's word, which
is why that helper reads `k + 1`. It was `ASSIGN_X + k * ASSIGN_PITCH`, so
the reference pair stood at `ASSIGN_X` ITSELF - the Time Slot column, which
is NOT an Assignment space: `napSnaps` makes no snap there, the mat draws a
box for every snap point NAP makes, and the head of the row therefore sat on
bare felt BESIDE the row while the row's fourth painted space stood empty.
Four cards against four painted spaces is an exact fit, and "the row was
built for four Assignments" was the argument for the layout that did not
use them. A card arriving on unpainted felt is what got reported about the
AoS threat row three days earlier.
  AND NOTHING COULD SEE IT, because both position assertions read
`napMasterSlotX` and agree with it whatever it returns. The snap list is
the only thing that says whether there is anything under a card;
`test_setup.py` asserts every card of the finale lands on one now, and it
was PROVED to reject the old maths rather than assumed to - it reads
`['Adept Card 1']`, which is the card that was on felt. A coordinate
assertion that derives from the code it checks is a tautology.
  AND IT RETIRED THE SWEEP'S REASON WITHOUT RETIRING THE SWEEP. Nothing of
this finale reaches the Time Slot column once the row has moved, so the
collision that put `napMasterBoxes` in was gone and what was left was a
sweep standing on a dead reason. A refusal or a rule with a reason attached
needs re-reading when the reason dies - `moveN` is the same lesson from the
other side, and the tell there was a comment explaining a refusal by a FINF
card that had left the game. Asked, Jon kept the sweep, so what the finale
does is unchanged and only the reason under it moved.
  AND IT WAS TAKEN OUT FOR ONE COMMIT ON A MISREAD, which is a lesson about
the ASKING and not the rule. The two buttons offered were "Leave them
swept" and "Keep them out", and in this repository's own vocabulary "out"
means out of the box, ON THE TABLE - `napExamBoxes` says "THE TIME SLOT
CARDS STAY OUT, 2026-11-30, Jon's call" and means exactly that. Jon meant
out of the game. Both readings are live in English, the labels were
therefore the same answer twice, and a whole commit was spent going the
wrong way and coming back. WHEN A WORD IN THE PROJECT'S VOCABULARY HAS
DRIFTED FROM ITS PLAIN ENGLISH SENSE, DO NOT PUT IT IN A BUTTON: name the
cards and the box.
  AND NINE takeObject CALLS WENT IN ONE FRAME, which the layout does not
explain and which is the other half of that report. They spawn
asynchronously, `pump()` leaves 8 frames between steps, and the shipped
exam takes three cards. It is one step per stack now - three takes a step,
each stack settling into a deck before the next is pulled.

AND THE MASTER ADEPT IS IN `rules/nap.html` SINCE 2026-12-30, Jon's call,
which closes the open question the paragraphs below carried for two days.
The second book is deleted - `rules/nap_finale_master.html` and
`rules/NAP_Finale_Master_Adept.pdf` - `RULES_NICK` is four entries again,
`RULES_BOX`, `RULES_DESC` and `rulesWanted`'s NAPM arm are gone, and NAP's
book is 5 pages where it was 3. It is the AoS move of 2026-12-27 exactly:
a second book is the right shape for a DRAFT ending beside a shipped one
and the wrong shape for THE ending.
  THE FOLD WAS A TRIM TOO, 1,985 words standing alone to 1,579 inside
`nap.html`. A standalone book carries its own Components, Difficulty and
cover; folded in, those merge or go. What else went was commentary - why
you may only abandon the easiest paper, what the card says at once, and
the three-row "Recovery, in one place" index whose every row restated a
numbered step above it. A BOOK THAT STATES A RULE TWICE HAS TWO PLACES TO
EDIT IT. `_book_check` passed untouched across the fold, which is what
licensed it: twelve names, four rung rows, every pinned sentence.
  AND `NAP_FinalExams` IS A REPRINT, which is what made the deck question
answerable rather than a judgement call. `NAPM_Examinations` carries THE
SAME TWELVE NAMES with new formats, targets and knowledge costs - proved
by comparing the two build scripts, not assumed - so printing both would
put two versions of one card in the booklet. It left `pack.GAMES` and the
print; NAP is 58 cards, 7 decks. It STAYS in `tts/decks.py` and in
`simulation/nap.py`, because `startExam` is kept and reached by nothing
exactly as `startAdvanced` is, and that ending is the only NAP figure in
this repository that means anything. `audit_pnp.NOT_PRINTED` names it with
the reason attached, which is the shape AGENTS.md asks for.
  AND THE PRICE IS THE ONE AoS PAID, AND IT WAS PAID OFF THE SAME DAY:
`simulation/napm.py` exists since 2026-12-30 - see the block below for what
it says, which is that the day cannot be passed. For the hours between, the
state of things was this:
`simulation/nap.py` still models the shipped Final Exam, so
64.7/50.2/41.2/21.3 is now a figure about an ending no book describes -
precisely AoS's position between 2026-12-27 and the day `aosatt.py` was
written. `simulation/napm.py` DOES NOT EXIST. The arithmetic recorded
above - 43.8 successes a day against 63 asked, a Morning that no recovery
rule can reach, HP_START 2 against 1 Health per unfinished paper - is all
anyone has, and all of it is arithmetic rather than measurement. THE
LADDER IS NOT A CLAIM ABOUT THE SHIPPED GAME UNTIL THAT MODEL EXISTS.
  AND THIRTEEN CHECKS WENT RED AT ONCE, every one of them holding
`nap.html` to the shipped exam. They were TURNED AROUND, not deleted: the
pool and the waiver are now model-against-mod with the book arm asserted
FALSE (a book printing those sentences again would mean somebody had put
the old ending back), the draw check reads `pool[:3]` out of
`simulation/nap.py` because the model's draw is a SLICE AND NOT A
CONSTANT, and "the book still prints the draw" became "the book describes
the Master Adept and not the shipped draw", two-armed because a positive
phrase check cannot see a leftover. A GUARD WHOSE PREMISE DIES IS TURNED
AROUND, NOT DELETED - and thirteen at once is what it looks like when an
owner moves out from under a whole block of them.
  AND `build_catalog.py` HAD NEVER IMPORTED THE KIT. It imports the four
build scripts and `build_aosfinale`, so the two NAPM decks were in no
`catalog.json` - the list `check_app_sync.py` reads to ask whether a deck
`pack.GAMES` prints actually exists. Its `gen` stub needed three more
names (`CARD_INSET_MM`, `render_duplex`, `subj_icon`); a missing one is an
ImportError at the top of a build script and NO CATALOG AT ALL.
  `check_cards.py` STILL CANNOT SEE THESE CARDS, which is now a bigger
hole than it was: it imports the build scripts and `build_napmaster.py`
renders under `if __name__ == '__main__'`, so its ink pass misses 14 cards
that are no longer a draft kit. `build_catalog.py` proves the import is
possible. Closing it means extracting that script's card-HTML
construction into a function the loop can call - the same fix
`build_aosfinale.py` needs.

AND IT IS MODELLED SINCE 2026-12-30 - `simulation/napm.py`, beside `nap.py`
and not a dial inside it, with `simulation/napm.txt` for the figures. It
SUBCLASSES `nap.Game` and overrides ONE method, `final_exam()`, which
`play()` already called polymorphically - so `nap.py` needed NO dial, which
is one better than AoS's `FINALE_MODE`, and the apprenticeship that runs is
byte-for-byte the shipped one. `check()` proves that over 80 seeds by
comparing the Health, Credits and dice both classes arrive at the boundary
with. `nap.py` gained ONE pure refactor: `_leave_apprenticeship(free,
queued)`, because the boundary is the same under both endings and the two
disagree only about Preparation.
  AND IT REUSES THE CLAUSES, which matters more than the structure. The
twelve carry the shipped restrictions VERBATIM, so their semantics have one
owner - `nap.exam_commit`, `nap.exam_need_met`, `nap.crit_worth`, read live
through `nap.EXAM_NEED` - and `CLAUSE_OVERRIDE` names the TWO that diverge,
with `check()` asserting the set is exactly those two. An override table is
how a "verbatim" column quietly stops being verbatim.

AND THE FIRST THING IT SAYS IS THAT THE DAY CANNOT BE PASSED. 0.0 / 0.0 /
0.0 / 0.0 against the peg, |off| 43.25 against a 2.10 bar, and NOT ONE ROW
of three examinations completed at any rung. Every death is an Evaluation,
two thirds of them in the MORNING, and the Evening is reached by nobody.
  IT IS NOT THE PLAYER, and that is checkable rather than asserted: the
model reads 70.5% at Standard with `HP_START` 12 and 13.0% at the
pre-2026-12-29 Targets of 2/3/4, so it wins when given slack. AND EVERY
POLICY READS 0.0% - concentrate, spread, row-order, triage, never - which is
the same proof from the other side: the price of a decision is the gap
between playing it well and refusing to look, and here that gap is zero.
Nothing in the `policy` arm is a statement about the policy.

AND THE BOUNDARY HANDS BACK NOTHING, which no one had noticed. A player
arrives at the Morning with 3.1 AVAILABLE DICE OF 17. `nap.py`'s own comment
has said for weeks that "you arrive at the exam having spent everything";
the shipped exam answers that with a free Preparation die, the queued
Special Recovery and a `recover_color` plus REC between every exam, and the
Master Adept's step 1 says only "Recover 1 further exhausted die per Credit
above your goal" - which pays ZERO for a player who finishes AT their goal -
while step 2 says "Nothing is topped up and nothing is taken away". The book
is not ambiguous: it says the day starts on a fifth of a pool and means it.
  AND PUTTING THE POOL BACK IS WORTH NOTHING ON ITS OWN. The free die, the
queued recovery and a full 17 dice all read 0.0% at every rung. A ONE-OFF
REFILL CANNOT ANSWER A PER-TURN SHORTFALL - what the 17 dice buy is visible
one column over, rows cleared 0.00 to 0.47 and strategy rolls taken 0.4 to
2.1, so the pool is real and second order.

AND 3.1 IS A FACT ABOUT THE DICE AND WAS QUOTED AS THE DIAGNOSIS OF STEP 3,
which it is not - corrected 2027-01-01, on Jon's question, and the correction
is bigger than the figure. KNOWLEDGE IS PAID FROM CREDITS: a paper's own
subject first, then any other, and available dice only as a fallback above
`NAPM_DIE_RESERVE`. `napm._pay()` has always done exactly that. So the
paragraph above is accurate about the POOL and says nothing about the wall,
and 3.1 is in any case the pool at the CONSTRUCTION boundary - by the time a
row is met the player holds 6.8 / 6.4 / 5.8 / 4.5 dice.
  AND THE HARNESS HAD BEEN PRINTING THE REFUTATION SINCE IT WAS WRITTEN.
`arm_shape`'s `kcred` and `kdice` columns read about 4 Credits to half a die
a day at every rung. A figure about the wrong resource sat quoted in the
prose beside a table that disagreed with it, and nothing compared the two
because nothing had to - both were right about their own question. THE SPEND
COLUMNS CANNOT ASK WHETHER A ROW COULD BE PAID, only what paid it, which is
why `python napm.py knowledge` was written the same day:

    rung       al/oth    asks  Credits     dice    Credits  at perfect
                                    held     held      cover   alignment
    Easy        4/2       7.0      2.4      6.8        37%         72%
    Standard    3/2       7.0      2.8      6.4        40%         66%
    Hard        2/1       7.0      3.8      5.8        30%         63%
    Nobulous    2/1+1    10.0      4.1      4.5        15%         39%

"At perfect alignment" gives every Credit in hand the ALIGNED rate, which no
play, deal or policy can beat, so a row short of that column is short by
ARITHMETIC: between a quarter and three fifths of rows are unpayable by
Credits however they are allocated.
  AND READ THAT COLUMN AND NOT THE MEANS. 4.1 Credits at 2 aligned is 8.2
against a 10.0 ask, which reads as "Nobulous is unpayable outright" and is a
statement about MEANS; per row it is payable 39% of the time. A MEAN CANNOT
SAY A ROW IS IMPOSSIBLE - it can only say the average one is short, which is
a number to print rather than a number to fix.
  AND THE RUNG MOVES BOTH HANDLES AT ONCE, which is why Easy and Hard sit so
close. The aligned rate falls 4 / 3 / 2 / 2 while `nap.CREDITS_TO_LEAVE`
rises 3 / 4 / 5 / 7, so Easy holds 2.4 Credits worth 4 each and Hard 3.8
worth 2 - 9.6 against 7.6 of knowledge, for a row asking 7.0 either way.
  TWO ESCAPES ARE CLOSED, MEASURED. The dice fallback is INERT - `die
reserve 3` and `die reserve 10` both read 0.0% at every rung, identical
|off| 43.25, so the reserve of 6 is not what shuts it and opening it
entirely changes nothing. And REFUSING COSTS MORE THAN PAYING: a forfeit is
1 Health a paper against `HP_START` 2, so `forfeit down to 0 Health (the
control)` also reads 0.0%, driving unfinished from 1.66 to 0.05 by giving
the whole row up and dying of it. You cannot pay the row and you cannot
decline it.
  AND IT MOVES WHERE A FIX WOULD GO. Everything below this paragraph - the
recovery sweep, the shape dials, and the candidate `the day alone recovers
12` at |off| 2.33 - is about the DICE pool, which is not the resource step 3
spends. That does not make the sweep wrong, since dice are what rolls
against a Target and the Targets are 63 against a day's ~44. It means the
WALL and the SHORTFALL are two problems and every arm in that file addresses
only the second. The Credit-to-knowledge exchange rate and the subject match
of a randomly dealt row are untouched by all of it.

AND RECOVERY IS THE ONLY AXIS THAT REACHES THE LADDER. One at a time, 600
games a rung: REC 9 reads 62.0 / 47.8 / 36.6 / 13.4, |off| 3.48, and clears
1.22 rows - the only single change that lands near the peg AND has the
papers actually being passed, with Standard 0.3 off its own peg. THREE ZEROS
BESIDE IT ARE THE FINDING:

  - STR IS MEASURABLY INERT. 2, 3 and 4 read 0.0% at every rung with the
    same unfinished count, which CONFIRMS the design's own claim that STR
    buys information and not volume - you cannot commit what you do not
    hold. Do not reach for it as a difficulty dial on this ending.
  - THE TARGETS BARELY MOVE IT, AND THAT CORRECTS THE HAND ARITHMETIC
    RECORDED ABOVE. The vice was read as having two jaws, the clauses
    wanting 6 to 8 and the pool wanting 3 to 4. Only one jaw bites: even
    Targets of 3 / 4 / 5 read 3.5% at Standard. Cutting the Targets is not
    the fix, and the 2026-12-29 move back to 6 / 7 / 8 cost far less than
    this file feared.
  - HP BUYS SURVIVAL AND NOT PASSES. `HP_START` 8 reads 29.2% at Standard
    while clearing 0.00 rows - nine failed papers absorbed. "Survival, not
    passing every paper" becomes "survival, and passing none".

AND RECOVERY IS SWEPT SINCE 2026-12-30 - `napm.py recovery` - WHICH
DISQUALIFIES THE GLOBAL CARRIER OUTRIGHT. `nap.REC_START` is printed on all
six Apprentice cards, so it re-ladders the APPRENTICESHIP, and nobody had
asked what that does to the ending still being measured. Both ladders, 1200
games a rung:

  REC          the exam day                  the SHIPPED Final Exam
  3 (printed)   0.0  0.0  0.0  0.0  43.25    64.6 52.8 38.4 18.8   3.60
  8            33.8 26.0 15.7  3.2  23.58    91.2 83.5 71.8 54.1  31.90
  9            62.0 47.8 36.6 13.4   3.48    90.8 83.2 76.0 56.0  33.27
  11           87.9 77.0 69.6 43.8  26.31    92.7 85.7 79.2 63.0  36.90

REC 9 IS THE BEST CELL IN THE SWEEP AND THE WORST BARGAIN IN IT: it lands the
day at |off| 3.48 and takes the shipped exam to 90.8 / 83.2 / 76.0 / 56.0,
which is not a ladder. The budget arm reported the left column and nothing
had asked for the right one. A LEVER THAT LANDS ONE PHASE BY WRECKING THE
OTHER HAS NOT LANDED ANYTHING.
  SO THE CANDIDATE IS FINALE-ONLY AND IT IS 12: `the day alone recovers 12`
reads 69.7 / 50.3 / 32.9 / 15.2, |off| 2.33 against the 2.10 bar, every rung
within 3.3 points, 1.44 rows of three cleared, apprenticeship untouched - the
only cell found anywhere that lands the ladder without moving a number the
shipped ending is measured through. NOTHING IS PLACED: 2.33 is outside the
bar, five arms sit within two points of each other, and 12 of 17 dice handed
back nine times a day is a REFILL and not a recovery value. Its shape as a
rule is the open question, not its level.
  AND A FLOOR IS THE WEAKER FAMILY BY ARITHMETIC, not by judgement. "Recover
until you hold N" reads better as a rule and returns `N - held` where a flat N
returns N, so it is a SUBSET at every value; a floor of 14 does not reach a
flat 12, because mid-day the player is holding dice and the floor stops paying
exactly then. A floor caps the pool, a count refills it.

AND WHICH DICE COME BACK IS WORTH A WHOLE STEP OF REC, FOR FREE. `nap.html`
grants "your choice of colors" and `nap.recover()` pops the END of the
exhausted pile, which is append order and not a choice. At REC 9 the day
reads 5.5 / 47.8 / 66.7% at Standard picking worst / any / best - A 61-POINT
SPAN over no change to any card, number or rule, which is this phase's whole
skill gradient and larger than anything else in the sweep. It trades against
the level at about one pick for one and a half REC, so every cell quoted is a
PAIR.
  `NAPM_REC_PICK` DEFAULTS TO "any" DELIBERATELY: it is `nap.recover()`'s own
behaviour, so the figures stay comparable with the shipped ladder, and
defaulting to "best" would be TUNING THE PLAYER to make the day look less
broken - the ATT_THREAT_WHEN move exactly, and worth 19 points at Standard.
  AND recover() IS NOT ADVERSE, which was the first guess and was wrong. Over
7,970 calls it returns purple 31.9% against 22.7% of the pile and yellow
16.5% against 23.3%, mean EV 0.801 against the pile's own 0.778 - a slight
tilt TOWARDS the strong dice, because strong dice are committed more often and
sit nearer the end of the pile. The gap to "best" is a choice going
UNEXERCISED, not one being made badly. Nor is "best" free: it concentrates the
pool to 75% purple-and-blue against 65% and the restriction clauses push back,
1.15 unanswerable clauses a roll against 1.05.

AND THAT ONE IS NOT ABOUT THIS ENDING AT ALL. The same probe on the SHIPPED
Final Exam reads 64.6 / 52.8 / 38.4 / 18.8 as `nap.py` has it and 77.5 / 62.8
/ 52.5 / 28.0 for a player who chooses - |off| 3.60 to 11.94, +9 to +14 at
EVERY rung, more than a whole difficulty step. SO NAP'S PUBLISHED LADDER IS A
FIGURE ABOUT A PLAYER WHO DOES NOT TAKE A CHOICE THE RULES GRANT.
  AND JON LEFT IT AS IT IS ON 2026-12-31, ASKED DIRECTLY. So this is a CLOSED
question and not an open one: `nap.recover()` keeps its pop, `NAPM_REC_PICK`
keeps its "any" default, 64.7 / 50.2 / 41.2 / 21.3 stands, and the published
figure is the claim that real players do not optimise their recovery. DO NOT
RE-OPEN IT ON THE STRENGTH OF THE SAME SWEEP, which any later recovery sweep
will reproduce - the +9 to +14 is still there and is still not a reason. Same
shape as `FINALE_COMMIT_MARGIN` at 1.0: a sweep that reproduces a measured
gap has not reproduced the decision about it.
  WHAT IS STILL LIVE IS THE INTERVAL, not the default. "best" and "worst" stay
as measuring arms, because the 61-point span at Standard is what prices the
PHASE's skill gradient and that question was never the one asked.

AND STEP 5 IS THE OTHER SIDE OF THE SAME BUDGET. Sparing the dice that SCORED
is worth +34 at Standard (REC 9: 91.8 / 82.3 / 72.8 / 42.9) and sparing the
dice on a paper you FINISHED +32 - far too strong beside a landed level, and
nowhere near enough on its own at the printed REC (10.2 / 6.2 / 2.3 / 0.8).
Read them as WHY the level has to be so high: step 5 takes everything, so REC
is paying for a sweep that spares nothing.
  AND THE INVARIANT IS PRINTED BECAUSE IT CAUGHT A BUG. A narrower sweep can
never read worse than `all`. The first version of those readings sent a spared
die to NEITHER pile - the commitment had already taken it out of `available` -
so it was deleted, and a strictly more generous rule measured 0.0% against the
printed sweep's 66.7%. A dial that can only be generous and measures as
ruinous is a bug report and not a finding.

AND EVERY SHAPE DIAL IS RUN TWICE, at the printed REC 3 and again at a live
REC 9, because all six read 0.0% at the printed one. A dial measured in a game
nobody wins has not been measured. Priced at REC 9, Special Recovery every
phase is +14 at Standard and letting the player choose its colour +16, and
both stack ON TOP of a level rather than replacing one - so no shape dial
substitutes for the level.

AND A DAY-ONLY RECOVERY IS 35 POINTS WEAKER THAN THE APPRENTICE CARD'S at
Standard (600 games a rung, one stream: REC 9 global 52.5%, `NAPM_REC` 9
day-only 17.0%; the 1200-game arm carries 6 / 8 / 10 and not 9), because the
card's REC does double duty: it feeds the apprenticeship too, so a player
arrives with more dice, more Credits and more Health. THAT IS THE AWKWARD
PART - the lever that works is the one printed on six cards and shared with
the phase every published NAP figure's construction was measured through,
and the lever that is safely finale-only is the weak one. The closest cell
found is `day REC 10 + Targets 5 / 6 / 7` at |off| 2.38, clearing 1.39 rows.
NOTHING IS PLACED: a sweep cannot place a cell, and every candidate is a
printed number or a line of `rules/nap.html`.

A SECOND BOOK IS RIGHT HERE AND WAS WRONG FOR AoS, and the difference is
the only thing that licenses it. AoS's attrition book went because the
ending was the real one and `aos.html` was the stale one; `nap.html` is
NOT stale. A second book is the right shape for a DRAFT ending beside a
shipped one and the wrong shape for THE ending.
  AND SINCE 2026-12-28 IT IS BOTH AT ONCE, which is the uncomfortable
part. The Master Adept is the only ending the button deals, so by that
sentence's own test it should be a chapter of `nap.html` - and `nap.html`
is still the calibrated game, so by the other half it should not. The
licence above has run out and nothing has replaced it. Read the paragraph
at the head of this section for which way it can close; do not resolve it
by editing this sentence.

NOTHING MODELS THE MASTER ADEPT. Every NAP figure in this repository is
the Final Exam's. The design's own numbers are arithmetic from its rules,
and the one finding so far is arithmetic too: Credits needed per
examination, `ceil(requirement / aligned)`, come to 3/4/5/5 against goals
of 3/4/5/7, so three rungs have EXACTLY ENOUGH and allocation is forced.
A +1 knowledge surcharge at Nobulous makes the trio 12 and costs 7, which
is exactly its goal. +0 spare is the one value with neither a decision nor
pressure in it.

FOUR THINGS WENT WRONG BUILDING IT, each the shape this file already
names, and the first is new:

  - `step()` ONLY QUEUES. `run()` is what starts the pump, and
    `startMasterAdept` had no `run()`: four steps sat in `QUEUE`, nothing
    was dealt, and because `pump()` is ALSO what reports a step's error, a
    function that never pumps cannot even complain. The button set its
    flag, swapped the rulebook and left the table untouched - which reads
    exactly like a deal nobody wrote. Every other setup in `lua.lua` ends
    with that line. AND A WRONG DIAGNOSIS WENT IN FIRST: the loop was
    rewritten from `repeat ... until` on the theory that `test_setup.py`
    reads the Lua rather than running it. It embeds a real Lua through
    `lupa`. Check what a harness IS before blaming a construct.
  - A SHORT DECK LABEL THAT PREFIXES A LONGER ONE. The reference deck was
    `'Master Adept'`, and `'Master Adept ` appears inside
    `'Master Adept Examinations'`. `check_app_sync.py` refuses that
    outright and should: the BAT Tier II bug looked for `"Upgrades "`
    among cards called `"Upgrade N"`, removed nothing, and added six cards
    to a full deck, SILENTLY. It is `'Master Adept Reference'` now.
  - A COMMENT INSIDE A LITERAL A REGEX READS. The `IN_THE_BAG` note went
    between the braces, and `check_app_sync.py` parses that table with a
    regex - so it reported the comment's own words as a deck nothing
    deals. Comments go ABOVE a table a check reads.
  - AND THE DECKS HAD TO JOIN `IN_THE_BAG` AT ALL, which is what made the
    deal fail in the first place: `deckOut` found neither until they were
    declared there. Same miss as the AoS kit's, which went a day with the
    suite a deck short.

WHAT STILL CANNOT SEE THESE CARDS. `check_cards.py` imports the build
scripts and these render under `if __name__ == '__main__'`, so its ink
pass reads 287 cards in 40 decks with the Master Adept's 14 outside it -
the same hole `build_aosfinale.py` has, named in that file. And
`audit_pnp.py`'s PAGE pass reads the four `print-and-play/` booklets, so
a kit deck with its own booklet is not cell-audited at all; `KIT_PREFIXES`
exempts sections 1 and 2, section 3 still colour checks the backs, and
section 4 simply never reaches them. `build_napmaster.py`'s `verify()` -
each card's words on its own page - is what stands in its place.

AND THE BOOKLET REACHES `print-and-play/` SINCE 2026-12-30, and for four
days it did not. `deploy.py` builds its PnP copy list from `pack.GAMES`, and
a kit deck is outside `GAMES` on purpose, so `out/NAPM_Kit_PnP.pdf` was
merged, promoted nowhere and shipped to no box: the Master Adept's 14 cards
were in the mod, on the sheets and in every manifest, and in no booklet a
player could print. THE WAKE-UP CARD ONE LEVEL UP - that deck was right in
every source and in no `pack.GAMES`; this booklet was right in `out/` and in
no copy list.
  `KIT_PNP` IS A NAMED LIST AND NOT A GLOB, for the reason this file gives
about `--prune`: a glob of `out/*_Kit_PnP.pdf` would go on shipping a retired
kit's leftover booklet for ever, because stopping a render does not delete
the file. The price of naming them is that the next kit needs an edit in
`deploy.py` - which is exactly what went wrong here - so `_check_kits()`
makes that edit A RED CHECK INSTEAD OF A MISSING BOOKLET: it refuses to
promote when a kit booklet in `out/` is unlisted, when a listed one was never
built, or when `PNP_CONTENTS.txt` does not name one that is shipping. All
three arms were proved to reject. It runs BEFORE anything is copied, because
a guard that lets the promote finish and prints success underneath is not a
guard.
  AND `pack.py` WRITES THEM INTO THE CONTENTS FILE, which is the only thing
that tells a player the booklet is there. So run `pack.py` AFTER the kit
builders; the third arm above is what says so when you don't.
  `check_app_sync.py` HOLDS THE WIRING AND NOT THE FILES, since
`print-and-play/` is gitignored and that check is offline: five places -
the list, the guard, the call, the prune keep-set and `pack.py`'s section -
and dropping any one of them stops the booklet shipping silently.

AND THE BOOKLET IS THE PRICE OF STAYING OUT OF `pack.GAMES`. Being in
`GAMES` makes `check_app_sync.py` require a `catalog.json` entry, and
`catalog.json` is written into `playtest/dist/`, the FROZEN lab - the AoS
kit paid that on 2026-12-27 and the lab's catalog moved under it. A draft
beside a calibrated ending is not worth moving the lab for. But a deck in
no booklet is a deck nobody can PRINT, which is the Wake-Up card exactly,
so `build_napmaster.py` merges `out/NAPM_Kit_PnP.pdf` with pypdf. If the
Master Adept is ever adopted, these decks join `pack.GAMES` in the same
change that rewrites `rules/nap.html`, and that merge goes with the
exemption.

Run `coverage.py` before trusting any statement in this repository about
what is or is not modelled, including the ones in `simulation/README.md` and
in the model docstrings. It asserts every claim against the live modules and
fails when one goes stale; four such comments were wrong on 2026-11-06 and
`audit.py` had two of them written into its own output. A firing rate from
`audit.py` means nothing for a card `coverage.py` says was never implemented.

Write a coverage claim as a predicate that a NAME cannot satisfy. Three
claims have passed while the card did nothing, each because the predicate
counted entries in a table instead of call sites in the source: Packet
Sniffer, "banish" on three Programs, and Redundant Organs. `coverage.fires`
and `coverage.reads` are the right shape; `len()` of a card table is not.

Every model change of 2026-11-06 carries a dial that restores the behaviour
the figures published before it were measured through - `REDUNDANT_SAVES`,
`EXAM_RESTRICTIONS`, `COLOR_RULE_ON_SUCCESS`, `FOLLOWING_EFFECTS`,
`IMPOSTER_EFFECTS`, `DEVIOUS_IGNORE_SETBACK`, `CORRUPT_MODE`,
`BACKDOOR_CLAIM`, `BACKDOOR_COSTS_REWARD`, `BACKDOOR_WHEN`, `HERO`. Use
them to reproduce an old number rather than assuming a grid drifted.

SET A TIER FIRST, or ten of the eleven do nothing. Backdoor, corruption,
Imposter Tasks and Devious Opportunities are NRJ overlay content, and
`tier="none"` is the DEFAULT in both `aos.run` and `nap.run`, so at the
default eight of these dials read +0.00 and look broken. Measured
2026-12-18 in `simulation/dialive.txt`: all nine testable dials are alive
at Tier III, where `CORRUPT_MODE` is worth -13.80 and `BACKDOOR_CLAIM`
+9.52 - more than the whole width of the difficulty band - and only
`EXAM_RESTRICTIONS` moves at no tier. A zero means "did not act here",
never "cannot act".

AND `REDUNDANT_SAVES` IS NOT ON THE LIST ANY MORE, whatever this paragraph
used to promise: it exists in `bat.py` alone, which has been retired since
2026-11-20, and `batrev.py` - BAT's model of record - has no such dial. It
restores a behaviour of a game that is not the game.

A DECK CAN BE RIGHT IN EVERY SOURCE AND STILL NOT BE PRINTED. The Wake-Up
card was in `build_bat.py`, `CARD_MANIFEST.txt`, `tts/decks.py`, the lab's
catalog and `rules/bat.html`'s component list, and it was in no
print-and-play at all until 2026-12-10, because `pack.py`'s `GAMES` is the
one list that decides what a player can print and nothing compared it. Every
registry check passed while BAT shipped 57 cards for a 58-card game. The same
thing had already happened to the Prototyrant Systems cards. `pack.py` is in
`check_app_sync.py`'s comparison now, both ways round, and `audit_pnp.py`
reads the PDFs themselves - but the cheap habit is to add a deck to `GAMES`
in the same change that renders it.

AND THE SET COUNTS ITSELF IN TWO PLACES A CHECK NOW READS: each rulebook's
Components list and the README's table. Both were wrong the same day. The
counts are summed from the prose rather than from a total kept beside it, so
rewording a component line past what the parser reads fails the check instead
of drifting - which is the point. If you reword one, run `check_app_sync.py`.

Nothing copies `generator/out/` into the shipping trees except `deploy.py`, so
run it after any rebuild; `--prune` removes output a renamed or dropped deck
left behind. Rendering is byte reproducible — re-rendering a family with
nothing changed rewrites nothing in `out/` — so a noisy diff means you really
did change something.

The card generator has environment-specific output paths; inspect `gen.py`
before rebuilding on a new machine.

## Dependencies

`requirements.txt` lists them and says which script needs which. Two cannot be
installed by pip and both fail without naming themselves:

- **WeasyPrint's GTK libraries** are found through `PATH`, not through Python.
  Without them any script that imports WeasyPrint - `build_*.py`,
  `check_cards.py`, `rules/build.py` - dies with `OSError: cannot load library
  'libgobject-2.0-0'`, which reads as a broken install. On this machine:

  ```bash
  PATH="/c/Users/weeks/miniforge3/Library/bin:$PATH"
  ```

- **`pdftoppm`** (poppler-utils) must be on `PATH`; `gen.py` shells out to it.

Nothing a player touches needs any of this. The lab is static files, the
sheets and PDFs are committed, and `simulation/` is pure Python.

Run `build_nap.py` before `build_nrj.py` into a fresh output directory: NRJ's
Imposter Tasks and Devious Opportunities print NAP's Assignment back and
`make_back` has to have built it first.

Card geometry has ONE owner, `gen.py` - `PORTRAIT`, `LANDSCAPE`, `DPI` and
`CARD_INSET_MM`. `build_catalog.py` publishes each deck's real cell size and
gutter into `catalog.json`, and the lab reads them from there. Do not
reintroduce a pixel literal anywhere else; `check_app_sync.py` now checks all
three agree.

So does the header: `gen.HDR_STYLES` says what each family really prints
(title sizes, subtitle size, extra side padding) and `gen.HDR_H_MM` is the one
depth every card's colour band gets. If a build script overrides a header size
or padding in its own stylesheet, add a style there and pass its name to
`title_cls`/`hdr_fit` - otherwise titles are measured against a card that does
not exist, and they wrap.
