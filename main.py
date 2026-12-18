#!/usr/bin/env python3
"""Sofa Fluff Denial: a golden retriever poses as a museum exhibit.

Stdlib-only rasterizer (zlib+struct PNG). No text in the image:
the joke is staging -- velvet rope, plaque, spotlight, wrecked sofa.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))

INK    = C("#2b1d16")
WALL_T = C("#14424a"); WALL_B = C("#0e2f38")
FLOOR  = C("#8a5a34"); FLOOR_D = C("#6e4525")
SOFA   = C("#8e3346"); SOFA_D = C("#6d2436"); SOFA_L = C("#a8485c")
GOLD   = C("#e8a83e"); GOLD_D = C("#c97f24"); GOLD_L = C("#f7c65c")
CREAM  = C("#fdeecb"); FLUFF = C("#fff8ec"); FLUFF_S = C("#d9e2e8")
BRASS  = C("#d9a441"); BRASS_D = C("#a9761f"); ROPE = C("#b3232e")
PINK   = C("#f28ba8"); BLUSH = C("#f2a18a"); WHITE = C("#ffffff")

def put(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i+1], buf[i+2] = col
        else:
            buf[i]   = int(buf[i]   * (1-a) + col[0] * a)
            buf[i+1] = int(buf[i+1] * (1-a) + col[1] * a)
            buf[i+2] = int(buf[i+2] * (1-a) + col[2] * a)

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy-ext), int(cy+ext+1)):
        for x in range(int(cx-ext), int(cx+ext+1)):
            dx, dy = x-cx, y-cy
            u = (dx*ca + dy*sa) / rx; v = (-dx*sa + dy*ca) / ry
            d = u*u + v*v
            if d <= 1.0:
                edge = min(1.0, (1.0 - math.sqrt(d)) * min(rx, ry) * 0.9 + 0.5)
                put(x, y, col, a * edge)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i+1])+1)):
                put(x, y, col, a)

def capsule(x1, y1, x2, y2, r, col, a=1.0):
    ext = int(r) + 2
    vx, vy = x2-x1, y2-y1; L2 = vx*vx + vy*vy or 1
    for y in range(int(min(y1, y2))-ext, int(max(y1, y2))+ext+1):
        for x in range(int(min(x1, x2))-ext, int(max(x1, x2))+ext+1):
            t = max(0.0, min(1.0, ((x-x1)*vx + (y-y1)*vy) / L2))
            d = math.hypot(x-(x1+t*vx), y-(y1+t*vy))
            if d <= r:
                put(x, y, col, a * min(1.0, (r-d)*0.9 + 0.5))

def curve(pts, r, col, a=1.0):
    for i in range(len(pts)-1):
        capsule(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], r, col, a)

def bez(p0, p1, p2, n=24):
    out = []
    for i in range(n+1):
        t = i/n
        out.append(((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0],
                    (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]))
    return out

def rrect(x, y, w, h, r, col, a=1.0):
    poly([(x+r, y), (x+w-r, y), (x+w, y+r), (x+w, y+h-r),
          (x+w-r, y+h), (x+r, y+h), (x, y+h-r), (x, y+r)], col, a)
    for cx, cy in [(x+r, y+r), (x+w-r, y+r), (x+w-r, y+h-r), (x+r, y+h-r)]:
        ellipse(cx, cy, r, r, col, a)

def fluff(cx, cy, s, seed=0):
    """One cloud-like tuft: grey-blue shadow puffs, cream puffs on top."""
    puffs = [(-0.55, 0.18, 0.52), (-0.18, -0.22, 0.62), (0.28, -0.28, 0.58),
             (0.62, 0.10, 0.48), (0.05, 0.22, 0.66), (-0.35, 0.34, 0.45),
             (0.42, 0.36, 0.44)]
    for dx, dy, r in puffs:
        ellipse(cx+dx*s, cy+dy*s+0.10*s, r*s, r*s*0.82, FLUFF_S)
    for dx, dy, r in puffs:
        ellipse(cx+dx*s, cy+dy*s, r*s*0.92, r*s*0.74, FLUFF)
    ellipse(cx-0.1*s, cy-0.34*s, 0.34*s, 0.20*s, WHITE, 0.85)

def spring(cx, cy, w=26, h=74, col=BRASS_D):
    pts = []
    for i in range(41):
        t = i/40
        pts.append((cx + math.sin(t*math.pi*7)*w*0.5, cy - h/2 + t*h))
    curve(pts, 5, INK); curve(pts, 3, col)

# ---------------------------------------------------------------- scene
def background():
    for y in range(H):
        t = y / H
        col = tuple(int(WALL_T[i]*(1-t) + WALL_B[i]*t) for i in range(3))
        for x in range(W):
            put(x, y, col)
    # gallery wall panelling
    for x in (70, 330, 694, 954):
        capsule(x, 60, x, 742, 3, C("#1d5561"), 0.8)
    capsule(40, 742, 984, 742, 5, C("#1d5561"))
    # spotlight cone
    poly([(430, 0), (594, 0), (880, 800), (144, 800)], C("#ffe9b0"), 0.20)
    poly([(470, 0), (554, 0), (790, 800), (234, 800)], C("#fff3c4"), 0.16)
    ellipse(512, 812, 360, 62, C("#ffe9b0"), 0.28)
    # floor boards
    poly([(0, 760), (W, 760), (W, H), (0, H)], FLOOR)
    for i, y in enumerate(range(792, H, 42)):
        capsule(0, y, W, y, 3, FLOOR_D, 0.75)
    for x in range(-200, W+200, 190):
        capsule(x, 760, x-120, H, 3, FLOOR_D, 0.55)
    for i in range(90):  # grain
        x = (i*173) % W; y = 775 + (i*67) % 235
        capsule(x, y, x+34+(i % 5)*9, y+2, 2, FLOOR_D, 0.35)

def crooked_frame():
    # a gilt portrait of the sofa in happier times, hanging crooked
    cx, cy, w, h, tilt = 168, 205, 190, 150, 0.10
    ca, sa = math.cos(tilt), math.sin(tilt)
    def tr(dx, dy): return (cx+dx*ca-dy*sa, cy+dx*sa+dy*ca)
    poly([tr(-w/2-10, -h/2-10), tr(w/2+10, -h/2-10), tr(w/2+10, h/2+10),
          tr(-w/2-10, h/2+10)], BRASS_D)
    poly([tr(-w/2, -h/2), tr(w/2, -h/2), tr(w/2, h/2), tr(-w/2, h/2)],
         C("#f3e3bd"))
    # the intact sofa in the portrait
    def e(dx, dy, rx, ry, col): 
        px, py = tr(dx, dy); ellipse(px, py, rx, ry, col, rot=tilt)
    e(0, 6, 66, 30, SOFA); e(-58, 26, 20, 30, SOFA_D); e(58, 26, 20, 30, SOFA_D)
    e(-30, 34, 30, 16, SOFA_L); e(30, 34, 30, 16, SOFA_L)
    e(-52, -46, 15, 15, C("#f7c65c"))  # small sun in the portrait sky
    # small paw-print frame, right, also crooked the other way
    cx2, cy2 = 866, 190
    poly([(cx2-62, cy2-72), (cx2+72, cy2-56), (cx2+58, cy2+76),
          (cx2-72, cy2+58)], BRASS_D)
    poly([(cx2-50, cy2-60), (cx2+60, cy2-45), (cx2+47, cy2+64),
          (cx2-60, cy2+47)], C("#f3e3bd"))
    ellipse(cx2, cy2+22, 26, 20, SOFA)
    for dx, dy in [(-32, -8), (-11, -20), (12, -20), (33, -7)]:
        ellipse(cx2+dx, cy2+dy, 11, 14, SOFA)

def sofa():
    # wrecked burgundy sofa behind the plinth
    ellipse(512, 782, 450, 46, C("#000000"), 0.30)          # shadow
    rrect(96, 428, 832, 252, 58, INK)                        # outline mass
    rrect(106, 438, 812, 232, 50, SOFA_D)
    rrect(150, 452, 724, 190, 44, SOFA)
    # torn seat cushions: two shells peeled apart, dark gash between
    poly([(196, 636), (470, 606), (452, 712), (210, 724)], SOFA_L)
    poly([(830, 636), (556, 606), (574, 712), (816, 724)], SOFA_L)
    poly([(452, 606), (574, 606), (590, 716), (436, 716)], C("#3d1220"))
    # jagged torn edges
    for x0, sgn in [(452, -1), (574, 1)]:
        pts = [(x0 + sgn*(14 if i % 2 else -4), 612 + i*13) for i in range(9)]
        curve(pts, 6, CREAM)
    # back cushions, one slumped
    rrect(196, 466, 300, 150, 36, SOFA_L)
    poly([(548, 486), (824, 452), (838, 596), (560, 626)], SOFA_L)
    for x in (250, 330, 410, 620, 700, 780):                # button tufts
        ellipse(x, 540 if x < 500 else 528, 9, 9, SOFA_D)
    # arms
    rrect(84, 540, 128, 224, 46, INK); rrect(94, 550, 108, 204, 40, SOFA)
    rrect(812, 540, 128, 224, 46, INK); rrect(822, 550, 108, 204, 40, SOFA)
    ellipse(148, 566, 46, 30, SOFA_L); ellipse(876, 566, 46, 30, SOFA_L)
    # stitching dashes
    for x in range(220, 820, 44):
        capsule(x, 470, x+20, 470, 3, CREAM, 0.55)
    # exposed springs in the gash + one escaped onto the floor
    spring(486, 664); spring(544, 672, 22, 62)
    spring(150, 838, 30, 58)
    # cushion cover draped over the left arm, stuffing spilling
    poly([(96, 560), (196, 528), (214, 668), (150, 700), (104, 648)], SOFA_L)
    fluff(150, 700, 44); fluff(196, 660, 32)
    # VISIBLE WRECKAGE either side of the dog: burst back cushions
    for cx, sgn in [(262, -1), (762, 1)]:
        # dark tear with jagged cream edges, stuffing erupting out
        poly([(cx-72, 500), (cx+58, 472), (cx+78, 566), (cx-38, 606),
              (cx-84, 552)], C("#3d1220"))
        pts = [(cx-72 + i*19, 500 - i*4 + (16 if i % 2 else -6))
               for i in range(8)]
        curve(pts, 5, CREAM)
        pts = [(cx-80 + i*20, 560 + (14 if i % 2 else -8)) for i in range(8)]
        curve(pts, 5, CREAM)
        fluff(cx, 528, 58); fluff(cx + sgn*52, 486, 40)
        fluff(cx - sgn*48, 574, 38)
        spring(cx + sgn*86, 520, 24, 84)
    # a torn cushion shell slumped against each end of the sofa front
    poly([(118, 742), (238, 690), (282, 782), (168, 812)], SOFA_L)
    curve([(150, 734), (196, 718), (242, 736)], 5, CREAM)
    fluff(206, 756, 46)
    poly([(906, 742), (786, 690), (742, 782), (856, 812)], SOFA_L)
    curve([(874, 734), (828, 718), (782, 736)], 5, CREAM)
    fluff(818, 756, 46)

def airborne():
    for cx, cy, s in [(250, 330, 40), (356, 250, 30), (676, 238, 34),
                      (786, 330, 44), (150, 452, 34), (884, 462, 36),
                      (452, 150, 24), (592, 132, 20), (300, 470, 26),
                      (730, 478, 28)]:
        fluff(cx, cy, s)
    for i in range(26):  # a few drifting fibres near the wreckage only
        x = 140 + (i*149) % 750; y = 380 + (i*83) % 330
        capsule(x, y, x+10, y-5, 2, FLUFF, 0.55)

def plinth():
    # museum plinth built from the evidence: compressed fluff + cover
    poly([(330, 742), (694, 742), (728, 908), (296, 908)], INK)
    poly([(342, 750), (682, 750), (712, 896), (312, 896)], C("#e9e2d2"))
    poly([(342, 750), (682, 750), (694, 812), (330, 812)], C("#f6efe0"))
    for cx, cy, s in [(360, 752, 42), (452, 736, 48), (556, 738, 46),
                      (656, 752, 42), (404, 766, 36), (612, 766, 36)]:
        fluff(cx, cy, s)
    # brass plaque with a paw print (no words: he is beyond words)
    rrect(448, 788, 128, 62, 10, BRASS_D); rrect(456, 796, 112, 46, 8, BRASS)
    ellipse(512, 824, 17, 13, INK)
    for dx, dy in [(-24, -10), (-8, -16), (9, -16), (25, -9)]:
        ellipse(512+dx, 824+dy, 7, 9, INK)

def dog():
    # plume tail curling proudly round the right side of the plinth
    curve(bez((640, 690), (790, 700), (796, 606)), 34, GOLD_D)
    curve(bez((640, 686), (782, 694), (788, 606)), 24, GOLD_L)
    for i in range(7):
        t = i/6
        x = 660 + t*128; y = 700 - t*t*92
        capsule(x, y, x+26, y-16, 5, GOLD_D, 0.7)
    # haunches + body, sitting bolt upright like statuary
    ellipse(512, 612, 196, 168, INK)
    ellipse(512, 604, 186, 160, GOLD)
    ellipse(386, 676, 92, 76, GOLD, rot=0.5)     # left haunch
    ellipse(638, 676, 92, 76, GOLD, rot=-0.5)    # right haunch
    ellipse(386, 676, 92, 76, GOLD_D, 0.35, rot=0.5)
    ellipse(512, 590, 118, 148, CREAM)           # chest
    for i in range(3):                            # soft chest feather tufts
        y = 500 + i*40
        curve(bez((474, y), (512, y+30), (550, y)), 6, GOLD_L, 0.45)
    # front legs planted together, very formal
    for x in (462, 562):
        capsule(x, 600, x, 728, 34, INK)
        capsule(x, 600, x, 726, 27, GOLD)
        ellipse(x, 742, 42, 24, INK); ellipse(x, 738, 38, 21, GOLD_L)
        for dx in (-18, 0, 18):
            capsule(x+dx, 730, x+dx, 748, 3, GOLD_D)
    # hind paws peeking out at the sides
    for x, sgn in [(348, -1), (676, 1)]:
        ellipse(x, 744, 52, 26, INK); ellipse(x, 740, 48, 23, GOLD_L)
        for dx in (-22, 0, 22):
            capsule(x+dx, 730, x+dx, 748, 3, GOLD_D)
    # ears: long floppy retriever ears framing the face
    ellipse(366, 372, 62, 138, INK, rot=0.22)
    ellipse(658, 372, 62, 138, INK, rot=-0.22)
    ellipse(370, 368, 52, 128, GOLD_D, rot=0.22)
    ellipse(654, 368, 52, 128, GOLD_D, rot=-0.22)
    for sgn in (-1, 1):
        for i in range(4):
            x = 512 + sgn*(146 + i*5); y = 330 + i*38
            capsule(x, y, x + sgn*6, y+40, 4, C("#a8641a"), 0.5)
    # head, chin high
    ellipse(512, 338, 158, 146, INK)
    ellipse(512, 330, 150, 139, GOLD)
    ellipse(512, 258, 104, 62, GOLD_L, 0.9)      # forehead light
    # muzzle
    ellipse(512, 414, 92, 66, INK)
    ellipse(512, 408, 86, 61, CREAM)
    ellipse(512, 380, 40, 27, INK)               # nose
    ellipse(498, 370, 13, 8, WHITE, 0.9)
    capsule(512, 404, 512, 430, 5, INK)
    # smug asymmetric smile, tongue tip escaping at one corner
    curve(bez((512, 430), (468, 462), (432, 438)), 6, INK)
    curve(bez((512, 430), (552, 458), (592, 424)), 6, INK)
    ellipse(594, 440, 17, 24, INK, rot=-0.5)
    ellipse(594, 442, 13, 20, PINK, rot=-0.5)
    capsule(590, 428, 598, 452, 3, C("#d96b8c"))
    # eyes glancing sideways at the viewer: who, me?
    for x in (448, 576):
        ellipse(x, 332, 34, 38, WHITE)
        ellipse(x+13, 336, 19, 23, INK)          # pupils pushed to the side
        ellipse(x+19, 326, 7, 7, WHITE)
        curve(bez((x-34, 318), (x, 296), (x+34, 318)), 7, INK)   # upper lid
    # one brow raised higher than the other
    curve(bez((408, 272), (448, 254), (490, 268)), 9, GOLD_D)
    curve(bez((534, 258), (576, 238), (618, 254)), 9, GOLD_D)
    ellipse(404, 404, 30, 17, BLUSH, 0.75)
    ellipse(620, 404, 30, 17, BLUSH, 0.75)
    for i in range(12):                           # cheek fur strokes
        sgn = -1 if i % 2 else 1
        x = 512 + sgn*(118 + (i//2)*6); y = 392 + (i//2)*18
        capsule(x, y, x + sgn*22, y+10, 4, GOLD_D, 0.6)

def foreground():
    # fluff drifts across the gallery floor
    for cx, cy, s in [(170, 920, 62), (300, 962, 74), (760, 950, 78),
                      (902, 906, 58), (512, 978, 84), (96, 820, 44),
                      (934, 806, 46), (240, 856, 40), (800, 852, 42)]:
        fluff(cx, cy, s)
    # paw-print trail in the fluff, leading straight to the plinth
    for i, (x, y) in enumerate([(120, 968), (196, 930), (262, 898),
                                (318, 866)]):
        ellipse(x, y, 17, 13, FLUFF_S)
        for dx, dy in [(-18, -12), (0, -17), (18, -12)]:
            ellipse(x+dx, y+dy, 7, 9, FLUFF_S)
    # velvet rope: do not touch the exhibit
    for x in (196, 828):
        ellipse(x, 962, 44, 14, INK); ellipse(x, 956, 40, 12, BRASS_D)
        capsule(x, 956, x, 800, 11, INK); capsule(x, 956, x, 800, 8, BRASS)
        ellipse(x, 788, 21, 21, INK); ellipse(x, 786, 18, 18, BRASS)
        ellipse(x-6, 779, 6, 6, WHITE, 0.9)
    rope = bez((196, 806), (512, 946), (828, 806), 40)
    curve(rope, 15, INK); curve(rope, 11, ROPE)
    curve([(x, y-5) for x, y in rope], 4, C("#d94a55"))
    # one escaped cushion button, rolling away
    ellipse(902, 966, 20, 20, INK); ellipse(902, 964, 17, 17, SOFA_L)
    ellipse(896, 958, 5, 5, WHITE, 0.8)

def main():
    background(); crooked_frame(); sofa(); airborne()
    plinth(); dog(); foreground()
    raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png)

if __name__ == "__main__":
    main()
