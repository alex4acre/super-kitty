"""Choosing the kitty, one easy question at a time, and giving it a name."""
import math

import art
import core
from core import INK, SUN, WHITE, W, center, controls, frame, now, panel, say, screen, sfx, text

STEPS = [("kind", art.KINDS), ("fur", art.FURS), ("eyes", art.EYES), ("cape", art.CAPES), ("mask", art.MASKS)]
NAMES = ["Luna", "Sparkle", "Peanut", "Cookie", "Daisy", "Pepper", "Mittens", "Star", "Rosie", "Bubbles",
         "Ginger", "Snowball"]
DEFAULT = {"kind": "tabby", "fur": "orange", "eyes": "green", "cape": "pink", "mask": "band"}
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LONGEST = 10


def backdrop():
    screen.blit(art.meadow(5, "pink", 190), (0, 0))


def show_kitty(look, y=190, cheer=0):
    step = now() // 10
    pose = "cheer" if cheer > 0 else "blink" if now() % 190 < 7 else "stand"
    center(art.cat(look, pose, step % 4 if cheer else 0, 150), W / 2, y - 104 + 2 * round(math.sin(now() * .07)))


def swatch(what, value, look, x, y, chosen):
    r = 21 if chosen else 15
    if what in ("kind", "mask"):
        look = dict(look, **{what: value})
        if chosen:
            panel((x - 32, y - 34, 64, 68), core.C["x"], SUN)
        center(art.cat(look, "stand", 0), x, y - 6)
        return
    core.px.circle(screen, INK, (x, y), r + 6)
    core.px.circle(screen, SUN if chosen else INK, (x, y), r + 4)
    core.px.circle(screen, art.COLORS[value] if what == "fur" else art.C[(art.EYE if what == "eyes" else art.CAPE)[value][0]], (x, y), r)
    if what == "eyes":
        core.px.circle(screen, INK, (x, y), r // 2)
        core.px.fill(screen, WHITE, (x - r // 2, y - r // 2, 6 if chosen else 4, 6 if chosen else 4))


def said(what, value):
    return {"kind": "kind_", "mask": "mask_"}.get(what, "c_") + value


def make(look=None, name=""):
    """Returns (look, name), or None when she went back at the first question."""
    look = dict(look or DEFAULT)
    core.music("home")
    step, cheer = 0, 0
    fresh = True
    while True:
        if step == len(STEPS):
            got = ask_name(look, name)
            if got:
                return look, got
            step, fresh = step - 1, True
        what, values = STEPS[step]
        if fresh:
            say("ask_" + what)
            fresh = False
        i = values.index(look[what])
        move = controls.pressed("right") - controls.pressed("left")
        if move:
            i = (i + move) % len(values)
            look[what] = values[i]
            sfx("move")
            say(said(what, values[i]))
        cheer -= 1
        backdrop()
        show_kitty(look, 194, cheer)
        for n in range(len(STEPS)):         # how far along
            center(art.thing("star", 20, n > step), W / 2 + (n - 2) * 24, 18)
        wide = 2 if what in ("kind", "mask") else 3
        for d in range(-wide, wide + 1):
            swatch(what, values[(i + d) % len(values)], look, W // 2 + d * (76 if wide == 2 else 56), 232, d == 0)
        core.arrow(24, 230, -1, 0)
        core.arrow(W - 26, 230, 1, 0)
        core.button("A", W / 2 + 124, 120)
        center(art.thing("check", 26), W / 2 + 154, 120)
        frame(False)
        if controls.pressed("a"):
            sfx("meow" if step == 0 else "ok")
            cheer, fresh = 40, True
            step += 1
        elif controls.pressed("b"):
            sfx("move")
            if step == 0:
                return None
            step, fresh = step - 1, True


def ask_name(look, name):
    """Pick a name that is read out loud, or spell one."""
    say("ask_name")
    choices = ["abc"] + NAMES
    i = choices.index(name) if name in NAMES else 0
    while True:
        move = controls.pressed("right") - controls.pressed("left")
        if move:
            i = (i + move) % len(choices)
            sfx("move")
            say("name_" + choices[i].lower())
        backdrop()
        show_kitty(look, 160)
        panel((90, 180, 300, 56), core.C["x"])
        if i:
            center(text(choices[i], 48, core.C["q"], None), W / 2 + 2, 212)
        else:
            center(text("A B C", 44, core.C["b"], None), W / 2 - 24, 212)
            center(art.thing("pencil", 42), W / 2 + 60, 207)
        core.arrow(64, 208, -1, 0, size=14)
        core.arrow(W - 64, 208, 1, 0, size=14)
        core.button("A", W / 2, 250)
        frame(False)
        if controls.pressed("b"):
            sfx("move")
            return None
        if controls.pressed("a"):
            sfx("ok")
            got = choices[i] if i else spell(look, name if name not in NAMES else "")
            if got:
                sfx("meow")
                hello(look, got)
                return got
            say("ask_name")


def spell(look, name):
    say("ask_spell")
    keys = list(LETTERS) + ["del", "ok"]
    across = 10
    at = 0
    while True:
        dx = controls.pressed("right") - controls.pressed("left")
        dy = controls.pressed("down") - controls.pressed("up")
        if dx or dy:
            row, col = divmod(at, across)
            if dx:
                at = (at + dx) % len(keys)
            else:
                at = min(len(keys) - 1, ((row + dy) % 3) * across + col)
            sfx("move")
            k = keys[at]
            say("name_" + k if len(k) > 1 else "letter_" + k.lower())
        backdrop()
        center(art.cat(look, "blink" if now() % 190 < 7 else "stand", 0, 92), 60, 56)
        panel((118, 28, 334, 58), core.C["x"])
        center(text(name + ("_" if now() % 50 < 30 and len(name) < LONGEST else " "), 48, core.C["q"], None), 285, 61)
        for n, k in enumerate(keys):
            row, col = divmod(n, across)
            x, y = 42 + col * 44, 128 + row * 46
            panel((x - 19, y - 19, 38, 38), SUN if n == at else WHITE)
            if len(k) == 1:
                center(text(k, 36, INK, None), x + 2, y + 3)
            else:
                center(art.thing("check" if k == "ok" else "cross", 24), x, y)
        frame(False)
        if controls.pressed("b"):
            if not name:
                return None
            name = name[:-1]
            sfx("plop")
        elif controls.pressed("a"):
            k = keys[at]
            if k == "ok":
                if name:
                    return name[0] + name[1:].lower()
                sfx("oops")
            elif k == "del":
                name = name[:-1]
                sfx("plop")
            elif len(name) < LONGEST:
                name += k
                sfx("pop")
            else:       # full: show her the check mark
                at = keys.index("ok")
                say("name_ok")


def hello(look, name):
    known = "hello_" + name.lower()
    bits = core.Bits()
    bits.burst(W / 2, 90, n=60, speed=6)

    def draw():
        backdrop()
        show_kitty(look, 196, 1)
        bits.draw()
        center(text(name + "!", 56, SUN), W / 2, 226)
    core.tell(known if name in NAMES else "hello", draw, False)
