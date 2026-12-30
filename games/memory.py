"""Find the pairs. Owl's cards show things she knows."""
import math
import random

import pygame

import art
import core
from core import C, INK, SUN, W, center, controls, feet, frame, now, px, say, screen, sfx

from .common import hero, praise, win


def card(kind, w, h):
    s = pygame.Surface((w // 2, h // 2), pygame.SRCALPHA)
    core.frame_box(s, (0, 0, w, h), C["w"] if kind else C["v"])
    if kind:
        px.fill(s, C["s"], (2, h - 6, w - 4, 4))
    else:
        for y in range(3, h // 2 - 3):
            for x in range(3 + y % 2, w // 2 - 3, 2):
                s.set_at((x, y), C["V"])
        core.frame_box(s, (w / 2 - 20, h / 2 - 20, 40, 40), C["u"], C["V"])
    t = art.thing(kind or "print", 44)
    s.blit(t, ((s.get_width() - t.get_width()) // 2, (s.get_height() - t.get_height()) // 2))
    return s


def library():
    s = core.canvas(color=C["d"])
    r = random.Random(2)
    for y in (0, 74, 148):
        x = 0
        while x < W:
            w, h = 2 * r.randrange(4, 8), 2 * r.randrange(20, 29)
            px.fill(s, C[r.choice("TBVRAO")], (x, y + 64 - h, w - 2, h)), px.fill(s, C["Y"], (x, y + 72 - h, w - 2, 2))
            x += w
        px.fill(s, C["O"], (0, y + 64, W, 8)), px.fill(s, INK, (0, y + 72, W, 2))
    px.fill(s, C["O"], (0, 226, W, 44)), px.fill(s, C["n"], (0, 226, W, 4)), px.fill(s, INK, (0, 222, W, 4))
    return s.convert()


def play(level):
    pairs, across = ((3, 3), (4, 4), (6, 4))[level - 1]
    deck = random.sample(art.THINGS, pairs) * 2
    random.shuffle(deck)
    down = len(deck) // across
    h = 88 if down == 2 else 72
    w = 74 if down == 2 else 62
    gx, gy = w + 12, h + 10
    x0, y0 = 240 - (across - 1) * gx / 2, 122 - (down - 1) * gy / 2
    where = [(x0 + i % across * gx, y0 + i // across * gy) for i in range(len(deck))]
    faces, back = {k: card(k, w, h) for k in set(deck)}, card(None, w, h)
    thin = {}
    for k, image in list(faces.items()) + [(None, back)]:       # turning over, made before
        thin[k] = [pygame.transform.scale(image, (max(2, int(w * q / 2)), h // 2)) for q in (.12, .45, .8)] + [image]
    turn = [0.0] * len(deck)        # 0 is face down, 1 is face up
    up, matched, seen = [], set(), set()
    at, wait, misses, happy, idle = 0, 0, 0, 0, 0
    bits, bg = core.Bits(), library()
    say("how_memory")
    while len(matched) < len(deck) or wait:
        happy -= 1
        idle += 1
        dx = controls.pressed("right") - controls.pressed("left")
        dy = controls.pressed("down") - controls.pressed("up")
        if dx or dy:
            row, col = divmod(at, across)
            at = (row + dy) % down * across + (col + dx) % across
            sfx("move")
        if wait:
            wait -= 1
            if wait == 0:
                a, b = up
                if deck[a] == deck[b]:
                    matched |= {a, b}
                    sfx("match")
                    happy, misses = 50, 0
                    for i in up:
                        bits.burst(*where[i], n=16)
                    praise() if len(matched) < len(deck) else None
                else:
                    misses += 1
                    sfx("flip")
                    if misses == 1:
                        say("almost")
                up = []
        elif controls.pressed("a") and at not in up and at not in matched:
            sfx("flip")
            up.append(at)
            seen.add(at)
            idle = 0
            if len(up) == 2:
                wait = 60
        screen.blit(bg, (0, 0))
        feet(hero("cheer" if happy > 0 else "stand", now() // 8 if happy > 0 else 0, 84), 42, 262)
        feet(art.friend("owl", "cheer" if happy > 0 else "stand", now() // 8 if happy > 0 else 0, 80, True), 440, 262)
        # After a few misses the other half of a pair wiggles
        hint = None
        if len(up) == 1 and (misses >= 3 or idle > 400):
            hint = next(i for i, k in enumerate(deck) if k == deck[up[0]] and i != up[0])
        for i, (x, y) in enumerate(where):
            goal = 1 if i in up or i in matched else 0
            turn[i] += max(-.12, min(.12, goal - turn[i]))
            q = abs(turn[i] * 2 - 1)
            image = thin[deck[i] if turn[i] >= .5 else None][min(3, int(q * 3.99))]
            if i == at:
                core.panel((x - w / 2 - 8, y - h / 2 - 8, w + 16, h + 16), SUN)
            center(image, x + (3 * math.sin(now() * .6) if i == hint else 0), y - (3 if i in matched else 0))
        x, y = where[at]
        if not wait:
            core.button("A", x + w / 2 - 2, y + h / 2 - 2)
        bits.draw()
        frame()
    win("owl")
