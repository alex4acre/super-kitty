import math
import random

import art
import core
from core import W, feet, frame, now, screen, sfx, state


def hero(pose="stand", step=0, size=56, left=False):
    if pose == "stand" and now() % 210 < 7:
        pose = "blink"
    return art.cat(state["look"], pose, step, size, left)


def praise():
    core.say(random.choice(("good1", "good2", "good3")))


def win(who):
    """The friend says thank you."""
    sfx("win")
    bits = core.Bits()
    bg = screen.copy()
    # every second dot goes dark behind the two of them
    for y in range(bg.get_height()):
        for x in range(y % 2, bg.get_width(), 2):
            bg.set_at((x, y), core.C["V"])
    core.say(random.choice(("good1", "good2", "good3")), "thanks")
    age = 0
    while age < 90 or core.talking():
        screen.blit(bg, (0, 0))
        hop = abs(math.sin(age * .12))
        feet(hero("cheer", age // 8, 130), 170, 246 - hop * 22)
        feet(art.friend(who, "cheer", age // 8, 118, True), 310, 246 - abs(math.sin(age * .12 + 1)) * 22)
        if age % 16 == 0 and age < 140:
            bits.burst(random.randrange(60, W - 60), random.randrange(40, 130), n=22, speed=4)
        bits.draw()
        frame(False)
        age += 1
        if age > 90 and core.controls.pressed("a"):
            break


def pointer(x, y, size=34):
    """Her paw, to show what is chosen."""
    fur = art.COLORS[state["look"]["fur"]]
    y += 2 * round(math.sin(now() * .12))
    core.px.circle(screen, core.INK, (x, y), size // 2 + 2)
    core.px.circle(screen, fur, (x, y), size // 2)
    core.px.fill(screen, art.PINK, (x - 6, y + 1, 12, 8))
    for dx in (-8, -2, 4):
        core.px.fill(screen, art.PINK, (x + dx, y - 8 + (dx != -2) * 2, 4, 4))
