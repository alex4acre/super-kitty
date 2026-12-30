# Super Kitty

A game for a four-year-old who can't read yet, for [Arcade Box](https://github.com/alex4acre/arcade-box).
Rascal Rat stole Kitty Town's rainbow. She makes her own hero kitty, follows the rat down the path,
and helps her friends. Every friend helped brings back one color. Then she finds out why he took it.

Everything is said out loud and shown in pictures. Nobody can lose, nothing is timed, and hints
appear when she waits or misses. Games get a little harder each time they are played again.

| Friend | Game | Buttons |
|---|---|---|
| Duck | Pick up the apples, then catch the rat | stick |
| Kitten | Run and jump over the roofs | stick, A |
| Puppy | Scrub, rinse and dry | stick |
| Bear | Tower of Hanoi, with pancakes | stick, A |
| Birds | Sing the song back | stick (A hears it again) |
| Owl | Find the pairs | stick, A |
| Bunny | Make the cupcake in the picture | stick, A |

**Hold B** goes back to the map, or from the map to the title. **MENU** (+ or -) pauses: keep playing, go back, or leave.

## Changing it

- **Your own voice:** record over any file in `voice/`. `voice_lines.json` lists what each one says.
  For her kitty's name, record `voice/hello.ogg`: it is used for names that are spelled out.
- **The pictures:** `sprites.py` has the characters and small things dot by dot. Each letter is a color. Change one
  and start the game to see it. Houses and scenery are drawn with plain shapes in `art.py`.
- **Kitties, colors, capes and masks:** the lists at the top of `art.py`. A new color also needs its
  name in `voice_lines.json`.
- **The path:** `SPOTS` and `PATHS` in `worldmap.py`.
- **A new mini game:** a file in `games/` with `play(level)` that returns when she has won, one line in
  `games/__init__.py`, and a place on the path.

The screen has 240 x 135 dots and one small palette, like an old console. All pictures are made for this game, and all sounds and music are made by `tools/make_sounds.py`
(square waves, a triangle and noise; the voice is SVOX Pico). The letters in `font.py` are MakeCode Arcade's small
font (MIT License, in that file).
