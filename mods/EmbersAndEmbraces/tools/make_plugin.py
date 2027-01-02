"""Writes data/EmbersAndEmbraces.esp: one light plugin holding the partner spell and its effect.

The spell does nothing by itself; src/Scene.cpp sees it being cast. Art and sounds are the game's own illusion ones.
"""
import struct, pathlib

EFFECT, SPELL = 0x01000800, 0x01000801      # 01: this plugin, after its only master Skyrim.esm
NAME = "Embers & Embraces: Snuggle Partner"
TEXT = ("Cast while looking at someone to make them your snuggle partner. "
        "Cast on them again to undo it.")

def sub(tag, data): return tag + struct.pack("<H", len(data)) + data
def text(s): return s.encode("cp1252") + b"\0"
def form(i): return struct.pack("<I", i)
def record(tag, fid, body, flags=0): return tag + struct.pack("<IIIIHH", len(body), flags, fid, 0, 44, 0) + body
def group(tag, body): return b"GRUP" + struct.pack("<I4siHHI", len(body) + 24, tag, 0, 0, 0, 0) + body

data = [0] * 38
data[0] = 0x200 | 0x400 | 0x800             # no duration, magnitude or area
data[3] = 21                                # illusion
data[4] = 0xFFFFFFFF                        # no resistance
data[16] = 1                                # script effect: nothing built in
data[17] = data[22] = 0xFFFFFFFF            # no actor values
data[20] = 1                                # fire and forget; delivery (21) 0 = self, so it never needs to hit
data[23] = 0x7331A                          # casting art
data[34] = 0
packed = bytearray(struct.pack("<38I", *data))
struct.pack_into("<f", packed, 28 * 4, 1.0)  # dual casting scale
effect = (sub(b"EDID", text("EmbersPartnerEffect")) + sub(b"FULL", text(NAME)) + sub(b"MDOB", form(0x435A5)) +
          sub(b"DATA", bytes(packed)) +
          sub(b"SNDD", struct.pack("<8I", 0, 0x3C8F8, 1, 0x3C8F9, 2, 0x3C8FA, 3, 0x3C8FB)) + sub(b"DNAM", text(TEXT)))
spell = (sub(b"EDID", text("EmbersPartnerSpell")) + sub(b"OBND", bytes(12)) + sub(b"FULL", text("Snuggle Partner")) +
         sub(b"MDOB", form(0xA59AD)) + sub(b"ETYP", form(0x13F44)) + sub(b"DESC", text(TEXT)) +
         # cost 0, set by hand; spell; half a second to charge; fire and forget; self; no perk
         sub(b"SPIT", struct.pack("<IIIfIIffI", 0, 1, 0, 0.5, 1, 0, 0, 0, 0)) +
         sub(b"EFID", form(EFFECT)) + sub(b"EFIT", struct.pack("<fII", 0, 0, 0)))
head = (sub(b"HEDR", struct.pack("<fiI", 1.7, 4, 0x802)) + sub(b"CNAM", text("thatskyrimh0e")) +
        sub(b"MAST", text("Skyrim.esm")) + sub(b"DATA", bytes(8)))
out = (record(b"TES4", 0, head, 0x200) +    # 0x200: light, takes no load order slot
       group(b"MGEF", record(b"MGEF", EFFECT, effect)) + group(b"SPEL", record(b"SPEL", SPELL, spell)))
pathlib.Path(__file__).parent.parent.joinpath("data/EmbersAndEmbraces.esp").write_bytes(out)
