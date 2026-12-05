#!/usr/bin/env python3
"""Converts the compiled LCARS ship scene (source/lcars-ship.ops.json: the 'create' ops of the
'lcars' scene) to an SVG with exact geometry. Element ids are the op ids, so the layout can
anchor to them. Elbows use the renderer's shape: a vertical bar of width `side`, a horizontal
bar of height `bar`, outer corner `ro`, inner corner `ri` (gfx/build.ts, shape type 6)."""
import json, math, sys

def col(v, default="#ffffff"):
    return v if isinstance(v, str) else default

def rrect(x, y, w, h, r):
    """Rounded rect; r is a number or [tl, tr, br, bl]."""
    rs = r if isinstance(r, list) else [r, r, r, r]
    tl, tr, br, bl = [min(float(v), w / 2, h / 2) for v in rs]
    return (f"M{x+tl},{y} H{x+w-tr} " + (f"A{tr},{tr} 0 0 1 {x+w},{y+tr} " if tr else "") +
            f"V{y+h-br} " + (f"A{br},{br} 0 0 1 {x+w-br},{y+h} " if br else "") +
            f"H{x+bl} " + (f"A{bl},{bl} 0 0 1 {x},{y+h-bl} " if bl else "") +
            f"V{y+tl} " + (f"A{tl},{tl} 0 0 1 {x+tl},{y} " if tl else "") + "Z")

def elbow(x, y, w, h, ro, ri, bar, side, corner):
    # local L-shape, top-left origin: outer corner ro at (0,0), inner corner ri at (side, bar)
    fx = -1 if "r" in corner else 1
    fy = -1 if "b" in corner else 1
    def P(px, py):
        return (x + (px if fx > 0 else w - px), y + (py if fy > 0 else h - py))
    flip = (fx * fy) < 0
    s_out = 0 if flip else 1
    s_in = 1 if flip else 0
    pts = [
        ("M", P(ro, 0)), ("H", P(w, 0)[0]), ("V", P(0, bar)[1] if False else None),
    ]
    # Build with explicit coordinates for readability.
    a = P(ro, 0); b = P(w, 0); c = P(w, bar); d = P(side + ri, bar)
    e = P(side, bar + ri); f = P(side, h); g = P(0, h); k = P(0, ro)
    return (f"M{a[0]},{a[1]} L{b[0]},{b[1]} L{c[0]},{c[1]} L{d[0]},{d[1]} "
            f"A{ri},{ri} 0 0 {s_in} {e[0]},{e[1]} L{f[0]},{f[1]} L{g[0]},{g[1]} "
            f"L{k[0]},{k[1]} A{ro},{ro} 0 0 {s_out} {a[0]},{a[1]} Z")

def arc(x, y, r0, r1, a0, a1):
    def pt(r, a):
        t = math.radians(a)
        return x + r * math.sin(t), y - r * math.cos(t)
    large = 1 if abs(a1 - a0) > 180 else 0
    p0, p1 = pt(r1, a0), pt(r1, a1)
    q1, q0 = pt(r0, a1), pt(r0, a0)
    return (f"M{p0[0]},{p0[1]} A{r1},{r1} 0 {large} 1 {p1[0]},{p1[1]} "
            f"L{q1[0]},{q1[1]} A{r0},{r0} 0 {large} 0 {q0[0]},{q0[1]} Z")

ANCHOR = {"left": "start", "center": "middle", "right": "end"}

def element(o):
    t, i, p = o.get("type"), o.get("id"), o.get("props", {})
    fill = col(p.get("fill"), "none")
    if t == "rect":
        return f'<path id="{i}" d="{rrect(p.get("x",0), p.get("y",0), p["w"], p["h"], p.get("r", 0))}" fill="{fill}"/>'
    if t == "elbow":
        return f'<path id="{i}" d="{elbow(p["x"], p["y"], p["w"], p["h"], p["ro"], p["ri"], p["bar"], p["side"], p.get("corner","tl"))}" fill="{fill}"/>'
    if t == "circle":
        return f'<circle id="{i}" cx="{p.get("x", p.get("cx", 0))}" cy="{p.get("y", p.get("cy", 0))}" r="{p["r"]}" fill="{fill}"/>'
    if t == "ellipse":
        rx = p.get("rx", 10); return f'<ellipse id="{i}" cx="{p.get("x", p.get("cx", 0))}" cy="{p.get("y", p.get("cy", 0))}" rx="{rx}" ry="{p.get("ry", rx)}" fill="{fill}"/>'
    if t == "line":
        return f'<line id="{i}" x1="{p["x1"]}" y1="{p["y1"]}" x2="{p["x2"]}" y2="{p["y2"]}" stroke="{col(p.get("stroke"))}" stroke-width="{p.get("strokeWidth", 2)}" stroke-linecap="round"/>'
    if t == "polygon":
        pts = p.get("points", [])
        pairs = " ".join(f"{pts[k]},{pts[k+1]}" for k in range(0, len(pts) - 1, 2))
        return f'<polygon id="{i}" points="{pairs}" fill="{fill}"/>'
    if t == "arc":
        return f'<path id="{i}" d="{arc(p["x"], p["y"], p.get("r0", 0), p.get("r1", 20), p.get("a0", 0), p.get("a1", 360))}" fill="{fill}"/>'
    if t == "text":
        size = p.get("size", 24)
        return (f'<text id="{i}" x="{p["x"]}" y="{p["y"]}" font-family="Antonio, sans-serif" '
                f'font-size="{size}" font-weight="{p.get("weight", 500)}" fill="{fill}" '
                f'text-anchor="{ANCHOR.get(p.get("align", "left"), "start")}">{p.get("text", "")}</text>')
    if t == "button":
        return (f'<g id="{i}"><path d="{rrect(p["x"], p["y"], p["w"], p["h"], p.get("r", 0))}" fill="{fill}"/>'
                f'<text x="{p["x"] + p["w"]/2}" y="{p["y"] + p["h"]/2 + p.get("size", 24)*0.35}" '
                f'font-family="Antonio, sans-serif" font-size="{p.get("size", 24)}" text-anchor="middle" '
                f'fill="{col(p.get("color"), "#000000")}">{p.get("text", "")}</text></g>')
    # Live widgets (radar, graph, planet, starfield, shader, image, emitter): a named bounding
    # group, so the layout can place the live widget there. Their drawing is the client's.
    if "x" in p and "y" in p and "w" in p and "h" in p:
        return f'<g id="{i}" data-live="{t}"><rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="{p["h"]}" fill="none" stroke="none"/></g>'
    if "x" in p and "y" in p and "r" in p:
        return f'<g id="{i}" data-live="{t}"><circle cx="{p["x"]}" cy="{p["y"]}" r="{p["r"]}" fill="none" stroke="none"/></g>'
    return f'<g id="{i}" data-live="{t}"/>'

def main(src, out):
    ops = json.load(open(src))["ops"]
    scene = "lcars"
    creates = [o for o in ops if o.get("op") == "create" and o.get("scene", scene) == scene]
    body = []
    skipped = []
    seen = {}
    for o in creates:
        try:
            el = element(o)
            i = o.get("id")
            if i in seen:
                # duplicate op ids: suffix the repeats so every id in the SVG is unique
                seen[i] += 1
                el = el.replace(f'id="{i}"', f'id="{i}-{seen[i]}"', 1)
            else:
                seen[i] = 1
            body.append("  " + el)
        except KeyError as e:
            skipped.append((o.get("id"), o.get("type"), str(e)))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900">\n'
           '  <!-- Generated by tools/ops-to-svg.py from source/lcars-ship.ops.json (the CMCP LCARS\n'
           '       ship scene, creates in z-order). Element ids are the op ids. -->\n'
           '  <rect x="0" y="0" width="1600" height="900" fill="#000000"/>\n' + "\n".join(body) + "\n</svg>\n")
    open(out, "w").write(svg)
    print(f"{len(body)} elements written to {out}; skipped {len(skipped)}")
    for s in skipped[:10]: print("  skipped", s)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "source/lcars-ship.ops.json",
         sys.argv[2] if len(sys.argv) > 2 else "art/bridge-frame.svg")
