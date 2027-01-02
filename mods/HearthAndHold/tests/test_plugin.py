"""Reads data/HearthAndHold.esp back: sizes add up, links point at things that exist, and it matches the code."""
import re, struct, pathlib
root = pathlib.Path(__file__).parent.parent
d = (root / "data/HearthAndHold.esp").read_bytes()
slots = int(re.search(r"kSlots = (\d+)", (root / "src/Household.h").read_text()).group(1))

def subs(b):
    o = 0
    while o < len(b):
        n = struct.unpack_from("<H", b, o + 4)[0]; yield b[o:o + 4], b[o + 6:o + 6 + n]; o += 6 + n
    assert o == len(b)
recs, total, o = {}, 0, 0
while o < len(d):
    size = struct.unpack_from("<I", d, o + 4)[0]
    if d[o:o + 4] == b"TES4":
        head = dict(subs(d[o + 24:o + 24 + size])); o += 24 + size; continue
    assert d[o:o + 4] == b"GRUP"; total += 1
    end, p = o + size, o + 24
    while p < end:
        n, _, fid = struct.unpack_from("<III", d, p + 4)
        assert fid not in recs; recs[fid] = (d[p:p + 4], list(subs(d[p + 24:p + 24 + n]))); total += 1; p += 24 + n
    assert p == end; o = end
assert struct.unpack("<fiI", head[b"HEDR"])[1:] == (total, (max(recs) & 0xFFFFFF) + 1)
assert all(0x800 <= f & 0xFFFFFF <= 0xFFF and f >> 24 == 1 for f in recs)
quest = recs[0x01000804][1]
ids = [struct.unpack("<I", v)[0] for k, v in quest if k == b"ALST"]
assert ids == list(range(slots * 6)) and [v for k, v in quest if k == b"ANAM"] == [struct.pack("<I", slots * 6)]
given, who = [], None
for k, v in quest:
    if k == b"ALST": who = struct.unpack("<I", v)[0]
    if k == b"ALPC":
        f = struct.unpack("<I", v)[0]; given.append(f); kind, p = recs[f]; assert kind == b"PACK" and who % 6 == 0
        rank = (f - 0x01000810) % 5 + 1
        place, alias, _ = struct.unpack("<3I", dict(p)[b"PLDT"])
        assert (place, alias) == (8, who + rank)        # sleep: bed, then home, table, hearth, spot
        c = struct.unpack("<B3xfH2xIIIIi", dict(p)[b"CTDA"]); assert c == (0, rank, 73, 0x01000803, 0, 0, 0, -1)
        n = struct.unpack_from("<I", dict(p)[b"PKCU"])[0]
        assert n == len([1 for k, _ in p if k == b"ANAM"]) == len([1 for k, _ in p if k == b"UNAM"])
# The inputs the game's own routines give these two templates, in the same order.
USUAL = {0x1C254: [0, 14, 1, 3, 4, 5, 6, 31, 7, 25, 27, 29], 0x19717: [0, 1, 15, 13, 11, 2, 6, 8, 17, 18, 19, 20, 21, 25, 22, 26, 24]}
for f in given:
    p = recs[f][1]
    assert [v[0] for k, v in p if k == b"UNAM"] == USUAL[struct.unpack("<3I", dict(p)[b"PKCU"])[1]]
assert len(given) == len(set(given)) == slots * 5 == len([1 for r in recs.values() if r[0] == b"PACK"])
print("plugin: all checks passed")
