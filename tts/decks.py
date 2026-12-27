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
    # THE ASSEMBLIES ARE NOT A DECK YOU DRAW FROM. lua.lua's AOS_OFFER
    # are revealed at setup design side up and stay there - five of the
    # eight since 2026-12-15, six before it; the back is the finale stage
    # the built Assembly becomes, which is why this is 'unique' backs and
    # not a shared one. The card nickname is 'Assembly N' in the order of
    # aos.ASSEMBLIES, and setupAoS drops 'Assembly 4' - the standard
    # Sensor Array - at Tier III; check_app_sync.py holds that index.
    dict(key='AoS_Assemblies', count=8, w=8, h=1, back='unique', land=False,
         game='AoS', label='Assemblies', card='Assembly'),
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
    # card='Attrition Assembly' AND NOT 'Assembly', which is not cosmetic.
    # build_mod.py nicknames a deck's cards '<card> N', so card='Assembly'
    # would have given these the SAME NICKNAMES as AoS_Assemblies' own
    # cards - 'Assembly 1' .. 'Assembly 8' - and every by-nickname
    # mechanism in lua.lua (dropCard, putHome, lineUp, findDeck's loose
    # arm) would then have had two different cards answering to one name,
    # on a table where both are out at once. Caught by counting card and
    # label names across DECKS; nothing else would have said a word.
    dict(key='AoSF_Assemblies', count=8, w=8, h=1,
         back='CardBack_AoSF_Assembly',
         land=False, game='AoS', label='Attrition Assemblies',
         card='Attrition Assembly'),
    dict(key='AoSF_CovertAssembly', count=1, w=1, h=1,
         back='CardBack_AoSF_Assembly',
         land=False, game='AoS', label='Attrition Covert Assembly',
         card='Covert Assembly'),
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
    # The ninth Assembly. Printed in AoS's own stylesheet so all nine are
    # one card format - see generator/build_aos.py - but it ships with the
    # campaign, so it is an NRJ deck here.
    dict(key='NRJ_AoS_CovertAssembly', count=1, w=1, h=1, back='unique',
         land=False, game='NRJ', label='Covert Sensor Array',
         card='Covert Sensor Array'),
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
