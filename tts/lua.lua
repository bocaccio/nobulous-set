--=====================================================================
-- THE NOBULOUS SET  --  Tabletop Simulator control script
--
-- Setup only. It deals the cards and holds the counters; it never
-- enforces a rule in play, so you can always do whatever you like.
--
-- FOUR BAGS HOLD EVERY CARD, one per game, along the back rail. A setup
-- button takes out what that game needs, performs the printed setup --
-- the random mixes AND the tier swaps -- and leaves everything else in
-- the bag. Nothing is parked on the table "ready to be sorted by hand".
--
-- BOX, HOME, NAP_CREDIT, EXHIBIT_BLOCK and IMP_POOL are GENERATED above
-- this line by build_mod.py and are not in this file: the box GUIDs come
-- from the save it is building, the two card-index tables are read out of
-- generator/build_nap.py and generator/build_nrj.py so that a reordered
-- card table cannot leave a stale index behind here, and the Research
-- Pool's retain caps out of simulation/finale.py, which is where the
-- rulebook and the lab take theirs from too.
--=====================================================================

STATE = { game = nil, difficulty = 'Standard', tier = 0,
          splices = 0, credits = 0, session = 0, backdoors = 0,
          -- Which number was last typed over the Chip, so the trim
          -- control can re-turn it to the colour you are judging.
          chip = 1,
          -- Which rulebook the corner is showing, so a setup does not
          -- respawn the object to load what is already in it.
          rules = 'BAT',
          -- WHICH CHARACTER EACH GAME IS SHOWING. One entry per game
          -- that has a choice, because the choice outlives the setup:
          -- press Set up AoS after picking the Compiler and you want
          -- the Compiler, not whoever is first in the list.
          pick = { NAP = 1, AoS = 1, IMP = 1 },
          -- WHETHER THE LAST PART HAS BEEN STARTED. The finale button
          -- deals cards and shuffles decks, so it is a thing you do
          -- once; this is what takes it off the panel afterwards.
          --
          -- FALSE AND NOT NIL, deliberately: a nil default is a key
          -- that does not EXIST, so restoreState's `pairs(STATE)` loop
          -- would never yield it and it would not survive a reload.
          -- That is exactly what happened to `game`, which needs a
          -- line of its own down there to this day.
          finale = false,
          -- `ending` AND `napm` SAT HERE FOR ONE DAY, 2026-12-28, and
          -- are worth a line: which NAP ending the finale button would
          -- deal, and whether the draft one had been started. NAP has
          -- one ending again - the Master Adept - so there is nothing
          -- for the first to choose between, and STATE.finale is the
          -- second. `draft` went the same way for AoS on 2026-12-27.
          -- `draft` SAT HERE UNTIL 2026-12-27, and it is worth saying
          -- what it was for: which ENDING had been started, because the
          -- attrition finale had a rulebook of its own and refreshPanel
          -- reloads the corner from rulesWanted() on every bump, so
          -- without a saved flag the book swapped back to the shipped
          -- AoS rules the first time any counter moved. The finale is in
          -- rules/aos.html now and AoS has one book, so there is nothing
          -- left for the flag to choose between.
          -- What the dial face was last set to, the way chip is what
          -- the colour face was last set to.
          dial = 0 }

-- THE PRINTED NUMBERS, in one place. This script enforces nothing; it only
-- SAYS them, which is exactly how they drifted - every one below used to be
-- a hand copy inside the function that announced it. generator/
-- check_app_sync.py now holds these four tables against bat.DIFFICULTY,
-- nap.LEVELS, aos.LEVELS and the finale table in rules/nrj.html.
LEVELS = { 'Easy', 'Standard', 'Hard', 'Nobulous' }
-- BAT: the Specimens that go into the old Tyrant's carcass, and the
-- ROUNDS the Rats get in the battle. {specimens, rounds}.
--
-- THE SCAVENGED-TYRANT DESIGN, 2026-11-20. The old Tyrant has no
-- Health of any kind now - no core and no outer layer: its bulk IS its
-- wall of Splices, and the one Health in the game is the
-- PROTOTYRANT's, shared by all four Rats and starting at 12 on every
-- rung. The carcass is 13 Splices on every rung too, because a deck card
-- is a whole Splice - a whole attack out of ten rounds - and the rungs
-- could not be spaced with it.
--
-- SO THE LADDER IS THE CLOCK. simulation/batrev.py measures a round at
-- nine to fourteen points of win rate for a good lab, which is a step
-- fine enough to build four rungs out of: a great lab reads about
-- 65 / 47 / 37 / 22 across these four. Nobulous lands on the eight
-- rounds printed BAT used to give everybody.
BAT_DIFF = { Easy = {7, 12}, Standard = {7, 10}, Hard = {7, 9}, Nobulous = {8, 8} }
-- NAP: the Credit goal, and how many Setbacks are in the Assignment deck.
-- (Credit goal, Setbacks shuffled in).  64.5 / 50.0 / 35.4 / 21.8 solo,
-- six Apprentices, 20,004 games a cell, against the target in
-- simulation/peg.py - BAT's great third on the normal wake, 70.5 / 50.4 /
-- 38.5 / 21.2 - which is -6.0 / -0.4 / -3.1 / +0.6.
-- NOBULOUS WENT 6 TO 7 CREDITS ON 2026-11-27 AND IT STANDS: it was 4.5
-- points too easy and it lands at +0.6. EASY WENT 3 TO 2 THE SAME DAY AND
-- CAME BACK THE SAME EVENING, so the goal here reads 3 again.
-- EASY'S -6.0 IS DELIBERATE and peg.DELIBERATE records it as such. The
-- target compares an unconditional NAP rate against BAT's BEST third, and
-- the community band - the only external part of it - pins Standard and
-- says nothing at Easy. A low-to-mid-sixties Easy is a choice, not an
-- error, and AoS reads 66.4% there.
-- WHY 2 CREDITS CAME BACK: at 2/2 Easy read 72.5% solo, nearer the target,
-- but its campaign went flat. Tier II held 81% of its own solo cell where
-- Standard holds 68%, Hard 66% and Nobulous 65%; at 3/2 it holds 72%.
-- NEITHER SETBACK COUNT HAS MOVED SINCE 2026-11-25, so the sixth printed
-- Setback card is still unspent and no card is reprinted.
-- EVERY RUNG CARRIES AT LEAST TWO SETBACKS, which is what keeps Tier I's
-- one-for-one swap from simply adding three cards to a rung that had
-- none - see LEVELS in simulation/nap.py.
-- AND THE SETBACK AXIS IS DEAD AT EASY: the swap floors at none, so 3/1
-- and 3/2 are the same rung in campaign play and differ only in solo.
-- The Credit is the only dial that reaches the campaign on the soft half,
-- which is why it was the wrong one to touch this time.
NAP_DIFF = { Easy = {3, 2}, Standard = {4, 3}, Hard = {5, 3}, Nobulous = {7, 5} }
-- AoS: the 10-Program mix, Routine / Specialized / Unstable / Volatile.
-- FOUR DECKS SINCE 2026-11-25, and ten cards rather than eight: eight
-- could not cover four colours. No count here is fixed any more - the
-- single-substitution ladder and the pin on Specialized both came off the
-- same day, so Volatile deals at TWO rungs and Specialized moves.
-- THE TWO ENDS STEPPED 2026-11-27 so that Specialized AND Unstable both
-- deal at all four rungs: Easy 4/3/3/0 -> 5/2/3/0 and Nobulous 0/3/3/4 ->
-- 0/2/3/5. Both ends are nearer the target and both re-deal more often,
-- because Specialized is what satisfies the colour floor - the whole grid
-- is simulation/aosgrid.py. aos.LEVELS is the owner and check_app_sync.py
-- holds this against it.
AOS_MIX = { Easy = {5, 2, 3, 0}, Standard = {1, 4, 5, 0},
            Hard = {0, 4, 4, 2}, Nobulous = {0, 2, 3, 5} }
-- The finale: dice that START exhausted, Yellow / Green / Blue / Purple.
-- Red is never one of them - session 5 allows only Red and Yellow.
IMP_TIRED = { Easy = {3, 3, 3, 3}, Standard = {3, 3, 4, 4},
              Hard = {3, 3, 4, 4}, Nobulous = {3, 3, 4, 4} }
-- AND THE SECOND AXIS. The dice stop at fourteen because the attention
-- opens Yellow+Green and a rung that took every yellow and every green
-- would open with nothing it may apply. Health carries the last two
-- rungs: a ceiling, not a point of damage - nothing recovers past it.
IMP_HEALTH = { Easy = 5, Standard = 5, Hard = 4, Nobulous = 3 }
-- The Council's attention advances one step at the end of every session, so
-- it is derived from the clock rather than tracked by hand.
ATTENTION = { 'Yellow', 'Green', 'Blue', 'Purple', 'Red' }

-- TYPING A NUMBER OVER THE CHIP turns it to that colour, the way a
-- number turns a die. 1 to 5 are the colours in the order above.
--
-- THE FIVE ANGLES ARE THE ONLY THING TO ADJUST if a number lands on the
-- wrong colour: where the art's zero sits is not something a script can
-- know, and five segments are 72 degrees apart.
--
-- CHIP_FACE and CHIP_FACE_Z are both GENERATED from build_mod.py,
-- because the dial's rotation values in the save and the angles this
-- script turns it to have to be the same numbers. They were not,
-- twice: first the values went round in steps of 72 from zero while
-- the script had its own table, then the face was written down here as
-- 180 - the token's MIRRORED underside, which shows a dial running the
-- wrong way round and reads as a trim that has drifted.

-- The dial's other face is REAL now, and generated: CHIP_DIAL holds
-- the angle that brings each of its 0-20 numbers to the player's
-- edge, measured off the scan, and CHIP_DIAL_Z is which way up it
-- is. What used to stand here was CHIP_NUM - five angles for a
-- 'number side' that did not exist, because a Custom_Token carries
-- one image and shows it mirrored underneath.

PANEL = nil
chr39 = string.char(39)
FACEUP = {0, 180, 0}
FACEDOWN = {0, 180, 180}
-- WHERE EVERYTHING GOES. FELT, ROW_CHAR, ROW_MAIN, ROW_SIDE, ROW_TIER
-- and ROW_PITCH are all GENERATED by build_mod.py from the felt Jon
-- measured with the Mat controls and the one card scale there.
--
-- They were four literals here - 14.8, 5.7, -3.1, -11.9 - that fitted
-- a table 1.5 units deeper than the real one, which is how the bottom
-- row of dice came to hang over the back edge. A row is the thing to
-- move by changing the card scale or the felt, not by editing four
-- numbers in a comment that says they are multiples of a card.
--
--   ROW_CHAR  characters, flush with the back edge (landscape there)
--   ROW_MAIN  the decks you draw from
--   ROW_SIDE  mats, slots and the Research Pool
--   ROW_TIER  what a tier adds; the dice take everything below it

-- A single card a tier deals sits out at the right, on the SIDE row
-- rather than the tier row: the tier row is the lowest cards on the
-- table, and keeping it clear at the right-hand end is what gives the
-- exhausted dice the whole bottom band.
TIER_X = 24.0

-- THE LEFT-HAND CARD COLUMN, one number for all four games. A
-- landscape card against the left edge with a 0.3 margin: BAT's Lab
-- Rats, AoS's Technician, NAP's Apprentice and the Imposter all stand
-- here, so the four tables open the same way and a change of card
-- scale moves all four together.
CHAR_X = FELT.x0 + 0.30 + CARD_L / 2

-- Staging points for a card or deck on its way home or into a merge. They
-- sit OVER the table, not past its edge: a deck that waits a step beyond
-- the rim is a deck falling on the floor. They are spread out so decks
-- merged in the same step do not land on each other.
-- THE STAGING BAND. A deck being built is held in the air here while
-- cards are moved between decks, and it used to be held over ROW_TIER
-- - which is where AoS spreads the Research Notes and the Imposter
-- scenario the Backdoor Routines. A card that never makes it into a
-- bag falls out of the air onto whatever is below, and Jon found an
-- Apprentice in the middle of the table that way.
--
-- A MARGIN, NOT A MECHANISM. putHome keeps trying until the bag takes
-- the card, which is what actually stops this; the band is below every
-- row so that the rare card which defeats even that lands on bare felt
-- instead of in the middle of a row, where it reads as a card the
-- setup dealt. check_app_sync.py holds it below the lowest row.
-- SIX SLOTS, AND OFF IS ONE OF THEM.
--
-- OFF WAS pad(3) - the same three numbers - and every takeObject in
-- this script drops its card at OFF on the way to wherever it is
-- going. So a deck parked on pad(3) spent the step with cards landing
-- on top of it, and AoS parked the Specialized Programs there: Jon's
-- table came out with a correct 8-card Program deck AND five of its
-- own cards lying in the staging band, one copy in the deck and one
-- on the felt. Nothing about the deck was wrong, which is why nothing
-- that reads a deck could see it.
--
-- Derived rather than typed, so the two cannot be made to coincide
-- again: OFF takes the leftmost slot and pad() hands out the rest.
--
-- FIVE SLOTS, NOT SIX. pad() is called with four distinct numbers and
-- never has been with more, so the band is as wide as it always was
-- and OFF simply has one of the slots. Six would have pushed its
-- right-hand end out under BAT's Dial and the plate beside it, which
-- stood in this same strip while BAT had four rows of cards above it.
-- Both moved up to the bottom card row on 2026-11-21 and the band is
-- clear of them now, but five slots is still all anything asks for.
BAND_PITCH = CARD_W + 1.0
BAND_PADS = 4
function pad(i) return {(i - BAND_PADS / 2) * BAND_PITCH, 14, OFF_Z} end

OFF_Z = FELT.z0 + 2.0
OFF = {-(BAND_PADS / 2) * BAND_PITCH, 14, OFF_Z}
-- AND IT IS ONLY AS WIDE AS THE SPOTS THEMSELVES. OFF and pad() share
-- one row of six; past that the band is ordinary felt, which is where
-- BAT stands its Dial. Reading the band as the whole row called that
-- Dial a stranded card.
OFF_X = (BAND_PADS / 2) * BAND_PITCH + CARD_W / 2

-- ------------------------------------------------------------ the BAT table
-- TWO SIDES AND A MIDDLE, with the Rats along the top. Jon's layout of
-- 2026-11-21: the Prototyrant's cards down the left, the old Tyrant's
-- down the right, and what the lab turns over between them.
--
-- IT IS THE RULEBOOK'S OWN SHAPE. "Thirteen Splices on the carcass:
-- every one is either removed by the rats and grafted onto your
-- Prototyrant or retained by the old Tyrant" - and "One carcass, two
-- halves" is the book's own label on that box. So each half gets a
-- side of the table, each side gets a pile and a space for what that
-- pile reveals, and each side gets its own discard under its own pile.
-- A card's x says whose it is.
--   RE-QUOTED 2026-12-04. It had said "thirteen parts go in and
-- thirteen come out ... reclaimed by the old Tyrant", which the book
-- stopped saying in two steps - parts became Splices, and RECLAIMED
-- became RETAINED on 2026-11-30. A comment in quotation marks is a
-- claim about another file and rots like any other.
--
-- WHAT THIS REPLACES. Four Rats ran DOWN the left with three Upgrade
-- spaces each, because the printed game gave a Rat its own Upgrades;
-- the scavenged-Tyrant design retired that rule, which left four rows
-- of a grid holding two piles and a lot of felt. The Rats are a row at
-- the top now - "Place all four Rats in a row", rules/bat.html's setup
-- - and the rows below them are the game's, not theirs.
--
-- THE ROWS ARE THE SHARED ONES. ROW_CHAR, ROW_MAIN, ROW_SIDE and
-- ROW_TIER are generated by build_mod.py from the felt Jon measured,
-- and all four games use them; BAT used to carry a grid of its own
-- pitched at 7.82, which is why its bottom row sat where the dice band
-- starts. Now a Rat is on ROW_CHAR like every other character card in
-- the set, and the three card rows are the three the felt is drawn for.
BAT_COL = CARD_W - 0.02

-- THE RATS ALONG THE TOP, each with its own four dice beside it. A Lab
-- Rat is a LANDSCAPE card, so it is CARD_L across and CARD_W deep, and
-- a slot holds the card and a 2x2 block of dice: 8.21 + 0.2 + 3.8 is
-- 12.2 of the 13.88 four slots divide the felt into.
--
-- THE DICE MOVED BESIDE THE CARD, not under it. They were in the band
-- between one Rat and the next while the Rats were a column; a row of
-- Rats has 1.26 units between the card's bottom edge and the top of the
-- row below, and a die is 1.62 across. Beside it there is room.
BAT_RAT_PITCH = (FELT.x1 - FELT.x0 - 1.0) / 4
-- The card sits left of its slot's centre so the dice have the right
-- of it; BAT_RAT_IN is how far.
BAT_RAT_IN = 2.95
-- ...WHICH MAKES THE SLOT LOPSIDED, so the ROW is nudged back by half
-- the difference. A slot reaches BAT_RAT_IN + CARD_L / 2 to the left
-- of its centre and only as far as the outer die to the right of it,
-- and four slots pitched off their own centres put 0.4 of felt beyond
-- the first Rat and 2.6 beyond the last one's dice. Centred on what
-- the slot actually holds, both margins come out at 1.5.
-- A FUNCTION, because it is measured off the dice block and that is
-- declared at the foot of this section: a constant here would read
-- BAT_DIE_OUT before it exists and come out nil.
function batRatMid()
  return (BAT_RAT_IN + CARD_L / 2
          - (BAT_DIE_OUT + (BAT_DIE_COLS - 1) * BAT_DIE_PITCH
             + 0.45 * DIE_SCALE)) / 2
end
function batRatSlot(i)
  return (i - 2.5) * BAT_RAT_PITCH + batRatMid()
end
function batRatX(i) return batRatSlot(i) - BAT_RAT_IN end
-- ...AND EVERY RAT KEEPS THE SAME Z, which is what makes it a row. The
-- argument is ignored and kept, because a Rat is still addressed by
-- number everywhere else and a one-argument call reads as "Rat i".
function batRatZ(_) return ROW_CHAR end

-- THREE CARD ROWS UNDER THEM, the felt's own.
BAT_ROW_Z = { ROW_MAIN, ROW_SIDE, ROW_TIER }
function batRowZ(r) return BAT_ROW_Z[r] or BAT_ROW_Z[1] end
BAT_ROWS = 4                     -- Lab Rats, which is what still counts

-- THE MIDDLE, three card spaces centred on the table: the lab's clock
-- on the top row, the battle's own cards below it, and what a tier
-- deals on the bottom one.
BAT_RIGHT1 = -BAT_COL
function batRightX(k) return BAT_RIGHT1 + (k - 1) * BAT_COL end

-- THE TWO SIDES, mirrored about that middle. Each is a pile, the cards
-- that pile reveals, and a discard under the pile.
--
-- A REVEAL SPACE IS TWO CARDS WIDE on both sides, because both reveal
-- two: "Reveal 2 Splices from the Carcass deck" in the lab, and
-- "Reveal two grafts from the Prototyrant's pile" in the battle. The
-- graft you set aside sits in the same space as the one you exposed,
-- which is why there is no set-aside space any more - two cards, one
-- box, and which is which is which one you are using.
BAT_SHOW_HW = (2 * BAT_COL - 0.25) / 2
BAT_SHOW_X = 14.75               -- what each side reveals, inboard
BAT_DECK_X = 23.65               -- its pile, outboard
BAT_DECK_ROW, BAT_TRASH_ROW = 1, 3
function batGraftShowX() return -BAT_SHOW_X end
function batGraftDeckX() return -BAT_DECK_X end
function batTyrantShowX() return BAT_SHOW_X end
function batTyrantDeckX() return BAT_DECK_X end
-- AND A SECOND PILE ON THE TYRANT'S HALF, 2026-11-30, Jon's call: the
-- Splices the Rats DESTROY, beside the ones a failure retains. The two
-- are the two ways a Splice leaves the wall and only one of them had a
-- space, so the destroyed ones were going on the felt wherever there
-- was room. Inboard of the retained pile, on the same row, because the
-- row already reads outward as "what left the game this way".
function batSpliceTrashX() return BAT_DECK_X - BAT_COL end

-- AND A TRAY OF DICE UNDER EACH SIDE, as wide as the two card spaces
-- above it: the shared battle pool under the Prototyrant's cards, the
-- old Tyrant's six under its own. Jon's call - the pool belongs to the
-- Rats' corner of the table and the Tyrant's bag to the Tyrant's.
BAT_TRAY_X = 17.73
BAT_TRAY_HW = 8.72
BAT_TRAY_HD = 2.60
function batTrayZ() return batRowZ(2) end

-- A drawn space is the pitch less a hair, not a card, so a card
-- overhangs its box by a tenth the way NAP's do.
BAT_BOX_HW = (BAT_COL - 0.25) / 2
BAT_BOX_HD = (ROW_PITCH - 0.25) / 2
BAT_WIDE_HW = (2 * BAT_COL - 0.25) / 2

-- WHICH COLUMN IS WHICH IN THE MIDDLE.
--
-- ROW 1 IS THE CLOCK. "Build the Experiment deck: shuffle the 20
-- Experiments and deal 8... You will resolve six, seven or eight
-- Experiments, and you will not know which." The deck is the lab's
-- timer, so it reads left to right in the direction it is dealt: the
-- deck, the card it turned over, and the pile of cards it is done with.
BAT_EXPERIMENTS, BAT_EXP_UP, BAT_EXP_DISCARD = 1, 2, 3
-- ROW 2 IS THE BATTLE'S. The Attack deck, the discard whose top card
-- is face up and sets the commit colour, and the dice that are out of
-- the game. "That dot is the commit colour. The one that counts is on
-- the top card of the Attack discard."
-- Two of the middle's three columns on the battle row; the third
-- was the banished dice until 2026-11-30 and is free now.
BAT_ATTACK_DECK, BAT_ATTACK_UP = 1, 2
-- ROW 3 IS WHAT A TIER DEALS - cards you keep in front of you for the
-- whole game rather than cards that pass through a turn.
--
-- THE SIX RESEARCH NOTES ARE ONE FACE-UP STACK. rules/nrj.html: "Lay
-- the 6 Research Notes face-up near the table." A row of six is 35
-- units wide;
-- there is no 35 units anywhere on this table. Spread the stack when
-- you want to read them, the way the Apprentices are a stack you
-- choose out of.
BAT_PROTOCOL, BAT_NOTES = 1, 2

-- The old Tyrant's carcass: 13 Splices on every rung.
BAT_CARCASS = 13

-- AND HOW MANY SPECIMENS ARE PRINTED, which is not how many a rung
-- uses: "8 Specimen cards" in the components, 5, 7, 7 or 8 of them in
-- the carcass by difficulty. The setup deals all eight and puts the
-- surplus back, so this is the deck's size and BAT_DIFF holds the
-- rung's share.
BAT_SPECIMENS = 8

-- AND THE PROTOTYRANT'S HEALTH, also on every rung: "Set the
-- Prototyrant's Health to 12 on the chip dial. It is the Prototyrant's
-- alone: there is no Health per Rat, and no Rat is ever knocked out."
--   RE-QUOTED 2026-12-04, two drifts behind. It had said "Start the
-- Prototyrant's Health at 12, on paper or any counter you like. All
-- four Rats share it": the counter became the chip dial, and the
-- SHARED clause turned into an OWNED one in Jon's copyedits of
-- 2026-12-01 - the book names the owner now instead of the sharers,
-- and the hero of 2026-12-03 took the Rats off the table altogether.
--   The difficulty does not touch it - what
-- the difficulty sets is the round count - so it is one number here
-- rather than a local in each of the two phases that writes it.
BAT_PROTO_HP = 12

-- WHICH FACE THE LAB PHASE CHOSE, as a table rather than four ifs. The
-- card's own footer is the rule: "Rummage & Fidget choose the card, Whiz
-- & Mottle the side: matching sides Same, mixed Split."
--   THE NUMBER IN THE NICKNAME IS THE RAT, not the slot. lineUp deals
-- the Rat deck BY NAME - Lab Rat 1 is Rummage and Lab Rat 4 is Mottle,
-- in build_bat.py's own order - so a card somebody slid along the row
-- still answers for itself.
--   SIDE A IS FACE UP. The Rats are a unique-backs duplex deck, so a
-- chosen B side IS a face-down card and is_face_down is the whole
-- reading. The pair this picks from is the same kind of deck, which is
-- why dealing card 2 face down IS Improvised Frame rather than a card
-- hidden from the table.
--   THE NAMES ARE build_bat.py's PROTO, in its order, and
-- check_app_sync.py holds the two together: rename a face or reorder
-- that list and this fails offline instead of dealing the wrong card.
BAT_PROTO_FACES = {
  {A = 'Matched Assembly', B = 'Flush Reserve'},
  {A = 'Welded Mounts',    B = 'Improvised Frame'},
}


-- THE FOUR CHOSEN SIDES, or nil if all four cannot be seen.
--
-- NIL RATHER THAN A GUESS, and that is the whole design of this. Every
-- face is a legal-looking card, so a wrong pick is INVISIBLE: the battle
-- is played off it to the end and nothing ever says so. A Rat already in
-- the bag, a fifth copy from a second setup, a card mid-drag - any of
-- those and this answers nothing, and the caller deals the pair the way
-- it did before and says why in the chat.
function batRatSides()
  local seen, n = {}, 0
  for _, o in ipairs(getAllObjects()) do
    if isGameCard(o) and deckLabel(o.getName()) == 'Lab Rats (A / B)' then
      -- THE NUMBER IN THE NICKNAME IS THE RAT, and a card that carries
      -- none is the one lineUp left standing: it deals 4, 3 and 2 out
      -- of the deck BY NAME and what remains is a one-card deck still
      -- wearing the DECK's name. TTS respawns that as the card a frame
      -- later; the harness does not, and snapFirst has put it on the
      -- slot in both. So the slot answers where the name cannot, and
      -- neither reading is allowed to guess: a Rat dragged off its slot
      -- with no number on it ends the whole reading.
      local i = tonumber(tostring(o.getName()):match('(%d+)%s*$'))
                or batOnRat(o.getPosition())
      if not i or i < 1 or i > 4 or seen[i] then return nil end
      seen[i] = o.is_face_down and 'B' or 'A'
      n = n + 1
    end
  end
  if n ~= 4 then return nil end
  return seen
end


-- ...AND THE FACE THEY ADD UP TO. Returns nil, or a table carrying the
-- card number, the side, the printed name and the two readings - the
-- readings so the battle can SAY what it read, which is the difference
-- between a table that can check the script and one that has to trust
-- it.
function batProtoFace(sides)
  if not sides then return nil end
  local one = (sides[1] == sides[2])
  local two = (sides[3] == sides[4])
  local card = one and 1 or 2
  local side = two and 'A' or 'B'
  return {card = card, side = side,
          name = BAT_PROTO_FACES[card][side],
          pair1 = one and 'Same' or 'Split',
          pair2 = two and 'Same' or 'Split'}
end

-- WHAT GOES IN THE TYRANT'S TRAY, by colour: "From this combined
-- pool, give 2 Purple, 2 Blue, 1 Green and 1 Yellow to the old
-- Tyrant." Written out as the rulebook writes it, because this is a
-- quantity from the book and not an arithmetic of the layout.
--   AND THE SIX COME OUT OF THE RATS' OWN SUPPLY, which is this
-- file's point and not the book's sentence: there are 17 dice in the
-- game and no reserve for a Tyrant's bag. RE-QUOTED 2026-12-04 - the
-- old quote said that inside the quotation marks, and no sentence of
-- the book has ever matched it.
BAT_TYRANT_BAG = { Purple = 2, Blue = 2, Green = 1, Yellow = 1 }

-- THE DIAL IS THE PROTOTYRANT'S HEALTH, and it stands beside the
-- battle pool - Jon's placing, 2026-11-21, and it puts the number the
-- Rats lose by in the Rats' own corner. "Set the Prototyrant's
-- Health to 12 on the chip dial", and damage nothing absorbs comes
-- off that one number - at 0 the Rats lose, which the book puts under
-- "The Tyrant battle" rather than beside the 12. RE-QUOTED 2026-12-04
-- with the rest of them.
--
-- SO THERE IS NO HEALTH TRACK CARD ON THIS TABLE. It was a 15-space
-- grid with a die standing on it; the dial is the same number on an
-- object that is already here, and two things showing one number is
-- how the printed game's core Health and its Buff HP came to be
-- confused for each other. TRACK_PITCH, TRACK_CELL, trackSpace() and
-- trackPark() went with it.
--
-- THE NAME CAME BACK, THE CARD DID NOT, 2026-12-01. Jon's call is that
-- the book may call this dial BUFF HP; what was confused in 2026-11-12
-- was two STATS and there is one now, so check_app_sync no longer bans
-- the string in either the book or this notebook. Nothing is renamed
-- yet. The quoted sentence above is still worded as it was: the "All
-- four Rats share it" clause left the book in Jon's copyedits of
-- 2026-12-01 and did NOT come back: the one clause that replaced three
-- names the OWNER instead of the sharers, and reads "It is the
-- Prototyrant's alone: there is no Health per Rat, and no Rat is ever
-- knocked out." CORRECTED 2026-12-04, having said for three days
-- that the old clause came back. The loss condition it used to
-- carry lives under "The Tyrant battle" and is not repeated there.
--
-- AND THE CARD IS GONE EVERYWHERE NOW, 2026-11-23. It left the
-- rulebook's components on 2026-11-22 and build_bat.py the day
-- after, so there is no sheet to serve, no deck in decks.py and
-- nothing in the bag: the dial and the plate are the only Health
-- in this game.
BAT_CHIP_X = -13.00
BAT_CHIP_Z = ROW_TIER

-- AND THE PLATE BESIDE IT IS THE DIAL'S FACE, not a second number.
-- Jon's call, 2026-11-22.
--
-- THE DIAL IS EXACT AND UNREADABLE and the plate is the opposite: 21
-- numbers round a disc's rim is the right object for a quantity you
-- turn by hand, and one big figure is the right one for a quantity
-- four players read across a table. They are the SAME quantity, so
-- the plate's buttons turn the disc and the disc redraws the plate -
-- one number, two faces, and no way for them to disagree.
--
-- THE ROUNDS ARE NOT ON THE TABLE AT ALL. They were on this plate for
-- a day; nothing counts them now, which is a thing to know rather than
-- a thing this file can fix - "if its last Splice is still standing
-- when your difficulty's rounds are used up, it finishes the job and
-- the Rats lose" is still the rule and the players keep the count.
BAT_READOUT_X = -18.30
BAT_READOUT_Z = BAT_CHIP_Z

-- WHERE THE EXHAUSTED CORNER STOPS AT EITHER END. The whole bottom
-- band is free now - the Rats' dice are at the top of the table and
-- the battle pool is in the left-hand tray - so the corner runs from
-- under the Prototyrant's reveal space to the right-hand edge, and
-- the two spare stat dice stand off its left end.
BAT_EXHAUST_X0 = batGraftShowX() - BAT_SHOW_HW

-- BANISHED DICE TOOK THE CORNER, 2026-11-30, Jon's call. They had a
-- whole card space at the right-hand end of the battle's row, which is
-- a card of the middle spent on a handful of dice that are out of the
-- game - and the middle row is where the battle's own cards go. The
-- corner costs the exhausted band its right-hand seven units and
-- nothing else: that band ran the width of the felt and was never
-- close to full.
--
-- IN THE DICE BAND AND NOT ON A CARD ROW, because dice are what go in
-- it. The z band comes from build_mod (EXHAUST_Z), the way the stat
-- dice column at the other end does, so a band that moves takes the
-- corner with it instead of leaving it behind in the old place.
BAT_BANISH_X1 = FELT.x1 - 0.75
BAT_BANISH_X0 = BAT_BANISH_X1 - 6.5
BAT_EXHAUST_X1 = BAT_BANISH_X0 - 0.6

-- BAT'S THREE SPARE STAT DICE, in a row off the exhausted corner's
-- left edge. Jon's placing: they were left in the shared dice band at
-- the bottom of the table with everything else, where in a game whose
-- whole bottom row was Rats and unit dice they were just more dice in
-- a crowd.
--
-- The band comes from build_mod (EXHAUST_Z) rather than being derived
-- here a second time from ROW_TIER and the felt, so a band that moves
-- takes the row with it instead of leaving dice sitting inside the
-- corner they are meant to stand beside.
--
-- A ROW AND NOT A COLUMN SINCE 2026-12-09, when the Recovery die came
-- down to join them - Jon's call, and the battle is where that die
-- has no job at all. Two dice fitted DOWN the band on a 2.0 pitch and
-- three cannot: the band is 4.03 deep, a die is 1.8 across, and a
-- third seat under the other two would hang over the bottom edge of
-- the felt, which ends at -18.21. ACROSS the band there is as much
-- room as the felt's left-hand end allows, so the row runs leftward
-- from the corner with every die on the band's own centre line, and
-- all three are wholly inside it the way the two were.
--
-- ON THE DICE PITCH, which is what a Rat's own block of four uses:
-- 1.9 clears a die's width and shows the same gap as the rest of the
-- table. The spacing this replaces was thirds of the band, which put
-- two dice 1.34 apart - inside a die's width, and the harness caught
-- them overlapping each other.
BAT_STAT_X = BAT_EXHAUST_X0 - 1.6
BAT_STAT_GAP = 1.9
BAT_STAT_Z = (EXHAUST_Z[1] + EXHAUST_Z[2]) / 2.0
function batStatX(i) return BAT_STAT_X - (i - 1) * BAT_STAT_GAP end

-- THE TWO MARKINGS ON A RAT'S CARD, in opposite corners of it so they
-- cannot be mistaken for each other: the active-Rat mark at the top
-- left and the Red die at the bottom right, each far enough in that
-- the die sits ON the card rather than over its edge.
--
-- THE RECOVERY DIE IS WHAT MARKS THE ACTIVE RAT, and it is the
-- rulebook that says so rather than this file: "Choose one Rat to
-- be the active rat and place the Recovery die on it. Do this after
-- revealing the Experiment and the two Splices".
--   RE-QUOTED 2026-12-04, and it had drifted in four places at once:
-- the verb (put -> place), the opening (which Rat is active -> one Rat
-- to be the active rat), seeing -> revealing, and parts -> Splices.
-- The last of those went on 2026-11-23 with the word itself. The old
-- quote also said the battle moves this die to the attacking Rat,
-- which the hero of 2026-12-03 retired outright: the book now says
-- the Recovery die is NOT USED in the battle. check_app_sync reads the die's name OUT of those
-- sentences and compares it with the call below, so the two cannot
-- drift - which is the whole reason this is worth a comment. The mod
-- has had the Health die here and then the Strategy die, each time
-- because somebody picked one instead of reading the book. Jon's
-- call, 2026-11-12: it is Recovery, and the Strategy die is unused.
--
-- A RAT'S OWN STATS ARE PRINTED ON ITS CARD, which is why any of the
-- three could do this job and none of them is tracking a number.
--
-- A CORNER PER RAT, now that a Rat has an x of its own: the setup
-- starts the mark on the first Rat and drops Red on a random one.
BAT_MARK_IN = 1.25
function batMarkX(i) return batRatX(i) - CARD_L / 2 + BAT_MARK_IN end
function batMarkZ() return ROW_CHAR + CARD_W / 2 - BAT_MARK_IN end
function batRedX(i) return batRatX(i) + CARD_L / 2 - BAT_MARK_IN end
function batRedZ() return ROW_CHAR - CARD_W / 2 + BAT_MARK_IN end

-- FOUR DICE PER RAT, which is what the setup message used to ASK THE
-- PLAYER TO DO: "Give each Rat one Purple, one Blue, one Green and one
-- Yellow die. These are that Rat's personal dice and stay at their own
-- workbench." There are exactly four of each colour and four Rats, so
-- this is the whole supply dealt out and no shared heap at the bottom
-- of the table for four players to reach across each other into.
--
-- IN THE ORDER THE COLOURS RESTRICT IN - Purple with no grafts held,
-- Yellow with three - so a block reads the way the borrowing table
-- does: Purple, Blue above, Green, Yellow below.
BAT_RAT_DICE = { 'Purple', 'Blue', 'Green', 'Yellow' }

-- A 2x2 BLOCK BESIDE THE CARD, in the right-hand part of the Rat's
-- slot. A die is 1.62 across at DIE_SCALE and the pitch is 1.9, so the
-- block is 3.52 of the 5.9 the slot has spare; BAT_DIE_OUT puts its
-- first column two tenths clear of the card's right edge, and the far
-- column still leaves two units before the next Rat's card begins.
-- check_app_sync.py measures both gaps; the harness fails if a die
-- touches a card.
BAT_DIE_PITCH = 1.9
BAT_DIE_COLS = 2
BAT_DIE_OUT = CARD_L / 2 - BAT_RAT_IN + 0.45 * DIE_SCALE + 0.20
function batDieX(r, i)
  local col = (i - 1) % BAT_DIE_COLS
  return batRatSlot(r) + BAT_DIE_OUT + col * BAT_DIE_PITCH
end
function batDieZ(_, i)
  local row = math.floor((i - 1) / BAT_DIE_COLS)
  return ROW_CHAR + BAT_DIE_PITCH / 2 - row * BAT_DIE_PITCH
end

-- SOMEWHERE FOR DICE THAT ARE OUT FOR GOOD: the bottom right-hand
-- corner, at the far end of the band the exhausted dice lie in.
--
-- IT WAS A CARD SPACE beside the Attack discard until 2026-11-30, on
-- the grounds that the battle has to look at it - "if a colour is
-- short, take dice of that colour back off the Rats they were banished
-- on." It still has to, and a corner of the dice band is no harder to
-- look at than a card space was; what the move buys is the card space
-- back for the row the battle's own cards are dealt on.
--
-- A function rather than a table so it cannot be read before the
-- constants exist, and built from the same EXHAUST_Z the band is, so
-- the two cannot drift apart.
function batBanished()
  return { BAT_BANISH_X0, BAT_BANISH_X1, EXHAUST_Z[1], EXHAUST_Z[2] }
end

-- IS THIS DIE OUT OF THE GAME? Asked of the position rather than of a
-- list, because nothing tracks a banishment: a player drops the die in
-- that corner and the corner is the record. The battle has to know,
-- because a banished die is not swept into the shared pool and may
-- still be pulled back out to make up the Tyrant's six.
function batBanishedHas(p)
  local b = batBanished()
  return p and p.x >= b[1] and p.x <= b[2] and p.z <= b[3] and p.z >= b[4]
end

-- ...AND ON A RAT'S CARD IS THE OTHER PLACE IT CAN BE. rules/bat.html
-- puts a banished die on the card of the Rat it was borrowed FROM, so
-- that the Rat's workbench shows which colour it has lost and an
-- exhausted die of that colour is not recovered back to it. That is
-- the record, so it has to be read as one.
--
-- THE CARD, NOT THE SLOT. A Rat's four available dice sit in a 2x2
-- block BESIDE its card now, inside the same slot and at the same z,
-- so the question is an x one: a die on the card is banished and a die
-- in the block beside it is that Rat's own. batDieX's first column is
-- BAT_DIE_OUT from the slot's centre and the card's edge is 1.15, so
-- the two cannot be confused - but it is the CARD that is tested here,
-- and the gap is what check_app_sync measures.
--
-- The Red die and the Recovery marker do stand on a Rat, in two
-- corners of it, and neither is in BAT_RAT_DICE, so neither can be
-- seen from here.
--
-- WHAT THIS CANNOT TELL is a banished die from one a player happens
-- to have left lying on a Rat when they press the button. Nothing
-- tracks a banishment - the position is the whole record - so the
-- count of what was left behind goes in the battle's message, where
-- it can be argued with.
function batOnRat(p)
  if not p then return nil end
  if math.abs(p.z - ROW_CHAR) > CARD_W / 2 then return nil end
  for r = 1, BAT_ROWS do
    if math.abs(p.x - batRatX(r)) <= CARD_L / 2 then return r end
  end
  return nil
end

function batIsBanished(p)
  return batBanishedHas(p) or batOnRat(p) ~= nil
end

-- AND SOMEWHERE FOR THE DICE THAT ARE STILL IN IT. "The dice
-- remaining in the combined pool form the shared battle pool: dice
-- that were available stay available, those that were exhausted stay
-- exhausted", and then "Recover 4 exhausted dice."
--   RE-QUOTED 2026-12-04. It had quoted a draft of the book - "Sweep
-- every personal die still in the game...and then recover 2" - and the
-- 2 was the PRE-HERO recovery, which the Tyrant Attack repoint of
-- 2026-12-03 put back to 4. batBattleReport() 3,600 lines down has
-- said 4 since that day, so this file contradicted itself.
--   The pool is the Rats' whole supply
-- less the Tyrant's six and less whatever was banished, so it is at
-- most ten dice: five to a row, two rows, at the pitch a Rat's own
-- block of dice already uses.
--
-- IN THE TRAY UNDER THE PROTOTYRANT'S CARDS, which is Jon's call and
-- the reason the tray is there: the pool is the Rats' and it belongs
-- in the Rats' half of the table, under the grafts they are spending
-- it on. It used to be in the bottom left corner of the felt, because
-- that was the one band nothing else wanted when four Rats and their
-- dice took the whole left-hand side.
--
-- CENTRED IN THE TRAY rather than measured from a corner, so a tray
-- that moves takes the pool with it.
BAT_POOL_COLS = 5
BAT_POOL_X = -BAT_TRAY_X
function batPoolAt(i)
  local col = (i - 1) % BAT_POOL_COLS
  local row = math.floor((i - 1) / BAT_POOL_COLS)
  return BAT_POOL_X + (col - (BAT_POOL_COLS - 1) / 2) * BAT_DIE_PITCH,
         batTrayZ() + BAT_DIE_PITCH / 2 - row * BAT_DIE_PITCH
end

-- AND A SEAT OF ITS OWN FOR RED, at the right-hand end of the same
-- tray. Jon's call, 2026-12-09: the die used to be left up on the Rat
-- it was lying on when the battle started, and since the hero of
-- 2026-12-03 took the Rats off the table that is a die sitting on bare
-- felt in an empty slot.
--
-- AT THE POOL, AND IN IT SINCE 2026-12-16. The book used to deny Red a
-- place in the pool and park it alongside, in a sentence deliberately
-- NOT quoted here: check_app_sync.py refuses any book sentence a comment
-- quotes that the book no longer contains, and a retired wording cited
-- to say it is retired trips it just the same. It now reads "Red
-- becomes part of the shared battle pool"; "Add the Red die to the

-- available pool" is setup step 6. THE MODEL ALWAYS DID THIS - batrev's
-- startBattle sets self.red.zone = "available" and has since R13 - so
-- the book was the owner that disagreed, exactly as it was over
-- "excluding exhausted and banished dice" on 2026-12-04, and no measured
-- figure moves. What is unchanged: it is still not swept out of a Rat's
-- block, it still has no holder and no hand-off, it is still the
-- either/or with the exposed graft's effect, and a recovery still
-- reaches it. It keeps its own seat at the end of the tray because the
-- grid has no slot for a seventeenth die, which is a LAYOUT fact now and
-- not a rule - see batRedPoolX.

-- The grid's five columns reach 3.8 either side of the tray's centre
-- and the tray is 8.72 half-wide, so one die's pitch clear of the last
-- column is still well inside the outline: with the pool it belongs to
-- and not among the ten it is not.
--   simulation/batrev.py MODELS IT THAT WAY TOO, which is why this is
-- a seat and not an eleventh pool die: the figures published for this
-- battle were measured with Red as the die the graft rule trades
-- against, and feeding it into the pool would move them.
function batRedPoolX()
  return BAT_POOL_X + (BAT_POOL_COLS + 1) / 2 * BAT_DIE_PITCH
end
function batRedPoolZ() return batTrayZ() end

-- The outline the felt draws round it IS the tray: one space as wide
-- as the two card spaces above it, with room for the ten dice and a
-- margin, rather than a box drawn tight round the dice themselves.
function batPool()
  return { BAT_POOL_X - BAT_TRAY_HW, BAT_POOL_X + BAT_TRAY_HW,
           batTrayZ() + BAT_TRAY_HD, batTrayZ() - BAT_TRAY_HD }
end

-- AND THE OLD TYRANT'S SIX, in the mirror of it under its own cards.
-- "Keep them in a bag. Those six never exhaust; it draws from them
-- fresh every round." A handful of dice is not a card and reads
-- better in a wide tray than in a card-shaped box.
BAT_BAG_X = BAT_TRAY_X
function batBagAt(i, n)
  return BAT_BAG_X + (i - (n + 1) / 2) * BAT_DIE_PITCH, batTrayZ()
end

function batBag()
  return { BAT_BAG_X - BAT_TRAY_HW, BAT_BAG_X + BAT_TRAY_HW,
           batTrayZ() + BAT_TRAY_HD, batTrayZ() - BAT_TRAY_HD }
end

-- ------------------------------------------------------------ the AoS table
-- FOUR ELEMENT MATS ACROSS THE MIDDLE, because that is where the dice
-- go and it is the only part of this game that needs room around it:
-- every element must receive at least one die, and an element holds up
-- to its Target plus one. The decks and the two cards they reveal run
-- along the top, what a tier adds runs along the bottom.
--
-- A GAME WITH A TURN, NOT A BOARD. AoS reveals a Program and a
-- Limitation, allocates, rolls, and sets the Program aside - so the
-- spaces that matter are the two decks, the two cards face-up beside
-- them, and somewhere for what has been finished with.
AOS_COL = CARD_W - 0.02
AOS_ROW1 = 13.635                      -- decks and what they reveal
AOS_ROW2 = 3.335                       -- the four element mats
AOS_ROW3 = -6.965                      -- set aside, and what a tier adds
AOS_BOX_HW = (AOS_COL - 0.25) / 2
AOS_BOX_HD = (CARD_L - 0.30) / 2
-- The Technician is landscape, so its space is turned and its top is
-- levelled with the portrait spaces beside it - the same relation the
-- BAT table uses between a Lab Rat and its Upgrades.
AOS_WIDE_HW = (CARD_L - 0.30) / 2
AOS_WIDE_HD = (CARD_W - 0.30) / 2
-- A LIFT, NOT A DROP. BAT hangs a portrait space below a landscape
-- card to share its top edge; here it is the landscape card that
-- has to rise to meet the portrait spaces beside it, which is the
-- same number the other way round.
AOS_WIDE_LIFT = (CARD_L - CARD_W) / 2

AOS_TECH_X = CHAR_X
AOS_DECK1 = AOS_TECH_X + CARD_L / 2 + 0.35 + AOS_COL / 2
AOS_RIGHT = FELT.x1 - 0.30 - AOS_COL / 2

function aosCol(k) return AOS_DECK1 + (k - 1) * AOS_COL end

-- Centred rows: the mats and the Backdoor Routines are read as a row
-- rather than as a list, so they sit about the middle of the felt.
function aosMid(k, n) return (k - (n + 1) / 2) * AOS_COL end

-- WHICH SPACE IS WHICH along the top: THE TWO DECKS TOGETHER, then
-- the two cards they reveal. Reordered 2026-11-12, from deck / card /
-- deck / card. You draw from both decks in the same step - "reveal the
-- Program, then reveal exactly 1 Limitation" - so the two decks are
-- one reach, and the two face-up cards are read together as the thing
-- you are about to allocate against.
AOS_PROGRAMS, AOS_LIMITS = 1, 2        -- the two decks, side by side
AOS_PROGRAM, AOS_LIMIT = 3, 4          -- and what each has revealed

-- AND THE PROGRAMS FINISHED WITH THIS CYCLE. Not SET ASIDE, which is
-- the pile a Program leaves the game by: this is the one it comes back
-- from when the deck is rebuilt.
--
-- IT LEFT THE TOP ROW on 2026-11-12 and now sits in the right-hand
-- column, directly above the banished dice - so that column reads
-- TIER CARD / DISCARD / BANISHED DICE from the back of the table
-- forward, and the top row is the four spaces of a turn and nothing
-- else. aosCol(5) is free.
AOS_DISCARD_X = AOS_RIGHT
AOS_DISCARD_Z = AOS_ROW2
AOS_MATS = 4

AOS_BACKDOORS = 6

-- THE ASSEMBLY OFFER TOOK THE MIDDLE ROW, 2026-11-24, because it is what
-- the game is now about: six designs face-up for the whole game, with the
-- Programs you run installed onto them. Six portrait cards need a row, and
-- the table has no fourth one - ROW3's cards reach -11.07 and the
-- exhausted dice start at -14.08, which is 3.0 of clearance for a card
-- 8.21 deep. So the row had to come from the three that exist.
--
-- The element mats moved DOWN to ROW3 and the Backdoor Routines came UP to
-- a single face-up STACK on the space the Advanced Programs never used.
-- That is the Technician idiom already in this file - one stack, take the
-- one you want - and it is the right shape for six reference cards you
-- read once and claim at most two of, where it was the wrong shape for
-- five mats you put dice on every single Program.
AOS_OFFER = 5
AOS_BACKDOOR_X = AOS_RIGHT - AOS_COL

-- THE ATTRITION FINALE'S SPACES, reached by startAttritionFinale and by
-- nothing else - AND PAINTED, SINCE 2026-12-27. They were deliberately
-- absent from aosBoxes() while this was a draft: that list is the snap
-- points AND the felt make_template.py prints, and a draft the game had
-- not adopted did not get a printed space. The game has adopted it, the
-- cards came down on bare felt, and Jon's report was "the overlay".
--
-- THE PAYLOAD STACK IS LANDSCAPE, ON ROW2, LEFT OF THE ASSEMBLY OFFER.
-- Jon asked for it there by name. It was two columns of the TOP row -
-- aosCol(5) and aosCol(6) - which is a space with nothing beside it to
-- read it against; under the Technician and above SET ASIDE it joins the
-- column this table already has down its left-hand edge. The offer row's
-- leftmost box starts at -14.53 and a landscape space is 7.91 across, so
-- at AOS_TECH_X it spans -27.80 to -19.89 and clears it by five.
--   AND IT IS LIFTED, not dropped: AOS_WIDE_LIFT puts a landscape space's
-- top edge level with the portrait spaces beside it, the same relation
-- the Technician has to the decks on ROW1.
--
-- THE THREAT ROW IS THE MAT ROW PLUS ONE SPACE. Five cards that never
-- leave the table and are read LEFT TO RIGHT - the rightmost Approaching
-- card is the one that turns - and ROW3 is the row construction is
-- finished with. aosMid(k, AOS_MATS) for k = 1..5 is the four element-mat
-- spaces and one more at 14.65, which is bare felt between the mats and
-- the banished dice at 25.02.
--   WHICH IS WHY IT IS NOT aosMid(k, 5). A centred row of five sits at
-- INTEGER multiples of AOS_COL and the four mats at HALF-integer ones, so
-- the two rows interleave at half a card's pitch - nine overlapping
-- rectangles across one row for the whole game if both were painted, and
-- a row dealt through the mats if only one was. That is exactly what
-- happened on 2026-12-26: five threats at aosMid(k, 5) came down
-- alternating with four mats at aosMid(k, 4), and 2845 assertions passed.
-- Sharing the mats' own pitch is what lets ONE row of boxes serve both
-- phases; the price is a fifth box that construction leaves empty.
-- THE RUNG'S OWN TWO NUMBERS: how many threats start Approaching, and
-- how many missions the finale demands. Easy 4/3 down to Nobulous 1/6,
-- straight off rules/aos_finale_attrition.html.
--
-- THE SCRIPT COULD ALWAYS READ THE RUNG and for three days told the
-- player it could not: the chat said "SET THE RUNG, the part the script
-- cannot see" and then recited all four rows of a table, while
-- STATE.difficulty sat two lines away and every other AoS setup read it.
-- A comment that explains an absence is worth checking against the
-- state it claims is missing.
AOSF_RUNG = { Easy = {4, 3}, Standard = {3, 4},
              Hard = {2, 5}, Nobulous = {1, 6} }

AOSF_PAYLOAD_X = AOS_TECH_X
AOSF_PAYLOAD_Z = AOS_ROW2 + AOS_WIDE_LIFT
AOSF_THREATS = 5
AOSF_THREAT_Z = AOS_ROW3

-- The kth threat space: the element mats' own pitch, one space longer.
function aosThreatX(k) return aosMid(k, AOS_MATS) end

-- The NAP Time Slot column, down the left. It has to clear the dice at
-- -26.5 on one side and the Assignment deck, which reaches -14.07, on
-- the other; a landscape card is 8.71 across, so there is exactly one
-- place for it.
SLOT_X = -19.5

-- NAP's right-hand column: the Apprentices to choose from, then the two
-- piles, then the Final Exams, top to bottom. 7.0 apart, which clears a
-- landscape card's 6.24 depth, and the last of them sits at -14.4 with
-- its bottom edge at -17.5 - the deepest anything goes on this felt.
--
-- THE HEAD OF IT IS EMPTY SINCE 2026-12-10: the FINF card stood there,
-- and nothing was moved up into the space it left. The rows and the
-- piles are measured from ROW_CHAR, not from each other, so closing the
-- gap would have been a layout change and not a removal.
NAP_X = 23.5
-- A CARD AND A HAIR, which is the same pitch the rows use: an
-- Assignment turned on its side is a card long, so anything tighter
-- has a rotated card lapping into the next row. It was 8.75 against a
-- card of 8.71; both come from ROW_PITCH now, so the clearance holds
-- at any card scale instead of at one.
NAP_GAP = ROW_PITCH

-- The Assignment deck, top left, with the Time Slots running down
-- underneath it and four Assignment spaces beside each.
ASSIGN_X = -19.5

-- FOUR SPACES PER TIME SLOT, because rules/nap.html says a Skull adds
-- nothing "while the Time Slot already holds 4". QUOTED RATHER THAN
-- PARAPHRASED, 2026-12-04, so check_app_sync can hold it: this had said
-- "in a row", which is the same rule and nothing could tell from the
-- outside.
--
-- RE-QUOTED 2026-12-10. The sentence this used to quote was FINF
-- Increase's, and it left the book when FINF did. The Skulls box is
-- the only place that prints the number now, and a Skull is the only
-- way left to overfill a row.
--
-- THE OLD WORDING IS NOT REPEATED HERE, on purpose: this file is one
-- of the four the rulebook-quote check reads, and a quote in a
-- comment is a quote as far as that check cares. Writing "it used to
-- say ..." put the retired sentence straight back into the file and
-- failed the check that was meant to catch exactly this.
-- Four landscape cards plus the Time Slot itself
-- is 43.5 units of a 56-unit felt, which is what sets the pitch: 8.5 is
-- a shade under a card's 8.71, so a full row tucks rather than spreads,
-- and that is what leaves room for the Apprentice stack at 23.5 without
-- pushing it off the edge.
ASSIGN_SLOTS = 4

-- NOT DEALT BY A SETUP, DELIBERATELY. These decks belong to a part
-- of a game the setup does not reach - each is dealt by the finale
-- button of the game it belongs to, not by the setup:
--
--   Final Exams     you reach them; the exam button starts them
--   Tyrant Attacks  nothing draws one until the Wake-Up card turns and
--                   the old Tyrant is up
-- THE HEALTH TRACK CARD WAS IN THIS LIST. It is not in the bag any
-- more and there is no deck of it to be in one: the dial took its
-- number on 2026-11-21, the rulebook dropped the component on
-- 2026-11-22, and build_bat.py stopped printing the sheet and
-- decks.py stopped manifesting the deck on 2026-11-23.
--   Wake-Up         row 1 is full at Tier III and the packet this card
--                   belongs in is three cards deep, so the player builds
--                   the clock by hand - see the setup's own say()
--
-- Named here so that "every deck a setup can reach" stays a real check
-- rather than one that quietly stopped covering a deck.
-- The five Attrition* decks are the AoS ATTRITION FINALE, and they are
-- here for the Final Exams' reason and not the Wake-Up's: no SETUP deals
-- them, because they belong to the part of the game you REACH rather than
-- the one you set up. A FINALE BUTTON DEALS THEM -
-- startAttritionFinale. rules/aos.html describes this ending as the AoS
-- ending since 2026-12-27; what the Program mix is still calibrated
-- against is the stages ending that aos.html no longer carries, which is
-- the open question that rewrite left behind. The AoSD draft kit's four decks
-- stood here until 2026-12-26 and were replaced wholesale.
--
-- THEY WERE HANDED OVER IN WORDS FOR ONE DAY once, which is how long it
-- took for "nothing happens when I press start the finale" to arrive:
-- the button did exactly what it was written to do, and what it set up
-- was the game the player had not asked for. That is why every deck
-- here is reached by a control and not by a sentence.
-- THE TWO ASSEMBLY DECKS LEFT THIS LIST ON 2026-12-27 and are not in it
-- for the Final Exams' reason either: SETUP deals them now. 'Assemblies'
-- and 'Covert Sensor Array' are the one-sided cards, under the names the
-- retired double-sided decks used to carry, so setupAoS reaches them by
-- the names it has always used and this list has three AoS entries where
-- it had five.
-- NAP'S DRAFT ENDING JOINED THIS LIST ON 2026-12-28. Both of its decks
-- are the Final Exams' case exactly: a setup must leave them alone and a
-- finale button deals them. Being here is what keeps "every deck is dealt
-- by a setup" an honest check, and the kit before this one was registered
-- WITHOUT joining it, so the suite went a day a deck short.
--
-- AND THE COMMENT IS HERE AND NOT INSIDE THE BRACES, where it went first:
-- check_app_sync.py reads this literal with a regex and parsed the
-- comment's own words as the name of a deck nothing deals.
IN_THE_BAG = { 'Final Exams', 'Prototyrant Systems (A / B)',
               'Tyrant Attacks', 'Wake-Up',
               'Attrition Missions', 'Attrition Threats',
               'Attrition Payload',
               'Final Examinations', 'Master Adept' }

-- The printed layout under the cards. One per game, each its own tile
-- in its own bag, which is what lets them be different felts.
NAP_TABLE = 'NAP Table'
BAT_TABLE = 'BAT Table'
AOS_TABLE = 'AoS Table'
IMP_TABLE = 'IMP Table'

-- Lay a game's overlay down and lock it a moment later: a 56-unit tile
-- that can be dragged is a tile that will be dragged.
function tableOut(label)
  local mat = deckOut(label, {0, 0.98, MAT_Z}, FACEUP)
  if mat then Wait.time(function() if mat then mat.setLock(true) end end, 0.6) end
  return mat
end

-- An Apprentice starts at 2 HP / 2 STR / 3 REC - printed on every one
-- of the six sides, from the single literal in generator/build_nap.py -
-- and the three dice say so in a row UNDER the card rather than in a
-- column beside it.
--
-- REC ROSE TO 3 ON 2026-11-25. It is what pays for the Special
-- Recovery age rule - the recovery now happens at the END of a Time
-- Slot, before the dice you used in it are exhausted, so what you
-- spend in a slot does not come straight back. Two starting values
-- now, which is why NAP_REC_START exists beside NAP_START.
--
-- The Apprentice and the row under it are both landscape and NAP_GAP
-- apart, so the clear band between them is NAP_GAP minus a card's short
-- side, and
-- its centre is exactly NAP_GAP / 2 below the Apprentice. STAT_PITCH
-- has to clear a die, which is 1.8 across now: at 1.5 the three of
-- them overlapped each other, which the harness caught the moment the
-- dice grew.
--
-- The Chip starts in the circle beside Morning, reading 1.
NAP_START = 2
NAP_REC_START = 3
-- MORNING'S DEPTH, one row under the Apprentice, and the head of the
-- right-hand column beside it. Named because the Time Slot column, the
-- snap points and napRowZ all measure from it.
--
-- IT WAS FINF_Z UNTIL 2026-12-10, when the FINF card it was named for
-- was taken out of the game. It was carrying two jobs under one name -
-- where that card sat AND how deep the first row is - and only the
-- second one was ever load bearing, so the constant was renamed and its
-- VALUE LEFT ALONE. Nothing on this felt moved.
NAP_ROW_Z = ROW_CHAR - NAP_GAP
STAT_PITCH = 2.1
-- A DIE AND A MARGIN UNDER THE CARD'S BOTTOM EDGE. Every character
-- card in the set is landscape, so this one drop works for all three
-- games and the row cannot end up at a different height in each.
STAT_DROP = CARD_W / 2 + 1.3
function statZ(cardZ) return cardZ - STAT_DROP end
function statRow(x) return {x - STAT_PITCH, x, x + STAT_PITCH} end
STAT_Z = statZ(ROW_CHAR)
CHIP_X = ASSIGN_X - CARD_L / 2 - 1.9
ASSIGN_PITCH = ROW_PITCH

-- The Assignment deck sits over the FIRST Assignment column, with the
-- two cards it reveals each turn beside it.
DECK_X = ASSIGN_X + ASSIGN_PITCH
REVEAL_SLOTS = 2

-- THE DAY'S THREE ROWS, named once. Morning, Afternoon and Evening
-- run down from NAP_ROW_Z a NAP_GAP apart, and three places in
-- this file were working that out from r = 0, 1, 2 on their own.
-- The exam deals into them now, so there is one owner of the sum.
NAP_ROWS = 3
function napRowZ(r) return NAP_ROW_Z - (r - 1) * NAP_GAP end

-- AND THE SPACE AN EXAM SITS IN: the FIRST Assignment space of a row,
-- the one nearest its Time Slot card.
function examSlotX() return ASSIGN_X + ASSIGN_PITCH end

-- AND THE ONE YOU DID NOT TAKE, next along the same row. "Reveal 2
-- Assignments and place one into the row as your Primary assignment
-- (shift unresolved cards to the right); Discard the other
-- Assignment" (rules/nap.html) - RE-QUOTED 2026-12-04; the old quote
-- said "take one" and dropped the shift. So this is a pile that
-- fills every turn,
-- and it is not the Completed Credits pile down the right, which is
-- the record of what you finished.
NAP_DISCARD_X = DECK_X + (REVEAL_SLOTS + 1) * ASSIGN_PITCH

-- "Shuffle the 4 selected cards face-down, then draw 3 exams" (rules/nap.html). RE-QUOTED 2026-12-04: the old quote was
-- "Shuffle the pool and draw 3 Final Exams", and the pool is the 12 set
-- aside, not the four one-per-subject cards examDraw() builds. They go
-- on the three spaces this row already has - the two the deck revealed
-- into and the discard beside them - because the day is over and all
-- three are empty. The third one IS NAP_DISCARD_X, which is why the
-- draw is laid out as DECK_X + k * ASSIGN_PITCH rather than from a
-- list: the spaces are printed on the mat at that pitch and a draw
-- that does not use it lands between boxes.
EXAM_DRAW = 3

-- THE APPRENTICE IN THE TOP LEFT CORNER, with its three stat dice in
-- the band under it. It stood at the head of the right-hand column;
-- the corner is where the other three games put
-- their character, and this table has room for it because the clock
-- starts a row lower.
NAP_CHAR_X = CHAR_X

-- TWO PILES DOWN THE RIGHT, under the head of the column.
--
-- Completed Assignments stay in their Time Slot until End of Day and
-- then go face-up to a discard (rules/nap.html), so that pile is always
-- wanted. The second is for Tier III only: four of the six Devious
-- Opportunities pay nothing when completed, and you keep the card to
-- spend at the Final Exam (rules/nrj.html). A pile rather than four
-- spaces - they are kept, not laid out, and they stack.
--
-- Tier I's Following Setbacks and Tier II's Imposter Tasks need no
-- space at all: both go INTO the Assignment deck.
PILE_X = 23.5

-- A READOUT ABOVE EACH PILE, in the band between it and the card above
-- it - the same NAP_GAP / 2 the stat dice use, for the same reason.
-- Named here because setupNAP deals them and packUp sends them back.
CREDIT_PILE = 'Credit Record'
BANK_PILE = 'Banked Opportunities'
COUNTER_LIFT = NAP_GAP / 2

-- A 3DText IS NOT A CARD, and it was being dealt like one. build_mod.py
-- authors both plates lying flat and locked - rotX 90 is what makes a
-- 3DText readable from above - and deckOut turns whatever it takes out
-- FACEDOWN, which stood the plate on edge, pointing away. There was no
-- number over the Completed Credits pile and no hover text either,
-- which reads exactly like a counter that is not counting; the counter
-- was working the whole time and had nothing anyone could see.
TEXT_ROT = {90, 0, 0}
TEXT_Y = 1.5

function counterOut(nick, z)
  local o = deckOut(nick, {PILE_X, TEXT_Y, z}, TEXT_ROT)
  if o then o.setLock(true) end
  return o
end

-- Where the character you keep ends up. NAP's belongs at the head of its
-- own column; the other two are dealt across the table and keep the
-- middle.
CHAR_HOME = { NAP = {NAP_CHAR_X, ROW_CHAR},
              AoS = {AOS_TECH_X, AOS_ROW1 + AOS_WIDE_LIFT},
              IMP = {CHAR_X, ROW_CHAR} }

function col(i) return (i - 2.5) * (CARD_W + 1.0) end

-- ------------------------------------------------------------ the IMP table
-- JON, 2026-11-13: "mix all 11 together, create a draw deck and a
-- discard space for them (say in the top right corner). Label all the
-- spaces and create snap points. Create blank spaces and a completed
-- space for the Council Test cards."
--
-- WHY THE CANDIDATES BECOME ONE DECK. Nothing in the finale reads
-- which candidate a candidate is. A retained card answers its own
-- domain and every one is worth 2; a candidate answers nothing at all
-- unless you took the Understudy, who discards them by the COUNT -
-- "Discard 4 Candidates", "Discard 2 Candidates", and the card does
-- not care which four. So the three face-up stacks sorted by family
-- were three stacks of a distinction that does not exist, holding the
-- middle row against the one distinction that does.
--
-- AND THEY SHUFFLE TOGETHER BECAUSE THE CARD IS THE SAME CARD. An
-- Opportunity is 63.5 x 88.9 printed landscape, not a different size
-- (generator/gen.py), so a mixed deck is one stack of one stock with
-- its art turned - and a candidate is never looked at anyway.
--
-- ONE ROW PER STEP OF A SESSION, left to right along ROW_MAIN: the
-- Dossier you deploy from, the Exhibits standing in front of you, the
-- ones you have buried. The retained cards move UP to ROW_SIDE, which
-- is the row the geometry comment at the top of this file has called
-- the Research Pool's all along, and that hands the whole bottom band
-- to the dice.
IMP_GAP = 0.6
IMP_EDGE = 0.30
IMP_COL = CARD_W + IMP_GAP
-- A SPACE JUST UNDER A CARD, the way BAT's and AoS's are: the card
-- overhangs its box by a tenth rather than the boxes touching.
IMP_BOX_HW = (IMP_COL - 0.25) / 2
IMP_BOX_HD = (CARD_L - 0.30) / 2
IMP_WIDE_HW = (CARD_L - 0.30) / 2
IMP_WIDE_HD = (CARD_W - 0.30) / 2

-- THE BACK RIGHT CORNER, AND NOTHING IN IT LIES TURNED.
--
-- IT DID, FOR ONE BUILD, AND JON SAW IT: "Two piles is fine.
-- Rotatation issue." Turning everything was the wrong half of the fix.
-- The Devious Opportunities are LANDSCAPE cards, so turning THEM is
-- what stood that pile on end and hung it over the back edge; and the
-- Notes and Routines, turned, fitted their box and read sideways.
--
-- ROW_CHAR IS A LANDSCAPE ROW - the comment at the top of this file
-- says so: "characters, flush with the back edge (landscape there)". A
-- landscape card there reaches z 17.89, which is FELT.z1 exactly. A
-- portrait one reaches 19.05 and hangs 1.16 over the edge, so the
-- portrait stack drops by half the difference between the two card
-- dimensions and shares the back edge instead - which is the same
-- trick, and it costs what that comment used to say it cost: a portrait
-- card dropped that far reaches 1.07 INTO ROW_MAIN. So it stands past
-- the right-hand END of ROW_MAIN, and the deployed spaces go from five
-- to four to leave it the room.
IMP_CORNER_Z = ROW_CHAR + (CARD_W - CARD_L) / 2

function impCorner(k)
  return FELT.x1 - IMP_EDGE - CARD_L / 2 - (k - 1) * (CARD_L + IMP_GAP)
end

-- TWO CANDIDATE STACKS, BECAUSE A TTS DECK IS ONE CARD SHAPE.
--
-- THE BUG IN JON'S SCREENSHOT (2026-11-13): the Candidate deck came
-- out a tall blue slab with the Research Note back stretched sideways
-- across it, hanging out of its own box. The rotation was right. A
-- Deck in TTS takes its card size from the sheet its cards were cut
-- from, and the three families are not cut the same: a Devious
-- Opportunity is 1050x750 on NRJ_NAP_DeviousOpportunities_TTS.png and
-- a Research Note 750x1050. Merge them and the deck keeps ONE aspect
-- and paints the other family's back into it, stretched.
--
-- AT A TABLE THE EIGHTEEN REALLY DO SHUFFLE TOGETHER - every card in
-- the set is the same 63.5 x 88.9 stock and only the printing is
-- turned - so rules/nrj.html is right and stays as it is. This is the
-- mod paying for a limit of the tool, and it pays the smallest price
-- there is: two stacks instead of three, split by the one thing TTS
-- cannot mix, and neither of them sorted by anything the finale reads.
-- Draw from whichever you like; they are the same cards.
-- LEFT TO RIGHT: the landscape candidates, the discard both stacks
-- feed, and the portrait candidates past the end of ROW_MAIN. The
-- discard in the middle because either stack discards into it.
IMP_CANDW_X = impCorner(3)
IMP_CDIS_X = impCorner(2)

-- ONE ROW FOR THE WHOLE OF A SESSION, left to right along ROW_MAIN:
-- the Dossier you deploy from, the Exhibits standing in front of you,
-- and the ones you have buried. The Exhibit deck used to stand at
-- col(2), a card and a half left of centre, with nothing on the table
-- to say where a deployed Exhibit went or where a fallen one ends up.
--
-- IT STARTS CLEAR OF THE IMPOSTER'S COLUMN, not at the left edge of
-- the felt. The three stat dice sit under the Imposter card at z 10.71
-- and a card on ROW_MAIN reaches 10.75, so a Dossier at the left edge
-- is dealt ON TOP OF the Health die - which is exactly what the
-- harness caught.
IMP_MAIN_N = 6
IMP_MAIN_X0 = CHAR_X + CARD_L / 2 + IMP_GAP + CARD_W / 2

function impMainX(k)
  return IMP_MAIN_X0 + (k - 1) * IMP_COL
end

IMP_DOSSIER_X = impMainX(1)
IMP_DONE_X = impMainX(IMP_MAIN_N)

-- FOUR DEPLOYED SPACES, WHICH IS THE MEASURED CEILING. Peak Exhibits
-- standing at once across 20,000 modelled games: 1 in 58% of them, 2
-- in 25%, 3 in 6%, 4 in 0.2% and never more. It was five until the
-- portrait Candidate stack needed the seventh place on this row to
-- stand clear above - and the rules let you deploy the whole Dossier
-- if you like, so these are spaces to line cards up against and not a
-- limit: a fifth Exhibit stands beside them.
IMP_DEPLOYED = IMP_MAIN_N - 2

function impDeployX(k)
  return impMainX(1 + k)
end

-- THE PORTRAIT CANDIDATES, in the place ROW_MAIN's seventh would have
-- been. One pitch past COMPLETED and a row up: the only spot on this
-- table where a portrait card stands clear of both the back edge of
-- the felt and the row below it. Measured off impMainX rather than
-- typed, so the two cannot drift into each other.
IMP_CAND_X = impMainX(IMP_MAIN_N + 1)

-- WHERE EACH SHAPE OF CANDIDATE STANDS: [1] portrait, [2] landscape.
-- The families are dealt straight here rather than into the staging
-- band, so the stack is on the table from the first frame it exists.
IMP_CAND_HOME = { {IMP_CAND_X, IMP_CORNER_Z}, {IMP_CANDW_X, ROW_CHAR} }

-- AND A GROUNDED STAGING SPOT for the second family of a shape, which
-- has to wait somewhere to be folded into the first.
--
-- NOT pad(). pad() is the staging BAND at y 14, for an object in
-- transit between containers, and a DECK left there is a deck falling
-- twelve units while the next step tries to merge it. The standalone
-- deal never noticed, because cutOut's snapFirst sets its deck down at
-- y 1.6 four frames in; the campaign deal has no cut to make, so at
-- Jon's table all three families were still in the air when the merge
-- ran and two of them were lying in the band afterwards with the
-- corner empty. Same x as pad(i), on the table instead of above it.
function poolPad(i)
  return {(i - BAND_PADS / 2) * BAND_PITCH, 3, OFF_Z}
end


function attentionNow()
  local s = math.max(1, STATE.session + 1)
  return ATTENTION[((s - 1) % 5) + 1]
end

function attentionNext()
  local s = math.max(1, STATE.session + 1)
  return ATTENTION[(s % 5) + 1]
end

function say(msg) broadcastToAll(msg, {0.9, 0.86, 0.75}) end

-- ------------------------------------------------------------- the boxes
function boxOf(game) return getObjectFromGUID(BOX[game]) end

-- THE CARRY-FORWARD BAG, TURNED INTO AN OBJECT HERE AND NOWHERE ELSE.
--
-- It is deliberately not one of BOX - carry_box() in build_mod.py says
-- why at length - so nothing working through that table can reach it:
-- deckOut does not deal from it, putHome does not file into it and Pack
-- up does not sweep towards it. Two callers, and they are the whole
-- list: settle() drops it onto the rail with the four boxes, and the
-- Imposter setup reads what you carried forward. Nothing in the script
-- ever puts a card IN - that is the player's hand, by design.
function carryBag()
  if not CARRY then return nil end
  return getObjectFromGUID(CARRY)
end

-- IS THIS THAT BAG? Asked through carryBag so there is still one place
-- that turns the GUID into an object.
function isCarry(obj)
  if not obj then return false end
  local b = carryBag()
  return b ~= nil and obj.getGUID() == b.getGUID()
end

-- The box a card or deck belongs to. Cards taken out of a deck are named
-- "<deck label> <n>", so the trailing number comes off before the lookup.
function homeBox(nick)
  if not nick or nick == '' then return nil end
  local game = HOME[nick] or HOME[(nick:gsub(' %d+$', ''))]
  if not game then return nil end
  return boxOf(game)
end

-- THE MARKERS ARE NOT IN A BAG. The Chip and the Health, Strategy and
-- Recovery dice sit loose on the table, so a setup finds them by name
-- where they are rather than taking them out of anything, and Pack up
-- puts them back at DICE_HOME instead of bagging them.
function marker(name)
  for _, o in ipairs(getAllObjects()) do
    if o.getName() == name then return o end
  end
  return nil
end

-- EVERY OBJECT OF THAT NAME, in an order that does not change.
-- marker() answers with whichever one getAllObjects reaches first,
-- which is the whole answer for the Chip or the Health die because
-- there is one of each - but there are four Purple dice, and BAT gives
-- one to every Rat. Sorted by GUID so the same die goes to the same
-- Rat on every setup: getAllObjects promises no order, and a row that
-- reshuffles itself between two setups of the same game looks like a
-- bug even when it is not.
function markersNamed(name)
  local out = {}
  for _, o in ipairs(getAllObjects()) do
    if o.getName() == name then table.insert(out, o) end
  end
  table.sort(out, function(a, b) return a.getGUID() < b.getGUID() end)
  return out
end

-- THE FACE FIRST, THE MOVE AFTER, AND A FRAME BETWEEN THEM.
--
-- setPositionSmooth is a tween; setRotationValue is a physics call that
-- re-seats the object. Issued in that order in the same frame, the
-- rotation cancelled the move: the three stat dice stayed down in the
-- dice row showing the right numbers, while the Chip - the one call
-- here that passes no value - moved as it should. That difference is
-- what the symptom was.
--
-- And a BACKSTOP, because the above is a diagnosis made at a distance
-- from the table. Half a second later, a die that is still not where it
-- was sent is put there outright: setPosition is instant, so there is
-- no tween for anything to interrupt.
function setMarker(name, x, z, value, face, onto)
  return moveMarker(marker(name), x, z, value, face, onto)
end

-- WHERE A MARKER IS LET GO. 1.6 is a height for bare felt, and every
-- marker move in the mod used it whatever was already lying at the
-- destination.
--
-- THAT IS A BUG WHEREVER A DIE STANDS ON A CARD. A die is 1.62 across
-- at DIE_SCALE, so its own bottom is 0.81 below its centre: let go at
-- 1.6 its underside is at 0.79, which is below the face of a card
-- lying on the felt. The move is made with collide off - that is what
-- lets it cross the table without shoving cards about - so nothing
-- stops the die arriving INSIDE the card, and which way Unity then
-- pushes the pair apart is not ours to choose. BAT stands two dice on
-- a Lab Rat and one on the Health track, and all three have now been
-- seen to lose: the Red die started under its Rat (Jon, 2026-11-12)
-- and the Health die under the track card before that.
DROP_Y = 1.6
-- What the three on-card calls pass, so a call site says which it
-- means instead of ending in a bare true.
ONTO = true
-- How far above the card a die is let go - see dropOnto.
ONTO_LIFT = 0.5

-- SO ASK THE TABLE RATHER THAN WORKING IT OUT. How thick a card is,
-- how thick the overlay is and where the felt's surface really sits
-- are Unity's numbers, not this script's, and every attempt to derive
-- them here would be a guess that goes stale the day a scale changes.
-- getBounds is a world-space box: this finds the tallest thing already
-- standing at the destination and puts the die on top of it.
--
-- BY ONTO_LIFT, NOT BY 0.05. A hair of clearance was chosen so the die
-- could not bounce off a corner it was placed on, and that is the bug
-- it left: the Rat it stands on was DEALT, from y = 3 by column(), and
-- is still settling five steps later. A die let go 0.05 above where
-- that card was measured is INSIDE it by the time it arrives, and
-- which way Unity pushes the pair apart is not ours to choose - so the
-- Red die went under its Rat again (Jon, 2026-11-12) after the
-- measurement itself had been fixed. A real drop cannot lose, and
-- 0.5 over the middle of a card is not a corner to bounce off: the two
-- BAT markers are inset BAT_MARK_IN = 1.25 from the edges.
--
-- IT NEVER GOES LOWER THAN DROP_Y, so a destination with nothing at it
-- behaves exactly as it did before.
function dropOnto(o, x, z)
  local half
  if not pcall(function() half = o.getBounds().size.y / 2 end) then
    return DROP_Y
  end
  local top
  for _, c in ipairs(getAllObjects()) do
    if c ~= o then
      pcall(function()
        local b = c.getBounds()
        if math.abs(b.center.x - x) <= b.size.x / 2
           and math.abs(b.center.z - z) <= b.size.z / 2 then
          local t = b.center.y + b.size.y / 2
          if not top or t > top then top = t end
        end
      end)
    end
  end
  if not top then return DROP_Y end
  return math.max(DROP_Y, top + half + ONTO_LIFT)
end

-- AND A DIE THAT LOST THE RACE ANYWAY IS PUT BACK ON TOP.
--
-- The drop above clears a card that is lying still. A card that is
-- still settling can come to rest OVER the die regardless, and the die
-- is then under it with nothing on the table to say so - which is how
-- this was reported twice, once for the Health die under the track card
-- and once for the Red die under its Rat.
--
-- ASKED AFTER EVERYTHING HAS LANDED, so the measurement is of a table
-- at rest. The predicate is not "is the die high enough" - a die
-- resting ON the card sits ONTO_LIFT lower than dropOnto would place
-- it, and lifting that one would leave it hanging in the air. It is
-- "is the die lower than it would be if it were sitting on the card",
-- which only a die inside or under the card can be.
function liftIfUnder(o, x, z)
  if not o then return false end
  local y = dropOnto(o, x, z)
  if y <= DROP_Y then return false end
  local ok, p = pcall(function() return o.getPosition() end)
  if not ok or not p then return false end
  if p.y >= y - ONTO_LIFT - 0.02 then return false end
  o.setPosition({x, y, z})
  return true
end

-- THE SAME MOVE, GIVEN THE OBJECT. BAT's dice rows cannot go through
-- setMarker - there are four dice to one name - and the tween, the
-- backstop and the ordering below are the part that was hard to get
-- right, so they are not written twice.
function moveMarker(o, x, z, value, face, onto)
  if not o then return nil end
  local name = o.getName() or 'that die'
  -- ONTO WHATEVER IS THERE, for the three dice that stand on a card.
  -- Measured before the move, because the die is still at its old
  -- position and so is not its own answer.
  local y = onto and dropOnto(o, x, z) or DROP_Y
  o.setLock(false)
  if value then
    local ok = pcall(function() o.setRotationValue(value) end)
    if not ok then say(name .. ' has no numbered faces to set.') end
  end
  Wait.frames(function()
    o.setPositionSmooth({x, y, z}, false, true)
    Wait.frames(function()
      local p = o.getPosition()
      if math.abs(p.x - x) > 1.0 or math.abs(p.z - z) > 1.0 then
        o.setPosition({x, y, z})
      end
      -- THE TURN GOES LAST, AND IT IS NOT A TWEEN. The Chip was turned
      -- with setRotationSmooth at the top of this step and the move
      -- started two frames later, which cancelled it part way round -
      -- the same collision that stopped the stat dice moving, with the
      -- roles the other way about. Nothing can interrupt a setRotation
      -- that happens after everything else has landed.
      if face then
        local r = o.getRotation()
        o.setRotation({r.x, face[1], face[2]})
      end
      -- AND LAST OF ALL, THE ONE THAT CANNOT BE GOT RIGHT IN ADVANCE.
      -- Everything at the destination has stopped moving by now, so
      -- this is the first moment the question can be answered.
      if onto then liftIfUnder(o, x, z) end
    end, 30)
  end, 2)
  return o
end

-- ONE PURPLE, BLUE, GREEN AND YELLOW UNDER EVERY RAT.
--
-- The Tyrant's six dice - 2 Purple / 2 Blue / 1 Green / 1 Yellow - come
-- out of this same supply when it wakes, so they come off the Rats'
-- rows; there is no separate Tyrant die in the mod to deal.
function batRatDice()
  for i, colour in ipairs(BAT_RAT_DICE) do
    local pool = markersNamed(colour)
    for r = 1, BAT_ROWS do
      -- THE COLOUR IS THE SLOT IN THE BLOCK, not a column of the
      -- table: Purple and Blue above, Green and Yellow below, so
      -- every Rat's four dice read in the order the borrowing table
      -- restricts them in.
      if pool[r] then
        moveMarker(pool[r], batDieX(r, i), batDieZ(r, i))
      end
    end
    if #pool < BAT_ROWS then
      say('Only ' .. #pool .. ' ' .. colour .. ' dice found -- ' ..
          BAT_ROWS .. ' Rats need ' .. BAT_ROWS .. '.')
    end
  end
end

-- THE TWO FACES, AND WHICH GAME READS WHICH. They were one chip with
-- a picture on each side until the day a Custom_Token turned out to
-- show its one image mirrored underneath; they are two objects now,
-- and no game reads both. The one a game does not read goes into its
-- own box at setup rather than lying on the table being a thing to
-- wonder about.
FACE_OF = { Chip = 'NAP', Dial = 'BAT' }

function stowFaces(game)
  for nick, owner in pairs(FACE_OF) do
    if owner ~= game then
      local o = marker(nick)
      if o then
        o.setLock(false)
        putHome(o)
      end
    end
  end
end

-- EVERY LOOSE THING, BY GUID. This walked DICE_HOME, which is keyed
-- by NAME - and there are four Purple dice, four Blue, four Green and
-- four Yellow with one name each between them, so marker() found the
-- first of each and Pack up left fourteen of the seventeen dice
-- wherever the game had put them. MARKER_HOME is generated by
-- build_mod.py as it lays each object down, so every die, the Chip
-- and the Dial all know their own place and no two of them share an
-- entry.
function markersHome()
  for id, p in pairs(MARKER_HOME) do
    local o = getObjectFromGUID(id)
    if o then
      o.setLock(false)
      o.setPositionSmooth({p[1], 1.6, p[2]}, false, true)
    else
      -- ...OR OUT OF A BOX. A setup stows the face its game does not
      -- read, and getObjectFromGUID cannot see inside a bag, so Pack
      -- up has to go and look. Without this the Chip stayed in the
      -- NAP box after a game of BAT and the next NAP setup found no
      -- Chip to turn.
      fetchHome(id, p)
    end
  end
end

function fetchHome(id, p)
  for _, g in pairs(BOX) do
    local b = getObjectFromGUID(g)
    for _, e in ipairs(contents(b) or {}) do
      if e.guid == id then
        b.takeObject({guid = id, position = {p[1], 1.6, p[2]},
                      smooth = false})
        return true
      end
    end
  end
  return false
end

-- Which deck a card belongs to. DECK_OF is generated from decks.py and
-- answers to both names: a 'Task 7' and an 'Assignment' both go home
-- to 'Assignment'.
function deckLabel(name)
  local base = (name or ''):gsub(' %d+$', '')
  return DECK_OF[base] or base
end

-- The three TTS types that have an inside. Everything else - Card,
-- Dice, Tile, 3DText, Figurine - does not.
CONTAINER = { Deck = true, Bag = true, Infinite = true }

-- WHAT IS INSIDE AN OBJECT, or nil if it is not the kind of thing that
-- has an inside.
--
-- ASK WHAT IT IS; DO NOT ASK IT FOR ITS CONTENTS AND SEE. getObjects()
-- exists on every TTS object, so `o.getObjects and o.getObjects()` is
-- not a guard in front of the call - it IS the call, and the test in
-- front of it always passes. And TTS does not raise when the call is
-- wrong: it prints a red
--
--   Lua Error <getObjects>: Attempting to call getObjects() on an
--   object that does not support getObjects()
--
-- into the chat, attributed to the object, and hands back nil. pcall
-- cannot suppress a message, which is why wrapping it was no use at
-- all: Jon's chat filled up with one line per die on every load.
--
-- So the only way not to see it is not to make the call. obj.type is
-- a plain string on every object and costs nothing to read.
--
-- WHAT IT COST BEFORE: firstCard is asked of every object on the
-- table, which took boxFor with it, and boxFor is how putHome and the
-- whole pack-up decide where a thing belongs. cardsAt had the same
-- line from the day the pile counters were written, so a die resting
-- near a pile silently stopped the count - which is half of why the
-- plate over the Completed Credits pile never showed a number.
function contents(obj)
  if not obj then return nil end
  local ok, kind = pcall(function() return obj.type end)
  if ok and kind ~= nil and not CONTAINER[kind] then return nil end
  local got, kids = pcall(function() return obj.getObjects() end)
  if got and kids then return kids end
  return nil
end

-- THE NAME THE CARDS OF A DECK CARRY, which is not the deck's own: a
-- card of Time Slots is a Time Slot.
--
-- AND A DECK CAN HAVE NO NAME AT ALL. deckOut builds one out of loose
-- cards whenever the box holds no deck under that label, which is what a
-- played game leaves behind once TTS has collapsed a dealt deck into its
-- last card - and setName is REFUSED on a deck TTS built in this frame,
-- so what deckOut hands back is nameless however carefully it asked.
-- CARD_NAME[''] is then nil, the label is '', every `label .. ' ' .. i`
-- misses, and the deal places NOTHING AND SAYS NOTHING: three Time Slots
-- became none on the second setup of a session, and the nameless deck sat
-- in the staging band where no box would take it. So fall back to what
-- the cards inside it call themselves.
-- THE GUID OF ONE NAMED CARD INSIDE A DECK, asked while the deck is still
-- alive. What it is for is holding on to the card a deal means to LEAVE
-- BEHIND, since that card is the one TTS will respawn under this GUID when
-- the deck collapses around it.
function cardGuid(deck, nick)
  if not deck then return nil end
  for _, e in ipairs(deck.getObjects() or {}) do
    if e.nickname == nick then return e.guid end
  end
  return nil
end

function cardLabel(deck)
  local n = (deck and deck.getName()) or ''
  local lab = CARD_NAME[n] or n
  if lab ~= '' then return lab end
  local fc = firstCard(deck)
  return (fc and fc:gsub(' %d+$', '')) or ''
end

-- The first card inside something, or nil if it holds none.
function firstCard(obj)
  local kids = contents(obj)
  if kids then
    for _, e in ipairs(kids) do
      if e.nickname and e.nickname ~= '' then return e.nickname end
    end
  end
  return nil
end

-- WHICH BAG AN OBJECT BELONGS IN, asked of the object rather than of
-- its name. A PILE THE PLAYER BUILT HAS NO NAME: the Completed Credits
-- pile is precisely that, cards dropped on each other, and TTS gives
-- the deck it makes no nickname at all. homeBox had nothing to look up,
-- so Pack up walked past the biggest pile on the table and then
-- reported it as still out under a blank name.
function boxFor(obj)
  if not obj then return nil end
  local b = homeBox(obj.getName())
  if not b then b = homeBox(firstCard(obj)) end
  -- NOTHING IS ITS OWN HOME. A box answers to the first deck
  -- inside it, so asking this of one of the four boxes hands back
  -- the box itself - and unmix, which asks it of every object on
  -- the table, would then take every deck out of every box and
  -- tip it onto the felt.
  --
  -- BY GUID, NOT BY ==. Two references to the same TTS object do
  -- not always compare equal, so the identity test quietly did
  -- nothing and the bag was still its own home.
  if b ~= nil and b.getGUID() == obj.getGUID() then return nil end
  -- AND THE CARRY-FORWARD BAG HAS NO HOME EITHER, which is not the
  -- same statement as "it is not one of BOX" and was the hole.
  --
  -- This function does not ask BOX. It asks what is INSIDE the object,
  -- and a bag holding a Research Note answers NRJ through firstCard -
  -- so a carry bag with cards in it was an object Pack up had a box
  -- for. unmix() called every card in it a stray and took all but the
  -- last one out onto the felt, where the pack-up passes filed them
  -- into the game boxes; packable() handed back the NRJ box, so the
  -- sweep would have put the CARRY BAG inside it. Two Research Notes
  -- in, press any setup button, one Research Note left.
  --
  -- EVERY CHECK OF THIS PASSED, because every one of them asked of an
  -- EMPTY bag: firstCard is nil then, so there was nothing to look up
  -- and no home to find. Empty is the one state the bag is never in
  -- when it matters.
  if isCarry(obj) then return nil end
  return b
end

-- WHAT PACK UP TAKES AWAY, which is not the same as what has a box.
--
-- The Chip and the Dial each have one, because a setup stows the face
-- its game does not read - but Pack up's job for a marker is to put
-- it back in the row at the bottom of the table, which markersHome
-- does. One predicate, so the sweep, the report at the end of it and
-- the harness cannot disagree about which objects are its business.
function packable(o)
  if not o then return nil end
  if MARKER_HOME[o.getGUID()] ~= nil then return nil end
  -- AND THE RULES STAY OUT. Each book has a box, because showRules
  -- puts the three a game does not want back in them - but clearing
  -- the table at the end of a game is no reason to take the rules
  -- away from somebody who may still be reading them.
  if isRulebook(o) then return nil end
  return boxFor(o)
end

-- TAKE THE STRANGERS OUT OF A DECK BEFORE IT IS STOWED.
--
-- A setup MERGES decks: the six Opportunities and the Setbacks go into
-- the Assignment deck, and when the pack-up puts that deck away the
-- Opportunities are inside it. The next setup asked for a deck called
-- Opportunities, found nothing, said MISSING DECK and dealt a
-- 38-card Assignment deck with no Opportunities left to add.
--
-- The strangers come out here and go into the box as single cards; a
-- deckOut gathers its own back up, so the deck is whole again next
-- time without anything having to remember what was merged where.
function unmix()
  for _, o in ipairs(getAllObjects()) do
    if boxFor(o) and count(o) > 1 then
      -- A pile is whatever is in it, not a deck of nothing: without
      -- this every card in the Completed Credits pile counts as a
      -- stranger and the pile is taken apart card by card.
      --
      -- AND A NAME THIS MOD DOES NOT PRINT IS NO BETTER THAN NO NAME
      -- (2026-11-13). This asked whether the name was EMPTY, which was
      -- the same question until the Imposter setup began naming a deck
      -- Candidates: nothing inside it had that label, so every one of
      -- the 11 was a stranger, and the guard that spares the last card
      -- left ONE of them inside an object called Candidates. A box
      -- cannot see into a deck it holds, so that card was invisible to
      -- the next deal - the Candidate deck came out 11, then 10, then
      -- 9, and the census said every card still existed the whole
      -- time. DECK_OF is the mod's own table of what it prints, which
      -- makes this the right question rather than a luckier one.
      local mine = deckLabel(o.getName())
      if mine == '' or DECK_OF[mine] == nil then
        mine = deckLabel(firstCard(o))
      end
      local strays = {}
      for _, e in ipairs(contents(o) or {}) do
        if deckLabel(e.nickname) ~= mine then
          table.insert(strays, e.guid)
        end
      end
      for _, g in ipairs(strays) do
        -- NEVER THE LAST ONE: a deck of one card is a card, and taking
        -- a card out of a card throws.
        if count(o) > 1 then
          o.takeObject({guid = g, position = OFF, smooth = false})
        end
      end
    end
  end
end

-- ONE ATTEMPT AT A BAG IS NOT A PUT. TTS refuses roughly one in three
-- under load - that is what twenty pack-up passes are for - and every
-- other caller here made a single attempt and walked away. A refused
-- put leaves the card hanging in the staging band, from where it drops
-- onto the table looking like something the setup dealt, or simply
-- misses the deal it was being gathered for.
--
-- So look again. The object is gone from getAllObjects() once the bag
-- has it, which is the only honest way to tell that the put took; the
-- GUID is read before the attempt because a swallowed object cannot be
-- asked for it afterwards.
-- NAME A PILE ON THE WAY INTO A BOX. A box cannot see inside a
-- deck it holds - findDeck matches a nickname and the gather loop
-- reads the box's top level - so a nameless pile put away is
-- cards nobody can get back: the next setup deals without them
-- and says nothing at all. The Completed Credits pile is exactly
-- that, cards the player dropped onto each other, and TTS gives
-- the deck it makes no nickname.
--
-- unmix has already taken the strangers out by the time a
-- pack-up reaches this, so what is left belongs to one deck and
-- can be named after it.
function nameIt(obj)
  if not obj or count(obj) <= 1 then return end
  local n = obj.getName()
  -- A NAME THE MOD PRINTS IS KEPT; ANYTHING ELSE IS RENAMED FOR WHAT
  -- IS IN IT. Empty was the only case this had to answer for until the
  -- Imposter setup named a deck Candidates - see unmix above. By the
  -- time a pack-up reaches here unmix has taken the strangers out, so
  -- what is left is one deck under the wrong name.
  if n ~= nil and n ~= '' and DECK_OF[(n:gsub(' %d+$', ''))] ~= nil then
    return
  end
  local lab = deckLabel(firstCard(obj))
  if lab and lab ~= '' then obj.setName(lab) end
end

-- A MERGE CAN BE REFUSED, EXACTLY AS A BAG PUT CAN.
--
-- TTS drops objects fed to a container faster than it can animate
-- them. putHome retries by GUID for that reason and packUp sweeps
-- repeatedly for the same one - but deckOut's two gather loops put
-- ONCE and never looked, and a refused card is left lying where
-- takeObject dropped it, which is OFF: the staging band at dead
-- centre of the bottom edge, face down and wearing a back.
--
-- ONE PER PRESS OF THE CHARACTER BUTTON (Jon, 2026-11-12), in NAP, AoS
-- and the Imposter scenario and in no other game - because those three
-- are the ones with a character to cycle, and showChar files the card
-- that is out and then has deckOut gather it straight back. Press it
-- six times and six blank cards are stacked in the band.
--
-- SO ASK THE DECK WHETHER IT TOOK THE CARD, AND PUT IT AGAIN IF NOT.
-- Counting the deck is the test, not scanning the table: a card is on
-- the table for a frame or two after a put that DID take, and a card
-- in transit to OFF is on the table legitimately. The first version of
-- this retried from a Wait a few frames later and compared positions,
-- and it filed away cards AoS had put at OFF on purpose - every setup
-- after the first dealt a different deck.
--
-- AND HOME AFTER EIGHT. A container that goes on refusing is not going
-- to start; a card in its own bag is gathered by the next deckOut, and
-- a card in the band is the blank one at the bottom edge. Reaching
-- this line takes a deck that refuses while the bag still works, which
-- is what gather_assertions' jammed load is for: under a refusal that
-- stops the bag too, dropping it changes nothing at all.
--
-- AND EVERY OTHER SCRIPTED PUT GOES THROUGH HERE NOW (2026-11-12).
-- moveN and merge each made one attempt and walked away, and that was
-- the whole of the second setup looking different from the first: the
-- Opportunities and the Setbacks are MERGED into the Assignment deck,
-- so a refused merge left them in the band and dealt a deck without
-- them; BAT's Specimens and AoS's Routine and Unstable Programs are
-- MOVED, so a refused move left those there instead; and FINF Increase
-- 3 hid one or two of the three cards it says it hides. The harness
-- could not see any of it, because the stub refused bag puts only.
function stillOut(gid)
  for _, o in ipairs(getAllObjects()) do
    if o.getGUID() == gid then return true end
  end
  return false
end

-- WHERE THE RECEIVER IS NOW, after a put that may have consumed it.
--
-- A CARD THAT RECEIVES A CARD IS DESTROYED. TTS builds a new deck out
-- of the two and gives it a fresh GUID, so the handle the script holds
-- is a corpse and every call on it afterwards is a red line in Jon's
-- chat. The card is not lost, though: it is inside that new deck under
-- its own GUID, so the live container is whatever holds it now.
--
-- TOP LEVEL FIRST, because that is the answer every time the receiver
-- was already a deck and survived the put. A Deck's contents are read
-- only when it was not, and a Bag's never: putHome sends refused cards
-- into one, and a bag is not a receiver anything should go on putting
-- into.
function liveDeck(gid)
  if gid == nil then return nil end
  local all = getAllObjects()
  for _, o in ipairs(all) do
    if o.getGUID() == gid then return o end
  end
  for _, o in ipairs(all) do
    local ok, kind = pcall(function() return o.type end)
    if ok and kind == 'Deck' then
      for _, e in ipairs(contents(o) or {}) do
        if e.guid == gid then return o end
      end
    end
  end
  return nil
end

-- EIGHT ATTEMPTS AT A CARD AS WELL AS AT A DECK, and the live receiver
-- handed back.
--
-- THIS USED TO MAKE EXACTLY ONE ATTEMPT AT A CARD, to keep from
-- putting at the corpse described above, and the cost of that was
-- cards. deckOut builds a deck out of whatever it finds lying loose
-- and the FIRST card it finds IS the receiver, so every other card of
-- that deck was a single-card put with one attempt behind it:
-- rebuilding the Opportunities after a game sent five of the six
-- straight back into the bag and the next NAP dealt a 29-card
-- Assignment deck, and the Time Slots came out one card instead of
-- three the same way. Both were silent.
--
-- THERE IS NO CORPSE TO PUT AT ANY MORE, because the receiver is
-- re-acquired after every attempt: liveDeck answers with d itself when
-- the put was refused and with the deck TTS has just built when it
-- took. count() is only ever asked of an object liveDeck has just
-- found among getAllObjects, never of the handle that went into the
-- put. CALLERS MUST USE WHAT COMES BACK - the GUID they passed in can
-- be inside it.
function gatherInto(d, c)
  if not d then return nil end
  if not c then return d end
  local cid = c.getGUID()
  for _ = 1, 8 do
    local was, before = d.getGUID(), count(d)
    d.putObject(c)
    local live = liveDeck(was)
    -- GONE ENTIRELY. Nothing here can have done that, and a second put
    -- at a handle getAllObjects cannot find is the red line this
    -- function exists to avoid.
    if live == nil then return d end
    -- DID IT TAKE? One question answers both receivers. A deck that
    -- survived the put has grown by what went in; a single card has
    -- been REPLACED by a deck of the two, which liveDeck hands back,
    -- and that deck holds two where the card counted one - so either
    -- way the count went up. `before` was read while d was alive and
    -- `live` is an object getAllObjects has just listed, so neither
    -- count is asked of a corpse.
    --
    -- OR THE CARD IS NOT OUT AT ALL, which is belt and braces for the
    -- real table: a card lingers for a frame or two after a put that
    -- did take. The harness cannot show that - dropping this half
    -- changed no assertion, measured 2026-11-12 - so it is here on the
    -- strength of the table, not of a test.
    if count(live) > before or not stillOut(cid) then return live end
    d = live
  end
  putHome(c)
  return d
end

-- IS IT IN THERE? ASK THE BAG. Used to decide whether a put was
-- taken, which is the same question gatherInto asks of a deck and for
-- the same reason - and the reason it is asked of the CONTAINER rather
-- than of the table is below.
function inBox(b, gid)
  if not b or not gid then return false end
  for _, e in ipairs(b.getObjects()) do
    if e.guid == gid then return true end
  end
  return false
end

-- WHAT A DECK IS MADE OF, CAPTURED BEFORE ANYTHING IS TAKEN OUT OF IT.
--
-- A DECK CUT TO ONE CARD IS NOT A DECK. TTS destroys it and respawns that
-- last card under the CARD's own GUID, so from that moment the handle a
-- setup is holding is a corpse: putHome(deck) files nothing at all and
-- says nothing, and the card stands wherever the deck stood - which is
-- OFF, dead centre of the near edge. That is why column() ends in
-- snapFirst(label, ...) and looks its last card up BY NAME rather than
-- through the deck it came out of.
--
-- SO ASK THE DECK WHAT IT HOLDS WHILE IT IS STILL ALIVE. Calling
-- getObjects() after the takes is the same mistake one step on: it logs
-- "object has been destroyed" in red and hands back nothing.
function cardIds(deck)
  local was = {gid = deck.getGUID(), ids = {}}
  for _, c in ipairs(deck.getObjects() or {}) do
    table.insert(was.ids, c.guid)
  end
  return was
end

-- PUT HOME WHATEVER IS LEFT OF THAT DECK, by GUID and a few frames later.
--
-- BOTH HANDLES ARE ASKED FOR BY GUID because only one of them is alive and
-- which one depends on how many cards are left: at one card the deck is
-- gone and the card is loose, at two or more the deck survives with the
-- cards inside it. getObjectFromGUID answers nil for whichever is not
-- there - and for a card that is INSIDE something, which is what keeps
-- this from filing the cards the deal just dealt.
--
-- DEFERRED, because the respawn is not guaranteed to have happened in the
-- frame the take was made in. putHome has its own retry for a refused
-- put; it has none for an object it cannot find at all.
--
-- AND `keep` IS NOT OPTIONAL POLISH. A card the deal put INTO something -
-- moveN's keepers go into dst - is inside a container, and
-- getObjectFromGUID answers nil for those, so they need no naming. A card
-- the deal left LOOSE ON THE TABLE is one this would cheerfully file back
-- into the box: that is startMasterAdept exactly, where the single card
-- the player is meant to read sits alone at the head of the top row.
function putRestHome(was, keep)
  if not was then return end
  local skip = {}
  if type(keep) == 'table' then
    for _, g in ipairs(keep) do skip[g] = true end
  elseif keep then
    skip[keep] = true
  end
  -- THE LIVING DECK GOES HOME IN THIS FRAME, and that is not an
  -- optimisation. A deck dropped at OFF a step ago is FALLING, and TTS
  -- merges a falling container wrongly - see putObject's own note in
  -- tts/test_setup.py, and the Imposter setup that found it. Waiting two
  -- frames to file a deck that was never destroyed introduces exactly
  -- that hazard, which the suite catches as "merged into a falling deck"
  -- at every rung of NAP and AoS.
  local d = getObjectFromGUID(was.gid)
  if d then putHome(d) end
  -- AND THE SWEEP RUNS EITHER WAY, a few frames later, because the only
  -- case it has to cover is the one where the deck is GONE: either it
  -- just went into the box, and its cards are inside it where
  -- getObjectFromGUID cannot reach them, or TTS collapsed it and the last
  -- card is loose under its own GUID. Both answers are read off the same
  -- sweep, so this does not have to know which happened - and a put that
  -- was merely REFUSED leaves the deck out, which putHome's own retry is
  -- already holding.
  Wait.frames(function()
    if getObjectFromGUID(was.gid) then return end
    for _, g in ipairs(was.ids) do
      local o = (not skip[g]) and getObjectFromGUID(g)
      if o then putHome(o) end
    end
  end, 2)
end

-- A RETRY THAT OUTLIVES ITS CARD FILES SOMEBODY ELSE'S.
--
-- This used to post the card to its bag, always schedule a look six
-- frames later, and re-post whatever was out under that GUID. Read it
-- against showChar, which files the character that is out and then has
-- deckOut deal from the same stack: a refused put leaves a chain alive
-- across the deal, and six frames after the deal the chain looks, sees
-- that GUID out on the table - because it has just been dealt there -
-- and files the card the player asked for.
--
-- WHICH IS WHY HALF THE PRESSES WORKED (Jon, 2026-11-12: "sometime the
-- card stays on the table. Other times it goes back to the bag"). Six
-- characters live on three cards, so every other press is a FLIP: the
-- same card comes back out, under the same GUID, and only those
-- presses can be caught. NAP and AoS lost 3 of 8 presses with the bag
-- refusing one put in three, the finale 5 of 12.
--
-- NO POSITION TEST CAN FIX IT, which is worth writing down because it
-- is the obvious next idea: the card is re-dealt to the very spot
-- putHome found it, so "has it moved" is false there. Nor can
-- the chain ask the bag at retry time - by then deckOut has taken the
-- card back OUT of the bag, legitimately, and the answer is no.
--
-- SO TEST THE PUT WHEN IT HAPPENS, AND ONLY WAIT IF IT WAS REFUSED.
-- The bag either has the card or it does not, and it knows at once; a
-- chain then exists only while there is really something to retry, and
-- cannot be alive at all once the card is where it belongs.
--
-- STILL DEFERRED RATHER THAN LOOPED, unlike gatherInto: what TTS
-- refuses is a container put in a frame, so a second attempt in the
-- same frame is the attempt that was already turned down. Six frames
-- is what packUp's sweep found it needed.
function putHome(obj, tries)
  if not obj then return end
  local b = boxFor(obj)
  if not b then return end
  local gid = obj.getGUID()
  tries = tries or 0
  -- NOT UNTIL IT HAS A NAME, for the reason post() gives: setName is
  -- refused on a deck TTS built this frame - two cards dropped at OFF
  -- landing on each other - and a nameless deck in a box is cards
  -- nobody can get back. A few frames later it is old enough to take
  -- one, and this already has a retry to wait in.
  nameIt(obj)
  if count(obj) > 1 and (obj.getName() or '') == '' then
    if tries >= 8 then return end
    Wait.frames(function()
      local o = getObjectFromGUID(gid)
      if o then putHome(o, tries + 1) end
    end, 6)
    return
  end
  obj.setLock(false)
  b.putObject(obj)
  if inBox(b, gid) then return end
  tries = tries + 1
  if tries >= 8 then return end
  -- getObjectFromGUID ANSWERS NIL FOR A CARD IN A CONTAINER, so this is
  -- the old scan of getAllObjects without the scan: gone from the table
  -- means in the bag, in the deck deckOut just gathered it into, or
  -- genuinely gone - and none of those wants posting again.
  Wait.frames(function()
    local o = getObjectFromGUID(gid)
    if o then putHome(o, tries) end
  end, 6)
end

-- The named deck, wherever it currently is: inside a box, or already out
-- on the table from an earlier setup.
function findDeck(label)
  for _, g in pairs(BOX) do
    local b = getObjectFromGUID(g)
    if b then
      for _, e in ipairs(b.getObjects()) do
        if e.nickname == label then return b, e.guid end
      end
    end
  end
  for _, o in ipairs(getAllObjects()) do
    if o.getName() == label then return nil, nil, o end
  end
  return nil, nil, nil
end

-- Is this card one of that deck's? A DECK'S CARDS ARE ITS NAME AND A
-- NUMBER, and nothing else is: matching the name and a space made
-- 'Imposter Task 1' a card of the Imposters, so the finale gathered
-- the four Tier II Tasks into the five Imposters and dealt nine
-- characters to choose between.
function isCardOf(name, one)
  name = name or ''
  if name:sub(1, #one + 1) ~= one .. ' ' then return false end
  return name:sub(#one + 2):match('^%d+$') ~= nil
end

-- Take the named deck OUT of its box and put it at pos - AND EVERY
-- CARD OF IT that an earlier game left lying in the box beside it.
--
-- findDeck MATCHES A NICKNAME EXACTLY, and a deck does not survive
-- being played with. column() deals the Time Slots and leaves a deck
-- of one called 'Time Slots' next to two loose 'Time Slot' cards;
-- choosing an Apprentice takes one card out of three. Pack up stows
-- each of those separately, because that is what they are by then, and
-- the next setup took the deck out and dealt whatever was left in it:
-- one Time Slot where there should have been three.
function deckOut(label, pos, rot)
  local b, gu, loose = findDeck(label)
  local d = nil
  if b then
    d = b.takeObject({guid = gu, position = pos, rotation = rot or FACEDOWN,
                      smooth = false})
  elseif loose then
    loose.setLock(false)
    d = loose
  end
  -- The cards of this deck carry a name of their own, which is not the
  -- deck's: a card of Time Slots is a Time Slot.
  local one = CARD_NAME[label] or label
  for _, g in pairs(BOX) do
    local box = getObjectFromGUID(g)
    if box then
      local want = {}
      for _, e in ipairs(box.getObjects()) do
        if isCardOf(e.nickname, one) then table.insert(want, e.guid) end
      end
      for _, gid in ipairs(want) do
        local c = box.takeObject({guid = gid, position = OFF, smooth = false})
        if c then
          if d then d = gatherInto(d, c) else d = c end
        end
      end
    end
  end
  -- AND OFF THE TABLE, not only out of the boxes. Sending cards home
  -- and taking them straight back out again is a race: a bag refuses
  -- about one put in three, the refused one is still on the table when
  -- the deck is gathered, and the deal comes up short with nothing to
  -- say so. Changing the FINF setting mid-game lost a card that way
  -- every time it asked for all three.
  --
  -- Safe because a setup packs up first, so the table is bare when one
  -- of these runs; the one that runs mid-game - the Apprentice button -
  -- wants exactly this.
  --
  -- FINF WAS REMOVED FROM THE GAME 2026-12-10 and its button with it.
  -- The hazard it found is still here and still unguarded anywhere
  -- else, so the note above stays as the case that found it.
  for _, o in ipairs(getAllObjects()) do
    if isCardOf(o.getName(), one)
        and (d == nil or o.getGUID() ~= d.getGUID()) then
      o.setLock(false)
      if d then d = gatherInto(d, o) else d = o end
    end
  end
  if not d then
    say('MISSING DECK: ' .. label)   -- a label that matches nothing, out loud
    return nil
  end
  -- A DECK TTS BUILDS FOR YOU HAS NO NAME. Gathering one out of loose
  -- cards makes exactly that, and then nothing can put it away:
  -- homeBox reads '' , finds no bag for it and putHome achieves
  -- nothing however many times it tries. Increase 3 puts all three
  -- FINF cards into the Assignment deck, which consumes the FINF deck
  -- object itself, so the next setting had to build one - and the
  -- remainder sat in the staging band at dead centre of the bottom
  -- edge, face down and wearing the Assignment back.
  --
  -- AND THIS NAME IS REFUSED WHENEVER IT MATTERS MOST, which is worth
  -- knowing rather than patching here: setName does not take on a deck
  -- TTS built in THIS frame, and the deck gatherInto has just made out
  -- of loose cards is exactly that deck. Asking again a few frames later
  -- was tried on 2026-12-29 and reverted - it is not load-bearing, and
  -- a guard no test can reject is a guard nobody can trust. putHome's
  -- nameIt already waits that refusal out before it files anything, and
  -- cardLabel reads the cards rather than the container, so the two
  -- things the name was wanted for are both covered without it.
  if count(d) > 1 and d.getName() ~= label then d.setName(label) end
  d.setLock(false)
  d.setPosition(pos)
  d.setRotation(rot or FACEDOWN)
  return d
end

-- ---------------------------------------------------------- the sequencer
-- TTS spawns an object over a frame or two, so a deck taken from a box
-- cannot be dealt from in the same frame. Every setup is a list of steps
-- run a few frames apart rather than one long function.
QUEUE = {}

function step(fn) table.insert(QUEUE, fn) end

function pump()
  if #QUEUE == 0 then return end
  local fn = table.remove(QUEUE, 1)
  -- xpcall WITH A HANDLER, not pcall. Both work in TTS, but under the
  -- test harness pcall around a step that calls back into the host
  -- intermittently lost the object bindings and every step died on
  -- "attempt to index a function" - whole runs at a time. xpcall does
  -- not, and it reports the error the same way.
  local ok, err = xpcall(fn, tostring)
  if not ok then say('Setup error: ' .. tostring(err)) end
  Wait.frames(pump, 8)
end

function run() Wait.frames(pump, 3) end

-- ------------------------------------------------------------- card tools
function shuffled(t)
  local a = {}
  for i, v in ipairs(t) do a[i] = v end
  for i = #a, 2, -1 do
    local j = math.random(i)
    a[i], a[j] = a[j], a[i]
  end
  return a
end

function count(deck)
  if not deck then return 0 end
  local q = deck.getQuantity()
  if q < 0 then return 1 end          -- a single card, not a deck
  return q
end

-- "Take that many at random and return the rest to the bag" - which all
-- four setups ask for somewhere.
--
-- THIS USED TO CUT THE DECK DOWN AND HAND BACK THE DECK, and that is the
-- same stale-reference bug that put a Lab Rat behind its neighbours: cut
-- a deck to one card and the deck object is destroyed, so the reference
-- returned was dead and every setPosition and putObject on it afterwards
-- did nothing at all. It is why the FINF card sat on top of a Time Slot
-- instead of beside it, and it would have done the same to the AoS
-- Program deck at Hard, where the Routine cut is to exactly one.
--
-- So nothing hands back a cut deck any more. Take the KEEPERS out and
-- send the rest home: moveN moves them straight into the deck they are
-- joining, drawOne deals a single card to where it belongs, and cutTo
-- is only for a deck that cannot reach one card.
--
-- AND THE MOVE ITSELF CAN BE REFUSED, which is the third shape of the
-- same trap: a put is not a put until the container says so. Both
-- halves of this go through gatherInto, which retries and hands back
-- the live receiver, so dst is REASSIGNED from it rather than assumed
-- to have survived - give a single card the whole of src and the deck
-- TTS builds is a different object from the one passed in.

-- Move n random cards from src into dst, then send src home.
function moveN(src, dst, n)
  if not src then return dst end
  if n <= 0 then putHome(src); return dst end
  src.shuffle()
  -- ASKED FOR ALL OF THEM, give the deck. Taking the last card out of a
  -- deck is taking a card out of a card, because a deck of one is a
  -- card. BAT at Nobulous shuffles in all 8 Specimens, so this was one
  -- difficulty away from throwing.
  if n >= count(src) then
    if dst then dst = gatherInto(dst, src) else dst = src end
    return dst
  end
  -- A REMAINDER OF ONE IS A CARD, NOT A DECK, and the plain putHome this
  -- used to end on could not cope with it: TTS collapses a deck of one
  -- into the card inside it, so the Deck handle this is holding is
  -- destroyed and the card stays standing wherever the deck was. That is
  -- the staging band, the bottom edge of the felt.
  --
  -- IT WAS NOT FIXED HERE FOR A YEAR, deliberately, and the reason has
  -- expired. The fix considered in 2026-11-22 was to send the one surplus
  -- card home and give the KEEPERS as a deck, which also changes what the
  -- BOX ends up holding - a loose card rather than a named deck - and
  -- that duplicated a FINF card by the third setting, FINF travelling in
  -- and out of its box three times a game. FINF left the game on
  -- 2026-12-10.
  --
  -- AND THE FIX HERE IS NOT THAT ONE ANYWAY. Nothing about which cards go
  -- where changes: the same n are dealt and the same remainder goes home.
  -- What changed is that the remainder is now asked for BY GUID a few
  -- frames later, so a remainder of one is filed as the CARD it has
  -- become instead of through a handle that no longer exists. The box
  -- ends up holding exactly what TTS left to be filed, which for a
  -- remainder of one is a loose card either way - the old code simply
  -- did not file it.
  local was = cardIds(src)
  for _ = 1, n do
    local c = src.takeObject({position = OFF, smooth = false})
    if c and dst then dst = gatherInto(dst, c) end
  end
  putRestHome(was)
  return dst
end

-- Deal ONE card of a deck to a place, and send the rest home.
function drawOne(label, pos, rot)
  local d = deckOut(label, OFF)
  if not d then return nil end
  d.shuffle()
  local c = d.takeObject({position = pos, rotation = rot or FACEUP,
                          smooth = false})
  putHome(d)
  return c
end

-- Cut a deck down to n, for a deck that cannot reach one card. Anything
-- that can must use moveN or drawOne instead.
function cutTo(deck, n)
  if not deck or n < 2 then return deck end
  deck.shuffle()
  for _ = 1, count(deck) - n do
    deck.takeObject({position = OFF, smooth = false,
                     callback_function = function(o) putHome(o) end})
  end
  return deck
end

-- Pull one named card out of a deck and send it home.
-- TAKE ONE NAMED CARD TO A PLACE ON THE TABLE. dropCard below is the
-- same lookup with the card's box as the destination; this is what a
-- row that has to come out IN ORDER needs, because spread() deals off
-- the top and the order on the felt is then whatever order the deck
-- was built and shuffled into.
--
-- IT NEVER TAKES THE LAST CARD. A deck of one is destroyed by a take
-- and TTS respawns the card near where the deck stood rather than
-- where the take asked for, which is the trap startExam's comment
-- describes. Callers deal from the far end back and leave the deck
-- itself standing on the first space, holding the one card that
-- belongs there.
function takeNamed(deck, nick, pos, rot)
  if not deck then return nil end
  for _, e in ipairs(deck.getObjects()) do
    if e.nickname == nick then
      return deck.takeObject({guid = e.guid, position = pos,
                              rotation = rot or FACEUP, smooth = false})
    end
  end
  return nil
end

function dropCard(deck, nick)
  if not deck then return end
  for _, e in ipairs(deck.getObjects()) do
    if e.nickname == nick then
      deck.takeObject({guid = e.guid, position = OFF, smooth = false,
                       callback_function = function(o) putHome(o) end})
      return
    end
  end
end

-- MERGE HANDS BACK THE LIVE DECK, which is not always the one it was
-- given: a single card that receives a card is replaced by the deck
-- TTS builds out of the two, so every caller that goes on using the
-- receiver takes it from here.
--
-- NO ASSERTION CAN FAIL ON THAT TODAY and the handback is here on
-- principle. Measured over all four games at every difficulty and
-- tier, first setup and repeat, the smallest receiver any merge ever
-- gets is AoS's Limitations at 6, then BAT's Splices at 10 and NAP's
-- Assignment at 22 - never the single card that gets replaced. What
-- keeps it that way is the difficulty tables, which is not a thing
-- this function can see: AOS_MIX's smallest non-zero count is the kind
-- of number that moves, and on 2026-11-25 it moved twice in one day -
-- the pin on Specialized came off, so no count in that table is fixed.
-- check_app_sync.py now holds every rung to leaving a class of 2 or
-- more for the Program deal to start from.
function merge(a, b)
  if a and b then return gatherInto(a, b) end
  return a
end

-- Deal a whole deck face-up in a row, centred on x = 0.
--
-- THE DECK TAKES THE FIRST SLOT AND IS DEALT FROM. It used to be moved to
-- the first slot AFTERWARDS, which does not work: a deck of one card IS a
-- card in TTS, so once the second-to-last card is taken the deck object is
-- destroyed and the reference held here is stale. setPosition on it did
-- nothing and the last card stayed where the deck had been dealt - which
-- is the Lab Rat sitting behind its neighbours in the middle of the row,
-- and the half-hidden Time Slot. Positioned first, the card is already
-- where it belongs when the deck collapses around it.
-- The same, down the table instead of across it, AND IN THE DECK'S OWN
-- ORDER. Which card takeObject hands back is TTS's business, not this
-- script's: asking for three in a row and trusting the order dealt the
-- Time Slots as Morning, Evening, Afternoon - a clock that reads wrong.
-- So each card is taken BY NAME to its own slot, from the last back to
-- the second, which leaves card one in the deck at slot one.
-- THE LAST CARD IS NOT THE DECK, and this is the third shape that trap
-- has taken. Taking the second-to-last card out destroys the deck
-- object and respawns its final card, and TTS does not put that card
-- down exactly where the deck was standing: on Jon's table Morning
-- landed at x -21.72, z 5.95 instead of -19.50, 6.05, while the two
-- cards the loop placed itself were exact to the hundredth.
--
-- So the first slot is set again once the collapse has happened. By
-- POSITION rather than by name, because spread() does not know which
-- card it will be left holding - the prefix is the only handle, and it
-- matches both the card ('Time Slot 1') and the deck it came from
-- ('Time Slots') for the case where no collapse happened at all.
--
-- AND BY GUID WHERE THE CALLER KNOWS IT, which column, lineUp and the
-- Element Mats all do: they deal from the far end back precisely so that
-- card ONE is the one left standing. Position is a weak handle and the
-- 6.0 window is why: a deck deckOut had to BUILD out of loose cards
-- cannot take a transform in the frame it was built in - the same refusal
-- putHome waits out before it can name one - so on the second setup of a
-- session the deck never reaches the slot at all, it collapses at OFF,
-- and the search finds nothing within 6.0 of a slot the deck never
-- visited. The card then sits in the staging band and nothing says so.
-- The GUID does not care where anything is.
function snapFirst(label, x, z, rot, gid)
  Wait.frames(function()
    local best, bd = (gid and getObjectFromGUID(gid)) or nil, 6.0
    for _, o in ipairs(best and {} or getAllObjects()) do
      local n = o.getName() or ''
      if n ~= '' and string.sub(n, 1, #label) == label then
        local p = o.getPosition()
        local d = math.abs(p.x - x) + math.abs(p.z - z)
        if d < bd then best, bd = o, d end
      end
    end
    if best then
      best.setPosition({x, 1.6, z})
      best.setRotation(rot or FACEUP)
    end
  end, 4)
end

function column(deck, n, x, z0, rot, gap)
  if not deck then return end
  gap = gap or (CARD_W + 0.6)
  local label = cardLabel(deck)
  local keep = cardGuid(deck, label .. ' 1')
  deck.setPosition({x, 3, z0})
  deck.setRotation(rot or FACEUP)
  for i = n, 2, -1 do
    local want = label .. ' ' .. i
    for _, e in ipairs(deck.getObjects()) do
      if e.nickname == want then
        deck.takeObject({guid = e.guid,
                         position = {x, 3, z0 - (i - 1) * gap},
                         rotation = rot or FACEUP, smooth = false})
        break
      end
    end
  end
  snapFirst(label, x, z0, rot, keep)
end

-- THE SAME DEAL TURNED SIDEWAYS, for a row of characters rather than
-- a column of them. BAT's four Lab Rats are the only caller: "Place
-- all four Rats in a row - every Rat is in play at once."
function lineUp(deck, n, x0, z, rot, gap)
  if not deck then return end
  gap = gap or (CARD_L + 0.6)
  local label = cardLabel(deck)
  local keep = cardGuid(deck, label .. ' 1')
  deck.setPosition({x0, 3, z})
  deck.setRotation(rot or FACEUP)
  for i = n, 2, -1 do
    local want = label .. ' ' .. i
    for _, e in ipairs(deck.getObjects()) do
      if e.nickname == want then
        deck.takeObject({guid = e.guid,
                         position = {x0 + (i - 1) * gap, 3, z},
                         rotation = rot or FACEUP, smooth = false})
        break
      end
    end
  end
  snapFirst(label, x0, z, rot, keep)
end

function spread(deck, n, z, rot, gap)
  if not deck then return end
  gap = gap or (CARD_W + 0.6)
  local x0 = -((n - 1) * gap) / 2
  deck.setPosition({x0, 3, z})
  deck.setRotation(rot or FACEUP)
  -- WHICH CARD IS LEFT IS TTS'S BUSINESS HERE, unlike column and lineUp:
  -- this deals off the TOP rather than by name, so there is no guid to
  -- hold on to and the position search is the only handle there is.
  for i = 1, n - 1 do
    deck.takeObject({position = {x0 + i * gap, 3, z}, rotation = rot or FACEUP,
                     smooth = false})
  end
  snapFirst(cardLabel(deck), x0, z, rot)
end

-- The Assignment spaces beside each Time Slot. Snap points rather than
-- printed mats: they cost nothing, they hold a card square, and they go
-- away with the game rather than sitting on the felt during BAT.
--
-- Global.setSnapPoints takes WORLD positions and replaces the lot, so
-- this builds every row at once. Wrapped, because a snap point is a
-- convenience and must never be the reason a setup fails.
local function snapAt(pts, x, z)
  table.insert(pts, {position = {x, 1.0, z},
                     rotation = {0, 0, 0}, rotation_snap = false})
end

-- EVERY SPACE BAT DRAWS, in table order. The overlay is painted from
-- this list, so a box on the felt and a space in the script cannot
-- disagree: there is one of them.
--
-- THE LAB RATS ARE NOT HERE. Jon asked for no outline under a Rat -
-- the card fills its space - but they still get snap points below,
-- because a space you can drop onto is a different thing from a line
-- you can see.
--
-- THE TWO PILES ARE, though a pile is a stack you can already see, and
-- that is not a decoration: shuffleSplices() and shuffleGrafts() GATHER
-- BY POSITION at Wake-Up, because nothing holds a handle to a pile a
-- player has been dropping cards onto all phase. A pile with no box is
-- a pile that ends up an inch left of where the gather looks.
--
-- READ IT AS THREE COLUMNS OF THE TABLE: the Prototyrant's half, the
-- middle the lab turns over, and the old Tyrant's half, each listed
-- top to bottom.
function batBoxes()
  local out = {}
  local function box(x, z)
    table.insert(out, {x = x, z = z, hw = BAT_BOX_HW, hd = BAT_BOX_HD})
  end
  -- TWO CARDS WIDE, AND IT SAYS SO. `two` is what makes batSnaps put a
  -- snap point under each of the cards a reveal space holds instead of
  -- one in the middle, where two cards cannot both go.
  local function wide(x, z)
    table.insert(out, {x = x, z = z, hw = BAT_SHOW_HW, hd = BAT_BOX_HD,
                       two = true})
  end
  local function tray(x)
    table.insert(out, {x = x, z = batTrayZ(),
                       hw = BAT_TRAY_HW, hd = BAT_TRAY_HD})
  end
  -- LEFT, the Prototyrant: its own pile, what that pile reveals, the
  -- shared battle pool, and the grafts an attack destroyed.
  box(batGraftDeckX(), batRowZ(BAT_DECK_ROW))
  wide(batGraftShowX(), batRowZ(BAT_DECK_ROW))
  tray(-BAT_TRAY_X)
  box(batGraftDeckX(), batRowZ(BAT_TRASH_ROW))
  -- THE MIDDLE: the lab's clock along the top, the battle's own cards
  -- and the banished dice below it, and what a tier deals at the foot.
  box(batRightX(BAT_EXP_UP), batRowZ(1))
  box(batRightX(BAT_EXP_DISCARD), batRowZ(1))
  box(batRightX(BAT_ATTACK_DECK), batRowZ(2))
  box(batRightX(BAT_ATTACK_UP), batRowZ(2))
  box(batRightX(BAT_PROTOCOL), batRowZ(3))
  box(batRightX(BAT_NOTES), batRowZ(3))
  -- RIGHT, the old Tyrant: the two Splices its carcass reveals - and
  -- in the battle the one facing you - its own six dice, and the
  -- Splices it has retained, waiting to be shuffled back in.
  wide(batTyrantShowX(), batRowZ(BAT_DECK_ROW))
  box(batTyrantDeckX(), batRowZ(BAT_DECK_ROW))
  box(batSpliceTrashX(), batRowZ(BAT_TRASH_ROW))
  tray(BAT_TRAY_X)
  box(batTyrantDeckX(), batRowZ(BAT_TRASH_ROW))
  return out
end

-- Every space BAT wants. Boxes first, then the places with no box: the
-- four Rats, the two piles, each Rat's four dice and its two corners.
function batSnaps()
  local pts = {}
  local function at(x, z)
    table.insert(pts, {position = {x, 1.0, z},
                       rotation = {0, 0, 0}, rotation_snap = false})
  end
  -- EVERY DRAWN SPACE GETS ONE, and a reveal space gets two: "Reveal
  -- two grafts from the Prototyrant's pile" and "Reveal 2 Splices from
  -- the old Tyrant's deck" both put two cards in one box, and a single
  -- snap in the middle of it is a snap they would have to share.
  for _, b in ipairs(batBoxes()) do
    if b.two then
      at(b.x - BAT_COL / 2, b.z)
      at(b.x + BAT_COL / 2, b.z)
    else
      at(b.x, b.z)
    end
  end
  for r = 1, BAT_ROWS do
    at(batRatX(r), batRatZ(r))
    at(batMarkX(r), batMarkZ())
    -- AND THE OPPOSITE CORNER, which is the Red die's. The active-Rat
    -- mark has had a snap point since the mark existed and this one
    -- had none, so the one die that moves between Rats every turn -
    -- Red is passed to a non-active Rat at the start of the next one -
    -- was the only marking with nowhere to land square.
    at(batRedX(r), batRedZ())
    -- A PLACE TO PUT A DIE BACK. The active-Rat mark has had one all
    -- along; a block of four spent dice beside the card is the same
    -- kind of place, and without snap points the block drifts apart
    -- over a game until it is a heap again.
    for i = 1, #BAT_RAT_DICE do at(batDieX(r, i), batDieZ(r, i)) end
  end
  -- AND THE EXPERIMENT DECK, which is the one card space with no box:
  -- it is a deck you can see and nothing gathers it by position.
  at(batRightX(BAT_EXPERIMENTS), batRowZ(1))
  local ok = pcall(function() Global.setSnapPoints(pts) end)
  if not ok then say('Snap points are not available in this build.') end
  return pts
end

-- EVERY SPACE AoS DRAWS. Like BAT's, the overlay is painted from this
-- list and the snap points are made from it, so a box on the felt and
-- a space you can drop onto cannot disagree.
--
-- The Technician's space is here but drawn turned, because the card
-- is; everything else on this table is portrait.
function aosBoxes()
  local out = {}
  local function box(x, z, hw, hd)
    table.insert(out, {x = x, z = z, hw = hw or AOS_BOX_HW,
                       hd = hd or AOS_BOX_HD})
  end
  box(AOS_TECH_X, AOS_ROW1 + AOS_WIDE_LIFT, AOS_WIDE_HW, AOS_WIDE_HD)
  for k = 1, 4 do box(aosCol(k), AOS_ROW1) end
  box(AOS_DISCARD_X, AOS_DISCARD_Z)      -- above the banished dice
  box(AOS_BACKDOOR_X, AOS_ROW1)          -- the Backdoor Routine stack
  box(AOS_RIGHT, AOS_ROW1)               -- what a tier deals face-up
  for k = 1, AOS_OFFER do box(aosMid(k, AOS_OFFER), AOS_ROW2) end
  -- THE PAYLOAD STACK, left of the offer row and turned on its side. It
  -- belongs to the attrition finale alone and construction leaves it
  -- empty, which is the one thing this table has said no to before - a
  -- painted box nothing can land in. It is painted anyway because EVERY
  -- AoS game now ends in that finale, so the space is always reached;
  -- what an empty one does in the meantime is tell a player the ending
  -- is coming. The reverse - the cards arriving on unpainted felt - is
  -- what Jon reported.
  box(AOSF_PAYLOAD_X, AOSF_PAYLOAD_Z, AOS_WIDE_HW, AOS_WIDE_HD)
  box(AOS_TECH_X, AOS_ROW3)              -- Programs finished with
  -- ROW3 IS ONE ROW OF FIVE, SERVING TWO PHASES: the four element mats
  -- during construction, the five threats in the finale. They share the
  -- mats' pitch for that reason - see the paragraph above AOSF_PAYLOAD_X
  -- for why a centred five cannot - so the fifth space is simply the row
  -- one longer, and it is the only one of the five that construction
  -- never fills.
  for k = 1, AOSF_THREATS do box(aosThreatX(k), AOS_ROW3) end
  box(AOS_RIGHT, AOS_ROW3)               -- banished dice
  return out
end

function aosSnaps()
  local pts = {}
  for _, b in ipairs(aosBoxes()) do
    table.insert(pts, {position = {b.x, 1.0, b.z},
                       rotation = {0, 0, 0}, rotation_snap = false})
  end
  local ok = pcall(function() Global.setSnapPoints(pts) end)
  if not ok then say('Snap points are not available in this build.') end
  return pts
end

-- Every space NAP wants, in one call: setSnapPoints REPLACES the lot.
function napSnaps(rows, z0, gap)
  local pts = {}
  -- The two cards revealed off the top of the Assignment deck, beside it.
  for k = 1, REVEAL_SLOTS do
    snapAt(pts, DECK_X + k * ASSIGN_PITCH, ROW_CHAR)
  end
  -- Four Assignment spaces beside each Time Slot.
  for r = 0, rows - 1 do
    for k = 1, ASSIGN_SLOTS do
      snapAt(pts, ASSIGN_X + k * ASSIGN_PITCH, z0 - r * gap)
    end
  end
  -- THE CHIP'S CIRCLE BESIDE EACH TIME SLOT. The dial is the one
  -- thing on this table that moves every slot, and it was the one
  -- thing with nowhere to land: the mat has painted these three
  -- circles since make_template.py learned where the Chip goes, and
  -- they had no snap under them. CHIP_X is where the setup already
  -- puts it on Day 1, so the Morning circle is the one it starts in.
  for r = 0, rows - 1 do
    snapAt(pts, CHIP_X, z0 - r * gap)
  end
  -- The Assignment you did not take, beyond the two you revealed.
  snapAt(pts, NAP_DISCARD_X, ROW_CHAR)
  -- The Apprentice in its corner. It was dealt onto bare felt - the mat
  -- draws a box for every snap point NAP makes, so no snap meant no
  -- box and nothing to line a card up against.
  --
  -- THE SPACE BESIDE MORNING HAS NO SNAP SINCE 2026-12-10. It held the
  -- FINF cards; with the card gone the snap would print a box on the
  -- mat that nothing can ever land in, which is the complaint that put
  -- the Opportunities pile in at every tier a fortnight ago.
  snapAt(pts, NAP_CHAR_X, ROW_CHAR)
  -- The discard pile for completed Assignments.
  snapAt(pts, PILE_X, z0 - gap)
  -- AND THE COMPLETED OPPORTUNITIES UNDER THAT, ALWAYS. This space
  -- was made at Tier III only, back when the mat called it Devious
  -- Opportunities and those were the only cards anyone banked - but
  -- a completed Opportunity is kept in front of you in EVERY game,
  -- the Devious six only replace the base six at Tier III, and the
  -- box is printed at every tier regardless. Three quarters of the
  -- time the table showed a space that nothing would snap to.
  snapAt(pts, PILE_X, z0 - 2 * gap)
  local ok = pcall(function() Global.setSnapPoints(pts) end)
  if not ok then say('Snap points are not available in this build.') end
  return pts
end

function clearSnaps()
  pcall(function() Global.setSnapPoints({}) end)
end

-- Which deck a game's character comes from, and how many are dealt. BAT
-- is not here: all four Lab Rats stay in play, so there is nothing to
-- choose between them.
CHAR_DECK = { NAP = 'Apprentices', AoS = 'Technicians',
              IMP = 'Imposters (A / B)' }

-- WHO IS ON EACH OF THOSE CARDS. All three decks are two-sided, so
-- three cards are six characters and five are ten; these tables are
-- generated by build_mod.py out of the generator scripts, which is
-- what stops the panel naming someone who is on the other side of a
-- different card.
CHAR_LIST = { NAP = APPRENTICE, AoS = TECHNICIAN, IMP = IMPOSTER }
-- What the button calls them, which is not the deck's name.
CHAR_WORD = { NAP = 'Apprentice', AoS = 'Technician', IMP = 'Imposter' }

function charOf(game)
  local t = CHAR_LIST[game]
  return t and t[STATE.pick[game] or 1] or nil
end

-- Keep the nth character and send the rest home. The side is still
-- yours to pick: every one of these cards is two characters, and
-- flipping it is the one part of setup a script should not do for you.
-- The chosen Apprentice, on the table, the right way up.
--
-- SIX CHARACTERS ON THREE CARDS, so a choice is a card AND a side, and
-- APPRENTICE is generated from build_nap.py's own APPS table rather
-- than copied here. Pressing the button again has to put back the one
-- that is out before it can deal another, which is why the stack comes
-- out with takeWhole: deckOut alone would find a deck of two.
function showChar(game)
  local a = charOf(game)
  local label = CHAR_DECK[game]
  if not a or not label or STATE.game ~= game then return end
  local one = CARD_NAME[label] or label
  -- AND NOT THE CARD WE ARE ABOUT TO DEAL. Six characters live on
  -- three cards, so every other press is a flip: the same card goes
  -- home and comes straight back out. Filing it was how the putHome
  -- bug above could be reached at all - a refused put leaves a retry
  -- waiting, the retry wakes up after the deal and sees that GUID out
  -- on the table, and files the card the player just asked for.
  --
  -- NOTHING IS LOST BY LEAVING IT THERE: deckOut sweeps the table for
  -- loose cards of the deck it is rebuilding and gathers this one off
  -- the felt instead of out of the bag, which is one round trip fewer.
  --
  -- BOTH HALVES OF THIS FIX ARE KEPT ON PURPOSE, and they cover for
  -- each other in the harness - see char_bag_assertions. putHome no
  -- longer waits on a put the bag took, which needs the bag to answer
  -- getObjects truthfully in the frame of the put; this line needs
  -- nothing of the sort, because no retry is ever started for the card
  -- in question. They fail under different assumptions, so the one
  -- that is cheap stays even though the test cannot tell them apart.
  local keep = one .. ' ' .. a.card
  for _, o in ipairs(getAllObjects()) do
    local n = o.getName() or ''
    if (n == label or isCardOf(n, one)) and n ~= keep then putHome(o) end
  end
  Wait.frames(function()
    local d = deckOut(label, OFF, FACEUP)
    if not d then say('No ' .. label .. ' to deal.') return end
    local home = CHAR_HOME[game]
    local rot = a.back and FACEDOWN or FACEUP
    if count(d) <= 1 then
      d.setPosition({home[1], 3, home[2]})
      d.setRotation(rot)
      altFaceLater(d)
      return
    end
    local want = one .. ' ' .. a.card
    for _, e in ipairs(d.getObjects()) do
      if e.nickname == want then
        altFaceLater(d.takeObject({
          guid = e.guid, position = {home[1], 3, home[2]},
          rotation = rot, smooth = false}))
        putHome(d)
        return
      end
    end
    say('There is no ' .. want .. ' in that stack.')
  end, 6)
end

-- --------------------------------------------------------------- counters
function bump(key, delta, label)
  STATE[key] = math.max(0, (STATE[key] or 0) + delta)
  refreshPanel()
  if label then say(label .. ': ' .. STATE[key]) end
end

function resetCounters()
  STATE.splices, STATE.credits = 0, 0
  STATE.session, STATE.backdoors = 0, 0
  refreshPanel()
end

-- Everything that belongs to a box goes back into it, including single
-- cards dealt out of a deck. Anything else on the table - the dice, the
-- panel - has no home and is left alone.
--
-- ONE PASS IS NOT ENOUGH. TTS drops objects fed to a bag faster than it
-- can animate them, and a single pass over twenty of them left exactly
-- one card on the table after every setup: the Opportunist after NAP, the
-- Technician and an element mat after AoS, an Imposter after the finale.
-- Nothing in the arithmetic was wrong - the putObject simply did not take.
-- So sweep repeatedly, a few frames apart, and if anything is STILL out
-- after the last pass, name it rather than leaving it lying there.
function packUp(quiet)
  QUEUE = {}
  clearSnaps()
  local function loose()
    local t = {}
    for _, o in ipairs(getAllObjects()) do
      -- A MARKER IS SENT HOME, NOT BAGGED. The Chip and the Dial have
      -- a box each - that is how a setup stows the face its game does
      -- not read - but Pack up's job is to put them back in the row
      -- at the bottom of the table, which markersHome has already
      -- done by the time these passes run.
      local b = packable(o)
      if b and o ~= b then table.insert(t, o) end
    end
    return t
  end
  -- A FEW AT A TIME, AND LOOK AGAIN. Four passes that each handed the bag
  -- everything still out was not enough: TTS keeps only some of what it
  -- is given in a frame, and twenty at once still lost one. Each step now
  -- takes a fresh look and posts at most four, so whatever did not take
  -- is simply picked up by the next step rather than being left.
  local function post()
    local t = loose()
    -- EIGHT AT A TIME, not four. Each pass looks again, so a refused
    -- put is simply retried by the next one; the only thing a small
    -- batch bought was more passes to get through the same cards.
    for i = 1, math.min(8, #t) do
      local o = t[i]
      o.setLock(false)
      nameIt(o)
      -- AND NOT INTO A BOX UNTIL THE NAME HAS TAKEN.
      --
      -- nameIt can be refused the same way a put can: a deck TTS built
      -- this frame - two cards unmix dropped at OFF landing on each
      -- other - does not accept setName yet. A NAMELESS DECK IN A BOX
      -- IS CARDS NOBODY CAN GET BACK: findDeck matches a nickname and
      -- the gather loop reads the box's top level, so the next setup
      -- deals without them and says nothing at all.
      --
      -- There are twenty of these passes and each takes a fresh look,
      -- so skipping it here costs a few frames and the next pass finds
      -- a deck a frame older. One that is never nameable is left on
      -- the table, where the pack-up reports it - out and visible
      -- beats buried and silent.
      if count(o) <= 1 or (o.getName() or '') ~= '' then
        local b = boxFor(o)
        if b then b.putObject(o) end
      end
    end
  end
  -- TWENTY PASSES, NOT TEN. With the bag refusing roughly one put in
  -- three - which is what TTS does under load - ten passes still left a
  -- card out often enough for the harness to notice. A pass that finds
  -- nothing costs a few frames and nothing else.
  step(markersHome)
  step(unmix)
  for _ = 1, 20 do step(post) end
  step(function()
    local left = {}
    for _, o in ipairs(getAllObjects()) do
      if packable(o) then
        -- A pile has no name of its own; say what is in it rather
        -- than printing an empty string.
        local n = o.getName()
        if n == nil or n == '' then
          n = 'a pile of ' .. (firstCard(o) or 'cards')
        end
        table.insert(left, n)
      end
    end
    -- Only a real Pack up clears the game: a setup calls this first and
    -- has already said which game it is dealing.
    if not quiet then
      STATE.game = nil
      STATE.finale = false
      resetCounters()
      refreshPanel()
    end
    if #left > 0 then
      say('Still on the table: ' .. table.concat(left, ', ') ..
          ' - press Pack up again.')
    elseif not quiet then
      say('Everything back in its bag.')
    end
  end)
end

-- ----------------------------------------------------------------- setups
function setupBAT()
  packUp(true)
  STATE.game = 'BAT'
  STATE.finale = false
  local spec, rounds = BAT_DIFF[STATE.difficulty][1],
                       BAT_DIFF[STATE.difficulty][2]
  local PROTO_HP = BAT_PROTO_HP
  local upg

  -- THE OVERLAY FIRST, so everything else lands on top of it.
  step(function() tableOut(BAT_TABLE) stowFaces('BAT') end)
  step(function()
    -- A ROW, NOT A COLUMN. "Place all four Rats in a row - every Rat
    -- is in play at once", which is rules/bat.html's setup and Jon's
    -- table of 2026-11-21. They ran DOWN the left for as long as a Rat
    -- had three Upgrade spaces of its own beside it; it has none now,
    -- so the left-hand side belongs to the Prototyrant instead and the
    -- Rats take the top edge, each with its own four dice beside it.
    lineUp(deckOut('Lab Rats (A / B)',
                   {batRatX(1), 3, batRatZ(1)}, FACEUP),
           4, batRatX(1), batRatZ(1), FACEUP, BAT_RAT_PITCH)
    batSnaps()
  end)
  step(function()
    local exp = deckOut('Experiments',
                        {batRightX(BAT_EXPERIMENTS), 3, batRowZ(1)})
    if exp then exp.shuffle() end
    -- THE TYRANT'S OWN CARDS STAY IN THE BAG. Nothing draws a Tyrant
    -- Attack until the Wake-Up card turns, and the Health is the
    -- Prototyrant's - the lab phase cannot touch Health at all -
    -- so both belong to the battle rather than to the lab, and the
    -- row they were taking up is the row the lab is played on.
    upg = deckOut('Splices',
                  {batTyrantDeckX(), 3, batRowZ(BAT_DECK_ROW)})
  end)

  -- TIER II REMOVES SIX **ORDINARY** UPGRADES, and says so by NAME.
  -- Taking six off the top removes ordinary cards only while the
  -- Specimens happen to be elsewhere in the deck, which is an assumption
  -- about deck order that nothing here enforces - and the claim that this
  -- step must precede the Specimen mix rested on it. Named, it cannot eat
  -- a Specimen whatever order the steps run in.
  if STATE.tier >= 2 then
    step(function()
      -- BY THE CARD'S OWN NAME, which is not the deck's: one of
      -- Splices is a Splice. Matching 'Splices ' removed nothing
      -- at all, and Tier II quietly added six Modifications to a full
      -- deck instead of swapping them in.
      local pre = (CARD_NAME['Splices'] or 'Splice') .. ' '
      local n = 0
      for _, e in ipairs(upg and upg.getObjects() or {}) do
        if n < 6 and string.sub(e.nickname, 1, #pre) == pre then
          dropCard(upg, e.nickname)
          n = n + 1
        end
      end
    end)
    step(function() upg = merge(upg, deckOut('Unauthorized Modifications', pad(1))) end)
  end

  -- DEALT AND MERGED IN THE SAME STEP, the way the Modifications
  -- above are and AoS's Programs are.
  --
  -- The Specimens used to be dealt three steps earlier and left on a
  -- pad, which is the staging band at y 14 - and a deck waiting there
  -- is a deck FALLING. TTS does not reliably take a put of, or into,
  -- an object twelve units up and dropping, and the script goes on as
  -- though it had: at Jon's table the Imposter's candidate families
  -- made the same journey and two of them were still lying in the
  -- band with the corner empty. Dealt here, the deck has not moved
  -- when moveN reaches for it.
  -- ASSIGNED BACK. gatherInto can hand back a DIFFERENT object than
  -- it was given, so dropping moveN's return leaves upg pointing at
  -- a handle that may no longer be the deck on the table - and the
  -- cut below then read its name as empty and left the carcass
  -- nameless, which is a deck Pack up cannot find a box for.
  -- ALL EIGHT GO IN, and the rung's surplus comes back out by name.
  --
  -- IT USED TO ASK FOR spec OF THEM, which is 5, 7, 7 or 8 - and at
  -- Standard and Hard that leaves a remainder of ONE. TTS collapses a
  -- deck of one into the card inside it, so the handle moveN sent home
  -- was destroyed in the same frame and the eighth Specimen stood in
  -- the staging band, at the bottom edge of the felt, for the whole
  -- game. Jon saw it there on 2026-11-21 and again on 2026-11-22.
  --
  -- ASKED FOR ALL OF THEM, moveN gives the DECK and never takes a card
  -- out of it, so there is no remainder to strand. The deal and the
  -- merge stay in ONE step for the reason below: a pad is the staging
  -- band at y 14, and a deck still waiting there is a deck FALLING.
  step(function()
    upg = moveN(deckOut('Specimens', pad(4)), upg, BAT_SPECIMENS)
  end)
  step(function() if upg then upg.shuffle() end end)
  -- ...AND THEN THE SURPLUS COMES BACK OUT, one card per step, which is
  -- one card per frame: several cards dropped at OFF in one frame land
  -- on each other and TTS builds a nameless deck out of them. The
  -- Splices cut below spells that out at length.
  --
  -- BY NAME, because the pool is 16 Splices and 8 Specimens and the
  -- top of it is any card at all: this counts the Specimens that are
  -- left and drops one only while there are more than the rung asks
  -- for. AFTER THE SHUFFLE, so WHICH of the eight go back to the box
  -- is random - taking the first that matches an unshuffled pool is
  -- taking the same two Specimens out of every Standard game.
  for _ = 1, BAT_SPECIMENS do
    step(function()
      if not upg then return end
      local one = CARD_NAME['Specimens'] or 'Specimen'
      local held, pick = 0, nil
      for _, e in ipairs(upg.getObjects()) do
        if isCardOf(e.nickname, one) then
          held = held + 1
          pick = pick or e.nickname
        end
      end
      if held > spec and pick then dropCard(upg, pick) end
    end)
  end
  -- AND THEN IT IS CUT TO THIRTEEN. The old Tyrant's carcass is 13
  -- Splices on every rung - rules/bat.html's setup - so the surplus
  -- comes off a shuffled pool and goes back to the box, which makes
  -- WHICH Splices are in the game random rather than a function of
  -- deck order.
  --
  -- ONE CARD PER STEP, which is one card per eight frames. Four earlier
  -- versions each broke in their own way and each is worth the line,
  -- because they are all the same mistake in different clothes - moving
  -- several cards through one frame:
  --
  --   a loop of dropCard put ten cards at OFF in one frame. putHome's
  --   own comment says what happens next: they land on each other, TTS
  --   builds a deck that frame, setName is refused on it, and a nameless
  --   deck cannot go in a box. The ten sat at the bottom of the table.
  --
  --   building the CARCASS from a seed card left IT nameless, for the
  --   same reason, and Pack up reads the name to find a box.
  --
  --   gathering the surplus into a pile lost a card whenever the bag
  --   refused a put, because the carcass count then depended on how many
  --   gathers took rather than on how many cards left.
  --
  --   and building that pile on a pad merged into a FALLING deck: a pad
  --   is the staging band at y 14, and a deck waiting there is a deck
  --   still coming down.
  --
  -- A step is a frame of its own, so the card is gone before the next
  -- take, nothing is ever built, and the count is fixed by the guard.
  -- The surplus is at most eleven: 16 ordinary Splices and 8 Specimens
  -- less the thirteen kept.
  for _ = 1, 12 do
    step(function()
      if not upg or count(upg) <= BAT_CARCASS then return end
      local c = upg.takeObject({position = OFF, smooth = false})
      if c then putHome(c) end
    end)
  end
  if STATE.tier >= 1 then
    step(function()
      drawOne('Experimental Protocols',
              {batRightX(BAT_PROTOCOL), 3, batRowZ(3)}, FACEUP)
    end)
  end
  if STATE.tier >= 3 then
    step(function()
      deckOut('Research Notes', {batRightX(BAT_NOTES), 3, batRowZ(3)}, FACEUP)
    end)
  end

  step(function()
    -- THE DIAL IS THE PROTOTYRANT'S HEALTH, and the plate beside it is
    -- the same number's readable face. Jon's placing, 2026-11-21, and
    -- it retires the Health track card from the felt; the plate joined
    -- it on 2026-11-22.
    --
    -- IT IS NOT LIVE IN THE LAB. "Start the Prototyrant's Health at
    -- 12" is a Wake-Up step, so this is set here to what the
    -- battle will want and not read until then. Set rather than left
    -- at 0, because a dial reading 0 through a whole lab phase reads
    -- as a dead machine.
    --
    -- AN OBJECT OF ITS OWN, in the BAT bag. It was the Chip's other
    -- face for a while; two objects cost one more thing to pack away
    -- and save everything else, because no game reads both.
    -- MOVED, NOT DEALT. The Dial lies on the table beside the Chip
    -- the whole time, so a setup turns it and slides it into place;
    -- Pack up slides it back.
    --
    -- BY VALUE, NOT BY ANGLE, AND THAT IS THE WHOLE BUG OF
    -- 2026-12-07. This passed CHIP_DIAL[12] as a FACE, which is a
    -- raw setRotation: the disc ends up pointing at 12 and TTS has
    -- no rotation VALUE for it, because nothing asked it to turn.
    -- startBattle then read the disc back, got 0, and opened the
    -- battle with a dead Prototyrant. Handing moveMarker the number
    -- as `value` makes TTS do the turning off the disc's own 21
    -- RotationValues - which is what onObjectNumberTyped has always
    -- said the dial does - so the angle and the value cannot part.
    setMarker('Dial', BAT_CHIP_X, BAT_CHIP_Z, PROTO_HP)
    STATE.dial = PROTO_HP
    readoutOut()
  end)

  step(function()
    -- THE RECOVERY DIE MARKS THE ACTIVE RAT, and the first Rat is
    -- the one that starts. No value is set: it is a marker here, not
    -- a number, and a die turned to a face would read as one.
    -- ONTO THE CARD, not to the height of bare felt. Both of these
    -- stand on a Lab Rat; see dropOnto.
    setMarker('Recovery', batMarkX(1), batMarkZ(), nil, nil, ONTO)
    -- "Place the Red die on a randomly selected Lab Rat" -
    -- rules/bat.html's setup, re-quoted 2026-12-04,
    -- which until now the script only said in words.
    setMarker('Red', batRedX(math.random(BAT_ROWS)), batRedZ(), nil, nil,
              ONTO)
    -- AND THE TWO DICE WITH NO JOB IN THEIR OWN ROW, beside the
    -- exhausted corner: Health and Strategy, now that Recovery is the
    -- active-Rat mark. No value is set on either, because a Rat's
    -- Health and STR are printed on its own card and the PROTOTYRANT's
    -- Health is on the dial - a die turned to a number here would be
    -- claiming to track something. The Health die stood on a track
    -- card in the battle until 2026-11-21; the dial does that now, so
    -- it stays in this row all game.
    --
    -- THE THIRD SEAT IS EMPTY UNTIL THE BATTLE, which is where the
    -- Recovery die stops being the active-Rat mark and comes down to
    -- it; see startBattle.
    setMarker('Health', batStatX(1), BAT_STAT_Z)
    setMarker('Strategy', batStatX(2), BAT_STAT_Z)
    batRatDice()
  end)

  step(function()
    STATE.splices = 0
    refreshPanel()
    say('BAT ready -- ' .. STATE.difficulty .. '. The old Tyrant\'s' ..
        ' carcass is 13 Splices, with ' .. spec .. ' Specimens mixed in,' ..
        ' on its own pile at the RIGHT, and it reveals two at a time' ..
        ' into the wide space beside it. Your Prototyrant is the LEFT' ..
        ' half of the table: its grafts pile, the space it reveals' ..
        ' into, and its discard underneath. Four Lab Rats are in a row' ..
        ' across the top with a Purple, Blue, Green and Yellow die' ..
        ' beside each and the Red die on a random one -- pick a side' ..
        ' for each Rat. The dial is the PROTOTYRANT\'s Health, set to ' ..
        PROTO_HP .. ' ready for the battle, and the plate beside it is' ..
        ' the same number with a button each side -- click those' ..
        ' rather than turning the disc. ' .. STATE.difficulty ..
        ' gives you ' .. rounds .. ' ROUNDS once the old thing wakes.' ..
        ' Nothing on the table counts them, so keep the count yourselves.' ..
        (STATE.tier >= 1 and ' TIER I: your Experimental Protocol is face-up.' or '') ..
        (STATE.tier >= 2 and ' TIER II: 6 ordinary Splices out, the 6 Modifications in.' or '') ..
        (STATE.tier >= 3 and (' TIER III: the 6 Research Notes are a face-up' ..
         ' stack on their space -- spread it to read them.') or '') ..
        ' BUILD THE CLOCK BEFORE YOU START: take 8 Experiments off the' ..
        ' deck, take the Wake-Up card out of the BAT bag, shuffle it' ..
        ' with the last TWO of those eight, and put that packet of' ..
        ' three underneath the first six. Six, seven or eight' ..
        ' Experiments will resolve and you will not know which. Every' ..
        ' Experiment grafts one revealed Splice onto your Prototyrant' ..
        ' and lets the old Tyrant retain the other -- winning decides' ..
        ' WHICH, not how many. The graft goes on the left pile' ..
        ' face-up; the retained Splice goes to the old Tyrant\'s' ..
        ' discard at the bottom right, where it waits to be shuffled' ..
        ' back in. The' ..
        ' Tyrant Attacks stay in the bag until Wake-Up.')
  end)
  run()
end

function setupNAP()
  packUp(true)
  STATE.game = 'NAP'
  STATE.finale = false
  local goal, sb = NAP_DIFF[STATE.difficulty][1], NAP_DIFF[STATE.difficulty][2]
  -- TIER I IS ONE FOR ONE: three Following Setbacks in, three base ones
  -- out, so the deck still holds the number the difficulty asks for. The
  -- 4-for-3 swap it used to do HANDED a Setback back at Hard and Nobulous,
  -- which made the tier easier than no module at all (fixed 2026-11-07).
  -- FLOORED AT NONE, which started mattering on 2026-11-12 when Standard
  -- went to 2 Setbacks: sb - 3 is -1 there, and this line had no floor. The
  -- deck came out right because moveN(-1) moves nothing, so the only thing
  -- that showed was the setup message in chat announcing "-1 base". The
  -- model (max(0, ...)) and the lab (slice(3) on a list of 2) have always
  -- floored it. The floor only bites at EASY as of 2026-11-25, where the
  -- count is 2; Standard now asks for exactly the 3 that leave.
  local base = (STATE.tier >= 1) and math.max(0, sb - 3) or sb
  -- AND THE DECK CAN HOLD MORE SETBACKS THAN THE DIFFICULTY ASKS FOR. Three
  -- Following cards arrive and only `sb` base ones can leave, so at sb < 3
  -- Tier I ADDS one. Report what is in the deck, not what was asked for.
  local held = (STATE.tier >= 1) and (base + 3) or sb
  local asg

  -- The table overlay first, so everything else lands on top of it.
  step(function() tableOut(NAP_TABLE) stowFaces('NAP') end)
  step(function()
    -- ONE STACK. Keep 1 / 2 / 3 takes the one you want out of it and
    -- sends the rest back, so there is no reason to spread three cards
    -- across the table first.
    deckOut('Apprentices', {NAP_CHAR_X, 3, ROW_CHAR}, FACEUP)
    asg = deckOut('Assignment', {DECK_X, 3, ROW_CHAR})
  end)

  if STATE.tier >= 2 then
    -- Each Imposter Task REPLACES a Credit Task of the same subject.
    -- NAP_CREDIT is generated from build_nap.py: the 20 Tasks that carry a
    -- subject are the Credit Tasks, five per subject, and the other six
    -- carry none.
    step(function()
      for _, idx in pairs(NAP_CREDIT) do
        local pick = shuffled(idx)[1]
        dropCard(asg, (CARD_NAME['Assignment'] or 'Assignment') .. ' ' .. pick)
      end
    end)
    step(function() asg = merge(asg, deckOut('Imposter Tasks', pad(2))) end)
  end

  step(function()
    -- TIER III replaces the base Opportunities outright.
    local opps = (STATE.tier >= 3) and 'Devious Opportunities' or 'Opportunities'
    asg = merge(asg, deckOut(opps, pad(1)))
  end)
  step(function() moveN(deckOut('Setbacks', pad(3)), asg, base) end)
  if STATE.tier >= 1 then
    step(function() moveN(deckOut('Following Setbacks', pad(4)), asg, 3) end)
  end
  step(function() if asg then asg.shuffle() end end)

  step(function()
    -- Morning is the active Time Slot for Day 1; the other two sit beside
    -- it. One row, one landscape card plus a margin apart - these used to
    -- be dealt 7 apart, which is less than a card now, so they overlapped.
    -- The Time Slots are a column UNDER THE ASSIGNMENT DECK, in their
    -- own order, because they are a clock and not a hand: Morning at
    -- the top.
    column(deckOut('Time Slots', {ASSIGN_X, 3, NAP_ROW_Z}, FACEUP),
           3, ASSIGN_X, NAP_ROW_Z, FACEUP, NAP_GAP)
    napSnaps(3, NAP_ROW_Z, NAP_GAP)
    -- LOCKED ONCE THEY HAVE LANDED. The clock is the one thing on this
    -- table that never moves, and three cards that cannot be nudged
    -- are three cards an Assignment cannot be dropped on top of by
    -- accident. snapFirst still re-places the first of them four
    -- frames from now, so the lock waits for that.
    Wait.time(function()
      for _, o in ipairs(getAllObjects()) do
        local n = o.getName() or ''
        if n:sub(1, 9) == 'Time Slot' then o.setLock(true) end
      end
    end, 0.9)
    -- A readout over each pile, in the gap above it.
    counterOut(CREDIT_PILE, ROW_CHAR - 2 * NAP_GAP + COUNTER_LIFT)
    counterOut(BANK_PILE, ROW_CHAR - 3 * NAP_GAP + COUNTER_LIFT)
  end)

  step(function()
    -- The Chip to the circle beside Morning, reading 1; the three
    -- dice in a row centred under the Apprentice, at the 2s its own
    -- card prints.
    -- TURNED TO 1 THE WAY TYPING 1 TURNS IT, colour side up, through
    -- the CHIP_FACE table that was calibrated at the table. It used to
    -- use CHIP_NUM - the number side - which is a different face and a
    -- different set of angles, so the dial the setup laid down and the
    -- dial you typed over did not agree.
    setMarker('Chip', CHIP_X, ROW_CHAR - NAP_GAP, nil,
              {CHIP_FACE[ATTENTION[1]], CHIP_FACE_Z})
    STATE.chip = 1
    local sx = statRow(NAP_CHAR_X)
    setMarker('Health', sx[1], STAT_Z, NAP_START)
    setMarker('Strategy', sx[2], STAT_Z, NAP_START)
    setMarker('Recovery', sx[3], STAT_Z, NAP_REC_START)
  end)
  -- THE PANEL'S CHOICE, DEALT. The stack came out a step ago; this
  -- leaves the one the Apprentice button is showing on the table and
  -- sends the other two back, so the panel and the felt agree.
  step(function() showChar('NAP') end)
  step(function()
    STATE.credits = 0
    refreshCounts()
    refreshPanel()
    say('NAP ready -- ' .. STATE.difficulty .. '. ' .. goal ..
        ' Credits reaches the Final Exam. The Assignment deck is built and' ..
        ' shuffled: 26 Tasks + 6 Opportunities + ' .. held .. ' Setbacks' ..
        (STATE.tier >= 1 and (' (3 Following and ' .. base .. ' base)') or '') ..
        '. ' .. charOf('NAP').name ..
        ' is out at 2 HP / 2 STR / 3 REC -- press Apprentice for another.' ..
        ' Take all 17 dice and work the Morning Time Slot first.' ..
        ' The Final Exams stay in the bag until you reach them.' ..
        (STATE.tier >= 2 and ' TIER II: the 4 Imposter Tasks are in, and one Credit Task of each subject came out.' or '') ..
        ' Completed Assignments pile down the right at End of Day.' ..
        (STATE.tier >= 3 and (' TIER III: the Devious Opportunities replaced the base' ..
         ' six, and four of them BANK - keep the card and spend it at the' ..
         ' Final Exam. The pile under the discard is for those.') or ''))
  end)
  run()
end

function setupAoS()
  packUp(true)
  STATE.game = 'AoS'
  STATE.finale = false
  local mix = AOS_MIX[STATE.difficulty]
  local prog, lim

  -- The table overlay first, so everything else lands on
  -- top of it.
  step(function() tableOut(AOS_TABLE) stowFaces('AoS') end)

  step(function()
    -- ONE STACK ON THE TECHNICIAN'S SPACE, not three cards across the
    -- table: the layout has one space for the character and Keep 1/2/3
    -- takes the one you want out of the stack, the way NAP's
    -- Apprentices work.
    deckOut('Technicians', {AOS_TECH_X, 3, AOS_ROW1 + AOS_WIDE_LIFT}, FACEUP)
    aosSnaps()
    -- 2 HP / 2 STR / 3 REC, printed on every Technician card
    -- (generator/build_aos.py), in a row under it the way NAP's are.
    local sx = statRow(AOS_TECH_X)
    local sz = statZ(AOS_ROW1 + AOS_WIDE_LIFT)
    setMarker('Health', sx[1], sz, 2)
    setMarker('Strategy', sx[2], sz, 2)
    setMarker('Recovery', sx[3], sz, 3)
  end)
  -- The Program deck is the difficulty: a MIX of all four decks, not a
  -- choice between them. Routine can be 0, which is why the deck the
  -- others are merged into is whichever one the rung deals most of.
  step(function()
    -- SPECIALIZED IS NO LONGER 3 AT EVERY RUNG, 2026-11-25, so this can
    -- no longer name the deck it cuts. It used to, and the comment here
    -- said Specialized was "the only one of the three that can be cut
    -- without any risk of reaching a single card and going stale" - which
    -- stopped being true the moment the pin came off. The failure would
    -- have been SILENT: cutTo() returns the deck untouched when asked for
    -- fewer than 2, so a rung dealing 1 of a class shuffles in all 8 of
    -- it and nothing says so.
    --
    -- VOLATILE IS NEVER THE BASE, even where the rung deals most of it -
    -- Nobulous deals 4 against 3 and 3 - because pad(2) is the one pad
    -- borrowed back by the Corrupted Limitations at Tier II, and a base
    -- deck's remainder stays out for the rest of the game. The list order
    -- is the preference on a tie, which Hard needs at 4 and 4.
    -- AND THE NAMES STAY LITERAL INSIDE THE deckOut CALLS. A first cut
    -- of this held them in a table and handed deckOut a variable, which
    -- parses fine and cost three decks their only check:
    -- check_app_sync.py scans this file for the quoted label inside
    -- each deckOut call, to prove every deck decks.py defines is
    -- actually dealt by some setup, and it reported Routine,
    -- Specialized and Unstable as "neither dealt nor declared".
    -- AGENTS.md's rule - a check a rename can satisfy is not a check -
    -- cuts both ways: so can a refactor. Nor can this comment SPELL
    -- that call out, with a placeholder in the quotes: the scanner read
    -- the placeholder as a fourth deck and failed on it.
    -- FACEUP, AND SO IS EVERY LINE BELOW THAT TURNS THIS DECK. A
    -- Program is DOUBLE SIDED - Regulated one way, Overheated the other
    -- - so its deck is built with back='unique' and its "back" is not a
    -- card back at all but the Overheated FACE. deckOut defaults to
    -- FACEDOWN, which is right for the Limitations beside it and wrong
    -- here: it does not conceal the top card, it shows the same card on
    -- the wrong side, and the whole pile reads as a stack of Programs
    -- that have already overheated. Reported from the table 2026-12-15
    -- and present since the mod was first built.
    --   THE STAGING DECKS ARE TURNED TOO, not just the deck they merge
    -- into, because moveN's takeObject names no rotation and a card
    -- taken from a face-down deck comes off face down. Turning only the
    -- final deck leaves that to how TTS resolves a flipped card inside
    -- a stack, which is not a thing to rely on when the fix is a word.
    --   A FACE-UP PILE SHOWS THE NEXT PROGRAM, and that is inherent and
    -- not a cost of this change: a physical deck of double-sided cards
    -- cannot be face down either, whichever way you stack it. A round
    -- runs EVERY Program still available - rules/aos.html - so the
    -- order leaks little. Note which way the rules ask for: setup step 6
    -- shuffles the Limitations "into a face-down deck" and step 1 says
    -- only to shuffle the Programs together.
    local function progDeck(i)
      if i == 1 then return deckOut('Routine Programs', pad(1), FACEUP) end
      if i == 2 then return deckOut('Specialized Programs', pad(3), FACEUP) end
      return deckOut('Unstable Programs', pad(4), FACEUP)
    end
    -- Specialized first, then Unstable, then Routine: the order is the
    -- preference on a tie, which Hard needs at 4 and 4.
    local ORDER = {2, 3, 1}
    local pick = ORDER[1]
    for _, i in ipairs(ORDER) do
      if mix[i] > mix[pick] then pick = i end
    end
    prog = cutTo(progDeck(pick), mix[pick])
    -- THE RETURN IS TAKEN NOW. moveN hands back the deck the cards went
    -- into and can hand back a different object than it was given, and
    -- these three calls used to throw it away - latent while no rung
    -- asked for all 8 of a class, since that is the only branch that
    -- gathers rather than moves card by card.
    for _, i in ipairs(ORDER) do
      if i ~= pick then prog = moveN(progDeck(i), prog, mix[i]) end
    end
    -- AND IT IS SET DOWN IN THIS STEP, before the Volatile merge below.
    -- A deck in the staging band at y 14 is still falling, and cards
    -- gathered into a falling deck look right to every positional
    -- assertion and come out wrong at the table - tts/test_setup.py's
    -- World.midair is the half a resting place cannot show. The Routine
    -- and Unstable merges above are safe because they happen in the
    -- frame the deck was placed in; Volatile is a step later and was
    -- not, so Nobulous has been merging 2 cards into a falling deck
    -- since Volatile was added on 2026-11-25. Grounding it here fixes
    -- that rung as well as the new Hard.
    if prog then
      prog.setPosition({aosCol(AOS_PROGRAMS), 3, AOS_ROW1})
      prog.setRotation(FACEUP)
    end
  end)
  -- VOLATILE IN A STEP OF ITS OWN, and put away again in the same one.
  -- BAND_PADS is 4 and the other three are occupied for good by the
  -- remainders above, so this borrows the one pad that is reused later -
  -- the Corrupted Limitations take it at Tier II - and must hand it back
  -- before that step runs. Dealt at all only when the rung asks for it.
  step(function()
    if mix[4] and mix[4] > 0 then
      local vol = deckOut('Volatile Programs', pad(2), FACEUP)
      prog = moveN(vol, prog, mix[4])
      putHome(vol)
    end
  end)
  step(function()
    if prog then
      prog.shuffle()
      prog.setPosition({aosCol(AOS_PROGRAMS), 3, AOS_ROW1})
      prog.setRotation(FACEUP)
    end
  end)
  step(function()
    lim = deckOut('Limitations', {aosCol(AOS_LIMITS), 3, AOS_ROW1})
    if STATE.tier >= 2 then lim = merge(lim, deckOut('Corrupted Limitations', pad(2))) end
    if lim then lim.shuffle() end
    -- THE MATS IN THEIR PRINTED ORDER, 1 to AOS_MATS left to right,
    -- Jon's call 2026-11-30, when there were five of them. spread()
    -- put them out in deck order, which came out 5, 1, 2, 3, 4: it
    -- deals off the top from the second space rightwards and leaves
    -- the deck's own last card standing on the first. Numbered mats
    -- are the one row on this felt where that is visible and wrong -
    -- every element must receive a die, so the row is read along, and
    -- a player counting up found the last mat at the near end.
    --
    -- Dealt from the far end back for the reason takeNamed gives: the
    -- deck keeps its last card, so mat 1 is the one left standing.
    local mats = deckOut('Element Mats',
                         {aosMid(1, AOS_MATS), 3, AOS_ROW3}, FACEUP)
    if mats then
      local keep = cardGuid(mats, 'Element Mat 1')
      for k = AOS_MATS, 2, -1 do
        takeNamed(mats, 'Element Mat ' .. k,
                  {aosMid(k, AOS_MATS), 3, AOS_ROW3}, FACEUP)
      end
      mats.setPosition({aosMid(1, AOS_MATS), 3, AOS_ROW3})
      mats.setRotation(FACEUP)
      snapFirst(CARD_NAME['Element Mats'] or 'Element Mat',
                aosMid(1, AOS_MATS), AOS_ROW3, FACEUP, keep)
      -- AND LOCKED ONCE THEY HAVE LANDED, Jon's call 2026-12-16, for
      -- NAP's reason the other way round. The Time Slots are locked
      -- because nothing is ever put ON them; these are locked because
      -- everything is. Every die this game allocates is dropped onto a
      -- mat, a card under a falling die slides, and a mat that has slid
      -- carries its dice off the element they were allocated to - which
      -- is the one thing on this table a player cannot reconstruct by
      -- looking, because the dice say how many and the mat says which.
      --
      -- SAFE TO BAG. clearBoxes unlocks what it finds before putHome
      -- and Pack up's post() unlocks before every put, so a locked mat
      -- still goes home; the Time Slots have relied on both since they
      -- were locked.
      --
      -- 0.9s RATHER THAN NOW, the same wait NAP uses: snapFirst
      -- re-places mat 1 four frames from here.
      local label = CARD_NAME['Element Mats'] or 'Element Mat'
      Wait.time(function()
        for _, o in ipairs(getAllObjects()) do
          local n = o.getName() or ''
          if n ~= '' and n:sub(1, #label) == label then o.setLock(true) end
        end
      end, 0.9)
    end
  end)
  -- THE ASSEMBLY OFFER. Five of the eight since 2026-12-15, design side
  -- up, there for the whole game: the other three go back in the bag.
  --
  -- THEY USED TO GO BACK UNTURNED, because an Assembly's back was a set of
  -- finale Targets a player must not have seen. THE CARDS ARE SINGLE-SIDED
  -- SINCE 2026-12-27 - AoSF_Assemblies under this label now - so there is
  -- nothing on a back to protect, and what each card does in the finale is
  -- printed on the face you build onto. rules/aos.html describes those
  -- single-sided cards and this ending as of 2026-12-27, and the print
  -- stopped making the double-sided ones the same day, so the three owners
  -- finally say one thing.
  -- It was six from 2026-11-24, bought against a setup gate the
  -- flat fronts of 2026-12-09 had already closed - simulation/aos.py's
  -- OFFER_SIZE carries the sweep and check_app_sync.py holds the two
  -- numbers together.
  --
  -- TIER III SWAPS THE SENSOR ARRAY and guarantees the Covert one a place,
  -- so it cannot be dealt by cutting a shuffled nine: the standard Sensor
  -- Array leaves, four of the remaining seven are cut to, and the Covert
  -- card is merged in afterwards. 'Assembly 4' is the Sensor Array because
  -- the nickname is its index in aos.ASSEMBLIES; check_app_sync.py holds
  -- that position so a reordered table fails here rather than at the table.
  --
  -- DEALT CARD BY CARD AND THE REST SENT HOME, rather than cut down and
  -- spread. cutTo + spread leaves the deck object itself holding the last
  -- card and standing on the first space, which is a stack of one where
  -- the player expects a card - and it reads to test_setup as two objects
  -- on one space, which is exactly what it is. Taking six out and putting
  -- the remainder away is also what the rule says happens: "return the
  -- other 2 to the box without turning them over".
  --
  -- A REAL PAD, AND NOT OFF, for the staging: every takeObject in this
  -- script drops its card at OFF on the way to somewhere, so a deck parked
  -- there is a deck being rained on, and AoS has made that mistake before
  -- with the Specialized Programs. BAND_PADS IS 4, so a fifth pad is not a
  -- slot at all but bare felt below the table, and a deck left there is
  -- stranded. Both pads used here were freed by earlier steps.
  -- (Naming the out-of-range call literally here would trip the check in
  -- check_app_sync.py that reads these calls out of the text.)
  step(function()
    local asm = deckOut('Assemblies', pad(2), FACEUP)
    if not asm then say('No Assemblies in the AoS box.') return end
    -- Tier III guarantees the Covert Sensor Array a place, so it cannot be
    -- left to a shuffle: the standard Sensor Array leaves the deck and the
    -- Covert card takes the first space outright. 'Assembly 4' is the
    -- Sensor Array because a card's nickname is its index in
    -- aos.ASSEMBLIES; check_app_sync.py holds that position, so reordering
    -- the table fails there rather than at the table.
    local first = 1
    if STATE.tier >= 3 then
      dropCard(asm, 'Assembly 4')
      local cov = deckOut('Covert Sensor Array', pad(4), FACEUP)
      if cov then
        cov.setPosition({aosMid(1, AOS_OFFER), 3, AOS_ROW2})
        cov.setRotation(FACEUP)
      end
      first = 2
    end
    asm.shuffle()
    for k = first, AOS_OFFER do
      asm.takeObject({position = {aosMid(k, AOS_OFFER), 3, AOS_ROW2},
                      rotation = FACEUP, smooth = false})
    end
    putHome(asm)
  end)
  if STATE.tier >= 1 then
    step(function()
      drawOne('Nobulous Interference', {AOS_RIGHT, 3, AOS_ROW1}, FACEUP)
    end)
  end
  if STATE.tier >= 3 then
    step(function()
      -- One face-up stack, not a spread: ROW3 belongs to the element mats
      -- now, and six cards you read once belong in a pile you can fan.
      deckOut('Backdoor Routines', {AOS_BACKDOOR_X, 3, AOS_ROW1}, FACEUP)
    end)
  end

  step(function() showChar('AoS') end)
  step(function()
    STATE.backdoors = 0
    refreshPanel()
    -- COUNTED AND NAMED FROM AOS_MIX, not written out. This sentence
    -- said "The 8-card Program deck ... Routine, Specialized, Unstable"
    -- until 2026-12-16, a fortnight after the deck grew to ten and
    -- Volatile was added as a fourth class - so it under-counted the
    -- deck by two and left out five of the ten cards at Nobulous. The
    -- same stale pair of numbers was still in aos.py's own header on
    -- 2026-11-25. A class with none of it in the mix is not named.
    local names = {'Routine', 'Specialized', 'Unstable', 'Volatile'}
    local total, classes = 0, {}
    for i = 1, 4 do
      local n = mix[i] or 0
      total = total + n
      if n > 0 then table.insert(classes, n .. ' ' .. names[i]) end
    end
    say('AoS ready -- ' .. STATE.difficulty .. '. The ' .. total ..
        '-card Program deck is built and shuffled: ' ..
        table.concat(classes, ', ') .. '. Choose a Technician at' ..
        ' 2 HP / 2 STR / 3 REC. All 17 dice start available and EVERY' ..
        ' ELEMENT MUST RECEIVE AT LEAST ONE DIE. ALLOCATING IS NOT' ..
        ' SPENDING: an element gives its dice back when it resolves,' ..
        ' except one that fails, beats its Target by 2 or more, or took' ..
        ' an extra Strategy roll.' ..
        (STATE.tier >= 1 and ' TIER I: your Nobulous Interference card is face-up.' or '') ..
        (STATE.tier >= 2 and ' TIER II: the 6 Corrupted Limitations are shuffled into the Limitation deck.' or '') ..
        (STATE.tier >= 3 and ' TIER III: the 6 Backdoor Routines are face-up; claim at most 2 per game.' or ''))
  end)
  run()
end

-- ----------------------------------------------------- the Research Pool
-- WHAT YOU CARRIED INTO THE FINALE, AND WHAT IT IS WORTH.
--
-- A Tier III card you CLAIMED in BAT, NAP or AoS is RETAINED and takes 2
-- off one Exhibit's Target; one you never claimed is a CANDIDATE and
-- answers nothing (rules/nrj.html). Nothing printed on a card records
-- which it is, and a campaign can sit for weeks between games - so the
-- carry bag records it, because holding the cards you claimed is the
-- one thing that bag is for.
--
-- READ PER FAMILY, NOT AS A WHOLE. Claim two Research Notes in BAT and
-- never work an Opportunity in NAP and you retain two Notes and no
-- Opportunities; a family the bag has nothing of is dealt its cap off
-- its own shuffled deck, which is the rulebook's standalone mode word
-- for word - "Draw at random 3 Opportunities, 2 Notes and 2 Routines as
-- retained - the campaign's own caps" (re-ordered to the book's own
-- order, 2026-12-04; a claim of word for word has to be). It is the
-- bag or the cap and
-- never both: topping a family the bag has one card of up to its cap
-- would hand you a card you did not earn.
POOL_GAP = 0.6

-- ONE FIXED SLOT PER CARD THE CAPS ALLOW - 2 Notes, 3 Opportunities, 2
-- Routines, left to right in IMP_POOL's order.
--
-- FIXED, BECAUSE THE FELT IS PRINTED FROM THEM. make_template.py draws
-- the overlay from the footprints this setup leaves, so a row centred
-- on however many you happened to carry would line up with its own
-- printed boxes in the seven-card case and in no other.
--
-- AND MEASURED OUT OF THE CARD WIDTHS, not typed: four portrait and
-- three landscape at a 0.6 gap is 51.7 of the felt's 56.5, which is
-- the whole reason the landscape deck has to be the middle one of the
-- three. A change of card scale moves the row rather than breaking it.
-- ONE ROW, AND IT IS ALWAYS THE CAPS': 2 Notes, 3 Opportunities, 2
-- Routines, left to right in IMP_POOL's order.
--
-- IT TOOK A COUNT UNTIL 2026-11-13, so a campaign that carried fewer
-- got a row of that many CENTRED - which only lands on its own
-- printed boxes when the count happens to be symmetric about the
-- caps. Jon carried 1 Note, 2 Opportunities and 1 Routine and got
-- four cards sitting between the boxes with the first and last box
-- empty. The felt is painted from this function with no argument and
-- there is no second row it could paint, so there is no second row
-- the cards can go in: carry fewer and the later box of a family is
-- simply empty, which is what an empty box is for.
function poolSlots()
  local out, x = {}, nil
  local total = -POOL_GAP
  for _, p in ipairs(IMP_POOL) do
    total = total + p[2] * ((p[3] and CARD_L or CARD_W) + POOL_GAP)
  end
  x = -total / 2
  for i, p in ipairs(IMP_POOL) do
    local cw = p[3] and CARD_L or CARD_W
    out[i] = {}
    for _ = 1, p[2] do
      table.insert(out[i], x + cw / 2)
      x = x + cw + POOL_GAP
    end
  end
  return out
end

-- WHERE THE kTH RETAINED CARD OF A FAMILY GOES. Inside the cap that is
-- its own printed box. PAST the cap it fans out to the right of the
-- last one, because an over-claimed campaign really does have more
-- cards than the felt has boxes - and a card laid over its neighbour
-- where you can see it beats one dropped silently or one dealt off
-- the table. The setup says so in chat either way.
function poolSlot(where, k)
  local n = #where
  if n == 0 then return 0 end
  if k <= n then return where[k] end
  return where[n] + (k - n) * 1.2
end

-- The middle of a family's slots. The candidate stacks that used to
-- stand above each group are one deck in the corner now, so what this
-- is for is the felt: make_template.py labels each group of the
-- retained row by its own domain, and the label goes here.
function poolMid(where)
  if not where or #where == 0 then return 0 end
  return (where[1] + where[#where]) / 2
end

-- WHAT IS IN THE BAG - READ, NOT TAKEN.
--
-- The cards stay in it until the retain step, which is what makes the
-- deal in between come out right with no arithmetic: deckOut takes what
-- the NRJ box holds, which is the 6 of each family LESS the ones you
-- carried, and that remainder is precisely the candidates.
--
-- ONLY THE THREE POOL FAMILIES. Whatever else you are keeping in there
-- - a Lab Rat, a Protocol, a reminder - is none of this setup's
-- business and is left where it is.
function carriedPool()
  local out = {}
  for i in ipairs(IMP_POOL) do out[i] = {} end
  local b = carryBag()
  if not b then return out end
  for _, e in ipairs(b.getObjects()) do
    for i, p in ipairs(IMP_POOL) do
      if isCardOf(e.nickname, CARD_NAME[p[1]] or p[1]) then
        table.insert(out[i], e.guid)
      end
    end
  end
  return out
end

-- Take n cards at random out of a deck to the places given.
--
-- SHUFFLED AND OFF THE TOP, never by index: which card takeObject hands
-- back is TTS's business, and here every card of the deck is an equal
-- candidate, so the shuffle is the whole of the randomness.
--
-- AND THE DECK SURVIVES THE CUT, which is the whole point of the
-- guard: a deck cut to one card IS a card, TTS destroys the deck and
-- respawns it with a fresh GUID, and the handle this hands back to the
-- merge below would be a corpse holding the last candidate of a
-- family. 6 less 3 is 3, so it cannot happen at the shipped caps - and
-- the caps are a number that moves, which is why the guard is not an
-- assumption. snapFirst then sets the remainder down where the deck
-- stood, which is a staging pad it leaves again a step later.
function cutOut(d, n, where, z)
  if not d or n <= 0 then return end
  d.shuffle()
  local one = cardLabel(d)
  local p = d.getPosition()
  for k = 1, math.min(n, #where) do
    if count(d) <= 1 then break end
    d.takeObject({position = {where[k], 3, z}, rotation = FACEUP,
                  smooth = false})
  end
  snapFirst(one, p.x, p.z, FACEUP)
end

-- EVERY SPACE THE IMPOSTER TABLE DRAWS, in table order. Like BAT's
-- and AoS's, the overlay is painted from this list and the snap points
-- are made from it, so a box on the felt and a space you can drop onto
-- cannot disagree: there is one of them.
--
-- THE IMPOSTER'S OWN SPACE IS NOT HERE. Jon asked for no outline under
-- BAT's Lab Rats and none under the Imposter - the card is the only
-- thing that ever stands there - and the three stat dice below it are
-- not card spaces.
--
-- THE RETAINED SLOTS COME FROM poolSlots() WITH NO ARGUMENT, which is
-- the caps' own row: 2 Notes, 3 Opportunities and 2 Routines. An
-- over-claimed bag lays a LONGER row that poolSlots squeezes to fit,
-- and those cards land across the printed boxes rather than in them -
-- which is the honest way round, because the campaign retains seven.
function impBoxes()
  local out = {}
  local function box(x, z, hw, hd)
    table.insert(out, {x = x, z = z, hw = hw or IMP_BOX_HW,
                       hd = hd or IMP_BOX_HD})
  end
  box(IMP_CANDW_X, ROW_CHAR, IMP_WIDE_HW, IMP_WIDE_HD)
  box(IMP_CDIS_X, ROW_CHAR, IMP_WIDE_HW, IMP_WIDE_HD)
  box(IMP_CAND_X, IMP_CORNER_Z)         -- portrait, so portrait-shaped
  box(IMP_DOSSIER_X, ROW_MAIN)           -- the Dossier
  for k = 1, IMP_DEPLOYED do
    box(impDeployX(k), ROW_MAIN)         -- Exhibits standing in front of you
  end
  box(IMP_DONE_X, ROW_MAIN)              -- and the ones you have buried
  local slots = poolSlots()
  for i, p in ipairs(IMP_POOL) do
    for _, x in ipairs(slots[i]) do
      if p[3] then box(x, ROW_SIDE, IMP_WIDE_HW, IMP_WIDE_HD)
      else box(x, ROW_SIDE) end
    end
  end
  return out
end

function impSnaps()
  local pts = {}
  for _, b in ipairs(impBoxes()) do
    table.insert(pts, {position = {b.x, 1.0, b.z},
                       rotation = {0, 0, 0}, rotation_snap = false})
  end
  local ok = pcall(function() Global.setSnapPoints(pts) end)
  if not ok then say('Snap points are not available in this build.') end
  return pts
end

function setupImposter()
  packUp(true)
  STATE.game = 'IMP'
  STATE.finale = false
  local t = IMP_TIRED[STATE.difficulty]
  local ex

  -- The table overlay first, so everything else lands on
  -- top of it.
  step(function() tableOut(IMP_TABLE) stowFaces('IMP') end)

  step(function()
    -- ONE STACK IN THE CORNER, where the other three games put their
    -- character, with the stat dice under it. Five Imposters spread
    -- across the top of the table took the whole row and four of them
    -- were going back in the bag the moment you chose.
    deckOut('Imposters (A / B)', {CHAR_X, 3, ROW_CHAR}, FACEUP)
    -- 2 STR / 3 REC on every rung, and HP off the ladder: 5, or 4 at
    -- Nobulous, which is what this setup already says in words at the
    -- end of it.
    local sx = statRow(CHAR_X)
    local sz = statZ(ROW_CHAR)
    setMarker('Health', sx[1], sz, IMP_HEALTH[STATE.difficulty] or 5)
    setMarker('Strategy', sx[2], sz, 2)
    setMarker('Recovery', sx[3], sz, 3)
    ex = deckOut('Exhibits', {IMP_DOSSIER_X, 3, ROW_MAIN})
  end)
  -- THE DOSSIER IS 5 OF EACH DOMAIN, not 15 of 24 at large. EXHIBIT_BLOCK
  -- is generated from build_nrj.py's own SCEN table, so the index ranges
  -- cannot drift away from the printed order.
  step(function()
    local keep = {}
    for _, b in pairs(EXHIBIT_BLOCK) do
      local idx = {}
      for i = b[1], b[2] do table.insert(idx, i) end
      idx = shuffled(idx)
      local one = CARD_NAME['Exhibits'] or 'Exhibits'
      for i = 1, 5 do keep[one .. ' ' .. idx[i]] = true end
    end
    if ex then
      for _, e in ipairs(ex.getObjects()) do
        if not keep[e.nickname] then
          ex.takeObject({guid = e.guid, position = OFF, smooth = false,
                         callback_function = function(o) putHome(o) end})
        end
      end
    end
  end)
  step(function() if ex then ex.shuffle() end end)
  -- THE RESEARCH POOL, all 18 of them face-up beside the table: the
  -- retained cards in a row of their own on ROW_TIER, and each family's
  -- candidates in a stack above the middle of its own slots. The three
  -- decks used to stand at -10, 0 and 10 with nothing to tell retained
  -- from candidate, which is a distinction the finale is built on.
  -- WHICH FAMILY IS STANDING IN EACH SHAPE'S PLACE, so the second
  -- one of a shape knows to wait on a pad and be folded in.
  local pool, carried, slots, head = {}, nil, nil, {}
  step(function()
    carried = carriedPool()
    -- THE CAPS' SLOTS, WHATEVER THE BAG HOLDS. A family the bag has
    -- fewer of fills the first of its boxes and leaves the rest
    -- empty; one it has more of fans past the last - see poolSlot.
    slots = poolSlots()
    for i, p in ipairs(IMP_POOL) do
      -- NOT DEALT AT ALL IF THE BAG HOLDS THE WHOLE DECK. deckOut
      -- would find nothing in the box and say MISSING DECK out loud -
      -- a false alarm about the one case where every card of the
      -- family really is accounted for.
      --
      -- STRAIGHT TO THE PLACE ITS CANDIDATES WILL STAND IN, which
      -- is the corner box for its shape - and ON THE TABLE, at y 3
      -- like every other deal in this file. The second family of a
      -- shape has nowhere to stand yet, so it waits on a grounded
      -- pad and is folded in a step later; see poolPad above for
      -- what dealing it into the air cost.
      --
      -- The deck is still scaffolding - the retained cards are cut
      -- out of it and the rest become the stack - but scaffolding
      -- that is already where it is going cannot be left anywhere
      -- surprising if a later step is refused.
      if #carried[i] < p[4] then
        local k = p[3] and 2 or 1
        if head[k] then
          pool[i] = deckOut(p[1], poolPad(i))
        else
          pool[i] = deckOut(p[1], {IMP_CAND_HOME[k][1], 3,
                                   IMP_CAND_HOME[k][2]})
          head[k] = i
        end
      end
    end
  end)
  step(function()
    local b = carryBag()
    for i, p in ipairs(IMP_POOL) do
      if #carried[i] > 0 then
        -- STRAIGHT FROM THE BAG TO ITS SLOT, not through the deck. The
        -- deal above took only what the box held, so these are the
        -- last cards of the family anywhere and there is nothing to
        -- unpick: no merge, no cut, no card going home on the way.
        for k, gid in ipairs(carried[i]) do
          if b then
            b.takeObject({guid = gid,
                          position = {poolSlot(slots[i], k), 3, ROW_SIDE},
                          rotation = FACEUP, smooth = false})
          end
        end
        if #carried[i] > p[2] then
          say('The carry bag holds ' .. #carried[i] .. ' ' .. p[1] ..
              ' and the campaign retains at most ' .. p[2] ..
              '. All of them are out; put the extra ones away.')
        end
      else
        cutOut(pool[i], p[2], slots[i], ROW_SIDE)
      end
    end
  end)
  -- EVERYTHING NOT RETAINED, SHUFFLED INTO ONE FACE-DOWN DECK.
  --
  -- What is left in each family deck at this point IS the candidates,
  -- with no arithmetic: the deal took only what the NRJ box held - the
  -- 6 less whatever you carried - and the retain step above cut the
  -- rest of them out of it. So the three remainders merged are the 18
  -- less the retained, whether that is 11 or 15.
  --
  -- THROUGH gatherInto RATHER THAN moveN, for two reasons. It hands
  -- back the LIVE receiver - a card that receives a card is destroyed
  -- and replaced by the deck TTS builds out of the two, and that trap
  -- has been paid for twice already in this file - and it takes a
  -- single CARD as happily as a deck, which moveN does not: moveN
  -- shuffles its source first and a card has no shuffle(). A family
  -- whose remainder is one card cannot happen at the shipped caps and
  -- the caps are a number that moves.
  -- ONE STACK PER CARD SHAPE: [1] the portrait families, [2] the
  -- landscape one. See IMP_CANDW_X above for why that is the split.
  local candSeed = {}
  step(function()
    local grp = {}
    for i, p in ipairs(IMP_POOL) do
      local d = pool[i]
      if d then
        local k = p[3] and 2 or 1
        if grp[k] then grp[k] = gatherInto(grp[k], d) else grp[k] = d end
      end
    end
    -- A CARD'S GUID, NOT THE DECK'S. liveDeck finds a deck by a card
    -- it holds as readily as by its own GUID, and the deck TTS hands
    -- back from the last merge is the one object here that may not
    -- survive to the next step; the card inside it will.
    for k = 1, 2 do
      local c = grp[k]
      if c then
        local kids = contents(c)
        candSeed[k] = (kids and kids[1] and kids[1].guid) or c.getGUID()
      end
    end
  end)
  -- AND PLACED A STEP LATER, WHICH IS EIGHT FRAMES.
  --
  -- THE BUG AT JON'S TABLE (2026-11-13): the deck came out standing
  -- UPRIGHT in the back corner, overhanging the edge of the felt and
  -- covering its own printed label. The position had taken and the
  -- rotation had not - so the one call that would have been obvious if
  -- it failed worked, and the one that reads as a cosmetic detail did
  -- not. Setting a transform in the same frame as the put that built
  -- the deck is the trap this file has paid for three times: a card
  -- that receives a card is destroyed and replaced, a deck cut to one
  -- card respawns a couple of units off, and snapFirst exists because
  -- a setPosition in the same step landed at x -21.72 instead of
  -- -19.50. The harness cannot see any of it: its objects take a
  -- transform the instant they are given one.
  --
  -- SO THE DECK IS FOUND AGAIN AND THEN SET, and snapFirst sets it
  -- once more four frames after that - the same belt the three decks
  -- that are spread or columned already wear.
  step(function()
    -- [1] the portrait families, dropped to share the back edge; [2]
    -- the landscape one, flush on ROW_CHAR. Neither is turned: see
    -- IMP_CORNER_Z above. This is the same table the deal above
    -- reads, so a stack cannot be dealt to one place and squared up
    -- at another.
    local where = IMP_CAND_HOME
    for k = 1, 2 do
      local cand = liveDeck(candSeed[k])
      if cand then
        -- NAMED FOR WHAT IT IS. Merged, a stack answers to whichever
        -- family happened to be first out of the box - two Notes and
        -- four Routines called "Research Notes" - and the one thing a
        -- player needs to know is that nothing in it answers
        -- anything. Both stacks take the same name because they are
        -- the same thing; snapFirst below looks within 6.0 of a given
        -- place and they stand 8.8 apart, so neither finds the other.
        cand.setName('Candidates')
        cand.setPosition({where[k][1], 3, where[k][2]})
        cand.setRotation(FACEDOWN)
        -- AND SHUFFLED ONLY IF IT IS A DECK. An over-claimed bag
        -- holding 17 of the 18 leaves one card as the whole of a
        -- stack, and a card has no shuffle() - which is a red line in
        -- chat for a deck of one that is already in random order.
        if count(cand) > 1 then cand.shuffle() end
        snapFirst('Candidates', where[k][1], where[k][2], FACEDOWN)
      end
    end
  end)
  step(function() impSnaps() end)

  step(function() showChar('IMP') end)
  step(function()
    STATE.session = 0
    refreshPanel()
    -- WHERE EACH FAMILY'S RETAINED CARDS CAME FROM, said out loud,
    -- because it is the one thing about this setup a player cannot see
    -- by looking: three Opportunities in the row are three you claimed
    -- in NAP or three the standalone rule drew for you, and the cards
    -- are identical either way.
    local retained = {}
    for i, p in ipairs(IMP_POOL) do
      -- WITH THE DOMAIN IT ANSWERS, which is the one thing about a
      -- retained card that decides where it can be spent. p[5] comes
      -- from the model's own ANSWERS table through build_mod.py, not
      -- from three words typed here.
      table.insert(retained, ((#carried[i] > 0)
                   and (#carried[i] .. ' ' .. p[1] .. ' out of the carry bag')
                   or (p[2] .. ' ' .. p[1] .. ' at random'))
                   .. ' (' .. p[5] .. ')')
    end
    say('Imposter Scenario -- ' .. STATE.difficulty ..
        '. The Dossier is dealt and shuffled face-down: 5 Knowledge,' ..
        ' 5 Physical and 5 Cover-Up at random from the 24 Exhibits.' ..
        ' Imposter starts 5 HP / 2 STR / 3 REC with all 17 dice, less ' ..
        (t[1] + t[2] + t[3] + t[4] == 0 and 'none -- Easy exhausts nothing.'
         or (t[1] .. ' Yellow, ' .. t[2] .. ' Green, ' .. t[3] .. ' Blue and ' ..
             t[4] .. ' Purple, which start exhausted (never Red).')) ..
        ' Nine sessions. Retained: ' .. table.concat(retained, ', ') ..
        ' -- face-up in the middle row, each in its own labelled space.' ..
        ' A retained card answers only the domain in brackets, takes 2' ..
        ' off the Target of one Exhibit you have just deployed, and is' ..
        ' then gone. Everything you did not retain is shuffled face-down' ..
        ' into the two Candidate stacks in the back right corner --' ..
        ' two because a deck here holds one card shape and the' ..
        ' Opportunities are printed the other way round; they are one' ..
        ' pool and you may draw from either. A candidate answers' ..
        ' nothing at all, and the Understudy is the only Imposter that' ..
        ' spends them.')
  end)
  run()
end


-- ------------------------------------------------------------ finales
-- EVERY GAME ENDS SOMEWHERE ITS SETUP CANNOT REACH. NAP sits a Final
-- Exam, BAT fights the Tyrant it spent the game building, AoS faces
-- three Advanced Programs. All three are REACHED - you play until the
-- trigger - so no setup can deal them, and until now the cards for all
-- three sat in their boxes with nothing on the table able to take them
-- out. IN_THE_BAG has said so in a comment since the day it was
-- written: "a later script option starts the exam".
--
-- THE SHAPE IS THE SAME THREE TIMES. Put away the spaces belonging to
-- the part of the game that is over, deal what the finale needs, and
-- say in chat the things the rules ask you to do by hand - which are
-- mostly dice, and dice are not something a script can sort out for
-- you once a game has been played over them.
--
-- ONTO BOXES THAT ALREADY EXIST. The overlay is a printed image, built
-- by make_template.py from batBoxes / aosBoxes / napSnaps when the mod
-- is built, so a finale space that is not one of those is a card lying
-- on bare felt with no outline and no snap. Every placement below
-- reuses a box that the Splice Phase, the day or the cycle has just
-- finished with.

-- IS THIS ONE OF THE GAME'S CARDS?
--
-- DECK_OF is generated from decks.py and holds every deck's label and
-- every card's own name, so a lookup in it is the question "is this a
-- card this mod prints" asked of the table that defines the answer.
--
-- NOT o.type. The first version of the sweep below took anything
-- whose type was Card or Deck, which in TTS spares the overlay
-- because a Custom_Tile is a Tile - and in the harness does not,
-- because every leaf object there answers "Card". It bagged the NAP
-- table: the mat is 56 units wide and lies at the middle of the felt,
-- so its CENTRE falls inside an Assignment space, and a sweep by
-- position finds it there. The overlay, the two counters and the
-- rulebooks are all outside DECK_OF, which is what makes this the
-- right question rather than a luckier one.
function isGameCard(o)
  if not o then return false end
  local base = (o.getName() or ''):gsub(' %d+$', '')
  return base ~= '' and DECK_OF[base] ~= nil
end

-- Clear these spaces into the boxes the cards came from.
function clearBoxes(boxes)
  for _, o in ipairs(getAllObjects()) do
    if isGameCard(o) and packable(o) then
      local p = o.getPosition()
      for _, b in ipairs(boxes) do
        if math.abs(p.x - b.x) <= b.hw and math.abs(p.z - b.z) <= b.hd then
          -- The Time Slots are locked when they are dealt, and a
          -- locked card cannot be put in a bag.
          o.setLock(false)
          putHome(o)
          break
        end
      end
    end
  end
end

-- ---------------------------------------------------------------- NAP
-- "Discard unresolved Assignments and exhaust their stored dice"
-- (rules/nap.html, Leaving the apprenticeship). The clock has stopped,
-- the deck is finished with either way - you sit the exam when you
-- reach your goal OR when the deck runs out.
--
-- THE COMPLETED CREDITS PILE STAYS, and it is the one a tidy-up would
-- reach for first: it is face-up, it is finished with, and it is the
-- record of which subjects you studied. The exam pool is built out of
-- it. The Banked Opportunities stay too - a coupon has no expiry and
-- may be spent during the Final Exam.
function napExamBoxes()
  local out = {}
  local hw, hd = CARD_L / 2 - 0.15, CARD_W / 2 - 0.15
  local function box(x, z)
    table.insert(out, {x = x, z = z, hw = hw, hd = hd})
  end
  box(DECK_X, ROW_CHAR)                       -- the Assignment deck
  for k = 1, REVEAL_SLOTS do
    box(DECK_X + k * ASSIGN_PITCH, ROW_CHAR)  -- the two it revealed
  end
  box(NAP_DISCARD_X, ROW_CHAR)                -- the one you did not take
  -- THE TIME SLOT CARDS STAY OUT, 2026-11-30, Jon's call. They used
  -- to go back in the box with everything else, and the exam then had
  -- no shape on the felt at all - three cards in a row above, on the
  -- spaces the Assignment deck had just left. One exam is dealt into
  -- the first Assignment space of each row now, so Morning, Afternoon
  -- and Evening are what say which exam is which, and the day the
  -- game was played in is still on the table while you sit them.
  --
  -- The Assignment spaces beside them are still cleared: an exam goes
  -- in the first of them.
  for r = 1, NAP_ROWS do
    for k = 1, ASSIGN_SLOTS do
      box(ASSIGN_X + k * ASSIGN_PITCH, napRowZ(r))
    end
  end
  return out
end

-- "Randomly select 1 Final Exam card from each subject. Include each
-- subject even if you earned no Credits in it." ONE CARD PER SUBJECT
-- AS OF 2026-11-12, whatever the transcript looks like.
--
-- It used to be 1 card at 0-1 Credits in that subject, 2 at 2-3 and 3
-- at 4+, which stacked the pool with the subjects you had already
-- studied: the exams you were best prepared for were also the
-- likeliest to come up, and the Credit ladder pulled in the same
-- direction as the Target reduction it already pays for. The argument
-- for the old shape was that "a lopsided transcript is not safe, it is
-- just differently exposed", and it was the wrong way round - a
-- lopsided transcript made you SAFER, because it kept the subjects you
-- had neglected out of the pool.
--
-- The size is now a constant rather than a function of Credits, and
-- EXAM_POOL_PER_SUBJECT is the whole of it.
EXAM_POOL_PER_SUBJECT = 1

function examPoolSize(_credits)
  return EXAM_POOL_PER_SUBJECT
end

-- WHICH EXAMS YOU SIT, OUT OF WHAT YOU ACTUALLY STUDIED.
--
-- This was the player's job and it is the one piece of NAP setup that
-- cannot be done by eye: it needs the Credit pile counted by subject,
-- a per-subject roll against the table above, and then a draw out of
-- the cards those four rolls produced. Doing it by hand means doing
-- it after a day that has already gone badly.
--
-- Every subject puts in exactly one card, studied or not, so the pool
-- is 4 and you sit 3 of them: each subject has a 75% chance to appear
-- and can appear at most once. Credits do not decide WHICH exams you
-- sit any more, only how far their Targets come down.
--
-- It hands back the three nicknames, the pool size and the line that
-- explains them, because a pool built behind your back is a pool you
-- cannot check. The say() prints what each subject had and what it
-- bought.
function examDraw()
  local c = marker(CREDIT_PILE)
  local _, subj = creditTally(c and c.getGUID())
  local keys, pool, lines = {}, {}, {}
  for s in pairs(NAP_EXAM) do table.insert(keys, s) end
  table.sort(keys)
  for _, s in ipairs(keys) do
    local have = subj[s] or 0
    local n = examPoolSize(have)
    local pick = shuffled(NAP_EXAM[s])
    for i = 1, math.min(n, #pick) do
      table.insert(pool, (CARD_NAME['Final Exams'] or 'Final Exam')
                   .. ' ' .. pick[i])
    end
    table.insert(lines, (NAP_SUBJECT[s] or s) .. ' ' .. have
                 .. ' Credits, ' .. n .. ' card')
  end
  local draw = {}
  for i, nm in ipairs(shuffled(pool)) do
    if i <= EXAM_DRAW then draw[nm] = true end
  end
  return draw, pool, table.concat(lines, ', ')
end

function startExam()
  local goal = NAP_DIFF[STATE.difficulty][1]
  local exams, pool, line = nil, 0, ''
  step(function() clearBoxes(napExamBoxes()) end)
  step(function()
    local draw, cards
    draw, cards, line = examDraw()
    pool = #cards
    exams = deckOut('Final Exams', OFF, FACEDOWN)
    if not exams then
      say('No Final Exams in the NAP box.')
      return
    end
    -- THE DRAW IS WHAT IS LEFT IN THE DECK. Everything outside it goes
    -- home, which is nine cards however the pool came out, and leaves
    -- exactly EXAM_DRAW standing. Nothing is cut to one card on the
    -- way: the shortest this gets is four down to three.
    --
    -- The names are read off first and dropped afterwards, because
    -- dropCard takes a card OUT of the deck and getObjects() is a
    -- snapshot of what was in it.
    local gone = {}
    for _, e in ipairs(exams.getObjects()) do
      if not draw[e.nickname] then table.insert(gone, e.nickname) end
    end
    for _, nm in ipairs(gone) do dropCard(exams, nm) end
  end)
  step(function()
    if not exams then return end
    -- FROM THE LAST SPACE BACK TO THE SECOND, which leaves the deck's
    -- own final card standing on the first - the shape column() uses,
    -- and snapFirst is here for the same reason it is there: taking
    -- the second-to-last card destroys the deck and TTS respawns the
    -- last one near where the deck was rather than on it.
    -- FACE-DOWN, AND TURNED OVER ONE AT A TIME. The row used to go
    -- down face-up, so the whole exam was visible before the first
    -- roll and a player could plan three exams' worth of coupons and
    -- colours against it. simulation/nap.py never could: it resolves
    -- the drawn exams in order and decides every coupon inside the
    -- exam it is sitting, with no lookahead at all, so the face-up
    -- row was an easier game than the one every published NAP figure
    -- was measured through. rules/nap.html prints the reveal now.
    -- ONE EXAM TO A TIME SLOT, 2026-11-30, Jon's call: face-down in
    -- the first Assignment space of each row, beside the Morning,
    -- Afternoon and Evening card that names it. They lay in a row of
    -- their own above until then, on spaces the Assignment deck had
    -- just vacated, which is nowhere in particular.
    --
    -- AS MANY ROWS AS EXAMS, and the deal says so rather than trusting
    -- it: NAP_ROWS is the three Time Slots and EXAM_DRAW is the three
    -- "draw 3 Final Exams one at a time" asks for. They have
    -- been the same number since the exam was written and nothing
    -- makes them stay that way, so this is where it would be caught.
    if EXAM_DRAW ~= NAP_ROWS then
      say('The exam draws ' .. EXAM_DRAW .. ' cards for ' .. NAP_ROWS ..
          ' Time Slots -- dealing what rows there are.')
    end
    exams.shuffle()
    local ex, rows = examSlotX(), math.min(EXAM_DRAW, NAP_ROWS)
    exams.setPosition({ex, 3, napRowZ(1)})
    exams.setRotation(FACEDOWN)
    for r = rows, 2, -1 do
      exams.takeObject({position = {ex, 3, napRowZ(r)},
                        rotation = FACEDOWN, smooth = false})
    end
    snapFirst(CARD_NAME['Final Exams'] or 'Final Exam', ex, napRowZ(1),
              FACEDOWN)
  end)
  step(function()
    say('FINAL EXAM. The Assignment deck is back in the box.' ..
        ' THE TIME SLOTS STAY OUT: one exam lies face-down in the' ..
        ' first space of each, so Morning, Afternoon and Evening name' ..
        ' the three you sit. The Completed Credits pile stays out: it is the' ..
        ' record of what you studied and the pool was built from it,' ..
        ' and so do your unspent coupons.' ..
        ' POOL, Credits->cards by subject: ' .. line .. ' = ' .. pool ..
        ' cards, of which ' .. EXAM_DRAW .. ' are dealt FACE-DOWN, one' ..
        ' to a Time Slot -- turn each one over only when you come to it. BY HAND: discard unresolved Assignments and exhaust their' ..
        ' stored dice; short of ' .. goal .. ' Credits, exhaust 1' ..
        ' available die per missing Credit in the order Red, Purple,' ..
        ' Blue, Green, Yellow, looping as needed. Then recover 1 die,' ..
        ' 1 more per Credit ABOVE ' .. goal .. ' (never the same colour' ..
        ' twice), and the queued Morning recovery.' ..
        ' Each exam Target drops by 1 per Credit you hold in its' ..
        ' subject; lose 1 Health per success short; Special Recovery' ..
        ' uses that card own colour dot. All three are mandatory, and' ..
        ' finishing all three with at least 1 Health wins NAP.')
  end)
  run()
end

-- ---------------------------------------------------------------- BAT
-- The lab is over the moment the Wake-Up card turns, and what goes away
-- with it is the CLOCK: the Experiment deck, the card it had turned
-- over, and its discard. That is the whole middle of the top row.
--
-- NEITHER PILE IS TOUCHED, and that is the rule rather than a kindness.
-- What you grafted is yours and what the old Tyrant RETAINED is its
-- wall. Stated here and not quoted, as of 2026-12-04: the book carried
-- that sentence until the Wake-Up step became the numbered list it is
-- now, which spells the same thing out pile by pile. The two reveal
-- spaces are left
-- alone too, because the battle reveals into them from the same two
-- piles; so is anything a tier dealt.
--
-- THE OLD TYRANT'S UNDRAWN CARCASS USED TO GO IN THE BOX HERE, which
-- the rulebook has never said: "Combine the old Tyrant's undrawn deck
-- and its discard, shuffle them, and stand them up as its Splices - its
-- wall, five to eight cards deep depending on how the lab went." A wall
-- built from the discard alone is as deep as the lab was long and never
-- eight. shuffleSplices() combines them now.
function batBattleBoxes()
  local out = {}
  local function box(x, z)
    table.insert(out, {x = x, z = z, hw = BAT_BOX_HW, hd = BAT_BOX_HD})
  end
  box(batRightX(BAT_EXPERIMENTS), batRowZ(1))
  box(batRightX(BAT_EXP_UP), batRowZ(1))
  box(batRightX(BAT_EXP_DISCARD), batRowZ(1))
  return out
end

-- EVERY LOOSE CARD ON ONE SPACE. Both piles are filled by hand - a
-- graft is laid on one and a retained Splice dropped on the other,
-- through the whole lab phase - so a pile is a space with cards on it
-- and not an object the script is holding a handle to.
function batCardsOn(x, z, hw)
  local found = {}
  for _, o in ipairs(getAllObjects()) do
    if isGameCard(o) and packable(o) then
      local p = o.getPosition()
      if math.abs(p.z - z) <= BAT_BOX_HD
          and math.abs(p.x - x) <= (hw or BAT_BOX_HW) then
        table.insert(found, o)
      end
    end
  end
  return found
end

-- THE WALL IS A SHUFFLED PILE, not a row. It was five Splices laid out
-- left to right because damage chewed through them in order; in the
-- scavenged-Tyrant design it is five to eight cards deep, one is
-- exposed at a time, and nothing carries past the one facing you.
--
-- TWO PILES GO IN. The undrawn carcass is already on the pile space and
-- the retained Splices are on the discard below it, so this walks the
-- discard onto the pile and shuffles what lands. Cards are sent to the
-- SAME point so TTS merges them as they arrive, which is what it does
-- on contact; the carcass deck is a named deck, so what comes out of
-- the merge still has a name and Pack up can still find its box.
function shuffleSplices()
  local wx, wz = batTyrantDeckX(), batRowZ(BAT_DECK_ROW)
  local wall = batCardsOn(wx, wz)
  local back = batCardsOn(batTyrantDeckX(), batRowZ(BAT_TRASH_ROW))
  -- AND WHAT THE CARCASS WAS SHOWING WHEN THE WAKE-UP TURNED, which
  -- nothing swept until 2026-12-08. rules/bat.html says it under
  -- Wake-Up, in this order: "If another Splice was revealed this turn,
  -- add it to the set of Retained Splices. Combine any remaining cards
  -- in the Carcass deck with the Retained Splices. Shuffle them to
  -- form a face-down deck of Tyrant Splices." The deck and the
  -- retained pile were both already here; the REVEAL space was not,
  -- so a Splice showing at the moment the Wake-Up turned sat on the
  -- felt for the whole battle and the Tyrant fought with a deck one
  -- card short. It is a WIDE space - "the two Splices its carcass
  -- reveals" - so it takes BAT_WIDE_HW and not the default box.
  --
  -- THE DESTROYED PILE IS NOT IN THIS LIST AND MUST NOT JOIN IT.
  -- batSpliceTrashX is "what left the game this way" (2026-11-30):
  -- the rule above combines the Carcass deck and the Retained
  -- Splices, and says nothing about a Splice an attack destroyed,
  -- because a destroyed Splice is gone. "Every Splice that was not
  -- grafted" is the WRONG generalisation - it would hand the Tyrant
  -- back the cards the Rats paid to destroy.
  local shown = batCardsOn(batTyrantShowX(), wz, BAT_WIDE_HW)
  local n = 0
  for _, o in ipairs(wall) do n = n + count(o) end
  for _, o in ipairs(shown) do table.insert(back, o) end
  for _, o in ipairs(back) do
    o.setLock(false)
    o.setRotation(FACEDOWN)
    o.setPositionSmooth({wx, 1.6, wz}, false, true)
    n = n + count(o)
  end
  -- SHUFFLED NEXT FRAME, because the cards above are still in the air.
  Wait.frames(function()
    for _, o in ipairs(batCardsOn(wx, wz)) do
      local ok = pcall(function() o.shuffle() end)
      if not ok then o.setRotation(FACEDOWN) end
    end
  end, 30)
  return n
end

-- AND THE SAME ON THE OTHER SIDE. "Shuffle your grafts into the
-- Prototyrant's own face-down pile." They were laid face-up as they
-- were won, one at a time, so this is a turn as well as a shuffle -
-- and from here on the pile reveals two a round like any other deck.
function shuffleGrafts()
  local gx, gz = batGraftDeckX(), batRowZ(BAT_DECK_ROW)
  local found = batCardsOn(gx, gz)
  local n = 0
  for _, o in ipairs(found) do
    o.setLock(false)
    o.setRotation(FACEDOWN)
    o.setPositionSmooth({gx, 1.6, gz}, false, true)
    n = n + count(o)
  end
  Wait.frames(function()
    for _, o in ipairs(batCardsOn(gx, gz)) do
      local ok = pcall(function() o.shuffle() end)
      if not ok then o.setRotation(FACEDOWN) end
    end
  end, 30)
  return n
end

-- THE DICE THE BATTLE REARRANGES, which the script used to ask the
-- players to do by hand in a sentence six lines long. Two piles come
-- out of one supply:
--
--   the Tyrant's six   2 Purple, 2 Blue, 1 Green, 1 Yellow, on the
--                      Tyrant Dice space. The book has it draw from
--                      them "at random, without looking, roll them,
--                      then return them to the bag" - so they never
--                      exhaust, which is the mod's words and not a
--                      sentence of the book's.
--   the battle pool    everything else that is still in the game,
--                      from all four Rats, available and exhausted
--                      alike: "dice that were available stay
--                      available, those that were exhausted stay
--                      exhausted".
--
-- RE-QUOTED 2026-12-04, AND THE SECOND ONE WAS A RULE ERROR: it had
-- read "into one shared battle pool, all available", which would
-- leave the book's next step - recover 4 exhausted dice - nothing to
-- recover. The pool keeps each die's state; the recovery is what
-- turns four of them round.
--
-- BANISHED DICE ARE NOT SWEPT, and they are the reason this reads
-- positions rather than counting: the book builds the pool out of the
-- Rats' dice, "into two piles (available dice and exhausted dice),
-- excluding banished dice", and then "remove all other banished dice
-- from the game".
--   THE TWO PILES ARE NEW ON 2026-12-16 and they are not decoration:
-- the Tyrant's six are carved out of the AVAILABLE pile now, with the
-- exhausted one as the first fallback, where the step used to carve
-- from the combined pool. batrev's BAG_SOURCE reads "available" for it
-- and it cost about 1.1 points on the great third.

--   THAT CLAUSE IS JON'S FIX OF 2026-12-04. The step had read
-- "excluding exhausted and banished dice", which left the two steps
-- under it - keep each die's state, recover 4 exhausted - with
-- nothing to act on. batBattleDice() below has always swept both,
-- and so has batrev.py's R14; the book was the owner that disagreed.
-- They
-- are in two places - the banished corner, and on the Rat each was
-- borrowed from - and batIsBanished knows both. But the Tyrant may
-- still reach into them: "If a color is short...take dice of that
-- color from the set of banished dice". So a
-- banished die can leave for the Tyrant and for nothing else. The
-- rows are taken first and the banished ones only when a colour is
-- short, which is the order the rulebook puts them in.
--
-- RED IS NOT SWEPT, and that is now a sweep fact rather than a pool
-- fact. "Red becomes part of the shared battle pool" since 2026-12-16,
-- and setup step 6 adds it to the AVAILABLE pool - but it is still not
-- in BAT_RAT_DICE, so nothing here can see it, and startBattle still
-- moves it to a seat of its own at the end of the tray a step later.
-- That seat is where the table puts a die the grid has no column for;
-- it stopped meaning "beside the pool" when the book stopped saying it.
-- See batRedPoolX.

--   RE-QUOTED 2026-12-04. This had said Red " is available to the
-- attacking Rat every round, so it stays on whichever Rat holds it",
-- which the hero of 2026-12-03 made false twice over: there is no
-- attacking Rat, and Red has no holder.
--   AND IT SAT ON THE PROTOTYRANT SYSTEMS CARD UNTIL 2026-12-09, in
-- the book and here. Jon moved it down to the pool: the card is a
-- small landscape card in the slot the first Rat left, and a die
-- standing on the one printed ability in the battle covers the text
-- it is standing on.
function batBattleDice()
  local bag, pool, short, stayed = {}, {}, {}, 0
  for _, colour in ipairs(BAT_RAT_DICE) do
    local want = BAT_TYRANT_BAG[colour] or 0
    local live, gone = {}, {}
    for _, d in ipairs(markersNamed(colour)) do
      if batIsBanished(d.getPosition()) then
        table.insert(gone, d)
      else
        table.insert(live, d)
      end
    end
    local took = 0
    while took < want and #live > 0 do
      table.insert(bag, table.remove(live, 1))
      took = took + 1
    end
    while took < want and #gone > 0 do
      table.insert(bag, table.remove(gone, 1))
      took = took + 1
    end
    if took < want then
      table.insert(short, (want - took) .. ' ' .. colour)
    end
    stayed = stayed + #gone
    for _, d in ipairs(live) do table.insert(pool, d) end
  end
  -- CENTRED ON WHAT IS ACTUALLY THERE, not on six. If a colour has
  -- been banished out of the game altogether "the Tyrant simply goes
  -- without and draws from a smaller bag", and a five-die bag should
  -- sit in the middle of its space rather than leaving a gap where
  -- the sixth would have been.
  for i, d in ipairs(bag) do
    local x, z = batBagAt(i, #bag)
    moveMarker(d, x, z)
  end
  for i, d in ipairs(pool) do
    local x, z = batPoolAt(i)
    moveMarker(d, x, z)
  end
  return #bag, #pool, short, stayed
end

-- WHAT THE DIAL ON THE TABLE READS. STATE.dial has survived a reload
-- since onSave was written on 2026-12-23, and the battle STILL has to
-- believe the disc: a player who turns it by hand is a turn the script
-- never hears about, so the disc is the authority whether or not the
-- number is saved. This said "there is no onSave in this script, so
-- STATE.dial is back to its table literal after a reload" - a true
-- premise under a conclusion that never needed it, which is why fixing
-- the premise changes nothing here. TTS answers getRotationValue off the disc's own
-- RotationValues, so it has an answer only for a disc something
-- turned BY VALUE - every caller here does that now, and the test
-- stub reads those same RotationValues out of the built save.
--
-- AND A DISC NOTHING HAS TURNED ANSWERS 0, NOT nil. This said "a
-- dial nothing has turned has no value in either, which is what the
-- nil is for" until 2026-12-07, and it was wrong about the real
-- table: nil is what the STUB answered, and the two were never the
-- same. 0 is also a true Health, so there is nothing this function
-- can do to tell them apart - it returns the 0, and startBattle is
-- where a 0 is refused, because the battle is the one caller that
-- cannot be opening on one.
function dialRead()
  local d = marker('Dial')
  if not d then return nil end
  local ok, v = pcall(function() return d.getRotationValue() end)
  v = ok and tonumber(v) or nil
  if v and v >= 0 and v <= DIAL_MAX then return math.floor(v) end
  return nil
end

function startBattle()
  -- THE DIAL IS WHAT THE DIAL READS, not what the rulebook's 12 says.
  -- The dial carries the PROTOTYRANT's Health, and one Experiment in
  -- the deck writes to it: Degraded Tissue Study, number 19, "If
  -- successful, raise the Prototyrant's Health by 2." The raise
  -- is earned in the lab and is meant to be spent in the battle;
  -- simulation/batrev.py and playtest/dist/bat_rules.js both carry it,
  -- and a battle that reset the dial to 12 would throw it away. Jon
  -- lost one to exactly that on 2026-11-17, when the dial was the
  -- Tyrant's Health and this line reset it.
  --
  -- SO THE BATTLE REPORTS THE DIAL RATHER THAN CORRECTING IT. A
  -- number that is wrong because somebody leaned on the dial is
  -- visible in the chat now instead of being silently fixed, which is
  -- the right way round: the script cannot tell a wrong number from
  -- an earned one, and only one of the two is common.
  --
  -- A ZERO IS NOT AN ANSWER. STATE.dial starts at 0 and comes back as
  -- 0 after a reload, and a battle announcing a Prototyrant at 0
  -- Health is worse than one that resets; both fallbacks are for that.
  --
  -- THE ROUNDS ARE ON NO OBJECT AT ALL. They were on the plate beside
  -- the dial for a day; the plate is the dial's own face as of
  -- 2026-11-22, so the count is the players' and this only announces
  -- how many they get.
  local PROTO_HP = BAT_PROTO_HP
  local rounds = BAT_DIFF[STATE.difficulty][2]
  -- ...AND 0 IS TRUTHY IN LUA, which is what made the two fallbacks
  -- below unreachable on 2026-12-07. dialRead admits 0 - it is a
  -- real Health mid-battle - and a real TTS disc that carries no
  -- rotation value answers 0 rather than nil, so `dialRead() or ...`
  -- took the 0 and neither fallback ever ran. The call above is
  -- fixed so the disc always carries its value; this is the
  -- backstop, and it is narrow on purpose. NO BATTLE OPENS ON 0:
  -- the Rats have already lost at 0, so nobody presses this button
  -- there, and a 0 arriving here is a disc with nothing on it.
  -- dialRead itself is left alone, because 0 IS the answer once the
  -- battle is running and the plate is counting down to it.
  local read = dialRead()
  if read == 0 then read = nil end
  local hp = read or (((STATE.dial or 0) > 0) and STATE.dial)
             or PROTO_HP
  local spliced, grafts = 0, 0
  local tyrant, swept, short, stayed = 0, 0, {}, 0
  local ratsOut = 0
  -- READ FIRST, BEFORE ANYTHING FILES A RAT. Two steps below put all
  -- four cards in the bag, and once they are in there is nothing left
  -- to read the composition off.
  local face = nil
  step(function() face = batProtoFace(batRatSides()) end)
  step(function() clearBoxes(batBattleBoxes()) end)
  -- THE RATS LEAVE THE TABLE, WHICH THIS BUTTON HAS SAID SINCE THE
  -- HERO SHIPPED AND NEVER DID. rules/bat.html: "THE LAB RATS LEAVE
  -- THE TABLE: the Prototyrant fights alone, there is no active Rat,
  -- the Recovery die is not used, and Rat abilities are silent." The
  -- four cards stayed on ROW_CHAR anyway, so the table went on showing
  -- four Rats whose abilities are silent and a Recovery die that is
  -- not used. Jon's call, 2026-12-08.
  --
  -- BY NAME AND NOT BY PLACE. The Rat slots are the places batBoxes
  -- draws no box for, and a Rat card is LANDSCAPE, so a clearBoxes box
  -- sized for the portrait cards would miss its corners. deckLabel
  -- answers for a card as well as a deck, so this files a Rat wherever
  -- it ended up.
  --
  -- THE DICE ARE NOT TOUCHED. "Combine all dice from the four Rats into
  -- two piles (available dice and exhausted dice)" - the battle pools
  -- them, so the cards go and the dice stay exactly where the next step
  -- wants them.

  step(function()
    for _, o in ipairs(getAllObjects()) do
      if isGameCard(o) and packable(o)
          and deckLabel(o.getName()) == 'Lab Rats (A / B)' then
        o.setLock(false)
        putHome(o)
        ratsOut = ratsOut + 1
      end
    end
  end)
  -- AND THE SYSTEMS PAIR TAKES THE SLOT THE FIRST RAT LEFT, Jon's
  -- call, 2026-12-08: the card the whole battle is played off was in
  -- the bag, and "nothing shows up" is what that looks like at the
  -- table.
  --
  -- BOTH CARDS COME OUT, because the script cannot pick. Which face is
  -- in play is read off the sides the four Rats were set to in the lab
  -- - Rummage and Fidget choose the card, Whiz and Mottle the side -
  -- and nothing ever saw those chosen. So the pair is dealt face up
  -- and the player takes the one those sides call for, which is what
  -- the message below has always asked of them. It is dealt AFTER the
  -- Rats are filed, or it would be a card in a Rat slot at the moment
  -- the Rat slots are being emptied.
  local kept = nil
  step(function()
    local pos = {batRatX(1), 3, batRatZ(1)}
    -- UNREADABLE GOES TO THE OLD BEHAVIOUR: the pair, face up, in the
    -- slot, and the message below says the script could not read the
    -- Rats. Readable takes the deck to OFF first, so the card that is
    -- going back to the bag is never in the slot at all.
    local d = deckOut('Prototyrant Systems (A / B)',
                      face and OFF or pos, FACEUP)
    if not d then
      say('No Prototyrant Systems cards in the BAT box.')
      return
    end
    if not face then return end
    if count(d) < 2 then
      -- One card in the box is not a pair to choose from. Put what
      -- there is where the pair would have gone and leave it alone.
      d.setPosition(pos)
      return
    end
    local want = (CARD_NAME['Prototyrant Systems (A / B)']
                  or 'Prototyrant Systems card') .. ' ' .. face.card
    for _, e in ipairs(d.getObjects()) do
      if e.nickname == want then
        kept = d.takeObject({guid = e.guid, position = pos, smooth = false,
                             rotation = face.side == 'B' and FACEDOWN
                                        or FACEUP})
        break
      end
    end
    if not kept then say('No ' .. want .. ' in the BAT box.') end
  end)
  step(function()
    -- AND THE OTHER ONE GOES BACK, BY GUID. Taking the second-to-last
    -- card out of a deck DESTROYS it: TTS respawns the survivor as a
    -- loose card, and the handle deckOut returned is dead. So this does
    -- not touch that handle - it sweeps for anything of this deck that
    -- is not the card just dealt, which files the survivor whether TTS
    -- has turned it into a card yet or not.
    if not kept then return end
    local gid = kept.getGUID()
    for _, o in ipairs(getAllObjects()) do
      if isGameCard(o) and packable(o) and o.getGUID() ~= gid
          and deckLabel(o.getName()) == 'Prototyrant Systems (A / B)' then
        o.setLock(false)
        putHome(o)
      end
    end
  end)
  step(function()
    -- "Shuffle the 7 Tyrant Attack cards face-down and leave them that
    -- way. The Attack discard starts empty, so the Rats' first attack
    -- has no commit color."
    --
    -- NOTHING IS TURNED OVER. One card was flipped here to seed the
    -- first commit colour, which also showed the table one of the
    -- seven bad things waiting for it; Jon, 2026-11-17, would rather
    -- have the free first attack than hand over the preview. The deck
    -- keeps all 7 - the flipped card was never shuffled back in - so
    -- this is one more card in the deck as well as one less thing
    -- known about it, and the discard space fills on the Tyrant's
    -- first attack like any other round.
    local d = deckOut('Tyrant Attacks',
                      {batRightX(BAT_ATTACK_DECK), 3, batRowZ(2)})
    if not d then say('No Tyrant Attacks in the BAT box.') return end
    d.shuffle()
    -- ONE CARD IS TURNED UP, 2026-12-16. "Reveal an Attack card, but do
    -- not apply the effect (the card is there for the Commit Color)."
    -- Until that day the deck was shuffled and left alone, because the
    -- discard started empty and the Rats' first attack honoured no
    -- colour; the book now seeds the colour instead, which is what
    -- batrev has always done - startBattle reads attack_color off the
    -- top card - so this step is the TABLE catching up with the model
    -- and not a new rule in the mod.
    --   BAT_ATTACK_UP already had a box drawn for it and nothing had
    -- ever been put in it. This is that slot's first occupant: the
    -- Attack discard, whose top card is the commit colour all game.
    --   THE EFFECT IS NOT APPLIED and the script could not apply it
    -- anyway - it deals and counts, it never resolves a card - but the
    -- message says so, because a player who sees an Attack card face up
    -- at setup will reasonably assume the Tyrant has just attacked.
    d.takeObject({position = {batRightX(BAT_ATTACK_UP), 3, batRowZ(2)},
                  rotation = FACEUP, smooth = false})
  end)

  step(function() spliced = shuffleSplices() end)
  -- "SHUFFLE YOUR GRAFTS INTO THE PROTOTYRANT'S OWN FACE-DOWN PILE."
  -- The grafts were laid face-up as they were won and the battle
  -- reveals two a round off a face-down pile, so this is the turn as
  -- well as the shuffle. Nothing did it before 2026-11-21; the battle
  -- message said "the Rats keep their own Upgrades", which was the
  -- printed game's rule and not this one's.
  step(function() grafts = shuffleGrafts() end)
  step(function()
    -- THE DIAL IS THE PROTOTYRANT'S HEALTH, and the battle is where it
    -- starts mattering: "Start the Prototyrant's Health at 12... All
    -- four Rats share it - damage nothing absorbs comes off this one
    -- number, and at 0 the Rats lose." Turned to what it already
    -- reads, so an
    -- Experiment that raised it keeps the raise; see the header.
    --
    -- THERE IS NO HEALTH TRACK CARD ANY MORE. It came out here, face-up
    -- and locked, with the Health die standing on one of fifteen
    -- printed spaces - and the dial beside it carried the round count,
    -- so the table had a card, a die and a disc between two numbers.
    -- Jon's call, 2026-11-21: the dial is the Health. The card, its
    -- lock, its park fallback and the die that stood on it all went
    -- with it, and on 2026-11-22 the round count went too.
    -- BY VALUE; see the same call in setupBAT, 2026-12-07.
    setMarker('Dial', BAT_CHIP_X, BAT_CHIP_Z, hp)
    STATE.dial = hp
    -- AND THE PLATE SHOWS IT. readoutOut takes no number: it reads
    -- STATE.dial, which the line above has just set.
    readoutOut()
  end)
  step(function()
    -- AND THE DICE, which were six lines of instructions until now.
    tyrant, swept, short, stayed = batBattleDice()
  end)
  step(function()
    -- AND THE TWO DICE THE RATS LEFT BEHIND UP THERE. Both stood on a
    -- Lab Rat all through the lab, and the Rats are off the table two
    -- steps above this one, so neither has anything under it any more.
    -- Jon's call, 2026-12-09.
    --
    -- THE RECOVERY DIE IS NOT USED IN THE BATTLE - rules/bat.html says
    -- so in as many words - so it comes down to the third seat in the
    -- spare row beside the exhausted corner, where Health and Strategy
    -- have been sitting with no job since setup. No value is set: it
    -- was a marker and it is now a spare, and a die turned to a number
    -- would be claiming to track something.
    setMarker('Recovery', batStatX(3), BAT_STAT_Z)
    -- AND RED COMES DOWN TO THE POOL, to the seat at the right-hand
    -- end of the tray. It is still not one of the pool dice; see
    -- batRedPoolX. Not ONTO anything - the tray is felt.
    setMarker('Red', batRedPoolX(), batRedPoolZ())
  end)
  step(function()
    -- WHAT IT READ, IN WORDS, so the table can check the script instead
    -- of trusting it. A wrong pick is otherwise invisible: every face is
    -- a legal-looking card and the battle plays to the end on it.
    local sysline
    if face then
      sysline = ' YOUR PROTOTYRANT SYSTEMS CARD IS ' .. face.name:upper() ..
                ', dealt ' .. (face.side == 'B' and 'face down (side B)'
                               or 'face up (side A)') ..
                ' in the slot the first Rat left. Read off the sides you' ..
                ' set in the lab: Rummage and Fidget ' .. face.pair1 ..
                ', Whiz and Mottle ' .. face.pair2 .. '. The other card' ..
                ' is back in the bag -- check this against your own' ..
                ' table before you start, and swap them by hand if it' ..
                ' read you wrong. Its face is the only printed ability' ..
                ' in the battle.'
    else
      sysline = ' BOTH PROTOTYRANT SYSTEMS CARDS are dealt face up in' ..
                ' the slot the first Rat left, because the four Lab Rat' ..
                ' cards could not all be read -- so the script will not' ..
                ' guess. Take the one the sides they were set to in the' ..
                ' lab call for: Rummage and Fidget choose the card, Whiz' ..
                ' and Mottle the side, matching sides Same and mixed' ..
                ' Split. Put the other back in the bag. Its face is the' ..
                ' only printed ability in the battle.'
    end
    say('TYRANT BATTLE. ' .. rounds .. ' ROUNDS.' ..
        ' Nothing on the table counts them, so keep the count yourselves.' ..
        ' The dial and the plate beside it are both the PROTOTYRANT\'s' ..
        ' Health, at ' .. hp .. '.' ..
        (hp ~= PROTO_HP
          and (' CARRIED, NOT RESET: the rulebook starts it at ' ..
               PROTO_HP .. ' and the dial reads ' .. hp .. '. An' ..
               ' Experiment can raise it, so this is kept -- turn it' ..
               ' back if nothing should have moved it.')
          or '') ..
        ' The Experiment deck, the card it had turned over and its' ..
        ' discard are back in the box; nothing else is. The 7 Tyrant' ..
        ' Attacks are shuffled face-down on the middle row and stay' ..
        ' that way -- nothing is turned over, so the first Rat attack' ..
        ' has no commit colour and the Tyrant sets one when it' ..
        ' attacks.' ..
        ' THE WALL IS ' .. spliced .. ' SPLICES on the old Tyrant\'s' ..
        ' pile at the right: its undrawn carcass, everything it' ..
        ' retained, and whatever it was showing when the Wake-Up' ..
        ' turned, shuffled together face-down. Turn its top card up' ..
        ' into the wide space beside it, one at a time.' ..
        ' YOUR PROTOTYRANT HOLDS ' .. grafts .. ' GRAFTS, shuffled' ..
        ' face-down on its own pile at the left. Reveal TWO a round' ..
        ' into the space beside it: use and expose one and set the' ..
        ' other aside in the same space, where nothing can destroy it' ..
        ' until the pile is next shuffled.' ..
        ' ' .. tyrant .. ' dice are in the old Tyrant\'s tray -- 2' ..
        ' Purple, 2 Blue, 1 Green and 1 Yellow out of the Rats own' ..
        ' supply, which it draws from fresh every round and which' ..
        ' never exhaust. ' .. swept .. ' dice are swept into the' ..
        ' shared pool in the tray under your own cards, from the' ..
        ' Rats blocks and the exhausted corner alike: available stay' ..
        ' available, exhausted stay exhausted, then recover 4.' ..
        (stayed > 0 and (' ' .. stayed .. ' left where they were, as' ..
                         ' banished: in the banished space or on the' ..
                         ' Rat each was borrowed from.') or '') ..
        (#short > 0
          and (' SHORT ' .. table.concat(short, ', ') .. ': banished' ..
               ' out of the game altogether, so the Tyrant goes without' ..
               ' and draws from a smaller bag.')
          or '') ..
        ' Banished dice stay gone, and Red is NOT ONE OF THE POOL' ..
        ' DICE: it has a seat of its own at the right-hand end of the' ..
        ' pool tray, counts toward the exposed graft\'s cap, and' ..
        ' exhausts like any other committed die -- back to that seat,' ..
        ' with no holder and no hand-off. Either use the exposed' ..
        ' graft\'s effect or commit Red -- not both.' ..
        ' THE LAB RATS LEAVE THE TABLE: the Prototyrant fights alone,' ..
        ' there is no active Rat, the Recovery die is not used, and Rat' ..
        ' abilities are silent. Their ' .. ratsOut .. ' cards have' ..
        ' been put away, their colour dice are in the pool, and the' ..
        ' Recovery die is down in the spare row beside the exhausted' ..
        ' corner with Health and Strategy, where none of the three has' ..
        ' a job.' ..
        sysline ..
        ' The' ..
        ' dice cap is never below 4 whatever the exposed graft\'s Value,' ..
        ' and a recovery pass recovers 3. A Splice never chips:' ..
        ' meet its printed Value in ONE attack or the whole attack' ..
        ' bounces, and nothing carries over to the next one. Step the' ..
        ' plate down one per round; at 0 with a Splice still standing' ..
        ' the Rats lose, and so they do if the dial reaches 0.')
  end)
  run()
end

-- ---------------------------------------------------------------- AoS
-- THE FINALE IS THE THREE ASSEMBLIES YOU BUILT, turned over. Reached by
-- building the third, or by the end of round three - and reaching the end
-- of round three without three built is a loss, which is why this button
-- does not check: a player who presses it has built them.
--
-- WHAT THIS BUTTON CANNOT DO is pick the three up. They are on the table
-- with Programs installed on them, and which three are built is a fact
-- about the cards rather than about STATE - the script never saw an
-- install happen. So the turning over, the randomizing and the concealing
-- are by hand, said in chat, the way the rest of this mod says the steps
-- it cannot take. The one thing it can do is clear the construction away.
--
-- THE LIMITATIONS STAY. A stage is run by the ordinary rule - "Reveal
-- exactly 1 Limitation per stage" - so the Limitation deck and the card
-- it has revealed are still in play. The element mats, the Backdoor
-- Routines and whatever a tier laid face-up all stay too.
-- AND WHAT THE ATTRITION FINALE CLEARS ON TOP OF THAT: the four element
-- mats. THE ROW IS THE REASON. This table has exactly three rows -
-- ROW1 the decks, ROW2 the five Assembly spaces, ROW3 the mats - and
-- the felt measures 36.1 deep, so at the 10.3 pitch a fourth row would
-- hang off the bottom edge. The attrition finale needs a row of FIVE
-- cards that never leave the table, and the book says in as many words
-- "Keep the machine. Your Assemblies stay on the table", so ROW2 is
-- spoken for. ROW3 is the only row construction is genuinely finished
-- with: nothing in this finale funds a Program, which is all an element
-- mat is for.
--
-- IT WAS NOT CLEARED UNTIL 2026-12-27, and the row was dealt anyway, at
-- aosMid(k, 5) against mats at aosMid(k, 4) - so the five threats came
-- down INTERLEAVED with the four mats, alternating across one row,
-- -11.72 / -8.79 / -5.86 / -2.93 and so on. Every assertion passed:
-- the cards were in the right order, at the right spacing, on the right
-- z. Nothing in this repository compares where one setup puts a card
-- against where an EARLIER setup already put one.
function aosAttritionBoxes()
  local out = aosAdvancedBoxes()
  for k = 1, AOS_MATS do
    table.insert(out, {x = aosMid(k, AOS_MATS), z = AOS_ROW3,
                       hw = AOS_BOX_HW, hd = AOS_BOX_HD})
  end
  return out
end

function aosAdvancedBoxes()
  local out = {}
  local function box(x, z)
    table.insert(out, {x = x, z = z, hw = AOS_BOX_HW, hd = AOS_BOX_HD})
  end
  box(aosCol(AOS_PROGRAMS), AOS_ROW1)    -- whatever is left of the deck
  box(aosCol(AOS_PROGRAM), AOS_ROW1)     -- the Program it last revealed
  box(AOS_DISCARD_X, AOS_DISCARD_Z)      -- and the pile they go to
  box(AOS_TECH_X, AOS_ROW3)              -- Programs set aside for good
  return out
end

function startAdvanced()
  step(function() clearBoxes(aosAdvancedBoxes()) end)
  step(function()
    say('THE FINALE. What is left of the Program deck, the Program it' ..
        ' last revealed and both piles are back in the box. Your three' ..
        ' built Assemblies stay where they are, and the unbuilt ones go' ..
        ' back in the box now.' ..
        '\n\nBY HAND, because the table knows which Assemblies you' ..
        ' built and this script does not: turn the three over, shuffle' ..
        ' them face down WITHOUT looking at the Targets, lay them in a' ..
        ' row, and reveal one at a time. Numbering them 1-2-3 and' ..
        ' shuffling the numbers works just as well.' ..
        '\n\nThe three backs are three STAGES of ONE Advanced Program.' ..
        ' Each stage is one Program for Limitation, Strategy and' ..
        ' Recovery: reveal exactly 1 Limitation per stage and Recover' ..
        ' between stages, and once more before the first. Every element' ..
        ' carries a required colour, and a colour you cannot supply' ..
        ' costs 1 Health AND fails every element in that stage.' ..
        '\n\nWIN with AT MOST ONE failed element across all three' ..
        ' stages and at least 1 Health. The second failed element is a' ..
        ' Catastrophic Failure on that one Program and loses the game' ..
        ' outright -- so exhausting 2 misses, which only ever bought off' ..
        ' Health, saves nothing here.')
  end)
  run()
end

-- -------------------------------------------- AoS, the attrition finale
-- THE ATTRITION FINALE, DEALT. It was the one button in this mod that set
-- up something rules/aos.html did not describe; since 2026-12-27 that book
-- IS its book, which is what the rewrite was for.
-- rules/AoS_FINALE_ATTRITION_V2.md is the design and
-- generator/build_aosfinale.py renders the cards.
--
-- IT REPLACED startDraftFinale ON 2026-12-26, Jon's call: "get rid of
-- all the old stuff." The AoSD kit's missions, Overheat cards, standing
-- threats, payload and reference deck are gone from the tree.
--
-- WHY A SECOND BUTTON RATHER THAN A CHANGE TO THE FIRST. The shipped
-- finale runs the three Assembly backs as three STAGES, and every
-- published AoS figure was measured through a Program mix calibrated for
-- it. This one replaces the stages with missions, a threat row and a
-- payload stack. Two buttons, ONE STATE.finale: press either and both
-- leave the panel, because two finales on one table is the thing the
-- panel exists to prevent.
--
-- AND IT DEALS THE ASSEMBLIES, which the draft kit did not have to. That
-- kit resolved the Assembly BACKS, so the trio you flipped was the trio
-- already printed and nothing needed swapping. These Assemblies are
-- single-sided: the Build front is the shipped front SLOT FOR SLOT - so
-- construction is unchanged and a swap is lossless - and the finale
-- effect is printed where the advanced back used to be. The player trades
-- their three built Assemblies for the matching cards and leaves the
-- Programs where they are.
--
-- WHAT IT CANNOT DO is set the rung. How many threats start Imminent and
-- how many missions the run demands are the player's choice of
-- difficulty, which no part of the table records, so the row goes down
-- ALL FIVE APPROACHING and the Mission deck goes down WHOLE and face
-- down, and the chat says what to cut each to. Dealing a guess would be
-- worse: a row one card short is a clock that never runs out, and
-- nothing on the table would say so.
function startAttritionFinale()
  step(function() clearBoxes(aosAttritionBoxes()) end)
  step(function()
    -- ON THE SPACE THE PROGRAM DECK LEFT, and the revealed mission goes
    -- on the space the revealed Program left - aosCol(AOS_PROGRAM),
    -- deliberately empty here. The Limitation deck stays where it is:
    -- this finale does not reveal one, but the construction phase it
    -- follows is unchanged and the deck is not the finale's to clear.
    local missions = deckOut('Attrition Missions',
                             {aosCol(AOS_PROGRAMS), 3, AOS_ROW1}, FACEDOWN)
    if missions then
      missions.shuffle()
    else
      say('No Attrition Missions in the AoS box. This save was built' ..
          ' before the attrition finale - rebuild the mod and load it.')
    end
  end)
  step(function()
    -- THE PAYLOAD STACK, FACE UP AND NOT LOCKED. The player DISCARDS the
    -- top card every time the row fills, so locking it would make the
    -- finale unplayable - the lock the element mats want is right for a
    -- board and wrong for a deck.
    --   FACE UP because the number on the top card is the margin, and the
    -- height of the stack says the same thing. That redundancy is the
    -- whole reason it is a stack rather than a track with a token, and it
    -- is why this kit asks for no marker.
    deckOut('Attrition Payload', {AOSF_PAYLOAD_X, 3, AOSF_PAYLOAD_Z},
            FACEUP)
  end)
  step(function()
    -- THE ROW, LAID OUT AND NOT STACKED. These five cards are the whole
    -- clock and they never leave the table, so they go down as a row that
    -- is read LEFT TO RIGHT - lineUp() takes them BY NAME, which matters
    -- here more than anywhere else in this file: the rule names the
    -- RIGHTMOST Approaching card, so a row dealt in whatever order
    -- takeObject felt like would be a different game.
    --
    -- FACE UP, and that is not tidiness. The deck is back='unique' in
    -- tts/decks.py: the back IS a game face - Imminent - so a row dealt
    -- face down would show the state the finale ENDS in and hide the one
    -- it starts in. Approaching is the duplex front.
    --
    -- ON ROW3, WHICH THE STEP ABOVE EMPTIED. The four element mats live
    -- here all through construction and do nothing in this finale, so
    -- they go back in the box and the row of five takes the whole width.
    --
    -- ALL FIVE APPROACHING, which is no rung at all: Easy starts 4 and
    -- Nobulous 1. The player turns the others over - not because the
    -- script cannot see the rung, which it can and which the chat now
    -- names, but because WHICH of the five start Imminent is a choice
    -- the book does not make for you.
    local threats = deckOut('Attrition Threats',
                            {aosThreatX(1), 3, AOSF_THREAT_Z}, FACEUP)
    lineUp(threats, AOSF_THREATS, aosThreatX(1), AOSF_THREAT_Z,
           FACEUP, AOS_COL)
  end)
  -- THERE IS NO SWAP STACK, SINCE 2026-12-27, and no step where one was.
  -- This finale dealt nine Assemblies face up for three days and told the
  -- player to trade their three built cards for the matching ones by hand,
  -- because the shipped Assemblies were double-sided and the finale
  -- effects were on cards construction had never seen.
  --   SETUP DEALS THESE CARDS NOW. Jon's call: "the one-sided assembly
  -- cards are the cards that should be used during the construction
  -- phase... the old double-sided cards are not of use for anything
  -- anymore." The effect is printed on the face a Program is installed
  -- onto, so it is readable all through the build - which is the point of
  -- it, since which effect you are working towards is now part of choosing
  -- where a Program goes - and the finale has nothing to hand over.
  --   WHICH ALSO RETIRES THE ONE THING THIS BUTTON COULD NOT DO. The swap
  -- was by hand because the script never saw an install and does not know
  -- which three Assemblies are built or which Programs sit on which; a
  -- trade it cannot perform is a trade that should not need performing.
  step(function()
    say('THE FINALE, as rules/aos.html describes it. What' ..
        ' is left of the Program deck and both piles are back in the' ..
        ' box, AND SO ARE THE FOUR ELEMENT MATS: nothing in this finale' ..
        ' funds a Program, and the threat row needs their row. If you' ..
        ' had parked a built Assembly on one, take it back out of the' ..
        ' AoS bag. The book in the corner is the one to play from.' ..
        '\n\nYOUR THREE BUILT ASSEMBLIES ARE READY AS THEY STAND. Each' ..
        ' one already prints its FINALE EFFECT under the Build slots --' ..
        ' usable once, after completing a mission with a Program from' ..
        ' that Assembly. Leave every installed Program where it is,' ..
        ' Regulated or Overheated. The unbuilt ones go back in the box.' ..
        '\n\nSET THE RUNG. The row is dealt ALL FIVE APPROACHING: on ' ..
        STATE.difficulty .. ' turn ' .. (5 - AOSF_RUNG[STATE.difficulty][1]) ..
        ' of them to Imminent, leaving ' .. AOSF_RUNG[STATE.difficulty][1] ..
        ' Approaching. Then CUT THE MISSION DECK, face down and without' ..
        ' looking, to ' .. AOSF_RUNG[STATE.difficulty][2] ..
        ' cards, and reveal the top one.' ..
        '\n\nTake all 17 dice as your pool. REC and STR are whatever' ..
        ' construction left them. Health is whatever you arrived with,' ..
        ' raised to 3 if it is lower.')
  end)
  step(function()
    say('THE TURN. Commit to the THREAT ROW or to the MISSION, never' ..
        ' both. Roll, re-rolling up to your STR. Threat: every 3' ..
        ' successes turns one Imminent card back to Approaching, and' ..
        ' leftovers are lost. Mission: spend one Program if you like --' ..
        ' Regulated 3 successes then flip it, Overheated 2 then remove' ..
        ' it -- and roll dice for the rest of the Target.' ..
        '\n\nThen EXHAUST every die you committed, hit or miss;' ..
        ' RECOVER dice equal to your REC; and ADVANCE -- the rightmost' ..
        ' Approaching card turns to Imminent. When all five show' ..
        ' Imminent, discard the top Payload card and reset the row with' ..
        ' ONE FEWER Approaching than last time, floor of 1.' ..
        '\n\nWIN by completing every mission the rung demanded. LOSE if' ..
        ' an advance finds no Payload card to discard, or if Health' ..
        ' reaches 0 -- a failed mission costs 1. AN EMPTY POOL IS NOT A' ..
        ' LOSS: you may commit nothing and simply pass the turn.' ..
        '\n\nNOTHING IN THIS FINALE HAS BEEN MEASURED -- no model' ..
        ' carries it at all, so the four difficulties are typed rather' ..
        ' than placed. rules/AoS_FINALE_ATTRITION_V2.md says what is' ..
        ' open; REC is the number that decides everything.')
  end)
  run()
end

-- WHICH SLOT EACH FORMAT'S STACK SITS IN, left to right along the top
-- row. It is an order and not a set: startMasterAdept walks it with ipairs
-- and the index IS the slot, so reordering this line moves the stacks.
NAPM_ORDER = {'Written', 'Practical', 'Demonstration'}

-- WHICH OF THE TWO MASTER ADEPT CARDS A RUNG IS ON, AND WHICH WAY UP.
-- build_napmaster.adept_sides() renders fronts [Easy, Hard] against backs
-- [Standard, Nobulous], so card 1 is the gentle half and card 2 the hard
-- half, and a rung's FACE is which side of its card is up. These two
-- tables are the only place that pairing is written on this side of the
-- repository; check_app_sync.py holds them against the generator, because
-- a face that is off by one deals a player somebody else's difficulty and
-- every count on the table still reads right.
NAPM_ADEPT_CARD = {Easy = 1, Standard = 1, Hard = 2, Nobulous = 2}
NAPM_ADEPT_FACE = {Easy = FACEUP, Standard = FACEDOWN,
                   Hard = FACEUP, Nobulous = FACEDOWN}

-- THE MASTER ADEPT DRAFT FINALE, 2026-12-28. Three stacks of three, one
-- per FORMAT, with all four subjects among the nine, and the top card of
-- each turned face up.
--
-- IT REUSES THE THREE TIME SLOT SPACES, which is Jon's own layout decision
-- of 2026-11-30 for the shipped exam: "one exam is dealt into the first
-- Assignment space of each row, so Morning, Afternoon and Evening are what
-- say which exam is which". A stack of three sits where a single card did.
-- That is why this finale paints no new boxes and needs no change to
-- make_template.py - a space construction already reaches is a space the
-- felt already shows.
--
-- THE STACKS ARE BUILT BY GUID, not by taking from the top. takeObject
-- with no guid takes whatever card is uppermost, which is fine when a deal
-- does not care which card goes where and useless here: each stack must
-- hold one named format. The nicknames come from NAPM_FORMATS, which
-- build_mod.py reads out of build_napmaster.py rather than letting this
-- file type them - Engineering runs Written / Practical / Demonstration
-- where the other three subjects run Written / Demonstration / Practical,
-- so a table typed here would be wrong on two cards and every count would
-- still be right.
-- WHAT THIS FINALE SWEEPS: everything the exam sweeps, AND the three Time
-- Slot cards. The exam keeps them out - Jon's call of 2026-11-30, so that
-- Morning, Afternoon and Evening say which exam is which - and this ending
-- puts them away, HIS CALL OF 2026-12-29, asked directly.
--
-- THE TWO ENDINGS DIFFER BECAUSE THE DEAL DOES. The exam puts one card in
-- each of the three rows, so each Time Slot card labels a paper; this
-- finale puts the Master Adept and all three stacks in ONE row, so
-- Afternoon and Evening would head rows with nothing beside them. A card
-- that labelled something during the apprenticeship and labels nothing
-- during the examination is clutter, and the apprenticeship is over.
--
-- IT WAS GEOMETRY BEFORE IT WAS A DECISION, and that is the only reason
-- this comment is long. Until 2026-12-29 the row started at ASSIGN_X - the
-- Time Slot column itself - so the stacks ran straight over the cards
-- heading it; leaving them in is what the table looked like on 2026-12-28
-- and the report was that the finale does not work. Moving the row one
-- space right onto the four painted Assignment spaces took that collision
-- away and left the sweep standing on a dead reason. Asked, Jon kept it.
-- So it is the same three boxes it always was, resting on something that
-- cannot expire.
--
-- clearBoxes ALREADY HANDLES THE LOCK. The Time Slots are locked when
-- they are dealt and a locked card cannot go in a bag, which that
-- function has known since it was written.
function napMasterBoxes()
  local out = napExamBoxes()
  local hw, hd = CARD_L / 2 - 0.15, CARD_W / 2 - 0.15
  for r = 1, NAP_ROWS do
    table.insert(out, {x = ASSIGN_X, z = napRowZ(r), hw = hw, hd = hd})
  end
  return out
end

-- THE TOP ROW, SLOT BY SLOT, AND THEY ARE THE PAINTED SPACES SINCE
-- 2026-12-29. Slot 0 holds the Master Adept reference and slots 1 to 3
-- the three stacks, and all four sit on Assignment spaces now: the row
-- fills spaces 1 to 4 and the Time Slot column at ASSIGN_X is left
-- empty. Four cards against four painted spaces is an exact fit.
--
-- IT HAD THE REFERENCE ON BARE FELT. The card was dealt at ASSIGN_X
-- itself, the space the Time Slot card had just been swept out of -
-- which is not an Assignment space. napSnaps makes no snap there, and
-- the mat draws a box for every snap point NAP makes, so there was
-- nothing under it: the head of the row sat BESIDE the row while the
-- row's fourth painted space stood empty. A card arriving on unpainted
-- felt is the complaint this table has had before, which is why the AoS
-- threats and payload got spaces of their own on 2026-12-26.
--
-- AND THE TIME SLOT SWEEP IS NO LONGER FORCED BY THE GEOMETRY. It went
-- in because nine cards across one row ran straight through that
-- column; nothing of this finale reaches it now. napMasterBoxes still
-- clears it, which is a choice about what the table shows at the end of
-- the apprenticeship and no longer a collision.
function napMasterSlotX(k) return ASSIGN_X + (k + 1) * ASSIGN_PITCH end

function startMasterAdept()
  local exams, adept = nil, nil
  local pick, subjects, byName = nil, '', nil
  local spare, adeptKeep = nil, nil
  step(function() clearBoxes(napMasterBoxes()) end)
  step(function()
    exams = deckOut('Final Examinations', OFF, FACEDOWN)
    if not exams then
      say('No Final Examinations in the NAP box.')
      return
    end
    -- THREE OF EACH FORMAT, REDEALT UNTIL ALL FOUR SUBJECTS APPEAR. The
    -- book asks for that in as many words. A player could check it by eye;
    -- the script knows every card's subject, so a rule it can keep is a
    -- rule it should keep. The loop is bounded because an unbounded retry
    -- inside a step() would hang the table rather than report anything.
    -- A `while`, for no reason but that it is the idiom this file uses:
    -- the first form was the only repeat/until in lua.lua. It was NOT the
    -- bug, whatever a comment here claimed for an hour - test_setup.py
    -- embeds a real Lua through lupa, so both forms run.
    local tries = 0
    while tries < 100 do
      tries = tries + 1
      pick = {}
      local seen, n = {}, 0
      for _, f in ipairs(NAPM_ORDER) do
        local ids = {}
        for _, i in ipairs(NAPM_FORMATS[f]) do table.insert(ids, i) end
        table.remove(ids, math.random(#ids))
        pick[f] = ids
        for _, i in ipairs(ids) do seen[NAPM_SUBJECT[i]] = true end
      end
      for _s, _v in pairs(seen) do n = n + 1 end
      if n == 4 then
        local names = {}
        for _, f in ipairs(NAPM_ORDER) do
          local row = {}
          for _, i in ipairs(pick[f]) do table.insert(row, NAPM_SUBJECT[i]) end
          table.insert(names, f .. ': ' .. table.concat(row, ', '))
        end
        subjects = table.concat(names, ' | ')
        break
      end
    end
  end)
  -- ONE ROW OF THREE STACKS, in the top row's first three Assignment
  -- spaces. They were one stack per ROW until 2026-12-28, down the column
  -- the Time Slot cards head, which put the nine cards across three rows
  -- of a table whose own column was still out.
  --
  -- AND ONE STEP PER STACK, not one step for all nine. takeObject spawns
  -- asynchronously, and nine calls on one deck inside a single frame is
  -- far more than anything else in this file asks for - the shipped exam
  -- takes three. pump() leaves 8 frames between steps, so three takes a
  -- step gives each stack time to settle into a deck before the next one
  -- is pulled. This is the half of the 2026-12-28 report that the layout
  -- change does not explain on its own.
  for n = 1, #NAPM_ORDER do
    step(function()
      if not exams or not pick then return end
      local base = CARD_NAME['Final Examinations'] or 'Examination'
      if not byName then
        byName = {}
        for _, e in ipairs(exams.getObjects()) do
          byName[e.nickname] = e.guid
        end
      end
      local ids, x = pick[NAPM_ORDER[n]], napMasterSlotX(n)
      for k, i in ipairs(ids) do
        local guid = byName[base .. ' ' .. i]
        if guid then
          -- The LAST card of each stack lands face UP: it is the active
          -- examination, and the two beneath it are the ones you do not
          -- get to look at. They go down at rising heights so TTS merges
          -- them into one deck as they settle.
          exams.takeObject({guid = guid,
                            position = {x, 3 + (k - 1) * 0.4, napRowZ(1)},
                            rotation = (k == #ids) and FACEUP or FACEDOWN,
                            smooth = false})
        end
      end
    end)
  end
  step(function()
    -- WHAT IS LEFT IS THE THREE CARDS NOBODY DREW. They go home rather
    -- than staying on the felt beside the stacks, where a fourth pile
    -- reads as a fourth stack.
    if exams then putHome(exams) end
    -- THE EXAMINER HEADS THE ROW, in the space the top row's Time Slot
    -- card has just left: Jon's layout of 2026-12-28, "in the leftmost
    -- slot of the top row put the adept card and place the three exam
    -- stacks in the next three slots". It reads as one line - who is
    -- examining you, then the three papers in front of you.
    --
    -- ONE CARD, ONE SIDE, AND IT IS THE DIFFICULTY'S. The deck is two
    -- DOUBLE-SIDED cards covering the four rungs, so the card the player
    -- wants is a (card, face) pair and the other card is not theirs. A
    -- deck dealt whole would put two cards and three wrong rungs on the
    -- felt, which is `duplex-deck-faces` exactly: the back is a game
    -- face, so there is no state in which dealing the pile is right.
    adept = deckOut('Master Adept', OFF, FACEUP)
    if adept then
      local n, side = NAPM_ADEPT_CARD[STATE.difficulty] or 1,
                      NAPM_ADEPT_FACE[STATE.difficulty] or FACEUP
      local base = CARD_NAME['Master Adept'] or 'Adept Card'
      local want = nil
      -- EVERY CARD BY GUID, BECAUSE THE HANDLE WILL NOT SURVIVE. This
      -- deck is TWO cards, so taking one destroys it and respawns the
      -- other under that card's own GUID: `adept` is a corpse the moment
      -- the take lands, and the putHome that used to stand here filed
      -- nothing at all, silently, leaving the spare at OFF - dead centre
      -- of the near edge, which is where Jon saw it on 2026-12-29.
      -- cardIds/putRestHome is that fix generalised; see cardIds.
      spare = cardIds(adept)
      for _, c in ipairs(adept.getObjects() or {}) do
        if c.nickname == base .. ' ' .. n then want = c.guid end
      end
      -- AND THE ONE CARD THE PLAYER READS IS NAMED AS A KEEPER. It is
      -- dealt LOOSE into the top row rather than into a deck, so without
      -- this putRestHome finds it on the table and files it straight back
      -- into the box - which reads as a finale that deals no Adept card
      -- at all.
      adeptKeep = want
      local card = want and adept.takeObject({
        guid = want, position = {napMasterSlotX(0), 3, napRowZ(1)},
        rotation = side, smooth = false })
      if card then card.setRotation(side) end
    end
  end)
  step(function()
    -- AND THE OTHER CARD GOES HOME. It carries two rungs nobody is
    -- playing; left on the felt it reads as a component of this game,
    -- which it is not today. A third rung pair would need no edit:
    -- putRestHome files a surviving deck or a respawned card alike.
    putRestHome(spare, adeptKeep)
  end)
  step(function()
    say('THE FINAL EXAM -- DRAFT ENDING. The Time Slot cards are back in' ..
        ' the box: the day is over. The top row reads left to right -- the' ..
        ' Master Adept, who is setting this exam, then three stacks of' ..
        ' three, one per format. The top card of each stack is the active' ..
        ' paper; the two under it stay face down. The Master Adept card' ..
        ' shows YOUR difficulty: turn it a quarter turn after each' ..
        ' strategy roll, so the next Rotation number is at the top.' ..
        ' ' .. subjects .. '.' ..
        ' NOTHING HERE HAS BEEN SIMULATED: the shipped Final Exam is the' ..
        ' calibrated ending, and this one is a draft. Its rulebook is out' ..
        ' in the corner -- read it, because no Credit reduces a target any' ..
        ' more. BY HAND: discard unresolved Assignments and exhaust their' ..
        ' stored dice, then settle your Credit goal as usual.')
  end)
  -- AND run(), WITHOUT WHICH NONE OF THE ABOVE HAPPENS. step() does
  -- nothing but table.insert into QUEUE; run() is what starts the pump.
  -- Leaving it off dealt NOTHING, silently and with no error anywhere:
  -- the four steps sat in the queue, and because pump() is also what
  -- reports a step's error, a function that never pumps cannot even
  -- complain. The symptom was a finale button that set its flag, swapped
  -- the rulebook and left the table untouched, which reads exactly like
  -- a deal that was never written. Every other setup in this file ends
  -- with this line.
  run()
end

-- WHAT EACH GAME'S LAST BUTTON SAYS AND DOES. Below the functions,
-- because it holds references to them: a table built above them holds
-- three nils. The Imposter scenario has no entry - it IS the finale.
-- EACH ONE IS ITS GAME'S COLOUR, the same as the setup button that
-- dealt it: NAP's moved with its cards on 2026-12-09, and a finale
-- button left on the old purple beside a setup button on the new one
-- is two shades of one game on one mat.
FINALE = {
  -- NAP'S IS THE MASTER ADEPT SINCE 2026-12-28, and this is the AoS
  -- move of the day before, for the same reason. The Master Adept
  -- shipped that morning behind an `Ending` toggle on the bottom row,
  -- with the Final Exam armed by default; the report was that the
  -- finale does not work, and the table's own saved state said why -
  -- ending "Final Exam", napm false, finale true. The button had done
  -- exactly what it was told. A control three rows from the thing it
  -- governs, on the row that holds Pack up, is a control nobody finds,
  -- and the button went on reading `Start the Final Exam` whatever the
  -- toggle said, so even finding it taught you nothing. Jon's answer
  -- was to drop the choice: one ending, named on the button.
  --
  -- AND IT SAYS `Start the Final Exam` AGAIN SINCE 2026-12-28, which
  -- is not a revert. The toggle's button said that while dealing the
  -- shipped exam; this one says it because the ending IS the Final
  -- Exam and the Master Adept is the examiner who sets it - Jon's
  -- correction the same day. The label was briefly `Start the Master
  -- Adept`, which named the examiner and not the thing being started.
  --
  -- startExam IS REACHED BY NOTHING NOW AND IS KEPT, exactly as
  -- startAdvanced is kept below. It is the ending rules/nap.html
  -- describes, the one simulation/nap.py models, and the one
  -- nap.LEVELS and 64.7 / 50.2 / 41.2 / 21.3 were measured through -
  -- so it is the only NAP finale any figure in this repository is
  -- about. tts/test_setup.py calls it directly for that reason: an
  -- unreachable function with no test is one nobody can bring back.
  --
  -- AND THE PRICE IS THE ONE AoS PAID FOR THREE WEEKS: the table no
  -- longer plays what the shipped NAP rulebook describes. That gap is
  -- open deliberately and nap.html is NOT stale - the Master Adept is
  -- a draft with nothing modelling it, so rewriting the book around it
  -- would throw away the ladder without putting one back.
  NAP = {'Start the Final Exam', startMasterAdept, {0.29, 0.23, 0.42}},
  BAT = {'Start the Tyrant Battle', startBattle, {0.17, 0.37, 0.29}},
  -- AND AoS's IS THE ATTRITION ONE SINCE 2026-12-27. For three days
  -- this row carried TWO AoS buttons, because the attrition ending
  -- arrived as a draft kit beside the shipped one and both were offered.
  -- Jon: "There are two finale buttons." They are one again, and the one
  -- is the attrition finale - which is what "get rid of all the old
  -- stuff" meant for the panel as well as for the cards.
  --
  -- startAdvanced IS NOW REACHED BY NOTHING, and is kept anyway. It is
  -- the stages finale: the one simulation/aos.py models and the one the
  -- Program mixes were calibrated against. Deleting it would throw away
  -- the only ending in this repository that any measurement is about.
  --
  -- THE GAP IT USED TO NAME IS CLOSED AND A WORSE ONE IS OPEN. Until
  -- 2026-12-27 the price of keeping this button off was that the table
  -- did not play what the shipped rulebook said; aos.html describes the
  -- attrition finale now, so the table and the book agree. What no
  -- longer agrees is the LADDER: 66.3 / 49.8 / 38.2 / 24.3 was measured
  -- through the stages ending, which is now the ending nothing
  -- describes, and nothing models the one every game ends in.
  AoS = {'Start the Finale', startAttritionFinale, {0.48, 0.13, 0.21}},
}

-- ONCE. Pressing it twice would deal a second set of Final Exams onto
-- the first and put the Tyrant's Attack deck back through a shuffle it
-- has already had, so the button goes once it has been used and comes
-- back with the next setup.
function btnFinale()
  local f = FINALE[STATE.game]
  if not f or STATE.finale then return end
  STATE.finale = true
  -- THE BOOK FOLLOWS THE FLAG, and needs no second one. A `napm`
  -- field sat in STATE for one day, saying whether the draft NAP
  -- ending had been started, because the toggle meant the finale
  -- could be either. With one NAP ending, STATE.finale IS that
  -- answer: rulesWanted() reads it and swaps the corner to the
  -- Master Adept book. `draft` went the same way for AoS.
  --
  -- IT STILL HAS TO BE STATE, for the reason that field recorded:
  -- refreshPanel reloads the corner from rulesWanted() on EVERY
  -- call, so a difficulty click after the finale started would
  -- otherwise swap the book straight back to the shipped one, and
  -- the feature would work once and then undo itself.
  refreshPanel()
  f[2]()
end

-- ------------------------------------------------------------------ panel
-- THE TILE IS WIDE AND SHALLOW. ControlPanel.png is 1473x520 and the tile
-- is "Stretch": true, so the panel's local space is about x +/-2.6 by
-- z +/-1.0. Every row below lives inside that. The layout used to run from
-- z -4.3 to -0.6 in rows 0.9 apart, which put four of its five rows off
-- the top edge of the tile, hanging in the air.
-- WIDTH IS A HALF-EXTENT. A button's `width` and `height` are thousandths
-- of a local unit measured from its CENTRE, so width 1000 is two local
-- units across, not one. The first layout read them as full extents and
-- every button came out at twice its intended size: four setup buttons of
-- 1080 on a 1.15 pitch, which is 2.16 units of button in 1.15 units of
-- room. They overlapped in a row, and height 250 against a 0.40 row pitch
-- overlapped the rows as well.
--
-- So: half-width in local units = width / 1000, and the tile is 2.833 by
-- 1.0 (ControlPanel.png is 1473x520, stretched). One glyph is about
-- 0.00095 * font_size local units wide, which is what keeps a label inside
-- its own button. check_app_sync.py holds all three, and tts/test_setup.py
-- draws every panel state and fails on any two buttons that overlap.
PANEL_UNIT = 500          -- width units per local unit

function refreshPanel()
  -- THE BOOK ITSELF, NOT JUST ITS LABEL. The button has always named
  -- the game you set up, and clicking it loaded that game's PDF - so
  -- the corner showed whichever book was last CLICKED FOR, not the
  -- game on the table. Set up BAT after reading the NAP rules and the
  -- NAP rules stayed in the corner under a button reading "Rules: BAT",
  -- which is worse than no swap at all: the label says it is right.
  --
  -- showRules does nothing when the right book is already loaded, so
  -- this is one respawn on the setup that changes game and a no-op on
  -- every counter bump. No camera move - nobody asked to be flown to
  -- the corner because they pressed Set up.
  if STATE.game then showRules(rulesWanted())
  elseif RULES_OBJ then drawRulesButton(RULES_OBJ) end
  if not PANEL then return end
  PANEL.clearButtons()
  local y = 0.2
  local function btn(label, fn, x, z, w, col, fs)
    PANEL.createButton({click_function = fn, function_owner = self, label = label,
      position = {x, y, z}, width = w or 660, height = 150, font_size = fs or 92,
      color = col or {0.16, 0.15, 0.13}, font_color = {1, 1, 1}})
  end
  -- FIVE ROWS AT A 0.36 PITCH, which is what a half-height of 0.15 allows
  -- inside a tile that is 1.0 deep from its middle. The tile art already
  -- prints THE NOBULOUS SET, so no row repeats it.
  -- A BUTTON IS ITS GAME'S CARD COLOUR, gen.ACCENT at two decimals -
  -- #2c5f4a, #4a3b6b, #7b2235, #1f4e6b - because the row of four is
  -- how you tell the games apart before anything is on the table, and
  -- a button that is not the colour of the cards it deals is teaching
  -- the wrong thing. check_app_sync holds the four against the
  -- palette; decks.py's GAME_COLOR is the same four numbers for the
  -- boxes on the rail.
  --
  -- NAP MOVED WITH ITS CARDS ON 2026-12-09, off the brighter #6b3f8c.
  --
  -- AND THE IMPOSTER BUTTON IS NRJ'S BLUE, NOT ITS OWN CARDS' PURPLE,
  -- which is the one deliberate exception. Jon's call, same day: the
  -- Imposter scenario is the NRJ campaign's finale and ships in its
  -- supplement, and now that NAP prints the purple those cards carry,
  -- a purple Imposter button sat beside a purple NAP button reading
  -- as the same game.
  btn('Set up BAT', 'btnBAT', -3.43, -0.72, 660, {0.17, 0.37, 0.29})
  btn('Set up NAP', 'btnNAP', -1.15, -0.72, 660, {0.29, 0.23, 0.42})
  btn('Set up AoS', 'btnAoS', 1.15, -0.72, 660, {0.48, 0.13, 0.21})
  btn('Imposter', 'btnIMP', 3.43, -0.72, 660, {0.12, 0.31, 0.42})

  -- THE READOUT IS THE BUTTON. A pale label beside a dark `cycle`
  -- button made you read two things to change one, and the pale half
  -- was the half that said what it was. Dark means clickable here, so
  -- these are dark.
  --
  -- The tier NAME lives in the setup message; the panel has room for
  -- its numeral and nothing more.
  -- SAME BUBBLE AS THE SETUP ROW: height 150 and font 92, like every
  -- other button on the mat. Only the width differs, because the text
  -- is longer - 'Difficulty  Nobulous' does not fit in 660.
  btn('Difficulty  ' .. STATE.difficulty, 'btnDiff', -2.60, -0.36, 1080)
  btn('NRJ Tier  ' .. (STATE.tier == 0 and 'off' or
      ({'I', 'II', 'III'})[STATE.tier]), 'btnTier', 0.50, -0.36, 820)

  -- THE MIDDLE ROW IS THE DEALT GAME'S OWN OPTIONS, and it is empty
  -- until a setup has run. These two move cards that are on the table,
  -- so there is nothing for them to do before there is a table; the
  -- difficulty and the tier stay in the row above, because those are
  -- read BY a setup and have to be set before one.
  --
  -- NOTHING COUNTS ON THIS PANEL ANY MORE. Splices, Credits, Backdoors
  -- and Session all sat here as a number and a +/-, which counted
  -- presses rather than what was on the table and sat at the far end of
  -- it from the thing being counted. bump() and resetCounters() are
  -- still here and still drive STATE, so a row can go back on a button
  -- or on a plate over the pile it describes - which is what the Credit
  -- Record above the Completed Credits pile already does.
  local g = STATE.game
  if CHAR_LIST[g] then
    btn(CHAR_WORD[g] .. '  ' .. charOf(g).name, 'btnChar', -2.44, 0.00, 1240)
  end
  -- ONE WAY TO CHOOSE A CHARACTER, not two.
  --
  -- Keep 1/2/3 used to stand here beside the character button: it took
  -- a card out of the stack and left the side to you, which is a
  -- second way to choose that knows nothing about the first. Press it
  -- and the panel still named whoever the button last dealt, on a side
  -- nobody had chosen. NAP had already dropped it for exactly that
  -- reason; AoS and the Imposter scenario now have the same button
  -- NAP has, so the argument applies to them too and the row goes.
  --
  -- NOTHING ON THIS PANEL IS A LABEL. A pale strip reading "set up
  -- NAP, AoS or Imposter to choose a character" stood in this row
  -- whenever the game on the table had no character to cycle. Every
  -- other row is a thing you press, so a row you cannot press is a row
  -- you try to press - and it said nothing a player could not read off
  -- the four setup buttons an inch below it. lbl() went with it: the
  -- only thing on this mat is buttons.
  --
  -- WHAT STANDS HERE NOW IS THE LAST BUTTON OF A GAME: the Final Exam,
  -- the Tyrant Battle, Advanced Programming. In the game's own colour,
  -- because it belongs to that game and to no other, and only once
  -- there is a game on the table to finish.
  if FINALE[g] and not STATE.finale then
    btn(FINALE[g][1], 'btnFinale', -2.44, 0.36, 1240, FINALE[g][3])
  end
  -- AND NOTHING BESIDE IT. A second button sat at 0.46 on this row for
  -- three days, while AoS offered two endings; the position above is
  -- exactly the one this row had before that, so taking it away
  -- restores the panel rather than leaving a hole. Panel.overflowing
  -- and Panel.overlaps in tts/test_setup.py are what hold the fit, NOT
  -- check_app_sync.py whatever the comment above btnDiff implies - all
  -- check_app_sync does is assert those two assertions still exist. So
  -- a label that outgrows its bubble fails in a suite somebody RUNS.

  -- AN `Ending` TOGGLE SAT HERE FOR ONE DAY, 2026-12-28, choosing which
  -- NAP ending the finale button would deal. It is gone with the
  -- choice, and the lesson is why this row is bare again: it was three
  -- rows from the button it governed, on the row that holds Pack up,
  -- while every other cycling dial on this panel sits in the middle -
  -- and the finale button named the other ending whatever it was set
  -- to. Jon pressed the finale button, got the shipped exam, and
  -- reported the finale as broken. It was not: it had never been
  -- armed, and nothing on the panel said so.
  btn('Pack up', 'btnPack', -3.80, 0.72, 420, {0.42, 0.18, 0.15})
end

function nop() end
function btnBAT() setupBAT() end
function btnNAP() setupNAP() end
function btnIMP() setupImposter() end
function btnAoS() setupAoS() end
function btnPack() packUp(false); run() end
function btnReset() resetCounters() end

function btnDiff()
  local i = 1
  for n, v in ipairs(LEVELS) do if v == STATE.difficulty then i = n end end
  STATE.difficulty = LEVELS[(i % #LEVELS) + 1]
  refreshPanel()
  say('Difficulty: ' .. STATE.difficulty .. '. Press a setup button to deal it.')
end


function btnTier()
  STATE.tier = (STATE.tier + 1) % 4
  refreshPanel()
  say('NRJ Tier: ' .. (STATE.tier == 0 and 'off' or STATE.tier) ..
      '. Press a setup button to deal it.')
end

-- THE ONE THAT ACTS AT ONCE. The difficulty and the tier change what a
-- setup will deal; this changes what is on the table, so it deals the
-- card as well as recording the choice.
function btnChar()
  local game = STATE.game
  local t = CHAR_LIST[game]
  if not t then return end
  STATE.pick[game] = (STATE.pick[game] % #t) + 1
  refreshPanel()
  local a = charOf(game)
  showChar(game)
  say(CHAR_WORD[game] .. ': ' .. a.name .. ' -- card ' .. a.card .. ', ' ..
      (a.back and 'back' or 'front') .. ' side.')
end

function splPlus() bump('splices', 1, 'Splices') end
function splMinus() bump('splices', -1, 'Splices') end
function crPlus() bump('credits', 1, 'Credits') end
function crMinus() bump('credits', -1, 'Credits') end
function bdPlus() bump('backdoors', 1, 'Backdoors claimed') end
function bdMinus() bump('backdoors', -1, 'Backdoors claimed') end
function atPlus() bump('session', 1, 'Session') end
function atMinus() bump('session', -1, 'Session') end

-- THE RAIL'S HEIGHT IS NOT IN THE SAVE. Three guesses buried the mat in
-- the woodwork and a fourth floated it above, so stop guessing: the mat
-- and the four boxes are built a little above the rail, unlocked here so
-- that gravity puts them on whatever surface is actually there, and
-- locked again where they land. They are locked in the save, so a player
-- who never reloads still cannot push them around.
function settle()
  local t = {PANEL}
  for _, g in pairs(BOX) do
    local o = getObjectFromGUID(g)
    if o then table.insert(t, o) end
  end
  -- AND THE CARRY-FORWARD BAG, which is not one of BOX on purpose - see
  -- carry_box() in build_mod.py. It still has to find the rail, or it
  -- hangs above it while the other four settle.
  local carry = carryBag()
  if carry then table.insert(t, carry) end
  -- THE RULEBOOK IS NOT SETTLED. It sits where Jon put it, in the
  -- corner off the felt, and dropping it to find a resting height
  -- would move it off that spot.
  for _, o in ipairs(t) do o.setLock(false) end
  Wait.time(function()
    for _, o in ipairs(t) do if o then o.setLock(true) end end
  end, 2.0)
end

-- WHERE THE DIAL'S ZERO IS IS A PROPERTY OF THE ART, and nothing in
-- here can know it: it was guessed twice and measured off a photograph
-- twice. So it is calibrated at the table instead. The panel carries a
-- +/- that turns the Chip and prints the offset; the number it settles
-- on goes into CHIP_TRIM in build_mod.py, which is where it belongs.
--
-- CHIP_SEGMENT, CHIP_TRIM and CHIP_FACE are all generated from there.
-- This is the same arithmetic as the generator's, so that moving the
-- control moves the dial to angles the save would also have produced -
-- test_setup.py checks that it reproduces the generated table exactly
-- at the generated trim.
function chipFaces()
  for c, a in pairs(CHIP_SEGMENT) do
    CHIP_FACE[c] = (360 - a + CHIP_TRIM) % 360
  end
  return CHIP_FACE
end

-- Turn the Chip to the colour of a typed number, keeping x and z so the
-- dial turns without flipping.
function turnChip(number)
  local col = ATTENTION[number]
  local o = marker('Chip')
  if not o or not col or not CHIP_FACE[col] then return nil end
  local r = o.getRotation()
  o.setRotationSmooth({r.x, CHIP_FACE[col], r.z})
  return col
end

-- THE DIAL IS SETTLED at CHIP_TRIM -17 and its buttons are off the
-- panel. These stay: they are how the next person re-measures it if
-- the art moves, and chipFaces() is what keeps the script's angles and
-- the save's rotation values the same five numbers. Put the two
-- buttons back beside Pack up to use them.
--
-- Three degrees a press, because that is the size the last correction
-- took. Wrapped into -180..180 so the readout stays a number you can
-- read out loud.
function trimBy(d)
  CHIP_TRIM = (CHIP_TRIM + d) % 360
  if CHIP_TRIM > 180 then CHIP_TRIM = CHIP_TRIM - 360 end
  chipFaces()
  local col = turnChip(STATE.chip)
  refreshPanel()
  say('Dial trim ' .. CHIP_TRIM .. ' degrees' ..
      (col and (' -- now showing ' .. col .. '.') or
       ' -- no Chip on the table to turn.'))
end

function trimPlus() trimBy(3) end
function trimMinus() trimBy(-3) end

-- ------------------------------------------------------------- the mat
-- THE FELT WAS MEASURED WITH THESE, and it came to 56.5 by 36.1 - see
-- FELT in build_mod.py, which everything on the table is now built
-- from. Nothing in here can measure a TTS table, so if the felt ever
-- needs re-measuring it is measured the same way: put the six buttons
-- back on the panel's middle row, size the mat until it covers the
-- table, read the numbers off and redraw the template to them.
--
-- Width and depth move independently, because one scale cannot fix a
-- mat that is short across and over along.
MAT_STEP = 0.5

function matSize()
  local o = marker(NAP_TABLE)
  if not o then return nil end
  local s = o.getScale()
  return o, 2 * MAT_ASPECT * s.x, 2 * s.z, o.getPosition().z
end

function matNudge(dw, dd, dz)
  local o, w, d, z = matSize()
  if not o then
    say('Set up NAP first -- the mat is in the NAP box.')
    return
  end
  local s = o.getScale()
  o.setLock(false)
  o.setScale({s.x + dw / (2 * MAT_ASPECT), s.y, s.z + dd / 2})
  local p = o.getPosition()
  o.setPosition({p.x, p.y, p.z + dz})
  o.setLock(true)
  refreshPanel()
  local _, w2, d2, z2 = matSize()
  say(string.format('Mat %.1f wide x %.1f deep, centre z %.2f.', w2, d2, z2))
end

function matWider() matNudge(MAT_STEP, 0, 0) end
function matNarrower() matNudge(-MAT_STEP, 0, 0) end
function matDeeper() matNudge(0, MAT_STEP, 0) end
function matShallower() matNudge(0, -MAT_STEP, 0) end
function matUp() matNudge(0, 0, MAT_STEP / 2) end
function matDown() matNudge(0, 0, -MAT_STEP / 2) end

-- ------------------------------------------------------- the pile counts
-- WHAT IS ACTUALLY ON THE PILE, not a number someone remembered to
-- press. Credits are earned by completing Credit Tasks (rules/nap.html)
-- and NAP_CREDIT - generated from build_nap.py - says which Task
-- numbers those are and which subject each belongs to. The six Tasks
-- that carry no subject earn nothing and are not counted.
--
-- The subject breakdown is not decoration: the Final Exam reduces its
-- target by one for every Credit you hold IN THAT SUBJECT, so it is the
-- number you need and the hardest one to get by eye off a face-up pile.
function cardsAt(x, z, r, skip)
  local out = {}
  for _, o in ipairs(getAllObjects()) do
    if o.getGUID() ~= skip then
      local p = o.getPosition()
      if math.abs(p.x - x) < r and math.abs(p.z - z) < r then
        local kids = contents(o)
        if kids and #kids > 0 then
          for _, e in ipairs(kids) do table.insert(out, e.nickname or '') end
        else
          table.insert(out, o.getName() or '')
        end
      end
    end
  end
  return out
end

-- Which subject a Task belongs to, or nil for the six that earn nothing.
function creditSubject(name)
  local n = tonumber(string.match(name or '', '^Task (%d+)$'))
  if not n then return nil end
  for s, list in pairs(NAP_CREDIT) do
    for _, i in ipairs(list) do
      if i == n then return s end
    end
  end
  return nil
end

function creditTally(skip)
  local subj, total = {}, 0
  for _, nm in ipairs(cardsAt(PILE_X, ROW_CHAR - 2 * NAP_GAP, 3.6, skip)) do
    local s = creditSubject(nm)
    if s then
      subj[s] = (subj[s] or 0) + 1
      total = total + 1
    end
  end
  return total, subj
end

function bankTally(skip)
  local names, n = {}, 0
  for _, nm in ipairs(cardsAt(PILE_X, ROW_CHAR - 3 * NAP_GAP, 3.6, skip)) do
    if string.match(nm, '^Devious Opportunity %d+$')
        or string.match(nm, '^Opportunity %d+$') then
      n = n + 1
      table.insert(names, nm)
    end
  end
  table.sort(names)
  return n, names
end

-- Sorted, because pairs() over a Lua table is in no order at all and a
-- breakdown that reshuffles itself every time you hover is unreadable.
function subjectLine(subj)
  local keys = {}
  for s in pairs(NAP_CREDIT) do table.insert(keys, s) end
  table.sort(keys)
  local parts = {}
  for _, s in ipairs(keys) do
    table.insert(parts, (NAP_SUBJECT[s] or s) .. '  ' .. (subj[s] or 0))
  end
  return table.concat(parts, '\n')
end

function refreshCounts()
  if STATE.game ~= 'NAP' then return end
  local goal = NAP_DIFF[STATE.difficulty][1]
  local c = marker(CREDIT_PILE)
  if c then
    local n, subj = creditTally(c.getGUID())
    STATE.credits = n
    c.TextTool.setValue('CREDITS  ' .. n .. ' / ' .. goal)
    c.setDescription('Credits by subject, which is what each Final Exam'
      .. ' reduces its target by:\n' .. subjectLine(subj)
      .. (n >= goal and '\n\nGoal reached -- sit the Final Exam.' or ''))
  end
  local b = marker(BANK_PILE)
  if b then
    local n, names = bankTally(b.getGUID())
    b.TextTool.setValue('BANKED  ' .. n)
    b.setDescription(n == 0 and 'Nothing banked yet.'
      or ('Banked here:\n' .. table.concat(names, '\n')))
  end
end

-- TTS calls this whenever anything is put down, which is the only
-- moment either pile can change. Cheap: it does nothing unless the card
-- landed near one of them.
function onObjectDrop(color, obj)
  if not obj then return end
  -- PICKED UP, TURNED OVER AND PUT DOWN is a flip no rotation event
  -- hears about: it is physics. Cheap - altFace leaves anything that
  -- is not a landscape card alone on its first line.
  altFace(obj)
  -- THERE IS NO HEALTH TRACK GUARD HERE ANY MORE. A say() stood on
  -- these lines until 2026-11-23 to tell a player who fetched the
  -- card out of the bag by hand what carried its number instead.
  -- The card is not printed, not in decks.py and not in the bag, so
  -- nothing can be fetched and the branch was dead the moment the
  -- generator stopped making the sheet.
  if STATE.game ~= 'NAP' then return end
  local p = obj.getPosition()
  if math.abs(p.x - PILE_X) < 6.0 then refreshCounts() end
end

-- ------------------------------------------- BAT's Health, on two faces
-- ONE NUMBER, TWO OBJECTS, AND THAT IS DELIBERATE. The DIAL is a disc
-- with twenty-one numbers round its rim: exact, turnable by hand, and
-- unreadable across a table. The PLATE is one big figure with a button
-- either side: readable from anywhere, and a click is how a Health
-- that moves a point at a time actually gets moved.
--
-- SO THE PLATE IS A FACE OF THE DIAL, not a second quantity. Its
-- buttons call dialSet and dialSet draws it back; there is no path
-- that writes one without the other, which is the whole reason the
-- two objects are allowed to show the same thing. "It wins if the
-- Prototyrant's Health reaches 0, or if its last Splice is still
-- standing when the rounds run out" - the rounds were on this plate
-- for a day, and Jon took them off on 2026-11-22. Nothing on the
-- table counts them now; the setup and the battle both say so.
READOUT_NAME = 'Health Readout'
READOUT = nil
DIAL_MAX = 20

-- THE PLATE SHOWS WHAT THE DIAL READS. It takes no number of its own:
-- a readoutOut(n) was an invitation to put a second quantity on it,
-- and for one day in November there was one.
function readoutOut()
  local o = deckOut(READOUT_NAME, {BAT_READOUT_X, 1.2, BAT_READOUT_Z}, FACEUP)
  if o then
    READOUT = o
    o.setLock(true)
    drawReadout()
  end
  return o
end

function drawReadout()
  local o = READOUT
  if not o then return end
  o.clearButtons()
  -- THE TILE IS 2.31 LOCAL UNITS WIDE, which is DialPlate.png's
  -- aspect: x runs +/-1.154 and z +/-0.5. A button's width is in
  -- thousandths of a local unit measured from its CENTRE, so 340 is
  -- 0.34 either side.
  --
  -- THE ARROWS ARE AS BIG AS THE TILE ALLOWS. At 0.80 apart their
  -- half-widths of 0.34 leave 0.06 of clear tile against the
  -- number's 0.40, and their outer edges reach 1.14 of the 1.154
  -- there is. Anything larger either laps the number or hangs off
  -- the plate, and tts/test_setup.py fails on both.
  local function btn(label, fn, x, w, fs)
    o.createButton({click_function = fn, function_owner = self, label = label,
      position = {x, 0.3, 0}, width = w, height = 440, font_size = fs,
      color = {0.16, 0.15, 0.13}, font_color = {1, 1, 1},
      tooltip = "The Prototyrant's Health"})
  end
  btn('-', 'dialMinus', -0.80, 340, 330)
  btn(tostring(STATE.dial or 0), 'nop', 0, 400, 380)
  btn('+', 'dialPlus', 0.80, 340, 330)
end

-- Turn the Dial, which is the Prototyrant's Health. `turn` is false
-- when TTS has already turned the disc itself, which it does for a
-- typed number; then this only has to remember what it now reads.
--
-- AND IT DRAWS THE PLATE, because the plate is this same number's
-- other face. The plate's own buttons and a number typed onto the
-- disc both come through here, which is what keeps those two in
-- step for a player who is counting down.
--
-- BUT NOT THE SETUP AND THE BATTLE, and this said otherwise until
-- 2026-12-07: "Every path that changes the Health comes through
-- here - the setup, the battle, ... - and nothing else writes
-- either of them." It was never true. Both of those have to MOVE
-- the disc as well as turn it, so each goes through setMarker and
-- then sets STATE.dial and calls readoutOut() for itself. THREE
-- WRITERS, NOT ONE - and the comment claiming one is what let the
-- other two drift: this function turned the disc by VALUE while
-- setup and battle turned it by ANGLE, which TTS does not record,
-- so startBattle read the disc back and got 0. Not one line here
-- was wrong. All three now pass the Health as a value, and
-- check_app_sync pins all three in one check rather than trusting
-- this paragraph.
function dialSet(n, turn)
  STATE.dial = math.max(0, math.min(DIAL_MAX, math.floor(n)))
  if turn ~= false then
    local d = marker('Dial')
    -- THE VALUE FIRST, THE ANGLE ONLY IF THAT FAILS, 2026-12-07.
    -- Turning the disc by angle alone leaves TTS with no value to
    -- report, and the battle reads the disc back - so a plate click
    -- that moved only the angle would put the bug straight back.
    -- CHIP_DIAL stays as the fallback for a disc whose
    -- RotationValues did not survive a rebuild.
    if d and not pcall(function() d.setRotationValue(STATE.dial) end)
    then
      d.setRotation({0, CHIP_DIAL[STATE.dial] or CHIP_DIAL[0], 0})
    end
  end
  drawReadout()
  return STATE.dial
end

-- THE PLATE'S BUTTONS TURN THE DISC. A click either side is how the
-- Health actually moves in play - a point at a time, several times a
-- round - and reaching across the table to turn a 21-position dial by
-- hand for each one is the thing the plate is here to spare you.
function dialPlus() dialSet((STATE.dial or 0) + 1) end
function dialMinus() dialSet((STATE.dial or 0) - 1) end

-- ---------------------------------------------------------- the rulebook
-- A Custom_PDF on the rail in the top right corner, carrying one button
-- that loads the rules for the game you have set up and flies your
-- camera to the page. TTS reads a PDF where it lies, so "open" is the
-- camera and the usual zoom, not a window.
--
-- FOUR BOOKS, NOT ONE BOOK THAT CHANGES.
--
-- It was one Custom_PDF and this swapped its URL with setCustomObject
-- and reload, which is the documented way to do it and did not work:
-- Jon's autosave after a NAP setup still held BAT_Rulebook.pdf as the
-- object's OWN url, so the call had not changed the object's data,
-- let alone failed to fetch a file. No Lua error in the chat, none in
-- Player.log, the right GUID, the right URL table - and the corner
-- went on showing the BAT rules under a button reading "Rules: NAP".
--
-- Each game's book is a component in that game's box now, and its
-- setup deals it to the rail. Taking a thing out of a bag and putting
-- it back is the one piece of machinery here that has never failed.
--
-- RULES_OBJ is whichever one is currently out; a Pack up leaves it
-- there, because the last thing a player wants after a game is for
-- the rules to go away.
RULES_OBJ = nil

-- Which book the corner ought to be showing. RULES_NICK is keyed by BOOK
-- and not by game - IMP has always been a book rather than a fifth game -
-- so this is not the identity it looks like.
--
-- IT BRANCHED UNTIL 2026-12-27, on STATE.draft and a DRAFT_BOOK table that
-- mapped AoS to the attrition finale's own rulebook. That book is folded
-- into rules/aos.html now and AoS ships one, so every game's book is its
-- own again. The function is kept rather than inlined because a second
-- book is a thing this set has had twice and may have again, and the two
-- call sites should not have to learn the difference.
function rulesWanted()
  -- THE DRAFT FINALE'S OWN BOOK, once it has been started. Keyed by BOOK
  -- and not by game - RULES_NICK is too - so NAPM is not a fifth game.
  if STATE.game == 'NAP' and STATE.finale then return 'NAPM' end
  return STATE.game
end

-- THE LABEL NAMES THE BOOK THAT IS OUT, not the game on the table. It
-- read STATE.game until the draft kit got a book of its own, and at that
-- moment the two stopped being the same thing: the corner would have
-- shown the draft rules under a button reading "Rules: AoS", which is
-- the exact failure the comment above RULES_OBJ records from the other
-- direction - a label that says it is right.
function rulesLabel()
  local g = STATE.rules
  if not g then return 'Rules: BAT' end
  if g == 'IMP' then return 'Rules: NRJ' end
  if g == 'NAPM' then return 'Rules: Master Adept' end
  return 'Rules: ' .. g
end

-- Is this object one of the four books?
function isRulebook(o)
  if not o then return false end
  local n = o.getName() or ''
  for _, nick in pairs(RULES_NICK) do
    if n == nick then return true end
  end
  return false
end

function drawRulesButton(o)
  if not o then return end
  RULES_OBJ = o
  o.clearButtons()
  -- A NARROW STRIP ALONG THE BOTTOM EDGE, not the face. A button over
  -- the page would swallow the clicks TTS uses to zoom into it, which
  -- is how you actually read the thing.
  o.createButton({click_function = 'btnRules', function_owner = self,
    label = rulesLabel(), position = {0, 0.1, 1.18},
    width = 1500, height = 260, font_size = 160,
    color = {0.16, 0.15, 0.13}, font_color = {1, 1, 1},
    tooltip = 'Look at the rules for the game you set up'})
end

-- Put this game's book on the rail and the others away. Does nothing
-- when the right one is already standing there.
function showRules(game, who)
  local want = RULES_NICK[game]
  if not want then return nil end
  local out, others = nil, {}
  for _, o in ipairs(getAllObjects()) do
    if isRulebook(o) then
      if o.getName() == want then out = o else table.insert(others, o) end
    end
  end
  for _, o in ipairs(others) do
    o.setLock(false)
    putHome(o)
  end
  if not out then
    out = deckOut(want, RULES_POS, RULES_ROT)
    if not out then say('MISSING RULEBOOK: ' .. want) return nil end
    out.setLock(true)
  end
  STATE.rules = game
  drawRulesButton(out)
  if who and Player[who] then
    local p = out.getPosition()
    Player[who].lookAt({position = {p.x, p.y, p.z},
                        pitch = 70, yaw = 180, distance = 9})
  end
  return out
end

function btnRules(obj, color, alt)
  local g = rulesWanted() or 'BAT'
  if not showRules(g, color) then
    say('That rulebook is not in its box.')
    return
  end
  say((STATE.game and '' or 'No game set up, so these are the BAT rules. ')
      .. 'Zoom in to read, and scroll with the page arrows.')
end

-- TTS calls this when a player types a number with the cursor over an
-- object. Returning true says the script dealt with it.
-- ONE OBJECT, ONE WAY OF READING IT. The Chip shows colours and the
-- Dial shows 0 to 20, and no game uses both - NAP reads the attention
-- colours, BAT reads the Tyrant's Health - so nothing here has to work
-- out which way up anything is.
--
-- The Dial is not handled here at all: it carries its own
-- RotationValues, twenty-one of them, so typing a number at it is
-- TTS's job. This is only the Chip, whose five values TTS would
-- honour too, but this says which colour it turned to.
-- WHICH WAY UP THE ALT VIEW HOLDS THIS CARD.
--
-- A landscape card's preview is rolled 90 degrees one way when the
-- card is face up and 90 the other way when it is face down, so the
-- one angle baked into the save can only ever be right for one of
-- them: with the face-up angle, flipping a Lab Rat gave you side B
-- upside down. ALT_LOOK_UP and ALT_LOOK_DOWN are both generated by
-- build_mod.py and differ by exactly that 180.
--
-- ONLY LANDSCAPE CARDS. A portrait card has no angle at all - zero is
-- the default and the right answer - and giving one to everything is
-- how you turn a preview that works into one that does not.
function isLandCard(o)
  if not o or o.type ~= 'Card' then return false end
  local ok, d = pcall(function() return o.getData() end)
  return ok and d ~= nil and d.SidewaysCard == true
end

-- A VECTOR, NOT A TABLE OF THREE NUMBERS. Every rotation in this
-- script is a plain {x, y, z} and TTS takes them all, so the first
-- version of this assigned one here too and the preview did not
-- change. Every example of alt_view_angle anybody has published uses
-- Vector(), and one report has the plain form erroring outright from
-- the console. The named table is the fallback for a build with no
-- Vector in scope; the save writes that form, so it is known good.
function altVector(a)
  local ok, v = pcall(function() return Vector(a[1], a[2], a[3]) end)
  if ok and v then return v end
  return {x = a[1], y = a[2], z = a[3]}
end

-- WE NEVER LEARNED WHICH OF THE TWO FIXED IT.
--
-- The preview was wrong with a plain {x, y, z} assigned from
-- onObjectRotate alone, and right once it was a Vector assigned from
-- three triggers. Both changes went in together and the line that
-- would have told them apart was never read back, so NEITHER IS
-- KNOWN TO BE THE UNNECESSARY ONE. Taking out the Vector, or any one
-- of the three triggers, is an untested change to a thing that took
-- three attempts to get right.
function altFace(o)
  if not isLandCard(o) then return end
  local want = o.is_face_down and ALT_LOOK_DOWN or ALT_LOOK_UP
  pcall(function() o.alt_view_angle = altVector(want) end)
end

-- AFTER THE TURN, NOT DURING IT. onObjectRotate fires with the flip
-- the card is heading FOR, so is_face_down still reads the old side
-- while the handler runs; two frames later the card is where it is
-- going.
--
-- THREE WAYS TO TURN A CARD OVER, because onObjectRotate alone did
-- not do it at Jon's table. The docs say it is raised for a
-- deliberate rotation and not for physics, which leaves at least two
-- ways to flip a card that it may not cover: F is a player ACTION
-- (Player.Action.FlipOver, its own event), and picking a card up,
-- turning it and dropping it is physics. All three land here, and
-- altFace does nothing it has not been asked to do twice.
function onObjectRotate(obj, spin, flip, color, oldSpin, oldFlip)
  Wait.frames(function() altFace(obj) end, 2)
end

function onPlayerAction(player, action, targets)
  if action == Player.Action.FlipOver then
    for _, o in ipairs(targets or {}) do
      Wait.frames(function() altFace(o) end, 30)
    end
  end
  return true
end

-- AND WHEN THE SCRIPT ITSELF TURNS ONE OVER. showChar deals a
-- character card on whichever side was chosen, which is a flip the
-- player never made and onObjectRotate never hears about.
function altFaceLater(o)
  if o then Wait.frames(function() altFace(o) end, 30) end
end

function onObjectNumberTyped(obj, player_color, number)
  if not obj then return false end
  -- THE DIAL TURNS ITSELF - it carries twenty-one RotationValues, so
  -- TTS does the turning - and this only has to remember the number,
  -- because the battle reads the dial back rather than resetting it.
  -- false says TTS still handles the turn.
  if obj.getName() == 'Dial' then
    dialSet(number, false)
    return false
  end
  if obj.getName() ~= 'Chip' then return false end
  local col = ATTENTION[number]
  if not col or not CHIP_FACE[col] then return false end
  STATE.chip = number
  -- Keeping x and z turns the Chip without flipping it.
  local r = obj.getRotation()
  obj.setRotationSmooth({r.x, CHIP_FACE[col], r.z})
  say('Chip turned to ' .. col .. '.')
  return true
end

-- ------------------------------------------------------- onSave / onLoad
-- WHAT A RELOAD USED TO COST. There was no onSave in this script until
-- 2026-12-23, so STATE came back as its table literal every time TTS
-- rebuilt the table - loading a save, a rewind, the autosave - and
-- STATE.game came back NIL. onLoad calls refreshPanel, and that panel's
-- middle rows are drawn only `if CHAR_LIST[g]` and `if FINALE[g]`. So a
-- reloaded table with a whole game still spread across the felt offered
-- NO finale button and NO character button: every card was where the
-- player left it and the two controls that act on them were gone.
--
-- IT READS AS A BROKEN PANEL RATHER THAN AS LOST STATE, which is why it
-- survived so long. Nothing visible is wrong; the only wrong thing is a
-- button that is absent, and an absent button looks like a feature
-- nobody wrote. The comment above dialSet noticed the dial's share of
-- this on 2026-12-07 and drew the right conclusion for the dial alone.
function onSave()
  return JSON.encode(STATE)
end

-- MERGED OVER THE DEFAULTS, NOT ASSIGNED. A save written by an older
-- build carries no key for a field added since, and `STATE =
-- JSON.decode(s)` would hand every reader a nil where it expects a
-- number - difficulty and tier are read by four setups before anything
-- is dealt. So the literal at the top stays the one statement of what
-- EXISTS, and the save only says what those fields are now.
--
-- AND game IS COPIED BY NAME, because it is not in pairs(STATE). Its
-- default is nil, and a nil-valued key does not exist in a Lua table -
-- so the one field this entire function was written for is the one
-- field the loop cannot see. Any future field defaulting to nil needs
-- the same line; tts/test_setup.py reads the literal out of this file
-- and fails if a key stops round-tripping, which is the only way to
-- catch a key that is invisible at run time.
--
-- pick IS ONE LEVEL DOWN and gets the same treatment for the same
-- reason: it gained IMP after NAP and AoS.
function restoreState(saved)
  if not saved or saved == '' then return end
  local ok, t = pcall(function() return JSON.decode(saved) end)
  if not ok or type(t) ~= 'table' then return end
  for k, v in pairs(STATE) do
    if k == 'pick' then
      if type(t.pick) == 'table' then
        for which, _n in pairs(v) do
          if t.pick[which] ~= nil then STATE.pick[which] = t.pick[which] end
        end
      end
    elseif t[k] ~= nil then
      STATE[k] = t[k]
    end
  end
  if t.game ~= nil then STATE.game = t.game end
end

-- FIRST, BEFORE ANYTHING READS STATE. settle() and refreshPanel both
-- do - refreshPanel draws the game's own rows off STATE.game and puts
-- the right rulebook in the corner off it - so the restore is the first
-- statement here and not the last.
function onLoad(saved)
  restoreState(saved)
  for _, o in ipairs(getAllObjects()) do
    if o.getName() == 'Control Panel' then PANEL = o end
  end
  -- A book carries no button in the save - buttons are made by
  -- script - so without this it is a picture of a page that does
  -- nothing. Whichever one is out is the one that gets it.
  for _, o in ipairs(getAllObjects()) do
    if isRulebook(o) then drawRulesButton(o) end
  end
  -- The readout is in the BAT bag and carries no button in the save
  -- either, so a table reloaded mid-game finds its own plate again.
  for _, o in ipairs(getAllObjects()) do
    if o.getName() == READOUT_NAME then
      READOUT = o
      drawReadout()
    end
  end
  settle()
  local missing = {}
  for game, g in pairs(BOX) do
    if not getObjectFromGUID(g) then table.insert(missing, game) end
  end
  refreshPanel()
  if #missing > 0 then
    say('Missing bag: ' .. table.concat(missing, ', '))
  end
end
