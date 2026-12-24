"""The Widow in a clean action-cartoon style. python toon.py a out.svg"""
import math, sys
import numpy as np

W, H = 1000, 1160
INK = "#1a1020"
out, defs, n = [], [], [0]

def seg(p, gap=3.0):
    p = [np.array(q[:2], float) for q in p]
    if len(p) == 2:
        k = max(int(np.linalg.norm(p[1] - p[0]) / gap), 1); return [p[0] + (p[1] - p[0]) * i / k for i in range(k + 1)]
    q = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        t = [0.0]
        for u, v in ((a, b), (b, c), (c, d)): t.append(t[-1] + max(np.linalg.norm(v - u), 1e-3) ** 0.5)
        k = max(int(np.linalg.norm(c - b) / gap), 2)
        for i in range(k):
            x = t[1] + (t[2] - t[1]) * i / k; m = lambda P, Q, i0, i1: (P * (t[i1] - x) + Q * (x - t[i0])) / (t[i1] - t[i0])
            a1, a2, a3 = m(a, b, 0, 1), m(b, c, 1, 2), m(c, d, 2, 3); o.append(m(m(a1, a2, 0, 2), m(a2, a3, 1, 3), 1, 2))
    return o + [p[-1]]

def curve(pts, closed=False):
    """Smooth through the points; a point with a third value is a corner."""
    if closed:
        k = next((i for i, q in enumerate(pts) if len(q) > 2), None)
        if k is None:
            m = len(pts); r = seg(list(pts[-3:]) + list(pts) + list(pts[:3])); 
            d = lambda q: min(range(len(r)), key=lambda i: np.linalg.norm(r[i] - np.array(q[:2], float)) + (0 if len(r) * .12 < i < len(r) * .9 else 1e6))
            whole = seg(list(pts) + [pts[0]]) if m < 4 else None
            # wrap: take the stretch between the first point and its return
            idx = [i for i in range(len(r)) if np.linalg.norm(r[i] - np.array(pts[0][:2], float)) < 1e-6]
            return r[idx[0]:idx[-1] + 1] if len(idx) > 1 else (whole or r)
        pts = list(pts[k:]) + list(pts[:k + 1])
    o, run = [], [pts[0]]
    for q in pts[1:]:
        run.append(q)
        if len(q) > 2: o += seg(run); run = [q]
    if len(run) > 1: o += seg(run)
    return o

path = lambda c, z=True: "M" + "L".join("%.1f %.1f" % tuple(q) for q in c) + ("Z" if z else "")

def shape(pts, fill, ink=5, inner=(), stroke=INK):
    """A form, with shadows and lights that stay inside it, then its line."""
    c = path(curve(pts, True)); n[0] += 1; i = n[0]
    defs.append('<clipPath id="k%d"><path d="%s"/></clipPath>' % (i, c))
    out.append('<path d="%s" fill="%s"/>' % (c, fill))
    if inner:
        out.append('<g clip-path="url(#k%d)">' % i)
        for e in inner:
            if isinstance(e, str): out.append(e)
            else:
                q, col, op = e[:3]; blur = ' filter="url(#b%d)"' % e[3] if len(e) > 3 else ""
                out.append('<path d="%s" fill="%s" opacity="%s"%s/>' % (path(curve(q, True)), col, op, blur))
        out.append("</g>")
    if ink: out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (c, stroke, ink))

def tap(pts, w, color=INK, op=1):
    """A brush stroke: `w` are widths along it."""
    c = np.array(curve(pts)); d = np.gradient(c, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1)
    h = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(w)), w)[:, None] / 2
    s = '<path d="%s" fill="%s" opacity="%s"/>' % (path(list(c + nn * h) + list((c - nn * h)[::-1])), color, op); return s

line = lambda *a, **k: out.append(tap(*a, **k))
ell = lambda x, y, rx, ry, f, op=1, t=0: '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" opacity="%s" transform="rotate(%s %s %s)"/>' % (x, y, rx, ry, f, op, t, x, y)
C = 1

SETS = {
 "a": dict(skin="#e3d3ea", skin2="#b79ac6", blush="#d986a8", gown="#5b1f3f", gown2="#32102a", light="#9a3c66", hair="#241a33", hair2="#120b1c", shine="#6a5a9c", lip="#c21f42", eye="#ffb02e", lid="#7d3f8f", shell="#33233f", shell2="#1b1124", rim="#8a6fae", glove="#2a1330", glove2="#160a1c", bg="#3a2c5c", bg2="#7a5a9e", moon="#f3e7bd", rose="#c62b48", rose2="#7a1530"),
 "b": dict(skin="#d3dfdf", skin2="#94adb8", blush="#c58fa6", gown="#1f4350", gown2="#0f2530", light="#4d8794", hair="#23203a", hair2="#100e20", shine="#5d6aa0", lip="#8c1d4d", eye="#8fe3b0", lid="#2f7480", shell="#24303c", shell2="#121a22", rim="#6f95a8", glove="#132c36", glove2="#091820", bg="#1f3a4a", bg2="#5a8c98", moon="#e8f0de", rose="#e6dfe2", rose2="#9c8ea4"),
 "c": dict(skin="#d9a98c", skin2="#a86f66", blush="#c9605a", gown="#3a2540", gown2="#201227", light="#7a4f7c", hair="#a3302a", hair2="#651a20", shine="#e8784a", lip="#a01c30", eye="#ffd447", lid="#6b2f4a", shell="#3a2530", shell2="#1f1219", rim="#b0785c", glove="#b9853c", glove2="#7a4e22", bg="#4a2430", bg2="#b0604a", moon="#ffd98f", rose="#d9973a", rose2="#8a5420"),
}

def tube(pts, w, fill, dark, ink=5):
    c = np.array(curve(pts)); d = np.gradient(c, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1)
    h = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(w)), w)[:, None] / 2
    L, R = c + nn * h, c - nn * h; cap = [c[0] + (-nn[0] * math.cos(x) - d[0] * math.sin(x)) * h[0] for x in np.linspace(0, math.pi, 14)]
    q = path(list(L) + list(R[::-1]) + cap); n[0] += 1; i = n[0]
    defs.append('<clipPath id="k%d"><path d="%s"/></clipPath>' % (i, q))
    out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (q, fill, INK, ink * 2))
    out.append('<path d="%s" fill="%s"/>' % (q, fill))
    side = L if L[len(L) // 2][0] + L[len(L) // 2][1] * .6 > R[len(R) // 2][0] + R[len(R) // 2][1] * .6 else R
    out.append('<g clip-path="url(#k%d)"><path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/></g>' % (i, path(list(side), False), dark, max(w) * (.3 if len(w) == 4 and pts[1][0] == 300 else .62)))

def leg(a, b, c, w, k, near):
    t = SETS[k]; f = t["shell"] if near else t["shell2"]
    up = [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 16), b]; dn = [b, ((b[0] + c[0]) / 2 + (b[0] - a[0]) * .13, (b[1] + c[1]) / 2 - 20), c]
    tube(dn, (w * .8, w * .62, 2), f, t["shell2"], 3); tube(up, (w, w * 1.05, w * .75), f, t["shell2"], 3)
    if near:
        line([(q[0] - w * .2, q[1] - w * .24) for q in up], (1, 3, 1), t["rim"], .8); line([(q[0] - w * .1, q[1]) for q in dn], (2.4, 2, .4), t["rim"], .7)

def rose(x, y, r, k, turn=0):
    t = SETS[k]; m = lambda pts: [(x + r * (a * math.cos(turn) - b * math.sin(turn)), y + r * (a * math.sin(turn) + b * math.cos(turn))) + tuple(z) for a, b, *z in pts]
    for i in range(5):
        a = i * math.tau / 5; q = [(math.cos(a + d) * e, math.sin(a + d) * e) for d, e in ((-.62, .45), (-.6, .95), (0, 1.12), (.6, .95), (.62, .45))]
        shape(m(q), t["rose"], r * .09, [(m([(px * .72, py * .72) for px, py in q]), t["rose2"], .75)])
    shape(m([(math.cos(a) * .56, math.sin(a) * .56) for a in np.linspace(0, math.tau, 8)[:-1]]), t["rose"], r * .08, [(m([(-.1, .1), (.6, -.2), (.5, .6), (-.2, .6)]), t["rose2"], .7)])
    line(m([(.12, .08), (-.16, .12), (-.2, -.16), (.1, -.3), (.34, -.04), (.2, .32), (-.2, .36)]), (r * .03, r * .1, r * .1, r * .03))

def back(k):
    t = SETS[k]
    for a, b, c in (((560, 806), (716, 822), (762, 1040)), ((540, 815), (656, 866), (672, 1064)), ((440, 806), (306, 822), (262, 1036)), ((460, 820), (370, 868), (346, 1060))): leg(a, b, c, 11, k, False)
    web = []
    hx, hy = 770, 735; sp = [(math.cos(math.radians(a)) * 330, math.sin(math.radians(a)) * 280) for a in range(8, 368, 30)]
    for x, y in sp: web.append(tap([(hx, hy), (hx + x, hy + y)], (2.4, 1.4), t["rim"], .55))
    for q in (.16, .31, .47, .65, .85):
        rg = [(hx + x * q, hy + y * q) for x, y in sp]
        for m, o in zip(rg, rg[1:] + rg[:1]): web.append(tap([m, ((m[0] + o[0]) / 2 * .93 + hx * .07, (m[1] + o[1]) / 2 * .93 + hy * .07), o], (1.8, 1.2, 1.8), t["rim"], .55))
    glass = [tap([(836, 790), (870, 850), (836, 912)], (0, 0, 0), t["rose"])] and ['<path d="M812 772Q850 758 892 774Q872 806 860 822Q878 842 896 880Q852 896 812 878Q830 842 844 822Q828 804 812 772Z" fill="%s" stroke="%s" stroke-width="4"/>' % (t["rose"], INK)]
    shape([(560, 830), (572, 730), (640, 630), (752, 578), (868, 604), (936, 700), (930, 812), (858, 902), (736, 930), (624, 900)], t["shell"], 7,
        [([(560, 850), (640, 860), (780, 850), (890, 740), (900, 590), (1000, 640), (980, 900), (760, 980), (560, 960)], t["shell2"], .95), ([(620, 690), (690, 616), (780, 596), (720, 650), (650, 730)], t["rim"], .35, 8)] + web + glass)

def under(k):
    """The hips turn into shell."""
    t = SETS[k]
    shape([(384, 740), (368, 800), (392, 862), (450, 898), (512, 906), (584, 892), (634, 846), (640, 786), (616, 730), (500, 700)], t["shell"], 6,
        [([(420, 900), (520, 868), (610, 800), (620, 720), (680, 760), (660, 900), (520, 940)], t["shell2"], .95), tap([(388, 826), (490, 866), (620, 822)], (1, 5, 1)), tap([(406, 862), (500, 890), (600, 862)], (1, 4, 1)), tap([(388, 818), (490, 858), (600, 822)], (0, 3, 0), t["rim"], .8)])
    for a, b, c in (((600, 838), (764, 892), (822, 1090)), ((408, 838), (246, 890), (182, 1086)), ((552, 874), (622, 940), (608, 1112)), ((456, 874), (394, 940), (396, 1110))): leg(a, b, c, 16, k, True)

def torso(k):
    t = SETS[k]; S, S2 = t["skin"], t["skin2"]
    # shoulders, collarbones and neck
    shape([(447, 300, C), (450, 345), (430, 374), (390, 392), (366, 424), (388, 500), (480, 530), (580, 500), (600, 430), (582, 396), (534, 374), (508, 350), (506, 290, C)], S, 5,
        [([(440, 318), (470, 344), (512, 318), (520, 380), (480, 372), (452, 392)], S2, .9), ([(560, 380), (640, 390), (640, 520), (560, 520), (588, 450)], S2, .8), tap([(400, 404), (436, 402), (462, 414)], (1, 4, 1), S2), tap([(566, 402), (524, 402), (492, 416)], (1, 4, 1), S2), tap([(500, 352), (494, 384), (480, 410)], (1, 4, 1), S2, .8)])
    # the gown
    L = [(388, 468, C), (376, 498), (384, 536), (406, 570), (427, 610), (431, 640), (412, 688), (382, 734), (370, 784)]
    hem = [(370, 784, C), (394, 826), (418, 800, C), (448, 846), (482, 812, C), (518, 854), (554, 812, C), (592, 842), (614, 798, C), (636, 812), (648, 776, C)]
    R = [(648, 776), (632, 728), (584, 678), (545, 634), (547, 600), (570, 556), (582, 506), (580, 462, C)]
    top = [(580, 462), (548, 456), (508, 474, C), (468, 453), (424, 451), (388, 468)]
    if k == "b": top = [(580, 462), (556, 440), (520, 400), (506, 356, C), (478, 366), (450, 344, C), (440, 392), (412, 436), (388, 468)]
    g = L[:-1] + hem + R[1:-1] + [top[0] + (C,)] + top[1:-1]
    shape(g, t["gown"], 6, [
        ([(596, 440), (560, 540), (520, 600), (512, 650), (560, 720), (580, 900), (700, 880), (680, 700), (620, 560)], t["gown2"], .95),
        ([(376, 534), (414, 558), (458, 548), (490, 532), (524, 548), (576, 530), (560, 566), (520, 572), (490, 560), (440, 578), (398, 574)], t["gown2"], .7),
        ([(392, 488), (416, 470), (438, 478), (420, 504), (396, 516)], t["light"], .38, 8), ([(516, 494), (540, 478), (554, 488), (542, 510), (520, 516)], t["light"], .25, 8),
        ([(424, 700), (450, 672), (468, 700), (452, 770), (420, 780)], t["light"], .5, 9),
        tap([(494, 486), (488, 560), (486, 640), (500, 720), (516, 860)], (2, 4, 4, 3, 1)),
        tap([(430, 584), (450, 620), (452, 652)], (1, 4, 2)), tap([(544, 580), (522, 616), (520, 650)], (1, 4, 2)),
        tap([(462, 664), (440, 730), (422, 800)], (1, 5, 2)), tap([(478, 668), (472, 740), (482, 816)], (1, 5, 2)), tap([(516, 668), (540, 740), (554, 820)], (1, 5, 2)), tap([(532, 660), (584, 730), (612, 800)], (1, 5, 2))])
    e = [q[:2] + ((C,) if len(q) > 2 else ()) for q in top]
    line(e, (5, 9, 9, 9, 9, 5), t['gown2']); line([(q[0], q[1] - 3) + q[2:] for q in e], (1, 3, 3, 3, 3, 1), t['light'])
    dress(k)
    shape([(426, 630, C), (486, 652), (548, 626, C), (550, 650, C), (488, 680), (424, 654, C)], t["gown2"], 4, [tap([(424, 638), (486, 660), (550, 636)], (2, 4, 2), t["light"], .8)])
    rose(488, 658, 18, k)

def choker(k):
    t = SETS[k]
    if k == "b": out.append(ell(478, 376, 11, 14, INK) + ell(478, 376, 8, 11, t["rose"]) + ell(475, 371, 2.6, 3.4, "#fff")); return
    shape([(450, 340, C), (478, 354), (508, 338, C), (510, 358, C), (478, 374), (447, 360, C)], t["gown2"], 3); out.append(ell(474, 372, 8, 11, t["rose"])); out.append(ell(471, 368, 2.6, 3.4, "#fff", .8))

def finger(p, w, k): tube(p, w, SETS[k]["glove"], SETS[k]["glove2"], 3)

def patch(pts, k): out.append('<path d="%s" fill="%s"/>' % (path(curve(pts, True)), SETS[k]["skin"]))

def cuff(q, k): line(q, (3, 7, 3), SETS[k]["light"])

def arm_hip(k):
    t = SETS[k]; full = False
    tube([(580, 424), (632, 482), (684, 562)], (50, 45, 38), t["gown"] if full else t["skin"], t["gown2"] if full else t["skin2"], 5)
    if not full: patch([(548, 402), (580, 404), (598, 424), (590, 446), (566, 448), (544, 430)], k)
    tube([(652, 508), (686, 566), (662, 626), (614, 686)], (44, 41, 36, 24), t["glove"], t["glove2"], 5); cuff([(632, 520), (654, 506), (674, 496)], k)
    for p, w in (([(612, 684), (588, 696), (564, 716)], (15, 12, 5)), ([(616, 690), (594, 710), (576, 734)], (15, 12, 5)), ([(622, 694), (606, 718), (594, 744)], (14, 11, 5))): finger(p, w, k)
    tube([(626, 668), (604, 672), (586, 668)], (13, 11, 5), t["glove"], t["glove2"], 3)
    out.append(ell(618, 684, 14, 13, t["glove"]))

def arm_up(k):
    t = SETS[k]; full = False
    tube([(392, 424), (342, 492), (304, 566)], (50, 44, 37), t["gown"] if full else t["skin"], t["gown2"] if full else t["skin2"], 5)
    if not full: patch([(424, 398), (396, 400), (372, 422), (380, 446), (404, 450), (428, 430)], k)
    tube([(326, 516), (300, 574), (270, 506), (250, 414)], (42, 40, 35, 23), t["glove"], t["glove2"], 5); cuff([(306, 506), (328, 514), (348, 526)], k)
    x, y = 250, 410
    if k == "a":  # somebody small on a thread
        for p, w in (([(258, 396), (277, 366), (283, 334)], (14, 11, 5)), ([(250, 392), (260, 350), (257, 316)], (15, 12, 5)), ([(243, 394), (232, 358), (214, 334)], (15, 12, 5)), ([(240, 402), (212, 390), (190, 388)], (14, 11, 5))): finger(p, w, k)
        out.append('<path d="M190 390L190 520" stroke="#efe6f5" stroke-width="2.4"/>')
        for q in (-1, 1):
            for a, b in ((-10, -14), (-2, -6), (6, 6), (12, 16)): line([(190, 534), (190 + q * 16, 530 + a), (190 + q * 24, 540 + b)], (3, 3, 1))
        out.append(ell(190, 540, 12, 14, INK) + ell(190, 526, 8, 7, INK) + ell(187, 525, 2, 2.4, t["eye"]) + ell(194, 525, 2, 2.4, t["eye"]))
    if k == "b":  # a glass of something red
        out.append('<path d="M196 262Q194 334 236 344Q278 334 276 262Z" fill="#cfe4e8" opacity=".35"/><path d="M198 292Q204 334 236 340Q268 334 274 292Q236 302 198 292Z" fill="#a01c44"/><ellipse cx="236" cy="292" rx="38" ry="7" fill="#c93a62"/><path d="M196 262Q194 334 236 344Q278 334 276 262M236 344L236 424" fill="none" stroke="%s" stroke-width="4"/><ellipse cx="236" cy="262" rx="40" ry="7" fill="none" stroke="%s" stroke-width="3"/><path d="M208 278Q206 312 220 328" stroke="#fff" stroke-width="4" fill="none" opacity=".7"/>' % (INK, INK))
        for p, w in (([(256, 402), (240, 396), (222, 404)], (14, 12, 6)), ([(256, 390), (238, 382), (220, 388)], (14, 12, 6)), ([(256, 378), (240, 368), (222, 372)], (14, 12, 6)), ([(262, 384), (258, 360), (244, 350)], (14, 11, 5))): finger(p, w, k)
    if k == "c":  # a spear of bramble
        tube([(196, 700), (238, 440), (296, 96)], (11, 13, 10), "#6b4a3a", "#3d2620", 5)
        for q, u in ((.2, 1), (.38, -1), (.66, 1), (.8, -1)):
            X, Y = 196 + 100 * q, 700 - 604 * q; shape([(X - u * 2, Y - 10, C), (X + u * 26, Y - 18, C), (X + u * 2, Y + 8, C)], "#d8c4a0", 3)
        shape([(296, 120, C), (268, 70), (312, -4, C), (330, 78), (302, 122, C)], "#d9c7a8", 5, [([(302, 130), (306, 60), (312, -10), (350, 60), (330, 130)], "#8a6f58", .9)])
        for p, w in (([(262, 408), (246, 402), (228, 412)], (15, 13, 7)), ([(264, 394), (248, 387), (230, 396)], (15, 13, 7)), ([(266, 380), (251, 372), (233, 381)], (15, 13, 7)), ([(268, 366), (254, 358), (238, 366)], (14, 12, 7))): finger(p, w, k)
    shape([(238, 424, C), (240, 398), (252, 384), (266, 392), (264, 424, C)], t["glove"], 0)

def dress(k):
    """What sets the three gowns apart."""
    t = SETS[k]
    if k == "b":  # closed to the chin, lace over the shoulders
        for a in range(-4, 13):
            for q in ([(392 + a * 14, 396), (430 + a * 14, 462)], [(430 + a * 14, 396), (392 + a * 14, 462)]): pass
        line([(392, 470), (430, 456), (468, 460), (500, 476), (540, 460), (578, 464)], (2, 5, 5, 5, 5, 2), t["light"], .8)
        for a in range(9): out.append(ell(404 + a * 21, 474 + 7 * math.sin(a * 1.57), 3.2, 4, t["light"], .8))
        for y in range(392, 456, 15): out.append(ell(478, y, 4.4, 4.4, t["light"]) + ell(476.6, y - 1.4, 1.4, 1.4, "#fff", .8))
    if k == "c":  # a breastplate of beetle shell, bronze at the edges
        shape([(384, 462, C), (424, 446), (468, 448), (508, 470), (548, 450), (584, 456, C), (582, 510), (566, 556), (524, 566), (490, 552, C), (450, 572), (406, 562), (380, 506)], t["glove"], 5, [([(500, 470), (600, 440), (600, 580), (520, 580), (560, 530)], t["glove2"], .9), ([(376, 530), (420, 552), (470, 540), (490, 530), (530, 548), (590, 520), (580, 590), (380, 590)], t["glove2"], .6), ([(396, 480), (424, 462), (446, 470), (424, 492), (400, 502)], "#f3cf8a", .25, 9), tap([(490, 474), (488, 552)], (3, 4))])

def big(p, x, y, f): return [(x + (q[0] - x) * f, y + (q[1] - y) * f) + tuple(q[2:]) for q in p]

def face(k):
    t = SETS[k]; S, S2 = t["skin"], t["skin2"]
    shape([(398, 196), (400, 232), (408, 250), (403, 272), (414, 302), (438, 328), (456, 335), (478, 330), (512, 306), (538, 268), (546, 220), (520, 150), (440, 140)], S, 5,
        [([(538, 200), (534, 262), (506, 292), (470, 322), (452, 340), (500, 345), (570, 290), (570, 200)], S2, .85), ([(400, 150), (550, 150), (550, 214), (500, 200), (440, 200), (398, 220)], S2, .55), ([(486, 272), (512, 266), (520, 280), (500, 292)], t["blush"], .45, 6), ([(402, 272), (414, 270), (416, 284), (408, 288)], t["blush"], .45, 4)])
    # near eye, far eye
    for side, lidc, white, up, wing, iris in ((1, [(456, 254), (470, 230), (498, 222), (528, 226), (516, 240), (484, 244)], [(462, 257, C), (476, 243), (498, 240), (516, 246, C), (500, 262), (478, 265)], [(458, 259), (474, 243), (498, 238), (516, 243), (534, 230)], None, (489, 252, 10.5, 12)),
                                              (-1, [(442, 254), (432, 230), (416, 226), (402, 232), (408, 244), (424, 244)], [(440, 257, C), (430, 244), (418, 242), (409, 247, C), (416, 262), (430, 264)], [(442, 258), (431, 243), (418, 239), (408, 244), (398, 234)], None, (424, 252, 8, 12))):
        q = (491, 250, 1.2) if side > 0 else (426, 250, 1.17); lidc, white, up = (big(z, *q) for z in (lidc, white, up)); drop = lambda z, m: [(a[0], a[1] + (m if 0 < i < len(z) - 1 else 0)) + tuple(a[2:]) for i, a in enumerate(z)]; up = drop(up, 5.5); up[-1] = (up[-1][0], up[-1][1] + 1); white = [white[0], (white[1][0], white[1][1] + 5), (white[2][0], white[2][1] + 5.5), white[3], white[4], white[5]]; iris = (iris[0], iris[1], iris[2] * 1.2, iris[3] * 1.2)
        c = path(curve(white, True)); n[0] += 1
        out.append('<path d="%s" fill="%s" opacity=".85"/>' % (path(curve(lidc, True)), t["lid"]))
        defs.append('<clipPath id="k%d"><path d="%s"/></clipPath>' % (n[0], c)); x, y, rx, ry = iris
        out.append('<path d="%s" fill="#fbf4ea"/><g clip-path="url(#k%d)">' % (c, n[0]) + ell(x, y, rx, ry, "#8a3d08") + ell(x, y + 1, rx * .84, ry * .84, t["eye"]) + ell(x, y + 5, rx * .6, ry * .4, "#ffe28a", .9) + ell(x, y, rx * .36, ry * .6, INK) + '<path d="M%s 232h70v12h-70z" fill="%s" opacity=".35"/>' % (x - 35, S2) + "</g>" + ell(x - 4, y - 5, 3.2, 3.8, "#fff"))
        line(up, (2, 7, 8, 7, 1)); low = [(white[0][0], white[0][1]), white[5], white[4], (white[3][0], white[3][1])]; line(low, (.6, 1.6, 2, 2.6))
        for a, d in (((up[2][0] + side * 6, up[2][1]), (side * 9, -13)), ((up[3][0] - side * 4, up[3][1] - 1), (side * 13, -12))): line([a, (a[0] + d[0] * .4, a[1] + d[1] * .7), (a[0] + d[0], a[1] + d[1])], (4.4, 3, .6))
    line([(460, 219), (486, 200), (514, 193), (543, 206)], (3, 7, 6, 1)); line([(441, 217), (427, 200), (411, 198), (398, 209)], (3, 6.4, 5, 1))
    line([(438, 262), (431, 280), (435, 287), (444, 287)], (.6, 2, 3, 1), "#7d5a8c")
    shape([(427, 305, C), (437, 299), (443, 301.5), (451, 298), (470, 303, C), (460, 314), (447, 319), (435, 315)], t["lip"], 0, [([(424, 298), (472, 296), (472, 304), (447, 307), (424, 306)], "#000", .22), ([(440, 310), (450, 309), (454, 312), (446, 314)], "#fff", .5)])
    line([(424, 303), (436, 306), (447, 306), (462, 304), (474, 299)], (1, 2.4, 2.4, 2.4, .8), "#4a0b1e"); line([(438, 322), (447, 324), (456, 321)], (.4, 2, .4), S2)
    out.append(ell(482, 296, 2.6, 2.6, INK))
    line([(470, 266), (468, 280), (472, 292)], (3, 2.4, 1), "#6b4a86", .8)

def hair_back(k):
    t = SETS[k]
    if k == "b":  # a long veil from the crown down her back
        shape([(480, 60), (420, 130), (410, 260), (360, 420), (330, 560, C), (400, 540), (470, 580, C), (560, 560), (660, 640, C), (690, 560), (760, 590, C), (700, 420), (640, 260), (610, 130), (560, 60)], "#7fa6b0", 5, [([(560, 90), (600, 260), (650, 460), (620, 640), (800, 620), (720, 300), (620, 60)], "#4f7885", .8)] + [tap(q, (1, 5, 1), "#4f7885", .8) for q in ([(600, 200), (650, 380), (690, 560)], [(570, 300), (610, 440), (630, 600)], [(420, 260), (390, 420), (364, 540)])])
        return
    if k == "c":  # a storm of curls
        shape([(470, 84), (400, 96), (350, 150), (356, 210), (322, 262), (350, 320), (330, 376), (380, 420), (450, 380), (540, 400), (590, 470), (650, 500), (664, 440), (720, 420), (700, 350), (736, 290), (690, 230), (690, 160), (620, 130), (560, 82)], t["hair"], 6,
            [([(600, 120), (640, 230), (640, 340), (600, 420), (660, 520), (780, 440), (760, 180)], t["hair2"], .75), ([(340, 330), (400, 340), (430, 380), (400, 440), (320, 400)], t["hair2"], .7)] + [tap(q, (1, 9, 7, 1), t["shine"], .75) for q in ([(600, 200), (650, 240), (640, 300), (680, 340)], [(570, 340), (620, 370), (616, 420), (650, 460)], [(366, 200), (346, 260), (372, 310), (352, 360)])])
        return
    shape([(470, 96), (390, 130), (366, 210), (380, 290), (420, 330), (520, 330), (560, 400), (560, 500), (612, 592), (690, 640), (676, 560), (720, 500), (704, 410), (652, 330), (640, 220), (590, 126)], t["hair"], 6,
        [([(560, 120), (600, 220), (610, 340), (650, 440), (640, 560), (700, 660), (760, 500), (700, 300), (640, 100)], t["hair2"], .8)] + [tap(q, (1, 9, 7, 1), t["shine"], .75) for q in ([(560, 330), (606, 400), (610, 490), (650, 570)], [(590, 300), (650, 390), (664, 470), (652, 540)])])

def hair_front(k):
    t = SETS[k]
    if k == "b":  # swept up, one white streak, nothing out of place
        shape([(398, 214, C), (384, 150), (396, 70), (450, 10), (530, 4), (590, 50), (604, 130), (580, 200), (552, 262, C), (544, 214), (520, 178), (474, 164), (428, 178)], t["hair"], 6,
            [([(560, 20), (560, 120), (536, 190), (560, 280), (660, 160), (620, 10)], t["hair2"], .8), ([(424, 178), (418, 100), (462, 22), (496, 6), (458, 84), (452, 168)], "#e9edf0", 1), tap([(424, 178), (418, 100), (462, 22), (496, 6)], (1, 3, 3, 1)), tap([(452, 168), (458, 84), (496, 6)], (1, 3, 1))] + [tap(q, (1, 8, 6, 1), t["shine"], .8) for q in ([(480, 160), (490, 90), (524, 24)], [(512, 172), (534, 104), (552, 44)], [(404, 180), (400, 110), (430, 50)])])
        for q in ([(548, 226), (566, 262), (552, 300), (568, 336)], [(400, 214), (388, 250), (398, 284), (386, 316)]): line(q, (3, 15, 9, 1)); line(q, (1, 8, 4, 0), t["hair"])
        out.append('<path d="M553 280L553 292" stroke="%s" stroke-width="2"/>' % INK + ell(553, 304, 7, 11, t["rose"]) + ell(551, 300, 2.4, 3.4, "#fff"))
        return
    if k == "c":
        shape([(470, 118, C), (420, 116), (376, 160), (386, 206), (362, 250), (384, 292), (372, 330, C), (410, 304), (404, 254), (420, 208), (470, 172, C)], t["hair"], 5, [tap([(436, 134), (396, 176), (400, 214), (380, 256), (394, 290)], (1, 9, 7, 7, 1), t["shine"], .8)])
        shape([(446, 124, C), (500, 88), (580, 110), (620, 170), (606, 220), (646, 268), (620, 326), (650, 384), (604, 440, C), (612, 390), (572, 350), (580, 300), (546, 262), (552, 214), (516, 178), (446, 168, C)], t["hair"], 6,
            [([(590, 130), (588, 210), (616, 270), (596, 330), (620, 390), (600, 450), (700, 400), (680, 160)], t["hair2"], .7)] + [tap(q, w, t["shine"], .8) for q, w in (([(476, 124), (540, 128), (580, 176), (576, 226), (606, 276), (592, 330)], (1, 12, 13, 9, 8, 1)), ([(500, 152), (546, 176), (560, 220)], (1, 7, 1)))])
        return
    shape([(452, 128, C), (420, 140), (384, 178), (372, 240), (386, 300), (366, 350, C), (408, 312), (406, 250), (424, 200), (462, 168, C)], t["hair"], 5, [tap([(440, 142), (398, 190), (388, 250), (396, 300)], (1, 8, 6, 1), t["shine"], .8)])
    shape([(436, 140, C), (490, 96), (570, 112), (626, 180), (640, 270), (690, 350), (694, 440), (640, 500, C), (650, 420), (604, 350), (560, 310), (548, 250), (528, 196), (480, 176), (436, 166, C)], t["hair"], 6,
        [([(600, 130), (616, 240), (650, 340), (676, 430), (640, 520), (760, 440), (700, 200)], t["hair2"], .75)] + [tap(q, w, t["shine"], .8) for q, w in (([(468, 132), (530, 132), (576, 190), (588, 270), (640, 360)], (1, 12, 14, 9, 1)), ([(500, 160), (548, 188), (566, 250), (584, 300)], (1, 7, 7, 1)), ([(600, 300), (650, 370), (668, 430)], (1, 6, 1)))])

def crown(k):
    t = SETS[k]
    if k == "c":  # a circlet with two horns of thorn, no nonsense
        for q in ([(420, 160, C), (386, 110), (380, 40, C), (412, 96), (448, 146, C)], [(556, 142, C), (592, 92), (618, 30, C), (616, 104), (586, 164, C)]): shape(q, t["shell"], 5, [([(q[2][0], q[2][1]), (q[3][0], q[3][1]), (q[4][0], q[4][1]), (q[4][0] + 40, q[4][1] - 60)], t["shell2"], .9)])
        shape([(404, 184, C), (446, 154), (500, 144), (556, 154), (592, 178, C), (594, 194, C), (556, 172), (500, 162), (448, 172), (406, 202, C)], t["glove"], 4, [tap([(410, 188), (450, 160), (500, 150), (556, 160)], (1, 3, 3, 1), "#f3cf8a")])
        rose(478, 158, 19, k); return
    for x, y, h, a in ((408, 160, 50, -26), (446, 138, 74, -10), (492, 122, 88, 4), (540, 126, 74, 18), (582, 150, 50, 32)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); m = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
        shape([m(-8, 8) + (C,), m(-5, -h * .5), m(0, -h) + (C,), m(6, -h * .5), m(9, 8) + (C,)], t["shell"], 4, [([m(2, 10), m(2, -h * .5), m(3, -h), m(14, -h * .4), m(14, 10)], t["shell2"], 1)])
    for x, y, r in ((398, 172, 17), (590, 166, 18), (428, 152, 21), (556, 142, 22), (490, 134, 28)): rose(x, y, r, k, x * .7)

def scene(k):
    t = SETS[k]
    defs.append('<radialGradient id="bg" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>' % (t["bg2"], t["bg"]))
    for i in (4, 6, 8, 9, 22): defs.append('<filter id="b%d" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="%d"/></filter>' % (i, i))
    out.append('<rect y="-40" width="1000" height="1200" fill="url(#bg)"/>' + ell(740, 260, 150, 150, t["moon"]) + ell(500, 1096, 380, 38, "#0d0714", .5).replace("/>", ' filter="url(#b22)"/>'))
    back(k); hair_back(k); torso(k); arm_hip(k); choker(k); face(k); hair_front(k); crown(k); arm_up(k)

if __name__ == "__main__":
    k = sys.argv[1]; t = SETS[k]
    _torso = torso
    def torso(k): under(k); _torso(k)
    scene(k)
    open(sys.argv[2], "w").write('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1200" viewBox="0 -40 1000 1200"><defs>%s</defs><g%s>%s</g></svg>' % ("".join(defs), ' transform="translate(1000 0) scale(-1 1)"' if k == "b" else "", "".join(out)))
