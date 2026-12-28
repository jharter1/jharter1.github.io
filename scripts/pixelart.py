"""Render the hero pixel art to _includes/pixel-art.svg.

Edit the drawing in ART below. One character is one pixel, and LEGEND maps
characters to CSS classes (colours live in _sass/_pixel-art.scss).

    python3 scripts/pixelart.py > _includes/pixel-art.svg
"""
import sys

ART = """
................................................
................................................
................................................
....C....C......................................
....CCCCCC......................................
....CECCEC......................................
....CCccCC...C..................................
...CCCCCCCC.C...................................
...CCcCCcCCCC......HHHHHHHHHH...................
...CccCCccCC.......HHHHHHHHHH...................
..KKKKKKKKKKK......HHHHHHHHHH...................
..KRRRRRRRRRK......HSHHSSHSSH...................
..KRrrrrrrrRK......SSSSSSSSSS...................
..KRKrKrrGGRK......SSSKSSKSSS...................
..KRrrrrrrrRK.......SSSSSSSS....................
..KRRRRRRRRRK.......SSMSSMSS..........~.........
..KRrrrrrrrRK.......SSSMMSSS...........~........
..KRKrKrrGYRK.......SSSSSSSS..........~.........
..KRrrrrrrrRK..KKKKKKKKKKKKKKKKKK....~..........
..KRRRRRRRRRK..KLLLLLLLLLLLLLLLLK.....~.........
..KRrrrrrrrRK..KLLLLLLAAAALLLLLLK...............
..KRKrKrrGGRK.TKLLLLLLA_LALLLLLLKT..KKKKK.......
..KRrrrrrrrRKTTKLLLLLLALLALLLLLLKTT.KFFFKK......
..KRRRRRRRRRKTTKLLLLLLAAAALLLLLLKTT.KUUUK.K.....
..KRrrrrrrrRKTTKLLLLLLLLLLLLLLLLKTT.KUUUKK......
..KRKrKrrGYRKTTKKKKKKKKKKKKKKKKKKTT.KKKKK.......
..KRrrrrrrrRKDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD.
..KRRRRRRRRRKdddddddddddddddddddddddddddddddddd.
..KRrrrrrrrRK.dd............................dd..
..KRrrrrrrrRK.dd............................dd..
..KRRRRRRRRRK.dd............................dd..
..KKKKKKKKKKK.dd............................dd..
"""

# char -> CSS class. "." is transparent.
LEGEND = {
    "K": "px-k",   # outline
    "R": "px-rk",  # rack body
    "r": "px-rp",  # rack faceplate
    "C": "px-ct",  # cat
    "c": "px-cd",  # cat stripes
    "E": "px-e",   # cat eyes
    "H": "px-h",   # hair
    "S": "px-s",   # skin
    "M": "px-m",   # mouth
    "T": "px-t",   # shirt
    "L": "px-l",   # laptop lid
    "A": "px-a",   # laptop sticker
    "D": "px-dk",  # desk top
    "d": "px-dd",  # desk shadow / legs
    "U": "px-mg",  # mug
    "F": "px-cf",  # coffee
}

# Animated pixels: char -> (CSS class, animation class, number of variants).
# Variants get staggered timings so the LEDs and steam don't pulse in sync.
ANIMATED = {
    "G": ("px-g", "px-led", 3),     # green LED
    "Y": ("px-y", "px-led", 3),     # amber LED
    "_": ("px-a2", "px-cursor", 1), # blinking cursor on the sticker
    "~": ("px-st", "px-steam", 3),  # coffee steam
}

TITLE = ("Pixel art of Jack at a laptop next to a homelab server rack, "
         "with a cat on top and a mug of coffee")


def render(art):
    rows = art.strip("\n").split("\n")
    width, height = max(map(len, rows)), len(rows)
    paths, rects, seen = {}, [], {}

    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch in ANIMATED:
                cls, anim, variants = ANIMATED[ch]
                n = seen.get(ch, 0)
                seen[ch] = n + 1
                extra = f" {anim}" + (f" {anim}-{n % variants + 1}" if variants > 1 else "")
                rects.append(f'<rect class="{cls}{extra}" x="{x}" y="{y}" width="1" height="1"/>')
                x += 1
            elif ch in LEGEND:
                run = 1
                while x + run < len(row) and row[x + run] == ch:
                    run += 1
                paths.setdefault(LEGEND[ch], []).append(f"M{x} {y}h{run}v1h-{run}z")
                x += run
            else:
                x += 1

    return "\n".join([
        f'<svg class="pixel-art" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        'shape-rendering="crispEdges" role="img" aria-labelledby="pixel-art-title">',
        f'<title id="pixel-art-title">{TITLE}</title>',
        *(f'<path class="{cls}" d="{"".join(d)}"/>' for cls, d in paths.items()),
        *rects,
        "</svg>",
    ]) + "\n"


if __name__ == "__main__":
    sys.stdout.write(render(ART))
