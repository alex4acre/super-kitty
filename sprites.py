"""The characters and small things, dot by dot. Each letter is a color from PALETTE, and . is see-through.

Change a letter and start the game to see it. HALF has the left half of things that look the same on both sides.
In the kitty and her friends these letters stand for a part, and get their color later:
  F fur   D darker fur   L belly   E ear   I inside the ear   P paw   (friends: B body, L belly, K feet)
"""

PALETTE = {
    "f": "2b1b35", "z": "5a5270", "G": "9a96ad", "s": "cfd0de", "w": "fff8f0",      # black to white
    "d": "6b3a2e", "O": "a0603c", "o": "f0862e", "n": "ffb45a", "x": "ffe3b0",      # brown to cream
    "y": "ffd93b", "Y": "e0a020", "r": "e83a48", "R": "962438", "p": "ff8fb0", "q": "d8508a", "h": "ffc9dc",
    "a": "4fb85a", "A": "2a7a50", "j": "a0e070", "b": "3a78e0", "B": "24489a", "c": "b8ecff", "l": "6cc8f4",
    "t": "2aa0a8", "T": "1c6a78", "v": "a868d8", "V": "683a98", "u": "d8b0f8", "m": "88e0b8",
}

HALF = {
    # ---- the kitty: head, then body ----
    "cat_head": """
.ff........
fEEf.......
fEIEf......
fEIIEffffff
fEIIFFFFFFF
fEFFFFFFFFF
fFFFFFFFFFF
fFFFFFFFFFF
fFFFFFFFFFF
fFFFFFFFFFF
fFFFFFFFFFF
fFFFFFFLLLL
fFFFFFLLLLL
.fFFFFLLLLL
..ffFFFLLLL
....fffffff
""",
    "cat_fold": """
...........
...........
..fff......
.fEEEffffff
fEEEEDFFFFF
fEEEDFFFFFF
fDDDFFFFFFF
""",
    "cat_body": """
....fFFFFLL
...fFFfFLLL
...fFFfLLLL
...fPPfLLLL
....ffFLLLL
.....fFFLLL
.....fFFFFF
""",
    "cat_body_up": """
.....fFFFLL
.....fFFLLL
.....fFLLLL
.....fFLLLL
.....fFLLLL
.....fFFLLL
.....fFFFFF
""",
    # ---- her friends ----
    "puppy": """
....fffffff
..ffBBBBBBB
.fKfBBBBBBB
fKKfBBBBBBB
fKKfBBBBBBB
fKKfBBBBBBB
fKKfBBBBBBB
fKKfBBBBBBB
fKKfBBBBBff
fKKfBBLLLff
fKKfBLLLLLL
.ff.fLLLLLL
....fLLLLLL
.....ffffff
""",
    "bear": """
.....ffffff
....fwwwwww
....fwwwwww
....fwwwwww
.fff.fwwwww
fBLBffsssss
fBBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBff
.fBBBBLLLff
.fBBBLLLLLL
..fBBLLLLLL
...ffLLLLLL
.....ffffff
""",
    "bunny": """
....ff.....
...fBBf....
...fBIBf...
...fBIBf...
...fBIBf...
...fBIBf...
...fBBBffff
..fBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBpp
.fpppBBBBBB
..fBBBBBBBB
...ffBBBBBB
.....ffffff
""",
    "owl": """
ff.........
fBff..fffff
fBBBffBBBBB
.fBBBBBBBBB
.fBLLLLBBBB
.fLLLLLLBBB
.fLLLLLLLBB
.fLLLLLLLBB
.fLLLLLLLoo
.fBLLLLLBoo
.fBBLLLBBBo
..fBBBBBBBB
...ffffffff
""",
    "rat": """
..ffff.....
.fBBBBf....
fBIIIBBffff
fBIIIBBBBBB
fBIIBBBBBBB
.fBBBBBBBBB
..fKKKKKKKK
..fKKKKKKKK
..fKKKKKKKK
..fKKKKKKKK
..fBBBBBBBB
..fBBBLLLpp
...fBLLLLLL
....fLLLLLL
.....ffffff
""",
    "duck": """
..........f
.........fB
.....ffffBB
...ffBBBBBB
..fBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBooo
.fnnBBooooo
.fBBBBOOOOO
..fBBBBoooo
...ffBBBBBB
.....ffffff
""",
    "bird": """
........ff.
.......fBBf
.....fffBBf
...ffBBBBBB
..fBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBBBB
.fBBBBBBooo
.fLLBBBBBoo
.fBBBBBBBBo
..fBBBBBBBB
...ffBBBBBB
.....ffffff
""",
    "body": """
....fBBBBLL
...fBBfBLLL
...fBBfLLLL
...fBBfLLLL
....ffBLLLL
.....fBBLLL
.....fBBBBB
""",
    "body_up": """
.....fBBBLL
.....fBBLLL
.....fBLLLL
.....fBLLLL
.....fBLLLL
.....fBBLLL
.....fBBBBB
""",
    # ---- things ----
    "heart": """
.fff..
frrrf.
frwrrf
frrrrr
frrrrr
.frrrr
..frrr
...frr
....fr
.....f
""",
    "flower": """
....ff
..ffpp
.fppfp
.fpppp
ffpppy
fpppyy
fpppyy
ffpppy
.fpppp
.fppfp
..ffpp
....ff
""",
    "star": """
......f
.....fy
.....fy
....fyy
fffffyy
fyyyyyy
.fyyyyy
..fyyyy
..fyyyy
.fyyyyy
.fyyfff
.fff...
""",
    "lock": """
...fff
..fGGG
.fGfff
.fGf..
ffffff
fyyyyy
fyyyff
fyyyff
fyyyyf
fYYYYY
ffffff
""",
}

WHOLE = {
    "arm_up": """
.fff....
fPPPf...
fPPFf...
.fFFf...
.fFFFf..
..fFFFff
...fFFFF
....fffF
""",
    "foot": """
.fFFf
fPPPf
fffff
""",
    "tail": """
.fff.....
fTTTf....
fTTTf....
fTTf.....
fTTf.....
fTTTf....
.fTTTff..
..fTTTTff
...ffTTTT
.....ffff
""",
    "tail_fluffy": """
..ffff...
.fLLLLf..
fLLLLLTf.
fLLLTTTf.
fTTTTTTf.
fTTTTTTf.
.fTTTTTff
.fTTTTTTT
..fffTTTT
.....ffff
""",
    "cape": """
.........fffff
.......ffCCCCC
......fCCCCCCC
.....fCCCCCCCC
....fCCCCCCCCC
...fCCCCCCCCCC
..fQCCCCCCCCCC
.fQQCCCCCCCCCC
.fQQQQCCCCCCCC
..fffffQQQQQQQ
.......fffffff
""",
    "cape_fly": """
.fff.....fffff
fCCCffff.fCCCC
fCCCCCCCfCCCCC
fQCCCCCCCCCCCC
.fQQCCCCCCCCCC
..ffQQQCCCCCCC
....fffQQQQCCC
.......ffffQQQ
...........fff
""",
    "mask_heart": """
.MM..MM.
MMMMMMMM
MMMMMMMM
MMMMMMMM
MMMMMMMM
.MMMMMM.
..MMMM..
...MM...
""",
    "mask_star": """
...MM...
...MM...
MMMMMMMM
MMMMMMMM
.MMMMMM.
.MMMMMM.
MMMMMMMM
MM....MM
""",
    "rat_tail": """
fff.......
fppf......
.fppf.....
..fpf.....
..fpf.....
..fppfff..
...fppppff
....ffpppp
......ffff
""",
    "apple": """
......ff....
.....fdfff..
.....fdfaaf.
..ffffdffff.
.frrrfdfrrf.
frwrrrrrrrrf
frwrrrrrrrrf
frrrrrrrrrrf
frrrrrrrrRrf
.frrrrrrRRf.
.fRrrrrRRRf.
..ffRRRRff..
....ffff....
""",
    "fish": """
....fffff.....
..fflllllff.ff
.fllllblllffbf
fllllllblllbbf
flfwlllbllbbbf
flfflllbllbbbf
fllllllblllbbf
.fllllblllffbf
..ffccccff..ff
....ffff......
""",
    "yarn": """
...fffff....
.ffphpppff..
fpphppqqppf.
fphppqpppqf.
fphpqpphppqf
fppqpphpppqf
fpqpphpppqqf
fpqphpppqpqf
.fqpppqqpqf.
.ffqqqpppffp
...fffffppp.
""",
    "ball": """
...ffffff...
..frrwwwbbf.
.frrrwwbbbbf
frrrrwwbbbbf
frrrrwwbbbwf
fwwrrffbbwwf
fwwwwffwwwwf
fwwwyyyywwwf
fwwyyyyyywwf
.fwyyyyyywf.
..fyyyyyyf..
...ffffff...
""",
    "moon": """
....fffff...
..ffuuuff...
.fuuuff.....
.fuuuf......
fuuuf.......
fuuuf.......
fuuuf.....ff
fvuuuf..ffuf
.fvuuuffuuuf
.fvvuuuuuuf.
..ffvvvvff..
....ffff....
""",
    "cherry": """
.......fff
......faaf
.....fAff.
....fAf...
..fffff...
.frrrrrf..
frwrrrrrf.
frwrrrrrf.
frrrrrrRf.
.frrrrRf..
..fffff...
""",
    "check": """
...ffffff...
..faaaaaaf..
.faaaaaaaaf.
faaaaaaawaaf
faaaaaawwaaf
fawaaawwaaaf
fawwawwaaaaf
faawwwaaaaaf
faaawaaaaaaf
.fAaaaaaaAf.
..fAAAAAAf..
...ffffff...
""",
    "cross": """
...ffffff...
..frrrrrrf..
.frrrrrrrrf.
frrwwrrwwrrf
frrwwwwwwrrf
frrrwwwwrrrf
frrrwwwwrrrf
frrwwwwwwrrf
frrwwrrwwrrf
.fRrrrrrrRf.
..fRRRRRRf..
...ffffff...
""",
    "note": """
...fffff
...fffff
...f...f
...f...f
...f...f
.fff.fff
ffffffff
.ff..ff.
""",
    "sponge": """
.ffffffffffff.
fyyyyyyyyyyyyf
fyYYyyyyyYYyyf
fyYYyyYyyYYyyf
fyyyyyyyyyyyyf
fyyyYYyyyyyYyf
fyYyYYyyYYyyyf
fyyyyyyyYYyyyf
fYYYYYYYYYYYYf
.ffffffffffff.
""",
    "shower": """
........ffff
.......fGGsf
......fGGsf.
.ffffffGsf..
fssssssssf..
fsGGGGGGsf..
.ffffffff...
.l..l..l....
""",
    "towel": """
ffffffffffffff
fppppppppppppf
fhhhhhhhhhhhhf
fppppppppppppf
fppppppppppppf
fhhhhhhhhhhhhf
fppppppppppppf
fppppppppppppf
fhhhhhhhhhhhhf
fqqqqqqqqqqqqf
f.f.f.f.f.f.ff
""",
    "pencil": """
.........ff.
........fppf
.......fsppf
......fyfsf.
.....fyyyf..
....fyyyf...
...fyyyf....
..fnyyf.....
.fxnnf......
.fxxf.......
.fff........
""",
    "sack": """
...r.o.y....
..frfofyfa..
..fdOOOOdf..
...fdOOdf...
...fxxxxf...
..fOOOOOdf..
.fOOOOOOOdf.
fOOnOOOOOOdf
fOOOOOOOOOdf
fOOOOOOOOddf
fdOOOOOOdddf
.fddddddddf.
..ffffffff..
""",
    "print": """
.d.d.d.
.d.d.d.
.......
..ddd..
.ddddd.
.ddddd.
""",
    "print_small": """
d.d.d
.....
.ddd.
.ddd.
""",
    "flower_small": """
.pp..
pyyp.
pyyp.
.pp..
.a...
.aa..
""",
    "drop": """
..ff..
..fl..
.fllf.
.fllf.
flcllf
fcclbf
fllbbf
.ffff.
""",
}
