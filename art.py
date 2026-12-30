"""Every picture in the game, on a screen of 240 x 135 dots.

The characters and small things come from sprites.py. Houses and scenery are drawn with plain shapes,
without smooth edges, and only in the colors of the palette. Each picture is made once and kept.
"""
import math
import random
from functools import lru_cache

import pygame

from sprites import HALF, PALETTE, WHOLE

C = {letter: tuple(bytes.fromhex(color)) for letter, color in PALETTE.items()}
INK, SUN, WHITE, PINK = C["f"], C["y"], C["w"], C["p"]
RAINBOW = [C[c] for c in "royalbv"]

#          the color, a darker one, a lighter one
FUR = {"orange": "nox", "gray": "Gzs", "white": "wsw", "black": "zfG", "cream": "xnw", "brown": "Odn", "pink": "pqh",
       "purple": "uvw", "blue": "lbc", "mint": "maw"}
COLORS = {k: C[v[0]] for k, v in FUR.items()}
COLORS.update({"green": C["a"], "yellow": C["y"], "red": C["r"], "teal": C["t"]})
EYE = {"green": "a", "blue": "b", "yellow": "Y", "purple": "v", "teal": "t", "pink": "q", "brown": "O"}
CAPE = {"pink": "qR", "purple": "vV", "red": "rR", "blue": "bB", "yellow": "yY", "green": "aA", "teal": "tT", "orange": "od"}
KINDS = ["tabby", "fluffy", "calico", "siamese", "tuxedo", "fold", "plain"]
FURS, EYES, CAPES = list(FUR), list(EYE), list(CAPE)
MASKS = ["band", "heart", "star", "none"]


def rows(name):
    if name in WHOLE:
        return WHOLE[name].strip("\n").splitlines()
    return [row + row[::-1] for row in HALF[name].strip("\n").splitlines()]


class Dots:
    """A small picture made of letters, so parts can be put on top of each other."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.dot = {}

    def put(self, lines, x, y, swap=None, only=None, flip=False):
        """swap changes letters. only paints just where these letters are now."""
        lines = rows(lines) if isinstance(lines, str) else lines
        for j, line in enumerate(lines):
            for i, c in enumerate(line[::-1] if flip else line):
                if c != "." and (only is None or self.dot.get((x + i, y + j), " ") in only):
                    self.dot[x + i, y + j] = (swap or {}).get(c, c)

    def picture(self, colors, size=1):
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for (x, y), c in self.dot.items():
            if 0 <= x < self.w and 0 <= y < self.h:
                s.set_at((x, y), C[colors.get(c, c)])
        if size > 1:
            s = pygame.transform.scale(s, (self.w * size, self.h * size))
        return s.convert_alpha()


def times(size):
    """How big a dot is, for a size in half dots."""
    return 1 if size < 88 else 2 if size < 145 else 3


# ---------------------------------------------------------------- the hero

EYES_OPEN = [".ff.", "fwff", "ffff", "f55f", ".55."]
FEET = [((0, 0), (0, 0)), ((-1, -2), (1, 0)), ((0, 0), (0, 0)), ((-1, 0), (1, -2))]


def cat_dots(look, pose, step, hero):
    d = Dots(44, 34)
    kind = look["kind"]
    hx, hy = 11, 9                  # the left top of her head
    by = hy + 15                    # and of her body
    bob = 1 if step % 2 and pose != "jump" else 0
    up = pose in ("cheer", "hug")
    jump = pose == "jump"
    if hero:
        d.put("cape_fly" if jump or step % 2 else "cape", hx - 8, by - (1 if not jump else 3))
    d.put("tail_fluffy" if kind == "fluffy" else "tail", hx - 3 - (step % 4 == 1), by - 3 - bob)
    if kind == "tabby":
        d.put(["DDDD", "....", "....", "DDDD"], hx - 3, by - 2 - bob, only="T")
    if jump:
        spots = ((3, by + 6, -4, -1), (14, by + 5, 3, -1))
    else:
        spots = tuple((x, by + 7, *f) for x, f in zip((5, 12), FEET[step % 4]))
    for x, y, dx, dy in spots:
        d.put("foot", hx + x + dx, y + dy)
    d.put("cat_body_up" if up or jump else "cat_body", hx, by - bob)
    if kind == "tabby":
        d.put(["DD", "..", "DD"], hx + 6, by + 1 - bob, only="F")
        d.put(["DD", "..", "DD"], hx + 14, by + 1 - bob, only="F")
    if kind == "calico":
        d.put(["DDDD"] * 4, hx + 4, by + 2 - bob, only="FL")
    if kind == "fluffy":
        d.put(["wwwwwwwwww", ".wwwwwwww.", "..ww.ww..."], hx + 6, by - bob, {"w": "L"})

    y = hy - bob
    d.put("cat_head", hx, y)
    if kind == "fold":
        for j in range(5):
            for i in range(22):
                d.dot.pop((hx + i, y + j), None)
        d.put("cat_fold", hx, y)
    if kind == "fluffy":
        for flip, x in ((False, hx - 2), (True, hx + 20)):
            d.put(["..fF", ".fFF", "fFFF", ".fFF", "fFFF", ".fff"], x, y + 7, flip=flip)
        d.put(["f..f..f", "Ff.Fff.", "FFFFFFF"], hx + 8, y + 1)
    if kind == "tabby":
        d.put(["D.DD.D", "D.DD.D", "..DD.."], hx + 8, y + 4, only="F")
        for x in (1, 18):
            d.put(["DDD", "...", "DDD"], hx + x, y + 9, only="F")
    if kind == "calico":
        d.put([".DDDDD", "DDDDDDD", "DDDDDDDD", "DDDDDDDD", "DDDDDDD", ".DDDDD"], hx + 1, y + 3, only="FE")
        d.put(["...nnnn", "..nnnnn", ".nnnnn", "..nnn"], hx + 14, y + 3, only="FE")
    if kind == "siamese":
        d.put(["..DDDDDD..", ".DDDDDDDD.", "DDDDDDDDDD", "DDDDDDDDDD", "DDDDDDDDDD", ".DDDDDDDD."], hx + 6, y + 9, only="FL")
    if kind == "tuxedo":
        d.put(["..LL..", "..LL..", ".LLLL.", ".LLLL.", "LLLLLL", "LLLLLL"], hx + 8, y + 5, only="F")

    mask = look["mask"] if hero else "none"
    if mask == "band":
        d.put(["MMMMMMMMMMMMMMMMMMMM"] * 5, hx + 1, y + 6)
    elif mask != "none":
        for x in (3, 11):
            d.put("mask_" + mask, hx + x, y + (5 if mask == "heart" else 4), only="FEDLnI")
    for x in (5, 13):
        if (up or pose == "blink") and mask != "none":
            d.put([".wwww.", "wwwwww", "wwwwww", ".wwww."], hx + x - 1, y + 7)
        if up:
            d.put([".ff.", "f..f"], hx + x, y + 8)
        elif pose == "blink":
            d.put(["f..f", ".ff."], hx + x, y + 8)
        else:
            if mask != "none" or look["fur"] == "black" or kind == "siamese":
                d.put([".wwww.", "wwwwww", "wwwwww", "wwwwww", "wwwwww", ".wwww."], hx + x - 1, y + 6, only="MFDL")
            d.put(EYES_OPEN, hx + x, y + 6)
    d.put(["pp"], hx + 10, y + 11)
    if up or jump:
        d.put(["ffff", "fppf", ".ff."], hx + 9, y + 12, {"p": "r"})
    else:
        d.put(["f.ff.f", ".f..f."], hx + 8, y + 12)
    for x, flip in ((-2, False), (21, True)):
        d.put(["ff.", "...", "ff."], hx + x, y + 11, flip=flip)
    for x in (2, 18):
        d.put(["pp"], hx + x, y + 12, only="FLD")
    if up:
        d.put("arm_up", hx - 1, by - 7 - bob)
        d.put("arm_up", hx + 15, by - 7 - bob, flip=True)
    elif jump:
        d.put("arm_up", hx + 15, by - 6, flip=True)
        d.put(["ff..", "PPFf", "fff."], hx + 3, by + 2)
    return d


@lru_cache(maxsize=512)
def _cat(look, pose, step, size, left, hero):
    look = dict(look)
    fur, dark, light = FUR[look["fur"]]
    kind = look["kind"]
    colors = {"F": fur, "D": dark, "L": light, "E": fur, "I": "p", "P": fur, "T": fur, "5": EYE[look["eyes"]]}
    colors["C"], colors["Q"] = CAPE[look["cape"]]
    colors["M"] = colors["C"]
    if kind == "siamese":
        colors["D"] = "z" if look["fur"] in ("gray", "white", "blue", "purple") else "d" if look["fur"] != "brown" else "f"
        colors.update(E=colors["D"], P=colors["D"], T=colors["D"])
    if kind == "tuxedo":
        colors.update(L="w", P="w") if look["fur"] != "white" else colors.update(F="z", E="z", T="z", L="w", P="w")
    if look["fur"] == "black":
        colors["D"] = "f"
    image = cat_dots(look, pose, step, hero).picture(colors, times(size))
    return pygame.transform.flip(image, True, False) if left else image


def cat(look, pose="stand", step=0, size=56, left=False, hero=True):
    """size only picks how big the dots are: 1, 2 or 3."""
    return _cat(tuple(sorted(look.items())), pose, step % 4, (56, 100, 150)[times(size) - 1], bool(left), hero)


# ---------------------------------------------------------------- friends

#            body  belly feet, and how far down the eyes are
FRIENDS = {"duck": ("y", "x", "o", 5), "puppy": ("n", "x", "O", 4), "bear": ("O", "x", "d", 7), "bunny": ("w", "h", "h", 8),
           "owl": ("v", "u", "o", 5), "rat": ("G", "s", "z", 6), "bird0": ("r", "p", "o", 5), "bird1": ("y", "x", "o", 5),
           "bird2": ("a", "j", "o", 5), "bird3": ("b", "c", "o", 5)}
KITTEN = {"kind": "tabby", "fur": "cream", "eyes": "blue", "cape": "pink", "mask": "none"}


def friend_dots(kind, pose, step):
    d = Dots(38, 34)
    sprite = "bird" if kind.startswith("bird") else kind
    eye = FRIENDS[kind][3]
    head = rows(sprite)
    hx, by = 8, 24
    up = pose in ("cheer", "sing")
    bob = step % 2
    for x, f in zip((5, 12), FEET[step % 4]):
        d.put("foot", hx + x + f[0], by + 7 + f[1], {"F": "B", "P": "K"})
    if kind == "rat":
        d.put("rat_tail", hx - 5, by - 1 - bob)
    d.put("body_up" if up else "body", hx, by - bob)
    if kind == "rat":
        for j in (1, 3, 5):
            d.put(["K" * 22], hx, by + j - bob, only="BL")
    y = by + 1 - len(head) - bob
    d.put(head, hx, y)
    if kind == "puppy":
        d.put([".xxxx", "xxxxx", "xxxxx", "xxxxx", ".xxx."], hx + 13, y + 3, only="B")
    for x in (5, 14):
        at = hx + x - (1 if kind == "owl" else 0) + (1 if kind == "owl" and x > 9 else 0)
        if up:
            d.put([".f.", "f.f"], at, y + eye + 1, {"f": "w" if kind == "rat" else "f"})
        elif kind == "rat":
            d.put(["www", "wfw", "wfw"], at, y + eye)
        else:
            d.put(["wff", "fff", "fff", ".f."] if kind == "owl" else ["wff", "fff", "fff"], at, y + eye)
    under = y + len(head)
    if kind in ("puppy", "bear", "rat"):
        d.put(["ffff", "frrf"] if up else [".ff.", "f..f"] if pose == "sad" else ["f..f", ".ff."], hx + 9, under - 4 if kind != "rat" else under - 3)
    elif kind == "bunny":
        d.put(["frrf", ".ff."] if up else [".ff.", "f..f"] if pose == "sad" else ["f..f", ".ff."], hx + 9, under - 4)
    elif up:
        d.put(["frrf", ".ff."], hx + 9, under - (3 if kind == "duck" else 4 if sprite == "bird" else 3))
    if kind == "rat":
        d.put(["ww"], hx + 10, under - 2)
    if pose == "sad":
        d.put([".l", "ll", "lc"], hx + 4, y + eye + 3)
        d.put(["..f", "ff."], hx + 4, y + eye - 3)
        d.put(["f..", ".ff"], hx + 15, y + eye - 3)
    if up:
        arm = {"F": "B", "P": "B"}
        d.put("arm_up", hx - 1, by - 7 - bob, arm)
        d.put("arm_up", hx + 15, by - 7 - bob, arm, flip=True)
    return d


@lru_cache(maxsize=256)
def _friend(kind, pose, step, size, left):
    body, belly, feet, _ = FRIENDS[kind]
    image = friend_dots(kind, pose, step).picture({"B": body, "L": belly, "K": feet, "I": "p"}, times(size))
    return pygame.transform.flip(image, True, False) if left else image


def friend(kind, pose="stand", step=0, size=56, left=False):
    if kind == "kitten":
        return cat(KITTEN, "cheer" if pose == "cheer" else "stand", step, size, left, hero=False)
    return _friend(kind, pose, step % 4, (56, 100, 150)[times(size) - 1], bool(left))


# ---------------------------------------------------------------- things

THINGS = ["apple", "fish", "flower", "yarn", "heart", "star", "ball", "moon"]


@lru_cache(maxsize=256)
def thing(kind, size=24, ghost=False):
    """size is in half dots, and picks 1, 2 or 3 times as big."""
    if kind == "foam":
        p = Pen(size, size)
        for x, y, r in ((.3, .6, .24), (.6, .4, .28), (.7, .7, .22), (.45, .75, .2)):
            p.dot(C["w"], x * size, y * size, r * size)
        p.dot(C["c"], .7 * size, .72 * size, .12 * size)
        return p.done()
    if size < 18 and kind + "_small" in WHOLE:
        kind += "_small"
    if ghost:
        lines = [["z" if c != "." else "." for c in line] for line in rows(kind)]
    else:
        lines = rows(kind)
    d = Dots(max(map(len, lines)), len(lines))
    d.put(["".join(line) for line in lines], 0, 0)
    image = d.picture({}, 1 if size < 40 else 2 if size < 74 else 3)
    if ghost:
        image.set_alpha(110)
    return image


class Pen:
    """Plain shapes in half dots, without smooth edges."""

    def __init__(self, w, h, scale=1.0, top=0):
        self.k, self.top = scale / 2, top
        self.s = pygame.Surface((math.ceil(w * self.k), math.ceil((h + top) * self.k)), pygame.SRCALPHA)

    def at(self, x, y):
        return round(x * self.k), round((y + self.top) * self.k)

    def dot(self, c, x, y, r):
        r = max(1, round(r * self.k))
        pygame.draw.circle(self.s, c, self.at(x, y), r)

    def oval(self, c, x, y, rx, ry):
        x0, y0 = self.at(x - rx, y - ry)
        x1, y1 = self.at(x + rx, y + ry)
        pygame.draw.ellipse(self.s, c, (x0, y0, max(1, x1 - x0), max(1, y1 - y0)))

    def poly(self, c, *pts):
        pygame.draw.polygon(self.s, c, [self.at(*p) for p in pts])

    def box(self, c, x, y, w, h):
        x0, y0 = self.at(x, y)
        x1, y1 = self.at(x + w, y + h)
        self.s.fill(c, (x0, y0, max(1, x1 - x0), max(1, y1 - y0)))

    def line(self, c, w, a, b):
        pygame.draw.line(self.s, c, self.at(*a), self.at(*b), max(1, round(w * self.k)))

    def done(self, edge=True):
        """With a dark line of one dot around it."""
        if edge:
            shape = pygame.mask.from_surface(self.s).to_surface(setcolor=INK + (255,), unsetcolor=(0, 0, 0, 0))
            out = pygame.Surface(self.s.get_size(), pygame.SRCALPHA)
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                out.blit(shape, (x, y))
            out.blit(self.s, (0, 0))
            return out.convert_alpha()
        return self.s.convert_alpha()


CUPS = {"pink": "qR", "blue": "bB", "yellow": "yY", "purple": "vV"}
FROSTS = {"white": "ws", "pink": "pq", "brown": "Od", "mint": "ma"}
TOPS = ["cherry", "star", "heart", "flower"]


@lru_cache(maxsize=256)
def cupcake(cup=None, frost=None, top=None, size=80):
    """24 x 29 dots, or twice that."""
    d = Dots(26, 32)
    if cup:
        d.put([".ffffffffffffffffffff.", "fnnnnnnnnnnnnnnnnnnnnf", "ffffffffffffffffffffff"] +
              ["fQCCCQCCCCQCCQCCCCQCCf"] * 2 + [".fQCCQCCCCQCCQCCCQCCf."] * 3 + ["..fQCCQCCCQCCQCCQCCf.."] * 3 +
              ["...ffffffffffffffff..."], 2, 19)
    if frost:
        d.put([".......ffffffff.......", ".....ffKKKKKKKKff.....", "....fKKKKKKKKKKJJf....", "....fJJJKKKKKKJJJf....",
               "...ffJJJJJJJJJJJff....", "..fKKKKKKKKKKKKKKKff..", ".fKKKKKKKKKKKKKKKKJJf.", ".fJJKKKKKKKKKKKKJJJJf.",
               "ffJJJJJJJJJJJJJJJJJff.", "fKKKKKKKKKKKKKKKKKKKKf", "fKKKKKKKKKKKKKKKKKJJJf", "fJJJKKKKKKKKKKKKJJJJJf",
               ".ffffffffffffffffffff."], 2, 8)
    if top:
        t = rows(top)
        d.put(t, 13 - len(t[0]) // 2, 0)
    c, f = CUPS.get(cup, "qR"), FROSTS.get(frost, "ws")
    return d.picture({"C": c[0], "Q": c[1], "K": f[0], "J": f[1]}, 1 if size < 88 else 2)


@lru_cache(maxsize=16)
def pancake(n):
    """n is its size, 0 the smallest."""
    w = 30 + n * 13
    a, b = ("yY", "rR", "vV", "dO")[n]
    s = pygame.Surface((w, 13), pygame.SRCALPHA)
    for y, inset, c in ((0, 3, "f"), (1, 1, "f"), (2, 0, "f"), (3, 0, "f"), (4, 0, "f"), (5, 0, "f"), (6, 0, "f"), (7, 0, "f"),
                        (8, 0, "f"), (9, 0, "f"), (10, 1, "f"), (11, 3, "f")):
        s.fill(C[c], (inset, y, w - 2 * inset, 1))
    for y, inset, c in ((1, 3, "x"), (2, 1, "n"), (3, 1, "n"), (4, 1, "n"), (5, 1, "n"), (6, 1, "n"), (7, 1, "O"), (8, 1, "O"),
                        (9, 1, "O"), (10, 3, "O")):
        s.fill(C[c], (inset, y, w - 2 * inset, 1))
    s.fill(C[a], (5, 1, w - 10, 3))
    for i, x in enumerate(range(7, w - 8, 6)):
        s.fill(C[a], (x, 4, 3, 1 + (i * 2 + n) % 4))
    s.fill(C["w"], (8, 2, 4, 1))
    s.fill(C[b], (w - 14, 3, 7, 1))
    return s.convert_alpha()


# ---------------------------------------------------------------- places on the map

@lru_cache(maxsize=32)
def place(kind, scale=1):
    """About 50 x 50 dots, stands behind its spot on the path."""
    p = Pen(100, 98, scale, 6)
    c = C

    def door(x, y):
        p.box(c["f"], x - 10, y - 24, 20, 24), p.box(c["O"], x - 8, y - 22, 16, 22), p.box(SUN, x + 2, y - 12, 2, 2)

    def window(x, y, color="c"):
        p.box(c["f"], x - 8, y - 8, 16, 16), p.box(c[color], x - 6, y - 6, 12, 12), p.box(WHITE, x - 6, y - 6, 4, 4)

    if kind == "home":
        p.box(c["x"], 20, 44, 60, 50), p.box(c["n"], 20, 44, 60, 4)
        p.poly(c["r"], (12, 46), (24, 14), (36, 30), (64, 30), (76, 14), (88, 46)), p.box(c["R"], 12, 42, 76, 4)
        p.poly(PINK, (20, 40), (25, 26), (32, 40)), p.poly(PINK, (80, 40), (75, 26), (68, 40))
        door(50, 94), window(32, 64), window(68, 64)
    elif kind == "park":
        p.box(c["O"], 44, 54, 12, 40), p.box(c["d"], 52, 54, 4, 40)
        for x, y, r in ((30, 46, 22), (70, 46, 22), (50, 30, 26), (50, 54, 20)):
            p.dot(c["A"], x, y, r)
        for x, y, r in ((28, 40, 18), (66, 40, 18), (48, 24, 22), (46, 46, 14)):
            p.dot(c["a"], x, y, r)
        for x, y in ((26, 38), (48, 20), (70, 38), (44, 48), (60, 58), (34, 56)):
            p.box(c["r"], x - 4, y - 4, 8, 8), p.box(c["h"], x - 4, y - 4, 2, 2)
    elif kind == "roofs":
        for x, w, h, a, b in ((6, 28, 56, "o", "d"), (36, 30, 80, "b", "B"), (68, 28, 48, "q", "R")):
            p.box(c[a], x, 94 - h, w, h), p.box(c[b], x + w - 4, 94 - h, 4, h), p.box(c["f"], x - 2, 94 - h, w + 4, 2)
            p.box(c[b], x - 2, 88 - h, w + 4, 6)
            for i, yy in enumerate(range(94 - h + 10, 86, 16)):
                p.box(c["y" if i % 2 else "x"], x + 4, yy, 8, 8), p.box(c["x" if i % 2 else "z"], x + 16, yy, 8, 8)
    elif kind == "bath":
        for x, y, r in ((30, 40, 12), (50, 30, 16), (72, 40, 13), (62, 12, 6), (84, 20, 5), (22, 20, 5)):
            p.dot(WHITE, x, y, r), p.dot(c["c"], x + r * .3, y + r * .3, r * .5)
        p.poly(c["l"], (10, 54), (90, 54), (78, 86), (22, 86)), p.poly(c["b"], (18, 78), (82, 78), (78, 86), (22, 86))
        p.box(c["c"], 6, 46, 88, 8), p.box(c["b"], 6, 54, 88, 2), p.box(SUN, 24, 86, 8, 8), p.box(SUN, 68, 86, 8, 8)
    elif kind == "pancakes":
        p.box(c["x"], 18, 50, 64, 44)
        for w, y in ((88, 38), (76, 26), (62, 14)):
            p.box(c["f"], 50 - w / 2, y + 12, w, 2), p.box(c["O"], 50 - w / 2, y + 6, w, 6), p.box(c["n"], 50 - w / 2, y, w, 6)
        p.box(c["y"], 42, 6, 16, 8), p.box(c["w"], 42, 6, 8, 4), p.box(c["y"], 54, 14, 6, 10)
        door(50, 94), window(28, 72), window(72, 72)
    elif kind == "song":
        p.poly(c["O"], (42, 94), (46, 40), (56, 40), (62, 94)), p.poly(c["d"], (54, 94), (54, 40), (56, 40), (62, 94))
        p.line(c["O"], 6, (48, 62), (14, 50)), p.line(c["O"], 6, (52, 56), (86, 44))
        for x, y, r in ((22, 28, 17), (50, 20, 21), (78, 26, 17)):
            p.dot(c["T"], x, y, r), p.dot(c["t"], x - 2, y - 4, r * .8)
        for i, (x, y) in enumerate(((12, 42), (32, 48), (68, 44), (86, 36))):
            b = c["ryab"[i]]
            p.box(c["f"], x - 6, y - 6, 14, 14), p.box(b, x - 4, y - 4, 10, 10), p.box(INK, x + 2, y - 2, 2, 2)
            p.box(c["o"], x + 6, y, 4, 2)
    elif kind == "memory":
        p.box(c["O"], 26, 30, 48, 64), p.box(c["d"], 66, 30, 8, 64)
        for x, y, r in ((28, 26, 18), (72, 26, 18), (50, 18, 21)):
            p.dot(c["A"], x, y, r), p.dot(c["a"], x - 2, y - 4, r * .8)
        p.box(c["f"], 38, 38, 24, 16)
        for x in (44, 56):
            p.box(SUN, x - 4, 42, 8, 8), p.box(INK, x - 2, 44, 4, 4)
        door(50, 94)
        for x in (14, 86):
            p.box(WHITE, x - 9, 68, 18, 26), p.box(c["r"], x - 5, 76, 10, 6), p.box(c["r"], x - 3, 82, 6, 4)
    elif kind == "bakery":
        p.poly(c["q"], (16, 52), (84, 52), (76, 94), (24, 94))
        for x in (28, 42, 58, 72):
            p.line(c["p"], 4, (x, 56), (50 + (x - 50) * .85, 92))
        for y, w in ((48, 44), (35, 34), (22, 22)):
            p.oval(c["p"], 50, y + 3, w, 11), p.oval(WHITE, 50, y - 1, w - 1, 10)
        p.dot(c["r"], 50, 8, 8), p.box(c["h"], 46, 4, 4, 4), door(50, 94)
        for i, (x, y) in enumerate(((30, 46), (44, 36), (62, 44), (56, 24), (72, 48), (38, 25))):
            p.box(RAINBOW[i], x, y, 4, 2)
    elif kind == "rat":
        p.poly(c["y"], (4, 94), (96, 94), (96, 48), (84, 20)), p.poly(c["Y"], (84, 20), (96, 48), (96, 94), (88, 94))
        p.poly(c["x"], (4, 94), (84, 20), (84, 32), (18, 94))
        for x, y, r in ((74, 58, 8), (32, 86, 5), (82, 80, 5)):
            p.dot(c["Y"], x, y, r)
        p.box(c["f"], 44, 66, 22, 28), p.box(c["V"], 46, 68, 18, 26), p.box(SUN, 58, 80, 2, 2)
    return p.done()


def rainbow(colors, w, h, band):
    """An arch in half dots. colors has a color, or None for a missing piece, from the outside in."""
    return _rainbow(tuple(colors), w, h, band)


@lru_cache(maxsize=32)
def _rainbow(colors, w, h, band):
    p = Pen(w, h)
    band = max(2, 2 * round(band / 2))
    for i, c in enumerate(colors + ("hole",)):
        k = i * band
        paint = (0, 0, 0, 0) if c == "hole" else c or C["s"]
        pygame.draw.ellipse(p.s, paint, (k // 2, k // 2, w // 2 - k, h - k))
    return p.done(False)


def pieces(helped):
    return [RAINBOW[i] if i in helped else None for i in range(7)]


def blend(s, a, b, y0, y1):
    """From one color to the other in rows of dots, like old consoles did."""
    bayer = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0) * 17
        s.fill(a, (0, y, s.get_width(), 1))
        for x4 in range(4):
            if bayer[y % 4][x4] < k - 1:
                for x in range(x4, s.get_width(), 4):
                    s.set_at((x, y), b)


CLOUD = ["......wwwww.........", "....wwwwwwwww..www..", "..wwwwwwwwwwwwwwwwww", ".wwwwwwwwwwwwwwwwwww", "wwwwwwwwwwwwwwwwwwww", ".ccccwwwcccccwwwcccc"]


@lru_cache(maxsize=16)
def meadow(seed=1, look="day", horizon=90, size=(480, 270)):
    """A sky and a field. size and horizon are in half dots."""
    sky, low, hills, grass, tuft = {"day": "lcmaA", "pink": "phuvV", "dusk": "vpVVf", "cheese": "nxoYO", "wood": "lcaAf"}[look]
    r = random.Random(seed)
    w, h, y0 = size[0] // 2, size[1] // 2, horizon // 2
    s = pygame.Surface((w, h))
    blend(s, C[sky], C[low], 0, y0)
    d = Dots(20, 6)
    d.put(CLOUD, 0, 0)
    cloud = d.picture({"c": low if low != "c" else "s"} if look != "dusk" else {"w": "h", "c": "p"})
    for i in range(w // 55):
        s.blit(cloud, (i * 55 + r.randrange(26), r.randrange(4, max(5, y0 - 18))))
    for i in range(w // 40 + 2):
        top = r.randrange(8, 15)
        x = i * 40 - 30 + r.randrange(15)
        for j in range(top + 1):        # hills in steps
            half = int(42 * math.sqrt((j + 1) / (top + 1)))
            s.fill(C[hills], (x + 40 - half, y0 - top + j, 2 * half, 1))
    s.fill(C[grass], (0, y0, w, h - y0))
    s.fill(C[tuft], (0, y0, w, 1))
    for _ in range(w * (h - y0) // 260):
        x, y = r.randrange(w), r.randrange(y0 + 4, h)
        s.fill(C[tuft], (x, y, 1, 2)), s.fill(C[tuft], (x + 2, y, 1, 2)), s.fill(C[tuft], (x + 1, y + 1, 1, 1))
        if r.random() < .25:
            s.fill(C[r.choice("whyp")], (x + 5, y, 2, 2))
    return s.convert()
