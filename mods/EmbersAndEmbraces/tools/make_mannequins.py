#!/usr/bin/env python3
"""Builds the clothed figures shown in the live view from MakeHuman's CC0 base mesh.

    pip install numpy scipy fast-simplification
    git clone https://github.com/makehumancommunity/makehuman
    python make_mannequins.py makehuman/makehuman/data

Clothed areas use MakeHuman's clothing shell, so there is no body mesh underneath.
"""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import fast_simplification as fs

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data/SKSE/Plugins/EmbersAndEmbraces/figures"
SK = json.load(open(HERE/"skeleton_measurements.json"))["bones"]
BN = [b["name"] for b in SK]; BI = {n: i for i, n in enumerate(BN)}
BR, BP = [], []
for b in SK:
    r = np.array(b["r"]).reshape(3, 3); t = np.array(b["t"])
    if b["parent"] is None: BR.append(np.eye(3)); BP.append(np.array([0, 0, 68.9113]))
    else: k = BI[b["parent"]]; BR.append(BR[k] @ r); BP.append(BP[k] + BR[k] @ t)
BR, BP = np.array(BR), np.array(BP)
SKIN, TOP, LEGS, FEET, HAIR, EYE, IRIS = range(7)

def sky(name, s=None):
    full = {"Pelvis": "NPC Pelvis [Pelv]", "Spine": "NPC Spine [Spn0]", "Spine1": "NPC Spine1 [Spn1]", "Spine2": "NPC Spine2 [Spn2]", "Neck": "NPC Neck [Neck]", "Head": "NPC Head [Head]"}
    if name in full: return BI[full[name]]
    tag = {"Clavicle": "Clv", "UpperArm": "Uar", "Forearm": "Lar", "Hand": "Hnd", "Thigh": "Thg", "Calf": "Clf", "Toe0": "Toe"}
    if name == "Foot": return BI[f"NPC {s} Foot [{s}ft ]"]
    if name.startswith("Finger"): return BI[f"NPC {s} {name} [{s}F{name[6:]}]"]
    return BI[f"NPC {s} {name} [{s}{tag[name]}]"]

def target_bone(mh):
    """MakeHuman rig bone -> Skyrim bone."""
    n, _, s = mh.partition(".")
    if s:
        if n.startswith("finger"): d, k = n[6:].split("-"); return sky(f"Finger{int(d)-1}{int(k)-1}", s)
        for a, b in (("clavicle", "Clavicle"), ("shoulder", "Clavicle"), ("upperarm", "UpperArm"), ("lowerarm", "Forearm"), ("wrist", "Hand"), ("metacarpal", "Hand"),
                     ("pelvis", "Pelvis"), ("upperleg", "Thigh"), ("lowerleg", "Calf"), ("foot", "Foot"), ("toe", "Toe0"), ("breast", "Spine2")):
            if n.startswith(a): return sky(b, s)
    return sky({"root": "Pelvis", "spine05": "Pelvis", "spine04": "Spine", "spine03": "Spine1", "spine02": "Spine2", "spine01": "Spine2",
                "neck01": "Neck", "neck02": "Neck", "neck03": "Neck"}.get(n, "Head"))

def neighbours(t, n):
    nb = [set() for _ in range(n)]; edge = {}
    for a in t:
        for i in range(3): nb[a[i]] |= {a[(i+1) % 3], a[(i+2) % 3]}; k = tuple(sorted((a[i], a[(i+1) % 3]))); edge[k] = edge.get(k, 0)+1
    return nb, {v for k, q in edge.items() if q == 1 for v in k}

def normals(P, t):
    nn = np.zeros_like(P); fn = np.cross(P[t[:, 1]]-P[t[:, 0]], P[t[:, 2]]-P[t[:, 0]])
    for k in range(3): np.add.at(nn, t[:, k], fn)
    return nn/(np.linalg.norm(nn, axis=1, keepdims=True)+1e-9)

def cut(V, W, F, f):
    """The part of a mesh where f > 0, sliced exactly along f = 0 so hems come out straight."""
    P, w, ids, out = [], [], {}, []
    def vert(a, b=None):
        k = (a,) if b is None else (min(a, b), max(a, b))
        if k not in ids:
            ids[k] = len(P)
            if b is None: P.append(V[a]); w.append(W[a])
            else: u = f[k[0]]/(f[k[0]]-f[k[1]]); P.append(V[k[0]]*(1-u)+V[k[1]]*u); w.append(W[k[0]]*(1-u)+W[k[1]]*u)
        return ids[k]
    for t in F:
        poly = []
        for i in range(3):
            a, b = t[i], t[(i+1) % 3]
            if f[a] > 0: poly.append(vert(a))
            if (f[a] > 0) != (f[b] > 0): poly.append(vert(a, b))
        out += [(poly[0], poly[i], poly[i+1]) for i in range(1, len(poly)-1)]
    return np.array(P), np.array(w), np.array(out)

def hair(skull, sex):
    """A head of hair: a dome over the skull that hangs at the back and sides and stops at the hairline."""
    lo, hi = skull.min(0), skull.max(0); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2-.3, hi[2]-6.6]); thick = 1.0
    r = np.array([(hi[0]-lo[0])/2*.93+thick*.6, (hi[1]-lo[1])/2+thick*.55, 6.6+thick]); na, nr = 72, 22; P = []
    hang = 10.5 if sex == "female" else 5.0
    for i in range(na):
        a = 2*np.pi*i/na-np.pi; away = abs(a)  # 0 at the back of the head, pi at the forehead
        face = np.clip((away-np.radians(98 if sex == "female" else 88))/np.radians(26), 0, 1); face = face*face*(3-2*face)
        down = (np.pi/2*r[2]+hang*(1 if away < 1.2 else 1-.12*(away-1.2)))*(1-face) + np.radians(50+6*np.cos(3*a))*r[2]*face
        for k in range(nr):
            s = down*k/(nr-1); th = min(s/r[2], np.pi/2); drop = max(0, s-np.pi/2*r[2]); lock = 1+.018*np.cos(13*a+1.5*np.sin(k*.35))*min(1, k/6)
            tuck = 1-.022*drop*(1 if away < 1.6 else .4); P.append(c+[np.sin(a)*np.sin(th)*r[0]*lock*tuck, -np.cos(a)*np.sin(th)*r[1]*lock*tuck, np.cos(th)*r[2]-drop])
    T = []
    for i in range(na):
        j = (i+1) % na
        for k in range(nr-1): A, B, C, D = i*nr+k, i*nr+k+1, j*nr+k, j*nr+k+1; T += [(A, B, D), (A, D, C)]
    return np.array(P), np.array(T)

def body_shape(sex, N, F, W):
    """Fills the body with balls for the pose solver, so bodies in the poses are as thick as the figures."""
    used = np.unique(F); nn = normals(N, F)[used]; tree = cKDTree(N[used]); lo, hi = N[used].min(0), N[used].max(0)
    if np.einsum("ij,ij->i", nn, N[used]-N[used].mean(0)).sum() < 0: nn = -nn
    g = np.stack(np.meshgrid(*[np.arange(l, h, 1.0) for l, h in zip(lo, hi)], indexing="ij"), -1).reshape(-1, 3)
    d, k = tree.query(g, k=4); ins = (np.einsum("ijk,ijk->ij", g[:, None]-N[used][k], nn[k]) < 0).all(1) & (d[:, 0] < 13)  # behind the nearest skin
    g, d, k = g[ins], d[ins, 0], k[ins]; bone = np.array([W[used[q]].sum(0).argmax() for q in k]); out = []
    quota = dict(torso=(34, .62), Clavicle=(4, .7), hip=(14, .7), head=(14, .7), neck=(4, .7), UpperArm=(6, .8), Forearm=(6, .8), Hand=(5, .8), Thigh=(10, .8), Calf=(8, .8), Foot=(5, .8), Toe0=(3, .8))
    for part, (n, spread) in quota.items():
        core = dict(torso=("Spine", "Spine1", "Spine2"), hip=("Pelvis",), head=("Head",), neck=("Neck",)).get(part)
        for ids in ([[sky(x) for x in core]] if core else [[sky(part, s)] for s in "LR"]):
            left = np.isin(bone, ids)
            for _ in range(n):
                if not left.any(): break
                i = np.where(left)[0][d[left].argmax()]; r = float(d[i]); b = int(bone[i])
                out.append(dict(bone=BN[b], at=[round(float(x), 3) for x in BR[b].T@(g[i]-BP[b])], r=round(r+.35, 2))); left &= np.linalg.norm(g-g[i], axis=1) > r*spread
    for s in "LR":
        for f in range(1, 5):
            for j in (0, 1): out.append(dict(bone=BN[sky(f"Finger{f}{j}", s)], at=[0, 0, 1.2], r=.95))
    json.dump(out, open(HERE/f"body_{sex}.json", "w"), indent=0); print(sex, "body balls", len(out))

def build(data, sex):
    V, groups, g = [], {}, None
    for line in open(data/"3dobjs/base.obj"):
        if line.startswith("v "): V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("g "): g = line.split()[1]
        elif line.startswith("f "):
            f = [int(t.split("/")[0])-1 for t in line.split()[1:]]
            groups.setdefault(g, []).extend([f[:3]] + ([[f[0], f[2], f[3]]] if len(f) == 4 else []))
    V = np.array(V)
    for t in (f"caucasian-{sex}-young", f"universal-{sex}-young-averagemuscle-averageweight"):
        for line in open(data/f"targets/macrodetails/{t}.target"):
            if line[0] != "#" and len(p := line.split()) == 4: V[int(p[0])] += [float(x) for x in p[1:]]
    V = V @ np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0.]])  # to x right, y forward, z up
    rig = json.load(open(data/"rigs/default.mhskel")); J = {k: V[v].mean(0) for k, v in rig["joints"].items()}
    W = np.zeros((len(V), len(BN)))
    for b, ws in json.load(open(data/"rigs/default_weights.mhw"))["weights"].items():
        for vi, w in ws: W[int(vi), target_bone(b)] += w
    # helper geometry may be unweighted: borrow from the nearest body vertex
    body = np.unique(groups["body"]); has = W.sum(1) > 1e-6; src = body[has[body]]
    near = cKDTree(V[src]).query(V)[1]; W[~has] = W[src[near[~has]]]; W /= W.sum(1, keepdims=True)

    h = lambda b, e="head": J[f"{b}____{e}"]
    seg = {}  # Skyrim bone -> (MakeHuman start, end, Skyrim end)
    for s in "LR":
        P = lambda n: BP[sky(n, s)]
        seg[sky("Clavicle", s)] = (h(f"clavicle.{s}"), h(f"upperarm01.{s}"), P("UpperArm"))
        seg[sky("UpperArm", s)] = (h(f"upperarm01.{s}"), h(f"lowerarm01.{s}"), P("Forearm"))
        seg[sky("Forearm", s)] = (h(f"lowerarm01.{s}"), h(f"wrist.{s}"), P("Hand"))
        seg[sky("Hand", s)] = (h(f"wrist.{s}"), h(f"finger3-1.{s}"), P("Finger20"))
        seg[sky("Thigh", s)] = (h(f"upperleg01.{s}"), h(f"lowerleg01.{s}"), P("Calf"))
        seg[sky("Calf", s)] = (h(f"lowerleg01.{s}"), h(f"foot.{s}"), P("Foot"))
        seg[sky("Foot", s)] = (h(f"foot.{s}"), h(f"toe2-1.{s}"), P("Toe0"))
        toe = sky("Toe0", s); seg[toe] = (h(f"toe2-1.{s}"), h(f"toe2-3.{s}", "tail"), BP[toe] + BR[toe][:, 2]*7)
        for d in range(5):
            for k in range(3):
                b = sky(f"Finger{d}{k}", s); m = f"finger{d+1}-{k+1}.{s}"
                end = BP[sky(f"Finger{d}{k+1}", s)] if k < 2 else BP[b] + BR[b][:, 2]*1.9
                seg[b] = (h(m), h(m, "tail"), end)
    up = np.array([0, 0, 1.])
    hip = (h("upperleg01.L")+h("upperleg01.R"))/2; neck, head = h("neck01"), h("head")
    pelv = BP[sky("Pelvis")]; total = (BP[sky("Head")][2]-0)/(head[2]-V[body][:, 2].min())
    # torso: one straight stretch from hips to neck keeps the chest in shape
    sn, sp = BP[sky("Neck")], pelv
    for n in ("Pelvis", "Spine", "Spine1", "Spine2"): seg[sky(n)] = (hip, neck, sn)
    def xf(b, X):
        a, e, E = seg[b]; S = pelv if b in map(sky, ("Pelvis", "Spine", "Spine1", "Spine2")) else BP[b]
        u, v = (e-a)/np.linalg.norm(e-a), (E-S)/np.linalg.norm(E-S); c = np.cross(u, v); K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
        R = np.eye(3)+K+K@K/(1+u@v); stretch = np.linalg.norm(E-S)/np.linalg.norm(e-a)
        d = X-a; al = d@u; girth = total if total < stretch*1.25 else stretch*1.25
        return S + (al[:, None]*u*stretch + (d-al[:, None]*u)*girth) @ R.T
    N = np.zeros_like(V); nh = (sky("Neck"), sky("Head"))
    for b in range(len(BN)):
        m = W[:, b] > 0
        if not m.any(): continue
        # neck and head keep their natural proportions
        y = BP[b] + (V[m] - (neck if b == nh[0] else head))*total if b in nh else xf(b, V[m])
        N[m] += W[m, b][:, None]*y

    nm = np.array(BN)[W.argmax(1)]; H = BP[sky("Head")]; neckz = BP[sky("Neck")][2]
    body_shape(sex, N, np.array(groups["body"]), W)
    isH = nm == "NPC Head [Head]"
    # how far past the wrist (+ toward the fingers), and above the neckline, each vertex is
    wrist = np.full(len(N), -99.)
    for s in "LR":
        h_, e_ = BP[sky("Hand", s)], BP[sky("Forearm", s)]; u = (h_-e_)/np.linalg.norm(h_-e_)
        ids = [i for i, n in enumerate(BN) if n.startswith((f"NPC {s} Hand", f"NPC {s} Finger", f"NPC {s} Forearm"))]; arm = W[:, ids].sum(1) > .5; wrist[arm] = np.maximum(wrist[arm], ((N-h_)@u)[arm])
    collar = N[:, 2]-(neckz+2.2)+.45*N[:, 1]; collar[abs(N[:, 0]) > 12] = -99
    bareness = np.maximum(wrist, collar)
    q = N-H  # hairline: high on the forehead, round the ears, down to the nape
    line = np.interp(q[:, 1], [-4, -1.5, 1.5, 4.5, 7], [-1.5, 3.0, 5.5, 9.0, 11.5]); scalp = np.where(isH, q[:, 2]-line, -99)
    shell, skin = groups["helper-tights"], groups["body"]
    layers = [(SKIN, skin, bareness+1.6, 4600, 0, 0), (TOP, shell, np.minimum(-bareness, N[:, 2]-63.0), 1700, 4, 1.15),
              (LEGS, shell, np.minimum(64.2-N[:, 2], N[:, 2]-7.5), 1200, 3, .6), (FEET, shell, 10.0-N[:, 2], 600, 0, 0), (HAIR, skin, scalp, 400, 0, .35)]
    VV, WW, TT, CC = [], [], [], []; off = 0
    def add(c, P, w, t):
        nonlocal off
        VV.append(P); WW.append(w); TT.append(np.asarray(t)+off); CC.extend([c]*len(t)); off += len(P)
    for c, faces, f, n, smooth, lift in layers:
        P, w, t = cut(N, W, np.array(faces), f)
        if smooth:  # soft fabric
            nb, rim = neighbours(t, len(P))
            for _ in range(smooth): P = np.array([P[i] if i in rim or not nb[i] else .5*P[i]+.5*P[list(nb[i])].mean(0) for i in range(len(P))])
        if lift: P = P+normals(P, t)*lift
        p2, t2 = fs.simplify(P.astype(np.float32), t.astype(np.uint32), target_count=n) if len(t) > n else (P, t)
        add(c, p2, w[cKDTree(P).query(p2)[1]], t2)
    onhead = np.eye(len(BN))[sky("Head")]
    for e in "lr":
        t = np.array(groups[f"helper-{e}-eye"]); ids, inv = np.unique(t, return_inverse=True); P = N[ids]; t = inv.reshape(-1, 3); w = np.tile(onhead, (len(P), 1))
        c0 = (P.max(0)+P.min(0))/2; m = P[t].mean(1); iris = (np.hypot(m[:, 0]-c0[0], m[:, 2]-c0[2]) < .36*np.ptp(P[:, 0])) & (m[:, 1] > c0[1])
        add(EYE, P, w, t[~iris]); add(IRIS, P, w, t[iris])
    P, t = hair(N[isH & (q[:, 2] > 5)], sex); add(HAIR, P, np.tile(onhead, (len(P), 1)), t)
    Vf, Wf, Tf = np.vstack(VV), np.vstack(WW), np.vstack(TT); top = np.argsort(-Wf, 1)[:, :4]; w4 = np.take_along_axis(Wf, top, 1); w4 /= w4.sum(1, keepdims=True)
    OUT.mkdir(parents=True, exist_ok=True)
    # little-endian: magic, counts; bones (name, bind rotation row-major, bind position); vertices; triangles
    with open(OUT/f"{sex}.fig", "wb") as o:
        o.write(b"SNFIG1\0\0" + struct.pack("<3I", len(BN), len(Vf), len(Tf)))
        for i, n in enumerate(BN): o.write(n.encode().ljust(32, b"\0") + struct.pack("<12f", *BR[i].ravel(), *BP[i]))
        for v, b, w in zip(Vf, top, w4): o.write(struct.pack("<3f4B4f", *v, *b, *w))
        for t, c in zip(Tf, CC): o.write(struct.pack("<3HBx", *t, c))
    print(sex, len(Vf), "vertices", len(Tf), "triangles")

if __name__ == "__main__":
    for s in ("male", "female"): build(Path(sys.argv[1]), s)
