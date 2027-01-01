"""who is in the school"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine3d"))
from cel import *
from cel import _img
cap = lambda hl, g=.085: head_mesh(SH, g, hl, 72, 48)
E = ellipsoid
def hero_hair(n): return [(clay(n + "h", [cap((.178, .03, -.16), .075)] + locks(SH, [(-30, .20, 52, .235, .058, .05), (-50, .17, 0, .285, .05, .04), (60, .19, 86, .02, .042, .03), (-60, .19, -88, .0, .042, .03)], 1.06) +
    [tube([(-.03, -.17, .255), (-.045, -.245, .315), (.005, -.275, .375), (.085, -.255, .395), (.150, -.215, .355)], [.062, .060, .052, .036, .010], 14), tube([(-.10, -.10, .27), (-.135, -.14, .33), (-.11, -.16, .385), (-.05, -.15, .41)], [.055, .046, .030, .009], 12), tube([(.05, .05, .29), (.06, .09, .36), (.11, .13, .385)], [.05, .032, .008], 12)], .0095, 4, .35), None)]
def brad_hair(n): return [(clay(n + "h", [cap((.16, .0, -.13), .07), E((.235, .18, .085), (.0, -.05, .275))] + [tube([(x - .03, y, .27), (x + .01, y - .055, .345), (x + .07, y - .06, .375), (x + .135, y - .02, .345)], [.075, .066, .044, .008], 14) for x, y in ((-.17, -.10), (-.08, -.16), (.02, -.17), (.11, -.12))] + [tube([(x, .04, .28), (x + .05, .03, .35), (x + .12, .06, .36)], [.07, .05, .008], 12) for x in (-.13, .0, .11)], .0095, 4, .4), None)]
def puffs(n): return [(clay(n + "h", [cap((.165, .04, -.15), .06)], .0095, 4, .35), None), (clay(n + "p", [E(r, c) for q in (-1, 1) for r, c in ((.115, (q * .29, .05, .24)), (.07, (q * .36, .02, .30)), (.07, (q * .36, .06, .17)), (.07, (q * .25, .02, .33)))], .0105, 5, .4), None), (to_mesh("tie", join([E((.045, .045, .030), (q * .225, .03, .175)) for q in (-1, 1)])), "#ff5a36")]
def longhair(n): return [(clay(n + "h", [cap((.155, -.02, -.24), .085), E((.265, .125, .33), (0, .155, -.16)), E((.085, .10, .25), (-.265, .05, -.16)), E((.085, .10, .25), (.265, .05, -.16))] + locks(SH, [(5, .25, -58, .05, .055, .03), (5, .25, 55, .06, .055, .03)], 1.07), .0105, 5, .35), None)]
def curls(n):
    r = random.Random(4); P = [cap((.15, .03, -.12), .06)]
    for _ in range(46):
        a, e = r.uniform(0, TAU), r.uniform(.35, 1.45); v = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        if v[1] < -.55 and v[2] < .62: continue
        P.append(E(r.uniform(.052, .078), tuple(v * .335)))
    return [(clay(n + "h", P, .0105, 4, .35), None)]
def bob(n): return [(clay(n + "h", [cap((.10, -.16, -.22), .095), E((.30, .17, .20), (0, .10, -.10))], .0105, 6, .35), None)]
def beanie(n): return [(clay(n + "h", [cap((.11, .0, -.15), .05)] + locks(SH, [(-30, .14, -60, .02, .045), (25, .15, 50, .05, .04)], 1.05), .0105, 4, .4), None), (clay(n + "c", [head_mesh(SH, .13, (.155, .12, .05), 72, 48), E(.055, (0, .0, .36))], .0105, 6, .4), "#ff7a1a"), (to_mesh("br", tube([(.325 * math.sin(t), -.312 * math.cos(t), .135 - .045 * (1 - math.cos(t)) / 2) for t in np.linspace(0, TAU, 40)], .034, 12)), "#ffe9c9")]
def bun(n): return [(clay(n + "h", [cap((.15, .02, -.14), .075), E(.125, (0, .08, .36))] + locks(SH, [(0, .26, -62, .04, .05, .03), (0, .26, 60, .05, .05, .03)], 1.06), .0105, 5, .35), None)]
def glasses(col):
    def f(s):
        for q in (-1, 1): s.add(f"gl{q}", to_mesh("gl", tube([(q * .108 + .094 * math.cos(t), -.285 + .0 - .012 * math.sin(t) ** 2 - .03 * (1 - abs(q * .108 + .094 * math.cos(t)) / .2), .022 + .108 * math.sin(t)) for t in np.linspace(0, TAU, 36)], .0095, 8)), cel(col), s.neck, .5)
    return f
def hero_extra(s):
    def p(c, w, h):
        c.set_source_rgb(*hexc("#2f8cff")); c.rectangle(w * .1, h * .1, w * .8, h * .8); c.fill(); c.set_source_rgb(*hexc(INKC)); c.set_line_width(w * .045); c.set_line_cap(1); c.rectangle(w * .1, h * .1, w * .8, h * .8); c.stroke(); c.set_line_width(w * .04); c.set_source_rgb(*hexc("#ffffff"))
        for i in range(4):
            for a, b in (((.2 + .2 * i, .02), (.2 + .2 * i, .19)), ((.2 + .2 * i, .81), (.2 + .2 * i, .98)), ((.02, .2 + .2 * i), (.19, .2 + .2 * i)), ((.81, .2 + .2 * i), (.98, .2 + .2 * i))): c.move_to(a[0] * w, a[1] * h); c.line_to(b[0] * w, b[1] * h); c.stroke()
    s.patch("pt", .092, .90, .074, .074, flat("#ffffff", "patch", _img("patch", 160, 160, p), alpha=True))
    s.pack = [s.add("pk", clay("pk", [rbox((.30, .13, .38), (0, .235, .87), .05), rbox((.22, .05, .17), (0, .315, .79), .03)], .011, 6, .4), cel("#ff4a2e"), s.body)]
    for q in (-1, 1): s.pack.append(s.add(f"sp{q}", to_mesh("sp", tube([(q * .105, .13, 1.06), (q * .115, .02, 1.098), (q * .125, -.085, 1.055), (q * .145, -.122, .96), (q * .165, -.098, .84), (q * .178, -.02, .76)], .019, 12)), cel("#d9341c"), s.body, .7))
def brad_extra(s):
    def p(c, w, h): c.select_font_face("Anton"); c.set_font_size(h * .95); e = c.text_extents("B"); c.move_to(w / 2 - e.width / 2 - e.x_bearing, h * .87); c.text_path("B"); c.set_source_rgb(*hexc(INKC)); c.set_line_width(h * .12); c.set_line_join(1); c.stroke_preserve(); c.set_source_rgb(*hexc("#ffd23a")); c.fill()
    s.patch("B", .105, .93, .115, .125, flat("#ffffff", "Bp", _img("Bp", 200, 220, p), alpha=True)); s.decal("zip", lambda u: (0, .60 + .46 * u), .005, INKC)
CAST = dict(
    hero=lambda: Kid("hero", hair=hero_hair, hairc="#7a3c16", top="#ffc60a", topsh="#e08e06", pants="#2b3a78", shoes="#ffffff", hood=True, extra=hero_extra, iris="#17a34a"),
    brad=lambda: Kid("brad", skin="#f2ad7c", hair=brad_hair, hairc="#ffd65c", brow="#c98a1c", top="#c4203a", sleeves="#fff0d2", cuff="#c4203a", pants="#3a4150", shoes="#f4f4f4", h=1.17, wide=1.42, iris="#2f8fe0", extra=brad_extra, es=.86),
    hero_s=lambda: Kid("hero_s", hair=hero_hair, hairc="#7a3c16", top="#ffc60a", topsh="#e08e06", pants="#2b3a78", shoes="#ffffff", hood=True, iris="#17a34a", h=.66),
    brad_s=lambda: Kid("brad_s", skin="#f2ad7c", hair=brad_hair, hairc="#ffd65c", brow="#c98a1c", top="#c4203a", sleeves="#fff0d2", cuff="#c4203a", pants="#3a4150", shoes="#f4f4f4", h=.78, wide=1.2, iris="#2f8fe0", es=.9),
    puff=lambda: Kid("puff", skin="#8a5230", hair=puffs, hairc="#2b1714", top="#35b6ff", pants="#ff7f50", shoes="#fff2c4", h=.90, iris="#7a4a20", lash=True),
    red=lambda: Kid("red", skin="#ffd3b0", hair=longhair, hairc="#e8571f", top="#3fae5a", skirt="#2f6b3c", pants="#ffd3b0", shoes="#3b2a24", h=.97, iris="#3f9e5a", lash=True),
    curl=lambda: Kid("curl", skin="#c98352", hair=curls, hairc="#3a1f16", top="#ff8a3c", pants="#4f6fb0", shoes="#ffffff", h=.99, iris="#6b4420"),
    bob=lambda: Kid("bob", skin="#ffdcb8", hair=bob, hairc="#26222e", top="#ff6f91", pants="#3f4c7a", shoes="#ffe27a", h=.94, iris="#4a3a30", lash=True, extra=glasses("#e02d3c")),
    bean=lambda: Kid("bean", skin="#e9a878", hair=beanie, hairc="#54301c", top="#7ec850", pants="#5a4636", shoes="#e9e4da", h=1.03, iris="#3a7ab0"),
    bun=lambda: Kid("bun", skin="#a8683f", hair=bun, hairc="#1f1820", top="#fff3df", pants="#c93f5a", shoes="#2f2f3f", h=.96, iris="#5a3a20", lash=True))
