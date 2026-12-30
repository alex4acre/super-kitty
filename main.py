"""Super Kitty: follow the rat, help your friends, win back the rainbow."""
import math

import art
import core
import makekitty
import story
import worldmap
from core import SUN, W, center, controls, feet, frame, now, panel, say, screen, sfx, state, text


def title():
    """Returns "play", "dress" or "new"."""
    core.music("home")
    say("title")
    options = ["play", "dress", "new"] if state["look"] else ["play"]
    at = 0
    look = state["look"] or makekitty.DEFAULT
    arch = art.rainbow(core.RAINBOW, 440, 180, 10)
    while True:
        move = controls.pressed("right") - controls.pressed("left")
        if move and len(options) > 1:
            at = (at + move) % len(options)
            sfx("move")
            say("menu_" + options[at])
        screen.blit(art.meadow(2, "dusk", 200), (0, 0))
        center(arch, W / 2, 110)
        for dy, color in ((4, core.C["q"]), (0, SUN)):
            center(text("SUPER KITTY", 72, color), W / 2, 50 + dy + 2 * round(math.sin(now() * .05)))
        feet(art.cat(look, "cheer" if now() % 240 < 60 else "stand", now() // 12 if now() % 240 < 60 else 0, 112), W / 2, 204)
        feet(art.friend("rat", "stand", now() // 9, 58, math.cos(now() * .02) < 0), 410 + 26 * math.sin(now() * .02), 204)
        if state["name"]:
            center(text(state["name"], 26), W / 2 - 130, 150)
        for i, o in enumerate(options):
            x = W / 2 + (i - (len(options) - 1) / 2) * 74
            panel((x - 32, 208, 64, 56), core.C["x"] if i == at else core.C["v"], core.WHITE if i == at else None)
            if o == "play":
                core.arrow(x + 2, 236, 1, 0, core.C["a"], 18)
            elif o == "dress":
                center(art.cat(look, "stand", 0, 42), x, 236)
            else:
                center(art.rainbow(core.RAINBOW, 48, 30, 2), x, 238)
        x = W / 2 + (at - (len(options) - 1) / 2) * 74
        core.button("A", x + 32, 254)
        frame(False)
        if controls.pressed("a"):
            sfx("ok")
            if options[at] != "new" or sure():
                return options[at]
            say("menu_new")


def sure():
    say("sure")
    yes = False
    while True:
        if controls.pressed("left") or controls.pressed("right"):
            yes = not yes
            sfx("move")
        screen.blit(art.meadow(2, "dusk", 200), (0, 0))
        center(art.rainbow(core.RAINBOW, 160, 90, 9), W / 2, 90)
        for x, kind, on in ((170, "cross", not yes), (310, "check", yes)):
            if on:
                panel((x - 42, 148, 84, 84), core.C["x"], SUN)
            center(art.thing(kind, 66 if on else 44), x, 190)
        core.button("A", 310 if yes else 170, 244)
        frame(False)
        if controls.pressed("b"):
            return False
        if controls.pressed("a"):
            sfx("ok")
            return yes


def main():
    while True:
        what = title()
        core.wipe()
        if what == "dress" or not state["look"]:
            made = makekitty.make(state["look"], state["name"])
            core.wipe()
            if not made:
                continue
            state["look"], state["name"] = made
            core.store()
        if what == "new":
            state.update(helped=[], plays={}, story=False, done=False)
            core.store()
        try:
            if not state["story"]:
                story.beginning()
                state["story"] = True
                core.store()
            worldmap.play()
        except core.GoBack:
            core.wipe()


if __name__ == "__main__":
    try:
        main()
    except core.Quit:
        core.store()
