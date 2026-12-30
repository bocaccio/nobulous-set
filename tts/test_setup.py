"""RUN the mod's Lua against a stubbed Tabletop Simulator, and count cards.

    python3 test_setup.py        # exit code = number of failed assertions

`lupa` embeds a real Lua, so the setup script does not have to be read and
believed - it can be executed. This stubs the slice of the TTS object API
the setups use (bags, decks, takeObject, putObject, shuffle, and a Wait
that fires immediately) and then presses every setup button at all four
difficulties and all four tiers: 64 setups.

WHY THIS EXISTS. The setups stopped being announcements on 2026-11-09 and
started performing the printed mixes, which means they can now be wrong in
a way no amount of reading catches - a deck short by one card at Nobulous
and right at Standard. The alternative was a human counting four decks at
sixteen combinations.

COUNTS ARE NOT ENOUGH, and the tier assertions below are the reason this
file is longer than it looks like it should be. BAT Tier II takes 6
ordinary Splices out and puts 6 Modifications in: a Tier II that did
nothing at all leaves exactly the same number of cards. So the tier checks
name the cards rather than counting them.

NOT A SUBSTITUTE FOR TTS. This runs Lua 5.4 and Tabletop Simulator runs
MoonSharp, a 5.2 dialect; this proves the script parses and that its card
arithmetic is right, not that TTS will spawn the objects on time. The
sequencer's frame delays are exactly what a stub cannot test, so HANDOFF
step 6 still wants a human at the table.
"""
import hashlib
import io
import heapq
import json
import os
import random
import re
import sys

# PINNED TO 5.4, AND THE PIN IS THE POINT. lupa 2.8 defaults to its new
# Lua 5.5 binding, and on that binding it intermittently hands the script
# an unbound function where a bound method belongs: every pack-up step
# then dies on "'function' object has no attribute 'getName'" and cards
# stay on the table. That cost most of an afternoon, because it looked
# exactly like a mod bug - rare, order-dependent, and always in the same
# feature. Measured across repeated runs: 5.4 and 5.3 are clean, 5.5
# fails in about one process in four, and 5.2 - the closest to the
# MoonSharp dialect TTS really runs - fails every time. So 5.4,
# explicitly. Never plain lupa.LuaRuntime, which follows the default.
from lupa import lua54 as lupa

HERE = os.path.dirname(os.path.abspath(__file__))
SAVE = os.path.join(HERE, "NobulousSet.json")

# Which decks are landscape, so a footprint can be the right way round.
sys.path.insert(0, HERE)
from decks import DECKS
# BOTH NAMES. A card is named for one of its kind - a card of Time
# Slots is a Time Slot - so a footprint looked up by the card's name
# found nothing and the whole layout check quietly skipped it.
LAND = {}
ONE = {}
for _d in DECKS:
    LAND[_d["label"]] = bool(_d.get("land"))
    LAND[_d.get("card", _d["label"])] = bool(_d.get("land"))
    ONE[_d["label"]] = _d.get("card", _d["label"])

# A STACK THE SCRIPT BUILDS, WHICH decks.py CANNOT KNOW ABOUT. The
# Imposter setup shuffles every Tier III card you did not retain into
# one face-down deck and names it Candidates, so there is no printed
# deck of that name to read an orientation off. Portrait here because
# twelve of the eighteen are, and footprints() turns it by its own yaw.
# Not registering it would have been worse than registering it wrong:
# is_card() would call a deck of 11 cards "not a card" and drop it out
# of the overlap and off-the-felt checks without saying so.
LAND["Candidates"] = False

# WHICH DECKS HAVE NO CARD BACK AT ALL, derived and never typed. A deck
# with back='unique' is DUPLEX: its "back" sheet is a second GAME FACE,
# the Overheated side of a Program, the B side of a Lab Rat, the Targets
# on an Assembly. Turning such a deck over does not conceal it. It shows
# the same card on its other side, which is a state the game has not put
# it in and reads as a legal card - so a wrong face is INVISIBLE in a way
# a wrong back never is.
#   READ OFF decks.py SO A NEW DUPLEX DECK IS COVERED THE DAY IT LANDS,
# and under both names, because a card of a deck is named for one of its
# kind and a Program card is a "Routine Program" to the table.
DUPLEX = set()
for _d in DECKS:
    if _d.get("back") == "unique":
        DUPLEX.add(_d["label"])
        DUPLEX.add(_d.get("card", _d["label"]))


def is_card(o):
    """A card or a deck of them - not the overlay, the panel or a die."""
    base = o.name.rstrip("0123456789").strip()
    return LAND.get(base, LAND.get(o.name)) is not None


# Which markers a setup deliberately stands on a card.
ON_CARD = {"BAT": ("Recovery", "Red")}

# READ OUT OF THE LUA, NOT TYPED HERE. These were a hand-copy of
# BAT_DIFF and NAP_DIFF until 2026-11-12, when Standard's Setback count
# went 3 -> 2 and the harness reported the MOD wrong - "got 2, want 3" -
# because the only thing that had changed was the copy going stale. A
# second table of the same numbers is not a check, it is a second thing
# to update.
def _diff_column(name, at):
    src = io.open(os.path.join(HERE, "lua.lua"), encoding="utf-8").read()
    row = re.search(r"^%s = \{(.+?)\}\s*$" % name, src, re.M)
    if not row:
        raise SystemExit("no %s table in lua.lua" % name)
    out = {}
    for lvl, nums in re.findall(r"(\w+) = \{([^}]*)\}", row.group(1)):
        out[lvl] = int(nums.split(",")[at])
    return out


BAT_SPECIMENS = _diff_column("BAT_DIFF", 0)
NAP_SETBACKS = _diff_column("NAP_DIFF", 1)


class TextTool(object):
    """A 3DText's text, which the pile counters rewrite.

    Without this the counters raised inside a setup step, pump() caught
    it, said 'Setup error', and the harness reported 0 failed - because
    nothing read what the setups said. Both halves of that are fixed
    here.
    """

    def __init__(self, owner):
        self.owner = owner

    def setValue(self, s):
        self.owner.text = s

    def getValue(self):
        return self.owner.text


class Obj(object):
    """A deck, a card or a bag. Decks and bags hold other Objs."""

    def __init__(self, world, guid, name, kids=None, bag=False):
        self.world, self.guid, self.name = world, guid, name
        self.kids = list(kids or [])
        self.bag = bag
        self._pos = (0.0, 0.0, 0.0)
        self.placed = None
        self.rot = None
        self.value = None
        # THE NUMBERS A DISC CAN REST ON, value -> angle, filled
        # from the save for the Dial. TTS turns an object off this
        # table when the script hands setRotationValue a number,
        # and a stub without it cannot tell that turn from no turn
        # at all - which is how 2026-12-07 got past this file.
        self.rotvals = {}
        self.text = ""
        self.desc = ""
        self.scale = (1.0, 1.0, 1.0)
        # A DIE IS A BLOCK; EVERYTHING ELSE HERE LIES FLAT. Set from the
        # save for the dice, so getBounds below can tell the one kind of
        # object that is as tall as it is wide from the cards, the Chip,
        # the Dial and the table overlays, which are all plates.
        self.solid = False
        self.locked = False
        self.TextTool = TextTool(self)
        self.custom = {}
        self.buttons = []
        # The Alt view's angle, which only landscape cards carry.
        self.alt_view_angle = None
        self.dead = False
        # IN A BAG. getObjectFromGUID does not reach inside a container
        # in TTS, and getAllObjects does not list what is in one - so a
        # marker a setup has stowed is gone until something goes and
        # looks for it, which is the whole point of the stowing.
        self.bagged = False

    def getName(self):
        return self.name

    def getGUID(self):
        return self.guid

    def getData(self):
        """The object's save entry - the script reads SidewaysCard off it.

        decks.py says which decks are landscape and build_mod.py writes
        the flag from the same field, so this answers from the source
        both of them use rather than from a copy.
        """
        base = self.name.rstrip("0123456789").strip()
        return self.world.lua.table_from(
            {"SidewaysCard": bool(LAND.get(base, LAND.get(self.name)))})

    # WHICH WAY UP IT IS LYING. FACEDOWN is {0, 180, 180} and FACEUP is
    # {0, 180, 0}, so the z is the whole answer. The stub had no notion
    # of this at all, which meant the Alt-angle code could be called in
    # every test and do nothing in all of them.
    @property
    def is_face_down(self):
        z = (self.rot or (0.0, 0.0, 0.0))[2]
        return 90.0 < (float(z) % 360.0) < 270.0

    def getQuantity(self):
        # TTS answers -1 for a single card, which is why the Lua has its
        # own count() rather than trusting this.
        #
        # A CORPSE ANSWERS A RED LINE AND A CARD. count() is the first
        # thing anything asks of a deck handle, so this is where a
        # script that kept the wrong one gets found out.
        if self.dead:
            self._live("getQuantity")
            return -1
        return len(self.kids) if self.kids else -1

    def getRotation(self):
        # IT ANSWERS WHAT IT WAS TURNED TO. The stub answered zero
        # whatever had happened, so a script asking which way up
        # something is always heard "face up" - and the Chip, which
        # has two faces that are read differently, could not be
        # told apart from itself. setMarker and turnChip read this
        # too, and were reading a constant.
        r = self.rot or (0.0, 0.0, 0.0)
        return self.world.lua.table_from(
            {"x": float(r[0]), "y": float(r[1]), "z": float(r[2])})

    def getPosition(self):
        return self.world.lua.table_from(
            {"x": self.pos[0], "y": self.pos[1], "z": self.pos[2]})

    def getScale(self):
        return self.world.lua.table_from(
            {"x": self.scale[0], "y": self.scale[1], "z": self.scale[2]})

    # How tall a thing is, for getBounds. A die is 0.9 across at scale 1
    # - the figure w.die_half is built from - and a card, a tile and a
    # token are all plates.
    DIE_EDGE = 0.9
    FLAT_THICK = 0.08

    def getBounds(self):
        """The world-space box TTS answers. dropOnto reads this.

        THERE IS NO GRAVITY IN THIS HARNESS. A dealt card keeps the y
        the script let it go at - 3, or 1.2 for the Health track card -
        where TTS would have it resting on the felt a unit lower. So
        no height that comes out of here is TTS's height and none of
        them may be read as one.

        What it is good for is the RELATION dropOnto exists to get
        right: a die sent onto a card has to be let go above that
        card's top face rather than at the height of bare felt, and
        that comparison comes out the same way here as it does on the
        table. FLAT_THICK only has to be more than nothing, or a die
        let go at the card's own centre would read as clearing it.
        """
        g = self.world.lua.globals()
        base = self.name.rstrip("0123456789").strip()
        land = LAND.get(base, LAND.get(self.name))
        if self.solid:
            sx = sz = sy = self.DIE_EDGE * float(self.scale[0])
        elif land is not None:
            cw, cl = float(g.CARD_W), float(g.CARD_L)
            sx, sz = (cl, cw) if land else (cw, cl)
            sy = self.FLAT_THICK
        else:
            # A tile or a token: the overlays, the Chip, the Dial, the
            # readout, the panel. Square at twice its scale, which is
            # what TTS's unit tile measures, and flat.
            sx = sz = 2.0 * float(self.scale[0])
            sy = self.FLAT_THICK
        return self.world.lua.table_from(
            {"center": self.world.lua.table_from(
                {"x": self.pos[0], "y": self.pos[1], "z": self.pos[2]}),
             "size": self.world.lua.table_from(
                {"x": sx, "y": sy, "z": sz})})

    def setScale(self, s):
        self.scale = tuple(s.values()) if hasattr(s, "values") else tuple(s)

    @property
    def type(self):
        """What TTS calls this: the thing you ask BEFORE getObjects.

        EVERY LEAF HERE IS A "Card", the overlay and the counters
        included, where TTS would answer Tile and 3D Text. That is
        harsher than the real thing and it stays that way: a second
        `type` was added above this one that told them apart, Python
        kept the LAST definition in the class body, and the finale
        sweep - written against the kinder one - bagged the NAP
        overlay. Nothing in lua.lua may decide what an object is from
        this string alone; isGameCard() asks DECK_OF instead.
        """
        if self.bag:
            return "Bag"
        return "Deck" if self.kids else "Card"

    def getObjects(self):
        # IT LOGS AND HANDS BACK NOTHING, the way TTS does - it does not
        # raise. That is the whole trap: `o.getObjects and
        # o.getObjects()` is not a guard, because the method exists on
        # every object and only the call is wrong; and pcall around it
        # buys nothing either, because what you are trying to avoid is
        # a message, not an error. Jon's chat filled with one red line
        # per die on every load, twice, through both of those.
        #
        # The stub used to answer an empty list here and say nothing,
        # which is what let the bad call look fine for months.
        if self.type not in ("Bag", "Deck", "Infinite"):
            self.world.errors.append(
                "[%s] Lua Error <getObjects>: Attempting to call"
                " getObjects() on an object that does not support"
                " getObjects()" % self.name)
            return self.world.lua.table_from([])
        return self.world.lua.table_from(
            [self.world.lua.table_from({"nickname": k.name, "guid": k.guid})
             for k in self.kids])

    def shuffle(self):
        self.world.shuffled.add(self.name)
        self.world.rng.shuffle(self.kids)

    def setLock(self, lock=None, *a):
        # RECORDED. The Time Slots are locked after they land, and a
        # lock the stub threw away is a lock nothing can check.
        self.locked = bool(lock)

    def setName(self, n):
        if self._unborn('setName'):
            return
        self.name = n

    # ---------------------------------------------- the rulebook's corner
    # A Custom_PDF carries the URL it is showing, takes buttons the way
    # the panel does, and RESPAWNS when reloaded. The last of those is
    # the trap: reload destroys the object and hands back a new one, so
    # a script that keeps its old reference is holding a corpse and
    # every call on it is a red line in Jon's chat. The stub had none of
    # this - getObjectFromGUID answered nil for the Rulebook, showRules
    # returned on its first line, and nothing about the rules in the
    # corner was ever exercised.
    def setCustomObject(self, spec):
        self._live("setCustomObject")
        self.custom = dict(spec.items()) if hasattr(spec, "items") else dict(spec)

    def reload(self):
        self._live("reload")
        fresh = Obj(self.world, self.guid, self.name)
        fresh.pos, fresh.rot, fresh.locked = self.pos, self.rot, self.locked
        fresh.custom = dict(self.custom)
        self.dead = True
        self.world.byguid[self.guid] = fresh
        if self.world.table.get(self.guid) is self:
            self.world.table[self.guid] = fresh
        return fresh

    def clearButtons(self):
        self._live("clearButtons")
        self.buttons = []

    def createButton(self, spec):
        self._live("createButton")
        self.buttons.append(
            dict(spec.items()) if hasattr(spec, "items") else dict(spec))

    # WHEN THE OBJECT WAS PUT WHERE IT IS, recorded on every
    # assignment rather than only in setPosition. takeObject writes
    # .pos straight onto the object it creates, which is exactly how
    # a deck comes to be sitting in the staging band - so a setter
    # that only setPosition went through dated nothing that mattered.
    # putObject reads this to tell a container that has had time to
    # fall from one that was put there this frame.
    @property
    def pos(self):
        return self._pos

    @pos.setter
    def pos(self, p):
        self._pos = p
        self.placed = self.world.frame

    def _live(self, call):
        """TTS logs and carries on when you touch a destroyed object."""
        if self.dead:
            self.world.errors.append(
                "[%s] Lua Error <%s>: object has been destroyed"
                % (self.name, call))

    def setDescription(self, d):
        self.desc = d

    def getDescription(self):
        return self.desc

    def _unborn(self, call):
        """A deck TTS has just built will not take a transform yet.

        THE BUG AT JON'S TABLE, 2026-11-13. The Imposter's Candidate
        deck is merged out of three family decks and then placed, and
        it came out standing UPRIGHT in the back corner, over the edge
        of the felt and covering its own printed label: the
        setPosition had taken and the setRotation had not. Same frame,
        same object, one call honoured and one dropped.

        lua.lua has paid for this three times - a card that receives a
        card is destroyed and replaced, a deck cut to one card
        respawns a couple of units off its mark, and snapFirst exists
        because a setPosition in the same step landed at x -21.72
        instead of -19.50 - and every one of those was found at the
        table, because the stub's objects took a transform the instant
        they were given one. So now they do not: a deck born of a put
        ignores position, rotation and name until the next frame, and
        the fix is what lua.lua already does everywhere else, which is
        to find the deck again a step later.

        DROPPED SILENTLY, the way TTS drops it. Recording an error
        would make this fail the "no red lines" assertions instead of
        the ones about where the cards are, and where the cards are is
        the thing that was wrong.
        """
        return getattr(self, "born", None) == self.world.frame

    def setPosition(self, p):
        # RECORDED, not thrown away. The stub ignored every position, so
        # each overlapping row this mod has had - the Lab Rat behind its
        # neighbours, the Time Slots stacked on each other - was invisible
        # to a harness that reported 0 failed.
        if self._unborn("setPosition"):
            return
        self.pos = tuple(p.values()) if hasattr(p, "values") else tuple(p)

    def setPositionSmooth(self, p, *a):
        # TTS takes (position, collide, fast); the stub took one
        # argument, so every call through it threw and the step that
        # placed the markers died without placing anything.
        self.setPosition(p)

    def setRotation(self, r, *a):
        # RECORDED. The Chip is turned rather than set to a value, so a
        # thrown-away rotation is a dial nobody can check: it was turned
        # to the wrong colour through two builds.
        #
        # AND NOT IN THE FRAME A MERGE BUILT THIS DECK - see _unborn,
        # which is the trap that stood the Candidate deck on its edge.
        if self._unborn('setRotation'):
            return
        self.rot = tuple(r.values()) if hasattr(r, "values") else tuple(r)

    setRotationSmooth = setRotation

    def setRotationValue(self, v):
        """TTS turns the object to that number's own face.

        THE VALUE AND THE ANGLE MOVE TOGETHER. That is the whole
        reason lua.lua turns the Dial this way and not by angle,
        and a stub that recorded only the value would pass a
        script that never turned the disc at all.
        """
        self.value = v
        _y = self.rotvals.get(int(v)) if self.rotvals else None
        if _y is not None:
            _r = self.rot or (0.0, 0.0, 0.0)
            self.rot = (_r[0], _y, _r[2])

    def getRotationValue(self):
        """What a dial is resting on, which is what TTS reports.

        setRotationValue records it, and so does the turn it makes.

        0 WHEN NOTHING SET ONE, AND NOT None, 2026-12-07. This
        answered None for a disc the script had turned with
        setRotation alone, which is a thing TTS does not do: the
        real table answered 0. One wrong answer here hid a real bug
        for as long as the dial has existed - dialRead took the 0,
        because 0 is a true Health once a battle is running, and
        the Tyrant battle opened on a dead Prototyrant while every
        assertion in this file passed. A stub is only worth the
        bugs it can still show you.
        """
        _v = getattr(self, "value", None)
        return 0 if _v is None else _v

    def takeObject(self, spec):
        keys = set(spec.keys())
        if self.dead:
            self._live("takeObject")
            return None
        if not self.kids:
            raise RuntimeError("takeObject from an empty %r" % self.name)
        want = spec["guid"] if "guid" in keys else None
        if want:
            hit = [k for k in self.kids if k.guid == want]
            if not hit:
                raise RuntimeError("no %s inside %s" % (want, self.name))
            k = hit[0]
        else:
            k = self.kids[0]
        self.kids.remove(k)
        k.bagged = False
        # A DECK OF ONE CARD IS A CARD, AND IT MOVES WHEN IT BECOMES
        # ONE. Taking the second-to-last card destroys the deck and
        # respawns its final card, and TTS does not put it back exactly
        # where the deck stood: on Jon's table Morning came to rest at
        # x -21.72, z 5.95 having been placed at -19.50, 6.05, while
        # the cards takeObject itself placed were exact. That offset is
        # reproduced here so the correction is tested rather than
        # assumed.
        if len(self.kids) == 1 and not self.bag:
            self.pos = (self.pos[0] - 2.22, self.pos[1], self.pos[2] - 0.10)
            if self.world.collapse:
                # AND THE DECK IS GONE, NOT MERELY SHORTER. The handle a
                # script is holding is a corpse from here on: TTS destroys
                # the deck and respawns that last card under the card's own
                # GUID and nickname, which is why column() ends in
                # snapFirst(label, ...) and looks the card up by NAME.
                #
                # THE STUB KEPT THE CARD INSIDE A LIVE DECK for as long as
                # it has existed, so anything a setup did with the handle
                # afterwards - putHome above all - passed here and did
                # nothing at the table. That is what left a Master Adept
                # card at OFF on 2026-12-29 with 2880 assertions green.
                last = self.kids[0]
                last.pos, last.rot = self.pos, self.rot
                last.bagged = False
                self.kids = []
                self.dead = True
                self.world.byguid[last.guid] = last
                if self.world.byguid.get(self.guid) is self:
                    del self.world.byguid[self.guid]
                if self.world.table.get(self.guid) is self:
                    del self.world.table[self.guid]
                if last.guid not in self.world.markers:
                    self.world.table[last.guid] = last
        if "position" in keys:
            k.setPosition(spec["position"])
            # DEALT ONTO SOMETHING THAT IS ALREADY THERE. A card
            # dropped on a deck joins it, so a deck parked on the point
            # every takeObject drops at eats whatever passes through -
            # which is what OFF being pad(3) did to AoS: a correct
            # 8-card Program deck, and five of its own cards left lying
            # in the staging band beside it.
            #
            # Measured rather than named: this fails for any pair of
            # places that overlap, not just for the pair that was wrong.
            self.world.land(k)
        # AND THE ROTATION IT WAS ASKED FOR. The stub threw this away,
        # which is exactly the thing that went wrong at the table: a
        # deck whose contained cards carried their own rotation handed
        # every drawn Assignment back upside down, and nothing here
        # could see it. A card drawn with a rotation has that rotation.
        if "rotation" in keys:
            k.setRotation(spec["rotation"])
        # A MARKER TAKEN BACK OUT OF A BAG IS A MARKER AGAIN, not a
        # dealt card. w.table is what a setup has put out and what
        # Pack up has to clear; the dice and the two faces live in
        # their own index and are never in both.
        if k.guid not in self.world.markers:
            self.world.table[k.guid] = k
        if "callback_function" in keys and spec["callback_function"] is not None:
            spec["callback_function"](k)
        return k

    def putObject(self, other):
        if other is None:
            raise RuntimeError("putObject(nil) into %r" % self.name)
        # ONE CONTAINER REFUSING A RUN OF PUTS, which one-in-N cannot
        # express. gatherInto's last resort is the bag: after eight
        # refusals it stops asking and files the card instead, and
        # reaching that needs ONE deck to refuse eight times running
        # while the bag that takes the card still works. Turning
        # `lossy` down to 1 refuses the bag's puts too, so putHome
        # achieves nothing there and dropping it changed no assertion
        # at all - measured 2026-11-12, which is why this exists.
        # AND ONLY WHEN IT HAS HAD TIME TO FALL. A deck created above
        # the table and merged into in the SAME frame has not moved
        # yet, which is what AoS does with the Specialized Programs -
        # three deals and two merges in one step - and it works. The
        # Imposter setup dealt in one step and merged two steps later,
        # sixteen frames of falling, and that is the one that came out
        # wrong. So the test is "above the table and placed there
        # before this frame", not "above the table".
        # EITHER SIDE OF THE MERGE WILL DO. The receiver falling is
        # the obvious half; a DECK being put, left in the band a step
        # ago and dropping, is the half that actually bit - the
        # Imposter setup's second family of a shape. A single card in
        # transit is not this: every takeObject in the mod drops its
        # card at OFF on the way somewhere, and that is the staging
        # band working as designed.
        for who, n in ((self, len(self.kids)), (other, len(other.kids))):
            if (n > 1 and who.pos[1] > 4.0
                    and who.placed != self.world.frame):
                self.world.midair.append(
                    (self.name, round(who.pos[1], 2), other.name))
                break
        jam = self.world.jam.get(self.name)
        if jam:
            self.world.jam[self.name] = jam - 1
            return other
        # A DESTROYED RECEIVER TAKES NOTHING. Without this the corpse a
        # card-to-card put leaves behind builds a SECOND deck out of
        # the next card handed to it, which is a card quietly leaving
        # the deal and no red line to say so.
        if self.dead:
            self._live("putObject")
            return other
        # AND A DESTROYED PASSENGER IS NOT PUT EITHER. TTS cannot file a
        # corpse into a bag; the stub could, and what came back out was
        # an EMPTY DECK under the dead deck's own nickname - findDeck
        # found it by name, deckOut took it out onto the felt, and the
        # husk then stood there counting as a card of the family that
        # was really in the bag. One press of the character button at a
        # jammed deck read four Apprentices in a game that has three.
        if other.dead:
            other._live("putObject")
            return other
        if self.world.lossy:
            # TTS DROPS OBJECTS FED TO A CONTAINER FASTER THAN IT ANIMATES
            # THEM. One pass of pack-up over twenty cards left exactly one
            # on the table every time, and the stub could not see it
            # because a Python list never refuses an append. Refusing one
            # in N reproduces the bug, so the fix for it stays tested.
            #
            # A DECK REFUSES TOO, AND ONE DIAL SAYS SO FOR BOTH. This had
            # a second dial for a day, lossy_decks, off by default,
            # because turning deck refusal on for the whole suite failed
            # nine assertions beyond the one it was added for. Every one
            # of those nine was the same mod bug wearing a different
            # hat - gatherInto made exactly ONE attempt when the receiver
            # was a single card, and moveN and merge made one at
            # anything - so the dial was measuring the fix's absence and
            # calling it a different question. The nine were:
            #
            #   NAP/BAT/AoS t0 and t3 dealt a different table on the
            #   second setup (29-card Assignment deck, one Time Slot of
            #   three, Specimens and Programs left in the band);
            #   AoS lost Element Mats until spread() took from an empty
            #   deck; FINF Increase 3 hid one or two cards of the three;
            #   and a pile of four came back three.
            #
            # With the fix in they pass with refusal on, so there is one
            # dial again and a deck is as lossy as a bag. See
            # gather_assertions and lua.lua's gatherInto.
            self.world.puts += 1
            if self.world.puts % self.world.lossy == 0:
                return other
        self.world.table.pop(other.guid, None)
        other.bagged = True
        into = self
        if not self.kids and not self.bag:
            # A CARD THAT RECEIVES A CARD BECOMES A DECK OF BOTH. The
            # stub kept the receiver as the container and dropped its
            # own face, so a deck built out of loose cards came back one
            # card short - and the one it lost was the first one, which
            # is the card the deck was built on. Rebuilding the
            # Opportunities out of the box after a game lost Opportunity
            # 5 every single time, silently.
            # ...AND THE DECK IS A NEW OBJECT. TTS gives it a fresh
            # GUID and the card keeps its own inside it, which is what
            # anything holding that GUID depends on: putHome retries by
            # GUID until the object is gone from the table, and with
            # the id left on the container a retry found the deck the
            # card had just been gathered into and put the whole deck
            # in the bag.
            # ...AND THE RECEIVER IS DESTROYED BY IT. This is the half
            # the stub kept getting wrong in the caller's favour: it
            # turned THIS object into the new deck, so the handle the
            # script was holding went on working, and every line of
            # lua.lua written to follow the deck instead was untestable
            # here. Measured 2026-11-12, with the lenient stub put back
            # and one line of the fix dropped at a time: deckOut's two
            # gather loops losing the reassignment, and liveDeck losing
            # the look inside decks, all three passed 0 failed. Against
            # this version the same three fail 12, 8 and 22.
            #
            # TTS respawns the card inside the deck under its own GUID
            # and leaves the old reference a corpse, so that is what
            # happens here: a fresh object carries the card into the
            # deck, another is the deck, and this one is marked dead.
            was, nick = self.guid, self.name
            # ...AND IT HAS NO NAME. A deck TTS builds for you out of
            # loose cards carries no nickname at all - the cards keep
            # theirs inside it - and the stub gave the container the
            # first card's name, which made every gathered deck look
            # like something homeBox could place. It cannot: putHome
            # read "" , found no bag for it and quietly did nothing, so
            # the three unused Setbacks stayed in the staging band at
            # dead centre of the bottom edge, face down and wearing the
            # Assignment back.
            into = Obj(self.world, was + "#deck", "")
            into.pos, into.rot = self.pos, self.rot
            # AND IT IS A FRAME OLD BEFORE IT WILL TAKE A TRANSFORM.
            # See Obj.setRotation: this is the trap that stood the
            # Imposter's Candidate deck on its edge.
            into.born = self.world.frame
            inner = Obj(self.world, was, nick)
            inner.pos, inner.rot = self.pos, self.rot
            if self.world.table.get(was) is self:
                del self.world.table[was]
            self.world.table[into.guid] = into
            self.world.byguid[into.guid] = into
            self.world.byguid[was] = inner
            into.kids.append(inner)
            self.dead = True
        if other.kids and not into.bag:
            into.kids.extend(other.kids)     # deck into deck merges, as TTS does
            other.kids = []
        else:
            into.kids.append(other)
        return other


class World(object):
    def __init__(self, lua):
        self.lua = lua
        self.byguid = {}
        self.table = {}        # guid -> object currently out on the table
        # DOES A DECK CUT TO ONE CARD STOP BEING A DECK? It does at the
        # table - TTS destroys it and respawns the last card under that
        # card's own GUID - and this stub kept the card inside a live
        # deck for as long as it has existed, so every script that held
        # the handle afterwards passed here and did nothing there. That
        # is what left a Master Adept card at OFF on 2026-12-29, with
        # 2880 assertions green: putHome was filing a corpse.
        #
        # ON EVERYWHERE SINCE THAT DAY, and turning it on cost 64
        # assertions across six setups - every one of them a real thing
        # the table does and this file could not see:
        #
        #   moveN filed a corpse whenever it left a remainder of ONE, so
        #   NAP left a Setback standing in the air at every rung - the
        #   one case lua.lua had WRITTEN DOWN and declined to fix;
        #   deckOut's setName is refused on a deck TTS built in the same
        #   frame, so a rebuilt deck was nameless, the label read '' and
        #   column dealt NOTHING - three Time Slots became none on the
        #   second setup of a session, and the nameless deck was one no
        #   box would take;
        #   snapFirst hunted the card a deal leaves behind by POSITION,
        #   within 6.0 of a slot a rebuilt deck never reaches, so Time
        #   Slot 1, Lab Rat 1 and Element Mat 1 sat in the staging band;
        #   and a DESTROYED deck could be filed into a bag here, which
        #   TTS cannot do - what came back out was an empty husk under
        #   the dead deck's nickname, counting as a card of a family
        #   that was really in the bag.
        #
        # WHAT IS LEFT IS ONE CARD UNDER TOTAL REFUSAL, which is not a
        # state TTS is ever in; char_bag_assertions asserts that it does
        # not accumulate and that one working press clears it.
        self.collapse = True
        self.said = []
        # What TTS would have printed in red. Not exceptions: TTS logs
        # a bad API call and carries on, so nothing fails on its own.
        self.errors = []
        self.shuffled = set()
        self.markers = {}      # the dice and the Chip, by GUID
        # A HEAP OF (due frame, order, fn), NOT A LIST. drain() runs
        # them in time order, so a callback that asked for 6 frames
        # really does run before one that asked for 10 - see install().
        self.pending = []
        self.frame = 0          # frames since this world was built
        self.waits = 0          # tie-break, so two due together keep order
        self.snaps = []         # Assignment spaces laid by a setup
        # PUTS MADE INTO A CONTAINER THAT WAS STILL IN THE AIR.
        #
        # pad() is the staging BAND at y 14 and a deck left there is a
        # deck FALLING: TTS will not reliably take a put into one, and
        # whatever the script thinks it merged is still lying where it
        # was dealt. The campaign Imposter setup dealt all three Tier
        # III families to pads and merged them a step later - at Jon's
        # table the corner came out empty with two of them at the
        # bottom edge, and every assertion passed, because this stub
        # has no physics and a deck at y 14 takes a put as happily as
        # one on the table.
        #
        # The standalone deal had been doing the same thing and got
        # away with it: cutOut calls snapFirst, which sets its deck
        # down at y 1.6 four frames in, so those decks were grounded
        # by the time the merge ran.
        self.midair = []
        # Every time a card was dealt onto something already standing
        # there. A card dropped on a deck joins it, so a deck parked
        # where cards are dropped eats them.
        self.landings = []
        self.card_half = 0.0
        # Refuse one container put in N - bag or deck alike, like TTS
        # does. ONE DIAL FOR BOTH: see putObject for the day there were
        # two of them and why there is not any more.
        self.lossy = 0
        self.puts = 0
        # Container name -> puts it still has to refuse. See putObject:
        # the limit case one-in-N cannot reach.
        self.jam = {}
        self.rng = random.Random(7)

    @property
    def dice(self):
        """Where the dice are NOW. A card dealt on top of one is a card
        dealt on top of one wherever the setup has just moved it to -
        and a marker a setup has stowed in a bag is not on the table
        at all, so nothing can be dealt onto it."""
        return [(o.pos[0], o.pos[2]) for o in self.markers.values()
                if not o.bagged]

    def land(self, k):
        """Record a card dealt on top of something already standing there.

        Two cards at the same point are one pile in TTS. The setups
        rely on that nowhere; every place they deal to is meant to be
        clear when the card arrives.
        """
        h = self.card_half
        # CARDS ONLY. The thing everything is dealt onto is the table
        # overlay, a 56-unit tile that is meant to be underneath.
        if not h or not is_card(k):
            return
        for o in self.table.values():
            if o is k or o.guid == k.guid or not is_card(o):
                continue
            if (abs(o.pos[0] - k.pos[0]) < h and abs(o.pos[2] - k.pos[2]) < h):
                self.landings.append((k.name, o.name,
                                      round(k.pos[0], 2), round(k.pos[2], 2)))

    def add(self, o):
        self.byguid[o.guid] = o
        for k in o.kids:
            self.byguid[k.guid] = k
        return o


def build(lua):
    """A world of four boxes, read from the save the build actually wrote."""
    w = World(lua)
    save = json.load(io.open(SAVE, encoding="utf-8"))
    seq = [0]

    def gid():
        seq[0] += 1
        return "card%05d" % seq[0]

    for o in save["ObjectStates"]:
        if o["Name"] != "Bag":
            continue
        decks = []
        for d in o["ContainedObjects"]:
            # NOT EVERYTHING IN A BOX IS A DECK. Three of the four
            # rulebooks wait in theirs, and a Custom_PDF has no cards
            # inside it - inventing one gave the NAP box a card called
            # "NAP Rules 1" that nothing could ever put anywhere.
            if d["Name"] not in ("Deck", "DeckCustom", "Card", "CardCustom"):
                leaf = Obj(w, d["GUID"], d["Nickname"])
                tr = d.get("Transform") or {}
                leaf.scale = (tr.get("scaleX", 1.0), tr.get("scaleY", 1.0),
                              tr.get("scaleZ", 1.0))
                if "CustomPDF" in d:
                    leaf.custom = dict(d["CustomPDF"])
                decks.append(w.add(leaf))
                continue
            cards = []
            for c in (d.get("ContainedObjects") or []):
                kid = Obj(w, gid(), c["Nickname"])
                # THE ANGLE IS IN THE SAVE, not set by a script at
                # load - so a card that is never turned over has to
                # start out holding it, or a check that the right one
                # is on the right card can only ever see the ones the
                # script has touched.
                kid.alt_view_angle = c.get("AltLookAngle")
                cards.append(kid)
            if not cards:                       # a one-card "deck"
                cards = [Obj(w, gid(), d["Nickname"] + " 1")]
                cards[0].alt_view_angle = d.get("AltLookAngle")
            one = Obj(w, d["GUID"], d["Nickname"], cards)
            one.alt_view_angle = d.get("AltLookAngle")
            # ITS REAL SCALE. The mat is sized at the table through the
            # panel, and a stub that said every object was scale 1 would
            # have let it report a 3-unit mat as 56.
            tr = d.get("Transform") or {}
            one.scale = (tr.get("scaleX", 1.0), tr.get("scaleY", 1.0),
                         tr.get("scaleZ", 1.0))
            decks.append(w.add(one))
        w.add(Obj(w, o["GUID"], o["Nickname"], decks, bag=True))
    # THE DICE ARE OBJECTS, NOT COORDINATES. They were a list of
    # positions, so getAllObjects never returned one, marker() answered
    # nil in every test, and setMarker - the whole of NAP's Chip and
    # Health / Strategy / Recovery placement - ran without placing
    # anything while the harness reported 0 failed.
    #
    # They are kept apart from w.table because they are not dealt and
    # are not packed away: pack-up sends them home and the table is
    # still bare, which is what "emptied the table" means.
    # HOW BIG A DIE IS, from the save. A die is about 0.9 across at
    # scale 1, and the clearance checks below had that 0.45 half-width
    # written into them - so the moment the dice were scaled up, every
    # check about what they touch was measuring a die that was no
    # longer on the table.
    w.die_half = 0.45 * max(
        [o["Transform"]["scaleX"] for o in save["ObjectStates"]
         if o["Name"] == "Custom_Dice"] or [1.0])
    # THE MARKERS ARE THE LOOSE THINGS A SETUP MOVES: the dice, and
    # the Chip. The Chip became a Custom_Tile the day it was given
    # a second face - a token carries only one image - so the type
    # is no longer what identifies it. Anything on the table that
    # is not a bag is one of these.
    # THE BOOK IN THE CORNER IS AN OBJECT TOO. It was not in this world
    # at all, so getObjectFromGUID answered nil for it, showRules
    # returned on its first line, and every run of this harness tested
    # a rulebook that was not there.
    # THE BOOK ON THE RAIL IS ON THE TABLE. The other three are in
    # their boxes and were added by the loop above; this is the one
    # the save stands out, which is what a fresh load shows.
    for o in save["ObjectStates"]:
        if o["Name"] == "Custom_PDF":
            b = Obj(w, o["GUID"], o.get("Nickname") or "Rulebook")
            b.custom = dict(o["CustomPDF"])
            b.pos = (o["Transform"]["posX"], o["Transform"]["posY"],
                     o["Transform"]["posZ"])
            b.locked = bool(o.get("Locked"))
            w.byguid[o["GUID"]] = b
            w.table[o["GUID"]] = b
    for o in save["ObjectStates"]:
        if o["Name"] in ("Custom_Dice", "Custom_Token") or (
                o.get("Nickname") in ("Chip",)):
            m = Obj(w, o["GUID"], o["Nickname"])
            m.pos = (o["Transform"]["posX"], o["Transform"]["posY"],
                     o["Transform"]["posZ"])
            # ITS REAL SCALE, AND WHETHER IT IS A BLOCK. getBounds
            # needs both: the dice are the only things on this table
            # that are as tall as they are wide, and how tall decides
            # how high a die standing on a card has to be let go.
            m.scale = (o["Transform"].get("scaleX", 1.0),
                       o["Transform"].get("scaleY", 1.0),
                       o["Transform"].get("scaleZ", 1.0))
            m.solid = o["Name"] == "Custom_Dice"
            # AND THE ANGLES IT CAN REST AT, for the Dial. FROM THE
            # SAVE, NOT FROM CHIP_DIAL, so the assertions that
            # compare a turned disc against CHIP_DIAL still compare
            # two files rather than one constant with itself;
            # dial_values() holds the save against CHIP_DIAL
            # separately, and the two together are the whole chain.
            m.rotvals = dict(
                (int(v["Value"]), float(v["Rotation"]["y"]))
                for v in o.get("RotationValues") or [])
            w.markers[o["GUID"]] = m
            w.byguid[o["GUID"]] = m
    if not w.table and not w.byguid:
        raise SystemExit("no bags in %s - run build_mod.py first" % SAVE)
    # THE SAVE IS WHERE THE LUA RUNS FROM, so a save built before the last
    # edit to lua.lua means this whole harness exercises a script that no
    # longer exists and reports 0 failed. That happened: keepChar was
    # rewritten and nine assertions passed against the previous version.
    live = io.open(os.path.join(HERE, "lua.lua"), encoding="utf-8").read()
    tail = save["LuaScript"]
    if not (tail.endswith(live) or tail.endswith(live.replace("\r\n", "\n"))):
        raise SystemExit("%s is older than lua.lua - run build_mod.py first"
                         % os.path.basename(SAVE))
    return w, save["LuaScript"]


def install(lua, w):
    g = lua.globals()
    def by_guid(guid):
        o = w.byguid.get(guid)
        return None if (o is not None and o.bagged) else o
    g.getObjectFromGUID = by_guid
    def all_objects():
        # ONLY Obj, AND BUILT BY INDEX. Returning lua.table_from(list)
        # intermittently put a bound method into the table the script
        # iterates - about one process in three - and every pack-up step
        # then died on "'function' object has no attribute 'getName'",
        # leaving cards on the table and reading exactly like a mod bug.
        # Nothing but Obj ever went into that list, so the method came
        # from the bridge, not from here. Filling a plain Lua table by
        # index sidesteps it.
        t = lua.eval("{}")
        n = 0
        for o in (list(w.table.values()) + list(w.markers.values())
                  + [b for b in w.byguid.values() if b.bag]):
            if isinstance(o, Obj) and not o.bagged:
                n += 1
                t[n] = o
        return t

    g.getAllObjects = all_objects
    g.broadcastToAll = lambda msg, col=None: w.said.append(msg)

    # JSON, WHICH TTS PROVIDES AND onSave/onLoad USE. A real round trip,
    # not a pass-through: STATE leaves as a string and comes back as a
    # fresh table, so a field restoreState forgets to copy is a field
    # this harness watches reset to its literal, exactly as the table
    # does. A stub that handed the same table back would pass whatever
    # restoreState did, including nothing.
    def _to_py(v):
        if type(v).__name__.endswith("_LuaTable"):
            keys = list(v)
            if keys and all(isinstance(k, int) for k in keys) and sorted(
                    keys) == list(range(1, len(keys) + 1)):
                return [_to_py(v[k]) for k in sorted(keys)]
            return dict((str(k), _to_py(v[k])) for k in keys)
        return v

    def _to_lua(v):
        if isinstance(v, dict):
            t = lua.eval("{}")
            for k, x in v.items():
                t[k] = _to_lua(x)
            return t
        if isinstance(v, list):
            t = lua.eval("{}")
            for i, x in enumerate(v):
                t[i + 1] = _to_lua(x)
            return t
        return v

    js = lua.eval("{}")
    js.encode = lambda v: json.dumps(_to_py(v), sort_keys=True)
    js.decode = lambda t=None: _to_lua(json.loads(t)) if t else None
    g.JSON = js
    # Global, for the snap points the NAP setup lays beside its Time
    # Slots. Recorded so the harness can count and place them.
    glob = lua.eval("{}")
    def set_snaps(pts):
        w.snaps = [] if pts is None else [
            (p["position"][1], p["position"][3]) for p in pts.values()]
    glob.setSnapPoints = set_snaps
    g.Global = glob
    # QUEUED, NOT CALLED. Running the callback immediately made the
    # script's sequencer a recursion - pump calls Wait.frames(pump),
    # which called pump - so a pack-up ran twenty-one Lua/Python frames
    # deep and intermittently stopped partway, leaving cards on the table
    # in about half of all runs. It read exactly like a mod bug. The
    # callbacks go in a queue that drain() runs flat.
    #
    # AND THE DELAY IS NOT DECORATION. This used to append to a plain
    # list, so every callback ran in the order it was CREATED and the
    # number of frames it asked for was discarded - which makes the
    # harness model one interleaving out of many, and not the one TTS
    # produces. A putHome retry asking for 6 frames, created before a
    # finfApply step asking for 10, ran BEFORE that step here and AFTER
    # it at the table.
    #
    # Both of the bugs Jon reported on 2026-11-12 are orderings of a
    # retry against a deal, so a model with no clock in it is a model
    # that cannot fail on either. One of them it did not: the FINF
    # cycle was green through the whole thing.
    def later(fn, n):
        w.waits += 1
        heapq.heappush(w.pending, (w.frame + max(0, int(n)), w.waits, fn))
    wait = lua.eval("{}")
    wait.frames = lambda fn, n=1: later(fn, n or 1)
    # Seconds, at the 60 fps TTS runs its own waits against.
    wait.time = lambda fn, t=0: later(fn, round(float(t or 0) * 60))
    g.Wait = wait
    # VECTOR, TAGGED. Every published example of alt_view_angle uses
    # Vector() and the plain {x, y, z} table is reported to error from
    # the console, so which of the two the script reaches for is worth
    # asserting rather than hoping. The tag is how a test can tell -
    # the fallback table does not carry it.
    g.Vector = lambda x, y, z: lua.table_from(
        {"x": float(x), "y": float(y), "z": float(z), "vector": True})
    # Player.Action.FlipOver, which is what F is. onObjectRotate is
    # documented for deliberate rotations and did not cover Jon's
    # flip, so the action event is one of the three ways in.
    g.Player = lua.eval("{Action = {FlipOver = 'FlipOver'}}")
    g.self = None                            # no panel, so refreshPanel returns
    # SEEDED. Lua 5.5 seeds math.random from the clock, so the setups
    # picked different cards every run and the harness disagreed with
    # itself about once in two - which is indistinguishable from a real
    # intermittent bug until you look.
    lua.execute("math.randomseed(20261109)")


class Panel(object):
    """A control-panel tile that records the buttons drawn on it.

    ControlPanel.png is 1473x520 and the tile is "Stretch": true, so the
    tile's local space is z +/-1 by x +/-2.833.

    WIDTH AND HEIGHT ARE HALF-EXTENTS, in thousandths of a local unit from
    the button's centre - width 1000 is two units across. Reading them as
    full extents is what put four 1080-wide buttons on a 1.15 pitch and
    made every row overlap, and the first version of this class repeated
    the same mistake (w / 2000.0), so it drew the overlap and called it
    fine. A bounds check cannot catch that on its own: the buttons were
    inside the tile. Only the buttons' positions RELATIVE TO EACH OTHER
    show it, which is what overlaps() is for.
    """

    HALF_Z = 1.0
    # READ FROM THE MAT, not copied from it. This was 1473/520 while the
    # mat was 2000 wide, so the harness measured the buttons against a
    # tile that no longer existed and failed 98 assertions about a panel
    # that was fine.
    _png = io.open(os.path.join(os.path.dirname(HERE), "images",
                                "ControlPanel.png"), "rb").read(24)
    HALF_X = (int.from_bytes(_png[16:20], "big")
              / float(int.from_bytes(_png[20:24], "big")))
    UNIT = 1000.0            # width units per local unit, half-extent
    GLYPH = 0.00095          # local units per glyph per point of font_size

    def __init__(self):
        self.buttons = []

    def getName(self):
        return "Control Panel"

    def clearButtons(self):
        self.buttons = []

    def createButton(self, spec):
        p = spec["position"]
        pos = list(p.values()) if hasattr(p, "values") else list(p)
        self.buttons.append({"label": spec["label"], "x": pos[0], "z": pos[2],
                             "hw": spec["width"] / self.UNIT,
                             "hh": spec["height"] / self.UNIT,
                             "font": spec["font_size"],
                             "fn": spec["click_function"]})

    def setLock(self, *a):
        pass

    def off_tile(self):
        return [b["label"] for b in self.buttons
                if abs(b["z"]) + b["hh"] > self.HALF_Z
                or abs(b["x"]) + b["hw"] > self.HALF_X]

    def overlaps(self):
        """Pairs whose rectangles intersect - what the player sees."""
        out = []
        for i, a in enumerate(self.buttons):
            for b in self.buttons[i + 1:]:
                if (abs(a["x"] - b["x"]) < a["hw"] + b["hw"]
                        and abs(a["z"] - b["z"]) < a["hh"] + b["hh"]):
                    out.append((a["label"], b["label"]))
        return out

    def overflowing(self):
        """Labels wider than the button drawn around them."""
        return [b["label"] for b in self.buttons
                if len(str(b["label"])) * b["font"] * self.GLYPH > 2 * b["hw"]]


def start(difficulty, tier, panel=None):
    lua = lupa.LuaRuntime(unpack_returned_tuples=True)
    w, src = build(lua)
    ALIVE.append((lua, w, panel))
    install(lua, w)
    lua.execute(src)
    g = lua.globals()
    # HOW WIDE A CARD IS, from the Lua the build generated, so the
    # "dealt onto something" check measures the card this mod deals
    # rather than a number written down here.
    w.card_half = float(g.CARD_W) * 0.9
    if panel is not None:
        g.PANEL = panel
    g.STATE.difficulty = difficulty
    g.STATE.tier = tier
    return w, g


def drain(w):
    """Run every queued Wait callback to completion, in time order.

    The clock only ever moves forward, and it moves to whatever is due
    next rather than a frame at a time: nothing in the mod polls, so a
    frame with no callback in it is a frame with nothing to model.
    """
    for _ in range(20000):
        if not w.pending:
            return
        due, _, fn = heapq.heappop(w.pending)
        w.frame = max(w.frame, due)
        fn()
    raise RuntimeError("the script's queue never settled")


def run(difficulty, tier, which):
    SETUPS[0] += 1
    w, g = start(difficulty, tier)
    {"BAT": g.setupBAT, "NAP": g.setupNAP,
     "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
    drain(w)
    return w


def deck(w, name):
    hit = [o for o in w.table.values() if o.name == name]
    return hit[0] if hit else None


def inside(w, deckname, label):
    """Cards whose name starts with `label`, inside the named deck."""
    d = deck(w, deckname)
    return len([c for c in (d.kids if d else []) if c.name.startswith(label)])


def names_of(label):
    """The deck's own name and the name one of its cards carries."""
    return (label, ONE.get(label, label))


def out(w, label):
    """CARDS of that deck on the table, not counting the container.

    spread() deals n-1 cards and leaves the last inside the deck object,
    so counting table objects by name counts the container AND the card
    still in it - which read as 7 Research Notes the first time.
    """
    n = 0
    for o in w.table.values():
        if any(o.name.startswith(x) for x in names_of(label)):
            n += len(o.kids) if o.kids else 1
    return n


# EVERY RUNTIME AND WORLD STAYS ALIVE. A World or a Panel referenced
# only from inside Lua was being collected by Python while Lua still
# held it, and the dangling wrapper read back as a function - which is
# why whole runs died on "'function' object has no attribute getName"
# only after a few dozen setups, and never in a short script. Holding
# them costs a few megabytes for the length of one test run.
ALIVE = []

FAIL = []
SKIPPED = []
RAN = [0]
SETUPS = [0]
PANELS = [0]


def want(tag, got, exp):
    # Counted, not computed: the printed total was 4 * 4 * 21 and went
    # stale the moment a twenty-second assertion was added.
    RAN[0] += 1
    if got != exp:
        FAIL.append("%s: got %r, want %r" % (tag, got, exp))


def footprints(w, lua):
    """Every object on the table as (label, x, z, half width, half depth).

    A landscape deck is the same card turned, so its footprint is the
    portrait one swapped. CARD_W and CARD_L come from the Lua the build
    generated, so this measures what the mod will actually deal.

    AND A DECK THE SETUP TURNS IS TURNED (2026-11-13). This read the
    orientation off the card LIST and nowhere else, so a stack the
    script lays on its side was still measured standing up - which is
    the Imposter's Candidate deck, a pile of all three Tier III
    families that lies turned in the back corner because ROW_CHAR is
    flush for a landscape card and 1.16 short for a portrait one. The
    yaw decides it when there is one; the card list is what answers for
    everything the setup leaves at FACEUP or FACEDOWN.
    """
    g = lua.globals()
    cw, cl = float(g.CARD_W), float(g.CARD_L)
    out = []
    for o in w.table.values():
        base = o.name.rstrip("0123456789").strip()
        land = LAND.get(base, LAND.get(o.name))
        # AND A STACK IS AS WIDE AS THE CARDS IN IT. The Imposter's two
        # Candidate stacks are both called Candidates and are not the
        # same shape - that is the whole reason there are two of them -
        # so a name cannot answer for either. Nothing else on any table
        # holds cards of a shape its own name disagrees with, so this
        # changes no other measurement.
        if o.kids:
            kid = o.kids[0].name.rstrip("0123456789").strip()
            if LAND.get(kid) is not None:
                land = LAND[kid]
        if land is None:
            continue                      # not a card: leave it alone
        yaw = round((o.rot or (0.0, 0.0, 0.0))[1]) % 180
        if yaw == 90:
            land = not land
        hw, hd = (cl / 2, cw / 2) if land else (cw / 2, cl / 2)
        out.append((o.name, o.pos[0], o.pos[2], hw, hd))
    return out


# How the felt measures, taken off a screenshot in which the dice - whose
# world positions this build set - give the scale. Generous rather than
# exact: this is here to catch a row dealt into the floor, not to shave
# half a unit off a margin.
FELT_X, FELT_ZMIN, FELT_ZMAX = 28.0, -18.0, 19.0


def layout_assertions():
    """No dealt card may sit on another, or off the felt.

    The stub threw positions away until now, so every overlap this mod has
    had - the Lab Rat behind its neighbours, the Time Slots stacked, the
    FINF card on top of a slot - was invisible to a harness reporting 0
    failed. Overlap is not visible in any one card's coordinates, only in
    the pairs, which is the same shape of bug as the control panel.
    """
    for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
        for tier in (0, 1, 2, 3):
            for which in ("BAT", "NAP", "AoS", "IMP"):
                t = "%s %s t%d layout" % (which, lvl, tier)
                lua = lupa.LuaRuntime(unpack_returned_tuples=True)
                w, src = build(lua)
                ALIVE.append((lua, w))
                install(lua, w)
                lua.execute(src)
                g = lua.globals()
                g.STATE.difficulty, g.STATE.tier = lvl, tier
                {"BAT": g.setupBAT, "NAP": g.setupNAP,
                 "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
                drain(w)
                fp = footprints(w, lua)
                want(t + " dealt something", len(fp) > 0, True)
                # A STEP THAT RAISES IS CAUGHT BY pump() AND ANNOUNCED,
                # and nothing read the announcement: the pile counters
                # went in raising on every NAP setup and the harness
                # reported 0 failed. Every setup, every difficulty,
                # every tier.
                # A BAD API CALL IS NOT AN ERROR IN TTS. It prints a
                # red line in the chat, attributed to the object, and
                # carries on - so nothing fails, nothing throws, and
                # the only symptom is a wall of red and a load that
                # takes its time. Jon saw one line per die, twice,
                # through two different attempts at a guard.
                want(t + " printed nothing in red",
                     w.errors[:2], [])
                want(t + " said no setup error",
                     [m for m in w.said if "Setup error" in m][:2], [])
                over = []
                for i, a in enumerate(fp):
                    for b2 in fp[i + 1:]:
                        if (abs(a[1] - b2[1]) < a[3] + b2[3] - 0.05
                                and abs(a[2] - b2[2]) < a[4] + b2[4] - 0.05):
                            over.append((a[0], b2[0]))
                want(t + " nothing overlaps", over[:3], [])
                off = [f[0] for f in fp
                       if abs(f[1]) + f[3] > FELT_X
                       or f[2] - f[4] < FELT_ZMIN or f[2] + f[4] > FELT_ZMAX]
                want(t + " nothing dealt off the felt", off[:3], [])
                # AND NOTHING IS LEFT IN THE AIR (2026-11-13). pad()
                # is the staging BAND at y 14, for an object in
                # transit between containers, and a deck left there
                # is a deck falling twelve units while the next step
                # reaches for it. The campaign Imposter setup dealt
                # all three Tier III families to pads and merged them
                # a step later: at Jon's table the corner came out
                # empty with two of them lying at the bottom edge,
                # and every assertion here passed, because the stub
                # has no physics and a deck at y 14 is a deck at the
                # right x and z.
                #
                # 4.0, AND THE RULEBOOK IS THE ONLY THING NEAR IT.
                # Every setup leaves its book on a stand at y 3.62
                # and nothing else above 3.5, so this has a clear
                # 10 units to the band it is watching for.
                air = sorted((round(o.pos[1], 2), o.name)
                             for o in w.table.values()
                             if o.pos[1] > 4.0 and is_card(o))
                want(t + " nothing is left in the air", air[:3], [])
                # AND NOTHING WAS PUT INTO SOMETHING IN THE AIR, which
                # is the half the resting place cannot show - see
                # World.midair. A deck dealt to the band, merged while
                # it falls and placed afterwards looks perfect here
                # and comes out wrong at the table.
                want(t + " nothing was merged into a falling deck",
                     w.midair[:3], [])
                # AND NO DUPLEX DECK IS DEALT ON ITS OTHER GAME FACE
                # (2026-12-15). The AoS Program deck was set FACEDOWN
                # from the day the mod was first built, and a Program's
                # "back" is its OVERHEATED side: every setup laid out a
                # pile of Programs that had already overheated, at every
                # rung, and 2713 assertions passed over it. Nothing read
                # the orientation of a dealt deck against whether that
                # deck HAS a back to show - is_face_down existed and was
                # asked only of one Lab Rat.
                #   IT WAS FOUND AT THE TABLE AND NOT HERE, which is the
                # argument for the check: the art was right, every URL
                # resolved, check_app_sync.py passed, and the one place
                # the mistake showed was a player looking at the felt.
                #   THE CLAIM IS UNIVERSAL AND HAS NO EXCEPTION LIST.
                # Every other duplex deck - the Rats, the Technicians,
                # the Apprentices, the Assemblies, the Covert one, the
                # Imposters - already names FACEUP at its own deckOut
                # call. A deliberate B side is dealt as a CARD during
                # play (see BAT_PROTO_FACES), not left as a turned deck
                # by a setup, so nothing here needs excusing. If a setup
                # ever does need to leave one turned, do not widen this:
                # give it its own named keep-list with the reason, the
                # way check_app_sync.py names the Covert forgery.
                #   IT MATCHES A DECK'S LABEL AND NOT A NUMBERED CARD,
                # WHICH IS THE WHOLE OF ITS SCOPE AND IS DELIBERATE. A
                # deck answers to 'Routine Programs' and a card to
                # 'Routine Program 3', and DO NOT "fix" this by
                # stripping the digits: a face-down CARD is the game's
                # own state - an overheated Program, a chosen B-side
                # character (showChar turns one on a.back) - and
                # flagging it would make the check fail on correct play.
                # A face-down DECK is never a state; it is six Programs
                # claiming to have overheated before the game began.
                turned = sorted(o.name for o in w.table.values()
                                if o.name in DUPLEX and o.is_face_down)
                want(t + " no double-sided deck is dealt on its back",
                     turned[:3], [])
                # MARKERS THAT ARE MEANT TO BE ON A CARD are not part
                # of the pool this is about. BAT's setup puts the
                # Recovery die on the active Rat's corner and the Red
                # die on whichever Rat drew it, which is a marking,
                # not a die left lying where a card was dealt.
                pool = [(o.pos[0], o.pos[2]) for o in w.markers.values()
                        if o.name not in ON_CARD.get(which, ())]
                on_dice = [f[0] for f in fp
                           for dx, dz in pool
                           if abs(f[1] - dx) < f[3] + w.die_half
                           and abs(f[2] - dz) < f[4] + w.die_half]
                want(t + " nothing dealt on top of the dice",
                     sorted(set(on_dice))[:3], [])
                # AND THE DICE FIT WHERE THEY LIE. Nothing checked the
                # row against itself or against the felt, so scaling
                # the dice up could have piled them on each other or
                # pushed the back row over the edge and still passed.
                home = sorted((round(float(v[1]), 3), round(float(v[2]), 3))
                              for v in g.DICE_HOME.values())

                def _piled(pts):
                    pts = sorted(set(pts))
                    return [(a, b2) for i, a in enumerate(pts)
                            for b2 in pts[i + 1:]
                            if abs(a[0] - b2[0]) < 2 * w.die_half - 0.02
                            and abs(a[1] - b2[1]) < 2 * w.die_half - 0.02]
                # EACH LAYOUT AGAINST ITSELF, not the two mixed. This
                # unioned where the dice ARE with where they LIVE, and
                # a setup that moves a marker off its home slot was
                # then compared against the empty slot it had just
                # left: BAT standing its Health and REC dice beside
                # the exhausted corner reported them piled on
                # Recovery's own vacant home, 1.2 away. Nothing is
                # ever at both at once. Checked separately, the live
                # table still cannot pile two dice and the idle
                # layout still cannot overlap two homes.
                piled = _piled(w.dice) + _piled(home)
                want(t + " no two dice sit on each other", piled[:2], [])
                # THE UNION IS RIGHT HERE, where it was wrong above:
                # every point is tested on its own, so a live
                # position and an idle home can be asked the same
                # question without being compared to each other.
                off = [p for p in sorted(set(w.dice) | set(home))
                       if abs(p[0]) + w.die_half > FELT_X
                       or p[1] - w.die_half < FELT_ZMIN - 0.6]
                want(t + " no die hangs off the felt", off[:2], [])
                # Four Assignment spaces beside every Time Slot, and
                # only for the game that has Time Slots.
                slots = [o.pos[2] for o in w.table.values()
                         if o.name.startswith("Time Slot")]
                # 4 beside every Time Slot, 2 for the cards the deck
                # reveals and 1 for the one you did not take, the
                # Apprentice in its corner, and the two piles down the
                # right. The bank is not conditional on the tier any
                # more: the mat prints its box at every tier, so the
                # space has to be there too.
                #
                # ONE FEWER SINCE 2026-12-10. The head of the right-hand
                # column held the FINF cards and had a snap of its own;
                # FINF left the game and the snap went with it, because a
                # snap is what makes the mat print a box and that box
                # would now outline a space nothing can land in.
                if which == "NAP":
                    # ...plus the Chip's circle beside each Time Slot.
                    exp = 4 * len(slots) + len(slots) + 2 + 1 + 1 + 2
                elif which == "BAT":
                    # TWO HALVES, A MIDDLE AND A ROW OF RATS, as of
                    # 2026-11-21. Each half draws four spaces - its
                    # pile, the two cards that pile reveals, its dice
                    # tray and its discard - and the middle seven: the
                    # Experiment it turned over, the pile that goes on,
                    # the Attack deck, the Attack discard, the banished
                    # dice, and the two cards the NRJ tiers deal.
                    #
                    # Then the places with no box of their own: a Rat,
                    # the two corners its markings stand in, its four
                    # dice, and the Experiment deck.
                    #
                    # It was a grid of four rows with twelve Splice
                    # spaces beside the Rats, and a snap point for each
                    # of the Health track's fifteen cells; the Rats hold
                    # no cards and there is no track card now.
                    #
                    # AND A REVEAL SPACE IS TWO, one under each card:
                    # both halves reveal two at a time, so a single
                    # snap in the middle of that box is a snap the two
                    # cards would have to share. Jon, 2026-11-22.
                    rows = int(g.BAT_ROWS)
                    cols = len(list(g.BAT_RAT_DICE.values()))
                    exp = 2 * 4 + 2 + 7 + (3 + cols) * rows + 1
                elif which == "AoS":
                    # The Technician, the four Program spaces, the
                    # Program discard, the Backdoor Routine stack and
                    # whatever a tier lays face-up beside it; THE
                    # ASSEMBLY OFFER across the middle row; and along
                    # the bottom the Programs finished with, the five
                    # element mats and the banished dice.
                    #   IT COUNTED AOS_BACKDOORS WHERE IT MEANT
                    # AOS_OFFER until 2026-12-15, and arrived at the
                    # right total because both were 6. The Backdoor
                    # Routines are ONE stack and one space; the offer
                    # is one space per Assembly. Cutting the offer to
                    # five is what separated the two numbers and made
                    # this read 21 against a table of 20.
                    #   AND 21 SINCE 2026-12-27, for the two spaces the
                    # attrition finale was dealing onto bare felt: the
                    # landscape PAYLOAD space left of the offer row, and
                    # a FIFTH space on the bottom row. That row is one
                    # row serving two phases now - four element mats in
                    # construction, five threats in the finale - so the
                    # mats' count is not what sizes it any more.
                    exp = (1 + 4 + 1 + 1 + 1 + int(g.AOS_OFFER)
                           + 1 + 1 + int(g.AOSF_THREATS) + 1)
                elif which == "IMP":
                    # The two candidate stacks and their discard in
                    # the back corner; the Dossier, five deployed
                    # spaces and what you have buried along ROW_MAIN;
                    # and the retained row, one space per card the
                    # caps allow.
                    exp = (3 + int(g.IMP_MAIN_N)
                           + sum(int(p[2]) for p in g.IMP_POOL.values()))
                else:
                    exp = 0
                want(t + " spaces laid", len(w.snaps), exp)
                if which == "NAP":
                    for sz in slots:
                        # The Assignment columns only: the discard and
                        # bank piles share a row with a Time Slot but
                        # are off to the right, past x 20.
                        want(t + " four spaces beside the slot at %.1f" % sz,
                             len([s for s in w.snaps
                                  if abs(s[1] - sz) < 0.05
                                  and s[0] < 20.0
                                  and s[0] > float(g.CHIP_X) + 0.5]), 4)
                        want(t + " and the Chip's circle at %.1f" % sz,
                             len([s for s in w.snaps
                                  if abs(s[1] - sz) < 0.05
                                  and abs(s[0] - float(g.CHIP_X)) < 0.05]), 1)
                    # ONE OF THEM DOES, ON PURPOSE. The Apprentice is
                    # dealt onto its own space so that the mat draws a
                    # box under it - that is what the box is for. Every
                    # other space is still somewhere you put a card
                    # rather than somewhere the setup already put one,
                    # and naming the one exception is what keeps that
                    # true: a second one appearing fails this.
                    #
                    # IT WAS TWO UNTIL 2026-12-10, the other being the
                    # FINF cards.
                    allowed = ("Apprentice",)
                    want(t + " no space lands on a dealt card",
                         [f[0] for f in fp for sx, sz in w.snaps
                          if abs(f[1] - sx) < f[3] - 0.1
                          and abs(f[2] - sz) < f[4] - 0.1
                          and not f[0].startswith(allowed)][:3], [])
                    # THE THREE STAT DICE, in a row under the Apprentice
                    # and centred on it, each showing the 2 that card
                    # prints. Nothing checked them at all before: the
                    # harness had no marker objects, so setMarker ran
                    # against nil and placed nothing.
                    #
                    # MEASURED AGAINST THE CARDS, NOT AGAINST STAT_Z AND
                    # STAT_PITCH. Written that way first, the three
                    # assertions read the same two constants the script
                    # had just used, so moving STAT_PITCH to 1.6 - or to
                    # anything at all - still passed. A predicate a
                    # constant can satisfy by being itself checks
                    # nothing.
                    by = dict((o.name, o) for o in w.markers.values())
                    three = [by[n] for n in ("Health", "Strategy",
                                             "Recovery")]
                    xs = [o.pos[0] for o in three]
                    zs = [round(o.pos[2], 3) for o in three]
                    app = [f for f in fp if f[0].startswith("Apprentice")]
                    want(t + " an Apprentice to measure from", len(app), 1)
                    ax, az, ahw, ahd = app[0][1:]
                    # THE FLOOR IS THE ROW, NOT A CARD, since 2026-12-10.
                    # This used to measure down to the FINF card dealt
                    # under the Apprentice; with that space empty the
                    # bound is where a card in the Morning row reaches,
                    # and every NAP card is landscape, so the
                    # Apprentice's own half depth is that depth.
                    fz, fhd = float(g.NAP_ROW_Z), ahd
                    want(t + " stat dice on one row", len(set(zs)), 1)
                    want(t + " stat dice left to right",
                         xs == sorted(xs) and len(set(xs)) == 3, True)
                    want(t + " stat dice evenly spaced",
                         round(xs[1] - xs[0], 3), round(xs[2] - xs[1], 3))
                    want(t + " stat dice centred on the Apprentice",
                         round(sum(xs) / 3.0 - ax, 3), 0.0)
                    want(t + " stat dice under the Apprentice, not beside",
                         (zs[0] < az, xs[0] > ax - ahw, xs[2] < ax + ahw),
                         (True, True, True))
                    # A die is about a unit across, so half of one plus a
                    # margin is what has to fit between the two cards.
                    want(t + " stat dice clear of both cards",
                         (round(az - ahd - zs[0], 3) > 0.6,
                          round(zs[0] - (fz + fhd), 3) > 0.6),
                         (True, True))
                    # DERIVED FROM THE SCRIPT'S OWN CONSTANTS since
                    # 2026-11-25. This read [2, 2, 2] and had been
                    # failing on all four rungs and all four tiers since
                    # NAP's re-peg raised REC from 2 to 3 on every
                    # Apprentice card - sixteen red lines that said
                    # nothing was wrong, and they are part of why a real
                    # AoS bug sat in this file unnoticed for a fortnight.
                    # A literal here has to be edited by whoever reprints
                    # the cards; NAP_START and NAP_REC_START cannot drift
                    # from what the setup actually lays down.
                    want(t + " stat dice read what the card prints",
                         [o.value for o in three],
                         [int(g.NAP_START), int(g.NAP_START),
                          int(g.NAP_REC_START)])
                    # And the Chip in the circle beside Morning, turned
                    # to 1 EXACTLY AS TYPING 1 TURNS IT - the calibrated
                    # colour angle, colour side up. It used to be turned
                    # through the number side's own table, so the dial
                    # the setup laid down and the dial you typed over
                    # were two different dials.
                    morning = sorted(
                        [f for f in fp if f[0].startswith("Time Slot")],
                        key=lambda f: -f[2])[0]
                    chip = by["Chip"]
                    first = str(g.ATTENTION[1])
                    want(t + " the Chip sits beside Morning",
                         (round(chip.pos[2] - morning[2], 3),
                          chip.pos[0] < morning[1] - morning[3] - 0.5),
                         (0.0, True))
                    want(t + " the Chip is turned to colour 1, colour"
                         " side up",
                         (chip.rot is not None
                          and round(chip.rot[1], 3) == round(
                              float(g.CHIP_FACE[first]), 3),
                          chip.rot is not None
                          and round(chip.rot[2], 3) == round(
                              float(g.CHIP_FACE_Z), 3)),
                         (True, True))
                    want(t + " ...and the trim control knows which"
                         " colour that is", int(g.STATE.chip), 1)


def panel_assertions():
    """Draw the panel in every state it can be in.

    The setup assertions leave PANEL nil, so refreshPanel returns at its
    first line and NOT ONE LINE of the panel code runs in them. Drawing it
    catches what a regex over the source cannot: a Lua error, a nil in a
    label, or a counter row that indexes a table that is not there.
    """
    for game in (None, "BAT", "NAP", "AoS", "IMP"):
        for tier in (0, 1, 2, 3):
            for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
                t = "panel %s t%d %s" % (game, tier, lvl)
                PANELS[0] += 1
                pan = Panel()
                w, g = start(lvl, tier, pan)
                g.STATE.game = game
                # The rows that only appear at a threshold.
                g.STATE.splices, g.STATE.credits, g.STATE.session = 5, 9, 4
                try:
                    g.refreshPanel()
                except Exception as e:          # a Lua error reaches here
                    want(t + " raised", str(e), "")
                    continue
                want(t + " drew buttons", bool(pan.buttons), True)
                want(t + " all on the tile", pan.off_tile(), [])
                want(t + " nothing overlaps", pan.overlaps(), [])
                want(t + " no label overflows its button",
                     pan.overflowing(), [])
                want(t + " no nil in a label",
                     [b["label"] for b in pan.buttons
                      if b["label"] is None or "nil" in str(b["label"])], [])
                # EVERYTHING ON THE MAT IS A THING YOU PRESS. One row
                # was a pale strip reading "set up NAP, AoS or Imposter
                # to choose a character", drawn with click_function
                # 'nop' so that a press did nothing - in a row where
                # every other state of the panel puts a button. A row
                # you cannot press is a row players press. Checked in
                # all eighty states, because the label only appeared in
                # the ones with no character to cycle.
                want(t + " every row is pressable",
                     [b["label"] for b in pan.buttons
                      if b["fn"] in (None, "", "nop")], [])

    # Both cycles must walk every value and wrap.
    w, g = start("Easy", 0, Panel())
    levels, tiers = [], []
    for _ in range(5):
        levels.append(g.STATE.difficulty)
        g.btnDiff()
    for _ in range(5):
        tiers.append(g.STATE.tier)
        g.btnTier()
    want("difficulty cycle", levels,
         ["Easy", "Standard", "Hard", "Nobulous", "Easy"])
    want("tier cycle", tiers, [0, 1, 2, 3, 0])

    # EVERY SETUP LEAVES ONE CHARACTER OUT, not a stack to choose
    # from. The panel's character button picks the card AND the side,
    # so the setup deals the one it names and sends the rest back.
    # Keep 1/2/3 used to stand beside that button for AoS and the
    # Imposter scenario and is gone: two ways to choose that know
    # nothing about each other left the panel naming a character
    # nobody had picked, which is why NAP dropped it first.
    for which, deck, n in (("NAP", "Apprentices", 1),
                           ("AoS", "Technicians", 1),
                           ("IMP", "Imposters (A / B)", 1)):
        w, g = start("Standard", 0, Panel())
        {"NAP": g.setupNAP, "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
        drain(w)
        want("%s dealt %d characters" % (which, n),
             out(w, deck), n)
        if which == "NAP":
            # The Time Slots are a clock: Morning, Afternoon, Evening,
            # top to bottom. takeObject hands back whichever card it
            # likes, which dealt them Morning, Evening, Afternoon.
            col = sorted([o for o in w.table.values()
                          if o.name.startswith("Time Slot")],
                         key=lambda o: -o.pos[2])
            order = [int(o.name.split()[-1]) if o.name.split()[-1].isdigit()
                     else 1 for o in col]
            want("NAP Time Slots run in printed order", order, [1, 2, 3])

    # Pack up has to leave the table bare, loose cards included - and it
    # has to do it when the bag refuses some of what it is handed, which
    # is what left one card out after every setup in the real game.
    for lossy in (0, 3, 5):
        # RETRIED ON A BRIDGE FAULT, NOT ON A FAILURE. About one process
        # in four, lupa hands the script a bound method where an object
        # should be and every pack-up step dies on "'function' object has
        # no attribute 'getName'". That is this harness breaking, not the
        # mod: it leaves a loud message, so the trial is taken again. A
        # pack-up that leaves cards WITHOUT that message still fails, and
        # five bridge faults in a row is reported rather than ignored.
        w, g = start("Nobulous", 3, Panel())
        g.setupNAP()
        drain(w)
        dealt = len(w.table)
        mark = len(w.said)
        w.lossy = lossy
        g.packUp(False)
        g.run()
        drain(w)
        want("pack up clears the Assignment spaces", w.snaps, [])
        if any("getName" in m for m in w.said[mark:]):
            SKIPPED.append("pack up, dropping 1 in %d" % lossy)
            continue
        # THE RULEBOOK IS NOT CLEARED AWAY. It has a box, because
        # showRules puts the three a game does not want back in
        # theirs, but taking the rules off the table at the end of a
        # game is not tidying up, it is confiscating them.
        want("pack up emptied the table, dropping 1 in %d" % lossy,
             (dealt > 0,
              sorted(o.name for o in w.table.values()
                     if not o.name.endswith(" Rules")))[1], [])
        # AND THE DICE ARE BACK WHERE THEY LIVE. They are not bagged, so
        # "the table is bare" says nothing about them: a setup that
        # moved the Chip across the table and a pack-up that left it
        # there both passed.
        home = dict((k, (round(v[1], 3), round(v[2], 3)))
                    for k, v in g.DICE_HOME.items())
        want("pack up sends the dice home, dropping 1 in %d" % lossy,
             sorted((o.name, round(o.pos[0], 3), round(o.pos[2], 3))
                    for o in w.markers.values() if o.name in home),
             sorted((n, p[0], p[1]) for n, p in home.items()))


def census(w):
    """Every card in the world, wherever it is, by name."""
    c = {}
    def walk(o):
        if o.kids:
            for k in o.kids:
                walk(k)
        else:
            c[o.name] = c.get(o.name, 0) + 1
    for o in list(w.table.values()):
        walk(o)
    for o in w.byguid.values():
        if o.bag:
            for k in o.kids:
                if k.guid not in w.markers:
                    walk(k)        # a stowed Chip is not a card
    return c


def shape(w, g):
    """How many cards of each DECK are on the table, and in how many piles.

    By deck rather than by card, because the cards themselves differ
    between two deals of a shuffled deck - that is the deck working,
    not the setup failing.
    """
    lab = dict(g.DECK_OF)
    out = {}
    for o in w.table.values():
        base = re.sub(r" \d+$", "", o.name)
        key = str(lab.get(base, base))
        n, piles = out.get(key, (0, 0))
        out[key] = (n + (len(o.kids) or 1), piles + 1)
    return out


def in_staging(w, g):
    """Anything with a bag to go home to, resting in the staging band."""
    z, x = float(g.OFF_Z), float(g.OFF_X)
    return sorted(o.name for o in w.table.values()
                  if abs(o.pos[2] - z) < 2.5 and abs(o.pos[0]) < x
                  and g.homeBox(o.name) is not None)


def buried(w):
    """Nameless decks sitting inside a box.

    A BOX CANNOT SEE INSIDE A DECK IT HOLDS. findDeck matches a
    nickname and the gather loop reads the box's top level, so a deck
    with no name in there is cards nobody can get back - the next setup
    deals without them and says nothing. Getting the deck INTO the box
    is not enough; it has to be able to come out again.
    """
    out = []
    for b in w.byguid.values():
        if b.bag:
            out += ["%s(%d)" % (k.name or "<unnamed deck>", len(k.kids))
                    for k in b.kids if k.kids and not k.name]
    return sorted(out)


def nameless(w):
    """Decks on the table that nothing can put away.

    A DECK TTS BUILDS FOR YOU HAS NO NICKNAME. Gathering a deck out of
    loose cards makes one of these, and homeBox has nothing to look
    up - so putHome read "", found no bag and quietly did nothing,
    however many times it tried. in_staging could not see it either,
    because it only looks at objects that HAVE a home: the one object
    that cannot go home was the one it skipped.
    """
    return sorted("%s(%d)" % (o.name or "<unnamed deck>", len(o.kids) or 1)
                  for o in w.table.values() if not o.name)


def repeat_assertions():
    """Setting up twice.

    NONE OF THIS NEEDED A SECOND GAME, only a second press, and every
    part of it was silent. A setup MERGES decks - the Opportunities go
    into the Assignment deck and cease to exist - and SPREADS others,
    which leaves 'Time Slot 2' lying beside a deck of one called 'Time
    Slots'. Pack-up stowed each of those as what it had become, and the
    next setup asked for decks that were no longer there: it said
    MISSING DECK: Opportunities, dealt one Time Slot instead of three,
    and left an Apprentice in the middle of the table.

    Run with the bag refusing a put, because that is what TTS does and
    what stranded the card.
    """
    for which in ("NAP", "BAT", "AoS", "IMP"):
        for tier in (0, 3):
            w, g = start("Standard", tier, Panel())
            w.lossy = 2
            fn = {"NAP": g.setupNAP, "BAT": g.setupBAT,
                  "AoS": g.setupAoS, "IMP": g.setupImposter}[which]
            seen = []
            for _ in range(3):
                fn()
                drain(w)
                seen.append((census(w), shape(w, g), in_staging(w, g),
                             nameless(w), buried(w)))
            t = "%s t%d setting up three times" % (which, tier)
            want(t + " loses or gains no card",
                 [i for i, s in enumerate(seen) if s[0] != seen[0][0]], [])
            want(t + " deals the same decks every time",
                 [i for i, s in enumerate(seen) if s[1] != seen[0][1]], [])
            # THE STAGING BAND IS BELOW EVERY ROW A SETUP DEALS ON, which
            # is what lets run() sweep it unconditionally. It used to be
            # ROW_TIER, where AoS spreads the Research Notes.
            want(t + " leaves nothing in the staging band",
                 [s[2] for s in seen], [[], [], []])
            want(t + " leaves no deck on the table that nothing can stow",
                 [s[3] for s in seen], [[], [], []])
            want(t + " puts nothing in the box it cannot get back",
                 [s[4] for s in seen], [[], [], []])
            want(t + " says nothing went missing",
                 [m for m in w.said
                  if "MISSING" in m or "Setup error" in m][:2], [])


def round_trip_assertions():
    """Pack a dealt table up and set it up again.

    THE BAG CANNOT SEE INSIDE A NAMELESS DECK, and a deck TTS builds for
    you has no nickname. boxFor gets such a deck into the box by asking
    what is inside it, but findDeck matches a nickname and the gather
    loop reads the box's top level, so a nameless deck in there is a deck
    nobody can find again: the next setup says MISSING DECK and deals
    without it.

    IT USED TO CYCLE THE FINF SETTING to get there - Increase 3 put all
    three FINF cards into the Assignment deck, which consumed the FINF
    deck object itself and forced the next setting to build one out of
    loose cards. FINF left the game on 2026-12-10 and that route with
    it; the pack-up and the second deal are the part that was ever worth
    asserting, so they are what this does now, directly.
    """
    for lossy in (0, 3):
        w, g = start("Standard", 0, Panel())
        w.lossy = lossy
        g.setupNAP()
        drain(w)
        g.btnPack()
        drain(w)
        g.setupNAP()
        drain(w)
        t = "packing a dealt NAP up and setting it up again (1 in %s)" % (
            lossy or "none")
        want(t + " finds every deck",
             [m for m in w.said if "MISSING" in m][:2], [])
        want(t + " strands nothing",
             (nameless(w), in_staging(w, g)), ([], []))
        want(t + " buries nothing in the box", buried(w), [])
        want(t + " prints nothing in red", w.errors[:2], [])
        want(t + " still deals three Time Slots",
             sum(1 for o in w.table.values()
                 if o.name.startswith("Time Slot")), 3)


def in_the_bag_assertions():
    """Decks a setup leaves alone on purpose.

    IN_THE_BAG IS A DECLARATION, and the only thing that makes "every
    deck is dealt by a setup" a real check rather than one that quietly
    stops covering a deck. So it has to be true: what it names must
    still be in its box after the setup that could have dealt it, and
    what it does NOT name must not be sitting there forgotten.
    """
    bagged = sorted(str(v) for v in g_in_the_bag())
    # THREE, NOT FOUR, since 2026-11-24: the Advanced Programs deck is
    # gone and the Assemblies that replaced it are dealt at setup - five of
    # the eight since 2026-12-15, face up, for the whole game.
    #   AND FOUR AGAIN SINCE THE HERO, caught 2026-12-04. The
    # Prototyrant Systems pair joined IN_THE_BAG when the hero shipped
    # and this list did not move with it, so the suite has been one
    # assertion down ever since.
    #   THE PAIR IS STILL IN THE BAG HERE AND NO LONGER BY HAND, from
    # 2026-12-08: it is the Final Exams' case now and not the Wake-Up's.
    # The SETUP still leaves it alone - which is all this function
    # asserts - and the BATTLE button deals it, face up, into the slot
    # the first Rat left, exactly as it deals the Tyrant Attacks. It
    # was handed over in words until then, because which face is in
    # play is read off the sides the Lab Rats were set to in the lab
    # and the script never saw those chosen; dealing BOTH cards needs
    # no such guess, so check_app_sync's BY_HAND is down to the
    # Wake-Up alone.
    #   AND NINE SINCE 2026-12-23, which is eight more than the four
    # this list last counted: the five Draft* decks of the AoS finale
    # draft kit joined IN_THE_BAG the day they were registered, and
    # this list did not move with them. Same miss as the hero's, and
    # it went unnoticed for a day because this suite was not run at
    # all in the change that made it - check_app_sync.py and
    # check_cards.py were, and neither reads IN_THE_BAG.
    #   THEIR REASON IS NOT THE OTHERS'. The Final Exams and the pair
    # are dealt by a finale button; the Wake-Up is handed over in
    # words. The three Attrition decks are dealt by a finale button too.
    #   AND SEVEN SINCE 2026-12-27, down from nine: the attrition
    # Assemblies and the Covert one became the cards CONSTRUCTION deals,
    # so a setup reaches them and they have no business in a list of
    # decks no setup touches.
    #   AND NINE SINCE 2026-12-28: NAP's Master Adept draft finale is
    # two more decks a finale button deals, which is the Final Exams'
    # case and not the Wake-Up's. Counting them here is what caught
    # them -- deckOut found neither until they joined this list, so the
    # draft finale dealt nothing at all and every other owner agreed.
    want("nine decks are declared as staying in the bag", bagged,
         ["Attrition Missions", "Attrition Payload", "Attrition Threats",
          "Final Examinations", "Final Exams",
          "Master Adept", "Prototyrant Systems (A / B)",
          "Tyrant Attacks", "Wake-Up"])
    for which, tier in (("BAT", 0), ("BAT", 3), ("NAP", 0), ("NAP", 3),
                        ("AoS", 0), ("AoS", 3)):
        w, g = start("Standard", tier, Panel())
        {"BAT": g.setupBAT, "NAP": g.setupNAP, "AoS": g.setupAoS}[which]()
        drain(w)
        out = sorted(n for n in bagged if out_count(w, n))
        want("%s t%d deals none of them" % (which, tier), out, [])
        still = sorted(n for n in bagged
                       for b in w.byguid.values() if b.bag
                       for k in b.kids if k.name == n)
        want("%s t%d leaves every one of them in its box" % (which, tier),
             still, bagged)


def out_count(w, label):
    return sum(1 for o in w.table.values() if o.name == label)


def g_in_the_bag():
    w, g = start("Standard", 0, Panel())
    return list(g.IN_THE_BAG.values())


def overlay_assertions():
    """Every game lays its own felt, and only its own.

    Each overlay is a tile in that game's bag, which is what lets
    them be four different pictures - turquoise, gold, green,
    magenta. The Imposter scenario's lives in the NRJ bag with the
    rest of its cards.
    """
    mats = ["NAP Table", "BAT Table", "AoS Table", "IMP Table"]
    for which, mine in (("NAP", "NAP Table"), ("BAT", "BAT Table"),
                        ("AoS", "AoS Table"), ("IMP", "IMP Table")):
        w, g = start("Standard", 3, Panel())
        w.lossy = 3
        {"NAP": g.setupNAP, "BAT": g.setupBAT,
         "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
        drain(w)
        out = dict((o.name, o) for o in w.table.values())
        want("%s lays its own overlay" % which,
             sorted(n for n in out if n in mats), [mine])
        want("...and locks it so it cannot be dragged",
             out[mine].locked if mine in out else None, True)
        # AND PACKS IT AWAY AGAIN, into the bag it came out of.
        g.btnPack()
        drain(w)
        want("...and packs it away again" % (),
             [n for n in (o.name for o in w.table.values()) if n in mats],
             [])


def overlay_current_assertions():
    """THE PICTURE ON THE FELT IS NOT REDRAWN BY THE BUILD.

    build_mod.py FINDS images/<game>_Table_<hash>.jpg rather than
    drawing it, so a layout constant can move, every other check in
    this repository pass, and the table still show the old picture.
    It happened on 2026-12-16: the fifth element mat was dropped, the
    card sheet was re-rendered in the same commit, the overlay was
    not, and AoS dealt four mats onto a felt painted with five boxes
    at the five-mat pitch - so not one mat sat on its own space, and
    there was a fifth box nothing could ever land in.

    make_template.py writes the geometry it drew into
    templates/table_layout.json beside the picture. This compares it
    with what the script says NOW. It is a number rather than a name,
    so no rename can satisfy it; re-run tts/make_template.py and the
    two agree again.

    NAP IS NOT HERE. Its overlay is drawn from where a setup put the
    cards rather than from a box list, so there is nothing pure to
    sign. The other three are painted from *Boxes() alone.
    """
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "templates", "table_layout.json")
    want("make_template.py has written templates/table_layout.json",
         os.path.exists(path), True)
    if not os.path.exists(path):
        return
    saved = json.loads(io.open(path, encoding="utf-8").read())
    w, g = start("Standard", 3, Panel())
    for game, boxes in (("BAT", g.batBoxes), ("AoS", g.aosBoxes),
                        ("IMP", g.impBoxes)):
        live = [[round(float(b.x), 3), round(float(b.z), 3),
                 round(float(b.hw), 3), round(float(b.hd), 3)]
                for b in boxes().values()]
        want("the %s overlay in images/ was drawn from the layout the"
             " script has now - if not, re-run tts/make_template.py" % game,
             live, saved.get(game))


# A POSITION THE SCRIPT WILL READ AS ONE. batOnRat and batBanishedHas
# are asked about a point rather than about an object, and they reach
# for p.x and p.z - which a Python dict does not answer to. This does.
class _P(object):
    def __init__(self, x, z):
        self.x, self.y, self.z = x, 1.0, z

def bat_assertions():
    """The BAT table Jon laid out, rebuilt 2026-11-21.

    THE GRID IS THE CLAIM, not the card positions: a space on the felt
    is drawn from batBoxes() and a snap point is made from the same
    list, so what has to be checked is that the grid itself holds
    together - the Rats in a row along the top with their own dice
    beside them, two halves that mirror each other, spaces that do not
    overlap or run off the felt, and the things that sit outside it.
    """
    w, g = start("Standard", 0, Panel())
    w.lossy = 3
    g.setupBAT()
    drain(w)
    by = dict((o.name, o) for o in w.table.values())
    cw, cl = float(g.CARD_W) / 2, float(g.CARD_L) / 2

    # The four Rats are a row across the top, in order, left to right.
    rats = sorted([o for o in w.table.values() if o.name.startswith("Lab Rat")],
                  key=lambda o: o.pos[0])
    want("BAT deals four Lab Rats in a row",
         [round(o.pos[2], 2) for o in rats],
         [round(float(g.batRatZ(i)), 2) for i in range(1, 5)])
    want("...one to a slot, in the script's order",
         [round(o.pos[0], 2) for o in rats],
         [round(float(g.batRatX(i)), 2) for i in range(1, 5)])
    # FLUSH WITH THE BACK EDGE, which is what ROW_CHAR means and what
    # every other character card in the set does. A Rat is landscape,
    # so its top is half its SHORT side above its centre.
    want("...flush with the felt's back edge",
         round(float(g.batRatZ(1)) + cw, 2), round(float(g.FELT.z1), 2))

    # THE SPACES ARE A GRID: none overlaps another, none leaves the felt.
    boxes = [(float(b.x), float(b.z), float(b.hw), float(b.hd))
             for b in g.batBoxes().values()]
    # Each half is a pile, a two-card reveal space, a dice tray and a
    # discard; the middle is the Experiment it turned over and the pile
    # it goes on, the Attack deck, the Attack discard and the banished
    # dice, and the two cards the NRJ tiers deal.
    want("BAT draws a space for every card you put down", len(boxes),
         2 * 4 + 7)
    # THE TWO REVEAL SPACES ARE THE WIDEST CARD SPACES ON THE FELT,
    # because both phases turn over two at a time: "Reveal 2 parts from
    # the old Tyrant's deck" and "Reveal two grafts from the
    # Prototyrant's pile". BY THE WIDTH, not merely "wider than a card":
    # the two dice trays are wider still, so a loose test counts four.
    _show = [b for b in boxes if abs(b[2] - float(g.BAT_SHOW_HW)) < 0.01]
    want("the two reveal spaces are drawn two cards wide", len(_show), 2)
    want("...and they mirror each other about the middle",
         sorted(round(b[0], 2) for b in _show),
         sorted([round(float(g.batGraftShowX()), 2),
                 round(float(g.batTyrantShowX()), 2)]))
    # AND THE TABLE IS A MIRROR, which is the rulebook's own shape:
    # "Thirteen parts go in and thirteen come out: every part is either
    # grafted onto your Prototyrant or reclaimed by the old Tyrant."
    # Every box on the left has a twin at the same z and the opposite x.
    #
    # EXCEPT FOR ONE BOX, SINCE 2026-11-30, and the exception is the
    # rule being read more carefully rather than broken. A Splice
    # leaves the wall TWO ways - destroyed by the Rats, or retained by
    # the old Tyrant when they fail - and a graft leaves the
    # Prototyrant only one. So the Tyrant's half carries two trash
    # piles where the Prototyrant's carries one, and the twin this box
    # would need is a pile the game has no cards for.
    twinless = round(float(g.batSpliceTrashX()), 2)
    lone = [b for b in boxes if abs(b[0]) > 9.0
            and round(b[0], 2) != twinless
            and not any(abs(a[0] + b[0]) < 0.01 and abs(a[1] - b[1]) < 0.01
                        and abs(a[2] - b[2]) < 0.01 for a in boxes)]
    want("...and the two halves are mirror images but for the one",
         lone[:2], [])
    want("...and the one is the destroyed-Splice pile",
         sum(1 for b in boxes if round(b[0], 2) == twinless), 1)
    over = [(a, b) for i, a in enumerate(boxes) for b in boxes[i + 1:]
            if abs(a[0] - b[0]) < a[2] + b[2] - 0.02
            and abs(a[1] - b[1]) < a[3] + b[3] - 0.02]
    want("no two spaces overlap", over[:2], [])
    felt = g.FELT
    off = [b for b in boxes
           if b[0] - b[2] < float(felt.x0) or b[0] + b[2] > float(felt.x1)
           or b[1] - b[3] < float(felt.z0) or b[1] + b[3] > float(felt.z1)]
    want("no space runs off the felt", off[:2], [])

    # A CARD OVERHANGS ITS SPACE, which is what the pitch buys: the
    # grid is a shade under a card wide, the way NAP's is.
    want("a card is wider than the space it sits in",
         (round(cw * 2, 2) > round(float(g.BAT_BOX_HW) * 2, 2),
          round(cl * 2, 2) > round(float(g.BAT_BOX_HD) * 2, 2)),
         (True, True))

    def snapped(x, z):
        return any(abs(s[0] - x) < 0.05 and abs(s[1] - z) < 0.05
                   for s in w.snaps)

    # The Rats get no box - Jon asked for none - but they do get
    # somewhere to drop onto.
    want("a Rat has a snap point and no box",
         ([snapped(float(g.batRatX(r)), float(g.batRatZ(r)))
           for r in range(1, 5)],
          [b for b in boxes
           if any(abs(b[0] - float(g.batRatX(r))) < 0.05
                  and abs(b[1] - float(g.batRatZ(r))) < 0.05
                  for r in range(1, 5))]),
         ([True] * 4, []))
    # THE EXPERIMENT DECK IS THE ONE CARD SPACE WITH NO BOX: it is a
    # deck you can see, and nothing gathers it by position.
    want("so does the Experiment deck",
         (snapped(float(g.batRightX(int(g.BAT_EXPERIMENTS))),
                  float(g.batRowZ(1))),
          [b for b in boxes
           if abs(b[0] - float(g.batRightX(int(g.BAT_EXPERIMENTS)))) < 0.05
           and abs(b[1] - float(g.batRowZ(1))) < 0.05]),
         (True, []))
    # ...AND THE TWO PILES DO HAVE ONE, which is not decoration:
    # shuffleSplices and shuffleGrafts GATHER BY POSITION at Wake-Up,
    # so a pile with no box is a pile dropped an inch from the gather.
    want("both piles are drawn, because Wake-Up gathers them by place",
         sorted(round(b[0], 2) for b in boxes
                if abs(b[1] - float(g.batRowZ(int(g.BAT_DECK_ROW)))) < 0.01
                and abs(b[2] - float(g.BAT_BOX_HW)) < 0.01
                and abs(b[0]) > (float(g.batRightX(3))
                                 + float(g.BAT_BOX_HW))),
         sorted([round(float(g.batGraftDeckX()), 2),
                 round(float(g.batTyrantDeckX()), 2)]))

    # THE BANISHED-DICE SPACE IS THE BOTTOM RIGHT-HAND CORNER, since
    # 2026-11-30. It was a card space on the battle's row before that,
    # and a wide corner before THAT - Jon asked for the card in the
    # first place and has asked for the corner back, so what this pins
    # is where it is now and not which shape is right.
    bq = [float(v) for v in g.batBanished().values()]
    want("the banished-dice space is on the felt",
         (bq[1] <= float(felt.x1), bq[3] >= float(felt.z0)), (True, True))
    # IN THE DICE BAND, which is the point of the move: dice that are
    # out of the game lie with the dice, not in a card space.
    want("...in the band the exhausted dice lie in",
         (round(bq[2], 3), round(bq[3], 3)),
         (round(float(g.EXHAUST_Z[1]), 3), round(float(g.EXHAUST_Z[2]), 3)))
    # AND HARD AGAINST THE RIGHT-HAND END OF IT, with the exhausted
    # corner stopping short to leave the room. If these two ever
    # overlap, a die swept as exhausted is a die taken out of the game.
    want("...hard against the right-hand end, clear of the exhausted corner",
         (round(bq[1], 2) == round(float(felt.x1) - 0.75, 2),
          bq[0] > float(g.BAT_EXHAUST_X1)), (True, True))
    # NO CARD SPACE REACHES INTO IT. The row above ends above the band;
    # this is the check that says so rather than the eye.
    want("...and no card space reaches into the corner",
         [b for b in boxes
          if abs(b[0] - (bq[0] + bq[1]) / 2) < b[2] + (bq[1] - bq[0]) / 2
          and b[1] - b[3] < bq[2]][:2], [])

    # The active-Rat mark sits ON its Rat, in the top left corner, and
    # the Red die's corner is the opposite one. Two markings on one
    # card cannot be mistaken for each other.
    marks = []
    for r in range(1, 5):
        mx, mz = float(g.batMarkX(r)), float(g.batMarkZ())
        rx, rz = float(g.batRedX(r)), float(g.batRedZ())
        marks.append((snapped(mx, mz) and snapped(rx, rz)
                      and mx > float(g.batRatX(r)) - cl
                      and rx < float(g.batRatX(r)) + cl
                      and mz < float(g.batRatZ(r)) + cw
                      and rz > float(g.batRatZ(r)) - cw
                      and mx < rx and mz > rz))
    want("each Rat has two corners, the active mark and Red's",
         marks, [True] * 4)

    # AND IT IS THE RECOVERY DIE ON IT. This asked only whether the
    # corner was a snap point, so the setup could have put any die
    # there - and it has put two different wrong ones, the Health die
    # and then the Strategy die, against the three statements in
    # rules/bat.html that name the marker. A snap point is a place;
    # this is what is on it. Jon's call, 2026-11-12: Recovery.
    mx, mz = float(g.batMarkX(1)), float(g.batMarkZ())
    on_top = sorted(o.name for o in w.markers.values()
                    if abs(o.pos[0] - mx) < 0.05 and abs(o.pos[2] - mz) < 0.05)
    want("...and the Recovery die is the one on the first Rat", on_top,
         ["Recovery"])
    # The Health die has no job on a Rat: the Prototyrant's Health is
    # the dial, and a Rat's is written on its own card.
    want("...and no Health die is sitting on any Rat",
         [(round(o.pos[0], 2), round(o.pos[2], 2))
          for o in w.markers.values() if o.name == "Health"
          and g.batOnRat(_P(o.pos[0], o.pos[2])) is not None], [])
    # AND RED IS ON A RAT, which the rulebook asks for by name: "Place
    # the Red die on a randomly selected Lab Rat."
    reds = [o for o in w.markers.values() if o.name == "Red"]
    want("the Red die starts on exactly one Rat's own corner",
         len([r for r in range(1, 5)
              for o in reds
              if abs(o.pos[0] - float(g.batRedX(r))) < 0.05
              and abs(o.pos[2] - float(g.batRedZ())) < 0.05]), 1)

    # FOUR DICE PER RAT, which the setup message asked the players to
    # lay out by hand until Jon asked for it to be dealt. Four colours,
    # four of each in the pool and four Rats, so this is the whole
    # supply out on the table: what has to hold is that every Rat gets
    # one of EACH colour - the failure that reads as right at a glance
    # is four Purples on one Rat - and that no die is left behind.
    colours = [str(c) for c in g.BAT_RAT_DICE.values()]
    want("BAT names the four colours a Rat is given", colours,
         ["Purple", "Blue", "Green", "Yellow"])
    blocks, wrong, unplaced = {}, [], []
    for o in w.markers.values():
        if o.name not in colours:
            continue
        hit = None
        for r in range(1, 5):
            for i, c in enumerate(colours, 1):
                if (abs(o.pos[0] - float(g.batDieX(r, i))) < 0.05
                        and abs(o.pos[2] - float(g.batDieZ(r, i))) < 0.05):
                    hit = (r, c)
        if hit is None:
            unplaced.append((o.name, round(o.pos[0], 2), round(o.pos[2], 2)))
        elif hit[1] != o.name:
            wrong.append((o.name, hit))         # a Blue in Purple's corner
        else:
            blocks.setdefault(hit[0], []).append(o.name)
    want("every colour die is beside a Rat", unplaced, [])
    want("...each in its own colour's place in the block", wrong, [])
    want("...one of each colour per Rat",
         sorted((r, sorted(v)) for r, v in blocks.items()),
         sorted((r, sorted(colours)) for r in range(1, 5)))

    # AND THE BLOCK CLEARS THE CARDS AT BOTH ENDS. A Rat's slot is
    # 13.88 wide, the card takes 8.21 of it and a die is 1.62 across,
    # so the gap either side of the block is two tenths and two units.
    # A block measured off the wrong edge puts dice under the cards -
    # and a die ON a card is how a BANISHED die is recorded, so this is
    # not only untidy: it is a die the battle will refuse to sweep.
    bad = []
    for r in range(1, 5):
        for i in range(1, len(colours) + 1):
            dx, dz = float(g.batDieX(r, i)), float(g.batDieZ(r, i))
            for q in range(1, 5):
                if (abs(dx - float(g.batRatX(q))) < cl + w.die_half
                        and abs(dz - float(g.batRatZ(q))) < cw + w.die_half):
                    bad.append((r, i, q))
    want("...and no die in a block touches a Rat card", bad, [])
    want("...so none of them reads as banished",
         [(r, i) for r in range(1, 5) for i in range(1, len(colours) + 1)
          if g.batOnRat(_P(float(g.batDieX(r, i)),
                        float(g.batDieZ(r, i)))) is not None], [])
    want("...with every die on a snap point",
         [(r, i) for r in range(1, 5) for i in range(1, len(colours) + 1)
          if not snapped(float(g.batDieX(r, i)),
                         float(g.batDieZ(r, i)))], [])

    # THERE IS NO HEALTH TRACK CARD ON THIS TABLE any more - the dial
    # carries the number - so neither phase may deal one. Named, not
    # counted: the failure this catches is a deal left in by accident,
    # and a count of cards would not notice one more.
    want("no Health track card is dealt",
         [n for n in by if n.startswith("Health Track")], [])

    # The Chip stands below the rightmost Splice, clear of the row.
    # The markers are not on w.table - they live in their own
    # index, keyed by GUID - so ask the script for it by name.
    chip = g.marker("Chip")
    # AND BAT MOVES ITS OWN DIAL beside the battle pool, turned to the
    # Prototyrant's Health. The Dial is an object of its own, not a face
    # of the Chip: no game reads both, so two objects cost one more
    # thing to put away and save working out which way up a thing is
    # every time somebody types at it. It lies loose on the table beside
    # the Chip, so it is a marker, not a dealt card.
    dial = g.marker("Dial")
    want("BAT moves the Dial beside the battle pool",
         (dial is not None,
          round(dial.pos[0], 2) if dial else None,
          round(dial.pos[2], 2) if dial else None),
         (True, round(float(g.BAT_CHIP_X), 2),
          round(float(g.BAT_CHIP_Z), 2)))
    want("...turned to the Prototyrant's starting Health",
         dial.rot[1] if dial and dial.rot else None,
         float(g.CHIP_DIAL[int(g.BAT_PROTO_HP)]))
    # ...AND TTS KNOWS WHAT IT IS RESTING ON, which is a different
    # claim from where it points, and the one that was false until
    # 2026-12-07. startBattle reads the disc back, so an angle with
    # no value behind it is a disc that answers 0 - and dialRead is
    # asked here rather than trusted, because it is the caller that
    # the bug was in.
    _dv = dial.value if dial else None
    _read = g.dialRead()
    want("...and the disc carries that Health as a rotation value,"
         " not just an angle",
         (int(_dv) if _dv is not None else None,
          int(_read) if _read is not None else None),
         (int(g.BAT_PROTO_HP), int(g.BAT_PROTO_HP)))
    want("...and the dial has an angle for every number it prints",
         sorted(int(k) for k in dict(g.CHIP_DIAL)), list(range(21)))
    # AND THE PLATE BESIDE IT IS THAT SAME NUMBER. Jon's call,
    # 2026-11-22: the rounds came off the table, so the plate has no
    # second quantity of its own to drift away from the disc with.
    #
    # BY WHAT IS PRINTED ON IT, not by a variable. The middle button's
    # LABEL is the only thing a player can read, and a drawReadout that
    # was never called would leave STATE agreeing with the dial and the
    # plate showing nothing at all.
    _plate = [o for o in w.table.values() if o.name == "Health Readout"]
    want("...and the plate beside it shows that same Health",
         (len(_plate),
          [b["label"] for b in _plate[0].buttons] if _plate else None),
         (1, ["-", str(int(g.BAT_PROTO_HP)), "+"]))
    # ...AND ITS BUTTONS TURN THE DISC. A predicate a name cannot
    # satisfy: click the minus and the disc's own rotation has to move
    # with the label. Two objects showing one number is only safe while
    # there is no path that writes one of them alone, and this is the
    # path a player uses.
    g.dialMinus()
    _down = g.marker("Dial")
    want("...and a click on the plate turns the dial with it",
         (int(g.STATE.dial),
          _down.rot[1] if _down and _down.rot else None,
          [b["label"] for b in _plate[0].buttons][1]),
         (int(g.BAT_PROTO_HP) - 1,
          float(g.CHIP_DIAL[int(g.BAT_PROTO_HP) - 1]),
          str(int(g.BAT_PROTO_HP) - 1)))
    g.dialPlus()
    want("...and back up again, which is where the rest of this leaves it",
         int(g.STATE.dial), int(g.BAT_PROTO_HP))
    # THE CHIP IS NAP'S AND GOES IN THE NAP BOX. It used to stay in
    # the row at the bottom of the table through a game of BAT, which
    # is a thing with five colours on it that this game never reads.
    want("...while the Chip is stowed in its own box",
         (chip is None,
          sorted(k.name for b in w.byguid.values() if b.bag
                 and b.name.startswith("NAP")
                 for k in b.kids if k.name == "Chip")),
         (True, ["Chip"]))

    # The overlay goes down and is locked.
    want("BAT lays its own overlay", "BAT Table" in by, True)
    want("...and locks it so it cannot be dragged",
         by["BAT Table"].locked, True)
    want("...and prints nothing in red", w.errors[:2], [])


def aos_assertions():
    """The AoS table.

    FOUR ELEMENT MATS ACROSS THE MIDDLE, because that is where the
    dice go: every element must receive at least one die and an
    element holds up to its Target plus one, so that row is the only
    part of this table that needs room around it. The decks and the
    two cards they reveal run along the top, what a tier adds along
    the bottom.
    """
    w, g = start("Standard", 3, Panel())
    w.lossy = 3
    g.setupAoS()
    drain(w)
    by = dict((o.name, o) for o in w.table.values())
    boxes = [(float(b.x), float(b.z), float(b.hw), float(b.hd))
             for b in g.aosBoxes().values()]
    over = [(a, b) for i, a in enumerate(boxes) for b in boxes[i + 1:]
            if abs(a[0] - b[0]) < a[2] + b[2] - 0.02
            and abs(a[1] - b[1]) < a[3] + b[3] - 0.02]
    want("no two AoS spaces overlap", over[:2], [])
    felt = g.FELT
    off = [b for b in boxes
           if b[0] - b[2] < float(felt.x0) or b[0] + b[2] > float(felt.x1)
           or b[1] - b[3] < float(felt.z0) or b[1] + b[3] > float(felt.z1)]
    want("no AoS space runs off the felt", off[:2], [])

    def at(name, x, z):
        o = by.get(name)
        return (o is not None
                and abs(o.pos[0] - x) < 0.05 and abs(o.pos[2] - z) < 0.05)

    # ONE TECHNICIAN ON THE CHARACTER SPACE, the one the panel names -
    # the setup ends by dealing the panel's pick and sending the rest
    # of the stack back, the way NAP's has always ended.
    techs = [o for o in w.table.values() if of_family(o.name, "Technician")]
    want("the Technicians are one card on the character space",
         (len(techs), len(techs[0].kids) if techs else 0), (1, 0))
    want("...level with the decks beside it",
         round(techs[0].pos[2] + float(g.CARD_W) / 2, 2) if techs else None,
         round(float(g.AOS_ROW1) + float(g.CARD_L) / 2, 2))
    # THE DECK IS NAMED AFTER WHICHEVER CLASS THE RUNG DEALS MOST OF, as
    # of 2026-11-25, so this can no longer list the two names it used to
    # allow. The pin that held Specialized at 3 came off and the Lua now
    # picks its base deck at runtime: at Standard it is Unstable, which
    # this read as the Program deck missing from its space altogether.
    # Any of the four is right, and it is the SPACE being checked.
    want("the Program deck and the Limitations are on their spaces",
         (any(at(_n + " Programs", float(g.aosCol(int(g.AOS_PROGRAMS))),
                 float(g.AOS_ROW1))
              for _n in ("Routine", "Specialized", "Unstable", "Volatile")),
          at("Limitations", float(g.aosCol(int(g.AOS_LIMITS))),
             float(g.AOS_ROW1))),
         (True, True))
    # THE TOP ROW READS DECK, DECK, CARD, CARD as of 2026-11-12, left to
    # right, and the two orders are not interchangeable: you draw from
    # both decks in one step and then read both face-up cards together.
    # Compared as POSITIONS rather than as index numbers, so renaming the
    # constants cannot satisfy it and swapping two of them cannot hide.
    want("the top row is Program Deck, Limitation Deck, Program, Limitation",
         [round(float(g.aosCol(int(k))), 2)
          for k in (g.AOS_PROGRAMS, g.AOS_LIMITS, g.AOS_PROGRAM, g.AOS_LIMIT)],
         sorted(round(float(g.aosCol(k)), 2) for k in range(1, 5)))

    # AND THE DISCARD LEFT THAT ROW for the right-hand column, directly
    # above the banished dice, so the top row is the four spaces of a turn
    # and nothing else.
    _disc = (round(float(g.AOS_DISCARD_X), 2), round(float(g.AOS_DISCARD_Z), 2))
    _right = round(float(g.AOS_RIGHT), 2)
    want("the discard sits above the banished dice, not in the top row",
         (_disc[0] == _right,
          _disc[1] > round(float(g.AOS_ROW3), 2),
          _disc[1] != round(float(g.AOS_ROW1), 2),
          any(abs(float(b.x) - _right) < 0.05
              and abs(float(b.z) - float(g.AOS_ROW3)) < 0.05
              for b in g.aosBoxes().values())),
         (True, True, True, True))
    want("...and nothing else is on the discard's space",
         len([b for b in g.aosBoxes().values()
              if abs(float(b.x) - _disc[0]) < 0.05
              and abs(float(b.z) - _disc[1]) < 0.05]), 1)
    want("...leaving the fifth top-row column empty",
         [b for b in g.aosBoxes().values()
          if abs(float(b.x) - float(g.aosCol(5))) < 0.05
          and abs(float(b.z) - float(g.AOS_ROW1)) < 0.05], [])

    # THE ASSEMBLY OFFER TOOK THE MIDDLE ROW and the element mats moved
    # down to ROW3; the space the Advanced Programs used to come out onto
    # holds the Backdoor Routine stack. Five of the eight Assemblies are
    # face up for the whole game and the other three are in the box, which
    # is a rule and not a convenience: their backs are Targets the player
    # must not have seen.
    #   THE COUNT IS READ FROM lua.lua's AOS_OFFER and not typed here, so
    # this passed unchanged when the offer went six -> five on 2026-12-15.
    # That is deliberate: the three owners of the number are the model,
    # the book and the Lua, and check_app_sync.py is what binds them.
    # THIS TABLE IS DEALT AT TIER III, so one of the five is the Covert
    # Sensor Array and is NOT named "Assembly N" - it is a card of its own
    # from the NRJ box. Counting only the base cards finds four and reads
    # as a missing Assembly, which is what the first version of this did.
    def offered(o):
        return o.name.startswith("Assembly") or o.name == "Covert Sensor Array"

    asm = sorted(o.pos[0] for o in w.table.values() if offered(o))
    want("the Assembly offer is dealt, evenly across the middle row",
         [round(x, 2) for x in asm],
         [round(float(g.aosMid(k, int(g.AOS_OFFER))), 2)
          for k in range(1, int(g.AOS_OFFER) + 1)])
    want("...all on the Assembly row",
         sorted(set(round(o.pos[2], 2) for o in w.table.values()
                    if offered(o))),
         [round(float(g.AOS_ROW2), 2)])
    want("...all design side up",
         sorted(set(o.is_face_down for o in w.table.values() if offered(o))),
         [False])
    # THE TIER III SWAP, which is the whole reason this card exists: the
    # Covert Sensor Array is always offered and the standard Sensor Array -
    # 'Assembly 4', its index in aos.ASSEMBLIES - never is.
    want("...the Covert Sensor Array among them at Tier III",
         bool([o for o in w.table.values()
               if o.name == "Covert Sensor Array"]), True)
    want("...and the standard Sensor Array nowhere on the table",
         [o.name for o in w.table.values() if o.name == "Assembly 4"], [])
    want("...and no deck is left standing on an Assembly space",
         [o.name for o in w.table.values() if o.name == "Assemblies"], [])
    mats = sorted(o.pos[0] for o in w.table.values()
                  if o.name.startswith("Element Mat"))
    want("the four element mats are a row across the lower half",
         [round(x, 2) for x in mats],
         [round(float(g.aosMid(k, int(g.AOS_MATS))), 2)
          for k in range(1, int(g.AOS_MATS) + 1)])
    want("...all on the same row",
         sorted(set(round(o.pos[2], 2) for o in w.table.values()
                    if o.name.startswith("Element Mat"))),
         [round(float(g.AOS_ROW3), 2)])
    # NAILED DOWN, because every die in this game is dropped onto one.
    # THE FIRST OF THEM IS THE DECK OBJECT, still carrying the deck's
    # own name after collapsing to one card, which is why the lock is
    # taken on the prefix and counted rather than named.
    _m = [o for o in w.table.values() if o.name.startswith("Element Mat")]
    want("...and every one of them is locked",
         (len(_m), sorted(set(o.locked for o in _m))),
         (int(g.AOS_MATS), [True]))
    # AND NOTHING ELSE AoS DEALS IS. An Assembly is turned over by hand
    # when it is built and a locked card cannot be picked up, so the
    # lock going wide would take the finale with it. The books are
    # furniture, like NAP's.
    want("...and nothing else AoS deals is",
         sorted(o.name for o in w.table.values()
                if o.locked and not o.name.startswith("Element Mat")
                and not o.name.endswith(" Rules")
                and not o.name.endswith("Table")), [])
    want("AoS prints nothing in red", w.errors[:2], [])


def chip_face_assertions():
    """Two objects, read two ways, and neither has to be flipped.

    The Chip shows five colours and the Dial shows 0 to 20. No game
    reads both - NAP reads the attention colours, BAT reads the
    Tyrant's Health - which is what lets them be separate objects and
    lets each carry its own rotation values, so TTS does the turning.
    While it was one two-faced object, typing 3 at the dial turned it
    to BLUE: the right amount, in the right direction, on the wrong
    face, and nothing said so.
    """
    # EACH FACE IN THE GAME THAT READS IT. BAT stows the Chip in the
    # NAP box and NAP stows the Dial in BAT's, so the two halves of
    # this are measured in the two games rather than in one.
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    chip = g.marker("Chip")
    g.onObjectNumberTyped(chip, "White", 2)
    drain(w)
    want("typing 2 at the Chip turns it to a colour",
         chip.rot[1], float(g.CHIP_FACE[g.ATTENTION[2]]))
    want("...and NAP has stowed the Dial it does not read",
         g.marker("Dial"), None)
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    dial = g.marker("Dial")
    want("the Dial is a separate object, not a face of the Chip",
         (dial is not None, dial.guid != chip.guid if dial else None),
         (True, True))
    want("...and BAT has stowed the Chip it does not read",
         g.marker("Chip"), None)
    # ITS OWN ROTATION VALUES, so typing at it is TTS's job and the
    # script does not have to work out which way up anything is.
    vals = dial_values()
    want("...carrying a rotation value for every number it prints",
         sorted(vals), list(range(21)))
    want("...each one the angle the script would turn it to",
         [vals[n] for n in range(21)],
         [int(g.CHIP_DIAL[n]) for n in range(21)])
    # And nothing claims a face that is gone: CHIP_DIAL_Z said which
    # way up the dial was while it was the Chip's other side.
    want("...and nothing claims a face that no longer exists",
         g.CHIP_DIAL_Z, None)


def dial_values():
    """The Dial's RotationValues, read out of the built save."""
    save = json.load(io.open(SAVE, encoding="utf-8"))
    out = {}
    def walk(objs):
        for o in objs:
            if o.get("Nickname") == "Dial":
                for v in o.get("RotationValues") or []:
                    out[int(v["Value"])] = int(v["Rotation"]["y"])
            walk(o.get("ContainedObjects", []))
    walk(save["ObjectStates"])
    return out


def on_card_assertions():
    """A die that stands on a card is let go above it, not inside it.

    moveMarker let every marker go at one height, 1.6, which is a
    height for bare felt. A die is 1.62 across at DIE_SCALE, so its
    underside is 0.81 lower than that - below the face of a card lying
    on the table - and the move is made with collide off, so nothing
    stops the die arriving inside the card. Which way Unity then
    pushes the two apart is not the script's to choose, and three
    dice in this mod stand on a card: the Recovery die on the active
    Rat, the Red die on the Rat that drew it, and the Health die on
    the Health track. Two of the three have been seen to lose.

    WHAT IS CHECKED IS THE RELATION, NOT THE HEIGHT. There is no
    gravity here, so the cards are still at the y the script let them
    go at and no number below is TTS's (see Obj.getBounds). The
    predicate is the one that was false: does the die's underside
    clear the top of the card it is standing on.
    """
    w, g = start("Standard", 0)
    g.setupBAT()
    drain(w)
    gl = w.lua.globals()
    half = w.die_half

    def card_top_under(x, z):
        """The top of the tallest card the point (x, z) is over."""
        top = None
        for o in w.table.values():
            base = o.name.rstrip("0123456789").strip()
            land = LAND.get(base, LAND.get(o.name))
            if land is None:
                continue
            cw, cl = float(gl.CARD_W), float(gl.CARD_L)
            hw, hd = (cl / 2, cw / 2) if land else (cw / 2, cl / 2)
            if abs(o.pos[0] - x) <= hw and abs(o.pos[2] - z) <= hd:
                t = o.pos[1] + Obj.FLAT_THICK / 2
                if top is None or t > top:
                    top = (t, o.name)
        return top

    by = dict((o.name, o) for o in w.markers.values() if o.name in
              ("Strategy", "Red", "Health", "Recovery"))
    clears, named = [], []
    for name in ("Recovery", "Red"):
        o = by[name]
        under = card_top_under(o.pos[0], o.pos[2])
        # BY PREFIX. column() leaves card one IN the deck, so the thing
        # under a die on the top Rat is the object still called
        # "Lab Rats (A / B)" rather than "Lab Rat 1".
        named.append(bool(under) and under[1].startswith("Lab Rat"))
        clears.append(bool(under) and o.pos[1] - half >= under[0])
    want("the two dice BAT stands on a Rat are standing on a Rat",
         named, [True, True])
    want("...and both are let go above its face, not inside it",
         clears, [True, True])
    # BY A REAL CLEARANCE, NOT BY A HAIR. 0.05 passed the assertion
    # above and lost at the table anyway: the Rat is dealt from y = 3
    # and is still settling when the die is let go, so the pair
    # interpenetrate and Unity picks a side. This pins the gap.
    # A NUMBER, NOT gl.ONTO_LIFT. Reading the constant out of the Lua
    # and comparing the gap with it is a predicate the script satisfies
    # whatever it is set to - 0.05 passed that version of this check.
    # 0.3 is the floor with a reason behind it: a die is 1.62 across at
    # DIE_SCALE, so a third of its own width is a real fall and well
    # clear of the bounce a card dealt from y = 3 is still finishing.
    lifts = [o.pos[1] - half - card_top_under(o.pos[0], o.pos[2])[0]
             for o in (by["Recovery"], by["Red"])]
    want("...by a third of a die at least, not by a hair",
         [round(v, 3) >= 0.3 for v in lifts], [True, True])

    # AND moveMarker ASKS IT, for the dice that stand on a card and for
    # no others. There is no physics here to lose the race for us, so
    # the backstop firing cannot be observed through a die's position -
    # but whether the move calls it at all can be, and a backstop
    # nothing calls is the whole bug back again.
    w2, g2 = start("Standard", 0)
    asked = []
    g2.liftIfUnder = lambda o, x, z: asked.append(
        (o.getName(), round(float(x), 2), round(float(z), 2))) or False
    g2.setupBAT()
    drain(w2)
    want("moveMarker asks the backstop for the two dice on a Rat",
         sorted(n for n, _x, _z in asked), ["Recovery", "Red"])

    # AND THE BACKSTOP PUTS BACK A DIE THAT LOST THE RACE ANYWAY.
    # Asked directly, with the die moved under its Rat by hand, because
    # there is no physics here to lose the race for us.
    red = by["Red"]
    rx, rz = red.pos[0], red.pos[2]
    top = card_top_under(rx, rz)[0]
    red.pos = (rx, top - 0.20, rz)
    want("the backstop sees a die that ended up under the card",
         bool(g.liftIfUnder(red, rx, rz)), True)
    want("...and puts it back above that card's face",
         red.pos[1] - half >= top, True)
    # ...AND LEAVES ALONE A DIE THAT IS SITTING ON IT. A backstop that
    # fires every time would lift every die ONTO_LIFT into the air on
    # every setup, which is the same bug the other way up.
    red.pos = (rx, top + half, rz)
    want("...and leaves a die that is already on the card where it is",
         (bool(g.liftIfUnder(red, rx, rz)), round(red.pos[1], 3)),
         (False, round(top + half, 3)))
    # AND THE OTHER TWO ARE UNCHANGED. The Health and REC dice go to
    # bare felt beside the exhausted corner, so they must still be let
    # go at the one height - a fix that lifted every marker would put
    # these two in the air.
    want("...while a die going to bare felt is still let go at DROP_Y",
         [round(by[n].pos[1], 3) for n in ("Health", "Strategy")],
         [round(float(gl.DROP_Y), 3)] * 2)
    want("...and nothing is standing on those two",
         [card_top_under(by[n].pos[0], by[n].pos[2])
          for n in ("Health", "Strategy")], [None, None])

    # THE ONE NUMBER THE BATTLE SETS, on every rung. The Health die
    # used to stand on a printed track card here; the dial carries the
    # Prototyrant's Health as of 2026-11-21, and as of 2026-11-22 the
    # plate beside it is that same number's readable face rather than a
    # round count of its own.
    #
    # SO WHAT HAS TO HOLD IS THAT THEY AGREE, on the disc, in STATE and
    # in the figure printed on the plate - and that the ROUNDS are
    # announced rather than displayed, because nothing counts them now.
    #
    # AND AGAINST THE NUMBERS lua.lua ITSELF CARRIES, not a copy here:
    # BAT_PROTO_HP and BAT_DIFF are the script's own.
    for _lv in ("Easy", "Standard", "Hard", "Nobulous"):
        wS, gS = start(_lv, 0)
        gS.setupBAT()
        drain(wS)
        _hp = int(gS.BAT_PROTO_HP)
        _rounds = int(gS.BAT_DIFF[_lv][2])
        # THE LAB SETS IT ALREADY, so a player can see what is coming;
        # it is not live until the battle.
        def _face(_w):
            _p = [o for o in _w.table.values()
                  if o.name == "Health Readout"]
            return [b["label"] for b in _p[0].buttons] if _p else None
        want("%s sets the dial to the Prototyrant's Health" % _lv,
             (int(gS.STATE.dial), _face(wS)),
             (_hp, ["-", str(_hp), "+"]))
        gS.btnFinale()
        drain(wS)
        want("%s's battle keeps the dial on the Health" % _lv,
             (int(gS.STATE.dial), _face(wS)),
             (_hp, ["-", str(_hp), "+"]))
        _dial = gS.marker("Dial")
        want("...and turns the disc itself to that Health" % (),
             _dial.rot[1] if _dial and _dial.rot else None,
             float(gS.CHIP_DIAL[_hp]))
        # ...AND LEAVES A VALUE ON IT. The battle is the one thing
        # that READS the disc, so this is where the 2026-12-07 bug
        # closed its loop: an angle-only turn at setup answered 0
        # here, and 0 is truthy in Lua.
        _bv = _dial.value if _dial else None
        _rb = gS.dialRead()
        want("...and leaves a rotation value on it, so the next"
             " read of the disc is the Health and not 0",
             (int(_bv) if _bv is not None else None,
              int(_rb) if _rb is not None else None),
             (_hp, _hp))
        # AND THE ROUNDS ARE SAID, NOT SHOWN. Nothing on the table
        # carries them, so the one place a player is told how many
        # they get is the chat - and it has to be THIS rung's number.
        want("...and says how many rounds %s gives, since nothing"
             " counts them" % _lv,
             [True for m in wS.said
              if "TYRANT BATTLE" in m and ("%d ROUNDS" % _rounds) in m
              and "keep the count yourselves" in m], [True])
        # NO TRACK CARD, EITHER PHASE. Named rather than counted: a
        # deal left in by accident is one more card, and a count would
        # not notice it.
        want("...and %s deals no Health track card" % _lv,
             [n for n in (o.name for o in wS.table.values())
              if n.startswith("Health Track")], [])
        # AND THE HEALTH DIE STAYS IN ITS OWN COLUMN, which is where
        # the lab left it: nothing stands it on anything now.
        hdS = [o for o in wS.markers.values() if o.name == "Health"][0]
        want("...with the Health die still beside the exhausted corner",
             (round(hdS.pos[0], 2), round(hdS.pos[2], 2)),
             (round(float(gS.batStatX(1)), 2),
              round(float(gS.BAT_STAT_Z), 2)))
    # A DESTINATION WITH NOTHING AT IT BEHAVES AS IT DID. dropOnto
    # never goes below DROP_Y, so an empty patch of felt is still the
    # same drop - asked of the function directly, because every marker
    # a setup moves has something under it somewhere.
    # The marker is whichever Health die the loop above left standing;
    # the old `hd` came from a helper that forced a Health layer, and
    # that layer no longer exists.
    want("dropOnto over empty felt is DROP_Y",
         round(float(gS.dropOnto(hdS, 26.0, -17.5)), 3),
         round(float(gl.DROP_Y), 3))


def battle_dice_assertions():
    """The battle lays the dice out, which was six lines of instructions.

    The setup message used to say BY HAND: take 2 Purple, 2 Blue, 1
    Green and 1 Yellow into a bag on the Tyrant Dice space, then sweep
    every other personal die into one shared pool. Jon asked for the
    button to do it, 2026-11-17, so these are the two piles and the
    rule that decides which die goes in which.

    SIXTEEN DICE, AND ALL OF THEM SOMEWHERE. The count is the first
    claim here because the sweep MOVES things: a die that is dropped
    rather than placed is the failure this cannot see by looking at
    the two destinations alone.
    """
    w, g = start("Standard", 0)
    g.setupBAT()
    drain(w)
    g.btnFinale()
    drain(w)
    colours = [str(c) for c in g.BAT_RAT_DICE.values()]
    dice = [o for o in w.markers.values() if o.name in colours]
    want("the battle still has all sixteen colour dice", len(dice), 16)

    tx0, tx1, tzt, tzb = [float(v) for v in g.batBag().values()]
    bag = [o for o in dice
           if tzb <= o.pos[2] <= tzt and tx0 <= o.pos[0] <= tx1]
    want("the Tyrant's six are on the Tyrant Dice space",
         sorted(o.name for o in bag),
         sorted(["Purple", "Purple", "Blue", "Blue", "Green", "Yellow"]))

    px0, px1, pzt, pzb = [float(v) for v in g.batPool().values()]
    pool = [o for o in dice
            if px0 <= o.pos[0] <= px1 and pzb <= o.pos[2] <= pzt]
    want("...and the other ten are in the battle pool", len(pool), 10)
    # THE RATS' ROWS ARE EMPTY AFTERWARDS, which is the half of the
    # sweep that counting the pool cannot prove:
    # ten in the pool and ten left behind would both read as ten.
    want("...with nothing left in a Rat's own block",
         sorted(o.name for o in dice
                if any(abs(o.pos[0] - float(g.batDieX(r, i))) < 0.05
                       and abs(o.pos[2] - float(g.batDieZ(r, i))) < 0.05
                       for r in range(1, 5)
                       for i in range(1, len(colours) + 1))), [])
    want("...and no two dice standing in one place",
         len(set((round(o.pos[0], 2), round(o.pos[2], 2)) for o in dice)), 16)

    # AND THE TWO DICE THAT STOOD ON A RAT COME DOWN WITH THEM,
    # 2026-12-09, Jon's call. Both were in a Lab Rat's corners all
    # through the lab - the Recovery die marking the active Rat, Red on
    # a random one - and the Rats leave the table in the battle, so a
    # die left where it was is a die on bare felt in an empty slot.
    rec = [o for o in w.markers.values() if o.name == "Recovery"][0]
    want("the battle brings the Recovery die down to the spare row",
         (round(rec.pos[0], 2), round(rec.pos[2], 2)),
         (round(float(g.batStatX(3)), 2), round(float(g.BAT_STAT_Z), 2)))
    red = [o for o in w.markers.values() if o.name == "Red"][0]
    want("...and seats Red at the battle pool",
         (round(red.pos[0], 2), round(red.pos[2], 2)),
         (round(float(g.batRedPoolX()), 2),
          round(float(g.batRedPoolZ()), 2)))
    # BOTH HALVES OF "AT THE POOL, NOT IN IT". A seat outside the
    # tray's outline is not at the pool at all, and a seat on top of a
    # grid slot makes Red the eleventh die of a pool the book says it
    # is not part of - and the ten are really there, so this is a
    # measured clearance and not a reading of the constants.
    want("...inside the tray's own outline",
         (px0 <= red.pos[0] <= px1, pzb <= red.pos[2] <= pzt),
         (True, True))
    want("...and clear of every die in it",
         [o.name for o in pool
          if abs(o.pos[0] - red.pos[0]) < 2 * w.die_half - 0.02
          and abs(o.pos[2] - red.pos[2]) < 2 * w.die_half - 0.02], [])
    # AND THE THREE SPARES CLEAR EACH OTHER. The row replaced a column
    # of two on 2026-12-09: three dice do not fit DOWN the band without
    # the bottom one hanging over the edge of the felt, so they went
    # across it - and a pitch that was too tight is exactly what the
    # harness caught the first time this was placed.
    spares = [o for o in w.markers.values()
              if o.name in ("Health", "Strategy", "Recovery")]
    want("the three spare stat dice are a row that clears itself",
         (sorted(round(o.pos[2], 2) for o in spares),
          sorted(round(o.pos[0], 2) for o in spares)),
         ([round(float(g.BAT_STAT_Z), 2)] * 3,
          sorted(round(float(g.batStatX(i)), 2) for i in (1, 2, 3))))
    want("...and every one of them is on the felt and in the band",
         [o.name for o in spares
          if o.pos[2] - w.die_half < float(g.EXHAUST_Z[2])
          or o.pos[2] + w.die_half > float(g.EXHAUST_Z[1])
          or abs(o.pos[0]) + w.die_half > FELT_X], [])

    # A BANISHED DIE IS NOT SWEPT: rules/bat.html builds the pool from
    # the Rats' dice "into two piles (available dice and exhausted
    # dice), excluding banished dice" - two piles since 2026-12-16,
    # because the Tyrant's six are carved out of the available one, and

    # position is the only record there is, so this puts three Greens
    # in the banished corner and one on the Rat it was borrowed from,
    # which is where rules/bat.html now says a banished die goes.
    w, g = start("Standard", 0)
    g.setupBAT()
    drain(w)
    b = [float(v) for v in g.batBanished().values()]
    greens = [o for o in w.markers.values() if o.name == "Green"]
    for i, o in enumerate(greens[:3]):
        o.pos = [(b[0] + b[1]) / 2 + 0.01 * i, o.pos[1], (b[2] + b[3]) / 2]
    greens[3].pos = [float(g.batRatX(2)), greens[3].pos[1],
                     float(g.batRatZ(2))]
    g.btnFinale()
    drain(w)
    px0, px1, pzt, pzb = [float(v) for v in g.batPool().values()]
    pool = [o for o in w.markers.values()
            if o.name in colours and px0 <= o.pos[0] <= px1
            and pzb <= o.pos[2] <= pzt]
    want("a banished die is not swept into the pool",
         [o.name for o in pool if o.name == "Green"], [])
    # THREE OF THE FOUR STAY WHERE THEY WERE, in the corner or on the
    # Rat; WHICH three is not this test's business, because the Tyrant
    # takes whichever it reaches first.
    # BY THE SCRIPT'S OWN ANSWER, not by a second copy of the test it
    # makes: batOnRat is what the sweep asks, and the two have to agree
    # about what counts as on a Rat or the sweep can leave behind a die
    # this reads as swept.
    on_rat = lambda o: g.batOnRat(_P(o.pos[0], o.pos[2])) is not None
    want("...and three of the four Greens stay banished where they lay",
         len([o for o in greens
              if (b[0] <= o.pos[0] <= b[1] and b[3] <= o.pos[2] <= b[2])
              or on_rat(o)]), 3)
    # ...EXCEPT THE ONE THE TYRANT IS SHORT OF. The bag wants a Green
    # and all four are banished, so one comes back out of them - "they
    # are not returned to the Rats; they go straight into the bag".
    tx0, tx1, tzt, tzb = [float(v) for v in g.batBag().values()]
    bag = [o for o in w.markers.values()
           if o.name in colours
           and tzb <= o.pos[2] <= tzt and tx0 <= o.pos[0] <= tx1]
    want("...but the Tyrant takes one back out to make up its six",
         sorted(o.name for o in bag),
         sorted(["Purple", "Purple", "Blue", "Blue", "Green", "Yellow"]))


def battle_dial_assertions():
    """The battle keeps the number on the dial instead of resetting it.

    The dial is the PROTOTYRANT's Health, and one Experiment in the
    deck writes to it: Degraded Tissue Study, "If successful, raise the
    Prototyrant's Health track by 2." The battle used to turn the dial
    back to a printed number, which threw that away - Jon earned one
    two Experiments before the fight and lost it to this on 2026-11-17,
    when the dial carried the old Tyrant's Health instead.

    THREE SOURCES, IN ORDER, because this script has no onSave: the
    disc on the table, then STATE, then BAT_PROTO_HP. STATE.dial is
    back to 0 after a reload while the disc still shows the number,
    and a battle announcing a Prototyrant at 0 Health would be worse
    than one that resets - so neither fallback can be dropped.

    AND THE PLATE CARRIES WHATEVER THE DIAL DOES, because it is the
    same number's other face as of 2026-11-22. That is checked here
    too: a battle that carried the disc but redrew the plate from the
    rulebook's 12 would show a player two different Healths, which is
    the failure the round count used to make impossible by being a
    different quantity.
    """
    def battle(setup):
        w, g = start("Standard", 0)
        g.setupBAT()
        drain(w)
        hp = int(g.BAT_PROTO_HP)
        setup(w, g, hp)
        mark = len(w.said)
        g.btnFinale()
        drain(w)
        return g, hp, [m for m in w.said[mark:] if "TYRANT BATTLE" in m]

    # TURNED BY HAND, the way a player turns it: dialSet is what the
    # typed-number handler calls, and nothing else writes the disc now.
    g, hp, said = battle(lambda w, g, hp: g.dialSet(hp + 2))
    want("an Experiment's 2 on the dial survives the battle setup",
         int(g.STATE.dial), hp + 2)
    want("...and the battle says so rather than correcting it",
         [True for m in said if "CARRIED, NOT RESET" in m
          and str(hp + 2) in m], [True])
    want("...and the plate carries the same 2 the disc did",
         [b["label"] for b in
          [o for o in g.READOUT and [g.READOUT] or []][0].buttons],
         ["-", str(hp + 2), "+"])

    # A TABLE RELOADED MID-GAME. STATE is gone and the disc is not.
    def reloaded(w, g, hp):
        g.dialSet(hp + 2)
        g.marker("Dial").setRotationValue(hp + 2)
        g.STATE.dial = 0
    g, hp, said = battle(reloaded)
    want("...and the disc is believed over a STATE that was reloaded",
         int(g.STATE.dial), hp + 2)

    # AND A ZERO FROM NOWHERE IS NOT AN ANSWER: no disc value, no
    # STATE, so the rulebook's own 12 is what is left.
    def nothing(w, g, hp):
        g.STATE.dial = 0
    g, hp, said = battle(nothing)
    want("...while a dial reading nothing at all falls back to 12",
         int(g.STATE.dial), hp)
    want("...and says nothing about carrying anything over",
         [m for m in said if "CARRIED" in m], [])


def track_card_assertions():
    """There is no Health track card at all any more.

    It was furniture: dealt by the battle, locked where it landed, with
    the Health die pushed along fifteen printed spaces. The dial beside
    the battle pool took the number on 2026-11-21, the rulebook dropped
    the component on 2026-11-22, and build_bat.py stopped printing the
    sheet on 2026-11-23.

    SO THE CLAIM IS STRONGER THAN IT WAS. For a day the card was a
    printed component nothing dealt, and the test checked that a player
    who fetched it out of the bag was told what carried its number.
    There is nothing to fetch now: no entry in decks.py, so no deck in
    the BAT bag, so no object with that name anywhere in the save. THE
    MANIFEST IS THE PREDICATE - a name in a say() cannot satisfy it.
    """
    want("no deck of it is manifested at all",
         [d["label"] for d in DECKS
          if "Health" in str(d.get("label"))
          or "Health" in str(d.get("key"))], [])
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    want("...so no setup can deal one",
         [n for n in (o.name for o in w.table.values())
          if n.startswith("Health Track")], [])
    want("...and no bag still holds one",
         sorted(k for b in w.byguid.values() if b.bag
                for k in (o.name for o in b.kids)
                if k.startswith("Health Track")), [])
    # AND NOTHING IN THE SCRIPT STILL KNOWS WHERE IT WENT. A predicate
    # a name cannot satisfy: these are the functions the track needed,
    # and a table that still has them has not really retired the card.
    want("...and the grid it stood on is gone with it",
         [n for n in ("trackSpace", "trackPark", "TRACK_CELL",
                      "TRACK_PITCH", "TRACK_SPACES", "BAT_TRACK")
          if g[n] is not None], [])

    # AND A CARD OF THAT NAME, IF ONE EVER CAME BACK, IS AN ORDINARY
    # CARD. The drop handler had a branch for this one until
    # 2026-11-23; what must not come back with it is the old
    # behaviour, which locked the card where it landed and welded the
    # Health die to a printed space.
    mark = len(w.said)
    card = Obj(w, "track", "Health Track")
    card.pos = (float(g.batRowZ(3)), 1.0, float(g.batRowZ(3)))
    w.table[card.guid] = card
    g.onObjectDrop("White", card)
    drain(w)
    want("a card of that name is left unlocked", card.locked, False)
    want("...and the table does not explain a card it does not have",
         [m for m in w.said[mark:] if "Health track card" in m], [])

def live_pile(w, gid):
    """The object that holds that GUID now.

    A CARD THAT RECEIVES A CARD IS DESTROYED and TTS builds a new deck
    out of the two, so a hand that goes on dropping onto a pile has to
    follow it rather than keep aiming at the card it started from -
    which is exactly what lua.lua's liveDeck does for the script, and
    for the same reason.
    """
    for o in w.table.values():
        if o.guid == gid or any(k.guid == gid for k in o.kids):
            return o
    return None


def pile_assertions():
    """A pile the player built is the one thing on the table with no name.

    THAT IS WHAT THE COMPLETED CREDITS PILE IS - cards dropped onto each
    other - and the deck TTS makes for you carries no nickname at all.
    Pack up asked homeBox for a bag by name, got nothing for "", walked
    past the biggest pile on the table and then reported it as still out
    under a blank name.
    """
    w, g = start("Standard", 3, Panel())
    w.lossy = 3
    g.setupNAP()
    drain(w)
    pz = float(g.ROW_CHAR) - 2 * float(g.NAP_GAP)
    # Four Tasks dropped on each other, the way a Credit pile is made.
    pile = Obj(w, "pile", "Task 1")
    pile.pos = (float(g.PILE_X), 1.0, pz)
    w.table[pile.guid] = pile
    for i in range(2, 5):
        c = Obj(w, "pile%d" % i, "Task %d" % i)
        c.pos = pile.pos
        w.table[c.guid] = c
        # DROPPED AGAIN UNTIL IT LANDS. A container refuses a put
        # whoever made it, and a player who sees a card fail to join
        # the pile simply drops it again - that is the difference
        # between a hand and a script, and every retry in lua.lua
        # exists because the script cannot look. This pile is the
        # player's, so it is built the player's way; left to one
        # attempt each it is a pile of three, and the assertion below
        # is then about nothing.
        for _ in range(8):
            if c in pile.kids:
                break
            pile.putObject(c)
            pile = live_pile(w, pile.guid) or pile
    want("a pile of four cards has no name of its own",
         (pile.name, len(pile.kids)), ("", 4))
    g.btnPack()
    drain(w)
    want("a pile of loose cards prints nothing in red", w.errors[:2], [])
    want("pack up takes the pile away too",
         sorted(o.name for o in w.table.values()
                if g.packable(o) is not None), [])
    want("...as a pile the box can hand back", buried(w), [])
    want("...and says so rather than naming a blank",
         [m for m in w.said if "Still on the table" in m], [])
    # 26 Tasks from the deck and the four this test made.
    want("...and every card of it is back in the box",
         sum(1 for b in w.byguid.values() if b.bag
             for k in b.kids for c in ([k] if not k.kids else k.kids)
             if c.name.startswith("Task ")), 30)


def covered_assertions():
    """Every card a setup deals sits on a space the overlay draws.

    THIS IS THE CHECK THAT WAS MISSING. BAT's and AoS's overlays stopped
    being drawn from where the setup puts cards and started being drawn
    from the script's own list of boxes, which is right - a box on the
    felt and a space you can drop onto cannot then disagree - but it
    left nothing comparing the two halves. BAT's Tier I Protocol was
    being dealt onto bare felt right of the Health space and its six
    Tier III Research Notes along the Splice row, each one straddling
    two boxes belonging to something else, for as long as that overlay
    has existed. Nothing failed, because nothing asked.

    Run at tier 3, which deals everything the lower tiers do and more.

    A FEW PLACES HAVE NO BOX ON PURPOSE and are named here. Jon asked
    for no outline under BAT's Lab Rats or under either of its decks:
    a deck is a stack you can already see. Naming them is the point -
    an unnamed card with nowhere to be is a failure, not a default.
    """
    BOXLESS = {"BAT": ("Lab Rat", "Lab Rats (A / B)", "Experiments",
                       "Experiment", "Splices"),
               "AoS": ()}
    for which, listing in (("BAT", "batBoxes"), ("AoS", "aosBoxes")):
        for lvl in ("Easy", "Nobulous"):
            w, g = start(lvl, 3, Panel())
            {"BAT": g.setupBAT, "AoS": g.setupAoS}[which]()
            drain(w)
            boxes = [(float(b.x), float(b.z), float(b.hw), float(b.hd))
                     for b in getattr(g, listing)().values()]
            if which == "BAT":
                x0, x1, zt, zb = [float(v) for v in g.batBanished().values()]
                boxes.append(((x0 + x1) / 2, (zt + zb) / 2,
                              (x1 - x0) / 2, (zt - zb) / 2))
            cw, cl = float(g.CARD_W), float(g.CARD_L)
            homeless = []
            for o in w.table.values():
                name = o.name
                base = name.rstrip("0123456789").strip()
                if LAND.get(base, LAND.get(name)) is None:
                    continue          # the overlay, the Dial, the plate
                x, z = o.pos[0], o.pos[2]
                if base in BOXLESS[which] or at_staging(g, x, z):
                    continue
                if not any(abs(x - b[0]) <= b[2] and abs(z - b[1]) <= b[3]
                           for b in boxes):
                    homeless.append((name, round(x, 2), round(z, 2)))
            want("%s %s t3 deals every card onto a drawn space"
                 % (which, lvl), sorted(homeless), [])


def at_staging(g, x, z):
    """Is this point in the band under the table, where a deck waits?"""
    return (abs(z - float(g.OFF_Z)) < 1.0
            and abs(x) <= float(g.OFF_X) + 0.01)


def alt_view_assertions():
    """The Alt view is shown the face that is actually up.

    A landscape card's preview is rolled one way face up and the other
    way face down, so the single angle baked into the save is right for
    one side and 180 degrees out on the other: with the first value
    tried, Jon got side B of a Lab Rat correct and side A - the side
    you read - upside down. build_mod.py bakes the face-up angle and
    lua.lua swaps it as cards are turned, which is the only way one
    card can be right both ways up.

    THE BAKED ANGLE IS ALSO THE FALLBACK. If assigning alt_view_angle
    from a script does not take on Jon's build - as setCustomObject on
    a PDF did not - every card still reads correctly face up and only
    the backs are wrong, so these two halves are checked apart.
    """
    w, g = start("Standard", 0, Panel())
    up = tuple(float(v) for v in g.ALT_LOOK_UP.values())
    down = tuple(float(v) for v in g.ALT_LOOK_DOWN.values())
    want("the two Alt angles are a half turn apart",
         round(abs(up[2] - down[2]) % 360.0, 3), 180.0)

    def angle(o):
        a = o.alt_view_angle
        if a is None:
            return None
        # TWO SHAPES FOR ONE ANGLE. The save writes {x=, y=, z=} and
        # the script assigns {0, 180, 270}, the sequence form every
        # other rotation in lua.lua uses; TTS takes either as a
        # Vector, so the harness has to as well or it compares the
        # baked angle with the set one and finds them different.
        if hasattr(a, "values"):
            d = dict(a)
            if "x" in d:
                return (float(d["x"]), float(d["y"]), float(d["z"]))
            return tuple(float(d[k]) for k in sorted(d))
        return tuple(float(v) for v in a)

    # EVERY LANDSCAPE CARD IN EVERY BOX, straight out of the save.
    missing, spurious = [], []
    for b in [o for o in w.byguid.values() if o.bag]:
        for d in b.kids:
            for o in [d] + list(d.kids):
                if not is_card(o):
                    continue
                base = o.name.rstrip("0123456789").strip()
                land = bool(LAND.get(base, LAND.get(o.name)))
                if land and angle(o) != up:
                    missing.append((o.name, angle(o)))
                elif not land and angle(o) is not None:
                    spurious.append((o.name, angle(o)))
    want("every landscape card is built holding the face-up angle",
         (bool(missing), missing[:3]), (False, []))
    want("...and no portrait card carries one", spurious[:3], [])

    # TURNED OVER BY A PLAYER. onObjectRotate fires on a deliberate
    # rotation; the handler waits for the card to get where it is
    # going before it reads which way up that is.
    g.setupBAT()
    drain(w)
    # A DEALT RAT, NOT THE STACK IT CAME OUT OF. "Lab Rats (A / B)" is
    # still on the table and its name starts with "Lab Rat" too - the
    # first draft flipped the deck and asserted the card's angle had
    # changed, which it rightly had not.
    rat = [o for o in w.table.values()
           if o.type == "Card" and o.name.startswith("Lab Rat")][0]
    want("a dealt Lab Rat is face up", rat.is_face_down, False)
    # BY NAME, NOT BY TRACEBACK. Rename the handler and the next line
    # calls nil: the harness died on "'NoneType' object is not
    # callable" six frames deep, which is a true report of a real
    # failure and tells you nothing about what broke.
    want("the script listens for a flip at all",
         callable(g.onObjectRotate), True)
    if not callable(g.onObjectRotate):
        return
    rat.setRotation(g.FACEDOWN)
    g.onObjectRotate(rat, 0, 180, "White", 0, 0)
    drain(w)
    want("...and turning it over gives the Alt view the other angle",
         angle(rat), down)
    rat.setRotation(g.FACEUP)
    g.onObjectRotate(rat, 0, 0, "White", 0, 180)
    drain(w)
    want("...and turning it back gives the first one again",
         angle(rat), up)
    # A VECTOR, NOT THREE NUMBERS IN A TABLE.
    want("...and the angle was set as a Vector",
         bool(dict(rat.alt_view_angle).get("vector")), True)

    # THREE WAYS TO TURN A CARD OVER, and onObjectRotate was not the
    # one Jon used: the preview stayed wrong at his table while every
    # test here passed. F is a player ACTION with its own event, and
    # picking a card up and putting it down the other way round is
    # physics, which raises neither.
    for trigger, call in (
            ("the F key", lambda o: g.onPlayerAction(
                None, g.Player.Action.FlipOver, w.lua.table_from([o]))),
            ("a pick-up and drop", lambda o: g.onObjectDrop("White", o))):
        rat.setRotation(g.FACEDOWN)
        rat.alt_view_angle = None
        call(rat)
        drain(w)
        want("%s turns the card and the Alt angle follows" % trigger,
             angle(rat), down)
        rat.setRotation(g.FACEUP)
        call(rat)
        drain(w)
        want("...and back again, for %s" % trigger, angle(rat), up)

    # AND IT SAYS NOTHING. The line that told the three faults apart
    # has done its job and gone; a preview that works does not
    # announce itself once per load for the rest of the mod's life.
    want("setting the Alt angle prints nothing in chat",
         [m for m in w.said if m.startswith("ALT ")], [])

    # NOT EVERYTHING THAT TURNS. A portrait card and a deck both have
    # to come through a flip with no angle at all: zero is the right
    # answer for a portrait card, and a deck is not a card.
    port = [o for o in w.table.values()
            if o.name.startswith("Experiment") or o.name.startswith("Splice")]
    for o in port[:1] + [deck(w, "Splices")]:
        if o is None:
            continue
        before = angle(o)
        o.setRotation(g.FACEDOWN)
        g.onObjectRotate(o, 0, 180, "White", 0, 0)
        drain(w)
        want("flipping %s leaves its Alt angle alone" % o.name,
             angle(o), before)

    # THE SCRIPT TURNS ONE OVER TOO. A character on side B is dealt
    # face down by showChar, which is a flip onObjectRotate never
    # hears about - the player did not make it.
    for game, setup in (("AoS", "setupAoS"), ("IMP", "setupImposter")):
        w, g = start("Standard", 0, Panel())
        getattr(g, setup)()
        drain(w)
        seen = {}
        for _ in range(12):
            a = g.charOf(game)
            if a is None:
                break
            card = [o for o in w.table.values()
                    if o.name.startswith(str(g.CARD_NAME[g.CHAR_DECK[game]]
                                             or ""))]
            if card:
                seen[bool(a.back)] = (card[0].is_face_down, angle(card[0]))
            if len(seen) == 2:
                break
            g.btnChar()
            drain(w)
        want("%s: a character on each side was dealt" % game,
             sorted(seen), [False, True])
        for back, (facedown, ang) in sorted(seen.items()):
            want("%s: side %s is dealt face %s"
                 % (game, "B" if back else "A", "down" if back else "up"),
                 facedown, back)
            want("%s: ...and the Alt view is given the matching angle"
                 % game, ang, down if back else up)


def take_from(w, g, deckname, x, z, nick=None):
    """Deal one card off a deck onto (x, z), the way the script would.

    NOT BY REACHING INTO .kids. A card inside a deck carries the same
    "in a container" flag as a card inside a bag - which is right,
    because getAllObjects cannot see either - and lifting one out by
    hand leaves the flag set. The card then sits on the table where
    nothing can find it, so a check that something DID NOT happen to
    it passes for the wrong reason. That is exactly what hid a sweep
    that bags the Splices a Rat is holding.
    """
    d = deck(w, deckname)
    if d is None or not d.kids:
        return None
    arg = {"position": w.lua.table_from([x, 1.6, z]), "smooth": False}
    if nick is not None:
        got = [k for k in d.kids if k.name == nick]
        if not got:
            return None
        arg["guid"] = got[0].guid
    c = d.takeObject(w.lua.table_from(arg))
    drain(w)
    return c


def finale_assertions():
    """Each game's last button: clear the old table, deal the new one.

    All three finales are REACHED rather than set up, so no setup deals
    them and nothing on the table could take their cards out of the box
    - Final Exams, Tyrant Attacks and Advanced Programs sat in their
    bags for the life of the mod. IN_THE_BAG has said "a later script
    option starts the exam" since it was written.

    WHAT IS EASY TO GET WRONG IS NOT THE DEALING. It is the sweep: each
    finale puts away the part of the table the game has finished with,
    and each of the three has something sitting in the middle of that
    which it must NOT touch - NAP's Completed Credits pile is the
    record the exam pool is built from, BAT's Rats keep their own
    Splices, and AoS still reveals a Limitation per Program. So every
    case below checks a keeper as well as a leaver.
    """
    # NAP'S IS THE MASTER ADEPT SINCE 2026-12-28. It was the Final
    # Exam, behind a toggle, for one day; Jon dropped the choice after
    # pressing the button and getting the ending he had not asked for.
    # startExam is kept and reached by nothing, like AoS's
    # startAdvanced, and master_adept_assertions calls it directly.
    FIN = {"NAP": ("Start the Final Exam", "setupNAP"),
           "BAT": ("Start the Tyrant Battle", "setupBAT"),
           "AoS": ("Start the Finale", "setupAoS")}

    def pressed(pan):
        return [b for b in pan.buttons if b["fn"] == "btnFinale"]

    # NO BUTTON BEFORE THERE IS A GAME, and none for the Imposter
    # scenario, which has no finale to start because it IS one.
    w, g = start("Standard", 0, Panel())
    g.refreshPanel()
    want("a bare table offers no finale", pressed(g.PANEL), [])
    w, g = start("Standard", 3, Panel())
    g.setupImposter()
    drain(w)
    want("the Imposter scenario offers no finale", pressed(g.PANEL), [])

    for game, (label, setup) in sorted(FIN.items()):
        w, g = start("Standard", 0, Panel())
        getattr(g, setup)()
        drain(w)
        shown = pressed(g.PANEL)
        want("%s offers its finale once it is set up" % game,
             [b["label"] for b in shown], [label])
        before = dict((o.guid, o.name) for o in w.table.values())
        g.btnFinale()
        drain(w)
        want("%s: ...and the button goes once it is pressed" % game,
             pressed(g.PANEL), [])
        # PRESSED AGAIN, NOT ASKED ABOUT. This read the flag and the
        # panel and called that "does nothing", so removing the guard
        # in btnFinale passed it: the button is gone from the panel
        # either way, and a second press deals a second set of Final
        # Exams onto the first.
        # AoS DEALS NOTHING AT ITS FINALE any more - the three stages are
        # the Assemblies the player built, which have been on the table
        # since setup. So the number here is the offer dealt at setup,
        # and what it asserts is that the finale's sweep leaves them
        # alone. READ FROM AOS_OFFER, because it was a literal 6 until
        # 2026-12-15 and the offer is the one thing about AoS setup that
        # has moved twice.
        dealt = {"NAP": ("Final Examinations", 9),
                 "BAT": ("Tyrant Attacks", 7),
                 "AoS": ("Assemblies", int(g.AOS_OFFER))}[game]
        want("%s: the finale deals %d %s" % (game, dealt[1], dealt[0]),
             out(w, dealt[0]), dealt[1])

        def shape():
            """How those cards are arranged, not just how many.

            Counting them is not enough: deckOut finds a deck already
            on the table and simply moves it, so a second press deals
            no extra cards in two of the three games. What it used to
            do was turn a SECOND Tyrant Attack face-up, which changed
            the commit colour and shortened the deck, and was only
            ever visible in the split. ONE IS FLIPPED AGAIN SINCE
            2026-12-16, so that failure is live once more and this is
            what stands between it and the table: a second press would
            make the split [(1, False), (1, False), (5, True)] where the
            first leaves [(1, False), (6, True)], and the COUNT stays 7
            through both, which is why the split is the claim.

            """
            return sorted((len(o.kids) or 1, o.is_face_down)
                          for o in w.table.values()
                          if o.name.startswith(names_of(dealt[0])))

        was, said = shape(), len(w.said)
        g.btnFinale()
        drain(w)
        want("%s: ...and pressing it again changes nothing" % game,
             (out(w, dealt[0]), shape()), (dealt[1], was))
        # AND DOES NOT RUN. The two above are worth having but neither
        # can fail on its own: deckOut gathers a deck's stray cards
        # back in before it deals, so a second run of any of the three
        # puts the table back exactly as it was. What it really costs
        # is a re-shuffle - BAT would deal the five Splices a fresh
        # random order under a battle already in progress - and the
        # only deterministic mark a second run leaves is that it
        # speaks again.
        want("%s: ...and says nothing further" % game, len(w.said), said)
        want("%s: the finale printed nothing in red" % game, w.errors[:2], [])
        # THE FELT IS STILL THERE. The overlay is 56 units wide and
        # lies at the middle of the table, so its CENTRE sits inside
        # one of the spaces a finale sweeps - NAP's falls in an
        # Assignment box - and a sweep by position finds it there and
        # bags the table out from under the game. That is exactly what
        # the first version of this did, with all of the assertions
        # above it passing.
        want("%s: ...and the table overlay is still on the table" % game,
             bool([o for o in w.table.values()
                   if o.name.endswith(" Table")]), True)
        want("%s: ...and so is the rulebook and both counters" % game,
             sorted(o.name for o in w.table.values()
                    if o.name.endswith(" Rules")
                    or o.name in ("Credit Record", "Banked Opportunities",
                                  "Health Readout")),
             sorted(n for n in (
                 # AoS's FINALE IS THE ATTRITION ONE SINCE 2026-12-27,
                 # and for one day it had a book of its own, so pressing
                 # the button swapped the corner to "AoS Attrition Rules".
                 # It is a chapter of rules/aos.html now, like BAT's and
                 # NAP's, so all three keep the book they set up with.
                 # AND NAP'S MOVED FOR TWO DAYS, 2026-12-28 to
                 # 2026-12-30, while the Master Adept was a DRAFT ending
                 # beside a calibrated one and kept a book of its own in
                 # the NAP box. Jon folded it into rules/nap.html on the
                 # 30th and that book went, so all three games now keep
                 # the book they set up with - which is what this
                 # assertion is really for: a finale that swaps the
                 # corner is a finale with a second book, and this set
                 # has had three of those and retired every one.
                 {"NAP": ["NAP Rules", "Credit Record",
                          "Banked Opportunities"],
                  "BAT": ["BAT Rules", "Health Readout"],
                  "AoS": ["AoS Rules"]}[game])))
        want("%s: ...and raised no setup error" % game,
             [m for m in w.said if "Setup error" in m][:2], [])
        # NOTHING IS LEFT LYING ON THE FELT. A card swept off a space
        # travels through OFF on its way to the bag, and one the bag
        # refuses stays there - which is the bug that left five ghost
        # cards on the AoS table.
        want("%s: the finale strands nothing in the staging band" % game,
             [o.name for o in w.table.values()
              if at_staging(g, o.pos[0], o.pos[2])][:3], [])
        g.btnPack()
        drain(w)
        want("%s: and Pack up still empties the table after it" % game,
             sorted(set(o.name for o in w.table.values()
                        if g.packable(o))), [])

    # ---- NAP: the exam comes out, the record stays -------------------
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    want("NAP deals no Final Exams during setup", out(w, "Final Exams"), 0)
    # A DAY'S PLAY, not a fresh table. The Completed Credits pile is
    # the record the exam pool is built from and it sits inside the
    # area the exam sweeps; empty, there is nothing there to sweep, so
    # a sweep that took it passed every check here. One completed Task
    # on it is the whole difference. taken out of the deck the way the
    # script takes one, because a card lifted out of a deck's kids by
    # hand is still flagged as being inside a container and nothing on
    # the table can see it - which is how the same mistake hid the BAT
    # case below.
    done = take_from(w, g, "Assignment",
                     float(g.PILE_X), float(g.NAP_ROW_Z) - float(g.NAP_GAP))
    coupon = take_from(w, g, "Assignment",
                       float(g.PILE_X),
                       float(g.NAP_ROW_Z) - 2 * float(g.NAP_GAP))
    # CALLED DIRECTLY SINCE 2026-12-28, because no button reaches it any
    # more: NAP's finale button is the Master Adept. startExam is kept
    # for the reason startAdvanced is - it is the ending rules/nap.html
    # describes and simulation/nap.py models, so it is the only NAP
    # finale any figure in this repository is about - and everything
    # below is why keeping it untested would be keeping a corpse: the
    # sweep, the face-down deal and the Time Slots that stay out are
    # rules nothing else in this file asserts.
    g.startExam()
    drain(w)
    want("the Completed Credits pile survives the exam",
         done is not None and done.guid in w.table, True)
    want("...and so do the Banked Opportunities under it",
         coupon is not None and coupon.guid in w.table, True)
    want("the Final Exam draws 3 exams and no more",
         out(w, "Final Exams"), 3)
    # ...AND ALL THREE FACE DOWN, which is the opposite of what this
    # asserted until 2026-11-25. rules/nap.html prints "draw 3 Final
    # Exams one at a time, turning each over only as you come to it",
    # so a face-up row is the rule broken and the mod has always dealt
    # them down. The expectation was simply wrong, and being wrong in
    # the direction of a passing-looking failure is why it survived.
    want("...all three face down, turned over only as you come to one",
         sorted(o.is_face_down
                for o in w.table.values()
                if o.name.startswith(names_of("Final Exams"))),
         [True, True, True])
    # ONE TO A TIME SLOT, since 2026-11-30, and in the FIRST
    # Assignment space of each row. They lay in a row of their own
    # above until then, on the spaces the Assignment deck had just
    # vacated; the day's three rows are the shape the game was played
    # in, and the session card beside an exam is what names it.
    want("...one in the first Assignment space of each row",
         sorted(round(o.pos[0], 2) for o in w.table.values()
                if o.name.startswith(names_of("Final Exams"))),
         [round(float(g.examSlotX()), 2)] * 3)
    want("...and one on each of the three Time Slot rows",
         sorted(round(o.pos[2], 2) for o in w.table.values()
                if o.name.startswith(names_of("Final Exams"))),
         sorted(round(float(g.napRowZ(r)), 2)
                for r in range(1, int(g.NAP_ROWS) + 1)))
    for gone in ("Assignment",):
        want("...and the %s cards are back in the box" % gone,
             [o.name for o in w.table.values()
              if o.name.startswith(gone)][:3], [])
    # THE TIME SLOTS DO NOT GO. Jon's call of 2026-11-30: an exam sits
    # in each row and the Morning, Afternoon and Evening card beside
    # it says which session it is, so the day stays on the table.
    #
    # BY PLACE AND NOT BY NAME: the first of the three is the deck
    # object itself, standing on row one and holding the one card it
    # has left. That is what spread() does everywhere in this file and
    # it is what the player sees in every other row of every game, so
    # it is not the exam's business - but a name test would read it as
    # a missing session.
    want("...and the three Time Slot cards stay out, one to a row",
         sorted(round(o.pos[2], 2) for o in w.table.values()
                if o.name.startswith("Time Slot")
                and abs(o.pos[0] - float(g.ASSIGN_X)) < 0.01),
         sorted(round(float(g.napRowZ(r)), 2)
                for r in range(1, int(g.NAP_ROWS) + 1)))
    # THE KEEPERS. The two piles and the Apprentice are what the exam
    # is played with, and all three sit inside the area being swept.
    want("...while the Apprentice stays on the table",
         bool([o for o in w.table.values()
               if o.name.startswith("Apprentice")]), True)
    want("...and so do both pile counters",
         sorted(o.name for o in w.table.values()
                if o.name in ("Credit Record", "Banked Opportunities")),
         ["Banked Opportunities", "Credit Record"])

    # ---- BAT: the Attacks come out, and both halves survive --------
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    want("BAT deals no Tyrant Attacks during setup",
         out(w, "Tyrant Attacks"), 0)
    # A PLAYED TABLE, not a fresh one. Wake-Up has to tell a part that
    # has been grafted from one the old Tyrant reclaimed and from one
    # still in the carcass, and after a bare setup there is no
    # difference to get wrong: all three are in the deck.
    #
    # THREE PLACES, not two: the carcass pile is a real third thing
    # now, because "combine the old Tyrant's undrawn deck and its
    # discard, shuffle them, and stand them up as its Splices" is what
    # builds the wall, and the undrawn half used to go in the box.
    graft = take_from(w, g, "Splices",
                      float(g.batGraftDeckX()),
                      float(g.batRowZ(int(g.BAT_DECK_ROW))))
    back = take_from(w, g, "Splices",
                     float(g.batTyrantDeckX()),
                     float(g.batRowZ(int(g.BAT_TRASH_ROW))))
    carcass = int(g.BAT_CARCASS)
    g.btnFinale()
    drain(w)
    want("the Tyrant Battle deals all 7 Attack cards",
         out(w, "Tyrant Attacks"), 7)
    attacks = [o for o in w.table.values()
               if o.name.startswith(names_of("Tyrant Attacks"))]
    # SIX FACE-DOWN AND ONE TURNED UP, AND THAT IS THE RULE AGAIN SINCE
    # 2026-12-16. A card was turned up here until 2026-11-17, when Jon
    # took it out for the free first attack; his revision of that date
    # puts it back - "Reveal an Attack card, but do not apply the
    # effect (the card is there for the Commit Color)" - because the
    # free first attack was measured at +2.0 / +0.7 / -0.1 / +0.2 and
    # batrev had gone on seeding the colour regardless.
    #   THE TOTAL IS STILL SEVEN, so the count alone could never have
    # caught this in either direction: it is the SPLIT that carries the
    # rule, which is why both halves are asserted here and the discard
    # space is checked for exactly one card rather than for emptiness.
    want("...as a face-down deck of six with one Attack turned up",
         sorted((len(o.kids) or 1, o.is_face_down) for o in attacks),
         [(1, False), (6, True)])
    want("...and that one card is on the Attack discard space",
         [o.name for o in w.table.values()
          if abs(o.pos[0] - float(g.batRightX(int(g.BAT_ATTACK_UP)))) < 0.05
          and abs(o.pos[2] - float(g.batRowZ(2))) < 0.05
          and o.name.startswith(names_of("Tyrant Attacks"))],
         [o.name for o in attacks if not o.is_face_down])

    # THE LAB'S CLOCK GOES IN THE BOX AND NOTHING ELSE DOES.
    want("...and the Experiment deck is back in the box",
         [o.name for o in w.table.values()
          if o.name.startswith("Experiments")], [])
    want("...while a part grafted onto the Prototyrant stays put",
         graft is not None and graft.guid in w.table, True)
    # AND THE WALL IS THE TWO HALVES TOGETHER, on the carcass pile's
    # own space. A wall built from the discard alone is as deep as the
    # lab was long and never the eight the rulebook allows for.
    wall = [o for o in w.table.values()
            if o.name.startswith(("Splice", "Specimen"))
            and abs(o.pos[0] - float(g.batTyrantDeckX())) < 0.6
            and abs(o.pos[2]
                    - float(g.batRowZ(int(g.BAT_DECK_ROW)))) < 1.0]
    # THIRTEEN WENT IN AND ONE WAS GRAFTED, so twelve stand up as the
    # wall: the undrawn carcass plus the one part reclaimed, which is
    # what the two halves of this pile add up to by conservation. The
    # old battle put the undrawn half in the box, which made the wall
    # as deep as the lab was long and never the eight the book allows.
    want("...and the wall is the undrawn carcass AND what it reclaimed",
         sum((len(o.kids) or 1) for o in wall), carcass - 1)
    want("...so nothing is left on the reclaimed discard",
         [o.name for o in w.table.values()
          if o.name.startswith(("Splice", "Specimen"))
          and abs(o.pos[0] - float(g.batTyrantDeckX())) < 0.6
          and abs(o.pos[2]
                  - float(g.batRowZ(int(g.BAT_TRASH_ROW)))) < 1.0], [])

    # ---- AoS: the STAGES finale deals nothing, and takes nothing away -
    # The three stages are the Assemblies the player built, and the script
    # never saw an install happen - which three they are is a fact about
    # the cards. So the finale's whole job here is the sweep, and the test
    # that matters is what it does NOT sweep.
    #
    # CALLED DIRECTLY, BECAUSE NO BUTTON REACHES IT SINCE 2026-12-27.
    # FINALE.AoS points at startAttritionFinale now, and these assertions
    # went on passing through btnFinale for as long as the two endings
    # swept the same way - the element-mat ones are what finally told
    # the two apart. Keeping the block is the point: startAdvanced is
    # the ending rules/aos.html describes and simulation/aos.py models,
    # and an unreachable function with no test is one nobody can bring
    # back.
    w, g = start("Standard", 0, Panel())
    g.setupAoS()
    drain(w)
    # THE COUNT COMES FROM AOS_OFFER, not from a literal: it went six ->
    # five on 2026-12-15 and the three owners of that number are the model,
    # rules/aos.html and lua.lua, bound by check_app_sync.py.
    _offer = int(g.AOS_OFFER)
    want("AoS deals its whole Assembly offer during setup",
         out(w, "Assemblies"), _offer)
    g.startAdvanced()
    drain(w)
    want("the finale deals no further Assemblies",
         out(w, "Assemblies"), _offer)
    want("...and leaves every one of them where it was",
         sorted(round(o.pos[0], 2) for o in w.table.values()
                if o.name.startswith("Assembly")),
         [round(float(g.aosMid(k, int(g.AOS_OFFER))), 2)
          for k in range(1, int(g.AOS_OFFER) + 1)])
    want("...still design side up, for the player to turn by hand",
         sorted(set(o.is_face_down for o in w.table.values()
                    if o.name.startswith("Assembly"))), [False])
    want("...and the element mats, which every stage still needs",
         out(w, "Element Mats"), int(g.AOS_MATS))
    want("...with the Program deck put away",
         [o.name for o in w.table.values()
          if o.name.startswith("Specialized Program")
          or o.name.startswith("Program")], [])
    # THE LIMITATIONS STAY. An Advanced Program is run by the ordinary
    # rule, Limitation and all - the model runs the finale through the
    # same run_program - so sweeping them is the plausible mistake.
    want("...and the Limitation deck still on the table",
         bool([o for o in w.table.values()
               if o.name.startswith(names_of("Limitations"))]), True)
    want("...and the element mats too",
         out(w, "Element Mats"), int(g.AOS_MATS))


def markers_home_assertions():
    """Pack up puts every die, the Chip and the Dial back in their row.

    THERE ARE FOUR PURPLE DICE AND ONE NAME BETWEEN THEM. markersHome
    walked DICE_HOME, which is keyed by nickname, and marker() answers
    with the first object of that name - so of the four Purple dice
    Pack up could fetch exactly one, and the same for Blue, Green and
    Yellow. A setup only ever moves the Chip, the Dial and the stat
    dice, so a check that only ran a setup would barely notice; what
    leaves fourteen dice strewn over the table is PLAYING, which is
    what the scatter below stands in for.

    Checked after each game in turn, because each one starts them in
    a different place.
    """
    for which in ("BAT", "NAP", "AoS", "IMP"):
        w, g = start("Standard", 3, Panel())
        {"BAT": g.setupBAT, "NAP": g.setupNAP,
         "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
        drain(w)
        home = dict((str(k), [float(v) for v in p.values()])
                    for k, p in g.MARKER_HOME.items())
        want("%s: every loose object has a place to go back to" % which,
             sorted(home) == sorted(w.markers), True)
        moved = [o.name for gid, o in w.markers.items()
                 if abs(o.pos[0] - home[gid][0]) > 0.05
                 or abs(o.pos[2] - home[gid][1]) > 0.05]
        want("...and %s moves some of them" % which, bool(moved), True)
        # PLAYED WITH. Every die ends a game somewhere it was spent,
        # and that is the state Pack up has to clear - not the tidy
        # one a setup leaves.
        for i, o in enumerate(w.markers.values()):
            o.pos = (-20.0 + (i % 8) * 5.0, 1.6, 12.0 - (i // 8) * 6.0)
        g.btnPack()
        drain(w)
        away = sorted(set(
            o.name for gid, o in w.markers.items()
            if abs(o.pos[0] - home[gid][0]) > 0.05
            or abs(o.pos[2] - home[gid][1]) > 0.05))
        want("...and pack up brings every one of them back", away, [])
    # AND NO TWO OF THEM SHARE A PLACE, which is the other half of
    # keying this by GUID: a table that sent two dice to one spot
    # would pass the check above and pile them up.
    w, g = start("Standard", 0, Panel())
    seats = [tuple(round(float(v), 2) for v in p.values())
             for p in g.MARKER_HOME.values()]
    want("no two loose objects go home to the same place",
         len(set(seats)), len(seats))


def landing_assertions():
    """No setup deals a card onto something already standing there.

    A card dropped on a deck joins it. OFF - the point every takeObject
    in the script drops at on the way somewhere - WAS pad(3), one of
    the five places a deck is parked while it is being built, so AoS
    spent its whole middle step dropping cards onto the Specialized
    Programs deck. Jon's table showed the symptom the wrong way round:
    the Program deck was perfectly correct, and five of its own cards
    were ALSO lying in the staging band.

    Reads every pair, not the pair that was wrong, so a new deal onto
    an occupied spot fails here too.
    """
    for which in ("BAT", "NAP", "AoS", "IMP"):
        for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
            for tier in (0, 1, 2, 3):
                w = run(lvl, tier, which)
                want("%s %s t%d deals nothing onto an occupied spot"
                     % (which, lvl, tier), w.landings, [])
    # AND THE TWO POINTS CANNOT BE THE SAME POINT, which is the whole
    # of the bug above stated in one line.
    lua = lupa.LuaRuntime(unpack_returned_tuples=True)
    w, src = build(lua)
    install(lua, w)
    lua.execute(src)
    g = lua.globals()
    off = [round(float(v), 3) for v in g.OFF.values()]
    want("no staging pad is the point cards are taken to",
         [i for i in range(1, 6)
          if [round(float(v), 3) for v in g.pad(i).values()] == off], [])
    want("...and none of them is within a card of it",
         [i for i in range(1, 6)
          if abs(float(g.pad(i)[1]) - off[0]) < float(g.CARD_W)], [])


RULES_DIR = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "rules")


def md5(path):
    """Eight hex of a file's md5 - what build_mod puts in the URL."""
    return hashlib.md5(io.open(path, "rb").read()).hexdigest()[:8]


def draft_finale_assertions():
    """AoS's SECOND ending: the finale draft kit, dealt.

    THE BUG THIS EXISTS FOR WAS NOT IN ANY CODE. The kit shipped on
    2026-12-23 with no way to reach it - five decks in the AoS box and a
    line in a markdown file - and what happened at the table was that
    "Start the Finale" was pressed, correctly ran the SHIPPED stages
    finale, and was reported as nothing happening. Every check in the
    repository passed. So what is asserted here is reachability as much
    as dealing: the button exists, only for AoS, only once a game is on
    the table, and it is NOT the same button as the shipped one.

    AND ONLY ONE ENDING PER TABLE. Both buttons set STATE.finale, so
    starting either takes both off the panel. That is the whole of the
    "two finales on one table" guard, and it is one flag - which is
    exactly the kind of thing that works until somebody gives the
    second button a flag of its own.
    """
    KIT = (("Attrition Missions", "Mission", 8),
           # FIVE, AND THEY NEVER LEAVE THE TABLE. The draft kit dealt four
           # as a supply you reached into; these are the whole clock, laid
           # out as a row at setup and only ever flipped.
           ("Attrition Threats", "Attrition Threat", 5),
           # THE PAYLOAD IS A STACK of three, not a one-card track: the set
           # prints cards, the 20 dice and the dial chip, so the track's
           # borrowed token became the cards themselves.
           ("Attrition Payload", "Payload", 3),
           # AND THE ASSEMBLIES ARE NOT HERE, SINCE 2026-12-27. They were,
           # for one day, as a nine-card face-up swap stack the player
           # traded three cards into by hand. SETUP deals them now - they
           # are the Assemblies - so the finale has nothing to hand over
           # and this list is back to the three decks the ending itself
           # introduces. What asserts they are out is the offer assertion
           # at the end of this function.
           )

    def on_table(w, deckname, cardname):
        n = 0
        for o in w.table.values():
            if o.name == deckname:
                n += max(1, len(o.kids))
            elif o.name == cardname or o.name.startswith(cardname + " "):
                n += 1
        return n

    def shipped(pan):
        return [b["label"] for b in pan.buttons if b["fn"] == "btnFinale"]

    # ONE FINALE BUTTON PER GAME, WHICH IS THE WHOLE POINT OF THIS BLOCK
    # SINCE 2026-12-27. AoS carried two for three days - the shipped
    # stages ending and the attrition one beside it - and Jon's report
    # was simply "There are two finale buttons". FINALE has one entry a
    # game now and the panel draws one row, so a second button appearing
    # anywhere is a typo in that table and nothing else.
    w, g = start("Standard", 0, Panel())
    g.refreshPanel()
    want("a bare table offers no finale", shipped(g.PANEL), [])
    for game, setup, label in (("BAT", "setupBAT", "Start the Tyrant Battle"),
                               ("NAP", "setupNAP", "Start the Final Exam")):
        w, g = start("Standard", 0, Panel())
        getattr(g, setup)()
        drain(w)
        want("%s offers exactly one finale button" % game,
             shipped(g.PANEL), [label])
    w, g = start("Standard", 3, Panel())
    g.setupImposter()
    drain(w)
    want("the Imposter scenario offers no finale button -- it IS one",
         shipped(g.PANEL), [])

    w, g = start("Standard", 0, Panel())
    g.setupAoS()
    drain(w)
    want("AoS offers exactly one finale button once it is set up",
         shipped(g.PANEL), ["Start the Finale"])
    want("...and nothing beside it", g.PANEL.overlaps(), [])
    want("...and its label fits its button", g.PANEL.overflowing(), [])

    # AND IT DEALS THE ATTRITION FINALE, not the stages one. This is the
    # assertion that would have failed if FINALE.AoS were left pointing
    # at startAdvanced, which is still in the file and reached by
    # nothing.
    w, g = start("Standard", 0, Panel())
    g.setupAoS()
    drain(w)
    before = out_count(w, "Limitations") + out_count(w, "Limitation")
    g.btnFinale()
    drain(w)
    want("pressing it takes the finale button off",
         shipped(g.PANEL), [])
    want("the attrition finale prints nothing in red", w.errors[:2], [])
    for deckname, cardname, n in KIT:
        want("the attrition finale deals %s" % deckname,
             on_table(w, deckname, cardname), n)

    # AND NOTHING LANDS ON TOP OF ANYTHING ELSE. THIS IS THE QUESTION NO
    # CHECK IN THIS REPOSITORY WAS ASKING. Every other assertion here is
    # about what ONE call puts where: the right cards, the right order,
    # the right spacing, the right row. Nothing compared a finale's
    # positions against the positions SETUP had already filled, so the
    # five threats were dealt straight through the four element mats -
    # at aosMid(k, 5) against mats at aosMid(k, 4), alternating across
    # ROW3 - and all 2845 assertions passed. The report was "the
    # overlay".
    #
    # THE WINDOW IS THE PAINTED BOX, which is the honest definition of
    # a collision on this table: AOS_BOX_HW/HD are sized so that two
    # boxes at the standard pitch do not touch, so anything inside that
    # window is two cards sharing felt. It caught a second one the same
    # minute: the Covert Assembly was offset from its stack by AOS_COL,
    # a COLUMN pitch used as a row gap, and lay across it.
    _hw, _hd = 2 * float(g.AOS_BOX_HW), 2 * float(g.AOS_BOX_HD)
    _at = [(o.name, o.pos[0], o.pos[2]) for o in w.table.values()
           if not o.name.endswith((" Table", " Rules"))]
    want("the attrition finale lands nothing on top of anything else",
         sorted("%s / %s" % (a[0], b[0])
                for i, a in enumerate(_at) for b in _at[i + 1:]
                if abs(a[1] - b[1]) < _hw and abs(a[2] - b[2]) < _hd), [])
    # AND THE ROW IT NEEDED IS THE ONE IT EMPTIED. The element mats do
    # nothing in this finale and ROW3 is the only row the book leaves
    # free - "Keep the machine. Your Assemblies stay on the table" -
    # so they go back in the box and the five threats take the width.
    want("...because the element mats went home", out(w, "Element Mats"), 0)
    # THE MISSION DECK IS EIGHT MISSIONS AND NOTHING ELSE, which is the
    # simplification that retired a whole class of bug. AoSD_Missions was
    # fourteen cards of two kinds - six Overheat cards sharing the mission
    # back - so it needed a `names` list, a published DRAFT_OVERHEAT and a
    # Lua loop over it, three owners of one list. A Program's two uses
    # replaced those cards, so the positional nicknames are true again.
    want("the Mission deck is eight missions, named positionally",
         sorted(k.name for o in w.table.values()
                if o.name == "Attrition Missions" for k in o.kids),
         ["Mission %d" % k for k in range(1, 9)])

    # AND THE THREATS ARE A ROW, NOT A PILE. This is a RULE and not a
    # layout: the turn names the RIGHTMOST Approaching card, so five cards
    # in a heap is a different game. lineUp() takes them by name, so the
    # row is in order and spread across x - asserted as five distinct x
    # positions, which a stack could not produce.
    #
    # THE DECK OBJECT IS ONE OF THE FIVE. lineUp leaves card 1 inside the
    # deck and repositions it with snapFirst, because taking the
    # second-to-last card out destroys the deck and respawns its last card
    # somewhere TTS chooses - the trap the comment above lineUp describes.
    # snapFirst finds that object BY NAME PREFIX, so the deck's label has
    # to start with the card's name: this deck is 'Attrition Threats' and
    # its cards 'Attrition Threat N', the relationship 'Lab Rats' / 'Lab
    # Rat N' has by luck. With card='Threat' snapFirst matched no deck,
    # grabbed 'Threat 2' and dragged it into slot 1 - slot 2 empty, deck
    # adrift. That is what these three assertions are really watching.
    row = sorted((o for o in w.table.values()
                  if o.name.startswith("Attrition Threat")),
                 key=lambda o: o.pos[0])
    # ON THE ELEMENT MATS' OWN PITCH, which is the fix for the overlap
    # the assertion below this one caught. A centred row of five sits at
    # integer multiples of AOS_COL and the mats at half-integer ones, so
    # the two interleave; sharing the mats' pitch is what lets one row of
    # painted boxes serve both phases. READ OUT OF aosThreatX AND NOT
    # RETYPED: the whole point is that these are the mats' spaces.
    want("the five threats are laid out in a row, not stacked",
         [round(o.pos[0], 2) for o in row],
         [round(float(g.aosThreatX(k)), 2) for k in range(1, 6)])
    want("...on the four element-mat spaces and one more",
         [round(float(g.aosThreatX(k)), 2) for k in range(1, 5)],
         [round(float(g.aosMid(k, g.AOS_MATS)), 2) for k in range(1, 5)])
    want("...all on one line",
         sorted({round(o.pos[2], 2) for o in row}),
         [round(float(g.AOSF_THREAT_Z), 2)])
    # AND IN ORDER, WHICH IS A RULE. The turn names the RIGHTMOST
    # Approaching card, so the row has to be laid out 1..5 left to right -
    # lineUp takes them by name for exactly this reason. Card 1 is the one
    # still in the deck, at the left-hand end.
    want("...in order, left to right",
         [o.name for o in row[1:]],
         ["Attrition Threat %d" % k for k in range(2, 6)])

    # THE LIMITATION DECK STAYS, for finale_assertions' reason: this
    # finale reveals one per run too (rules/aos_mission_draft.html).
    want("...and leaves the Limitation deck out",
         out_count(w, "Limitations") + out_count(w, "Limitation") > 0, True)
    # AND THE ASSEMBLY OFFER IS STILL ON THE TABLE, UNTOUCHED. The book
    # says "Keep the machine. Your Assemblies stay on the table", and
    # since 2026-12-27 those cards ARE the one-sided ones - setup deals
    # them, nicknamed 'Assembly N' under the names the retired
    # double-sided decks used to carry. So this assertion changed meaning
    # without changing its number: it used to prove the finale's swap
    # stack had not been confused with the offer, and now it proves the
    # finale leaves the built machine where it stands.
    want("...and leaves the Assembly offer alone",
         sum(1 for o in w.table.values()
             if o.name.startswith("Assembly ")), g.AOS_OFFER)

    # WHICH WAY UP. The Mission deck is the only face-down thing the
    # kit deals; the Threats are back='unique', so their BACK is a game
    # face - Imminent - and a face-down stack would show a state the finale
    # has not reached. The Payload stack is face up for its own reason: the
    # number on the top card is the margin.
    down = sorted(o.name for o in w.table.values()
                  if o.is_face_down and (o.name.startswith("Attrition ")
                                         or o.name.startswith("Mission")
                                         or o.name.startswith("Payload")
                                         or o.name.startswith("Covert ")))
    want("only the Mission deck is dealt face down", down,
         ["Attrition Missions"])

    # AND THE BOOK IN THE CORNER IS THE KIT'S. The decks are the half a
    # player can see; the rules are the half that says what to do with
    # them, and shipping the first without the second is what the kit
    # was reported as on 2026-12-24 - "it is unclear how the finale
    # works". The shipped AoS book describes a different ending.
    def corner(w):
        return sorted(o.name for o in w.table.values()
                      if o.name.endswith(" Rules"))

    # THE BOOK IN THE CORNER IS THE AoS RULEBOOK, since 2026-12-27. For one
    # day it was "AoS Attrition Rules", a fifth Custom_PDF under a button
    # reading "Rules: AoS attrition" - and for that day the book filed under
    # "AoS Rules" described the stages ending no button had started. The
    # finale is in rules/aos.html now, so the corner keeps the book the
    # setup put there and the player has one AoS rulebook, not two.
    want("the finale leaves the AoS rulebook in the corner",
         corner(w), ["AoS Rules"])
    want("...under a button that names the game",
         [b["label"] for o in w.table.values()
          if o.name == "AoS Rules" for b in o.buttons],
         ["Rules: AoS"])
    want("...and no second AoS book is anywhere on the table or in a bag",
         sorted({k.name for b in w.byguid.values() if b.bag
                 for k in b.kids if "Attrition" in k.name}
                | {o.name for o in w.table.values()
                   if "Attrition Rules" in o.name}),
         [])

    # IT SURVIVES THE NEXT BUMP, which is the half that is easy to get
    # wrong. refreshPanel reloads the corner from rulesWanted() EVERY
    # time it runs - a difficulty click, a counter, a dial - so a draft
    # book chosen once and not recorded in STATE would be swapped back
    # to the shipped one by the first thing the player touched.
    g.btnDiff()
    drain(w)
    want("...and a panel bump leaves it alone", corner(w), ["AoS Rules"])

    # AND A SETUP LEAVES IT THERE TOO. This asserted that setting AoS up
    # RESTORED the shipped book, because the finale had swapped it; with one
    # book per game there is nothing to restore, and the thing worth
    # checking is that the corner never goes empty.
    g.setupAoS()
    drain(w)
    want("setting AoS up again leaves one AoS book in the corner",
         corner(w), ["AoS Rules"])
    want("...and offers its one finale button again",
         shipped(g.PANEL), ["Start the Finale"])



def master_adept_assertions():
    """NAP's ONE ending since 2026-12-28: the Master Adept.

    WHAT THIS BLOCK IS REALLY FOR IS REACHABILITY, for the fourth time.
    The AoS kit shipped with no button, then with no rulebook, then with
    a rulebook the script had no name for; the Master Adept shipped
    behind a toggle nobody found. Each time every registry agreed and a
    player could not get at the thing. So the first claims here are
    about the BUTTON - that it exists, that it names this ending, and
    that pressing it deals it - and not that the cards are in the box.

    AND THE TOGGLE IS GONE, which is most of what this block now
    guards. For one day the finale button read `Start the Final Exam`
    whatever an `Ending` control on the Pack-up row was set to, so the
    panel both hid the choice and lied about it. `no_ending_toggle`
    below fails if any such control comes back without the label
    following it.
    """
    def on_table(w, deckname, cardname):
        n = 0
        for o in w.table.values():
            if o.name == deckname:
                n += max(1, len(o.kids))
            elif o.name == cardname or o.name.startswith(cardname + " "):
                n += 1
        return n

    def finale_buttons(pan):
        return [b["label"] for b in pan.buttons if b["fn"] == "btnFinale"]

    def no_ending_toggle(pan):
        return [b["label"] for b in pan.buttons
                if b["fn"] not in ("btnFinale",) and "Ending" in b["label"]]

    # THE BUTTON NAMES THE ENDING IT WILL DEAL. One button on that row,
    # as every game has had since AoS's two were reported, and its words
    # are the ones a player needs: this is the control that was missing.
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    want("NAP's finale button names the Master Adept",
         finale_buttons(g.PANEL), ["Start the Final Exam"])
    want("...and it is the only button on that row",
         len(finale_buttons(g.PANEL)), 1)
    want("...and no ending toggle came back", no_ending_toggle(g.PANEL), [])
    want("...and nothing overlaps it", g.PANEL.overlaps(), [])
    want("...and its label fits its button", g.PANEL.overflowing(), [])

    # AND THE OTHER GAMES STILL NAME THEIRS.
    for setup, label in (("setupBAT", "Start the Tyrant Battle"),
                         ("setupAoS", "Start the Finale")):
        w, g = start("Standard", 0, Panel())
        getattr(g, setup)()
        drain(w)
        want("%s still names its own ending" % setup,
             len(finale_buttons(g.PANEL)), 1)

    # PRESSING IT DEALS THE MASTER ADEPT, with no toggle touched first.
    # That is the whole of the 2026-12-28 report: the deal was right and
    # the button had never been armed.
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    g.btnFinale()
    drain(w)
    want("the finale button deals nine Master Adept Examinations",
         on_table(w, "Final Examinations", "Examination"), 9)
    # ONE ADEPT CARD, NOT TWO. The deck is two DOUBLE-SIDED cards
    # covering the four rungs, so a player's card is a (card, face) pair
    # and the other card carries two rungs nobody is playing.
    want("...and exactly one Master Adept card, not the pair",
         on_table(w, "Master Adept", "Adept Card"), 1)
    # THE SHIPPED EXAM MUST STAY IN THE BOX, which counting the nine
    # cannot prove: a finale that dealt both would read as nine too.
    want("...and leaves the shipped Final Exams in the bag",
         on_table(w, "Final Exams", "Final Exam"), 0)
    # AND THE CORNER KEEPS NAP'S OWN BOOK, since 2026-12-30: the Master
    # Adept is a chapter of rules/nap.html now, so there is no second book
    # to swap to. This assertion is TURNED AROUND rather than dropped,
    # because the failure it guards is a live one - a finale that wants a
    # book the mod does not carry gives the player MISSING RULEBOOK at the
    # moment they press the button, and that is how AoSF's key was caught.
    want("...and the corner keeps NAP's own book",
         g.rulesWanted(), "NAP")
    want("...and no second NAP book is left in the mod",
         [n for n in g.RULES_NICK.values() if "Master Adept" in n], [])
    want("...and the button has gone, as every finale button does",
         finale_buttons(g.PANEL), [])

    # THE TIME SLOT CARDS STAY ON THE TABLE, which reverses this suite's
    # own sweep of six days earlier and reverses it by retiring the REASON
    # rather than overruling the rule. The sweep stood on the deal: the
    # finale put the Master Adept and all three stacks in ONE row, so
    # Afternoon and Evening headed rows with nothing beside them. The
    # revision deals three rows of three, so each card heads a period of
    # the examination again - which is Jon's own argument of 2026-11-30 for
    # keeping them out of the shipped exam, reaching the opposite answer
    # because the deal moved under it.
    #
    # AND THE SWEEP WAS GEOMETRY BEFORE IT WAS EITHER. Until 2026-12-29 the
    # row started at ASSIGN_X, the Time Slot column itself, so nine cards
    # ran straight over the three cards heading it - the 2026-12-28 report
    # that the finale does not work. Nothing of this layout reaches that
    # column: the grid starts at Assignment space 1.
    want("the Time Slot cards stay on the table",
         sorted(o.name for o in w.table.values()
                if o.name.startswith("Time Slot")),
         ["Time Slot 1", "Time Slot 2", "Time Slot 3"])

    # THREE ROWS OF THREE, ONE BESIDE EACH TIME SLOT CARD. Counting nine
    # cards cannot see nine in a heap, and a heap is what a deal that
    # ignores the slot pitch produces.
    #
    # IT IS CHECKED AS A SET OF POSITIONS AND NOT CARD BY CARD, because the
    # revision deals the grid at random - no format rule, no subject rule,
    # no redeal - so WHICH card is where is not a claim anybody can make
    # any more. The three stacks it replaced were named, and that is what
    # NAPM_FORMATS was for.
    grid = sorted((round(float(o.pos[0]), 2), round(float(o.pos[2]), 2))
                  for o in w.table.values()
                  if o.name.startswith("Examination "))
    want("the nine fill the right-hand three spaces of every row", grid,
         sorted((round(float(g.napMasterSlotX(k)), 2),
                 round(float(g.napRowZ(r)), 2))
                for r in (1, 2, 3) for k in (2, 3, 4)))

    # AND EVERY ONE OF THEM IS FACE DOWN. Only the row whose time slot has
    # come up is turned over, and the player turns it: a deal that revealed
    # the Morning would be playing step 1 of the time slot for them. This
    # is also the assertion that would catch a deal which let TTS merge the
    # nine into piles, since a deck reports no face of its own.
    want("...and all nine are face down",
         sorted(set(bool(o.is_face_down) for o in w.table.values()
                    if o.name.startswith("Examination "))),
         [True])

    # AND THE EXAMINER STARTS IN THE MORNING'S LEFT SLOT - Jon's layout of
    # 2026-12-29, reading the overlay as the 3 x 4 grid it is. It sat
    # beside the MIDDLE row for one commit, on the reasoning that an
    # examiner presides over the whole day; it does not preside over the
    # day, it walks through it, so where it sits is which period is live
    # and which way up it is is which roll. The player moves it down.
    ad = [o for o in w.table.values() if o.name.startswith("Adept Card")
          or o.name == "Master Adept"]
    want("the Master Adept starts in the Morning's left slot",
         sorted(set((round(float(o.pos[0]), 2), round(float(o.pos[2]), 2))
                    for o in ad)),
         [(round(float(g.napMasterSlotX(g.NAPM_ADEPT_SLOT)), 2),
           round(float(g.napRowZ(g.NAPM_ADEPT_ROW)), 2))])

    # AND THE TWO SPACES NOBODY FILLS ARE THE REST OF ITS JOURNEY. Three
    # rows of four painted Assignment spaces is twelve; nine papers and one
    # examiner is ten. The two the deal leaves empty are the left slots of
    # the Afternoon and the Evening, so an empty space here is not a gap in
    # the layout - it is where the Master Adept is going.
    #
    # THIS IS THE ASSERTION THAT WOULD CATCH THEM COLLIDING. The two above
    # each check one group's own positions and would both pass if the grid
    # ran over the Adept's column, or if the Adept landed in a grid cell -
    # ten cards on nine spaces still reads as nine cards in a grid and one
    # examiner somewhere sensible.
    used = set(grid) | set((round(float(o.pos[0]), 2),
                            round(float(o.pos[2]), 2)) for o in ad)
    spaces = set((round(float(g.napMasterSlotX(k)), 2),
                  round(float(g.napRowZ(r)), 2))
                 for r in (1, 2, 3) for k in (1, 2, 3, 4))
    want("the only empty Assignment spaces are the Adept's later rows",
         sorted(spaces - used),
         sorted((round(float(g.napMasterSlotX(g.NAPM_ADEPT_SLOT)), 2),
                 round(float(g.napRowZ(r)), 2)) for r in (2, 3)))

    # AND EVERY ONE OF THE TEN IS ON A PAINTED SPACE, which is the claim
    # the two assertions above cannot make: they read napMasterSlotX,
    # ASSIGN_SLOTS and NAPM_ADEPT_ROW and agree with all three whatever
    # they return. The mat prints a box for every snap point the NAP setup
    # lays, so the snap list is the only second owner here - and until
    # 2026-12-29 the reference card was dealt at ASSIGN_X, which has no
    # snap, so it stood on bare felt beside a row whose fourth space was
    # empty. An assertion that derives its expected value from the function
    # under test is a tautology.
    def snapped(x, z):
        return any(abs(float(s[0]) - x) < 0.05 and abs(float(s[1]) - z) < 0.05
                   for s in w.snaps)

    want("every card of the finale lands on a painted space",
         sorted(o.name for o in w.table.values()
                if (o.name.startswith("Examination ")
                    or o.name.startswith("Adept Card")
                    or o.name == "Master Adept")
                and not snapped(round(float(o.pos[0]), 2),
                                round(float(o.pos[2]), 2))),
         [])

    # THE ALL-FOUR-SUBJECTS ASSERTION WENT ON 2026-12-29 WITH ITS RULE. The
    # book asked for every subject among the nine while the deal was three
    # stacks by format; the revision says "completely randomized. No
    # subject-specific or format-specific placement restrictions", so there
    # is no rule left to keep and NAPM_SUBJECT has no reader. A check kept
    # after its rule is a check that fails on the correct behaviour.

    # AND EVERY RUNG GETS ITS OWN SIDE. This is the assertion that would
    # catch the pairing being off by one, which no count can see: the
    # table would hold one Adept card at every rung either way, and the
    # player would simply be reading somebody else's difficulty. Card 1
    # is Easy over Standard and card 2 is Hard over Nobulous, so the FACE
    # is half the answer - three of the four rungs are wrong if only the
    # card is right.
    for rung, card, down in (("Easy", 1, False), ("Standard", 1, True),
                             ("Hard", 2, False), ("Nobulous", 2, True)):
        w2, g2 = start(rung, 0, Panel())
        # THE DECK REALLY DIES HERE, which is the whole of why this can
        # see anything: it is two cards, so taking the rung's card
        # destroys it, and the deal that sent `adept` home filed a corpse
        # and left the other rung's card at OFF. See World.collapse.
        g2.setupNAP()
        drain(w2)
        g2.btnFinale()
        drain(w2)
        got = [(o.name, bool(o.is_face_down)) for o in w2.table.values()
               if o.name.startswith("Adept Card")]
        want("%s is dealt its own side of the Master Adept" % rung,
             got, [("Adept Card %d" % card, down)])

    # AND A FRESH SETUP PUTS THE SHIPPED BOOK BACK. The corner follows
    # STATE.finale now rather than a flag of its own, and every setup
    # clears that - without it a new NAP game would keep the Master
    # Adept rules up, because refreshPanel reloads from rulesWanted() on
    # every call.
    g.setupNAP()
    drain(w)
    want("a fresh NAP game wants the shipped book again",
         g.rulesWanted(), "NAP")
    want("...and offers the finale button again",
         finale_buttons(g.PANEL), ["Start the Final Exam"])

    # AND startExam IS KEPT THOUGH NO BUTTON REACHES IT, exactly as
    # startAdvanced is for AoS. It is the ending rules/nap.html
    # describes and simulation/nap.py models, so it is the only NAP
    # finale any figure in this repository is about; an unreachable
    # function with no test is one nobody can bring back. Called
    # DIRECTLY here for that reason - there is no longer a path to it
    # through btnFinale.
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    g.startExam()
    drain(w)
    want("startExam still deals the shipped Final Exams",
         on_table(w, "Final Exams", "Final Exam") > 0, True)
    want("...and no Master Adept Examination with it",
         on_table(w, "Final Examinations", "Examination"), 0)
    want("...and it still keeps the Time Slot cards out",
         len([o for o in w.table.values()
              if o.name.startswith("Time Slot")]) > 0, True)


def save_state_assertions():
    """A reloaded table keeps the game that is on it.

    THERE WAS NO onSave IN THIS SCRIPT UNTIL 2026-12-23. STATE came back
    as its table literal every time TTS rebuilt the table, so STATE.game
    came back nil, and onLoad's refreshPanel draws the game's own rows
    only `if CHAR_LIST[g]` and `if FINALE[g]` - a reloaded table with a
    whole game on the felt offered no finale button and no character
    button. Nothing visible was wrong. The only wrong thing was an
    absent control, which is indistinguishable from a feature nobody
    wrote, which is how it survived from the first commit.

    THE KEYS ARE READ OUT OF lua.lua AND NOT OFF THE RUNNING TABLE. A
    key whose default is nil does not exist in a Lua table, so
    pairs(STATE) cannot see `game` - the one field the whole feature is
    for. A harness that enumerated the live table would assert every
    field but that one. So the literal is parsed from the source, and a
    future field defaulting to nil fails here rather than silently
    joining `game` in needing a line of its own in restoreState.
    """
    src = io.open(os.path.join(HERE, "lua.lua"), encoding="utf-8").read()
    at = src.index("STATE = {")
    i, depth = src.index("{", at), 0
    for j in range(i, len(src)):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                break
    # DEPTH PER CHARACTER, NOT PER LINE. The first version of this
    # tracked it line by line and collected NAP, AoS and IMP as
    # top-level fields, because `pick = { NAP = 1, AoS = 1, IMP = 1 }`
    # opens and closes its table inside one line - so the line began at
    # depth 0 and every name on it was read as a field of STATE.
    body, keys, d, k = src[i + 1:j], [], 0, 0
    while k < len(body):
        if body.startswith("--", k):
            k = body.find("\n", k)
            if k < 0:
                break
            continue
        c = body[k]
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
        elif d == 0 and (c.isalpha() or c == "_"):
            m = re.match(r"(\w+)\s*=", body[k:])
            if m:
                keys.append(m.group(1))
                k += m.end()
                continue
        k += 1
    want("the STATE literal still has the fields this asserts",
         sorted(keys),
         # THIS LIST HAS BEEN THREE LENGTHS IN THREE DAYS, and the
         # reason is always a second ending. `draft` was here until
         # 2026-12-27 - which AoS ending had been started, saved because
         # that finale had a rulebook of its own and refreshPanel reloads
         # the corner on every call. `ending` and `napm` were here for
         # 2026-12-28 alone, when NAP had two endings and a toggle to
         # pick between them. Each game has ONE ending again, so the
         # corner follows STATE.finale and nothing else is needed. What
         # this assertion is really guarding is that every field in the
         # literal defaults to a VALUE and not to nil - a nil default is
         # a key that does not exist, so restoreState's pairs(STATE) loop
         # would never yield it.
         ["backdoors", "chip", "credits", "dial", "difficulty",
          "finale", "game", "pick", "rules", "session", "splices",
          "tier"])

    # A WHOLE GAME, MID-PLAY. Every scalar moved off its default and off
    # every other field's default, so a restore that copied the wrong
    # key could not pass by coincidence.
    w, g = start("Nobulous", 3, Panel())
    g.setupAoS()
    drain(w)
    # `draft` WAS HERE UNTIL 2026-12-27 and earned its place: refreshPanel
    # reloads the corner on every call, so a draft flag that did not survive
    # a reload would have put the shipped AoS book back in front of a player
    # with the attrition cards on the felt. AoS has one book now. `finale`
    # is NOT in this dict for a different reason - setupAoS clears it, and
    # the list above is fields that survive a setup.
    # `ending` AND `napm` WERE HERE FOR 2026-12-28 ALONE, while NAP
    # offered two endings; `ending` survived a setup like `difficulty`
    # and `napm` was cleared by one like `finale`. One NAP ending means
    # neither field exists.
    moved = {"difficulty": "Hard", "tier": 2, "splices": 4, "credits": 9,
             "session": 3, "backdoors": 5, "chip": 7, "dial": 13}
    for k, v in moved.items():
        g.STATE[k] = v
    g.STATE.pick.AoS = 3
    g.STATE.pick.NAP = 2
    saved = g.onSave()
    want("onSave returns a string", isinstance(saved, str), True)

    # THE RELOAD. A second world is a second table: fresh objects, the
    # literal back in place, and nothing carried over but the string.
    w2, g2 = start("Standard", 0, Panel())
    g2.onLoad(saved)
    drain(w2)
    want("a reloaded table prints nothing in red", w2.errors[:2], [])
    # A NEW CODE PATH AT LOAD TIME, and worth its own line. refreshPanel
    # puts the game's own rulebook in the corner `if STATE.game`, so
    # until there was an onSave that call could never happen during
    # onLoad - STATE.game was always nil there. Now it can, and
    # showRules deals the book out of the box if it is not already out.
    want("...and finds every deck a reload now reaches for",
         [m for m in w2.said if "MISSING" in m][:2], [])
    want("a reload keeps the game that was on the table",
         g2.STATE.game, "AoS")
    for k, v in sorted(moved.items()):
        want("a reload keeps STATE.%s" % k, g2.STATE[k], v)
    want("a reload keeps the character picked for each game",
         (g2.STATE.pick.AoS, g2.STATE.pick.NAP, g2.STATE.pick.IMP),
         (3, 2, 1))
    # AND THE CORNER COMES BACK TO THE RIGHT BOOK, which is the whole of
    # why the rulebook field is saved at all: refreshPanel reloads the
    # corner from rulesWanted() on every call, so a reload that lost the
    # game would come back with no book or the wrong one. This asserted
    # "AoS Attrition Rules" while the finale had a book of its own; the
    # path it tests - save, reload into a second table, and find the book
    # out of its box in the corner - is the same one.
    want("...and the corner comes back to the AoS rulebook",
         sorted(o.name for o in w2.table.values()
                if o.name.endswith(" Rules")),
         ["AoS Rules"])
    want("...under a button that says which book it is",
         [b["label"] for o in w2.table.values()
          if o.name == "AoS Rules" for b in o.buttons],
         ["Rules: AoS"])

    # AND THE PANEL IS THE POINT. This is the reported failure, asserted
    # directly: the two controls that act on the cards still in front of
    # the player.
    fin = [b["label"] for b in g2.PANEL.buttons if b["fn"] == "btnFinale"]
    char = [b["fn"] for b in g2.PANEL.buttons if b["fn"] == "btnChar"]
    want("a reloaded AoS table still offers its finale", fin,
         ["Start the Finale"])
    want("...exactly once", len(fin), 1)
    want("...and the character button", char, ["btnChar"])

    # A FINALE ALREADY STARTED STAYS STARTED, which is the other half of
    # STATE.finale: reloading used to hand the player a second press,
    # and a second press deals a second set of Final Exams onto the
    # first.
    w3, g3 = start("Standard", 0, Panel())
    g3.setupNAP()
    drain(w3)
    g3.btnFinale()
    drain(w3)
    after = g3.onSave()
    w4, g4 = start("Standard", 0, Panel())
    g4.onLoad(after)
    drain(w4)
    want("a reload does not hand back a finale already started",
         [b["label"] for b in g4.PANEL.buttons if b["fn"] == "btnFinale"],
         [])

    # NOTHING SAVED, AND NOTHING BUT RUBBISH SAVED. A first load and a
    # save from a build that wrote something else both have to leave the
    # literal standing rather than throw inside onLoad - a script that
    # errors there has no panel at all.
    for bad in (None, "", "not json", "[1,2,3]", '{"game":"AoS"}'):
        w5, g5 = start("Standard", 0, Panel())
        g5.onLoad(bad)
        drain(w5)
        want("onLoad survives %r" % (bad,), w5.errors[:2], [])
        want("...and leaves the literal standing",
             str(g5.STATE.difficulty), "Standard")
    # ...AND THE LAST OF THOSE IS AN OLD SAVE, not rubbish: one key,
    # every other field absent. It must set the key and leave the rest.
    w6, g6 = start("Standard", 0, Panel())
    g6.onLoad('{"game":"AoS"}')
    drain(w6)
    want("an old save sets what it carries", g6.STATE.game, "AoS")
    want("...and leaves what it does not", (str(g6.STATE.difficulty),
                                            int(g6.STATE.tier),
                                            int(g6.STATE.chip)),
         ("Standard", 0, 1))



def exam_pool_assertions():
    """The Final Exam pool, built from the Credits actually earned.

    "For each subject independently, randomly add the following number
    of Final Exam cards from that subject to the pool" - 1 card at 0-1
    Credits in it, 2 at 2-3, 3 at 4+ - then shuffle and draw 3. It was
    the player's job and it is the one piece of NAP that cannot be
    done by eye: the pile counted by subject, four lookups, then a
    draw out of what those four produced.

    THE EASY HALF IS THE SIZE, AND IT IS NOT THE RULE. A pool of the
    right length that took every card out of Anatomy would satisfy any
    check a count can carry, and so would one that never read the
    Credit pile at all. So the pool is grouped BY SUBJECT here and
    each group is checked against what that subject's Credits bought.

    THROUGH THE PILE, NOT THROUGH A STUBBED TALLY. creditTally reads
    nicknames off the Completed Credits space and maps them through
    NAP_CREDIT; handing examDraw a tally directly would pass with
    nothing on the table reaching it, which is most of what there is
    to get wrong.
    """
    w, g = start("Standard", 0, Panel())
    exam = dict((str(s), sorted(int(i) for i in v.values()))
                for s, v in g.NAP_EXAM.items())
    cred = dict((str(s), sorted(int(i) for i in v.values()))
                for s, v in g.NAP_CREDIT.items())
    subject = dict((str(s), str(n)) for s, n in g.NAP_SUBJECT.items())
    one = str(g.CARD_NAME["Final Exams"])
    pz = float(g.ROW_CHAR) - 2 * float(g.NAP_GAP)

    def whose(nick):
        """Which subject a 'Final Exam N' belongs to."""
        n = int(nick.rsplit(" ", 1)[-1])
        return [s for s in sorted(exam) if n in exam[s]][0]

    want("every Final Exam belongs to exactly one subject",
         sorted(n for s in exam for n in exam[s]), list(range(1, 13)))

    # ONE CARD PER SUBJECT, WHATEVER THE TRANSCRIPT SAYS, as of
    # 2026-11-12. It used to read 1 at 0-1 Credits, 2 at 2-3 and 3 at
    # 4+, which put the subjects you had studied into the pool more
    # often than the ones you had not - so the Credit ladder was paying
    # out twice, once in Targets and once in which cards you faced.
    want("the pool puts in 1 card per subject at every Credit count",
         [int(g.examPoolSize(n)) for n in range(0, 8)], [1] * 8)

    # AND THE POOL IT BUILDS, for four transcripts: nothing studied, a
    # subject filled, two filled while one is empty, and one Credit
    # short of a threshold everywhere.
    for label, have in (("an empty transcript", {}),
                        ("Anatomy filled", {"ANA": 4}),
                        ("Anatomy and Procedure filled, Theory empty",
                         {"ANA": 5, "ENG": 2, "PRO": 4}),
                        ("one short of every threshold",
                         {"ANA": 1, "ENG": 3, "PRO": 1, "THE": 3})):
        w, g = start("Standard", 0, Panel())
        put = 0
        for s in sorted(have):
            for i in range(have[s]):
                o = Obj(w, "cr%d" % put, "Task %d" % cred[s][i])
                o.pos = (float(g.PILE_X), 1.0, pz)
                w.table[o.guid] = o
                put += 1
        n, subj = g.creditTally(None)
        want("%s: the Credit pile reads back what was put on it" % label,
             (int(n), dict((str(s), int(c)) for s, c in subj.items())),
             (put, dict((s, c) for s, c in have.items() if c)))
        draw, pool, line = g.examDraw()
        names = [str(v) for v in pool.values()]
        by = {}
        for nm in names:
            by[whose(nm)] = by.get(whose(nm), 0) + 1
        want("%s: every subject puts in exactly one card" % label,
             by, dict((s, 1) for s in sorted(exam)))
        want("%s: and no exam is in the pool twice" % label,
             len(set(names)), len(names))
        drawn = sorted(str(k) for k in draw.keys())
        want("%s: three are drawn out of it" % label,
             len(drawn), int(g.EXAM_DRAW))
        want("%s: ...and every one of them was in the pool" % label,
             [nm for nm in drawn if nm not in names], [])
        # THE LINE THE BRIEFING PRINTS, which is the only way a player
        # at the table can tell what the pool was built from. It still
        # reports the Credits, which now decide Targets rather than
        # which cards come up - so the number is worth printing and is
        # no longer the number that sized the pool.
        want("%s: the briefing reports each subject's Credits" % label,
             sorted(re.findall(r"(\w+) (\d+) Credits, (\d+) card",
                               str(line))),
             sorted((subject[s], str(have.get(s, 0)), "1")
                    for s in sorted(exam)))

    # FILLING A SUBJECT NO LONGER BUYS ITS WHOLE SHELF. 4 Credits in
    # Theory used to put all three Theory exams in the pool; it puts in
    # one, like every other subject, and the pool is 4 cards whatever
    # the transcript looks like. That is the whole of the 2026-11-12
    # change and it is worth stating on the transcript that used to be
    # the exception.
    w, g = start("Standard", 0, Panel())
    for i in range(4):
        o = Obj(w, "th%d" % i, "Task %d" % cred["THE"][i])
        o.pos = (float(g.PILE_X), 1.0, pz)
        w.table[o.guid] = o
    _, pool, _ = g.examDraw()
    _filled = [str(v) for v in pool.values()]
    want("4 Credits in Theory still puts exactly one Theory exam in",
         len([nm for nm in _filled if whose(nm) == "THE"]), 1)
    want("...and the pool is still one card from each of the 4 subjects",
         sorted(whose(nm) for nm in _filled), sorted(exam))

    # AND EVERY ONE OF THE TWELVE CAN COME UP, which is the half of this
    # that a count cannot see. The old pool took the FIRST cards of each
    # subject in table order, so a check on sizes passed while eight of
    # the twelve printed exams were unreachable on an empty transcript -
    # and those eight carry eight of the twelve printed restrictions.
    # Nothing short of drawing repeatedly notices that.
    w, g = start("Standard", 0, Panel())
    _seen = set()
    for _ in range(400):
        _, _pool, _ = g.examDraw()
        _seen.update(int(str(v).rsplit(" ", 1)[-1]) for v in _pool.values())
    want("every one of the 12 Final Exams can reach the pool",
         sorted(_seen), list(range(1, 13)))
    # AND NOTHING FROM A SUBJECT'S OWN CARDS ANYWHERE ELSE. The pool
    # is named by index, so an off-by-one in NAP_EXAM would hand
    # Theory an Engineering exam and every count above would still
    # come out right.
    want("...and the other nine stay out of Theory's share",
         sorted(whose("%s %d" % (one, n)) for n in exam["THE"]),
         ["THE", "THE", "THE"])


def rules_assertions():
    """The book on the rail is the one for the game on the table.

    IT WAS ONE BOOK WHOSE URL THE SCRIPT REWROTE, with setCustomObject
    and reload, which is the documented way and did not work at Jon's
    table: his autosave after a NAP setup still held BAT_Rulebook.pdf
    as the object's own URL. No Lua error anywhere, the right GUID,
    the right URL table - and the harness passed, because the stub
    did what the documentation says and TTS did not.

    SO THIS DOES NOT TEST THE MECHANISM ANY MORE, it tests the result:
    exactly one book is out, it is this game's, and the other three
    are in their boxes. That is a claim a stub cannot flatter, because
    taking an object out of a bag is the one thing this harness has
    always modelled honestly.
    """
    # FOUR BOOKS, FOUR GAMES - though RULES_NICK is still keyed by BOOK and
    # not by game, which is why IMP is here: the Imposter Scenario reads
    # NRJ's supplement and is not a fifth game. There were FIVE for one day,
    # when the attrition finale had a book of its own under the key AoSF;
    # folding it into rules/aos.html retired it.
    nick = {"BAT": "BAT Rules", "NAP": "NAP Rules",
            "AoS": "AoS Rules", "IMP": "NRJ Rules"}
    pdf = {"BAT Rules": "BAT_Rulebook.pdf", "NAP Rules": "NAP_Rulebook.pdf",
           "AoS Rules": "AoS_Rulebook.pdf",
           "NRJ Rules": "NRJ_Campaign_Supplement.pdf"}

    def out(w):
        return [o for o in w.table.values() if o.name in nick.values()]

    w, g = start("Standard", 3, Panel())
    want("a fresh table has BAT's book on the rail",
         sorted(o.name for o in out(w)), ["BAT Rules"])
    for which in ("BAT", "NAP", "AoS", "IMP"):
        w, g = start("Standard", 3, Panel())
        {"BAT": g.setupBAT, "NAP": g.setupNAP,
         "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
        drain(w)
        books = out(w)
        want("setting up %s leaves one book on the rail" % which,
             [o.name for o in books], [nick[which]])
        u = books[0].custom.get("PDFUrl", "")
        want("...and it is that game's rulebook",
             u.rsplit("/", 1)[-1].split("?")[0], pdf[nick[which]])
        # AND IT IS THE BOOK AS IT IS ON DISK RIGHT NOW. Jon re-read a
        # three-revision-old NAP book on 2026-11-11 off a stable URL
        # that TTS had cached weeks earlier. The push was fine, the
        # CDN was serving the current file byte for byte, and nothing
        # in this harness could tell: it checked the NAME, which had
        # not changed and was never going to. This checks the content
        # hash, so a rebuilt book whose URL did not move fails here.
        want("...carrying the content hash of the book on disk",
             u.split("?")[-1],
             "v=" + md5(os.path.join(RULES_DIR, pdf[nick[which]])))
        want("...standing where the rail is",
             (round(books[0].pos[0], 2), round(books[0].pos[2], 2)),
             (round(float(g.RULES_POS[1]), 2),
              round(float(g.RULES_POS[3]), 2)))
        want("...locked, so it cannot be dragged off", books[0].locked, True)
        want("...under a button naming the game",
             [b["label"] for b in books[0].buttons],
             ["Rules: " + ("NRJ" if which == "IMP" else which)])
        want("...and the other three are in their boxes",
             sorted(k.name for b in w.byguid.values() if b.bag
                    for k in b.kids if k.name in nick.values()),
             sorted(v for kk, v in nick.items() if kk != which))
        want("...and nothing printed in red", w.errors[:2], [])
        # PACK UP LEAVES IT THERE. Clearing the table at the end of a
        # game is no reason to take the rules away from someone who
        # may still be reading them.
        g.btnPack()
        drain(w)
        want("...and pack up leaves the book out" % (),
             [o.name for o in out(w)], [nick[which]])


def panel_game_assertions():
    """A game's own options appear when that game is on the table."""
    def labels(p):
        return sorted(b["label"].split("  ")[0] for b in p.buttons)
    w, g = start("Standard", 0, Panel())
    g.refreshPanel()
    want("no game's options are offered before a setup",
         [n for n in labels(g.PANEL) if n == "Apprentice"], [])
    for which, exp in (("NAP", ["Apprentice"]), ("BAT", []),
                       ("AoS", []), ("IMP", [])):
        w, g = start("Standard", 0, Panel())
        {"NAP": g.setupNAP, "BAT": g.setupBAT,
         "AoS": g.setupAoS, "IMP": g.setupImposter}[which]()
        drain(w)
        want("%s offers its own options and no other game's" % which,
             [n for n in labels(g.PANEL) if n == "Apprentice"], exp)
    # ONE CHOOSER PER GAME, and it names the character on the table.
    # Keep 1/2/3 used to stand beside it for AoS and the Imposter
    # scenario: a second way to choose that knew nothing about the
    # first, so the panel went on naming someone who was no longer out.
    # It is gone, and nothing on the mat says "Keep" any more.
    for which, word in (("NAP", "Apprentice"), ("AoS", "Technician"),
                        ("IMP", "Imposter"), ("BAT", None)):
        w, g = start("Standard", 0, Panel())
        {"NAP": g.setupNAP, "BAT": g.setupBAT, "AoS": g.setupAoS,
         "IMP": g.setupImposter}[which]()
        drain(w)
        shown = [b["label"] for b in g.PANEL.buttons
                 if b["fn"] == "btnChar"]
        want("%s offers one character button" % which, len(shown),
             1 if word else 0)
        if word:
            want("...naming the character that is on the table",
                 shown[0], "%s  %s" % (word, g.charOf(which).name))
        want("%s offers no Keep row" % which,
             [b["label"] for b in g.PANEL.buttons
              if b["label"] == "Keep" or (len(b["label"]) == 1
                                          and b["label"] in "12345")], [])

    # Pack up puts the panel back to having none.
    g.setupNAP()
    drain(w)
    g.btnPack()
    drain(w)
    want("packing up takes the game's options away",
         [n for n in labels(g.PANEL) if n == "Apprentice"], [])


def choice_assertions():
    """The character dial on the panel, for each game that has one.

    CHECKED THROUGH WHAT LANDS ON THE TABLE, not through STATE. The
    panel can hold any number it likes; what matters is that the card
    out is the one the button names, on the side it names.

    All three decks are two-sided, so the button walks characters and
    not cards: three cards are six Apprentices and five are ten
    Imposters, and half of each walk is a flip rather than a swap.
    """
    faceup = facedown = None
    for which, deck, cards in (("NAP", "Apprentices", 3),
                               ("AoS", "Technicians", 3),
                               ("IMP", "Imposters (A / B)", 5)):
        w, g = start("Standard", 0, Panel())
        {"NAP": g.setupNAP, "AoS": g.setupAoS,
         "IMP": g.setupImposter}[which]()
        drain(w)
        faceup = tuple(float(v) for v in g.FACEUP.values())
        facedown = tuple(float(v) for v in g.FACEDOWN.values())
        want("a card's two sides are two different rotations",
             faceup != facedown, True)
        table = g.CHAR_LIST[which]
        n = len(list(table.values()))
        want("%s offers two characters per card" % which, n, cards * 2)
        one = str(g.CARD_NAME[deck]) if g.CARD_NAME[deck] else deck
        seen = []
        for _ in range(n + 1):
            a = g.charOf(which)
            out_now = [o for o in w.table.values()
                       if of_family(o.name, one)]
            seen.append((str(a.name), int(a.card), bool(a.back),
                         [o.name for o in out_now],
                         [o.rot for o in out_now]))
            g.btnChar()
            drain(w)
        want("%s has exactly one character on the table" % which,
             sorted(set(len(e[3]) for e in seen)), [1])
        want("%s deals the card the button names" % which,
             [e[3][0] for e in seen],
             ["%s %d" % (one, e[1]) for e in seen])
        want("...%s turns it to the side the button names" % which,
             [e[4][0] == (facedown if e[2] else faceup) for e in seen],
             [True] * len(seen))
        want("...%s reaches every character and comes back round" % which,
             [e[0] for e in seen[:n]] + [seen[n][0] == seen[0][0]],
             [str(table[i + 1].name) for i in range(n)] + [True])
        # NOTHING IS LOST ON THE WAY ROUND. Choosing again has to put
        # the card that is out back into a stack before it can take
        # another one, and findDeck cannot see a loose card in a bag:
        # a deckOut here would have dealt a short stack the second time.
        box = {"NAP": "NAP", "AoS": "AoS", "IMP": "NRJ"}[which]
        want("%s keeps all its cards through a full cycle" % which,
             out(w, deck) + inbag(w, box, one, deck), cards)
        want("...and strands none of them loose in the bag",
             stranded(w, box, one), 0)

    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    # THE CLOCK IS NAILED DOWN.
    # THE FIRST OF THEM IS THE DECK OBJECT, still carrying the deck's
    # name after collapsing to one card - which is why this counts
    # three rather than naming them.
    slots = [o for o in w.table.values() if o.name.startswith("Time Slot")]
    want("the three Time Slots are locked",
         (len(slots), sorted(set(o.locked for o in slots))), (3, [True]))
    # THE CLOCK, THE MAT AND THE TWO PLATES, and nothing else. All
    # four are furniture rather than cards: a locked card is a card
    # the player cannot pick up.
    want("...and nothing else NAP deals is",
         [o.name for o in w.table.values()
          if o.locked and not o.name.endswith(" Rules")
          and not o.name.startswith(
              ("Time Slot", "NAP Table", "Credit Record",
               "Banked Opportunities"))],
         [])

def stranded(w, game, card):
    """Single cards of a family sitting in a bag beside their own deck."""
    n = 0
    for o in w.byguid.values():
        if o.bag and o.name.startswith(game):
            n += len([k for k in o.kids
                      if k.name.startswith(card + " ") and not k.kids])
    return n


def of_family(name, one):
    """A card of `one` is `one` and a number - never a longer name.

    "Imposter 3" is one of the Imposters and "Imposter Task 3" is not,
    and a startswith test cannot tell them apart. It counted the four
    Imposter Tasks as Imposters and reported nine cards in a deck of
    five.
    """
    return bool(re.match(r"^%s( \d+)?$" % re.escape(one), name))


def inbag(w, game, prefix, deck=None):
    """Cards of a family in a game's bag, loose or in their own deck."""
    n = 0
    # BAGS ARE NOT ON THE TABLE. w.table is what is out; the four boxes
    # live in byguid, which is why this read zero and said the cards
    # had been lost.
    for o in w.byguid.values():
        if o.bag and o.name.startswith(game):
            for k in o.kids:
                if of_family(k.name, prefix) or k.name == (deck or prefix):
                    n += len(k.kids) if k.kids else 1
    return n


def counter_assertions():
    """The plates above the piles count the piles.

    COUNTED, NOT PRESSED. The panel's old Credit row counted button
    presses and sat at the far end of the table from the pile it
    described; these read the cards. Credits come from Credit Tasks
    (rules/nap.html) and the six Tasks that carry no subject earn
    nothing, so a counter that just counted cards on the pile would
    read six too high at worst - which is what this checks.
    """
    w, g = start("Standard", 3, Panel())
    g.setupNAP()
    drain(w)
    by = dict((o.name, o) for o in w.table.values())
    want("the NAP setup deals both counters",
         sorted(n for n in by if n in ("Credit Record",
                                       "Banked Opportunities")),
         ["Banked Opportunities", "Credit Record"])
    # AND DEALS THEM SO THEY CAN BE READ. A 3DText is authored lying
    # flat - rotX 90 - and locked; deckOut turns what it takes out
    # FACEDOWN like a deck, which stood both plates on edge pointing
    # away from the table. Jon moved a Credit onto the pile and saw
    # neither a count nor hover text, because there was nothing on the
    # table to see: the counter had been counting into an invisible
    # object through every build.
    flat = tuple(float(v) for v in g.TEXT_ROT.values())
    want("...lying flat, the way a 3DText is readable",
         [by[n].rot for n in ("Credit Record", "Banked Opportunities")],
         [flat, flat])
    want("...and locked, so a dropped card cannot shove them",
         [by[n].locked for n in ("Credit Record", "Banked Opportunities")],
         [True, True])
    want("...above the pile and clear of the felt",
         [round(by[n].pos[1], 2) for n in ("Credit Record",
                                           "Banked Opportunities")],
         [round(float(g.TEXT_Y), 2)] * 2)
    goal = int(g.NAP_DIFF[g.STATE.difficulty][1])
    want("an empty pile reads zero",
         by["Credit Record"].text, "CREDITS  0 / %d" % goal)
    subs = sorted(str(v) for v in g.NAP_SUBJECT.values())
    want("the hover text names all four subjects in full",
         [s for s in subs if s in by["Credit Record"].desc], subs)

    # The pile, as cards: two Anatomy Credit Tasks, one Theory, and one
    # of the six Tasks that carry no subject and earn nothing.
    cred = dict((str(k), [int(i) for i in v.values()])
                for k, v in g.NAP_CREDIT.items())
    ana = cred[[k for k, v in g.NAP_SUBJECT.items()
                if str(v) == "Anatomy"][0]]
    the = cred[[k for k, v in g.NAP_SUBJECT.items()
                if str(v) == "Theory"][0]]
    earns = set(i for v in cred.values() for i in v)
    blank = [i for i in range(1, 27) if i not in earns]
    want("six Tasks earn no Credit at all", len(blank), 6)
    pz = float(g.ROW_CHAR) - 2 * float(g.NAP_GAP)
    for i, n in enumerate([ana[0], ana[1], the[0], blank[0]]):
        o = Obj(w, "pile%d" % i, "Task %d" % n)
        o.pos = (float(g.PILE_X), 1.0, pz)
        w.table[o.guid] = o
    bz = float(g.ROW_CHAR) - 3 * float(g.NAP_GAP)
    o = Obj(w, "bank1", "Devious Opportunity 3")
    o.pos = (float(g.PILE_X), 1.0, bz)
    w.table[o.guid] = o
    # THROUGH THE DROP, not through the call. Everything above puts
    # cards on the pile and asks the script to count them; what a
    # player does is let go of a card, and nothing here had ever been
    # through onObjectDrop - whose arguments are (player colour,
    # object) in that order, so a script that read them the other way
    # round would count nothing and say nothing about it.
    dropped = Obj(w, "dropped", "Task %d" % ana[0])
    dropped.pos = (float(g.PILE_X), 1.0, pz)
    w.table[dropped.guid] = dropped
    g.onObjectDrop("White", dropped)
    drain(w)
    want("letting go of a Credit over the pile counts it",
         by["Credit Record"].text, "CREDITS  4 / %d" % goal)
    w.table.pop(dropped.guid)
    # A DIE PARKED ON THE PILE MUST NOT KILL THE COUNT. cardsAt
    # looks inside whatever it finds near the pile, and
    # getObjects() throws on anything that is not a container -
    # one die resting there took the counter out entirely.
    die = Obj(w, "stray-die", "Yellow")
    die.pos = (float(g.PILE_X), 1.0, pz)
    w.table[die.guid] = die
    g.refreshCounts()
    drain(w)
    want("a die resting on the pile does not stop the count",
         by["Credit Record"].text, "CREDITS  3 / %d" % goal)
    want("...and does not print a red line either",
         w.errors[:2], [])
    w.table.pop(die.guid)
    g.refreshCounts()
    drain(w)
    want("four cards on the pile, three of them Credits",
         by["Credit Record"].text, "CREDITS  3 / %d" % goal)
    want("...and the counter is what the panel used to hold",
         int(g.STATE.credits), 3)
    want("the breakdown is by subject",
         ("Anatomy  2" in by["Credit Record"].desc,
          "Theory  1" in by["Credit Record"].desc),
         (True, True))
    want("the bank counts and names what is in it",
         (by["Banked Opportunities"].text,
          "Devious Opportunity 3" in by["Banked Opportunities"].desc),
         ("BANKED  1", True))
    # A card on the OTHER pile is not a Credit.
    o = Obj(w, "stray", "Task %d" % ana[2])
    o.pos = (float(g.PILE_X), 1.0, bz)
    w.table[o.guid] = o
    g.refreshCounts()
    drain(w)
    want("a Task on the bank pile is not counted as a Credit",
         by["Credit Record"].text, "CREDITS  3 / %d" % goal)

    # THE MAT COVERS THE FELT, which is the whole point of it: the
    # printed boxes and the cards are both placed in table units, and
    # they can only agree if the picture is stretched over exactly the
    # rectangle it was drawn for. Measured against FELT rather than
    # against two numbers typed in here, because FELT is what the
    # template is drawn to as well.
    felt = g.FELT
    mat = [round(float(v), 2) for v in list(g.matSize())[1:]]
    want("the mat covers the felt exactly",
         mat, [round(float(felt.x1) - float(felt.x0), 2),
               round(float(felt.z1) - float(felt.z0), 2),
               round((float(felt.z1) + float(felt.z0)) / 2.0, 2)])
    before = [round(float(v), 2) for v in list(g.matSize())[1:3]]
    g.matWider()
    g.matDeeper()
    want("the Mat buttons move it half a unit at a time",
         [round(float(v), 2) for v in list(g.matSize())[1:3]],
         [round(before[0] + 0.5, 2), round(before[1] + 0.5, 2)])


def dial_assertions():
    """The trim control must agree with the save, and with itself.

    chipFaces() is a SECOND COPY of the arithmetic in build_mod.py. A
    second copy that has drifted turns the Chip to angles the save's own
    rotation values disagree with, and the symptom - a dial that reads
    one colour when you type and another when a setup places it - looks
    like anything but a copied formula.
    """
    w, g = start("Standard", 0, Panel())
    cols = [str(c) for c in g.ATTENTION.values()]
    gen = dict((c, int(g.CHIP_FACE[c])) for c in cols)
    g.chipFaces()
    want("the trim arithmetic reproduces the generated angles",
         dict((c, int(g.CHIP_FACE[c])) for c in cols), gen)

    # Pressing + three times is nine degrees clockwise, on the readout
    # and on every one of the five colours.
    w, g = start("Standard", 0, Panel())
    before = int(g.CHIP_TRIM)
    for _ in range(3):
        g.trimPlus()
    want("three presses of + move the readout nine degrees",
         int(g.CHIP_TRIM), before + 9)
    want("three presses of + turn every colour nine degrees",
         sorted((c, (int(g.CHIP_FACE[c]) - gen[c]) % 360) for c in cols),
         sorted((c, 9) for c in cols))
    g.trimMinus()
    want("- undoes a third of that", int(g.CHIP_TRIM), before + 6)

    # And it turns the Chip that is on the table, to the colour of the
    # number last typed over it - not always to the first one.
    w, g = start("Standard", 0, Panel())
    g.setupNAP()
    drain(w)
    chip = [o for o in w.markers.values() if o.name == "Chip"][0]
    g.onObjectNumberTyped(chip, "White", 3)
    want("typing 3 turns the Chip to the third colour",
         int(chip.rot[1]), int(g.CHIP_FACE[cols[2]]))
    g.trimPlus()
    want("the trim control re-turns the Chip to the colour you are"
         " judging", int(chip.rot[1]), int(g.CHIP_FACE[cols[2]]))
    want("...and that is not where it started",
         int(chip.rot[1]) != int(gen[cols[2]]), True)


def char_bag_assertions():
    """Cycling characters with the BAG refusing puts, which lost half.

    Jon, 2026-11-12: "when cycling heroes, sometime the card stays on
    the table. Other times it goes back to the bag." It did, and
    putHome was the one doing it - it always scheduled a look six
    frames after posting a card, and re-posted whatever was out under
    that GUID. showChar files the character that is out and then deals
    from the same stack, so a refused put left a chain alive across the
    deal and the chain filed the card the player had just asked for.

    SOMETIMES, because six characters live on three cards: every other
    press is a flip of the card already out, and only those presses
    re-deal the GUID a chain is holding. NAP and AoS lost 3 of 8
    presses here, the finale 5 of 12.

    WHY NEITHER OF THE TWO BLOCKS ABOVE SAW IT. choice_assertions
    walks this same cycle and does assert one character card is out
    after every press - with no refusal modelled at all, so no chain
    ever outlives anything. gather_assertions walks it with every
    container put refused, and counts the character cards wherever
    they are, on the table OR in the bag, because with the deck
    unbuildable that is the only honest count. A card filed instead of
    dealt passes both.

    SO THIS ONE ASKS WHERE THE CARD IS, at the position CHAR_HOME
    gives for that game, and it asks it after every single press
    rather than at the end of the walk.
    """
    for which, deck_name in (("NAP", "Apprentices"),
                             ("AoS", "Technicians"),
                             ("IMP", "Imposters (A / B)")):
        for lossy in (3, 2):
            w, g = start("Standard", 0, Panel())
            {"NAP": g.setupNAP, "AoS": g.setupAoS,
             "IMP": g.setupImposter}[which]()
            drain(w)
            one = str(g.CARD_NAME[deck_name]) if g.CARD_NAME[deck_name] \
                else deck_name
            n = len(list(g.CHAR_LIST[which].values()))
            hx, hz = [float(v) for v in g.CHAR_HOME[which].values()]
            w.lossy = lossy
            at_home, named, dealt = [], [], []
            for _ in range(n + 2):
                g.btnChar()
                drain(w)
                # The button names the character it has just dealt, so
                # the card that should be out is read off the script's
                # own table rather than written down here.
                a = g.charOf(which)
                want_card = "%s %d" % (one, int(a.card))
                home = [o.name for o in w.table.values()
                        if of_family(o.name, one)
                        and abs(o.pos[0] - hx) < 1.0
                        and abs(o.pos[2] - hz) < 1.0]
                at_home.append(len(home))
                named.append(home == [want_card])
                dealt.append(want_card)
            w.lossy = 0
            drain(w)
            tag = "%s, bag dropping 1 put in %d" % (which, lossy)
            want("%s: a character is on the table after every press"
                 % tag, sorted(set(at_home)), [1])
            want("...and %s it is the one the button names" % tag,
                 sorted(set(named)), [True])
            # AND THE WALK STILL GOES ROUND. A fix that stopped filing
            # anything would pass both of the above and leave the cycle
            # stuck on one card.
            want("...and %s the walk still reaches every character"
                 % tag, len(set(dealt)), n // 2)
            # AND NOTHING IS LOST OR DUPLICATED. The cards are counted
            # wherever they are: the deck is whole in the bag by now,
            # bar the one on the table.
            box = {"NAP": "NAP", "AoS": "AoS", "IMP": "NRJ"}[which]
            want("...and %s still has every character card" % tag,
                 out(w, deck_name) + inbag(w, box, one, deck_name),
                 {"NAP": 3, "AoS": 3, "IMP": 5}[which])


def carry_assertions():
    """The carry-forward bag is furniture, not a box.

    Jon asked for a yellow bag to keep the cards he is carrying into
    the next game of the campaign (2026-11-12). Where it sits and what
    colour it is are checked in generator/check_app_sync.py, which
    reads the save; what matters HERE is the two behaviours:

      PACK UP MUST NOT TOUCH IT. packable() answers with the box an
      object belongs in, and this bag belongs in none - so Pack up
      neither stows it nor lists it among the things left on the table.
      A bag that got itself reported every single time would train the
      player to ignore that message, which is the one message Pack up
      has.

      AND settle() MUST. The mat and the four boxes are unlocked on
      load and dropped onto the rail to find their resting height; a
      bag left out of that list hangs above it. This is the one line of
      the script that is allowed to know the bag's GUID.
    """
    w, g = start("Standard", 0, Panel())
    carry = [o for o in w.byguid.values()
             if (o.name or "").startswith("CARRY")]
    want("the carry-forward bag is in the world", len(carry), 1)
    if not carry:
        return
    bag = carry[0]
    want("...and Pack up has no home for it", g.packable(bag), None)
    want("...and it holds nothing to start with", len(bag.kids), 0)
    # SETTLE TOUCHES IT. Unlocked by hand first, because the save ships
    # it locked: settle unlocks every object in its list and locks them
    # again two seconds later, so a bag it skipped stays unlocked.
    bag.locked = False
    g.settle()
    drain(w)
    want("...and settle() drops it onto the rail with the others",
         bag.locked, True)
    # AND IT IS NOT ONE OF BOX. deckOut, putHome and packUp all work
    # through that table, so this is the line that keeps the carried
    # cards carried.
    want("...and it is not one of the four boxes",
         bag.guid in [str(v) for v in g.BOX.values()], False)
    # AND IT SURVIVES A SETUP WITH CARDS IN IT, which is not the same
    # claim as any of the three above - and is the one that was false.
    #
    # packable() answers boxFor(), and boxFor does not ask BOX. It asks
    # what is INSIDE the object, and homeBox(firstCard(bag)) is the NRJ
    # box for a bag holding a Research Note. So unmix() called every
    # carried card a stray and took all but the last one out onto the
    # felt, where the pack-up passes filed them into the game boxes -
    # and packable() handed Pack up the NRJ box for the CARRY BAG
    # ITSELF.
    #
    # EVERY CHECK OF THIS PASSED, the three above included, because
    # every one of them asked of an EMPTY bag: firstCard is nil then,
    # so there was nothing to look up and no home to find. Empty is the
    # one state this bag is never in when any of it matters.
    w, g = start("Standard", 0, Panel())
    bag = carry_stock(w, {"Research Note": 2, "Backdoor Routine": 1})
    want("...and Pack up has no home for it with cards IN it",
         g.packable(bag), None)
    before = sorted(c.name for c in bag.kids)
    g.packUp(False)
    drain(w)
    want("...and a Pack up leaves what is in it alone",
         sorted(c.name for c in bag.kids), before)
    want("...and does not report it as something left on the table",
         [m for m in w.said if "CARRY" in m], [])


def carry_bag(w):
    """The carry-forward bag. It is furniture, so it is not on w.table."""
    for o in w.byguid.values():
        if (o.name or "").startswith("CARRY"):
            return o
    return None


def carry_stock(w, cards):
    """Carry cards forward: {card name: how many}, into the carry bag.

    OUT OF THE DECK THEY SHIP IN, never spawned. A card the save does
    not have is a card no census can balance, and balancing the census
    over every family is most of what pool_assertions asserts.
    """
    bag = carry_bag(w)
    for one, n in sorted(cards.items()):
        moved = 0
        for box in w.byguid.values():
            if not box.bag or box is bag:
                continue
            for d in list(box.kids):
                for c in list(d.kids):
                    if moved < n and of_family(c.name, one):
                        d.kids.remove(c)
                        bag.kids.append(c)
                        moved += 1
        if moved != n:
            raise RuntimeError("only %d of %d %s to carry" % (moved, n, one))
    return bag


def pool_assertions():
    """What the Imposter setup retains, and where it reads it from.

    Jon, 2026-11-13: "fix the imposter scenario so it checks for cards
    in the yellow bag during setup. Otherwise, select the correct
    number of cards from each missing deck."

    A Tier III card you CLAIMED is retained and reduces an Exhibit's
    Target by 2; one you never claimed is a candidate and answers
    nothing. Nothing printed on a card says which it is, so the carry
    bag says it - and a family the bag has nothing of is dealt its cap
    at random, which is the rulebook's standalone mode. Before this the
    setup dealt all three decks out of the NRJ box and never looked in
    the bag at all: a carried card stayed in the bag and its deck came
    to the table two cards short with nothing saying so.

    BY NAME, NOT BY COUNT, and that is the point of this block. Three
    Opportunities dealt at random are three Opportunities, so every
    count here passes on the old behaviour for the full-campaign case.
    What cannot pass is "the retained cards are the ones that were in
    the bag".

    AND THE TABLE CHANGED UNDER IT ON 2026-11-13, when Jon asked for
    the candidates to be mixed into one draw deck with a discard space
    beside it. The retained cards moved up to ROW_SIDE - the row the
    geometry comment has always called the Research Pool's - and the
    three face-up stacks sorted by family became one face-down deck
    named Candidates in the back right corner. So "the rest are
    candidates" is now a claim about what is inside a deck, and there
    is a new one worth more than any of them: that the deck holds
    EVERY card that is not retained, 18 less however many that is.
    """
    cases = (("nothing carried", {}),
             ("two Notes carried", {"Research Note": 2}),
             ("a full campaign", {"Research Note": 2,
                                  "Devious Opportunity": 3,
                                  "Backdoor Routine": 2}),
             ("one Note, two Routines, no Opportunity",
              {"Research Note": 1, "Backdoor Routine": 2}),
             ("a whole deck in the bag", {"Research Note": 6}),
             # THE CASE JON CARRIED, and the one every other case
             # here misses: an UNEVEN campaign, under the cap in two
             # families and not symmetric about them. A row centred
             # on the count lands on its own printed boxes at 2/3/2
             # and at 1/3/1, which is every case this block had, and
             # between them at 1/2/1.
             ("an uneven campaign", {"Research Note": 1,
                                     "Devious Opportunity": 2,
                                     "Backdoor Routine": 1}),
             ("over the cap", {"Devious Opportunity": 5}))
    for tag, cards in cases:
        w, g = start("Standard", 3, Panel())
        bag = carry_stock(w, cards)
        was = {}
        for c in bag.kids:
            was.setdefault(c.name.rsplit(" ", 1)[0], []).append(c.name)
        g.setupImposter()
        drain(w)
        side = float(g.ROW_SIDE)
        pop = census(w)
        deck = [o for o in w.table.values() if o.name == "Candidates"]
        inside = {}
        for o in deck:
            for c in o.kids:
                inside.setdefault(c.name.rsplit(" ", 1)[0], []).append(c.name)
        for p in g.IMP_POOL.values():
            lab, cap, laid = str(p[1]), int(p[2]), int(p[4])
            one = str(g.CARD_NAME[lab]) if g.CARD_NAME[lab] else lab
            mine = sorted(was.get(one, []))
            ret = sorted(o.name for o in w.table.values()
                         if of_family(o.name, one)
                         and abs(o.pos[2] - side) < 0.1)
            cand = len(inside.get(one, []))
            left = sum(1 for c in bag.kids if of_family(c.name, one))
            if mine:
                # THE CARDS THEMSELVES. This is the assertion the old
                # setup fails and no count does.
                want("%s: %s retained are the ones out of the bag"
                     % (tag, lab), ret, mine)
            else:
                want("%s: %s is dealt its cap of %d at random"
                     % (tag, lab, cap), len(ret), cap)
            want("...and %s the rest of %s are candidates" % (tag, lab),
                 cand, laid - len(ret))
            want("...and %s no %s is left in the carry bag" % (tag, lab),
                 left, 0)
            # AND NOT ONE OF THEM IS STILL LOOSE ON THE TABLE. The
            # family deck is scaffolding now - dealt to a staging pad,
            # cut, and merged into the Candidate deck - so a card of
            # this family is either retained on ROW_SIDE or inside that
            # deck, and a deck of the family's own name standing
            # anywhere is the merge having quietly not happened.
            want("...and %s no %s deck is left on the table" % (tag, lab),
                 [o.name for o in w.table.values() if o.name == lab], [])
            # AND ALL SIX EXIST, ONCE EACH, wherever they are. A setup
            # that dealt the deck AND emptied the bag would put eight
            # Research Notes on the table and pass every count above.
            want("...and %s every one of the %d %s exists exactly once"
                 % (tag, laid, lab),
                 sorted((i, pop.get("%s %d" % (one, i), 0))
                        for i in range(1, laid + 1)
                        if pop.get("%s %d" % (one, i), 0) != 1), [])
        # AND THE ROW IS ON THE TABLE. Over the cap the row is longer
        # than the slots, and poolSlots squeezes the pitch rather than
        # dealing cards over the edge of the felt.
        edge = float(g.FELT.x1) - 1.0
        want("%s: the retained row stays on the felt" % tag,
             sorted(round(o.pos[0], 2) for o in w.table.values()
                    if abs(o.pos[2] - side) < 0.1
                    and abs(o.pos[0]) > edge), [])
        # THE CANDIDATE STACKS HOLD EVERYTHING THAT IS NOT RETAINED.
        #
        # THIS IS THE ASSERTION THE WHOLE CHANGE RESTS ON. The three
        # per-family counts above would all pass on three separate
        # stacks; what they cannot tell you is that the 18 cards split
        # in exactly two places - the retained row and the corner -
        # with none anywhere else and none counted twice.
        held = sum(len(o.kids) or 1 for o in deck)
        stand = sum(1 for o in w.table.values()
                    for p in g.IMP_POOL.values()
                    if of_family(o.name, str(g.CARD_NAME[str(p[1])])
                                 or str(p[1]))
                    and abs(o.pos[2] - side) < 0.1)
        want("%s: the Candidate stacks hold the 18 less the retained" % tag,
             held + stand, 18)
        # AND NOTHING WAS MERGED INTO, OR OUT OF, A FALLING DECK.
        #
        # THIS BLOCK IS WHERE THE CHECK HAS TO LIVE, not with the
        # layout assertions: those set up with an EMPTY bag, and the
        # standalone deal cuts its retained cards out of every family,
        # which calls snapFirst, which sets each deck down at y 1.6
        # four frames later. A campaign deal has no cut to make - the
        # retained cards come straight out of the bag - so the
        # families were still twelve units up and dropping when the
        # merge reached for them. That is the difference between the
        # table Jon set up standalone and the one he set up out of the
        # bag, and no assertion anywhere could see it.
        want("%s: nothing was merged into or out of a falling deck" % tag,
             w.midair[:3], [])
        # AND EVERY RETAINED CARD IS IN A BOX THE FELT PRINTS.
        #
        # make_template.py paints the row from poolSlots() with no
        # argument, which is the caps' row and the only row it can
        # paint. poolSlots used to take the count the bag happened to
        # hold and centre a row of that many, so the cards landed on
        # their own boxes only when the count was symmetric about the
        # caps - 2/3/2 and 1/3/1 both are, and they were the only
        # shapes this block tested. Jon carried 1/2/1.
        printed = set()
        for g_i in g.poolSlots().values():
            for v in g_i.values():
                printed.add(round(float(v), 2))
        stray = sorted(round(o.pos[0], 2) for o in w.table.values()
                       if abs(o.pos[2] - side) < 0.1
                       and round(o.pos[0], 2) not in printed)
        # UNLESS THE BAG IS OVER A CAP, which has more cards than the
        # felt has boxes: those fan past the last one on purpose.
        over = any(len(was.get(str(g.CARD_NAME[str(p[1])]) or str(p[1]), []))
                   > int(p[2]) for p in g.IMP_POOL.values())
        if not over:
            want("%s: every retained card is in a box the felt prints"
                 % tag, stray, [])
        # AND EACH STACK IS ONE CARD SHAPE, IN THE PLACE FOR THAT SHAPE.
        #
        # THE BUG IN JON'S SCREENSHOT, 2026-11-13, and no count above
        # can see it: a Deck in TTS carries ONE card size, taken from
        # the sheet its cards were cut from, and the three families
        # are not cut the same - a Devious Opportunity is 1050x750 and
        # a Research Note 750x1050. Merged into one deck the stack
        # keeps one aspect and paints the other family's back into it,
        # stretched, hanging out of the box it was dealt to. Eighteen
        # cards, all present, all in the right pile, and the pile
        # unusable. So the split is by SHAPE and this says so.
        shape = {}
        for p in g.IMP_POOL.values():
            one = str(g.CARD_NAME[str(p[1])]) or str(p[1])
            shape[one] = bool(p[3])
        # THE PLACE FOR A SHAPE IS A PLACE AND A ROTATION, and the
        # rotation is "not turned" for both. A landscape card is flush
        # on ROW_CHAR; a portrait one is dropped to share the same
        # back edge, which only fits past the end of ROW_MAIN. Turning
        # either of them is what Jon saw the build before this one.
        place = {False: (round(float(g.IMP_CAND_X), 2),
                         round(float(g.IMP_CORNER_Z), 2)),
                 True: (round(float(g.IMP_CANDW_X), 2),
                        round(float(g.ROW_CHAR), 2))}
        wrong = []
        for o in deck:
            kinds = set()
            for c in o.kids:
                for one, land in shape.items():
                    if of_family(c.name, one):
                        kinds.add(land)
            if len(kinds) != 1:
                wrong.append((o.name, "mixes shapes", sorted(kinds)))
                continue
            got = (round(o.pos[0], 2), round(o.pos[2], 2),
                   round((o.rot or (0, 0, 0))[1]) % 180,
                   round((o.rot or (0, 0, 0))[2]) % 360)
            x, z = place[kinds.pop()]
            exp = (x, z, 0, 180)
            if got != exp:
                wrong.append((o.name, got, exp))
        want("%s: each Candidate stack is one card shape, face down and "
             "square in the place for that shape" % tag, wrong, [])
        if deck:
            # AND SHUFFLED UNDER ITS OWN NAME, which is the shuffle
            # that matters: the families are shuffled on the way out
            # of the box, and a stack built by laying two shuffled
            # decks end to end is not a shuffled stack.
            want("...and %s they were shuffled as stacks" % tag,
                 "Candidates" in w.shuffled or held <= 1, True)

    # THE SLOTS ARE FIXED AT THE CAPS, and this is why that matters:
    # make_template.py paints the felt from the footprints this setup
    # leaves, so a row centred on however many you happened to carry
    # would land in its own printed boxes in the seven-card case and in
    # no other. A full campaign and a standalone deal fill the same
    # seven places.
    rows = []
    for cards in ({"Research Note": 2, "Devious Opportunity": 3,
                   "Backdoor Routine": 2}, {}):
        w, g = start("Standard", 3, Panel())
        carry_stock(w, cards)
        g.setupImposter()
        drain(w)
        rows.append(sorted(round(o.pos[0], 2) for o in w.table.values()
                           if abs(o.pos[2] - float(g.ROW_SIDE)) < 0.1))
    want("a full campaign fills the same slots a standalone deal does",
         rows[0], rows[1])
    want("...and there are as many of them as the caps allow",
         len(rows[0]), sum(int(p[2]) for p in g.IMP_POOL.values()))

    # AND THE SETUP TAKES ONLY THE RESEARCH POOL OUT OF THE BAG.
    # Whatever else you keep in there is none of its business.
    w, g = start("Standard", 3, Panel())
    bag = carry_stock(w, {"Experimental Protocol": 1, "Research Note": 2})
    g.setupImposter()
    drain(w)
    want("the Imposter setup takes only the Research Pool out of the bag",
         sorted(c.name for c in bag.kids), ["Experimental Protocol 1"])


def wakeup_gather_assertions():
    """What the Wake-Up shuffles back into the Tyrant's deck, and what it
    must leave where it lies.

    rules/bat.html, under Wake-Up, in this order: "If another Splice was
    revealed this turn, add it to the set of Retained Splices. Combine
    any remaining cards in the Carcass deck with the Retained Splices.
    Shuffle them to form a face-down deck of Tyrant Splices."

    THREE PLACES, AND ONLY TWO OF THEM MOVE. The deck and the retained
    pile were gathered from the start; the REVEAL SPACE was not swept
    until 2026-12-08, so a Splice showing at the instant the Wake-Up
    turned stayed on the felt for the whole battle and the Tyrant
    fought a deck one card short. Nothing here ran the gather before
    then - the BAT space check asserts only that the piles are DRAWN,
    "because Wake-Up gathers them by place", which is a claim about
    the felt and not about the sweep.

    AND THE DESTROYED PILE MUST NOT JOIN THEM. batSpliceTrashX is
    "what left the game this way" (2026-11-30). The rule combines the
    Carcass deck and the Retained Splices and says nothing about a
    Splice an attack destroyed, so "every Splice that was not grafted"
    is the wrong generalisation - it hands the Tyrant back the cards
    the Rats paid to destroy. That is the assertion most likely to be
    broken by someone widening the sweep, which is why it is here.
    """
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    wz = float(g.batRowZ(int(g.BAT_DECK_ROW)))
    tz = float(g.batRowZ(int(g.BAT_TRASH_ROW)))
    deck_x = float(g.batTyrantDeckX())

    def loose(gid, x, z):
        o = Obj(w, gid, "Splice 9")
        o.pos = (x, 1.0, z)
        w.table[gid] = o
        return o

    shown = loose("shown", float(g.batTyrantShowX()), wz)
    kept = loose("kept", deck_x, tz)
    gone = loose("gone", float(g.batSpliceTrashX()), tz)
    g.shuffleSplices()
    drain(w)

    def at(o):
        return (round(o.pos[0], 2), round(o.pos[2], 2))

    onto = (round(deck_x, 2), round(wz, 2))
    want("the Splice the carcass was showing is shuffled back in",
         at(shown), onto)
    want("...and so is a retained Splice", at(kept), onto)
    want("...and a DESTROYED Splice is left where it died",
         at(gone), (round(float(g.batSpliceTrashX()), 2), round(tz, 2)))


def battle_rats_assertions():
    """The Rats leave the table and the Systems pair takes the first slot.

    THE BATTLE SAID BOTH AND DID NEITHER. "THE LAB RATS LEAVE THE
    TABLE: the Prototyrant fights alone, there is no active Rat, the
    Recovery die is not used, and Rat abilities are silent" has been in
    the battle message since the hero shipped on 2026-12-03, and the
    four cards sat on ROW_CHAR through the whole fight. The Systems
    pair was in the bag and nothing dealt it, so the card the battle is
    played off was nowhere on the table - "nothing shows up", at Jon's
    table, 2026-12-08.

    THIS IS THE FIRST TEST TO PRESS THE BUTTON. Every other BAT
    assertion stops at the setup, which is why a printed promise could
    go five days without an implementation and no assertion moved.

    THE DICE ARE NOT CHECKED HERE and must not be swept with the cards:
    "Combine all dice from the four Rats, available and exhausted
    alike" is the next step of the battle, so the cards go and the dice
    stay. battle_dice_assertions owns that.
    """
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    rats = [o for o in w.table.values()
            if str(o.name).startswith("Lab Rat")]
    want("the setup puts four Rat cards out", len(rats), 4)

    g.startBattle()
    drain(w)
    want("the battle takes every Rat card off the table",
         sorted(str(o.name) for o in w.table.values()
                if str(o.name).startswith("Lab Rat")), [])
    want("...without a Lua error", [e for e in w.errors], [])
    sysat = sorted((round(o.pos[0], 2), round(o.pos[2], 2))
                   for o in w.table.values()
                   if str(o.name).startswith("Prototyrant Systems"))
    want("...and deals a Systems card where the first Rat stood",
         sysat, [(round(float(g.batRatX(1)), 2),
                  round(float(g.batRatZ(1)), 2))])
    # FOUR RATS LEFT AS DEALT IS Same . Same, so this setup chooses
    # Matched Assembly - card 1, face up - and what is in the slot is a
    # CARD and not the two-card deck this used to hand over. The name is
    # the whole difference: the deck is called Prototyrant Systems
    # (A / B) and a card of it is Prototyrant Systems card N, and both
    # of those start with the same two words, so an assertion on the
    # position alone passed either way. battle_face_assertions walks all
    # four faces.
    want("...exactly one, not the pair",
         sorted(str(o.name) for o in w.table.values()
                if str(o.name).startswith("Prototyrant Systems")),
         ["Prototyrant Systems card 1"])


def battle_face_assertions():
    """The battle reads the four chosen sides and deals that one face.

    THE RULE IS ON THE CARD'S OWN FOOTER: "Rummage & Fidget choose the
    card, Whiz & Mottle the side: matching sides Same, mixed Split." It
    was a sentence the players performed until 2026-12-08, because the
    comment in lua.lua claimed the script could not see which sides had
    been chosen. It can. lineUp deals the Rat deck BY NAME, so Lab Rat 1
    is Rummage and Lab Rat 4 is Mottle however the row gets shuffled
    about, and the Rats are a unique-backs duplex deck, so a chosen B
    side IS a face-down card and is_face_down is the whole reading.

    WHY EIGHT CASES AND NOT FOUR. Each face is reachable two ways -
    matching on A and matching on B are both Same - so a predicate that
    read "is face up" where it meant "matches its partner" would pass
    every all-A case and fail only here. Each face is asserted once from
    an A-match and once from a B-match.

    AND THE REFUSAL IS THE CASE THAT MATTERS MOST. A wrong pick is
    invisible: every face is a legal-looking card, and the battle is
    played to the end on it with nothing ever saying so. So the last
    case takes a Rat off the table before the button and asserts the
    script deals the PAIR rather than answering from three.
    """
    # Rummage, Fidget, Whiz, Mottle -> card number, side B?, face
    CASES = (
        ("AAAA", 1, False, "Matched Assembly"),
        ("BBBB", 1, False, "Matched Assembly"),
        ("AAAB", 1, True, "Flush Reserve"),
        ("BBAB", 1, True, "Flush Reserve"),
        ("ABAA", 2, False, "Welded Mounts"),
        ("BAAA", 2, False, "Welded Mounts"),
        ("ABBA", 2, True, "Improvised Frame"),
        ("ABAB", 2, True, "Improvised Frame"),
    )
    for sides, num, down, face in CASES:
        w, g = start("Standard", 0, Panel())
        g.setupBAT()
        drain(w)
        # THE FIRST RAT HAS NO NUMBER HERE. lineUp deals 4, 3 and 2 out
        # of the deck by name and leaves the rest standing, which is a
        # one-card deck still wearing the DECK's name: TTS respawns it
        # as the card and this harness does not. snapFirst puts it on
        # the slot either way, so the slot is what finds it - the same
        # two readings, in the same order, as batRatSides uses.
        rats = {}
        for o in w.table.values():
            nm = str(o.name)
            if not nm.startswith("Lab Rat"):
                continue
            m = re.match(r"Lab Rat (\d+)$", nm)
            if m:
                rats[int(m.group(1))] = o
                continue
            for r in (1, 2, 3, 4):
                if abs(o.pos[0] - float(g.batRatX(r))) < 1.0:
                    rats[r] = o
        want("%s: four Rats to set sides on" % sides, sorted(rats),
             [1, 2, 3, 4])
        for i, ch in enumerate(sides, 1):
            if ch == "B":
                rats[i].rot = (0.0, 180.0, 180.0)
        g.startBattle()
        drain(w)
        want("%s: no Lua error" % sides, [e for e in w.errors], [])
        out = [o for o in w.table.values()
               if str(o.name).startswith("Prototyrant Systems")]
        want("%s deals %s, and only it" % (sides, face),
             sorted((str(o.name), o.is_face_down) for o in out),
             [("Prototyrant Systems card %d" % num, down)])
        want("%s puts it where the first Rat stood" % sides,
             [(round(o.pos[0], 2), round(o.pos[2], 2)) for o in out],
             [(round(float(g.batRatX(1)), 2),
               round(float(g.batRatZ(1)), 2))])

    # ...AND WITH A RAT IT CANNOT SEE, THE PAIR. What lands in the slot
    # then is the two-card DECK, named for the deck rather than for
    # either card, which is exactly what the button did for everybody
    # before today.
    w, g = start("Standard", 0, Panel())
    g.setupBAT()
    drain(w)
    gone = [o for o in w.table.values() if str(o.name) == "Lab Rat 3"]
    want("a Rat to take away", len(gone), 1)
    w.table.pop(gone[0].guid)
    g.startBattle()
    drain(w)
    left = [o for o in w.table.values()
            if str(o.name).startswith("Prototyrant Systems")]
    want("three readable Rats is not three quarters of an answer",
         sorted((str(o.name), len(o.kids) or 1) for o in left),
         [("Prototyrant Systems (A / B)", 2)])
    want("...without a Lua error", [e for e in w.errors], [])


def gather_assertions():
    """A refused merge must not leave a card lying in the band.

    THE BUG, AT THE TABLE (Jon, 2026-11-12): cycling the hero card in
    NAP, AoS or the Imposter scenario left blank cards at the bottom
    edge, one more for every press. showChar files the card that is out
    and then has deckOut gather it straight back, and deckOut's two
    gather loops put ONCE and never looked - so a put TTS dropped left
    the card at OFF, face down and wearing a back.

    REFUSED EVERY TIME, and it has to be every time. At one in two the
    stub never happens to refuse the single put deckOut makes per press,
    so the test passes against the old code as well - three mutations
    proved exactly that. Refusing all of them also drives the deck down
    to a single card in the bag, which is the stale-handle case moveN
    has been bitten by twice, so the fix has to answer for that too:
    eight tries at the receiver, re-acquiring it after each one, then
    home to its own bag.

    EVERY BLOCK THAT TURNS REFUSAL ON NOW REFUSES DECKS TOO - the dial
    that exempted them is gone, though the default is still no refusal
    at all - so this is no longer the only place a refused merge
    happens, and the three checks below are weak on their
    own: only a mutation that stops gatherInto putting at all fails
    them, and that one fails 355 others with it. What is still theirs
    is the LIMIT CASE, and it took two loads to reach it:

      ONE IN ONE refuses every put anywhere, which is what the button
      met at the table. It does NOT reach putHome, because a bag that
      refuses everything is no escape either - dropping putHome(c)
      from gatherInto changed no assertion at all under this load, so
      the claim that used to stand here was wrong.

      JAMMED refuses every put into the one deck and leaves the bag
      working, which is the only shape in which filing the card is
      the answer. Under it, dropping putHome(c) fails exactly the two
      assertions it should and nothing else.

    THE TWO GATHER LOOPS STILL COVER FOR EACH OTHER HERE, which is
    worth knowing before a green run is read as proof of either.
    Mutating one call site back to a bare putObject leaves the band
    clean under both loads, because the OTHER loop collects the
    straggler off the table at the next press - what catches each of
    them is repeat_assertions (12 failures), not this function.
    finf_assertions caught it too, with 8, until FINF left the game on
    2026-12-10 - so this hazard now has ONE guard where it had two.
    """
    for which, setup, deck_name in (("NAP", "setupNAP", "Apprentices"),
                                    ("AoS", "setupAoS", "Technicians"),
                                    ("IMP", "setupImposter",
                                     "Imposters (A / B)")):
        # TWO LOADS, because they reach different lines. Under the
        # first nothing anywhere takes a put, which is what the button
        # met at the table; under the second ONE deck refuses
        # everything and the bag still works, which is the only way to
        # reach the line where gatherInto stops asking and files the
        # card instead. See the jam in putObject.
        for load, what in (("refused", "every put is refused"),
                           ("jammed", "the deck itself never takes one")):
            w, g = start("Standard", 0, Panel())
            {"NAP": g.setupNAP, "AoS": g.setupAoS,
             "IMP": g.setupImposter}[which]()
            drain(w)
            base = sorted(o.name for o in w.table.values())
            one = str(g.CARD_NAME[deck_name]) if g.CARD_NAME[deck_name] \
                else deck_name
            n = len(list(g.CHAR_LIST[which].values()))
            if load == "refused":
                w.lossy = 1
            else:
                # More presses than the whole cycle can ask for, so the
                # deck never relents.
                w.jam[deck_name] = 500
            for _ in range(n + 2):
                g.btnChar()
                drain(w)
            w.lossy, w.jam = 0, {}
            drain(w)
            offz = float(g.OFF_Z)
            band = sorted(o.name for o in w.table.values()
                          if abs(o.pos[2] - offz) < 3.0)
            # AT MOST ONE CARD, AND NOT ONE PER PRESS, which is the
            # claim this can still make now that a deck cut to one card
            # is destroyed here as it is at the table. The bug it was
            # written for stacked ONE BLANK CARD PER PRESS in the band -
            # six presses, six cards - and that is what the count
            # catches. What is left over is a single card that NOTHING
            # can file while every put is being refused: it is the last
            # card of the stack, respawned loose when TTS collapsed the
            # deck around it, and the bag that would take it is the bag
            # that is refusing.
            #
            # IT DOES NOT GROW: the same one card at 8, 14 and 24
            # presses. And these two loads are not states TTS is ever
            # in - it drops about one put in three, and the 1-in-3 and
            # 1-in-2 loads below leave the band clean.
            want("%s leaves at most one card in the staging band when %s"
                 % (which, what), len(band) <= 1, True)
            # AND THE CARDS ARE STILL ALL THERE. A fix that swept the band by
            # deleting what it found would pass the one above. Note that it is
            # the DECK that cannot be rebuilt while every put is refused, so
            # the cards are counted wherever they are - on the table or in
            # their bag - rather than expected back in one stack.
            box = {"NAP": "NAP", "AoS": "AoS", "IMP": "NRJ"}[which]
            want("...and %s still has every character card (%s)"
                     % (which, load),
                 out(w, deck_name) + inbag(w, box, one, deck_name),
                 {"NAP": 3, "AoS": 3, "IMP": 5}[which])
            # ...AND NOTHING LANDED SOMEWHERE NEW. Every object out is one
            # the setup had out or a character card; the band check above
            # only looks at one strip of felt.
            extra = sorted(o.name for o in w.table.values()
                           if o.name not in base
                           and not of_family(o.name, one)
                           and o.name != deck_name)
            want("...and %s leaves nothing else lying about (%s)"
                     % (which, load),
                 extra, [])
            # AND ONE WORKING PRESS CLEARS IT. deckOut's table sweep
            # gathers loose cards of the family it is rebuilding, so the
            # strand above lives exactly as long as the jam does. This is
            # the half of the claim that says the band is a transient and
            # not a leak, and it is why the one above was allowed to drop
            # from "nothing" to "at most one".
            g.btnChar()
            drain(w)
            want("...and %s clears the band on the next working press (%s)"
                     % (which, load),
                 sorted(o.name for o in w.table.values()
                        if abs(o.pos[2] - offz) < 3.0), [])


def main():
    layout_assertions()
    panel_assertions()
    counter_assertions()
    dial_assertions()
    choice_assertions()
    repeat_assertions()
    round_trip_assertions()
    in_the_bag_assertions()
    overlay_assertions()
    overlay_current_assertions()
    bat_assertions()
    aos_assertions()
    chip_face_assertions()
    battle_dice_assertions()
    battle_dial_assertions()
    track_card_assertions()
    on_card_assertions()
    pile_assertions()
    landing_assertions()
    markers_home_assertions()
    alt_view_assertions()
    finale_assertions()
    draft_finale_assertions()
    master_adept_assertions()
    save_state_assertions()
    exam_pool_assertions()
    covered_assertions()
    rules_assertions()
    panel_game_assertions()
    wakeup_gather_assertions()
    battle_rats_assertions()
    battle_face_assertions()
    gather_assertions()
    char_bag_assertions()
    carry_assertions()
    pool_assertions()
    # TIER II MUST STILL BITE, and one run of a random 13 cannot show it:
    # 6 Modifications in a pool of 22 miss the cut about a third of the
    # time. Sampled instead - over twenty Standard setups a Tier II
    # carcass has to show a Modification, and a Tier 0 carcass never may.
    _seen2, _seen0 = 0, 0
    for _i in range(20):
        _seen2 += inside(run("Standard", 2, "BAT"), "Splices",
                         "Unauthorized Modification")
        _seen0 += inside(run("Standard", 0, "BAT"), "Splices",
                         "Unauthorized Modification")
    want("Tier II really puts Modifications in the carcass", _seen2 > 0,
         True)
    want("...and Tier 0 never does", _seen0, 0)

    for lvl in ("Easy", "Standard", "Hard", "Nobulous"):
        spec, sb = BAT_SPECIMENS[lvl], NAP_SETBACKS[lvl]
        for tier in (0, 1, 2, 3):
            t = "%s t%d" % (lvl, tier)

            w = run(lvl, tier, "BAT")
            # THE CARCASS IS 13 AND ITS COMPOSITION IS RANDOM, which is a
            # printed rule: rules/bat.html mixes the rung's Specimens into
            # the 16 Splices and deals 13 at random. So the exact counts
            # this block used to pin cannot come back - what is left to
            # check is the size, the bounds, and that nothing from outside
            # the pool got in.
            _spc = inside(w, "Splices", "Specimen")
            _ord = inside(w, "Splices", "Splice ")
            _mod = inside(w, "Splices", "Unauthorized Modification")
            want(t + " BAT carcass is 13 parts",
                 len(deck(w, "Splices").kids), 13)
            want(t + " ...and all 13 are parts", _spc + _ord + _mod, 13)
            want(t + " ...with no more Specimens than the rung mixed in",
                 _spc <= spec, True)
            want(t + " ...and no more ordinary Splices than exist",
                 _ord <= (16 - 6 if tier >= 2 else 16), True)
            want(t + " ...and Modifications only at Tier II or above",
                 _mod == 0 if tier < 2 else _mod <= 6, True)
            want(t + " BAT Protocol dealt",
                 out(w, "Experimental Protocols"), 1 if tier >= 1 else 0)
            want(t + " BAT Research Notes out",
                 out(w, "Research Notes"), 6 if tier >= 3 else 0)
            want(t + " BAT shuffled the Experiments",
                 "Experiments" in w.shuffled, True)

            n = run(lvl, tier, "NAP")
            # WHAT THE SETUP SAYS IN CHAT, which is the only account of the
            # deck a player at the table gets - and the one thing the
            # 2026-11-12 Setback change actually broke. At Standard the mod
            # computed `sb - 3` with no floor, so Tier I announced "-1 base";
            # the DECK was right, because moveN(-1) moves nothing, so every
            # assertion below this one passed while the message was wrong.
            # It also under-reported the total: three Following cards arrive
            # and only `sb` base ones can leave, so at sb < 3 the deck holds
            # MORE Setbacks than the difficulty asks for.
            _msg = " ".join(str(m) for m in n.said)
            want(t + " NAP's setup message counts no negative cards",
                 [frag for frag in _msg.split() if frag.startswith("-")
                  and frag[1:2].isdigit()], [])
            # ONE BASE SETBACK OUT PER FOLLOWING SETBACK IN, FLOORED AT NONE.
            # The 4-for-3 swap handed a Setback back at Hard and Nobulous;
            # the floor is the other end of the same rule and it started
            # mattering on 2026-11-12, when Standard went to 2 Setbacks.
            # Three Following cards arrive and only two base ones can
            # leave, so Tier I ADDS a Setback at Standard: 2 becomes 3.
            # That is the tier doing its job - what a tier must never do is
            # hand one back - but it is why the Setback lever is worth
            # nothing from Tier I upward at Easy and Standard.
            base = max(0, sb - 3) if tier >= 1 else sb
            following = 3 if tier >= 1 else 0
            want(t + " NAP Assignment deck", len(deck(n, "Assignment").kids),
                 26 + 6 + base + following)
            want(t + " NAP base Setbacks", inside(n, "Assignment", "Setback"),
                 base)
            want(t + " ...and the message names the Setbacks really dealt",
                 ("+ %d Setbacks" % (base + following)) in _msg, True)
            if tier >= 1:
                want(t + " ...and names the split it dealt",
                     ("(3 Following and %d base)" % base) in _msg, True)
            want(t + " NAP Following Setbacks",
                 inside(n, "Assignment", "Following Setback"), following)
            want(t + " NAP Imposter Tasks",
                 inside(n, "Assignment", "Imposter Task"), 4 if tier >= 2 else 0)
            want(t + " NAP base Tasks", inside(n, "Assignment", "Task "),
                 26 - 4 if tier >= 2 else 26)
            want(t + " NAP Opportunities",
                 inside(n, "Assignment", "Opportunity "), 0 if tier >= 3 else 6)
            want(t + " NAP Devious Opportunities",
                 inside(n, "Assignment", "Devious Opportunity"),
                 6 if tier >= 3 else 0)

            a = run(lvl, tier, "AoS")
            prog = [o for o in a.table.values()
                    if o.name.endswith("Programs") and o.name != "Advanced Programs"]
            # DERIVED FROM AOS_MIX, not the 8 this used to read. The
            # Program deck went to TEN cards on 2026-11-25 - eight could
            # not cover four colours - and this assertion stayed at 8,
            # failing on every rung and tier for a fortnight. Summing the
            # rung's own mix means the next deck-size change cannot
            # outrun it, and a mix that does not add up fails in
            # check_app_sync.py instead, where it belongs.
            _mix = a.lua.globals().AOS_MIX[lvl]
            want(t + " AoS Program deck", sum(len(p.kids) for p in prog),
                 sum(int(_mix[i]) for i in range(1, 5)))
            want(t + " AoS Limitation deck", len(deck(a, "Limitations").kids),
                 12 if tier >= 2 else 6)
            want(t + " AoS Corrupted in it",
                 inside(a, "Limitations", "Corrupted Limitation"),
                 6 if tier >= 2 else 0)
            want(t + " AoS Interference dealt",
                 out(a, "Nobulous Interference"), 1 if tier >= 1 else 0)
            want(t + " AoS element mats",
                 out(a, "Element Mats"),
                 int(a.lua.globals().AOS_MATS))

            i = run(lvl, tier, "IMP")
            dos = deck(i, "Exhibits")
            idx = sorted(int(c.name.split()[-1]) for c in dos.kids)
            want(t + " finale Dossier", len(idx), 15)
            want(t + " finale 5 per domain",
                 (len([x for x in idx if x <= 8]),
                  len([x for x in idx if 9 <= x <= 16]),
                  len([x for x in idx if x >= 17])), (5, 5, 5))

            for w_ in (w, n, a, i):
                want(t + " no missing deck",
                     [m for m in w_.said if "MISSING DECK" in m], [])

    print("%d assertions over %d setups and %d panel states, %d failed"
          % (RAN[0], SETUPS[0], PANELS[0], len(FAIL)))
    if SKIPPED:
        # NOT a pass. lupa intermittently hands the script a bound method
        # where an object belongs, for a whole process at a time, and
        # every pack-up step then dies on getName. It is this harness
        # breaking rather than the mod, but a skipped check is a check
        # that did not run, so it says so instead of counting as green.
        print("%d NOT TESTED (lupa bridge fault in this process): %s"
              % (len(SKIPPED), "; ".join(SKIPPED)))
    for f in FAIL:
        print("  -", f)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
