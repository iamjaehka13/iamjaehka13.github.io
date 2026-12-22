"""Handwritten versions of the four existing CS329Z Lecture 1 examples.

Run python3 tools/cs329z_concepts.py [name ...] with Pillow and the two
handwriting fonts documented in cs231n_concepts.py. The paper, pen strokes
and playback convention are shared. No slide images are modified.
"""

from math import pi, sin
import sys

from cs231n_concepts import (
    ASSETS,
    BLUE,
    FAINT,
    GREEN,
    INK,
    MUTED,
    PAPER,
    RED,
    WASH,
    YELLOW,
    arrow,
    begin,
    dot,
    end,
    ink,
    lerp,
    mark,
    mix,
    oval,
    part,
    pen,
    poly,
    render_gif,
    ring,
    sub,
    underline,
    write,
)

OUT = ASSETS / "cs329z-lecture-1" / "animations"


def face(points, wash, width=2.8):
    """Ink the outline over a light pencil wash."""
    poly(points, wash)
    for a, b in zip(points, points[1:] + points[:1]):
        pen(*a, *b, w=width, bend=0.65)


def handle(x, y):
    pen(x - 32, y, x - 31, y + 9, w=3.2)
    pen(x + 32, y, x + 31, y + 9, w=3.2)
    pen(x - 31, y + 9, x + 31, y + 9, w=4, bend=1.4)


def shaker(x, y):
    # Position is the centre of the base, so the drawer lip can occlude the jar.
    face(
        [
            (x - 31, y - 86),
            (x + 31, y - 86),
            (x + 31, y - 3),
            (x + 25, y + 1),
            (x - 24, y + 1),
            (x - 31, y - 3),
        ],
        "#fffbeb",
    )
    for j in range(5):
        for i in range(5):
            dot(
                x - 23 + 11 * i + 2 * (j % 2),
                y - 9 - 14 * j + sin(i + 3 * j) * 2,
                3.4 + (j + i) % 2,
                ("#755330", "#a97b46", INK)[(i + 2 * j) % 3],
            )
    face([(x - 31, y - 56), (x + 31, y - 56), (x + 31, y - 23), (x - 31, y - 23)], "#fff6d2", 1.7)
    write(x, y - 40, "P", 31, RED)
    face([(x - 34, y - 94), (x + 34, y - 94), (x + 34, y - 80), (x - 34, y - 80)], "#f6d276")
    oval(x - 34, y - 103, x + 34, y - 87, "#fff1b8")
    ring(x, y - 95, 34, 8, INK, w=2.4)
    for dx in (-14, 0, 14):
        dot(x + dx, y - 95 + 2 * (dx == 0), 2.7)


def counter():
    # The cup and apple stay on countertop 3 throughout the trace.
    face([(74, 343), (365, 343), (365, 452), (74, 452)], "#fff9e6")
    face([(365, 343), (445, 295), (445, 404), (365, 452)], "#efdfc4")
    for i in range(6):
        pen(382 + i * 10, 349 - i * 6, 372 + i * 10, 388 - i * 6, "#cbb799", 1.7)
    pen(224, 346, 224, 451, w=2.2)
    for x in [204, 245]:
        ring(x, 371, 4, 4, INK, w=2)
        dot(x, 371, 2)
    face([(55, 324), (374, 324), (374, 345), (55, 345)], "#f7e4bd")
    face([(374, 324), (462, 272), (462, 293), (374, 345)], "#dfc599")
    face([(55, 324), (142, 272), (462, 272), (374, 324)], "#fff7db")
    ring(165, 277, 15, 13, INK, w=3)
    face([(108, 252), (162, 252), (156, 301), (116, 301)], WASH)
    oval(108, 246, 162, 258, PAPER)
    ring(135, 252, 27, 6, INK, w=2.2)
    pen(119, 261, 124, 290, BLUE, 2.2)
    oval(313, 254, 363, 299, "#ffb5a1")
    ring(338, 276, 25, 23, INK, w=2.6)
    pen(337, 258, 343, 237, INK, 3.2, bend=2)
    ink([(338, 250), (328, 240), (316, 240), (323, 249), (338, 250)], GREEN, 3.6)
    pen(322, 272, 327, 264, PAPER, 4, bend=-2)


def drawer(opening):
    face([(686, 242), (967, 242), (967, 452), (686, 452)], "#e7f2ec")
    face([(967, 242), (1052, 192), (1052, 402), (967, 452)], "#d3e6e1")
    for j in range(6):
        pen(981 + 11 * j, 253 - 6 * j, 973 + 11 * j, 296 - 6 * j, "#89afa6", 1.7)
    face([(672, 224), (980, 224), (1065, 174), (757, 174)], "#f1f9f6")
    face([(980, 224), (1065, 174), (1065, 191), (980, 241)], "#bad6d0")
    face([(672, 224), (980, 224), (980, 241), (672, 241)], "#d2e7df")
    face([(695, 351), (958, 351), (958, 441), (695, 441)], "#f2f9f6", 2.2)
    handle(826, 376)
    face([(695, 250), (958, 250), (958, 340), (695, 340)], "#728d89")
    x, y = 695 - 175 * opening, 250 + 106 * opening
    if opening > 0:
        face([(x, y), (695, 250), (958, 250), (x + 263, y)], "#e9e1c8")
        face([(x, y), (695, 250), (695, 280), (x, y + 32)], "#d3c7a9", 2)
        face([(x + 263, y), (958, 250), (958, 340), (x + 263, y + 90)], "#b5d8d1")
    return x, y


def kitchen(k, p):
    begin()
    mark(53, 74, 253)
    write(51, 59, "ALFWorld", 49, INK, "left")
    write(338, 59, "후추통을 1번 서랍에 넣기", 48, BLUE, "left")
    counter()
    opening = p if k == 3 else int(k > 3)
    front, top = drawer(opening)
    x, y = 238, 307
    if k == 0:
        arrow(344, 147, 266, 192, BLUE, part(p, 0, 0.58), -16)
        write(368, 143, "후추통", 42, BLUE, "left", part(p, 0.25))
        ring(239, 254, 57, 72, RED, part(p, 0.55), 3.1)
    else:
        lift = p if k == 1 else 1
        x = lerp(x, 519, lift)
        y = lerp(y, 233, lift) - 66 * sin(pi * lift)
        if k == 1:
            arrow(265, 266, 472, 210, BLUE, p, -19, 3.5)
        if k == 2:
            write(813, 129, "닫혀 있다!", 42, RED, p=part(p, 0.34))
            arrow(756, 135, 721, 221, RED, part(p, 0.52), 21)
        if k == 3:
            arrow(657, 242, 538, 306, BLUE, p, -6, 3.5)
            write(810, 132, "열림 확인", 43, BLUE, p=part(p, 0.47))
        if k == 4:
            x = lerp(519, 745, part(p, 0, 0.66))
            y = lerp(233, 388, part(p, 0.49, 0.94)) - 51 * sin(pi * part(p, 0, 0.68))
            if p > 0.83:
                ink([(825, 291), (839, 305), (867, 269)], GREEN, 6, part(p, 0.83))
    shaker(x, y)
    face([(front, top), (front + 263, top), (front + 263, top + 90), (front, top + 90)], "#ddf1ec")
    handle(front + 131, top + 25)
    if k == 2:
        ring(826, 282, 62, 30, RED, part(p, 0, 0.63), 3.7)
    write(front + 33, top + 45, "1", 38)
    write(226, 484, "조리대 3", 37, MUTED)
    write(838, 484, "서랍 1", 37, MUTED)
    left, right = [
        ("관찰", "3번 조리대에 후추통이 있다."),
        ("take", "후추통을 집고 1번 서랍 앞으로 이동"),
        ("관찰", "Drawer 1 is closed."),
        ("open", "1번 서랍을 열고 열린 상태를 확인"),
        ("put", "1번 서랍에 후추통을 넣었다."),
    ][k]
    colour = RED if k == 2 else BLUE
    write(253, 564, left, 48, colour, "right")
    arrow(285, 565, 374, 565, colour, part(p, 0, 0.4), -4)
    write(407, 563, right, 46, INK, "left", part(p, 0.18, 0.95))
    if k == 2:
        underline(641, 598, 768, RED, part(p, 0.77))
    return end()


def lookup(k, p):
    begin()
    mark(53, 74, 184)
    write(51, 59, "ReAct", 51, INK, "left")
    write(236, 60, "리모컨 외에 무엇으로 조작할 수 있을까?", 46, BLUE, "left")
    write(96, 149, "Action", 41, MUTED, "left")
    write(613, 149, "Observation", 41, MUTED, "left")
    pen(96, 178, 228, 177, FAINT, 2)
    pen(614, 178, 842, 177, FAINT, 2)
    queries = ("Apple Remote", "Front Row", "Front Row (software)", "Finish")
    for row in range(k + 1):
        y = 228 + 106 * row
        t = p if row == k else 1
        write(53, y, str(row + 1), 38, MUTED, p=part(t, 0, 0.15))
        if row == 2:
            mark(296, y + 12, 492, 17, YELLOW, part(t, 0.28, 0.55))
        write(96, y, queries[row], 43, INK, "left", part(t, 0, 0.43))
        arrow(523, y + 2, 593, y, BLUE, part(t, 0.31, 0.57), -4)
        result = part(t, 0.49, 0.91)
        if row == 0:
            write(616, y, "Front Row", 48, BLUE, "left", result)
            underline(611, y + 33, 826, RED, part(t, 0.77))
            write(866, y, "제어 프로그램", 38, MUTED, "left", part(t, 0.68))
        elif row == 1:
            write(614, y, "정확히 일치하는 문서 없음", 44, RED, "left", result)
            underline(916, y + 32, 989, RED, part(t, 0.79))
        elif row == 2:
            write(614, y, "키보드 기능 키로도 조작 가능", 44, BLUE, "left", result)
            underline(614, y + 34, 817, BLUE, part(t, 0.78))
        else:
            mark(612, y + 15, 1040, 21, YELLOW, part(t, 0.72))
            write(614, y, "keyboard function keys", 44, RED, "left", result)
            ink([(455, y - 8), (468, y + 5), (495, y - 26)], GREEN, 5, part(t, 0.77))
    return end()


def workflow(k, p):
    begin()
    top = BLUE if k < 2 else MUTED
    mark(51, 77, 247, 21)
    write(51, 64, "Workflow", 50, INK, "left")
    write(305, 62, "코드가 정한 순서", 45, top, "left")
    write(155, 181, "검색", 53, top)
    arrow(243, 183, 431, 183, top, p if k == 0 else 1, -10, 3.7)
    write(555, 181, "문서 선택", 53, top, p=part(p, 0.46) if k == 0 else 1)
    if k >= 1:
        t = p if k == 1 else 1
        arrow(680, 181, 837, 181, top, t, -8, 3.7)
        write(956, 178, "답변 생성", 53, top, p=part(t, 0.43, 0.91))
        underline(867, 217, 1043, top, part(t, 0.76))
    pen(49, 264, 1065, 264, FAINT, 1.7, bend=1)
    mark(51, 341, 181, 21)
    write(51, 326, "Agent", 50, INK, "left")
    write(239, 326, "모델이 검색 결과를 보고 선택", 45, BLUE if k >= 2 else MUTED, "left")
    write(155, 462, "검색", 53, BLUE if k >= 2 else MUTED)
    if k >= 2:
        t = p if k == 2 else 1
        arrow(241, 463, 342, 463, BLUE, t, -6, 3.7)
        write(458, 462, "결과 판단", 52, BLUE, p=part(t, 0.35, 0.9))
        underline(368, 500, 552, BLUE, part(t, 0.74))
    if k >= 3:
        # These are alternative observations, not consecutive actions.
        for row, condition, action in [
            (3, "근거가 충분", "답변 종료"),
            (4, "문서가 모호", "다시 검색"),
        ]:
            if row > k:
                continue
            t = p if row == k else 1
            up = row == 3
            y = 409 if up else 559
            c = GREEN if up else RED
            if row < k:
                c = mix(c, FAINT, part(p, 0, 0.45))
            arrow(578, 459 if up else 476, 827, y, c, part(t, 0, 0.67), -8 if up else 13, 3.6)
            write(697, 393 if up else 577, condition, 39, c, p=part(t, 0.09, 0.58))
            write(949, y, action, 48, c, p=part(t, 0.47, 0.89))
            if row == k:
                ring(949, y, 111, 43, c, part(t, 0.75), 3)
    return end()


def horizon(k, p):
    begin()
    mark(55, 75, 318, 21)
    write(54, 58, "전체 성공 확률", 53, INK, "left")
    sub(689, 62, "P", "all", 48, BLUE)
    write(771, 62, "= 0.98", 48, BLUE, "left")
    write(927, 39, "H", 33, BLUE, "left")
    milestones = (1, 10, 25, 50)

    def point(h):
        return (123 + 10.6 * h, 466 - 308 * 0.98**h)

    for percent in (0, 25, 50, 75, 100):
        y = 466 - 3.08 * percent
        write(99, y, str(percent) + "%", 31, MUTED, "right")
        if percent:
            pen(124, y, 663, y, FAINT, 1.15)
    for h in (0, 10, 20, 30, 40, 50):
        x = point(h)[0]
        pen(x, 462, x, 474, INK, 2.4)
        write(x, 501, h, 33)
    arrow(123, 466, 123, 119, INK, w=3.4)
    arrow(123, 466, 689, 466, INK, w=3.4)
    write(695, 502, "H", 35)
    # Each integer horizon uses exactly the conditional product in the article.
    end_h = milestones[k]
    start_h = milestones[k - 1] if k else 0
    h = round(lerp(start_h, end_h, part(p, 0, 0.79)))
    ink([point(i) for i in range(h + 1)], BLUE, 5.5)
    for i in range(k + 1):
        n = milestones[i]
        t = p if i == k else 1
        x, y = point(n)
        if n <= h:
            for d in range(12, round(466 - y), 15):
                pen(x, y + d, x, min(466, y + d + 8), RED if i == k else FAINT, 1.9)
            dot(x, y, 7, RED if i == k else BLUE)
        cy = 178 + 95 * i
        write(728, cy, "0.98", 41, INK, "left", part(t, 0, 0.28))
        write(807, cy - 22, n, 30, INK, "left", part(t, 0.22, 0.46))
        write(872, cy, "=" if i == 0 else "≈", 40, INK, p=part(t, 0.41, 0.59))
        value = f"{100 * 0.98**n:.1f}%"
        write(987, cy, value, 45, RED if i == k else BLUE, p=part(t, 0.53, 0.88))
        if k == i:
            if n == 50:
                ring(987, cy, 86, 44, RED, part(t, 0.75), 3.5)
            else:
                underline(921, cy + 33, 1054, RED, part(t, 0.77))
    write(555, 570, "각 단계의 조건부 성공률은 98%, 한 번 실패하면 종료", 44, INK)
    return end()


EXAMPLES = {
    "pepper-drawer": (kitchen, 5),
    "react-search": (lookup, 4),
    "workflow-agent": (workflow, 5),
    "horizon": (horizon, 4),
}

if __name__ == "__main__":
    for name in sys.argv[1:] or EXAMPLES:
        scene, count = EXAMPLES[name]
        render_gif(
            OUT / (name + "-steps.gif"), scene, count, animate_first=True, transition_frames=25
        )
