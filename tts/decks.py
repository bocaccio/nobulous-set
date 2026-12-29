"""Deck manifest for the Nobulous Set TTS mod.

key            : sheet stem in cards/out
count          : number of cards
w, h           : grid width / height
back           : 'unique' -> <key>_TTS_back.png, else a CardBack_*.png stem
land           : landscape card
game           : BAT | NAP | AoS | NRJ | IMP
label          : shown on the deck in-game, and the name the script
                 finds it by
card           : what ONE card of it is called, if that is not the
                 label - a card of Time Slots is a Time Slot, and the
                 hover text should say so
"""

DECKS = [
    # ---- BAT -------------------------------------------------------------
    dict(key='BAT_Rats', count=4, w=4, h=1, back='unique', land=True,
         game='BAT', label='Lab Rats (A / B)', card='Lab Rat'),
    # LANDSCAPE, like the Rats, since 2026-12-08. It was portrait for one
    # reason - the ability plus the shared economy block did not fit a
    # landscape body - and that block left the print the same day, so the
    # reason went with it. Four faces on two cards, one in play.
    dict(key='BAT_Prototyrant', count=2, w=2, h=1, back='unique', land=True,
         game='BAT', label='Prototyrant Systems (A / B)',
         card='Prototyrant Systems card'),
    # LABELLED FOR THE CARD BACK, not for the sheet it is cut from.
    # The stem stays BAT_Encounters because that is a filename and
    # nobody sees it; the back prints 'Experiment', bat.html says
    # Experiment throughout and catalog.json titles the deck
    # Experiments, so the hover text said the one thing in the set
    # that disagreed.
    dict(key='BAT_Encounters', count=20, w=10, h=2, back='CardBack_BAT_Encounter',
         land=False, game='BAT', label='Experiments', card='Experiment'),
    dict(key='BAT_WakeUp', count=1, w=1, h=1,
         back='CardBack_BAT_Encounter', land=False,
         game='BAT', label='Wake-Up', card='Wake-Up'),
    # THE KEY IS A FILENAME AND THE LABEL IS A NAME. BAT's ordinary
    # cards became SPLICES on 2026-11-23 and the sheet did not move:
    # renaming the stem would re-point every baked art URL, this back's
    # among them, and NRJ_BAT_Modifications prints the same back.
    dict(key='BAT_Upgrades', count=16, w=10, h=2, back='CardBack_BAT_Upgrade',
         land=False, game='BAT', label='Splices', card='Splice'),
    dict(key='BAT_Specimens', count=8, w=8, h=1, back='CardBack_BAT_Upgrade',
         land=False, game='BAT', label='Specimens', card='Specimen'),
    dict(key='BAT_TyrantAttacks', count=7, w=7, h=1, back='CardBack_BAT_TyrantAttack',
         land=False, game='BAT', label='Tyrant Attacks', card='Tyrant Attack'),
    # THERE IS NO HEALTH TRACK DECK. It was a 15-space grid with the
    # Health die standing on it; the dial beside the battle pool took
    # the number over on 2026-11-21, the rulebook dropped it as a
    # component on 2026-11-22, and the generator stopped printing it on
    # 2026-11-23. THIS MANIFEST IS WHAT FILLS THE BAG, so an entry left
    # here would put a card in the box that no sheet exists for - the
    # mod would bake a URL for art deploy.py no longer writes.
    # ---- NAP -------------------------------------------------------------
    dict(key='NAP_Apprentices', count=3, w=3, h=1, back='unique', land=True,
         game='NAP', label='Apprentices', card='Apprentice'),
    # 9 wide, not 10: 26 landscape cards at 1050px would be a 10500px
    # sheet and TTS stops at 10000. gen.tts_grid picks the width.
    dict(key='NAP_Tasks', count=26, w=9, h=3, back='CardBack_NAP_Assignment',
         land=True, game='NAP', label='Assignment', card='Task'),
    dict(key='NAP_Opportunities', count=6, w=6, h=1, back='CardBack_NAP_Assignment',
         land=True, game='NAP', label='Opportunities', card='Opportunity'),
    dict(key='NAP_Setbacks', count=6, w=6, h=1, back='CardBack_NAP_Assignment',
         land=True, game='NAP', label='Setbacks', card='Setback'),
    # 9 wide for the same reason as NAP_Tasks above.
    dict(key='NAP_FinalExams', count=12, w=9, h=2, back='CardBack_NAP_FinalExam',
         land=True, game='NAP', label='Final Exams', card='Final Exam'),
    # THE MASTER ADEPT'S FINAL EXAM, 2026-12-28. Both decks are NAPM_*, and
    # NAP_FinalExams above is untouched: it is the ending rules/nap.html
    # describes and simulation/nap.py models, kept and reached by nothing.
    #
    # 'FINAL EXAMINATIONS' AND NOT 'FINAL EXAMS', which is what these cards
    # ARE - Jon, 2026-12-28: "The Master Adept is the one administering the
    # final exam." The printed back says Final Exam and so does every
    # card's subtitle; this label cannot, because NAP_FinalExams two
    # entries up already answers to 'Final Exams' and to 'Final Exam', and
    # check_app_sync.py refuses two decks one nickname.
    #
    # `card` IS 'Examination' FOR THE SAME REASON. build_mod.py nicknames
    # a deck's cards '<card> N', so sharing a base would put two different
    # 'Final Exam 3' objects in one box - the collision AoSF_Assemblies
    # made against AoS_Assemblies on 2026-12-27, which nothing in the
    # repository would have reported until that check was written.
    dict(key='NAPM_Examinations', count=12, w=9, h=2, back='CardBack_NAPM_Exam',
         land=True, game='NAP', label='Final Examinations',
         card='Examination'),
    # TWO CARDS, FOUR SIDES, ONE SIDE A DIFFICULTY - Jon, 2026-12-28:
    # "There should be two double-sided cards (one side for each
    # difficulty level)". 'Adept Card 1' is Easy over Standard and
    # 'Adept Card 2' is Hard over Nobulous, which is the order
    # build_napmaster.adept_sides() renders and the order startMasterAdept
    # reads - positional, like every deck here, so moving a rung in RUNGS
    # deals the wrong card at the wrong difficulty.
    #
    # back='unique' BECAUSE THE BACK IS A GAME FACE. render_duplex writes
    # NAPM_MasterAdept_TTS_back.png, and dealing this deck face DOWN is
    # how the finale shows Standard and Nobulous - it hides nothing and
    # reveals nothing, which is what `duplex-deck-faces` means. The old
    # CardBack_NAPM_Adept is gone: every side is somebody's rung.
    #
    # 'MASTER ADEPT' IS FREE ONLY BECAUSE THE DECK ABOVE GAVE IT UP. It
    # was 'Master Adept Reference' for exactly one day, because
    # 'Master Adept ' is a literal PREFIX of 'Master Adept Examinations'
    # and check_app_sync.py refuses that outright: a card matched by
    # another deck's name fails SILENTLY, which is how BAT Tier II once
    # looked for "Upgrades " among cards called "Upgrade N", removed
    # nothing, and added six cards to a deck that was already full. If
    # these labels ever move again, check that pair first.
    dict(key='NAPM_MasterAdept', count=2, w=2, h=1, back='unique',
         land=True, game='NAP', label='Master Adept',
         card='Adept Card'),
    # THREE TIME SLOTS, ONE BACK, AND NO SLICING. This was NAP_SlotsFINF,
    # 6x1, under TWO decks sharing one face - the Slots wanting the Time
    # Slot back and FINF the Assignment back, because a TTS deck carries
    # exactly one BackURL. FINF left the game on 2026-12-10 and the sheet
    # was repacked to 3x1 and renamed on the same day.
    #
    # `sheet` AND `first` NOW HAVE NO USER. They are kept in build_deck
    # because the next sheet that needs two backs will want them, and the
    # mis-cut they were written for - NumWidth slicing a 6300px sheet into
    # four columns - is the kind of bug that comes back.
    dict(key='NAP_Slots', count=3, w=3, h=1,
         back='CardBack_NAP_TimeSlot', land=True, game='NAP',
         label='Time Slots', card='Time Slot'),
    # ---- AoS -------------------------------------------------------------
    dict(key='AoS_Technicians', count=3, w=3, h=1, back='unique', land=True,
         game='AoS', label='Technicians', card='Technician'),
    dict(key='AoS_Routine', count=8, w=8, h=1, back='unique', land=False,
         game='AoS', label='Routine Programs', card='Routine Program'),
    dict(key='AoS_Specialized', count=8, w=8, h=1, back='unique', land=False,
         game='AoS', label='Specialized Programs', card='Specialized Program'),
    dict(key='AoS_Unstable', count=8, w=8, h=1, back='unique', land=False,
         game='AoS', label='Unstable Programs', card='Unstable Program'),
    dict(key='AoS_Volatile', count=8, w=8, h=1, back='unique', land=False,
         game='AoS', label='Volatile Programs', card='Volatile Program'),
    # THERE IS NO AoS_Assemblies DECK ON THIS TABLE ANY MORE, since
    # 2026-12-27. The eight double-sided Assemblies were the design on the
    # front and the finale STAGE on the back, and the table stopped playing
    # the stages ending when the attrition finale took its place on
    # 2026-12-26. Jon's call: "the one-sided assembly cards are the cards
    # that should be used during the construction phase... the old
    # double-sided cards are not of use for anything anymore."
    #   WHAT THAT BUYS is information. The one-sided card prints its finale
    # effect on the face you build onto, so a player choosing where to
    # install a Program can see which effect they are working towards -
    # which the stages backs, being secret Targets, could not offer.
    #   THE SHEET IS STILL PRINTED. generator/build_aos.py renders it,
    # pack.py puts it in the AoS booklet and rules/aos.html describes the
    # ending that resolves it; what left is the entry that puts the cards
    # in a BAG, because THIS MANIFEST IS WHAT FILLS THE BAG. The two
    # Assembly decks were out on one table at once for a day and the player
    # was told to trade three cards by hand.
    #   SO check_app_sync.py EXEMPTS THIS KEY BY NAME from "is in
    # tts/decks.py", with the reason attached, rather than the check being
    # loosened - see the AoS_ElementMats precedent beside it.
    dict(key='AoS_Limitations', count=6, w=6, h=1, back='CardBack_AoS_Limitation',
         land=False, game='AoS', label='Limitations', card='Limitation'),
    # ITS OWN BACK, NOT THE LIMITATION DECK'S. Jon spotted it on
    # 2026-12-09: the five mats were coming out with a back that
    # reads LIMITATION, because this line named that deck's back and
    # nothing held it against build_aos.py, which has rendered
    # CardBack_AoS_ElementMat for the mats all along - an image the
    # mod never asked for. A mat is not a card and the book treats it
    # as one of the components rather than a deck, but TTS gives every
    # card object a back, so it may as well be the one that says what
    # the object is. check_app_sync now holds the three owners of a
    # deck's back together.
    dict(key='AoS_ElementMats', count=4, w=4, h=1, back='CardBack_AoS_ElementMat',

         land=False, game='AoS', label='Element Mats', card='Element Mat'),
    # ---- AoS attrition finale -------------------------------------------
    # THE ATTRITION FINALE'S COMPONENTS, which the shipped game has none of:
    # see rules/AoS_FINALE_ATTRITION_V2.md and generator/build_aosfinale.py.
    # They sit in the AoS box, and `Attrition Finale` on the AoS panel deals
    # them - startAttritionFinale. The AoS SETUP button still deals the
    # shipped stages game, which is what rules/aos.html describes and what
    # the Program mix is calibrated for.
    #
    # THESE REPLACED THE FIVE AoSD_* DECKS on 2026-12-26, Jon's call: "get
    # rid of all the old stuff." The draft kit's missions, Overheat cards,
    # standing threats, payload and reference deck are gone, and so is
    # generator/build_aosdraft.py. Nothing in the tree renders an AoSD_*
    # sheet any more, which is why deploy.py --prune had to run after the
    # mod was rebuilt rather than before - see AGENTS.md.
    #
    # game='AoS' is not a label of convenience: build_mod.py ships exactly
    # four boxes, BAT/NAP/AoS/NRJ, and check_app_sync.py fails any deck
    # whose game is not one of them, so a fifth game would be homeless.
    #
    # NO `names` LIST HERE, and that is a simplification worth noticing.
    # AoSD_Missions carried one because six of its fourteen cards were not
    # missions and lua.lua took them out by nickname; the attrition Mission
    # deck is eight missions and nothing else, so build_mod.py's positional
    # default - 'Mission 1' .. 'Mission 8' - is true. If a second kind of
    # card ever joins this sheet, it needs a `names` list, a HOME entry per
    # base name, and a published list for the Lua to iterate. All three.
    dict(key='AoSF_Missions', count=8, w=8, h=1,
         back='CardBack_AoSF_Mission',
         land=False, game='AoS', label='Attrition Missions', card='Mission'),
    # SINGLE-SIDED, which is the whole point of them: the Build front is the
    # shipped front slot for slot, so construction is unchanged, and the
    # finale effect is printed where the advanced back used to be. The back
    # is therefore an ordinary card back.
    #
    # THESE ARE THE ASSEMBLIES NOW, since 2026-12-27. They were a finale
    # swap stack for a day - dealt face up at the finale, the player trading
    # their three built cards for the matching ones by hand - and they are
    # what setupAoS deals instead, so the trade never happens and the effect
    # is readable all through construction. That is the point of the change
    # and not a side effect of it: which effect you are working towards is
    # now part of choosing where a Program goes.
    #
    # SO THEY CARRY THE RETIRED DECK'S OWN NAMES. card='Attrition Assembly'
    # was not cosmetic while both decks were out at once - build_mod.py
    # nicknames a deck's cards '<card> N', so two decks with card='Assembly'
    # would have had 'Assembly 1'..'Assembly 8' answering to two cards each,
    # and every by-nickname mechanism in lua.lua (dropCard, putHome, lineUp,
    # findDeck's loose arm) would have picked whichever it found first. The
    # names are FREE now that AoS_Assemblies has left this manifest, and
    # taking them back is what lets setupAoS and its Tier III swap stand
    # unchanged. check_app_sync.py counts card and label names across DECKS,
    # which is the only thing that would ever say they had collided.
    #
    # AND THE ORDER IS LOAD-BEARING AGAIN BECAUSE OF THAT. 'Assembly 4' is
    # the Sensor Array, which setupAoS drops at Tier III, and the nickname
    # is the card's POSITION in generator/build_aosfinale.py's ASSEMBLIES.
    # That table was in its own order until this change; it is held to
    # aos.ASSEMBLIES' order now by _assert_shipped_fronts().
    dict(key='AoSF_Assemblies', count=8, w=8, h=1,
         back='CardBack_AoSF_Assembly',
         land=False, game='AoS', label='Assemblies',
         card='Assembly'),
    dict(key='AoSF_CovertAssembly', count=1, w=1, h=1,
         back='CardBack_AoSF_Assembly',
         land=False, game='AoS', label='Covert Sensor Array',
         card='Covert Sensor Array'),
    # BOTH FACES ARE GAME FACES, so back='unique'. Which way up a threat
    # lies IS its state - Approaching on the front, Imminent on the back -
    # so dealing this deck face down would show a wrong state and hide
    # nothing. FIVE, and they never leave the table.
    # card='Attrition Threat' SO THAT THE LABEL STARTS WITH IT, which is
    # load-bearing for a row and for nothing else. lineUp() finishes with
    # snapFirst(label), which hunts for the nearest object whose name
    # STARTS WITH the card name and drags it to slot 1 - that is how it
    # repairs TTS respawning a collapsed deck's last card somewhere of its
    # own choosing. With card='Threat' the deck 'Attrition Threats' did not
    # match, so snapFirst grabbed 'Threat 2' instead and the row came out
    # with slot 2 empty and the deck adrift at x -13.94.
    #   BAT's Lab Rat row only works because 'Lab Rats' happens to start
    # with 'Lab Rat'. Any deck dealt with lineUp() or column() needs that
    # relationship on purpose; a deck dealt as a pile does not care.
    dict(key='AoSF_Threats', count=5, w=5, h=1, back='unique',
         land=False, game='AoS', label='Attrition Threats',
         card='Attrition Threat'),
    # THE PAYLOAD IS A STACK, NOT A TRACK. A track needs a marker and the
    # set prints cards, the 20 dice and the dial chip - nothing else. Three
    # cards, discarded one per advance, and the height of the stack is the
    # margin. The count comes from PAYLOAD in build_aosfinale.py.
    dict(key='AoSF_Payload', count=3, w=3, h=1, back='CardBack_AoSF_Track',
         land=True, game='AoS', label='Attrition Payload',
         card='Payload'),
    # ---- NRJ -------------------------------------------------------------
    dict(key='NRJ_BAT_Protocols', count=6, w=6, h=1, back='CardBack_NRJ_Protocol',
         land=False, game='NRJ', label='Experimental Protocols', card='Experimental Protocol'),
    dict(key='NRJ_BAT_Modifications', count=6, w=6, h=1, back='CardBack_BAT_Upgrade',
         land=False, game='NRJ', label='Unauthorized Modifications', card='Unauthorized Modification'),
    dict(key='NRJ_BAT_ResearchNotes', count=6, w=6, h=1, back='CardBack_NRJ_ResearchNote',
         land=False, game='NRJ', label='Research Notes', card='Research Note'),
    dict(key='NRJ_NAP_ImposterTasks', count=4, w=4, h=1, back='CardBack_NAP_Assignment',
         land=True, game='NRJ', label='Imposter Tasks', card='Imposter Task'),
    dict(key='NRJ_NAP_FollowingSetbacks', count=4, w=4, h=1, back='CardBack_NAP_Assignment',
         land=True, game='NRJ', label='Following Setbacks', card='Following Setback'),
    dict(key='NRJ_NAP_DeviousOpportunities', count=6, w=6, h=1, back='CardBack_NAP_Assignment',
         land=True, game='NRJ', label='Devious Opportunities', card='Devious Opportunity'),
    dict(key='NRJ_AoS_Interference', count=6, w=6, h=1, back='CardBack_NRJ_Interference',
         land=False, game='NRJ', label='Nobulous Interference'),
    dict(key='NRJ_AoS_CorruptedLimitations', count=6, w=6, h=1, back='CardBack_AoS_Limitation',
         land=False, game='NRJ', label='Corrupted Limitations', card='Corrupted Limitation'),
    dict(key='NRJ_AoS_BackdoorRoutines', count=6, w=6, h=1, back='CardBack_NRJ_BackdoorRoutine',
         land=False, game='NRJ', label='Backdoor Routines', card='Backdoor Routine'),
    # THE NINTH ASSEMBLY IS OFF THIS TABLE TOO, for the reason above its
    # eight siblings: it is double-sided, its back is a finale stage, and
    # the one-sided AoSF_CovertAssembly took over its label and its job on
    # 2026-12-27. Still printed, still in NRJ's booklet, no longer in a bag.
    dict(key='NRJ_ImposterScenarios', count=24, w=10, h=3, back='CardBack_NRJ_CouncilTest',
         land=False, game='IMP', label='Exhibits', card='Exhibit'),
    dict(key='NRJ_Imposters', count=5, w=5, h=1, back='unique', land=True,
         game='IMP', label='Imposters (A / B)', card='Imposter'),
]

# THE BOX ON THE RAIL IS ITS GAME'S CARD COLOUR: gen.ACCENT at two
# decimals, and the same four the panel's buttons use. NAP moved with
# its cards on 2026-12-09, from #6b3f8c to the deeper #4a3b6b the
# Council Tests print - which IMP already carried, so the two entries
# are now the same numbers on purpose. check_app_sync holds all of
# them against the palette.
GAME_COLOR = {'BAT': (0.17, 0.37, 0.29), 'NAP': (0.29, 0.23, 0.42),
               'AoS': (0.48, 0.13, 0.21), 'NRJ': (0.12, 0.31, 0.42),
               'IMP': (0.29, 0.23, 0.42)}
