"""The parts every screen shares: the picture, the buttons, sound, talking and saving.

The screen has 240 x 135 big dots. Places are counted in half dots, 480 x 270, so that things can
move slowly and still smoothly. px draws shapes in half dots.
"""
import json
import math
import os
import random
from pathlib import Path

import pygame
from arcade_input import Controls

from font import LETTERS
from sprites import PALETTE

W, H = 480, 270
HERE = Path(__file__).resolve().parent
C = {letter: tuple(bytes.fromhex(color)) for letter, color in PALETTE.items()}
WHITE, INK, SUN = C["w"], C["f"], C["y"]
RAINBOW = [C[c] for c in "royalbv"]


class Quit(Exception):
    """The player is leaving the game."""


class GoBack(Exception):
    """B was held: back to the map (or from the map to the title)."""


pygame.mixer.pre_init(32000, -16, 2, 1024)
pygame.init()
screen = pygame.display.set_mode((W // 2, H // 2), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Super Kitty")
pygame.mouse.set_visible(False)
clock = pygame.time.Clock()
controls = Controls()
LINES = json.loads((HERE / "voice_lines.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- saving

SAVE = Path(os.environ.get("ARCADE_SAVE_DIR", ".")) / "super-kitty.json"
NEW = {"look": None, "name": "", "helped": [], "plays": {}, "story": False, "done": False}


def load():
    data = json.loads(json.dumps(NEW))
    try:
        saved = json.loads(SAVE.read_text(encoding="utf-8"))
        data.update({k: v for k, v in saved.items() if k in NEW and isinstance(v, (type(NEW[k]), dict))})
    except (OSError, ValueError, AttributeError):
        pass
    return data


def store():
    try:
        temp = SAVE.with_suffix(".new")
        temp.write_text(json.dumps(state), encoding="utf-8")
        temp.replace(SAVE)
    except OSError:
        pass


state = load()

# ---------------------------------------------------------------- sound

_sounds = {}
_music = [None]
_voice_left = [0]       # frames until the voice is done
_queue = []


def _sound(folder, name):
    key = folder + "/" + name
    if key not in _sounds:
        _sounds[key] = None
        if pygame.mixer.get_init():
            try:
                _sounds[key] = pygame.mixer.Sound(str(HERE / (key + ".ogg")))
            except (pygame.error, OSError):
                pass
    return _sounds[key]


if pygame.mixer.get_init():
    pygame.mixer.set_num_channels(10)
    pygame.mixer.set_reserved(1)        # channel 0 is the voice


def sfx(name, volume=0.5):
    s = _sound("sounds", name)
    if s:
        s.set_volume(volume)
        s.play()


def music(name):
    if _music[0] == name or not pygame.mixer.get_init():
        return
    _music[0] = name
    try:
        pygame.mixer.music.load(str(HERE / "sounds" / (name + ".ogg")))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


def say(*names, wait=False):
    """Read lines out loud. With wait, they come after what is being said now."""
    if not wait:
        _queue.clear()
        _voice_left[0] = 0
        if pygame.mixer.get_init():
            pygame.mixer.Channel(0).stop()
    _queue.extend(names)


def talking():
    return _voice_left[0] > 0 or bool(_queue)


def _voice_step():
    if _voice_left[0] > 0:
        _voice_left[0] -= 1
        if _voice_left[0] == 0 and not _queue and pygame.mixer.get_init():
            pygame.mixer.music.set_volume(0.3)
    elif _queue:
        s = _sound("voice", _queue.pop(0))
        if s:
            pygame.mixer.Channel(0).play(s)
            pygame.mixer.music.set_volume(0.1)
        _voice_left[0] = int((s.get_length() if s else 1.5) * 60) + 8


# ---------------------------------------------------------------- pictures

class px:
    """pygame.draw, but in half dots."""

    @staticmethod
    def _box(r):
        x, y, w, h = r
        x0, y0 = round(x / 2), round(y / 2)
        return x0, y0, max(1, round((x + w) / 2) - x0), max(1, round((y + h) / 2) - y0)

    @staticmethod
    def fill(surface, color, rect):
        surface.fill(color, px._box(rect))

    @staticmethod
    def ellipse(surface, color, rect):
        pygame.draw.ellipse(surface, color, px._box(rect))

    @staticmethod
    def circle(surface, color, at, r):
        pygame.draw.circle(surface, color, (round(at[0] / 2), round(at[1] / 2)), max(1, round(r / 2)))

    @staticmethod
    def line(surface, color, a, b, w=2):
        pygame.draw.line(surface, color, (round(a[0] / 2), round(a[1] / 2)), (round(b[0] / 2), round(b[1] / 2)), max(1, w // 2))

    @staticmethod
    def polygon(surface, color, pts):
        pygame.draw.polygon(surface, color, [(round(x / 2), round(y / 2)) for x, y in pts])

    @staticmethod
    def blit(surface, image, at):
        surface.blit(image, (round(at[0] / 2), round(at[1] / 2)))


def canvas(w=W, h=H, color=None):
    s = pygame.Surface((w // 2, h // 2))
    if color:
        s.fill(color)
    return s


_texts = {}


def text(words, size=20, color=WHITE, edge=INK):
    """Words as a picture, with a dark line around them. Kept, so it is only made once."""
    big = 3 if size >= 60 else 2 if size >= 34 else 1
    key = (words, big, color, edge)
    if key not in _texts:
        if len(_texts) > 300:
            _texts.clear()
        dots = [(i * 6 + x, y) for i, c in enumerate(words) for x, column in enumerate(bytes.fromhex(LETTERS.get(c, LETTERS["?"])))
                for y in range(8) if column >> y & 1]
        image = pygame.Surface((len(words) * 6 * big + 2, 8 * big + 3), pygame.SRCALPHA)
        if edge:        # around it, and a bit more below
            for x, y in dots:
                image.fill(edge, (x * big, y * big, big + 2, big + 3))
        for x, y in dots:
            image.fill(color, (x * big + 1, y * big + 1, big, big))
        _texts[key] = image.convert_alpha()
    return _texts[key]


def center(image, x, y):
    screen.blit(image, (round(x / 2) - image.get_width() // 2, round(y / 2) - image.get_height() // 2))


def feet(image, x, y):
    """Draw a picture so that it stands at x, y."""
    screen.blit(image, (round(x / 2) - image.get_width() // 2, round(y / 2) - image.get_height()))


def frame_box(surface, rect, color=WHITE, edge=INK, line=None):
    """A box like in an old game, with its corners cut off. line is a second line inside."""
    x, y, w, h = px._box(rect)
    surface.fill(edge, (x + 1, y, w - 2, h))
    surface.fill(edge, (x, y + 1, w, h - 2))
    surface.fill(color, (x + 1, y + 1, w - 2, h - 2))
    if line:
        pygame.draw.rect(surface, line, (x + 1, y + 1, w - 2, h - 2), 2)


def panel(rect, color=WHITE, line=None):
    frame_box(screen, rect, color, INK, line)


BUTTON = ["...fffff...", ".ffcccccff.", ".fcccccccf.", "fcccccccccf", "fcccccccccf", "fcccccccccf", "fcccccccccf",
          "fcccccccccf", ".fdddddddf.", ".ffdddddff.", "...fffff..."]
_buttons = {}


def button(letter, x, y):
    """A round button with its letter, pressed now and then."""
    down = now() % 50 < 14
    if (letter, down) not in _buttons:
        light, dark = (C["a"], C["A"]) if letter == "A" else (C["r"], C["R"])
        s = pygame.Surface((11, 11), pygame.SRCALPHA)
        for j, row in enumerate(BUTTON):
            for i, c in enumerate(row):
                if c != ".":
                    s.set_at((i, j), {"f": INK, "c": light, "d": light if down else dark}[c])
        s.blit(text(letter, 20, WHITE, None), (2, 0))
        _buttons[letter, down] = s
    center(_buttons[letter, down], x, y + 2 * down)


def arrow(x, y, dx, dy, color=SUN, size=10):
    """An arrow head made of steps."""
    n = max(3, round(size / 2))
    x, y = round(x / 2), round(y / 2)
    if abs(dx) >= abs(dy):
        way = 1 if dx > 0 else -1
        parts = [((x + way * (i - n // 2), y - (n - 1 - i), 1, 2 * (n - 1 - i) + 1)) for i in range(n)]
    else:
        way = 1 if dy > 0 else -1
        parts = [((x - (n - 1 - i), y + way * (i - n // 2), 2 * (n - 1 - i) + 1, 1)) for i in range(n)]
    for px_, py, w, h in parts:
        screen.fill(INK, (px_ - 1, py - 1, w + 2, h + 2))
    for part in parts:
        screen.fill(color, part)


def subtitle(words):
    """What is being said, for the grown ups."""
    lines, line = [], ""
    for word in words.split():
        if len(line) + len(word) > 34:
            lines, line = lines + [line], ""
        line += (" " if line else "") + word
    lines.append(line)
    top = H - 14 - 18 * len(lines)
    px.fill(screen, INK, (0, top, W, H - top))
    px.fill(screen, SUN, (0, top + 2, W, 2))
    for i, line in enumerate(lines):
        center(text(line, 20, WHITE, None), W / 2, top + 16 + 18 * i)


class Bits:
    """Confetti, sparkles and splashes."""

    def __init__(self):
        self.all = []

    def burst(self, x, y, colors=RAINBOW, n=14, speed=3.0, gravity=0.12):
        for _ in range(n):
            a, s = random.random() * math.tau, speed * random.uniform(.3, 1)
            self.all.append([x, y, math.cos(a) * s, math.sin(a) * s - 1, gravity, random.randint(24, 50),
                             random.choice(colors), random.randint(1, 2)])
        del self.all[:-160]

    def rain(self):
        self.all.append([random.randrange(W), -5, random.uniform(-.5, .5), 1.4, .01, 190, random.choice(RAINBOW), 2])
        del self.all[:-160]

    def draw(self, ox=0):
        for b in self.all:
            b[0] += b[2]
            b[1] += b[3]
            b[3] += b[4]
            b[5] -= 1
            screen.fill(b[6], (int((b[0] - ox) / 2), int(b[1] / 2), b[7], b[7]))
        self.all = [b for b in self.all if b[5] > 0]


# ---------------------------------------------------------------- one frame

_now = [0]
_hold = [0]


def now():
    return _now[0]


def frame(back=True):
    """Show what was drawn and wait for the next frame. Every loop calls this once."""
    if back:
        _hold[0] = _hold[0] + 1 if controls.held("b") else 0
        if _hold[0] > 8:        # a little ring fills up, so a stray press does nothing
            panel((W / 2 - 40, H / 2 - 34, 80, 68), WHITE, SUN)
            center(pygame.transform.scale(_icon("home"), (26, 26)), W / 2, H / 2 - 6)
            px.fill(screen, INK, (W / 2 - 30, H / 2 + 20, 60, 8))
            px.fill(screen, C["a"], (W / 2 - 28, H / 2 + 22, 56 * min(1, _hold[0] / 60), 4))
    pygame.display.flip()
    passed = clock.tick(60)
    controls.update(pygame.event.get())
    if not controls.quit and (controls.pressed("menu") or passed > 5000):       # or it just woke up
        pause(back)
    _now[0] += 1
    _voice_step()
    if controls.quit:
        raise Quit
    if back and _hold[0] > 60:
        _hold[0] = 0
        raise GoBack


ICONS = {
    "play": ["ff.......", "faff.....", "faaaff...", "faaaaaff.", "faaaaaaaf", "faaaaaff.", "faaaff...", "faff.....", "ff......."],
    "home": ["....f....", "...frf...", "..frrrf..", ".frrrrrf.", "frrrrrrrf", ".fxxxxxf.", ".fxfffxf.", ".fxfffxf.", ".fffffff."],
    "exit": ["ffffff...", "fOOOOf...", "fOOOOf.f.", "fOOOOf.ff", "fOOyfffrf", "fOOOOf.ff", "fOOOOf.f.", "fOOOOf...", "ffffff..."],
}


def _icon(name):
    s = pygame.Surface((9, 9), pygame.SRCALPHA)
    for y, row in enumerate(ICONS[name]):
        for x, c in enumerate(row):
            if c != ".":
                s.set_at((x, y), C[c])
    return s


def pause(back):
    """Go on, back to the map (or the title), or leave. In pictures, and out loud."""
    options = ["play", "home", "exit"] if back else ["play", "exit"]
    icons = {o: pygame.transform.scale(_icon(o), (27, 27)) for o in options}
    behind = screen.copy()
    if pygame.mixer.get_init():
        pygame.mixer.music.pause()
        pygame.mixer.stop()
    _queue.clear()
    _voice_left[0] = 0
    at, choice, t = 0, None, 0
    while not choice:
        clock.tick(60)
        controls.update(pygame.event.get())
        t += 1
        if controls.quit:
            raise Quit
        move = controls.pressed("right") - controls.pressed("left")
        if move:
            at = (at + move) % len(options)
            sfx("move")
            say("pause_" + options[at])
        if controls.pressed("b") or controls.pressed("menu"):
            choice = "play"
        elif controls.pressed("a"):
            choice = options[at]
        _voice_step()
        screen.blit(behind, (0, 0))
        panel((60, 60, 360, 150), C["V"], SUN)
        center(text("PAUSE", 40, SUN), W / 2, 86)
        for i, o in enumerate(options):
            x = W / 2 + (i - (len(options) - 1) / 2) * 100
            panel((x - 40, 112, 80, 76), C["x"] if i == at else C["v"], WHITE if i == at else None)
            center(icons[o], x, 150)
            if i == at:
                center(text("A", 20, C["j"]), x, 198)
        pygame.display.flip()
    controls.update([])         # so the same press doesn't do something in the game
    if choice == "exit":
        raise Quit
    say()
    if pygame.mixer.get_init():
        pygame.mixer.music.unpause()
        pygame.mixer.music.set_volume(0.3)
    if choice == "home":
        _hold[0] = 0
        raise GoBack


def wipe():
    """Black blocks close over the picture. The next screen simply starts."""
    old = screen.copy()
    blocks = [(x, y) for y in range(0, H // 2, 15) for x in range(0, W // 2, 15)]
    blocks.sort(key=lambda b: b[0] + b[1])
    for i in range(1, 17):
        screen.blit(old, (0, 0))
        for x, y in blocks[:len(blocks) * i // 16]:
            screen.fill(INK, (x, y, 15, 15))
        frame(False)


def tell(name, draw, subtitles=True):
    """Say one line while draw() paints. A goes on, once it had a moment."""
    say(name)
    age = 0
    while age < 12 or talking():
        draw()
        if subtitles:
            subtitle(LINES.get(name, ""))
        frame(False)
        age += 1
        if age > 25 and controls.pressed("a"):
            say()
            break
