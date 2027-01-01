"""Writes data/HearthAndHold.esp: the spell, two factions, and one quest with a place for each resident.

Each resident has six aliases (who, bed, home, table, hearth, daytime spot) and five routines that point at them.
src/Estate.cpp fills the aliases and sets the activity faction's rank, which decides the routine that runs.
The routines are built on the game's own Sleep and Sandbox templates.
"""
import struct, pathlib

SLOTS = 16          # as in src/Household.h
EFFECT, SPELL, HOUSEHOLD, ACTIVITY, QUEST = (0x01000800 + i for i in range(5))
PACKAGES = 0x01000810
WHO, BED, HOME, TABLE, HEARTH, SPOT = range(6)
TEXT = ("Cast inside a house to make it your home. Cast while looking at someone to ask them to live there.")

def sub(tag, data): return tag + struct.pack("<H", len(data)) + data
def text(s): return s.encode("cp1252") + b"\0"
def form(i): return struct.pack("<I", i)
count = 0
def record(tag, fid, body, flags=0):
    global count; count += 1
    return tag + struct.pack("<IIIIHH", len(body), flags, fid, 0, 44, 0) + body
def group(tag, body):
    global count; count += 1
    return b"GRUP" + struct.pack("<I4siHHI", len(body) + 24, tag, 0, 0, 0, 0) + body

# ---- spell
data = [0] * 38
data[0] = 0x200 | 0x400 | 0x800             # no duration, magnitude or area
data[3] = 18                                # alteration
data[4] = 0xFFFFFFFF
data[16] = 1                                # script effect: nothing built in
data[17] = data[22] = 0xFFFFFFFF
data[20] = 1                                # fire and forget, on self
data[23] = 0x7331A                          # casting art
packed = bytearray(struct.pack("<38I", *data))
struct.pack_into("<f", packed, 28 * 4, 1.0)
effect = (sub(b"EDID", text("HHClaimEffect")) + sub(b"FULL", text("Hearth & Hold")) + sub(b"MDOB", form(0x435A5)) +
          sub(b"DATA", bytes(packed)) +
          sub(b"SNDD", struct.pack("<8I", 0, 0x3C8F8, 1, 0x3C8F9, 2, 0x3C8FA, 3, 0x3C8FB)) + sub(b"DNAM", text(TEXT)))
spell = (sub(b"EDID", text("HHClaimSpell")) + sub(b"OBND", bytes(12)) + sub(b"FULL", text("Hearth & Hold")) +
         sub(b"MDOB", form(0xA59AD)) + sub(b"ETYP", form(0x13F44)) + sub(b"DESC", text(TEXT)) +
         sub(b"SPIT", struct.pack("<IIIfIIffI", 0, 1, 0, 0.5, 1, 0, 0, 0, 0)) +
         sub(b"EFID", form(EFFECT)) + sub(b"EFIT", struct.pack("<fII", 0, 0, 0)))

# ---- factions
def faction(name, flags):
    return (sub(b"EDID", text(name)) + sub(b"DATA", struct.pack("<I", flags)) +
            sub(b"CRVA", bytes([1, 1]) + bytes(18)) + sub(b"VENV", bytes(12)))

# ---- routines
def value(kind, data):
    tag = {"Location": b"PLDT", "TargetSelector": b"PTDA"}.get(kind, b"CNAM")
    return sub(b"ANAM", text(kind)) + sub(tag, data)
def yes(on): return value("Bool", bytes([on]))
def number(f): return value("Float", struct.pack("<f", f))
def near(alias, radius): return value("Location", struct.pack("<3I", 8, alias, radius))  # 8: near an alias

def sleep(alias):
    values = [near(alias, 96), value("TargetSelector", struct.pack("<3I", 2, 0x1A, 0)),     # any bed, this close to theirs
              yes(0), yes(0), yes(0),                                                       # lock doors, warn first, ride
              value("ObjectList", bytes(4)), yes(0), yes(0),
              yes(0), yes(1), yes(1), yes(1), yes(1), yes(1), yes(1),                       # no eating; the rest while they settle
              number(300), number(50)]
    return 0x19717, 6, 0x10, values, [0, 1, 0xF, 0xD, 0xB, 2, 6, 8, 0x11, 0x12, 0x13, 0x14, 0x15, 0x19, 0x16, 0x1A, 0x18]

def sandbox(alias, radius, wander=1):
    values = [near(alias, radius), yes(0),                                                  # unlock on arrival
              yes(1), yes(1), yes(0), yes(1), yes(1), yes(1), yes(1), yes(wander),          # eat, get food, sleep, talk, idles, sit, special furniture, wander
              yes(0), yes(0), number(50)]
    return 0x1C254, 10, 0x20, values, [0, 0xE, 1, 2, 3, 4, 5, 6, 0x1F, 7, 0x19, 0x1B, 0x1D]

def package(name, rank, template):
    base, version, marker, values, keys = template
    assert len(values) == len(keys)
    # runs while their rank in the activity faction (GetFactionRank, 73) is exactly this
    condition = struct.pack("<B3xfH2xIIIIi", 0, rank, 73, ACTIVITY, 0, 0, 0, -1)
    end = sub(b"INAM", bytes(4)) + sub(b"PDTO", bytes(8))
    return (sub(b"EDID", text(name)) + sub(b"PKDT", struct.pack("<IBBBBHH", 0, 0x12, 0, 1, 0, 0xFFFF, 0)) +
            sub(b"PSDT", bytes([255, 255, 0, 255, 255, 0, 0, 0, 0, 0, 0, 0])) +             # any time
            sub(b"CTDA", condition) + sub(b"QNAM", form(QUEST)) +
            sub(b"PKCU", struct.pack("<3I", len(values), base, version)) + b"".join(values) +
            b"".join(sub(b"UNAM", bytes([k])) for k in keys) + sub(b"XNAM", bytes([marker])) +
            sub(b"POBA", b"") + end + sub(b"POEA", b"") + end + sub(b"POCA", b"") + end)

packages, aliases = b"", b""
for s in range(SLOTS):
    at = s * 6
    kinds = [("Sleep", sleep(at + BED)), ("Home", sandbox(at + HOME, 2500)), ("Meal", sandbox(at + TABLE, 350)),
             ("Fire", sandbox(at + HEARTH, 400)), ("Spot", sandbox(at + SPOT, 250))]
    mine = [PACKAGES + s * 5 + i for i in range(5)]
    for i, (kind, t) in enumerate(kinds):
        packages += record(b"PACK", mine[i], package(f"HH{kind}{s:02}", i + 1, t))
    for i, kind in enumerate(("Person", "Bed", "Home", "Table", "Hearth", "Spot")):
        # optional and reusable: they start empty, and people share places
        aliases += (sub(b"ALST", form(at + i)) + sub(b"ALID", text(f"{kind}{s:02}")) + sub(b"FNAM", form(0x2 | 0x8 | 0x80 | 0x200)) +
                    (b"".join(sub(b"ALPC", form(p)) for p in mine) if i == WHO else b"") +
                    sub(b"VTCK", form(0)) + sub(b"ALED", b""))
quest = (sub(b"EDID", text("HHHousehold")) + sub(b"FULL", text("Hearth & Hold")) +
         sub(b"DNAM", struct.pack("<HBBII", 0x11, 95, 0, 0, 0)) +                           # starts with the game; above other mods' follower routines
         sub(b"NEXT", b"") + sub(b"ANAM", form(SLOTS * 6)) + aliases)

groups = (group(b"FACT", record(b"FACT", HOUSEHOLD, faction("HHHouseholdFaction", 0x8000)) +  # may own beds
                         record(b"FACT", ACTIVITY, faction("HHActivityFaction", 0))) +
          group(b"MGEF", record(b"MGEF", EFFECT, effect)) + group(b"SPEL", record(b"SPEL", SPELL, spell)) +
          group(b"QUST", record(b"QUST", QUEST, quest)) + group(b"PACK", packages))
head = (sub(b"HEDR", struct.pack("<fiI", 1.7, count, PACKAGES + SLOTS * 5 & 0xFFFFFF)) + sub(b"CNAM", text("thatskyrimh0e")) +
        sub(b"MAST", text("Skyrim.esm")) + sub(b"DATA", bytes(8)))
out = record(b"TES4", 0, head, 0x200) + groups      # 0x200: light, takes no load order slot
pathlib.Path(__file__).parent.parent.joinpath("data/HearthAndHold.esp").write_bytes(out)
