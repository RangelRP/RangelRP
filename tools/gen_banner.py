"""Generate the animated Franca day/night banners for the RangelRP profile README.

Usage: python gen_banner.py <output_dir>
Writes franca-day.svg (cycle starts mid-morning) and franca-night.svg (cycle starts at night).
Both files run the same 60 s loop; only the starting phase differs.
"""
import io
import math
import os
import random
import sys

W, H = 1200, 320
CYCLE = 60
SKY_PIVOT = (600, 640)
SUN_R = 560
DIAL = (181, 98)          # sundial pivot (root of the gnomon)
FOUNTAIN = (845, 282)

# ---------------------------------------------------------------- timeline
# Percent of the 60 s loop. Day 0-22, dusk 22-36, night 44-84, dawn 86-97.
CYC = {
    # sky layers
    "dusk":   ("op", [(0, 0), (22, 0), (30, 1), (40, 1), (46, 0), (85, 0), (90, 1), (96, 0), (100, 0)]),
    "night":  ("op", [(0, 0), (33, 0), (44, 1), (84, 1), (93, 0), (100, 0)]),
    "stars":  ("op", [(0, 0), (40, 0), (47, 1), (81, 1), (87, 0), (100, 0)]),
    "clouds": ("op", [(0, 1), (28, 1), (36, 0), (91, 0), (98, 1), (100, 1)]),
    "streak": ("op", [(0, 0), (22, 0), (29, 1), (38, 1), (44, 0), (86, 0), (90, .8), (96, 0), (100, 0)]),
    # tints over the landscape
    "twarm":  ("op", [(0, 0), (20, 0), (30, .30), (37, .18), (43, 0), (86, 0), (91, .22), (97, 0), (100, 0)]),
    "tnight": ("op", [(0, 0), (30, 0), (43, .62), (84, .62), (93, 0), (100, 0)]),
    # lights switching on in waves
    "lamps":  ("op", [(0, 0), (33, 0), (37, 1), (88, 1), (92, 0), (100, 0)]),
    "w1":     ("op", [(0, 0), (35, 0), (38, 1), (85, 1), (88, 0), (100, 0)]),
    "w2":     ("op", [(0, 0), (37, 0), (40, 1), (87, 1), (90, 0), (100, 0)]),
    "w3":     ("op", [(0, 0), (39, 0), (42, 1), (89, 1), (92, 0), (100, 0)]),
    "flood":  ("op", [(0, 0), (36, 0), (41, 1), (86, 1), (90, 0), (100, 0)]),
    "fount":  ("op", [(0, 0), (38, 0), (42, 1), (86, 1), (90, 0), (100, 0)]),
    # sun, moon and the sundial shadow
    "sun":    ("rot", [(0, -34), (22, 22), (32, 36), (37, 46), (90, 314), (100, 326)], SKY_PIVOT),
    "sunred": ("op", [(0, .35), (8, 0), (20, 0), (31, 1), (37, 1), (90, 1), (100, .35)]),
    "moon":   ("rot", [(0, 135), (40, 315), (44, 324), (84, 396), (88, 405), (100, 495)], SKY_PIVOT),
    "shrot":  ("rot", [(0, -47.6), (22, 30.8), (32, 50.4), (37, 64.4), (90, -64.4), (100, -47.6)], DIAL),
    "shop":   ("op", [(0, .5), (25, .46), (33, 0), (93, 0), (98, .5), (100, .5)]),
}


def interp(kfs, p):
    for (a, va), (b, vb) in zip(kfs, kfs[1:]):
        if a <= p <= b:
            return vb if b == a else va + (vb - va) * (p - a) / (b - a)
    return kfs[-1][1]


def prop(kind, v):
    if kind == "op":
        return "opacity:%s" % round(v, 3)
    return "transform:rotate(%sdeg)" % round(v, 2)


def css(phase):
    out = []
    delay = -phase / 100 * CYCLE
    for name, spec in CYC.items():
        kind, kfs = spec[0], spec[1]
        frames = "".join("%s%%{%s}" % (pct, prop(kind, v)) for pct, v in kfs)
        out.append("@keyframes %s{%s}" % (name, frames))
        extra = ""
        if kind == "rot":
            ox, oy = spec[2]
            extra = "transform-box:view-box;transform-origin:%dpx %dpx;" % (ox, oy)
        out.append(".%s{%s%s;animation:%s %ds linear %.2fs infinite}"
                   % (name, extra, prop(kind, interp(kfs, phase)), name, CYCLE, delay))
    fx, fy = FOUNTAIN
    out.append("""@keyframes drift{from{transform:translateX(-14px)}to{transform:translateX(14px)}}
.d0{animation:drift 19s ease-in-out 0s infinite alternate}
.d1{animation:drift 26s ease-in-out -9s infinite alternate}
.d2{animation:drift 31s ease-in-out -21s infinite alternate}
@keyframes tw{from{opacity:1}to{opacity:.25}}
.tw1{animation:tw 2.7s ease-in-out infinite alternate}
.tw2{animation:tw 3.9s ease-in-out -1.3s infinite alternate}
@keyframes jet{from{transform:scaleY(.9)}to{transform:scaleY(1.06)}}
.jet{transform-box:view-box;transform-origin:%dpx %dpx;animation:jet 1.7s ease-in-out infinite alternate}
@keyframes hue{0%%{fill:#ff6b9a;stroke:#ff6b9a}25%%{fill:#ffd166;stroke:#ffd166}50%%{fill:#5ee1ff;stroke:#5ee1ff}75%%{fill:#a98bff;stroke:#a98bff}100%%{fill:#ff6b9a;stroke:#ff6b9a}}
.hue{animation:hue 9s linear infinite}
@keyframes smoke{0%%{transform:translate(0,0) scale(.5);opacity:0}15%%{opacity:.75}100%%{transform:translate(24px,-64px) scale(2);opacity:0}}
.sm{transform-box:fill-box;transform-origin:center;opacity:0;animation:smoke 7s ease-out infinite}
@keyframes bounce{0%%{transform:translateY(0);animation-timing-function:cubic-bezier(.2,.6,.4,1)}50%%{transform:translateY(-46px);animation-timing-function:cubic-bezier(.6,0,.8,.4)}100%%{transform:translateY(0)}}
.ball{animation:bounce 1.3s infinite}
@keyframes squash{0%%,100%%{transform:scale(1);opacity:.28}50%%{transform:scale(.45);opacity:.1}}
.bsh{transform-box:fill-box;transform-origin:center;opacity:.28;animation:squash 1.3s ease-in-out infinite}
@keyframes sway{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}
.sw1{transform-box:view-box;transform-origin:452px 118px;animation:sway 5s ease-in-out infinite alternate}
.sw2{transform-box:view-box;transform-origin:497px 146px;animation:sway 6.2s ease-in-out -2s infinite alternate}
@keyframes fall{0%%{transform:translate(0,0) rotate(0deg);opacity:0}10%%{opacity:1}85%%{opacity:1}100%%{transform:translate(-70px,150px) rotate(220deg);opacity:0}}
.pt{transform-box:fill-box;transform-origin:center;opacity:0;animation:fall 11s ease-in infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}""" % (fx, fy - 6))
    return "\n".join(out)


# ---------------------------------------------------------------- drawing helpers
def gothic(x, y, w, h, fill, cls=""):
    c = ' class="%s"' % cls if cls else ""
    return ('<path%s fill="%s" d="M%.1f %.1fV%.1fQ%.1f %.1f %.1f %.1fQ%.1f %.1f %.1f %.1fV%.1fZ"/>'
            % (c, fill, x, y + h, y + h * .42, x, y + h * .08, x + w / 2, y,
               x + w, y + h * .08, x + w, y + h * .42, y + h))


def arched(x, y, w, h, fill):
    r = w / 2
    return ('<path fill="%s" d="M%.1f %.1fV%.1fA%.1f %.1f 0 0 1 %.1f %.1fV%.1fZ"/>'
            % (fill, x, y + h, y + r, r, r, x + w, y + r, y + h))


def canopy(cx, cy, r, dark, mid, light):
    s = []
    for dx, dy, k in ((0, 0, 1), (-.85, .3, .72), (.85, .25, .75), (-.35, -.5, .7), (.4, -.45, .62), (0, .45, .7)):
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + dx * r, cy + dy * r, k * r, dark))
    for dx, dy, k in ((-.4, -.45, .45), (.35, -.4, .38), (-.9, .1, .35)):
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + dx * r, cy + dy * r, k * r, mid))
    s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".55"/>' % (cx - .45 * r, cy - .6 * r, .22 * r, light))
    return "".join(s)


def tree(cx, base, top, r):
    return ('<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="#5a4230"/>'
            % (cx - 3, base, cx - 1.6, top + r * .4, cx + 1.6, top + r * .4, cx + 3, base)
            + canopy(cx, top, r, "#36552b", "#4b7035", "#8fb35a"))


def palm(x, base, tx, ty, cls):
    s = ['<path d="M%d %dQ%d %d %d %d" stroke="#6b5236" stroke-width="4" fill="none" stroke-linecap="round"/>'
         % (x, base, (x + tx) / 2 + 6, (base + ty) / 2, tx, ty)]
    fr = ['<g class="%s">' % cls]
    for ang, ln in ((-160, 30), (-130, 34), (-100, 30), (-60, 30), (-30, 34), (5, 28), (155, 26), (40, 24)):
        a = math.radians(ang)
        ex, ey = tx + ln * math.cos(a), ty + ln * math.sin(a) + 9
        mx, my = tx + ln * .5 * math.cos(a), ty + ln * .5 * math.sin(a) - 7
        fr.append('<path d="M%d %dQ%.1f %.1f %.1f %.1f" stroke="#3d6a33" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
                  % (tx, ty, mx, my, ex, ey))
        fr.append('<path d="M%d %dQ%.1f %.1f %.1f %.1f" stroke="#5c8c45" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
                  % (tx, ty, mx, my - 1, ex, ey - 1))
    fr.append('<circle cx="%d" cy="%d" r="3.5" fill="#6b5236"/></g>' % (tx, ty + 2))
    return "".join(s + fr)


def plain(x, y, w, h, fill):
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, y, w, h, fill)


def coffee_branch(p0, p1, p2, nodes, leaf, rnd):
    """A coffee branch seen up close: opposite pairs of glossy pointed leaves, cherry clusters at each node."""
    def at(t):
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        dx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        dy = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        return x, y, math.degrees(math.atan2(dy, dx))

    def one_leaf(x, y, ang, ln):
        w = ln * .42
        return ('<g transform="translate(%.1f %.1f) rotate(%.1f)">'
                '<path d="M0 0Q%.1f %.1f %.1f 0Q%.1f %.1f 0 0Z" fill="%s"/>'
                '<path d="M0 0Q%.1f %.1f %.1f %.1f" fill="none" stroke="#7fb36a" stroke-width=".5" opacity=".7"/>'
                '<path d="M1.5 0H%.1f" stroke="#86b96f" stroke-width=".8"/></g>'
                % (x, y, ang, ln * .45, -w, ln, ln * .45, w, rnd.choice(("#2d6a2a", "#357a30", "#28602a")),
                   ln * .4, -w * .8, ln * .85, -w * .25, ln - 3))

    s = ['<path d="M%.1f %.1fQ%.1f %.1f %.1f %.1f" fill="none" stroke="#5b4a2e" stroke-width="3.4" stroke-linecap="round"/>'
         % (p0[0], p0[1], p1[0], p1[1], p2[0], p2[1])]
    leaves, cherries = [], []
    for i in range(1, nodes + 1):
        t = i / (nodes + .4)
        x, y, ang = at(t)
        ln = leaf * (1.1 - .35 * t)
        for side in (-1, 1):
            leaves.append(one_leaf(x, y, ang + side * (58 + rnd.uniform(-10, 10)), ln))
        for _ in range(rnd.randint(7, 9)):
            cx, cy = x + rnd.uniform(-4.5, 4.5), y + rnd.uniform(-3.5, 4)
            col = rnd.choice(("#c0261c", "#d0331f", "#a51b14", "#c0261c", "#e2ad2f", "#8fb04a"))
            cherries.append('<circle cx="%.1f" cy="%.1f" r="3.7" fill="%s" stroke="#5e120d" stroke-width=".4"/>'
                            '<circle cx="%.1f" cy="%.1f" r="1" fill="#fff" opacity=".55"/>' % (cx, cy, col, cx - 1.2, cy - 1.2))
    x, y, ang = at(1)
    leaves.append(one_leaf(x, y, ang - 20, leaf * .6) + one_leaf(x, y, ang + 20, leaf * .55))
    return "".join(s + leaves + cherries)


def windows_row(xs, y, w, h, day, cls, lit, shape=arched):
    base = "".join(shape(x, y, w, h, day) for x in xs)
    glow = '<g class="%s">%s</g>' % (cls, "".join(shape(x, y, w, h, lit) for x in xs))
    return base, glow


# ---------------------------------------------------------------- scene
def build(phase, title):
    rnd = random.Random(11)
    lights = []   # drawn above the tints, unmasked
    s = []
    s.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-labelledby="t">'
             % (W, H, W, H))
    s.append('<title id="t">%s</title>' % title)
    s.append("<style>%s</style>" % css(phase))
    s.append("""<defs>
<linearGradient id="gDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4f9fd8"/><stop offset=".65" stop-color="#a7d3ec"/><stop offset="1" stop-color="#eef0dc"/></linearGradient>
<linearGradient id="gDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26315a"/><stop offset=".35" stop-color="#6e3a5e"/><stop offset=".7" stop-color="#df5f38"/><stop offset="1" stop-color="#f8ad46"/></linearGradient>
<linearGradient id="gNight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#030817"/><stop offset=".6" stop-color="#0c1a3e"/><stop offset="1" stop-color="#24345f"/></linearGradient>
<radialGradient id="gSun"><stop offset="0" stop-color="#fff6c8"/><stop offset=".35" stop-color="#ffd76e" stop-opacity=".55"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<radialGradient id="gMoon"><stop offset="0" stop-color="#eef2ff" stop-opacity=".5"/><stop offset="1" stop-color="#eef2ff" stop-opacity="0"/></radialGradient>
<radialGradient id="gLamp"><stop offset="0" stop-color="#ffe2a0"/><stop offset=".3" stop-color="#ffbd5a" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<radialGradient id="gArena"><stop offset="0" stop-color="#e9f3ff" stop-opacity=".7"/><stop offset="1" stop-color="#cfe3ff" stop-opacity="0"/></radialGradient>
<linearGradient id="gMarble" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#e6dccb"/><stop offset=".45" stop-color="#f6efe3"/><stop offset="1" stop-color="#ddcfba"/></linearGradient>
<linearGradient id="gPlaza" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cdb08f"/><stop offset="1" stop-color="#a8825f"/></linearGradient>
<linearGradient id="gFlood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd27a" stop-opacity=".25"/><stop offset="1" stop-color="#ffc86b" stop-opacity=".85"/></linearGradient>
<linearGradient id="gUp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1cf" stop-opacity=".1"/><stop offset="1" stop-color="#ffe3a8" stop-opacity=".75"/></linearGradient>
<clipPath id="face"><rect x="140" y="48" width="82" height="218"/></clipPath>
<mask id="landB" style="mask-type:alpha" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="320"><use href="#sceneB"/></mask>
<mask id="landF" style="mask-type:alpha" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="320"><use href="#sceneF"/></mask>
</defs>""")

    # ---- sky
    s.append('<rect width="1200" height="240" fill="url(#gDay)"/>')
    s.append('<rect class="dusk" width="1200" height="240" fill="url(#gDusk)"/>')
    s.append('<rect class="night" width="1200" height="240" fill="url(#gNight)"/>')
    stars = []
    for i in range(85):
        x, y = rnd.uniform(0, 1200), rnd.uniform(4, 190)
        r = rnd.choice((.55, .7, .8, 1, 1.25))
        cls = ' class="tw1"' if i % 7 == 0 else (' class="tw2"' if i % 7 == 3 else "")
        stars.append('<circle%s cx="%.1f" cy="%.1f" r="%s" fill="#fff"/>' % (cls, x, y, r))
    s.append('<g class="stars">%s</g>' % "".join(stars))
    s.append('<g class="sun"><circle cx="600" cy="80" r="70" fill="url(#gSun)"/><circle cx="600" cy="80" r="21" fill="#ffd65e"/>'
             '<circle class="sunred" cx="600" cy="80" r="21" fill="#ff8a3a"/></g>')
    s.append('<g class="moon"><circle cx="600" cy="80" r="42" fill="url(#gMoon)"/><circle cx="600" cy="80" r="11" fill="#f2f1e6"/>'
             '<circle cx="597" cy="77" r="2.4" fill="#d9d8cb"/><circle cx="604" cy="84" r="1.7" fill="#d9d8cb"/></g>')
    s.append('<g class="clouds">'
             '<g class="d0" fill="#fff" opacity=".9"><ellipse cx="470" cy="58" rx="46" ry="11"/><ellipse cx="452" cy="50" rx="20" ry="12"/><ellipse cx="482" cy="47" rx="24" ry="14"/></g>'
             '<g class="d1" fill="#fff" opacity=".85"><ellipse cx="845" cy="40" rx="54" ry="10"/><ellipse cx="830" cy="33" rx="22" ry="11"/><ellipse cx="860" cy="31" rx="26" ry="13"/></g>'
             '<g class="d2" fill="#fff" opacity=".8"><ellipse cx="980" cy="105" rx="40" ry="8"/><ellipse cx="992" cy="99" rx="18" ry="9"/></g>'
             '</g>')
    s.append('<g class="streak"><g class="d1">'
             '<ellipse cx="420" cy="118" rx="120" ry="3.2" fill="#f1925a" opacity=".8"/>'
             '<ellipse cx="760" cy="132" rx="150" ry="3.6" fill="#e8744a" opacity=".75"/>'
             '<ellipse cx="930" cy="150" rx="110" ry="3" fill="#f6a25a" opacity=".8"/>'
             '<ellipse cx="560" cy="160" rx="90" ry="2.6" fill="#c85a6a" opacity=".6"/>'
             '<ellipse cx="1000" cy="122" rx="80" ry="2.6" fill="#d9666a" opacity=".6"/>'
             '</g></g>')

    # ---- landscape (masked by the tints)
    L = ['<g id="sceneB">']
    # far plateau and the coffee hills of the Alta Mogiana
    L.append('<path d="M0 204Q300 196 600 200T1200 197V260H0Z" fill="#7d93a3"/>')
    L.append('<path d="M0 224Q170 214 330 214Q520 203 700 210T1200 206V260H0Z" fill="#7b9254"/>')
    L.append('<path d="M640 222Q820 209 980 216T1200 214V260H640Z" fill="#6c8a45"/>')
    rows = []
    for i in range(7):
        rows.append('<path d="M%d %dQ%d %d %d %d" fill="none" stroke="#3f5c27" stroke-width="2" stroke-dasharray="2.5 3"/>'
                    % (10 + i * 6, 224 + i * 4, 330, 211 + i * 4, 700, 212 + i * 4))
        rows.append('<path d="M%d %dQ%d %d %d %d" fill="none" stroke="#3a5523" stroke-width="2" stroke-dasharray="2.5 3"/>'
                    % (700, 224 + i * 4, 880, 211 + i * 4, 1200, 219 + i * 4))
    L.append("".join(rows))
    farm = "".join('<circle cx="%d" cy="%d" r="1.1" fill="#ffd48a"/>' % (x, y)
                   for x, y in ((432, 210), (468, 213), (506, 208), (752, 215), (788, 219), (822, 214), (842, 221)))
    lights.append('<g class="w3">%s</g>' % farm)

    # colonial buildings
    L.append('<rect x="-4" y="213" width="150" height="50" fill="#efe0c6"/><path d="M-6 214H150L140 203H4Z" fill="#b45a3c"/>'
             '<rect x="-4" y="256" width="150" height="7" fill="#d9c7a8"/>')
    b, g = windows_row((10, 38, 66, 94, 122), 226, 12, 24, "#5b6874", "w1", "#ffc56a")
    L.append(b); lights.append(g)
    L.append('<rect x="1056" y="216" width="160" height="47" fill="#ece0c9"/><path d="M1052 217H1212L1202 205H1062Z" fill="#a9523a"/>')
    b, g = windows_row((1076, 1104, 1132, 1160), 228, 12, 23, "#5b6874", "w2", "#ffc56a")
    L.append(b); lights.append(g)

    # shoe factory (Franca, capital do calcado): sawtooth roof, chimney, shoe on the sign
    L.append('<rect x="262" y="212" width="148" height="50" fill="#c27d55"/>')
    L.append("".join('<path d="M262 %dH410" stroke="#a9653f" stroke-width=".6" opacity=".7"/>' % y for y in range(218, 262, 6)))
    for i in range(5):
        x0 = 262 + i * 29.6
        L.append('<path d="M%.1f 212V195L%.1f 212Z" fill="#87432e"/><path d="M%.1f 196V212" stroke="#a7c7d6" stroke-width="3"/>'
                 % (x0, x0 + 29.6, x0 + 1.5))
    L.append('<rect x="392" y="138" width="12" height="74" fill="#9a4c33"/><rect x="390" y="136" width="16" height="5" fill="#7a3a26"/>'
             '<rect x="392" y="160" width="12" height="3" fill="#7a3a26"/><rect x="392" y="186" width="12" height="3" fill="#7a3a26"/>')
    L.append("".join('<circle class="sm" style="animation-delay:%ss" cx="398" cy="130" r="6" fill="#ebe7e1"/>' % d
                     for d in (0, -2.4, -4.8)))
    # rooftop sign: a big leather oxford shoe on two posts, toe pointing right
    shoe = ('M4 34V15Q4 6 13 6H31Q35 6 37 10L45 20Q51 25 63 25L83 27Q99 29 99 37V38H4Z')
    L.append('<path d="M300 196V186M362 196V186" stroke="#3a2a20" stroke-width="2.4"/>'
             '<g transform="translate(282 145)">'
             '<path d="%s" fill="#7a4126"/>'
             '<path d="M37 10L45 20Q51 25 63 25L83 27Q95 28 98 33Q86 31 64 30Q48 29 41 21Z" fill="#94532f"/>'
             '<path d="M4 15Q4 6 13 6H31Q35 6 37 10L40 14Q24 12 8 16Z" fill="#5f311c"/>'
             '<path d="M39 13L46 12M41 16L48 15M43 19L50 18" stroke="#e8d5b0" stroke-width="1.1"/>'
             '<path d="M8 33Q40 31 63 31Q84 31 96 35" stroke="#c99a6a" stroke-width=".7" stroke-dasharray="2 1.6" fill="none"/>'
             '<path d="M66 27Q80 27 92 31" stroke="#c98a58" stroke-width="2" fill="none" opacity=".6"/>'
             '<path d="M2 38H100Q101 43 96 43H7Q2 43 2 38Z" fill="#2a170d"/><rect x="4" y="40" width="20" height="5" rx="1" fill="#1c0f08"/>'
             '</g>' % shoe)
    b, g = windows_row((270, 288, 306, 324, 342, 360), 243, 11, 11, "#5b6874", "w1", "#ffc56a", plain)
    L.append(b); lights.append(g)
    L.append('<rect x="384" y="240" width="18" height="22" fill="#5a3a2a"/>')

    # Pedrocao, the basketball arena (generic arena shape)
    L.append('<rect x="852" y="208" width="216" height="54" fill="#e1e4e8"/>')
    L.append("".join('<rect x="%d" y="214" width="3.5" height="48" fill="#c4c9d0"/>' % x for x in range(858, 1068, 15)))
    L.append('<path d="M842 210Q960 146 1078 210Z" fill="#a4afbc"/><rect x="840" y="207" width="240" height="7" fill="#7d8996"/>'
             '<path d="M870 202Q960 160 1050 202" stroke="#c6cfd9" stroke-width="2.4" fill="none"/>'
             '<path d="M900 190Q960 168 1020 190" stroke="#b5bfca" stroke-width="1.4" fill="none"/>')
    L.append('<circle cx="960" cy="193" r="12" fill="#e8762b" stroke="#3b2416" stroke-width="1.1"/>'
             '<path d="M948 193H972M960 181V205M951.5 184.5Q958 193 951.5 201.5M968.5 184.5Q962 193 968.5 201.5" stroke="#3b2416" stroke-width="1" fill="none"/>')
    b, g = windows_row((858,), 221, 204, 9, "#5b6874", "w2", "#ffd48a", plain)
    L.append(b)
    L.append('<rect x="934" y="238" width="52" height="24" fill="#47525d"/><rect x="926" y="233" width="68" height="6" fill="#e8762b"/>')
    lights.append('<g class="w2"><ellipse cx="960" cy="176" rx="140" ry="36" fill="url(#gArena)" opacity=".5"/>%s'
                  '<rect x="934" y="238" width="52" height="24" fill="#ffd48a" opacity=".8"/></g>' % g)

    # cathedral (Catedral de Nossa Senhora da Conceicao, simplified)
    body = ('<rect x="515" y="181" width="108" height="76"/><rect x="657" y="183" width="80" height="74"/>'
            '<rect x="620" y="98" width="40" height="159"/>')
    L.append('<g fill="#f1e5d1">%s</g>' % body)
    L.append('<rect x="620" y="98" width="6" height="159" fill="#e3d4bd"/><rect x="654" y="98" width="6" height="159" fill="#e3d4bd"/>')
    L.append('<path d="M510 183L522 165H622V183Z" fill="#9c4630"/><path d="M658 185V169H726L740 185Z" fill="#8f3f2b"/>')
    L.append('<path d="M622 100L640 36L658 100Z" fill="#b04f33"/><path d="M640 36L658 100H640Z" fill="#8d3b26"/>')
    L.append('<path d="M640 22V38M634 28H646" stroke="#6b3a26" stroke-width="2"/>')
    for x, top in ((617, 80), (655, 80), (512, 164), (735, 166), (618, 164), (657, 166)):
        L.append('<path d="M%d 100L%d %dL%d 100Z" fill="#e8dac3"/>' % (x, x + 4, top, x + 8)
                 if top == 80 else
                 '<path d="M%d %dL%d %dL%d %dZ" fill="#e8dac3"/>' % (x, top + 18, x + 4, top, x + 8, top + 18))
    L.append('<rect x="617" y="98" width="46" height="4" fill="#ded0b8"/><rect x="617" y="150" width="46" height="3" fill="#ded0b8"/>')
    b1, g1 = windows_row((626, 645), 108, 9, 24, "#4f5a66", "flood", "#ffcf7a", gothic)
    b2, g2 = windows_row((530, 552, 574, 596, 670, 692, 714), 200, 9, 26, "#5a6470", "w2", "#ffcf7a", gothic)
    b3, g3 = windows_row((634,), 186, 12, 30, "#4f5a66", "w1", "#ffd98f", gothic)
    L.extend((b1, b2, b3))
    L.append('<circle cx="640" cy="166" r="8" fill="#d9cab2" stroke="#b8a48a" stroke-width="1.2"/><circle cx="640" cy="166" r="3" fill="#8b7a66"/>')
    L.append(gothic(631, 230, 18, 27, "#6b4a3a"))
    L.append('<rect x="600" y="257" width="80" height="4" fill="#ddd0bb"/><rect x="606" y="261" width="68" height="3" fill="#cdbfa8"/>')
    lights.append('<g class="flood"><g fill="url(#gFlood)" opacity=".55">%s</g>'
                  '<path d="M622 100L640 36L658 100Z" fill="#ffcf7a" opacity=".25"/></g>' % body)
    lights.extend((g1, g2, g3))

    # everything below stands in front of the buildings: own group, own tint, own lights
    L.append("</g>")
    back, lights_back = L, lights
    L, lights = ['<g id="sceneF">'], []

    # palms and mid trees
    L.append(palm(462, 262, 452, 118, "sw1"))
    L.append(palm(500, 262, 497, 146, "sw2"))
    for cx, top, r in ((60, 205, 26), (545, 226, 20), (760, 222, 24), (705, 232, 18)):
        L.append(tree(cx, 262, top, r))
    # plaza
    L.append('<rect y="256" width="1200" height="64" fill="url(#gPlaza)"/>')
    L.append('<rect y="254" width="1200" height="7" fill="#6f8c3f"/><rect x="300" y="261" width="460" height="4" fill="#7d9a48"/>')
    L.append('<path d="M0 300Q600 286 1200 304" stroke="#e0c7a8" stroke-width="2" fill="none" opacity=".6"/>'
             '<path d="M260 320Q560 296 980 320" stroke="#e0c7a8" stroke-width="1.5" fill="none" opacity=".5"/>')
    # benches
    for bx, by in ((556, 284),):
        L.append('<rect x="%d" y="%d" width="38" height="3.5" fill="#5b3e28"/><rect x="%d" y="%d" width="38" height="3" fill="#6b4a30"/>'
                 '<path d="M%d %dV%dM%d %dV%d" stroke="#3d2a1c" stroke-width="2"/>'
                 % (bx, by, bx, by - 7, bx + 4, by, by + 7, bx + 34, by, by + 7))
    # lamp posts
    for lx, ly in ((420, 292), (955, 294)):
        L.append('<path d="M%d %dV%d" stroke="#2f2a26" stroke-width="2.4"/><rect x="%d" y="%d" width="8" height="10" rx="1.5" fill="#3a332c"/>'
                 '<path d="M%d %dL%d %dL%d %dZ" fill="#2f2a26"/>'
                 % (lx, ly, ly - 46, lx - 4, ly - 56, lx - 5, ly - 56, lx, ly - 61, lx + 5, ly - 56))
        lights.append('<g class="lamps"><circle cx="%d" cy="%d" r="30" fill="url(#gLamp)"/><rect x="%d" y="%d" width="6" height="8" rx="1" fill="#ffe6a6"/>'
                      '<ellipse cx="%d" cy="%d" rx="34" ry="5" fill="#ffc86b" opacity=".22"/></g>'
                      % (lx, ly - 51, lx - 3, ly - 55, lx, ly + 2))
    # basketball hoop with a bouncing ball
    L.append('<path d="M1124 306V222M1124 226H1112" stroke="#3a3f46" stroke-width="3"/>'
             '<rect x="1086" y="206" width="26" height="20" fill="#f5f5f2" stroke="#3a3f46" stroke-width="1"/>'
             '<rect x="1093.5" y="212" width="11" height="9" fill="none" stroke="#e8762b" stroke-width="1.2"/>'
             '<path d="M1090 228L1093 240M1099 229V241M1108 228L1105 240M1091.5 234.5H1106.5" stroke="#f2f2f2" stroke-width=".8"/>'
             '<ellipse cx="1099" cy="227.5" rx="9" ry="2.1" fill="none" stroke="#e8762b" stroke-width="1.9"/>')
    L.append('<ellipse class="bsh" cx="1072" cy="306" rx="8" ry="2" fill="#000"/>'
             '<g class="ball"><circle cx="1072" cy="298" r="7.5" fill="#e8762b" stroke="#3b2416" stroke-width=".8"/>'
             '<path d="M1064.5 298H1079.5M1072 290.5V305.5M1066.5 293Q1070.5 298 1066.5 303M1077.5 293Q1073.5 298 1077.5 303" stroke="#3b2416" stroke-width=".7" fill="none"/></g>')

    # Fonte Luminosa
    fx, fy = FOUNTAIN
    L.append('<ellipse cx="%d" cy="%d" rx="60" ry="11" fill="#d6c6ae"/><ellipse cx="%d" cy="%d" rx="52" ry="7.5" fill="#7fb0c6"/>'
             '<rect x="%d" y="%d" width="8" height="10" fill="#cdbca2"/><ellipse cx="%d" cy="%d" rx="12" ry="3" fill="#d6c6ae"/>'
             % (fx, fy, fx, fy - 1, fx - 4, fy - 14, fx, fy - 14))
    jets = ('<path d="M%d %dQ%d %d %d %dQ%d %d %d %dZ"/>' % (fx - 2.5, fy - 14, fx - 1, fy - 60, fx, fy - 62, fx + 1, fy - 60, fx + 2.5, fy - 14)
            + "".join('<path d="M%d %dQ%d %d %d %d" fill="none" stroke-width="2"/>' % (fx, fy - 14, fx + d * 14, fy - 46, fx + d * 32, fy - 4)
                      for d in (-1, 1))
            + "".join('<path d="M%d %dQ%d %d %d %d" fill="none" stroke-width="1.6"/>' % (fx, fy - 14, fx + d * 8, fy - 34, fx + d * 18, fy - 4)
                      for d in (-1, 1)))
    L.append('<g class="jet" fill="#eef8fc" stroke="#eef8fc" opacity=".9">%s</g>' % jets)
    lights.append('<g class="fount"><g class="hue"><ellipse cx="%d" cy="%d" rx="50" ry="7" opacity=".55"/>'
                  '<g class="jet">%s</g></g></g>' % (fx, fy - 1, jets))

    # Relogio do Sol: marble pillar with a vertical dial
    L.append('<rect x="112" y="285" width="148" height="12" fill="#ddd0bc"/><rect x="124" y="275" width="124" height="11" fill="#e6dac7"/>'
             '<rect x="136" y="266" width="100" height="10" fill="#efe5d5"/>')
    L.append('<rect x="140" y="48" width="82" height="218" fill="url(#gMarble)"/><path d="M222 48L236 56V266H222Z" fill="#c8b69d"/>'
             '<path d="M140 48H222L236 56H154Z" fill="#f8f3ea"/>')
    L.append('<path d="M150 70Q170 120 158 170T176 250M200 60Q190 130 210 190M168 200Q190 215 214 236" stroke="#cfc2ae" stroke-width=".8" fill="none"/>')
    px, py = DIAL
    dial = ['<path d="M143 %dA38 38 0 0 0 219 %d" fill="none" stroke="#8a7a66" stroke-width="1"/>' % (py, py),
            '<path d="M148 %dA33 33 0 0 0 214 %d" fill="none" stroke="#a89880" stroke-width=".6"/>' % (py, py)]
    for k in range(-6, 7):
        a = math.radians(k * 15)
        x1, y1 = px + 9 * math.sin(a), py + 9 * math.cos(a)
        x2, y2 = px + 38 * math.sin(a), py + 38 * math.cos(a)
        dial.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#8a7a66" stroke-width="%s"/>' % (x1, y1, x2, y2, ".9" if k % 3 == 0 else ".5"))
    L.append("".join(dial))
    L.append('<g clip-path="url(#face)"><g class="shop"><path class="shrot" d="M%d %dL%d %dL%d %dZ" fill="#3b2c1f"/></g></g>'
             % (px - 1.5, py, px - 5, py + 46, px + 5, py + 46))
    L.append('<path d="M%d %dL%d %dL%d %dZ" fill="#5b3b26"/><path d="M%d %dL%d %d" stroke="#8a5f3e" stroke-width="1"/>'
             % (px, py - 3, px + 30, py + 14, px, py + 7, px, py - 3, px + 30, py + 14))
    lights.append('<g class="flood"><path d="M140 120H222V266H140Z" fill="url(#gUp)" opacity=".55"/>'
                  '<ellipse cx="186" cy="296" rx="70" ry="6" fill="#ffd994" opacity=".25"/></g>')

    # foreground: big tree on the left, ipe amarelo on the right
    L.append('<path d="M-6 320C4 240 18 160 30 70C34 40 60 20 120 6L124 14C72 30 52 50 48 80C40 170 34 250 30 320Z" fill="#4a3424"/>')
    L.append('<path d="M40 90C80 70 130 64 190 30" stroke="#4a3424" stroke-width="7" fill="none"/>')
    for cx, cy, r in ((20, 22, 56), (95, -4, 52), (175, -10, 48), (255, 2, 40), (318, -14, 34), (-6, 100, 40), (22, 150, 28), (230, 34, 22)):
        L.append(canopy(cx, cy, r, "#2e4a25", "#3f6230", "#86a85a"))
    L.append(coffee_branch((-14, 334), (40, 266), (160, 262), 5, 44, rnd))
    L.append(coffee_branch((-16, 296), (16, 236), (92, 210), 4, 36, rnd))
    L.append(coffee_branch((470, 340), (390, 300), (276, 302), 4, 40, rnd))
    L.append('<path d="M1158 320C1150 260 1146 210 1140 170C1132 130 1112 105 1090 88L1096 82C1122 98 1140 120 1148 150'
             'C1152 120 1166 90 1186 64L1194 70C1174 96 1160 130 1158 168C1160 220 1166 270 1172 320Z" fill="#4e3626"/>')
    for cx, cy, r in ((1082, 78, 34), (1130, 40, 38), (1190, 30, 34), (1060, 130, 26), (1112, 112, 28), (1190, 100, 30), (1150, 150, 22), (1210, 160, 22)):
        L.append(canopy(cx, cy, r, "#e49a1f", "#f4b934", "#ffe08a"))
    petals = []
    for i, (x, y, dl) in enumerate(((1070, 150, 0), (1110, 160, -2.2), (1150, 175, -4.4), (1090, 120, -6.1), (1130, 140, -8.3), (1180, 170, -9.6))):
        petals.append('<ellipse class="pt" style="animation-delay:%ss" cx="%d" cy="%d" rx="2.6" ry="1.5" fill="#f7c443"/>' % (dl, x, y))
    L.append("".join(petals))
    L.append("</g>")

    # ---- each layer: landscape, tints masked to it, then its lights on top
    for group, mask, glow in ((back, "landB", lights_back), (L, "landF", lights)):
        s.extend(group)
        s.append('<rect class="twarm" width="1200" height="320" fill="#ff7a32" mask="url(#%s)"/>' % mask)
        s.append('<rect class="tnight" width="1200" height="320" fill="#08112d" mask="url(#%s)"/>' % mask)
        s.append("".join(glow))
    s.append("</svg>")
    return "\n".join(s) + "\n"


TITLE = ("Franca, São Paulo, through a day and a night: the 1887 sundial in Praça Nossa Senhora da Conceição "
         "casts a moving shadow, the cathedral and the Fonte Luminosa light up, and coffee hills fade into the dark")

if __name__ == "__main__":
    out = sys.argv[1]
    for name, phase in (("franca-day.svg", 6), ("franca-night.svg", 62)):
        with io.open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(build(phase, TITLE))
        print(name, os.path.getsize(os.path.join(out, name)))
