"""Visualize candidate selection and reciprocal rank contributions."""

from .canvas import COLORS, FADE, GRAY, INK, TEAL, WHITE, Canvas


def flow() -> str:
    """Illustrate how independent rankings feed a single fusion step."""
    c = Canvas(
        "Three rankings, one vote per list and passage",
        "Read each column from rank 1 to rank 3. Colors follow passages through the rankings.",
        360,
    )
    for j, (name, order) in enumerate(
        zip(
            ["Dense", "Sparse", "MaxSim", "Fused"],
            ["ABC", "ACB", "BAC", "ABC"],
            strict=True,
        )
    ):
        x = [178, 350, 522, 782][j]
        c.text(x, 118, name, 19, INK, "middle", 700)
        for i, key in enumerate(order):
            y = 139 + 66 * i
            if j == 0:
                c.text(54, y + 30, i + 1, 19, FADE)
            c.cell(x, y, 144, key, COLORS["ABC".index(key)])
    c.text(651, 208, "RRF", 17, TEAL, "middle", 700)
    c.line(619, 228, 685, 228, TEAL, 3)
    for y in (220, 236):
        c.line(675, y, 685, 228, TEAL, 3)
    return c.render()


def decay() -> str:
    """Plot the diminishing reciprocal contribution of later ranks."""
    c = Canvas(
        "How much does one rank contribute?",
        "A larger constant narrows the gap between the first and later positions.",
        430,
    )
    for j in range(6):
        y = 360 - 50 * j
        c.text(65, y + 5, f"{0.02 * j:.2f}", 15, FADE, "end")
        c.line(80, y, 700, y, "#cfdae5", 1)
    for r in [1, 10, 20, 30, 40, 50]:
        c.text(80 + (r - 1) * 12.6, 383, r, 15)
    c.text(390, 412, "Rank", 16, FADE)
    for i, k in enumerate([10, 30, 60, 100]):
        color = [*COLORS, "#7951a0"][i]
        points = " ".join(
            f"{80 + 12.6 * (r - 1):.2f},{360 - 2500 / (k + r):.2f}"
            for r in range(1, 51)
        )
        c.items.append(
            f'<polyline points="{points}" stroke="{color}" stroke-width="3" fill="none"/>'
        )
        y = 145 + 54 * i
        c.line(735, y, 760, y, color, 4)
        c.text(775, y + 6, f"c = {k}", 17, color, "start", 700)
    return c.render()


def weighted() -> str:
    """Show how source weights change each candidate's contribution."""
    c = Canvas(
        "A fourfold token weight changes the winner",
        "Segments show contributions rounded to five decimals. Totals use full precision.",
        342,
    )
    for i, name in enumerate(["Dense", "Sparse", "MaxSim × 4"]):
        c.box(105 + 208 * i, 99, 15, 15, COLORS[i])
        c.text(130 + 208 * i, 113, name, 17, INK, "start")
    for i, ranks in enumerate([(1, 1, 2), (2, 3, 1), (3, 2, 3)]):
        y = 137 + 64 * i
        c.text(54, y + 30, "ABC"[i], 19)
        x = 101.0
        values = [w / (60 + r) for w, r in zip((1, 1, 4), ranks, strict=True)]
        for j, v in enumerate(values):
            width = v * 6300
            c.box(x, y, width - 2, 46, COLORS[j], 4)
            c.text(x + width / 2, y + 29, f"{v:.5f}", 16, WHITE)
            x += width
        c.text(
            797,
            y + 30,
            f"{sum(values):.6f}",
            19,
            TEAL if i == 1 else INK,
            "middle",
            700,
        )
    return c.render()


def cutoff() -> str:
    """Illustrate the effect of candidate depth on eligibility for fusion."""
    c = Canvas(
        "Two relevant passages, one inside the cutoff",
        "The agent sees a warranty and the V2 battery passage. It still needs the V1 passage.",
        287,
    )
    for i, (title, body) in enumerate(
        [
            ("1    C", "Warranty"),
            ("2    A", "V2 · 12 hours"),
            ("3    B", "V1 · 11 hours"),
        ]
    ):
        x = 39 + i * 282
        c.box(x, 132, 244, 83, TEAL if i == 1 else GRAY)
        c.text(x + 122, 164, title, 18, WHITE if i == 1 else INK, "middle", 700)
        c.text(x + 122, 195, body, 18, WHITE if i == 1 else INK)
    c.line(583, 116, 583, 229, INK, 2)
    c.text(583, 107, "K = 2", 16)
    c.text(450, 259, "Precision = 1 / 2      •      Recall = 1 / 2", 19, TEAL)
    return c.render()
