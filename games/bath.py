"""Scrub the muddy puppy, rinse, and dry. Only the stick is needed."""
import math
import random

import art
import core
from core import C, INK, SUN, W, H, center, controls, feet, frame, now, panel, px, say, screen, sfx

from .common import hero, win


def mud(size):
    p = art.Pen(size, size)
    for x, y, r in ((.5, .5, .3), (.27, .43, .17), (.72, .6, .19), (.53, .23, .15), (.4, .74, .16)):
        p.dot(C["d"], x * size, y * size, r * size)
    p.box(C["O"], .35 * size, .35 * size, size // 8, size // 8)
    return p.done()


def room():
    s = core.canvas(color=C["l"])
    for x in range(0, W, 24):
        for y in range(0, 200, 24):
            px.fill(s, C["c"], (x, y, 22, 22)), px.fill(s, C["w"], (x + 2, y + 2, 4, 2))
    px.fill(s, C["n"], (0, 208, W, 62)), px.fill(s, INK, (0, 206, W, 2))
    for y in range(4):
        for x in range(-(y % 2) * 30, W, 60):
            px.fill(s, C["O"], (x, 208 + y * 16, 2, 16))
        px.fill(s, C["O"], (0, 208 + y * 16, W, 2))
    return s.convert()


def tub():
    p = art.Pen(300, 92)
    p.poly(C["l"], (18, 16), (282, 16), (252, 80), (48, 80)), p.poly(C["b"], (24, 66), (276, 66), (252, 80), (48, 80))
    p.box(C["c"], 6, 4, 288, 14), p.box(C["w"], 10, 6, 280, 2), p.box(C["b"], 6, 18, 288, 2)
    p.box(C["y"], 60, 80, 14, 10), p.box(C["y"], 226, 80, 14, 10), p.box(C["w"], 40, 30, 6, 22), p.box(C["w"], 50, 30, 4, 8)
    return p.done()


def play(level):
    bg, bath = room(), tub()
    mid, py = W / 2, 222
    places = [(-26, -114), (24, -116), (-48, -92), (50, -92), (-2, -98), (0, -70), (-28, -72), (30, -70),
              (-56, -74), (57, -74), (12, -84), (-20, -92)]
    random.shuffle(places)
    spots = [{"x": mid + x, "y": py + y, "left": 1.0, "turn": random.randrange(3)} for x, y in places[:(7, 9, 12)[level - 1]]]
    sizes = [mud(s) for s in (16, 26, 36, 46)]
    foam = [art.thing("foam", s) for s in (18, 28, 38, 46)]
    drops = [art.thing("drop", s) for s in (10, 14, 18, 22)]
    x, y = 100.0, 120.0
    bits = core.Bits()
    big = art.friend("puppy", "stand", 0, 176)
    glad = art.friend("puppy", "cheer", 0, 176)
    for stage, (tool, line, pics) in enumerate((("sponge", "how_bath", sizes), ("shower", "bath_rinse", foam),
                                                ("towel", "bath_dry", drops))):
        say(line)
        for s in spots:
            s["left"] = 1.0
        idle = rub = 0
        while any(s["left"] > 0 for s in spots):
            dx, dy = controls.x, controls.y
            k = 3.6 / (math.hypot(dx, dy) or 1)
            x, y = max(20, min(W - 20, x + dx * k)), max(24, min(H - 40, y + dy * k))
            idle += 1
            touching = False
            for s in spots:
                if s["left"] > 0 and (dx or dy or controls.held("a")) and math.hypot(s["x"] - x, s["y"] - y) < 34:
                    touching = True
                    s["left"] -= .05 if stage else .034
                    idle = 0
                    if s["left"] <= 0:
                        sfx("pop")
                        bits.burst(s["x"], s["y"], [C["w"], C["l"]], 10, 2.5)
            rub += touching
            if touching and rub % 14 == 1:
                sfx("scrub", .4)
            screen.blit(bg, (0, 0))
            wag = 2 * round(math.sin(now() * .3)) if touching else 0
            feet(glad if touching or stage == 2 else big, mid + wag, py + 12)
            for s in spots:
                if stage == 0 and s["left"] <= 0:       # soap stays for the shower
                    center(foam[2], s["x"], s["y"])
                if stage == 1 and s["left"] <= 0:
                    center(drops[1], s["x"], s["y"])
                if s["left"] > 0:
                    grow = 1 if idle > 260 and now() % 30 < 15 else 0
                    center(pics[min(3, int(s["left"] * 3) + grow)], s["x"], s["y"])
            px.blit(screen, bath, (mid - 150, 166))
            for i in range(9):
                center(foam[1 + i % 3], mid - 120 + i * 30, 172 + 2 * math.sin(now() * .05 + i))
            feet(hero("cheer" if touching else "stand", now() // 10 if touching else 0, 84), 48, 258)
            for i, t in enumerate(("sponge", "shower", "towel")):
                panel((W - 50, 10 + i * 46, 42, 42), C["x"] if i == stage else C["l"], SUN if i == stage else None)
                center(art.thing(t if i >= stage else "check", 30), W - 29, 31 + i * 46)
            if tool == "shower":
                for i in range(5):
                    f = (now() * 5 + i * 13) % 50
                    px.line(screen, C["b"], (x - 16 + i * 7, y + f - 4), (x - 17 + i * 7, y + f + 4), 2)
            center(art.thing(tool, 58), x, y + (2 * math.sin(now() * .5) if touching else 0) - (18 if tool == "shower" else 0))
            bits.draw()
            frame()
        sfx("match")
    win("puppy")
