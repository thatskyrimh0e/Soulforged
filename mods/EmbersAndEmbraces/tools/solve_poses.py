#!/usr/bin/env python3
"""Offline pose authoring for Embers & Embraces.

Solves each two-person pose as a least-squares problem on the real skeleton
proportions: contact targets pull the bodies together, while joint limits,
body-vs-body collision and the mattress plane keep the result plausible.
Writes one JSON per pose (what the SKSE plugin loads) plus preview PNGs.

    pip install jax scipy pillow
    python solve_poses.py [--only bed_cuddle] [--preview DIR]

World axes while authoring: lying surface is z=0, heads point to +Y.
An actor standing upright faces +Y, its left side is -X.
"""
import argparse, json, os, re
from pathlib import Path
import numpy as np
import jax, jax.numpy as jnp
from scipy.optimize import least_squares

jax.config.update("jax_enable_x64", True)
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data/SKSE/Plugins/EmbersAndEmbraces/poses"

SK = json.load(open(HERE / "skeleton_measurements.json"))["bones"]
NAMES = [b["name"] for b in SK]
IDX = {n: i for i, n in enumerate(NAMES)}
def _ortho(r):
    u, _, v = np.linalg.svd(np.array(r).reshape(3, 3)); return u @ v
BIND_R = np.stack([_ortho(b["r"]) for b in SK])
BIND_T = np.array([b["t"] for b in SK])
PARENT = [IDX.get(b["parent"], -1) for b in SK]

SHORT = {"Com": "NPC COM [COM ]", "Pelvis": "NPC Pelvis [Pelv]", "Spine": "NPC Spine [Spn0]",
         "Spine1": "NPC Spine1 [Spn1]", "Spine2": "NPC Spine2 [Spn2]", "Neck": "NPC Neck [Neck]",
         "Head": "NPC Head [Head]"}
for s in "LR":
    SHORT |= {s+"Clav": f"NPC {s} Clavicle [{s}Clv]", s+"Arm": f"NPC {s} UpperArm [{s}Uar]",
              s+"Fore": f"NPC {s} Forearm [{s}Lar]", s+"Hand": f"NPC {s} Hand [{s}Hnd]",
              s+"Thigh": f"NPC {s} Thigh [{s}Thg]", s+"Calf": f"NPC {s} Calf [{s}Clf]",
              s+"Foot": f"NPC {s} Foot [{s}ft ]", s+"Toe": f"NPC {s} Toe0 [{s}Toe]",
              s+"Mid": f"NPC {s} Finger20 [{s}F20]", s+"Tip": f"NPC {s} Finger22 [{s}F22]"}
J = {k: IDX[v] for k, v in SHORT.items()}

# Solved joints: (limits on rotation-vector x, y, z in radians, pull toward rest)
DOF = {"Spine": ((-.5, .25), (-.3, .3), (-.3, .3), .5), "Spine1": ((-.5, .25), (-.3, .3), (-.3, .3), .5),
       "Spine2": ((-.4, .25), (-.25, .25), (-.3, .3), .5), "Neck": ((-.45, .5), (-.45, .45), (-.6, .6), .35),
       "Head": ((-.4, .45), (-.4, .4), (-.6, .6), .35)}
for s, m in (("L", -1), ("R", 1)):
    DOF |= {s+"Clav": ((-.42, .42), (-.42, .42), (-.42, .42), .7), s+"Arm": ((-2.6, .9), (-1.6, 1.6), (-1.4, 1.4), .10),
            s+"Fore": ((-2.0, .35), (-.06, .06), (-.06, .06), .06), s+"Hand": ((-.6, .6), (-.3, .3), (-1.3, 1.3), .25),
            s+"Thigh": ((-2.0, .25), (-.65, .65), (-.6, .6), .15), s+"Calf": ((-.02, 2.3), (-.03, .03), (-.03, .03), .08),
            s+"Foot": ((-.5, .6), (-.2, .2), (-.3, .3), .3)}
DOFN = list(DOF); ND = 6 + 3*len(DOFN)
DIDX = {J[n]: i for i, n in enumerate(DOFN)}
LO = np.array([[a[0] for a in DOF[n][:3]] for n in DOFN]); HI = np.array([[a[1] for a in DOF[n][:3]] for n in DOFN])
REG = np.array([DOF[n][3] for n in DOFN])


def rotvec(v):
    t2 = jnp.sum(v*v) + 1e-14; t = jnp.sqrt(t2)
    K = jnp.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return jnp.eye(3) + jnp.sin(t)/t*K + (1-jnp.cos(t))/t2*(K @ K)

def fk(x, base):
    """x: [com pos, com rotvec, joint rotvecs]; base: authored facing matrix."""
    R, P = [None]*len(SK), [None]*len(SK)
    for i in range(len(SK)):
        if PARENT[i] < 0:
            R[i] = base @ rotvec(x[3:6]); P[i] = x[:3]; continue
        loc = BIND_R[i]
        if i in DIDX:
            k = 6 + 3*DIDX[i]; loc = loc @ rotvec(x[k:k+3])
        R[i] = R[PARENT[i]] @ loc; P[i] = P[PARENT[i]] + R[PARENT[i]] @ BIND_T[i]
    return jnp.stack(R), jnp.stack(P)

# ---- bodies: balls filling the figures (see make_mannequins.py), actor 0 male, actor 1 female ------
def part_of(bone):
    m = re.match(r"NPC ([LR]) (UpperArm|Forearm|Hand|Finger|Thigh|Calf|Foot|Toe|Clavicle|UpperarmTwist|ForearmTwist)", bone)
    if not m: return {"Head": "head", "Neck": "neck", "Pelv": "hip", "COM": "hip"}.get(re.sub(r"NPC (\w{3,4}).*", r"\1", bone), "torso")
    return "torso" if m[2] == "Clavicle" else m[1]+{"UpperArm": "arm", "UpperarmTwist": "arm", "Forearm": "fore", "ForearmTwist": "fore", "Hand": "hand", "Finger": "hand", "Thigh": "thigh", "Calf": "calf", "Foot": "foot", "Toe": "foot"}[m[2]]
BODY = [json.load(open(HERE/f"body_{s}.json")) for s in ("male", "female")]
SJ = [np.array([IDX[b["bone"]] for b in B]) for B in BODY]; SO = [np.array([b["at"] for b in B]) for B in BODY]
SR = [np.array([b["r"] for b in B]) for B in BODY]; SP = [[part_of(b["bone"]) for b in B] for B in BODY]
def _ancestors(i):
    out = []
    while i >= 0: out.append(i); i = PARENT[i]
    return out
BINDS = [np.array(P)[SJ[a]]+np.einsum("nij,nj->ni", np.array(R)[SJ[a]], SO[a]) for a in (0, 1) for R, P in [fk(np.zeros(ND), np.eye(3))]]
def _selfpairs(a):
    """Pairs within one body that must not sink into each other, with the overlap they have at rest."""
    i, k = np.triu_indices(len(SP[a]), 1); rest = SR[a][i]+SR[a][k]-np.linalg.norm(BINDS[a][i]-BINDS[a][k], axis=1); P = np.array(SP[a])
    limb = lambda q: q[1:] if q[0] in "LR" else q
    def want(p, q):
        x, y = limb(p), limb(q); arm, leg, core = ("fore", "hand"), ("thigh", "calf", "foot"), ("torso", "hip", "neck", "head")
        if p == q or (x in core and y in core): return False
        if p[0] == q[0] and p[0] in "LR" and ((x in arm+("arm",) and y in arm+("arm",)) or (x in leg and y in leg and {x, y} != {"thigh", "foot"})): return {x, y} == {"arm", "hand"}
        if {x, y} & {"torso"} and "arm" in (x, y): return True
        return not ({x, y} <= {"arm", "torso", "neck"}) and not ({x, y} == {"thigh", "hip"}) and not ({x, y} == {"thigh", "torso"})
    ok = np.array([want(p, q) for p, q in zip(P[i], P[k])]); return i[ok], k[ok], np.maximum(rest[ok], 0)
SELF = [_selfpairs(a) for a in (0, 1)]

def spheres(RP, a):
    R, P = RP
    return P[SJ[a]] + jnp.einsum("nij,nj->ni", R[SJ[a]], SO[a])

def facing(forward, head):
    """Rotation whose +Y is `forward` and +Z (spine) is `head`."""
    f = np.array(forward, float); h = np.array(head, float); h /= np.linalg.norm(h)
    f -= h*(f@h); f /= np.linalg.norm(f)
    return np.column_stack([np.cross(f, h), f, h])

# ---- target vocabulary -----------------------------------------------------
class Ctx:
    def __init__(s, A): s.A = A; s.S = [spheres(q, i) for i, q in enumerate(A)]; s.r = []
    def p(s, a, j, off=(0, 0, 0)): R, P = s.A[a]; return P[J[j]] + R[J[j]] @ jnp.array(off, float)
    def ax(s, a, j, v): return s.A[a][0][J[j]] @ jnp.array(v, float)
    def pos(s, a, j, xyz, w=1., off=(0, 0, 0)):
        """Pull a joint to a point; None leaves that axis free."""
        q = s.p(a, j, off)
        for k in range(3):
            if xyz[k] is not None: s.r.append(w*(q[k]-xyz[k])/4)
    def meet(s, a, j, b, k, off=(0, 0, 0), offa=(0, 0, 0), w=1.):
        s.r.extend(list(w*(s.p(a, j, offa)-s.p(b, k, off))/4))
    def dir(s, a, j, v, to, w=1.):
        to = jnp.array(to, float); to = to/jnp.linalg.norm(to); s.r.extend(list(w*2*(s.ax(a, j, v)-to)))
    def palm(s, a, side, b, k, off=(0, 0, 0), w=1.):
        """Rest the palm on a point of (b, k) with the palm facing it."""
        t = s.p(b, k, off); m = s.p(a, side+"Mid"); s.r.extend(list(.55*w*(m-t)/4))
        # toward the middle of the body part: limbs are long, so stay level with the contact point
        axis = (0, 0, off[2]) if any(x in k for x in ("Thigh", "Arm", "Calf", "Fore")) else (0, 2, 6) if k == "Head" else (0, 0, off[2]*.5)
        c = s.p(b, k, axis); d = c-t; n = d/(jnp.linalg.norm(d)+1e-6)
        s.r.extend(list(.8*w*(s.ax(a, side+"Hand", (0, -1, 0))-n)))

UP, FWD = (0, 0, 1), (0, 1, 0)

# ---- poses -----------------------------------------------------------------
def spoon(c):
    """Both on their left side facing +X; actor 0 behind, actor 1 in front."""
    c.pos(1, "Com", (0, 0, None), 2); c.pos(0, "Com", (-19, -3, None), 1.5)
    for a in (0, 1):
        c.dir(a, "Pelvis", FWD, (1, 0, 0), 1.2); c.dir(a, "Spine2", FWD, (1, 0, -.12 if a else -.3), 1)
    c.dir(1, "Spine2", UP, (.12, 1, -.03), 1.6); c.dir(0, "Spine2", UP, (.1, 1, 0), 1.6)
    # Knees drawn up and nested
    for s, dz, fz in (("L", 7, 4), ("R", 18, 12)):
        c.pos(1, s+"Calf", (21, -28, dz-1), 1); c.pos(1, s+"Foot", (4 if s == "L" else 8, -55, fz), 1)
        c.pos(0, s+"Calf", (4, -33, dz-1), 1); c.pos(0, s+"Foot", (-14 if s == "L" else -10, -60, fz), 1)
    # Little spoon: hands tucked beside the cheek
    c.pos(1, "LHand", (17, 43, 2.5), 1); c.pos(1, "RHand", (21, 34, 6), 1)
    c.dir(1, "LHand", UP, (-.1, 1, .1), .7); c.dir(1, "RHand", UP, (-.2, 1, -.1), .7)
    c.dir(1, "LHand", (0, -1, 0), (-.2, 0, 1), .5); c.dir(1, "RHand", (0, -1, 0), (-.3, 0, -1), .5)
    c.pos(1, "Head", (3, None, 9), 1.6); c.pos(0, "Head", (-17, None, 11), 1.3); c.dir(1, "Head", UP, (.25, 1, -.02), .8)
    c.dir(1, "Head", FWD, (1, -.2, -.05), .8)
    # Big spoon: top arm over the waist and hand in front of the ribs
    c.pos(0, "RFore", (-1, 17, 25), .6); c.palm(0, "R", 1, "Spine1", (0, 9.5, 2), 1.5)
    c.pos(0, "LFore", (-4, 52, 4), .9); c.pos(0, "LHand", (14, 62, 4), .7); c.dir(0, "LHand", UP, (1, .5, 0), .5)
    # Face nestled against the back of the head, slightly above
    c.meet(0, "Head", 1, "Head", off=(3, -11, 4), offa=(0, 9, 3), w=1); c.dir(0, "Head", FWD, (1, .1, -.22), .8)

def bed_cuddle(c):
    """Actor 0 on their back; actor 1 draped over their left side (+X)."""
    c.pos(0, "Com", (0, 0, None), 2); c.dir(0, "Pelvis", FWD, (.05, 0, 1), 2); c.dir(0, "Spine2", FWD, (.12, -.1, 1), 1.2)
    c.dir(0, "Spine2", UP, (0, 1, .05), 1)
    c.pos(0, "LCalf", (9, -35, 7), .8); c.pos(0, "RCalf", (-11, -35, 7), .8); c.pos(0, "LFoot", (10, -63, 4.5), .8); c.pos(0, "RFoot", (-15, -62, 4.5), .8)
    c.pos(1, "Com", (22, 2, None), .8); c.dir(1, "Pelvis", FWD, (-1, 0, -.35), 1); c.dir(1, "Spine2", FWD, (-.8, 0, -.65), 1)
    c.dir(1, "Spine2", UP, (-.28, 1, .05), .8)
    # Head on the shoulder, turned in towards the neck
    c.pos(1, "Head", (13, 45, None), .6); c.dir(1, "Head", FWD, (-.8, .25, .1), 1)
    c.dir(0, "Head", FWD, (.45, -.1, 1), 1)
    c.meet(1, "Head", 0, "Head", off=(-6.5, 8.5, 3), offa=(0, 9.5, 5), w=.7)
    # Top (left) leg bent over the hips, lower leg stretched out
    c.pos(1, "LCalf", (-7, -16, 24), 1.2); c.pos(1, "LFoot", (-2, -45, 11), 1.2); c.pos(1, "RCalf", (22, -33, 6), .9); c.pos(1, "RFoot", (23, -62, 4.5), .9)
    # Top arm up around the neck, hand by the hair; lower arm tucked in between
    c.pos(1, "LHand", (-9, 52, 15), 1); c.pos(1, "LFore", (-8, 30, 26), .5); c.dir(1, "LHand", (0, -1, 0), (.8, 0, -.5), .5)
    c.pos(1, "RHand", (21, 29, 4), .6); c.pos(1, "RFore", (29, 20, 4), .6)
    # Arm around the back with the hand on the waist, other hand resting above the draped knee
    c.palm(0, "L", 1, "Spine1", (5, -9.5, -2), 1.2); c.pos(0, "LFore", (27, 28, 4), .5)
    c.palm(0, "R", 1, "LThigh", (0, 7.5, 22), 1.1)

def couch_cuddle(c):
    """Actor 0 propped against an armrest; actor 1 curled on their chest, nose to nose."""
    c.pos(0, "Com", (0, 0, 10.5), 2); c.dir(0, "Spine2", UP, (.06, .76, .65), 2); c.dir(0, "Spine2", FWD, (.15, -.65, .76), 1.5)
    c.pos(0, "LCalf", (7, -34, 9), .9); c.pos(0, "RCalf", (-10, -33, 14), .9); c.pos(0, "LFoot", (8, -62, 4.5), .9); c.pos(0, "RFoot", (-12, -59, 4.5), .9)
    c.pos(1, "Com", (20, 0, None), .8); c.dir(1, "Pelvis", FWD, (-1, .25, -.2), .9); c.dir(1, "Spine2", FWD, (-.85, .2, -.5), .9)
    c.dir(1, "Spine2", UP, (-.25, .8, .55), .8)
    # Noses almost touching
    c.meet(1, "Head", 0, "Head", off=(-2.2, 12.5, 4), offa=(-1, 11, 4), w=1.3)
    c.dir(0, "Head", FWD, (.62, -.45, .5), .9); c.dir(1, "Head", FWD, (-.72, .55, -.1), .9)
    # Top leg hooked across the thighs
    c.pos(1, "LCalf", (-8, -19, 25), 1.1); c.pos(1, "LFoot", (-4, -48, 13), 1.1); c.pos(1, "RCalf", (20, -32, 7), .9); c.pos(1, "RFoot", (21, -60, 5), .8)
    c.palm(1, "L", 0, "Spine2", (5, 9.5, 8), 1); c.pos(1, "RHand", (23, 24, 9), .5); c.pos(1, "RFore", (31, 14, 8), .5)
    # Both arms closed around the partner's back and waist
    c.palm(0, "L", 1, "Spine2", (0, -9.5, 2), 1); c.palm(0, "R", 1, "Spine1", (-8.5, 1, -2), 1.1)

def fireside(c):
    """Seated on the ground: actor 1 leans back against actor 0's chest, arms wrapped round."""
    c.pos(0, "Com", (0, -21, 10), 2); c.pos(1, "Com", (0, 0, 10), 2)
    c.dir(0, "Spine2", UP, (0, .02, 1), 1.5); c.dir(0, "Spine2", FWD, (0, 1, 0), 1.5)
    c.dir(1, "Spine2", UP, (.05, -.32, 1), 1.5); c.dir(1, "Spine2", FWD, (.1, 1, .2), 1.2)
    for s, m in (("L", -1), ("R", 1)):
        c.pos(0, s+"Calf", (m*23, 6, 25), 1); c.pos(0, s+"Foot", (m*21, 27, 6), 1); c.dir(0, s+"Foot", UP, (m*.2, 1, -.5), .5)
        c.pos(1, s+"Calf", (m*6.5+2, 26, 27), 1); c.pos(1, s+"Foot", (m*6, 40, 6), 1); c.dir(1, s+"Foot", UP, (m*.1, 1, -.5), .5)
    c.palm(0, "R", 1, "Spine", (-4, 10, 3), 1.8); c.palm(0, "L", 1, "Spine1", (3, 10, 1), 1.8)
    c.meet(1, "RMid", 0, "RHand", off=(0, 4.5, 3), w=.8); c.meet(1, "LMid", 0, "LHand", off=(0, 4.5, 3), w=.8)
    # Cheek to temple
    c.pos(1, "Head", (4, None, None), .6); c.pos(0, "Head", (-4, None, None), .6)
    c.dir(1, "Head", UP, (-.28, -.15, 1), .8); c.dir(0, "Head", UP, (.25, .25, 1), .8); c.dir(0, "Head", FWD, (.2, 1, -.35), .8)

def face_to_face(c):
    """Both on their sides, foreheads together. Actor 0 on their left side facing +X, actor 1 facing -X."""
    c.pos(0, "Com", (-15, 0, None), 1.5); c.pos(1, "Com", (17, -1, None), 1.5)
    c.dir(0, "Pelvis", FWD, (1, 0, 0), 1.2); c.dir(1, "Pelvis", FWD, (-1, 0, 0), 1.2)
    c.dir(0, "Spine2", FWD, (1, 0, -.1), 1); c.dir(1, "Spine2", FWD, (-1, 0, -.1), 1)
    c.dir(0, "Spine2", UP, (.08, 1, 0), 1); c.dir(1, "Spine2", UP, (-.08, 1, 0), 1)
    c.meet(0, "Head", 1, "Head", off=(0, 10.5, 7), offa=(0, 10.5, 7), w=1.2)
    c.dir(0, "Head", FWD, (1, -.25, -.05), .8); c.dir(1, "Head", FWD, (-1, -.25, -.05), .8)
    # Knees bent and overlapping: each person's top leg rests a little lower than their bottom knee
    c.pos(0, "LCalf", (2, -32, 6), .8); c.pos(0, "RCalf", (4, -29, 18), .8); c.pos(0, "LFoot", (-16, -56, 4), .8); c.pos(0, "RFoot", (-12, -56, 12), .8)
    c.pos(1, "RCalf", (16, -36, 6), .8); c.pos(1, "LCalf", (15, -34, 18), .8); c.pos(1, "RFoot", (27, -62, 4), .8); c.pos(1, "LFoot", (26, -61, 12), .8)
    # His top arm over the back; hands between them
    c.palm(0, "R", 1, "Spine2", (2, -9.5, 2), 1.1)
    c.pos(0, "LHand", (-1, 27, 4), .8); c.pos(1, "LFore", (8, 16, 24), .5); c.pos(1, "RHand", (4, 27, 5), .8); c.pos(0, "LFore", (-3, 12, 4), .5); c.pos(1, "RFore", (9, 14, 4), .5)
    c.palm(1, "L", 0, "Spine1", (8.5, 2, 2), 1.2)

def heartbeat(c):
    """Actor 0 on their back; actor 1 lies lower down with an ear on their chest and a hand over the heart."""
    c.pos(0, "Com", (0, 0, None), 2); c.dir(0, "Pelvis", FWD, (0, 0, 1), 2); c.dir(0, "Spine2", FWD, (.05, -.12, 1), 1.2); c.dir(0, "Spine2", UP, (0, 1, .1), 1)
    c.pos(0, "LCalf", (8, -35, 7), .8); c.pos(0, "RCalf", (-9, -33, 13), .8); c.pos(0, "LFoot", (9, -63, 4.5), .8); c.pos(0, "RFoot", (-13, -59, 4.5), .8)
    c.pos(1, "Com", (27, -16, None), 1); c.dir(1, "Pelvis", FWD, (-1, 0, -.35), 1); c.dir(1, "Spine2", FWD, (-.75, .1, -.65), 1); c.dir(1, "Spine2", UP, (-.4, 1, .2), .9)
    # Cheek down on the chest, looking up toward the face
    c.meet(1, "Head", 0, "Spine2", off=(-4, 17.5, 8), offa=(0, 3, 4), w=1.2); c.dir(1, "Head", FWD, (-.55, .55, -.25), .8)
    c.palm(1, "L", 0, "Spine2", (5, 9.5, 2), 1); c.pos(1, "RHand", (22, 12, 4), .5); c.pos(1, "RFore", (30, 4, 4), .5)
    c.pos(1, "LCalf", (10, -43, 20), .9); c.pos(1, "LFoot", (13, -72, 11), .9); c.pos(1, "RCalf", (26, -52, 6), .8); c.pos(1, "RFoot", (27, -80, 4.5), .8)
    # One hand on the partner's back, the other resting on the hand over the heart
    c.palm(0, "L", 1, "Spine2", (2, -9.5, 2), 1.1); c.meet(0, "RMid", 1, "LHand", off=(0, 4.5, 3), w=.9)
    c.dir(0, "Head", FWD, (.35, -.45, 1), .9)

def lap_rest(c):
    """Actor 0 sits with legs out; actor 1 lies on their side with their head in the lap."""
    c.pos(0, "Com", (0, 0, 10.5), 2); c.dir(0, "Spine2", UP, (.05, -.08, 1), 1.5); c.dir(0, "Spine2", FWD, (.15, 1, 0), 1.5)
    for s, m in (("L", -1), ("R", 1)):
        c.pos(0, s+"Calf", (m*9, 34, 9), 1); c.pos(0, s+"Foot", (m*9, 62, 5), 1)
    # Lying across +X with the head on the near thigh, facing the same way as the feet (+Y)
    c.dir(1, "Pelvis", FWD, (.1, 1, .1), 1); c.dir(1, "Spine2", FWD, (0, 1, .15), 1); c.dir(1, "Spine2", UP, (-1, 0, .12), 1)
    c.pos(1, "Com", (64, 13, None), 1); c.meet(1, "Head", 0, "RThigh", off=(0, 15, 14), offa=(0, 2, 4), w=1.2)
    c.dir(1, "Head", FWD, (.1, 1, .25), 1); c.dir(1, "Head", UP, (-1, 0, .1), .8)
    for s, z, f in (("L", 18, 12), ("R", 6, 4)):
        c.pos(1, s+"Calf", (88, 38, z), .9); c.pos(1, s+"Foot", (112, 22, f), .9)
    c.pos(1, "RHand", (22, 32, 12), .6); c.palm(1, "L", 0, "RThigh", (0, 7.5, 30), 1.1); c.pos(1, "LFore", (36, 27, 15), .8)
    # One hand in the hair, the other on the shoulder
    c.palm(0, "L", 1, "Head", (-3, 0, 13), 1); c.palm(0, "R", 1, "LArm", (-1, 2, 9), 1)
    c.dir(0, "Head", FWD, (.45, .6, -.65), 1)

def standing_hug(c):
    """Standing embrace, actor 1's head tucked against the shoulder."""
    c.pos(0, "Com", (0, 0, 68.2), 2); c.pos(1, "Com", (1, 23.5, 67.8), 1.6)
    c.dir(0, "Pelvis", FWD, (0, 1, 0), 1.2); c.dir(1, "Pelvis", FWD, (0, -1, 0), 1.2)
    c.dir(0, "Spine2", UP, (.02, .08, 1), 1.2); c.dir(1, "Spine2", UP, (-.03, -.12, 1), 1.2)
    for a, y, d in ((0, -1, 1), (1, 24.5, -1)):
        for s, m in (("L", -d), ("R", d)):
            x = m*(9.5 if a == 0 else 6.5)+(0 if a == 0 else 1)
            c.pos(a, s+"Foot", (x, y-4*d, 6.1), 1.6); c.pos(a, s+"Toe", (x+m*1.5, y+4*d, None), 1)
            c.pos(a, s+"Toe", (None, None, 2.6), 1.6); c.dir(a, s+"Toe", (0, 1, 0), UP, .8)
    c.pos(1, "Head", (8, None, None), .8); c.dir(1, "Head", FWD, (-.9, -.5, -.1), .9); c.dir(1, "Head", UP, (.1, -.25, 1), .5)
    c.dir(0, "Head", FWD, (.35, 1, -.4), .8); c.dir(0, "Head", UP, (.15, .3, 1), .5)
    c.palm(0, "L", 1, "Spine2", (-2, -9.5, 6), 1.1); c.palm(0, "R", 1, "Spine1", (1, -9.5, 0), 1.1)
    c.palm(1, "R", 0, "Spine1", (2, -9.5, 4), 1); c.palm(1, "L", 0, "Spine2", (-2, -9.5, 2), 1)

def comfort(c):
    """Actor 1 propped on pillows; actor 0 curled against them, head on their chest, hair being stroked."""
    c.pos(1, "Com", (0, 0, 10.5), 2); c.dir(1, "Spine2", UP, (.04, .76, .65), 2); c.dir(1, "Spine2", FWD, (.15, -.65, .76), 1.5)
    c.pos(1, "LCalf", (5, -34, 9), .9); c.pos(1, "RCalf", (-12, -31, 18), .9); c.pos(1, "LFoot", (6, -62, 4.5), .9); c.pos(1, "RFoot", (-13, -54, 4.5), .9)
    c.pos(0, "Com", (26, -18, None), 1); c.dir(0, "Pelvis", FWD, (-1, .1, -.3), 1); c.dir(0, "Spine2", FWD, (-.8, .15, -.55), 1); c.dir(0, "Spine2", UP, (-.35, .85, .45), .9)
    c.meet(0, "Head", 1, "Spine2", off=(-4, 17.5, 11), offa=(0, 3, 4), w=1.2); c.dir(0, "Head", FWD, (-.85, -.2, -.3), .8)
    # Arm round the waist, knee drawn up
    c.palm(0, "L", 1, "Spine", (5, 9.5, 3), 1.5); c.pos(0, "LFore", (14, 6, 24), .4); c.pos(0, "RHand", (23, 14, 8), .5); c.pos(0, "RFore", (33, 2, 6), .5)
    c.pos(0, "LCalf", (16, -47, 20), .8); c.pos(0, "LFoot", (22, -75, 12), .8); c.pos(0, "RCalf", (24, -54, 6), .8); c.pos(0, "RFoot", (30, -82, 4.5), .8)
    c.palm(1, "R", 0, "Head", (3, -1, 13), 1.1); c.palm(1, "L", 0, "Spine2", (2, -9.5, 3), 1)
    c.dir(1, "Head", FWD, (.4, -.75, .1), 1)

def lap_sit(c):
    """Actor 0 sits leaning back a little; actor 1 sits sideways across their lap, nose to nose."""
    c.pos(0, "Com", (0, 0, 10.5), 2); c.dir(0, "Spine2", UP, (0, -.2, 1), 1.5); c.dir(0, "Spine2", FWD, (.1, 1, .15), 1.5)
    for s, m in (("L", -1), ("R", 1)):
        c.pos(0, s+"Calf", (m*8, 33, 14), 1); c.pos(0, s+"Foot", (m*9, 58, 5), 1)
    c.pos(1, "Com", (-1, 19, None), 1.2); c.dir(1, "Pelvis", FWD, (1, -.15, .1), 1.2); c.dir(1, "Spine2", FWD, (.85, -.55, 0), 1); c.dir(1, "Spine2", UP, (0, -.15, 1), 1.2)
    for s, y in (("L", 24), ("R", 13)):
        c.pos(1, s+"Calf", (32, y, 31), 1); c.pos(1, s+"Foot", (41, y+4, 5), 1)
    # Her face above his, noses close
    c.meet(1, "Head", 0, "Head", off=(0, 12.5, 7), offa=(0, 11, 2), w=1.2)
    c.dir(1, "Head", FWD, (-.1, -1, -.4), .9); c.dir(0, "Head", FWD, (.05, 1, .35), .9)
    # Arm round the neck, other hand on his chest; his hands on her back and her knee
    c.palm(1, "R", 0, "Spine2", (-6, -8.5, 14), .9); c.palm(1, "L", 0, "Spine2", (5, 9.5, 7), .9)
    c.palm(0, "L", 1, "Spine1", (1, -9.5, 2), 1.1); c.palm(0, "R", 1, "RThigh", (0, 7.5, 24), 1)

SEAT = 34.0  # height of a vanilla chair or bench seat; the plugin lines this up with the real one
def lap_seat(c):
    """Actor 0 sits on a chair or bench with feet on the floor; actor 1 sits sideways in their lap."""
    z = SEAT
    c.pos(0, "Com", (0, 0, z+10), 2.5); c.dir(0, "Pelvis", FWD, (0, 1, .1), 1.2); c.dir(0, "Spine2", UP, (0, -.14, 1), 1.5); c.dir(0, "Spine2", FWD, (.1, 1, .1), 1.5)
    for s, m in (("L", -1), ("R", 1)):
        c.pos(0, s+"Calf", (m*9, 35, z+6), 1.2); c.pos(0, s+"Foot", (m*9.5, 37, 6.1), 1.4); c.pos(0, s+"Toe", (m*11, 46, 2.3), 1)
    c.pos(1, "Com", (-2, 20, None), 1.2); c.dir(1, "Pelvis", FWD, (1, -.15, .1), 1.2); c.dir(1, "Spine2", FWD, (.85, -.5, 0), 1); c.dir(1, "Spine2", UP, (.02, -.2, 1), 1.2)
    for s, y in (("L", 27), ("R", 16)):
        c.pos(1, s+"Calf", (32, y, z+20), 1); c.pos(1, s+"Foot", (37, y+2, z-16), .9); c.dir(1, s+"Foot", UP, (.9, .1, -.5), .4)
    c.meet(1, "Head", 0, "Head", off=(1, 12.5, 6), offa=(0, 11, 2), w=1.1); c.dir(1, "Head", FWD, (-.1, -1, -.35), .9); c.dir(0, "Head", FWD, (.05, 1, .3), .9)
    c.palm(1, "R", 0, "Spine2", (-6, -8.5, 14), .9); c.palm(1, "L", 0, "Spine2", (5, 9.5, 7), .9)
    c.palm(0, "L", 1, "Spine1", (1, -9.5, 2), 1.1); c.palm(0, "R", 1, "RThigh", (0, 7.5, 24), 1)

def cradled(c):
    """Actor 0 sits back on a couch; actor 1 lies back across them, held in both arms, looking up."""
    c.pos(0, "Com", (0, 0, 10.5), 2); c.dir(0, "Spine2", UP, (-.05, -.12, 1), 1.4); c.dir(0, "Spine2", FWD, (.15, 1, .1), 1.3)
    c.pos(0, "LCalf", (-17, 32, 16), .9); c.pos(0, "LFoot", (-16, 50, 4.5), .9); c.pos(0, "RCalf", (10, 35, 8), .9); c.pos(0, "RFoot", (11, 63, 4.5), .9)
    c.pos(1, "Com", (32, 15, None), 1); c.dir(1, "Pelvis", FWD, (.35, .25, 1), 1); c.dir(1, "Spine2", UP, (-.8, -.1, .6), 1.2); c.dir(1, "Spine2", FWD, (.5, .35, .75), 1)
    c.pos(1, "LCalf", (58, 27, 34), .9); c.pos(1, "LFoot", (75, 29, 5), .9); c.pos(1, "RCalf", (64, 12, 12), .9); c.pos(1, "RFoot", (92, 16, 4.5), .9)
    # Looking up at each other
    c.meet(1, "Head", 0, "Head", off=(0, 12.5, 1), offa=(0, 11, 6), w=1); c.dir(0, "Head", FWD, (-.1, .75, -.65), 1); c.dir(1, "Head", FWD, (.2, -.55, .75), 1)
    # Left arm behind the shoulders, right arm across the waist with hands together
    c.palm(0, "L", 1, "LArm", (-2, 4.5, 8), 1); c.palm(0, "R", 1, "Spine1", (-2, 9.5, -2), 1.1)
    c.meet(1, "LMid", 0, "RHand", off=(0, 4.5, 3), w=.9); c.palm(1, "R", 0, "Spine1", (9, 3, 2), .8)

def breathe(actor, period, phase, deg=1.3):
    """Chest rises; neck gives half back so the head does not bob."""
    return [dict(actor=actor, bone=SHORT["Spine2"], axis=[1, 0, 0], degrees=deg, period=period, phase=phase),
            dict(actor=actor, bone=SHORT["Neck"], axis=[1, 0, 0], degrees=-deg*.7, period=period, phase=phase)]
def sway(actor, bone, axis, deg, period, phase=0, curve="sine"):
    return dict(actor=actor, bone=SHORT[bone], axis=list(axis), degrees=deg, period=period, phase=phase, curve=curve)

LY = (0, 1, 0)  # heads along +Y
POSES = {
    "couch_spoon": dict(start=[(0, "RArm", (-.9, 0, 0)), (1, "RArm", (-.7, 0, 0)), (1, "RFore", (-1.2, 0, 0)), (1, "LFore", (-1.2, 0, 0))], touch=[("torso", "torso", 1.2), ("hip", "hip", 1.), ("head", "head", .8)], fn=spoon, name="Spooning, asleep", surface="lying",
        note="Both on their side; the first person holds the second from behind.",
        roles=["Big spoon", "Little spoon"], eyes=[1, 1],
        base=[facing((1, 0, 0), LY)]*2, com=[(-19, -3, 11), (0, 0, 11)],
        motion=breathe(0, 4.6, 0) + breathe(1, 4.6, .12, 1.1) + [sway(0, "RFore", (1, 0, 0), 1.0, 9.2, .3)]),
    "bed_cuddle": dict(touch=[("torso", "torso", 1.2), ("torso", "head", .8)], fn=bed_cuddle, name="Bed cuddle, leg over", surface="lying",
        note="First person on their back, second person draped over them with their head on the shoulder.",
        roles=["On their back", "Draped over"], eyes=[1, 1],
        base=[facing((0, 0, 1), LY), facing((-1, 0, -.45), LY)], com=[(0, 0, 11), (22, 2, 12)],
        motion=breathe(0, 5.0, 0) + breathe(1, 5.0, .1, 1.0) + [sway(1, "LHand", (1, 0, 0), 6, 3.4, 0), sway(0, "LFore", (1, 0, 0), 1.5, 5.0, .2)]),
    "couch_cuddle": dict(touch=[("torso", "torso", 1.2)], fn=couch_cuddle, upright=(0, 0), name="Couch cuddle, nose to nose", surface="lying",
        note="First person propped up (best against an armrest or headboard), second person curled on their chest.",
        roles=["Propped up", "Curled in"], eyes=[.75, 1],
        base=[facing((0, -.35, .9), (0, .9, .35)), facing((-1, .2, -.3), (-.1, .9, .3))], com=[(0, 0, 11), (20, 0, 13)],
        motion=breathe(0, 4.2, 0) + breathe(1, 4.2, .15, 1.0) + [sway(1, "Head", (0, 0, 1), 3.5, 7.0, 0, "pulse"), sway(0, "RFore", (1, 0, 0), 2.5, 3.6, 0)]),
    "fireside": dict(start=[(0, "LArm", (-.9, 0, 0)), (0, "RArm", (-.9, 0, 0)), (0, "LFore", (-.9, 0, 0)), (0, "RFore", (-.9, 0, 0))], touch=[("torso", "torso", 1.2), ("head", "head", .8)], fn=fireside, upright=(1, 1), name="Fireside hold", surface="ground",
        note="Sitting on the ground; the second person leans back into the first. Made for campfires.",
        roles=["Holding", "Leaning back"], eyes=[.3, .6],
        base=[facing((0, 1, 0), (0, 0, 1))]*2, com=[(0, -21, 11), (0, 0, 11)],
        motion=breathe(0, 4.4, 0) + breathe(1, 4.4, .1) + [sway(0, "Spine", (0, 1, 0), 1.2, 8.8), sway(1, "Spine", (0, 1, 0), 1.2, 8.8)]),
    "face_to_face": dict(start=[(0, "RArm", (-.9, 0, 0)), (1, "LArm", (-.6, 0, 0))], touch=[("torso", "torso", .8), ("hip", "hip", .5), ("head", "head", 1.)], fn=face_to_face, name="Face to face", surface="lying",
        note="Both on their sides with their foreheads together.",
        roles=["Arm around", "Hand on chest"], eyes=[1, 1],
        base=[facing((1, 0, 0), LY), facing((-1, 0, 0), LY)], com=[(-15, 0, 11), (17, -1, 11)],
        motion=breathe(0, 4.8, 0) + breathe(1, 4.8, .2, 1.0) + [sway(0, "RFore", (1, 0, 0), 2.0, 4.0)]),
    "heartbeat": dict(touch=[("torso", "head", 1.2), ("torso", "torso", 1.)], fn=heartbeat, name="Listening to his heartbeat", surface="lying",
        note="First person on their back; the second rests an ear on their chest, hands together over the heart.",
        roles=["On their back", "Head on chest"], eyes=[0, 1],
        base=[facing((0, 0, 1), LY), facing((-1, 0, -.45), (-.3, 1, 0))], com=[(0, 0, 11), (27, -16, 12)],
        motion=breathe(0, 5.2, 0, 1.0) + breathe(1, 5.2, .1, .8) + [sway(0, "LFore", (1, 0, 0), 2.5, 3.8)]),
    "lap_rest": dict(start=[(1, "LArm", (-1.1, 0, 0)), (1, "LFore", (-.5, 0, 0)), (1, "RArm", (-.9, 0, 0)), (1, "RFore", (-.7, 0, 0))], touch=[("Rthigh", "head", 1.2)], fn=lap_rest, upright=(1, 0), name="Head in his lap", surface="ground",
        note="First person sits; the second lies down with their head in the first's lap while their hair is stroked.",
        roles=["Sitting", "Resting"], eyes=[0, 1],
        base=[facing((0, 1, 0), (0, 0, 1)), facing((0, 1, 0), (-1, 0, 0))], com=[(0, 0, 11), (64, 13, 11)],
        motion=breathe(0, 4.4, 0) + breathe(1, 5.0, .1, 1.0) + [sway(0, "LHand", (1, 0, 0), 7, 3.0)]),
    "standing_hug": dict(touch=[("torso", "torso", 1.2), ("head", "head", .5)], fn=standing_hug, upright=(2, 2), name="Standing embrace", surface="standing",
        note="A long hug on your feet, the second person's head tucked against the first's shoulder.",
        roles=["Holding", "Tucked in"], eyes=[1, 1],
        base=[facing((0, 1, 0), (0, 0, 1)), facing((0, -1, 0), (0, 0, 1))], com=[(0, 0, 68.2), (1, 23.5, 67.8)],
        motion=breathe(0, 4.2, 0) + breathe(1, 4.2, .15) + [sway(0, "RFore", (1, 0, 0), 2.5, 3.6)]),
    "comfort": dict(start=[(0, "LArm", (-.7, 0, 0))], touch=[("head", "torso", 1.2), ("torso", "torso", 1.)], fn=comfort, name="His head on your chest", surface="lying",
        note="You lean back on the pillows; he curls up against you while you stroke his hair.",
        roles=["Resting", "Propped up"], eyes=[1, 0],
        base=[facing((-1, 0, -.35), (-.3, .9, .3)), facing((0, -.35, .9), (0, .9, .35))], com=[(26, -18, 12), (0, 0, 11)],
        motion=breathe(0, 5.0, 0, 1.0) + breathe(1, 5.0, .1, 1.0) + [sway(1, "RHand", (1, 0, 0), 8, 3.2), sway(1, "RFore", (1, 0, 0), 2, 3.2, .1)]),
    "lap_sit": dict(touch=[("torso", "torso", .8)], fn=lap_sit, upright=(1, 1), name="In his lap, nose to nose", surface="ground",
        note="He sits back; you sit sideways across his lap with an arm around his neck. Good by a fire or on a bed.",
        roles=["Sitting", "Across the lap"], eyes=[0, 0],
        base=[facing((0, 1, 0), (0, 0, 1)), facing((1, -.2, 0), (0, 0, 1))], com=[(0, 0, 11), (0, 19, 27)],
        motion=breathe(0, 4.4, 0) + breathe(1, 4.4, .15, 1.0) + [sway(1, "Head", (0, 0, 1), 3.0, 7.5, 0, "pulse"), sway(0, "LFore", (1, 0, 0), 2.0, 3.8)]),
    "lap_seat": dict(touch=[("torso", "torso", .8)], fn=lap_seat, upright=(1, 1), free=((), ("Lfoot", "Rfoot")), seat=(SEAT, 16.), name="Is there room for me?", surface="seat",
        note="He is already sitting on a chair or bench; you settle sideways into his lap with an arm around his neck.",
        roles=["Sitting", "In the lap"], eyes=[0, 0],
        base=[facing((0, 1, 0), (0, 0, 1)), facing((1, -.2, 0), (0, 0, 1))], com=[(0, 0, SEAT+10), (-2, 20, SEAT+26)],
        motion=breathe(0, 4.4, 0) + breathe(1, 4.4, .15, 1.0) + [sway(1, "Head", (0, 0, 1), 3.0, 7.5, 0, "pulse"), sway(0, "LFore", (1, 0, 0), 2.0, 3.8)]),
    "cradled": dict(touch=[("torso", "torso", .8), ("Larm", "head", .6)], fn=cradled, upright=(1, 0), name="Cradled on the couch", surface="lying",
        note="He sits back on a couch or against a headboard; you lie back across him, held in both arms.",
        roles=["Holding", "Cradled"], eyes=[0, 0],
        base=[facing((0, 1, 0), (0, 0, 1)), facing((.4, .2, .9), (-.9, 0, .4))], com=[(0, 0, 11), (32, 15, 12)],
        motion=breathe(0, 4.6, 0) + breathe(1, 4.6, .1, 1.1) + [sway(0, "Head", (1, 0, 0), 2.5, 8.0, 0, "pulse")]),
}

def solve(p, give=.7, seeds=2):
    base = p["base"]; pairs_r = SR[0][:, None]+SR[1][None]; floor = p.get("floor", 0.)
    upright = p.get("upright", (0, 0)); free = p.get("free", ((), ()))
    def members(a, q):
        if q.endswith("fingers"): return np.array([i for i, x in enumerate(SP[a]) if x == q[0]+"hand" and "Finger" in BODY[a][i]["bone"]])
        return np.array([i for i, x in enumerate(SP[a]) if x == q and "Finger" not in BODY[a][i]["bone"]])
    groups = [[(q, members(a, q)) for q in ["Lfoot", "Rfoot", "Lhand", "Rhand", "Lfingers", "Rfingers", "Lfore", "Rfore"]+([] if upright[a] else ["head", "torso"])+([] if upright[a] == 2 else ["hip"])
               if q not in free[a]] for a in (0, 1)]
    touch = [(members(0, q), members(1, r), w) for q, r, w in p.get("touch", ())]; soft = p.get("soft", 1.3 if p["surface"] == "lying" else .5)
    def closeness(S):
        """Bodies that should be pressed together: the nearest few points of each pair."""
        out = []
        for i, k, w in touch:
            d = (jnp.sqrt(jnp.sum((S[0][i][:, None]-S[1][k][None])**2, -1)+1e-6)-pairs_r[i][:, k]).ravel()
            out.append(w*jnp.maximum(-jax.lax.top_k(-d, 3)[0], 0))
        return jnp.concatenate(out) if out else jnp.zeros(1)
    weight = dict(head=.5, torso=.7, hip=1.)
    def gaps(S):
        """How far each body part is from the nearest thing that could hold it up."""
        D = jnp.sqrt(jnp.sum((S[0][:, None]-S[1][None])**2, -1)+1e-6)-pairs_r; out = []
        for a in (0, 1):
            near = jnp.min(D, 1-a); ground = S[a][:, 2]-SR[a]-floor; i, k, _ = SELF[a]; g = jnp.minimum(near, ground)
            own = jnp.sqrt(jnp.sum((S[a][i]-S[a][k])**2, -1)+1e-6)-SR[a][i]-SR[a][k]; n = len(SP[a])
            own = jnp.minimum(jnp.full(n, 99.).at[i].min(own), jnp.full(n, 99.).at[k].min(own))
            for q, idx in groups[a]: out.append((a, q, jnp.min(g[idx]) if q in ("head", "torso", "hip") or "foot" in q else jnp.min(jnp.minimum(g, own)[idx])))
        return out
    def res(x, cw):
        xs = x.reshape(2, ND); A = [fk(xs[a], base[a]) for a in (0, 1)]; c = Ctx(A); p["fn"](c)
        out = [jnp.stack(c.r)]
        pen = jnp.maximum(pairs_r-give-jnp.sqrt(jnp.sum((c.S[0][:, None]-c.S[1][None])**2, -1)+1e-6), 0)
        out += [cw*.6*jnp.max(pen, 1), cw*.6*jnp.max(pen, 0)]
        for a in (0, 1):
            d = xs[a, 6:].reshape(-1, 3); s = c.S[a]
            out.append((REG[:, None]*d).ravel()); out.append(8*(jnp.maximum(d-HI, 0)+jnp.maximum(LO-d, 0)).ravel())
            out.append(cw*.7*jnp.maximum(floor+SR[a]-soft-s[:, 2], 0))
            if "seat" in p:  # a chair under the first person: keep everyone out of it
                top, edge = p["seat"]; inside = jnp.minimum(top+SR[a]-.8-s[:, 2], edge+SR[a]-s[:, 1]); out.append(cw*.6*jnp.maximum(inside, 0)*(abs(s[:, 0]) < 20))
            i, k, rest = SELF[a]; pp = jnp.maximum(SR[a][i]+SR[a][k]-jnp.maximum(rest, give)-jnp.sqrt(jnp.sum((s[i]-s[k])**2, -1)+1e-6), 0)
            out.append(cw*.5*jnp.zeros(len(SP[a])).at[i].max(pp))
        out.append(jnp.stack([jnp.minimum(cw, 1.5)*.6*weight.get(q, 1.)*jnp.maximum(g, 0)/(1+.05*jnp.maximum(g, 0)) for _, q, g in gaps(c.S)]))
        out.append(jnp.minimum(cw, 1.5)*.5*closeness(c.S))
        return jnp.concatenate(out)
    f = jax.jit(res); g = jax.jit(jax.jacfwd(res)); best = None
    for seed in range(seeds):
        rng = np.random.default_rng(seed); x = np.zeros((2, ND))
        for a in (0, 1): x[a, :3] = p["com"][a]; x[a, 6:] = rng.normal(0, .12*(seed > 0), ND-6)
        for a, j, v in p.get("start", ()): k = 6+3*DOFN.index(j); x[a, k:k+3] += v
        x = x.ravel()
        for cw in (.15, .5, 1.5, 3.):
            s = least_squares(lambda v: np.asarray(f(v, cw)), x, lambda v: np.asarray(g(v, cw)), max_nfev=60, method="trf"); x = s.x
        if best is None or s.cost < best[0]: best = (s.cost, x)
    xs = best[1].reshape(2, ND); A = [tuple(map(np.asarray, fk(xs[a], base[a]))) for a in (0, 1)]
    S = [np.asarray(spheres(q, a)) for a, q in enumerate(A)]
    ov = pairs_r-np.linalg.norm(S[0][:, None]-S[1][None], axis=-1); i, k = np.unravel_index(ov.argmax(), ov.shape)
    d = xs[:, 6:].reshape(2, -1, 3); viol = np.maximum(np.maximum(d-HI, LO-d), 0); w = np.unravel_index(viol.argmax(), viol.shape)
    own = []
    for a in (0, 1): i_, k_, rest = SELF[a]; o = SR[a][i_]+SR[a][k_]-np.maximum(rest, 0)-np.linalg.norm(S[a][i_]-S[a][k_], axis=1); m = o.argmax(); own.append((round(float(o[m]), 1), SP[a][i_[m]], SP[a][k_[m]]))
    stats = dict(cost=round(float(best[0]), 2), overlap=round(float(ov.max()), 1), where=(SP[0][i], SP[1][k]), own=own, strain=(round(float(np.degrees(viol.max())), 1), DOFN[w[1]]),
                 hover=[(a, q, round(float(v), 1)) for a, q, v in gaps([jnp.array(z) for z in S]) if v > 1.2])
    return xs, A, S, stats

def curl_fingers(p, xs, A, S):
    """Close each finger from nearly straight until it touches something; otherwise leave it in a relaxed curve."""
    out = {}
    for a in (0, 1):
        R, P = A[a]; solid = [(S[1-a], SR[1-a])]; keep = np.array([q[1:] not in ("hand", "fore") or q[0] not in "LR" for q in SP[a]]); solid.append((S[a][keep], SR[a][keep]))
        for s in "LR":
            hand = J[s+"Hand"]
            for n in range(1, 5):
                ids = [IDX[f"NPC {s} Finger{n}{k} [{s}F{n}{k}]"] for k in range(3)]; best = None
                for deg in range(-6, 62, 2):
                    pts = []; r, t = R[hand], P[hand]
                    for k, i in enumerate(ids):
                        t = t+r@BIND_T[i]; r = r@BIND_R[i]@np.asarray(rollx(np.radians(deg*(.8, 1., .7)[k]))); ln = np.linalg.norm(BIND_T[ids[k+1]]) if k < 2 else 1.9
                        pts += [t+r@np.array([0, 0, ln*.5]), t+r@np.array([0, 0, ln])]
                    pts = np.array(pts); gap = min([(np.linalg.norm(pts[:, None]-c[None], axis=-1)-q).min()-.75 for c, q in solid]+[pts[:, 2].min()-.75-p.get("floor", 0.)])
                    if gap < -.15: break
                    best = (deg, gap)
                if best is None: deg = -4
                else: deg = best[0] if best[1] < .8 else 16+3*n
                for k, i in enumerate(ids): out[a, i] = np.radians(deg*(.8, 1., .7)[k])
    return out

# ---- export ----------------------------------------------------------------
def quat(R):
    K = np.array([[R[0,0]+R[1,1]+R[2,2], 0, 0, 0], [R[2,1]-R[1,2], R[0,0]-R[1,1]-R[2,2], 0, 0],
                  [R[0,2]-R[2,0], R[1,0]+R[0,1], R[1,1]-R[0,0]-R[2,2], 0], [R[1,0]-R[0,1], R[2,0]+R[0,2], R[2,1]+R[1,2], R[2,2]-R[0,0]-R[1,1]]])
    w, v = np.linalg.eigh(K/3, UPLO="L"); q = v[:, -1]; q = q*(1 if q[0] >= 0 else -1)
    return [round(float(c), 6) for c in q]

def roll(a): return np.asarray(rotvec(np.array([0, 0, a])))
def rollx(a): return np.asarray(rotvec(np.array([a, 0, 0])))

def export(pid, p, xs, fingers):
    actors = []
    for a in (0, 1):
        bones = {}
        d = xs[a, 6:].reshape(-1, 3)
        for i, n in enumerate(NAMES):
            if PARENT[i] < 0: continue
            R = BIND_R[i]
            if i in DIDX: R = R @ np.asarray(rotvec(d[DIDX[i]]))
            m = re.search(r"NPC ([LR]) (Finger([1-4])\d|ForearmTwist(\d)|UpperarmTwist(\d))", n)
            if (a, i) in fingers: R = R @ rollx(fingers[a, i])
            # Spread wrist roll and shoulder roll along the twist bones so sleeves do not pinch.
            # Forearm twist1 sits by the wrist and twist2 by the elbow, both parented to the forearm;
            # upper-arm twist1 sits at the shoulder and carries twist2, whose X axis runs down the limb.
            if m and m[4]: R = roll(d[DIDX[J[m[1]+"Hand"]]][2]*(.65 if m[4] == "1" else .3)) @ R
            if m and m[5]:
                a_ = d[DIDX[J[m[1]+"Arm"]]][2]; R = roll(-.5*a_) @ R if m[5] == "1" else R @ rollx(.3*a_)
            bones[n] = quat(R)
        rot = p["base"][a] @ np.asarray(rotvec(xs[a, 3:6]))
        actors.append(dict(role=p["roles"][a], eyesClosed=p["eyes"][a],
                           root=dict(pos=[round(float(v), 4) for v in xs[a, :3]], rot=quat(rot)), bones=bones))
    OUT.mkdir(parents=True, exist_ok=True)
    doc = dict(schema=1, id=pid, name=p["name"], note=p["note"], surface=p["surface"], actors=actors, motion=p["motion"])
    txt = json.dumps(doc, indent=1)
    txt = re.sub(r"\[\s+([-\d.e,\s]+?)\s+\]", lambda m: "["+re.sub(r"\s+", " ", m[1])+"]", txt)
    (OUT/f"{pid}.json").write_text(txt+"\n")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--seeds", type=int, default=2)
    o = ap.parse_args()
    for pid, p in POSES.items():
        if o.only and pid not in o.only.split(","): continue
        xs, A, S, st = solve(p, seeds=o.seeds); print(pid, st, flush=True); export(pid, p, xs, curl_fingers(p, xs, A, S))
