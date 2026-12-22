"""Draw the existing CS231n examples as handwritten notes.

Run python3 tools/cs231n_concepts.py [lecture numbers] with Pillow.
Place Kalam-Regular.ttf and NanumPenScript-Regular.ttf in ~/.cache/cs231n-notes
(or set CS231N_FONT_DIR). Both are available from Google Fonts:
https://github.com/google/fonts/tree/main/ofl/kalam
https://github.com/google/fonts/tree/main/ofl/nanumpenscript
The site only needs the exported GIFs.
"""

from functools import lru_cache
from math import atan2, ceil, cos, exp, hypot, log, pi, sin
import os
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets/img/posts/ai"
FONTS = Path(os.environ.get("CS231N_FONT_DIR", Path.home() / ".cache/cs231n-notes"))
W, H, S = 1120, 630, 2
PAPER = "#fffef9"
GRID = "#e5edf2"
INK = "#242a37"
BLUE = "#164fa0"
RED = "#c2353f"
MUTED = "#5c6676"
FAINT = "#9eacb8"
YELLOW = "#fff093"
WASH = "#d5e7fd"
GREEN = "#23755e"


@lru_cache(None)
def font(ko, size):
    return ImageFont.truetype(
        str(FONTS / ("NanumPenScript-Regular.ttf" if ko else "Kalam-Regular.ttf")), size * S
    )


def lerp(a, b, p):
    return a + (b - a) * p


def ease(t):
    return t * t * (3 - 2 * t)


def part(t, lo=0, hi=1):
    return max(0, min(1, (t - lo) / (hi - lo)))


def mix(c1, c2, p):
    a, b = bytes.fromhex(c1[1:]), bytes.fromhex(c2[1:])
    return "#" + bytes(round(lerp(i, j, p)) for i, j in zip(a, b)).hex()


def xy(points):
    return [(round(x * S), round(y * S)) for x, y in points]


def line(points, c=INK, w=3):
    draw.line(xy(points), fill=c, width=max(1, round(w * S)), joint="curve")


def poly(points, c):
    draw.polygon(xy(points), fill=c)


def oval(x, y, u, v, c, stroke=None, w=2):
    draw.ellipse(xy([(x, y), (u, v)]), fill=c, outline=stroke, width=round(w * S))


def dot(x, y, r, c=INK):
    oval(x - r, y - r, x + r, y + r, c)


@lru_cache(None)
def paper():
    sheet = Image.new("RGB", (W * S, H * S), PAPER)
    grid = ImageDraw.Draw(sheet)
    for x in range(17, W, 36):
        grid.line(xy([(x, 0), (x, H)]), GRID, S)
    for y in range(11, H, 36):
        grid.line(xy([(0, y), (W, y)]), GRID, S)
    return sheet


def begin():
    global im, draw
    im = paper().copy()
    draw = ImageDraw.Draw(im)


def end():
    return im.resize((W, H), Image.Resampling.LANCZOS)


def write(x, y, text, size=44, c=INK, align="center", p=1):
    """Reveal the line of writing from the left. Align by the actual ink bounds."""
    if p <= 0:
        return
    text = str(text)
    ko = any("\uac00" <= ch <= "\ud7a3" for ch in text)
    f = font(ko, round(size * 1.18) if ko else size)
    left, top, right, bottom = f.getbbox(text)
    width = right - left
    a = round(x * S - {"left": 0, "center": width / 2, "right": width}[align])
    b = round(y * S - (bottom - top) / 2)
    assert -1 <= a and a + width <= W * S + 1 and b >= 0 and b + bottom - top <= H * S, (
        text,
        x,
        y,
        size,
    )
    if p >= 1:
        draw.text((a - left, b - top), text, font=f, fill=c)
    else:
        mask = Image.new("L", (max(1, round(width * p)), bottom - top))
        ImageDraw.Draw(mask).text((-left, -top), text, font=f, fill=255)
        im.paste(c, (a, b, a + mask.width, b + mask.height), mask)


def ink(points, c=INK, w=3, p=1):
    """Trace the stroke by length, with a lighter touch at the two ends."""
    if p <= 0:
        return
    lengths = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    length = sum(lengths)
    if length < 0.1:
        return
    upto = length * p
    used = 0
    for a, b, ds in zip(points, points[1:], lengths):
        if used >= upto:
            break
        t = min(1, (upto - used) / max(0.001, ds))
        tip = (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
        q = (used + ds * 0.5) / length
        radius = w * (0.38 + 0.14 * sin(pi * q) + 0.04 * sin(19 * q))
        line([a, tip], c, 2 * radius)
        dot(*tip, 0.72 * radius, c)
        used += ds


def pen(x, y, u, v, c=INK, w=3, p=1, bend=0):
    # Use a fixed waviness for this line so stationary ink never jitters.
    normal = atan2(v - y, u - x) + pi / 2
    length = hypot(v - y, u - x)
    count = max(6, ceil(length / 9))
    path = []
    for i in range(count + 1):
        t = i / count
        drift = sin(t * pi) * (
            bend
            + min(length / 120, 1) * (0.9 * sin(9 * t + 0.1 * x) + 0.5 * sin(21 * t + 0.07 * y))
        )
        path.append((lerp(x, u, t) + drift * cos(normal), lerp(y, v, t) + drift * sin(normal)))
    ink(path, c, w, p)


def ring(x, y, rx, ry, c=RED, p=1, w=3.4):
    path = []
    for j in range(53):
        t = j / 52
        a = -1.18 - 2.1 * pi * t
        dx = rx * cos(a) + 1.5 * sin(3 * a + 0.03 * x)
        dy = ry * sin(a) - 0.065 * dx + 1.1 * sin(2 * a + y) + 2.7 * (t - 0.5)
        path.append((x + dx, y + dy))
    ink(path, c, w, p)


def mark(x, y, u, h=19, c=YELLOW, p=1):
    if p <= 0:
        return
    v = lerp(x, u, p)
    poly(
        [
            (x - 4, y - h / 2 + 2),
            (lerp(x, v, 0.55), y - h / 2 - 2),
            (v + 4, y - h / 2 - 4),
            (v - 1, y + h / 2 - 2),
            (lerp(x, v, 0.22), y + h / 2 + 2),
            (x - 7, y + h / 2),
        ],
        c,
    )


def underline(x, y, u, c=RED, p=1):
    pen(x, y, u, y - 2, c, 3.5, p, -1.8)
    if p > 0.8:
        pen(u - 2, y + 3, lerp(x, u, 0.53), y + 5, c, 1.9, part(p, 0.8), 1)


def arrow(x, y, u, v, c=INK, p=1, bend=0, w=3):
    pen(x, y, u, v, c, w, part(p, 0, 0.84), bend)
    angle = atan2(v - y, u - x) - atan2(pi * bend, hypot(u - x, v - y))
    for i, a in enumerate([angle + 0.48, angle - 0.43]):
        pen(u, v, u - 18 * cos(a), v - 18 * sin(a), c, w, part(p, 0.84 + i * 0.06, 0.94 + i * 0.06))


def grid(x, y, n, m, dx, dy, c=INK, w=2):
    for i in range(n + 1):
        pen(x + i * dx, y - 1, x + i * dx, y + m * dy + 1, c, w, bend=1.2 * sin(i))
    for i in range(m + 1):
        pen(x - 1, y + i * dy, x + n * dx + 1, y + i * dy, c, w, bend=1.1 * cos(i))


def bracket(x, y, u, v, c=INK):
    for a, d in [(x, 1), (u, -1)]:
        pen(a + 14 * d, y - 1, a, y, c, 3)
        pen(a, y, a - 2, v, c, 3, bend=d * 2)
        pen(a - 2, v, a + 14 * d, v - 1, c, 3)


def sub(x, y, s, index, size=46, c=INK):
    write(x, y, s, size, c, "right")
    write(x + 2, y + size * 0.30, index, round(size * 0.62), c, "left")


def digit(x, y, value, p, c=BLUE):
    # Record the pen paths of the four maxima in the original 4x4 example.
    paths = {
        6: [
            [
                (12, -25),
                (2, -20),
                (-9, -9),
                (-14, 5),
                (-13, 17),
                (-5, 23),
                (5, 22),
                (12, 12),
                (10, 3),
                (3, -1),
                (-6, 1),
                (-13, 10),
            ]
        ],
        8: [
            [
                (3, -1),
                (-9, -10),
                (-10, -19),
                (-3, -25),
                (8, -24),
                (14, -17),
                (10, -8),
                (-7, 4),
                (-15, 14),
                (-12, 21),
                (-3, 24),
                (7, 21),
                (12, 13),
                (9, 5),
                (1, -2),
            ]
        ],
        3: [
            [
                (-11, -21),
                (-1, -25),
                (12, -23),
                (10, -14),
                (-2, -2),
                (8, -2),
                (13, 7),
                (8, 18),
                (-3, 23),
                (-15, 19),
            ]
        ],
        4: [[(4, -25), (-16, 7), (14, 5)], [(8, -14), (3, 23)]],
    }
    for i, path in enumerate(paths[value]):
        t = part(p, i / len(paths[value]), (i + 1) / len(paths[value]))
        if value == 4:
            ink([(x + a, y + b) for a, b in path], c, 5, t)
            continue
        # Catmull-Rom interpolation keeps the handwritten turn at each point.
        path = [path[0]] + path + [path[-1]]
        curve = []
        for a, b, d, e in zip(path, path[1:], path[2:], path[3:]):
            for step in range(6):
                r = step / 6
                curve.append(
                    tuple(
                        o
                        + v
                        + 0.5
                        * r
                        * (
                            (z - u)
                            + r * ((2 * u - 5 * v + 4 * z - h) + r * (-u + 3 * v - 3 * z + h))
                        )
                        for o, u, v, z, h in zip((x, y), a, b, d, e)
                    )
                )
        ink(curve, c, 5, t)


def pooling(k, p):
    begin()
    values = [1, 1, 2, 4, 5, 6, 7, 8, 3, 2, 1, 0, 1, 2, 3, 4]
    mark(79, 83, 365, 23)
    write(77, 68, "Max pooling", 58, INK, "left")
    write(583, 71, "2 × 2", 46, BLUE)
    write(859, 71, "stride = 2", 44, BLUE)
    x, y, step = 106, 148, 84
    grid(x, y, 4, 4, step, step, INK, 2.1)
    pen(x + 168, y - 4, x + 168, y + 339, INK, 3.6)
    pen(x - 4, y + 168, x + 341, y + 168, INK, 3.6)
    grid(762, 207, 2, 2, 109, 109, INK, 2.5)
    for i, v in enumerate(values):
        a = x + (i % 4 + 0.5) * step
        b = y + (i // 4 + 0.5) * step
        write(a + 1.7 * sin(i), b + 1.7 * cos(2 * i), v, 48)
    for j in range(k + 1):
        idx = [8 * (j // 2) + 2 * (j % 2) + offset for offset in (0, 1, 4, 5)]
        pos = max(idx, key=values.__getitem__)
        a = x + (pos % 4 + 0.5) * step
        b = y + (pos // 4 + 0.5) * step
        t = 1 if j < k else p
        ring(a, b, 29, 30, RED, part(t, 0, 0.37), 3.7)
        if j == k:
            write(601, 258, "max", 46, BLUE)
            arrow(497, 319, 699, 314, BLUE, part(t, 0.25, 0.57), -13, 3.8)
            expression = "max( " + ", ".join(str(values[i]) for i in idx) + " ) ="
            write(707, 556, expression, 48, INK, "right")
            write(757, 554, values[pos], 56, RED, p=part(t, 0.32, 0.6))
            underline(725, 590, 792, RED, part(t, 0.61, 0.91))
        digit(816.5 + 109 * (j % 2), 261.5 + 109 * (j // 2), values[pos], part(t, 0.51))
    return end()


def softmax(k, p):
    begin()
    scores = [3.2, 5.1, -1.7]
    exps = [exp(x) for x in scores]
    prob = [x / sum(exps) for x in exps]
    write(68, 74, "Softmax", 62, INK, "left")
    underline(68, 113, 267, BLUE)
    write(876, 72, "정답은 cat", 44, BLUE)
    underline(77, 272, 155, BLUE)
    for i, (a, title) in enumerate(zip((296, 640, 956), ("score", "exp(s)", "p"))):
        write(a, 160, title, 39, MUTED)
        bracket(a - 92, 202, a + 92, 449)
        if i:
            t = p if k == i else int(k > i)
            if t:
                arrow(a - 206, 320, a - 126, 320, BLUE, part(t, 0, 0.34), -5)
        for j, v in enumerate(scores):
            y = 244 + 79 * j
            if not i:
                write(115, y, ("cat", "car", "frog")[j], 44, BLUE if not j else INK)
            value = (f"{v:.1f}", f"{exps[j]:.2f}", f"{prob[j]:.3f}")[i]
            t = 1 if k > i or i == 0 else part(p, 0.23 + j * 0.2, 0.57 + j * 0.2) if k == i else 0
            if i == 2 and not j and k == 3:
                mark(a - 66, y + 11, a + 65, 22, p=part(p, 0, 0.23))
            write(a, y, value, 45, INK, p=t)
    if k < 3:
        if k == 0:
            write(557, 536, "점수가 가장 큰 건 car", 45, BLUE)
            ring(296, 322, 61, 33, BLUE)
        elif k == 1:
            write(554, 535, "exp(3.2) = 24.53", 49, BLUE, p=p)
        else:
            write(560, 534, "24.53 / (24.53 + 164.02 + 0.18)  ≈  0.130", 43, BLUE, p=p)
    else:
        write(
            147,
            536,
            f"L = -log p(cat) = -log({prob[0]:.3f})",
            47,
            BLUE,
            "left",
            part(p, 0.12, 0.67),
        )
        write(870, 536, f"≈ {-log(prob[0]):.2f}", 50, RED, p=part(p, 0.61, 0.83))
        underline(817, 573, 951, RED, part(p, 0.78))
    return end()


def weights(k, p):
    begin()
    write(64, 75, "x = [ 1, 1, 1, 1 ]", 52, INK, "left")
    write(783, 77, "같은 점수, 다른 가중치", 44, BLUE)
    for i in range(2):
        y = 184 + 85 * i
        sub(103, y, "w", i + 1, 48)
        write(143, y, ["= [ 1, 0, 0, 0 ]", "= [ 0.25, 0.25, 0.25, 0.25 ]"][i], 43, INK, "left")
        if k:
            t = 1 if k > 1 else part(p, 0.28 * i, 0.63 + 0.28 * i)
            arrow(681, y, 772, y, BLUE, t, -5)
            write(907, y, "score = 1", 42, BLUE, p=t)
    if k == 0:
        write(544, 438, "한 곳에 1  vs.  네 곳에 0.25", 52, BLUE)
        underline(324, 489, 770, BLUE)
    elif k == 1:
        write(550, 417, "1 + 0 + 0 + 0   =   4 × 0.25   =   1", 50, INK, p=part(p, 0.2, 0.9))
        ring(988, 226, 35, 94, RED, part(p, 0.69))
    else:
        sub(114, 390, "L", 2, 50, BLUE)
        write(126, 376, "2", 29, BLUE)
        write(383, 390, "1² = 1", 47)
        write(798, 390, "4 × 0.25² = 0.25", 47, p=1 if k == 3 else part(p, 0, 0.75))
        ring(938, 388, 69, 45, RED, 1 if k == 3 else part(p, 0.68))
        if k == 2:
            write(806, 519, "이쪽이 더 작다", 46, RED, p=p)
            arrow(938, 498, 958, 444, RED, part(p, 0.7), 6)
        else:
            sub(114, 521, "L", 1, 50, BLUE)
            write(383, 521, "1 + 0 + 0 + 0 = 1", 43, p=part(p, 0, 0.46))
            write(783, 521, "4 × 0.25 = 1", 47, p=part(p, 0.35, 0.82))
            underline(880, 560, 934, RED, part(p, 0.82))
    return end()


def backprop(k, p):
    begin()
    write(67, 69, "f (x, y, z) = (x + y) z", 55, INK, "left")
    write(839, 71, "빨간색은 기울기", 42, RED)
    underline(720, 102, 960, RED)
    for a, b in [
        ((196, 196), (332, 251)),
        ((196, 345), (332, 289)),
        ((406, 270), (721, 270)),
        ((580, 407), (734, 303)),
        ((800, 270), (911, 270)),
    ]:
        arrow(*a, *b, INK, 1, -3)
    for x, s in [(369, "+"), (760, "×")]:
        ring(x, 270, 36, 35, INK, w=2.8)
        write(x, 270, s, 45)
    for x, y, t in [
        (115, 190, "x = -2"),
        (115, 351, "y = 5"),
        (493, 423, "z = -4"),
        (544, 229, "q = 3"),
        (990, 270, "-12"),
    ]:
        write(x, y, t, 46, INK)
    nodes = [(990, 197, "1"), (625, 448, "3"), (535, 314, "-4"), (115, 415, "-4"), (115, 135, "-4")]
    paths = [
        (921, 233, 807, 233),
        (745, 327, 629, 411),
        (713, 302, 591, 308),
        (331, 319, 191, 391),
        (323, 222, 197, 158),
    ]
    for j, (x, y, val) in enumerate(nodes[: k + 1]):
        t = 1 if j < k else p
        arrow(*paths[j], RED, part(t, 0, 0.48), -6)
        write(x, y, val, 48, RED, p=part(t, 0.4, 0.74))
    text = [
        "∂f / ∂f = 1",
        "∂f / ∂z = 1 × q = 3",
        "∂f / ∂q = 1 × z = -4",
        "∂f / ∂y = (-4) × 1 = -4",
        "∂f / ∂x = (-4) × 1 = -4",
    ][k]
    write(558, 546, text, 51, BLUE, p=part(p, 0.1, 0.81))
    underline(555, 589, 772 if k >= 3 else 671 if k else 638, BLUE, part(p, 0.75))
    return end()


def norm(k, p):
    begin()
    titles = ["BatchNorm2d", "LayerNorm", "InstanceNorm2d", "GroupNorm"]
    write(68, 76, "정규화", 54, INK, "left")
    write(300, 78, "어디까지 묶을까?", 42, BLUE, "left")
    for n in range(3):
        x = 165 + n * 187
        write(x, 166, "n = " + str(n + 1), 36, MUTED)
        for c in range(4):
            y = 235 + 83 * c
            if n == 0:
                write(49, y, "c" + str(c + 1), 32, MUTED)

            def selected(step):
                return [c == 1, n == 1, n == 1 and c == 1, n == 1 and c < 2][step]

            level = lerp(int(selected(max(k - 1, 0))), int(selected(k)), p)
            if level:
                for j in range(3):
                    mark(x - 61, y - 21 + j * 21, x + 62, 21, mix(PAPER, WASH, level))
            grid(x - 63, y - 30, 6, 3, 21, 20, mix(FAINT, BLUE, level), 1.6)
    if k == 0:
        region = (83, 278, 621, 357)
    elif k == 1:
        region = (266, 188, 436, 529)
    elif k == 2:
        region = (270, 278, 435, 357)
    else:
        region = (270, 190, 435, 357)
    a, b, u, v = region
    for i, (start, finish) in enumerate(
        [((a, b), (u, b)), ((u, b), (u, v)), ((u, v), (a, v)), ((a, v), (a, b))]
    ):
        pen(*start, *finish, RED, 3.2, part(p, i * 0.18, 0.23 + i * 0.18), -2)
    write(868, 221, titles[k], 42, INK)
    underline(706, 259, 1037, BLUE, p)
    write(
        869, 331, ["같은 채널", "한 샘플", "한 샘플의 한 채널", "한 샘플의 채널 그룹"][k], 39, BLUE
    )
    write(867, 422, ["N, H, W", "C, H, W", "H, W", "그룹 안의 C, H, W"][k], 42, INK)
    return end()


def hello(k, p):
    begin()
    write(69, 79, "hello", 68, INK, "left")
    write(785, 79, "V = [ h, e, l, o ]", 44, MUTED)
    word = "hello"
    for i, s in enumerate(["target", "input", "one-hot"]):
        write(142, [203, 364, 475][i], s, 40, MUTED)
    center = 333 + 207 * (k - 1 + p if k else 0)
    mark(center - 47, 378, center + 48, 33)
    for j in range(4):
        a = 333 + 207 * j
        t = 1 if j < k else p if j == k else 0
        write(a, 363, word[j], 64, INK)
        arrow(a, 318, a, 245, BLUE if j <= k else FAINT, t, -3)
        write(a, 203, word[j + 1], 62, BLUE, p=part(t, 0.42, 0.8))
        one_hot = " ".join("1" if word[j] == s else "0" for s in "helo")
        write(a, 477, "[" + one_hot + "]", 33, BLUE if j == k else INK)
    ring(333 + k * 207, 203, 44, 43, RED, part(p, 0.61))
    write(
        558,
        564,
        ("첫 입력은 h", "다음 글자는 l", "l 뒤에 또 l", "이번에는 l 다음에 o")[k],
        43,
        BLUE,
        p=p,
    )
    return end()


def causal(k, p):
    begin()
    words = ["Attention", "is", "very", "cool"]
    write(69, 70, "Attention is very cool", 53, INK, "left")
    write(907, 71, "Causal mask", 43, BLUE)
    underline(789, 104, 1022, BLUE)
    write(450, 143, "Query", 32, MUTED)
    write(106, 211, "Key", 33, MUTED)
    for i in range(3):
        x = 295 + 161 * i
        write(x, 208, words[i], 34, BLUE if i == k else INK)
        write(107, 296 + 98 * i, words[i], 34)
        for j in range(3):
            y = 296 + 98 * j
            if j <= i:
                if i == k:
                    mark(x - 45, y + 5, x + 46, 28, YELLOW, part(p, 0, 0.6))
                line(
                    [(x - 16, y), (x - 5, y + 12), (x + 18, y - 14)], BLUE if i == k else MUTED, 3.7
                )
            else:
                write(x, y, "-∞", 47, RED)
    grid(215, 247, 3, 3, 161, 98, INK, 2)
    underline(232 + 161 * k, 234, 356 + 161 * k, BLUE, p)
    write(898, 230, words[k], 46, INK)
    arrow(898, 275, 898, 372, BLUE, p, 9)
    write(898, 433, words[k + 1], 54, BLUE, p=part(p, 0.36, 0.74))
    ring(898, 432, 87, 55, RED, part(p, 0.67))
    write(546, 587, "미래 토큰은 가려 둔다", 40, BLUE)
    return end()


def roi(k, p):
    begin()
    write(71, 72, "RoI Pool", 59, INK, "left")
    underline(71, 112, 260, BLUE)
    write(
        738,
        77,
        ["영역을 격자에 투영", "경계를 격자에 맞추기", "네 영역으로 나누기", "각 영역의 최댓값만"][
            k
        ],
        46,
        BLUE,
    )
    grid(99, 154, 8, 8, 46, 46, FAINT, 1.8)
    a, b, u, v = 237, 200, 421, 430
    original = (a - 15, b + 13, u - 13, v + 14)

    def outline(bounds, c):
        x, y, r, s = bounds
        for start, finish in [
            ((x, y), (r, y)),
            ((r, y), (r, s)),
            ((r, s), (x, s)),
            ((x, s), (x, y)),
        ]:
            pen(*start, *finish, c, 3.8)

    outline(original, RED)
    if k:
        t = p if k == 1 else 1
        outline([lerp(left, right, t) for left, right in zip(original, (a, b, u, v))], BLUE)
    if k >= 2:
        t = p if k == 2 else 1
        pen(a + 92, b, a + 92, v, BLUE, 3.5, part(t, 0, 0.54))
        pen(a, b + 92, u, b + 92, BLUE, 3.5, part(t, 0.44))
    if k >= 1:
        write(280, 573, "512 × 5 × 4", 40, BLUE)
    if k <= 1:
        write(805, 279, "proposal", 47, RED)
        arrow(695, 283, 421, 356, RED, 1, 28)
        if k == 1:
            write(802, 417, "snap", 46, BLUE, p=p)
            arrow(728, 408, 427, 429, BLUE, p, -33)
    if k >= 2:
        grid(751, 223, 2, 2, 101, 101, INK, 2.5)
        arrow(518, 331, 693, 331, BLUE, p if k == 2 else 1, -10)
        write(605, 264, "2 × 2", 42, INK)
        if k == 3:
            for j in range(4):
                t = part(p, j * 0.17, 0.42 + j * 0.17)
                x, y = 801 + 101 * (j % 2), 275 + 101 * (j // 2)
                mark(x - 37, y + 8, x + 39, 21, YELLOW, t)
                write(x, y, "max", 34, INK, p=t)
            write(852, 527, "512 × 2 × 2", 40, BLUE, p=p)
            underline(739, 562, 965, RED, part(p, 0.78))
    return end()


def inflation(k, p):
    begin()
    write(71, 72, "I3D", 60, INK, "left")
    write(253, 78, "2D 커널을 시간축으로 복사", 46, BLUE, "left")
    underline(244, 111, 672, BLUE)

    def sheet(x, y, c, scaled=False):
        poly([(x - 61, y - 47), (x + 64, y - 56), (x + 60, y + 48), (x - 67, y + 54)], PAPER)
        for a, b in [
            ((-61, -47), (64, -56)),
            ((64, -56), (60, 48)),
            ((60, 48), (-67, 54)),
            ((-67, 54), (-61, -47)),
        ]:
            pen(x + a[0], y + a[1], x + b[0], y + b[1], c, 2.6)
        write(x, y, "W / 3" if scaled else "W", 40 if scaled else 51, c)

    sheet(155, 316, INK)
    write(155, 437, "2D", 39, MUTED)
    if k:
        t = p if k == 1 else 1
        arrow(243, 316, 384, 316, BLUE, t, -8)
        write(315, 263, "× 3", 40, BLUE, p=t)
        for j in range(3):
            x, y = lerp(155, 505, t), lerp(316, 183 + 144 * j, t)
            sheet(x, y, BLUE, k >= 2)
            if k == 2:
                underline(x - 51, y + 30, x + 45, RED, p)
    if k < 3:
        write(858, 279, ["같은 프레임 X", "커널 세 장", "각각 3으로 나누기"][k], 45, INK, p=p)
        write(862, 368, ["W * X", "W, W, W", "W / 3"][k], 48, RED, p=p)
    else:
        for j in range(3):
            t = part(p, j * 0.15, 0.4 + j * 0.15)
            y = 183 + j * 144
            arrow(602, y, 715, y, INK, t)
            write(880, y, "(W * X) / 3", 43, BLUE, p=t)
            if j:
                write(738, y, "+", 37, INK, p=t)
        pen(722, 520, 1039, 520, INK, 3, part(p, 0.58, 0.82))
        mark(808, 579, 965, 26, p=part(p, 0.84))
        write(888, 567, "W * X", 49, RED, p=part(p, 0.73))
    return end()


def pipeline(k, p):
    begin()
    write(70, 65, "4 GPUs,  4 microbatches", 51, INK, "left")
    write(885, 68, "시간", 40, BLUE)
    arrow(939, 69, 1049, 68, BLUE)
    bounds = [1, 4, 7, 11, 14]
    done = lerp(bounds[k - 1], bounds[k], p) if k else 1
    write(390, 150, "forward", 40, BLUE)
    write(839, 150, "backward", 40, RED)
    x0, y0, dx, dy = 165, 200, 64, 72
    grid(x0, y0, 14, 4, dx, dy, FAINT, 1.7)
    pen(x0 + 7 * dx, y0 - 7, x0 + 7 * dx, y0 + 4 * dy + 5, INK, 2.4)
    for g in range(4):
        y = y0 + dy * (g + 0.5)
        write(88, y, "GPU " + str(g + 1), 34, INK)
        for step in range(14):
            j = step - g if step < 7 else 13 - step - g
            if not 0 <= j < 4:
                continue
            x = x0 + dx * (step + 0.5)
            t = part(done, step, step + 1)
            if not j:
                mark(x - 19, y + 8, x + 20, 19, YELLOW, t)
            write(x, y, j + 1, 43, BLUE if step < 7 else RED, p=t)
    a = x0 + dx * done
    pen(a, y0 - 8, a, y0 + 4 * dy + 8, BLUE if k < 3 else RED, 3)
    if k < 4:
        write(
            555,
            565,
            ["첫 번째 microbatch", "네 GPU가 동시에 계산", "순전파 완료", "마지막 GPU부터 역전파"][
                k
            ],
            45,
            INK,
        )
    else:
        write(335, 560, "GPU 한 대당", 43, INK)
        write(671, 560, "8 / 14  ≈  57.1%", 48, BLUE, p=p)
        underline(763, 598, 877, RED, part(p, 0.79))
    return end()


def pairs(k, p):
    begin()
    write(69, 69, "SimCLR", 57, INK, "left")
    write(300, 76, "같은 이미지에서 나온 두 view", 43, BLUE, "left")
    underline(71, 109, 265, BLUE)
    for i in range(3):
        y = 207 + i * 113
        write(109, y, "ABC"[i], 48, INK)
        arrow(164, y, 256, y, INK, 1, -4)
        for j in range(2):
            idx = 2 * i + j
            x = 326 + 96 * j
            if idx == k:
                mark(x - 20, y + 9, x + 22, 25)
            write(x, y, idx + 1, 46, INK)
            if idx == (k ^ 1):
                ring(x, y, 30, 33, RED, part(p, 0, 0.47))
    x0, y0, d = 639, 157, 60
    grid(x0, y0, 6, 6, d, d, FAINT, 1.9)
    for i in range(6):
        x, y = x0 + (i + 0.5) * d, y0 + (i + 0.5) * d
        write(x, y0 - 34, i + 1, 34, MUTED)
        write(x0 - 36, y, i + 1, 34, MUTED)
        write(x, y, "×", 34, FAINT)
        if i <= k:
            ring(x0 + ((i ^ 1) + 0.5) * d, y, 17, 18, RED, 1 if i < k else part(p, 0.46, 0.92), 3.7)
    y = y0 + (k + 0.5) * d
    arrow(x0 - 115, y, x0 - 66, y, BLUE, p)
    write(275, 554, f"anchor = {k + 1}", 43, BLUE)
    write(814, 573, f"positive = {(k ^ 1) + 1}", 43, RED, p=p)
    return end()


def loop(k, p):
    begin()

    def path(step, points, color):
        t = p if step == k else int(step < k)
        for i, (a, b) in enumerate(zip(points, points[1:])):
            q = part(t, i / (len(points) - 1), (i + 1) / (len(points) - 1))
            if i == len(points) - 2:
                arrow(*a, *b, color, q, -2, 3.6)
            else:
                pen(*a, *b, color, 3.6, q, -2)
        return part(t, 0.2, 0.82)

    # A person, a simple robot and the world follow the original slide.
    ring(143, 231, 41, 44, INK, w=2.7)
    dot(130, 229, 3.4)
    dot(156, 229, 3.4)
    pen(132, 245, 154, 245, INK, 2.6, 1, 6)
    ink(
        [
            (76, 327),
            (82, 305),
            (98, 291),
            (119, 284),
            (155, 282),
            (180, 288),
            (199, 305),
            (206, 328),
        ],
        INK,
        3.5,
    )
    pen(76, 328, 206, 328, INK, 3, 1, 2)
    write(143, 379, "Human", 42)
    grid(450, 211, 1, 1, 139, 100, INK, 3.5)
    for x in (487, 552):
        ring(x, 251, 11, 12, BLUE, w=3.2)
        dot(x, 251, 3, BLUE)
    pen(497, 284, 542, 284, INK, 3.6)
    pen(519, 211, 519, 183, INK, 3)
    dot(519, 177, 7, RED)
    for x in [440, 599]:
        pen(x, 238, x, 274, BLUE, 7)
    write(520, 371, "Agent", 44)
    ring(923, 262, 78, 78, INK, w=3.2)
    for angle in (0, pi / 2):
        r = 26 + 22 * angle
        ring(923, 262, r, 76, BLUE, w=1.8)
    for j in [-1, 0, 1]:
        y = 262 + 37 * j
        pen(848 + 10 * abs(j), y, 998 - 10 * abs(j), y, BLUE, 2.2, 1, 7 - j * 3)
    write(923, 385, "Physical world", 38)
    t = path(0, [(218, 255), (414, 255)], BLUE)
    write(320, 202, "goal  g", 44, BLUE, p=t)
    t = path(1, [(570, 194), (570, 111), (923, 111), (923, 168)], BLUE)
    if t:
        write(731, 64, "action", 43, BLUE, "right", t)
        sub(786, 62, "a", "t", 43, BLUE)
    t = path(2, [(839, 308), (796, 308), (796, 452), (543, 452), (543, 407)], RED)
    if t:
        write(670, 404, "reward", 34, RED, "right", t)
        sub(706, 404, "r", "t+1", 38, RED)
    t = path(3, [(918, 422), (918, 565), (473, 565), (473, 407)], BLUE)
    if t:
        write(702, 522, "next state", 40, BLUE, "right", t)
        sub(745, 522, "s", "t+1", 41, BLUE)
    return end()


def checker(k, p):
    begin()
    write(72, 66, "A 와 B", 54, INK, "left")
    write(279, 71, "어느 쪽이 더 밝을까?", 44, BLUE, "left")
    underline(79, 105, 179, RED)
    # Keep identical fills for A, B and the detached swatches.
    gray = "#727272"

    def point(i, j):
        return (269 + 81 * i - 40 * j, 181 + 15 * i + 49 * j)

    def tile(i, j):
        return [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]

    edge = [point(0, 5), point(5, 5), point(5, 0)]
    poly(edge + [(x, y + 14) for x, y in edge[::-1]], "#535353")
    shade = {(0, 3), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (4, 1)}
    for i in range(5):
        for j in range(5):
            odd = (i + j) % 2
            c = ("#373737" if odd else gray) if (i, j) in shade else (gray if odd else "#cfcfcf")
            poly(tile(i, j), c)
    x, y = point(4.25, 1.23)
    oval(x - 54, y - 21, x + 54, y + 22, "#245E41")
    for j in range(108):
        c = mix("#1C513D", "#9DC4A2", (j / 108) ** 2)
        line([(x - 54 + j, y - 120), (x - 54 + j, y)], c, 1.5)
    oval(x - 54, y - 143, x + 54, y - 98, "#6DA487", GREEN, 2)
    for idx, (i, j) in enumerate([(1, 0), (2, 2)]):
        a, b = point(i + 0.5, j + 0.5)
        write(a, b, "AB"[idx], 27, "#212121")
        if k:
            u = 820 + 126 * idx
            t = p if k == 1 else 1
            if k >= 2:
                u += (1 - 2 * idx) * 10 * (p if k == 2 else 1)
            target = [(u - 53, 257), (u + 53, 257), (u + 53, 363), (u - 53, 363)]
            poly(
                [(lerp(s[0], d[0], t), lerp(s[1], d[1], t)) for s, d in zip(tile(i, j), target)],
                gray,
            )
            write(u, 215, "AB"[idx], 43)
        else:
            ring(a, b, 35, 25, RED)
    if not k:
        write(877, 300, "A  ?  B", 62, INK)
    if k == 3:
        write(882, 460, "A = B", 56, BLUE, p=part(p, 0, 0.7))
        underline(809, 505, 956, RED, part(p, 0.63))
    return end()


def render_gif(dest, draw_scene, count, *, animate_first=False, transition_frames=19):
    seq = []
    for k in range(count):
        # Smooth the transition. Long holds double as the manual stops.
        steps = transition_frames if k or animate_first else 1
        for j in range(1, steps + 1):
            frame = draw_scene(k, ease(j / steps))
            delay = (2450 if k == count - 1 else 1750) if j == steps else 50
            seq.append((frame, delay))
    # A common palette prevents flicker on text and stationary objects.
    sheet = Image.new("RGB", (W * 2, H * 2), PAPER)
    for j in range(16):
        i = round((len(seq) - 1) * j / 15)
        sheet.paste(seq[i][0].resize((W // 2, H // 2)), (j % 4 * W // 2, j // 4 * H // 2))
    palette = sheet.quantize(252, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    frames = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame, _ in seq]
    dest.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        dest,
        save_all=True,
        append_images=frames[1:],
        optimize=False,
        duration=[ms for _, ms in seq],
        loop=0,
        disposal=1,
    )
    print(dest.name, dest.stat().st_size, flush=True)
    if dest.stat().st_size > 5 * 1024**2:
        raise ValueError(f"{dest} exceeds the site limit")


def render(n, name, draw_scene, count):
    dest = ASSETS / f"cs231n-lecture-{n}" / "animations" / (name + "-steps.gif")
    render_gif(dest, draw_scene, count, animate_first=n == 5)


if __name__ == "__main__":
    examples = {
        2: ("softmax-pipeline", softmax, 4),
        3: ("l2-weight-preference", weights, 4),
        4: ("scalar-backprop", backprop, 5),
        5: ("pooling", pooling, 4),
        6: ("normalization-axes", norm, 4),
        7: ("character-language-model", hello, 4),
        8: ("permutation-position-causal-mask", causal, 3),
        9: ("roi-pool", roi, 4),
        10: ("i3d-weight-inflation", inflation, 4),
        11: ("pipeline-parallel-microbatches", pipeline, 5),
        12: ("simclr-framework", pairs, 6),
        17: ("problem-formulation", loop, 4),
        18: ("checker-shadow-bias", checker, 4),
    }
    for number in list(map(int, sys.argv[1:])) or examples:
        render(number, *examples[number])
