"""Visualize dense geometry, lexical products and token interactions."""

from .canvas import BLUE, FADE, GRAY, INK, RUST, TEAL, Canvas


def geometry() -> str:
    """Illustrate similarity through the angle between dense vectors."""
    c = Canvas(
        "Direction determines cosine similarity",
        "Both points lie on the unit circle. The dashed projections mark the query coordinates.",
        390,
    )
    c.items.append(
        '<path d="M325 340 A235 235 0 0 0 90 105" stroke="#afbdcc" stroke-width="2" fill="none"/>'
    )
    c.line(90, 340, 355, 340)
    c.line(90, 340, 90, 100)
    for x, y, label in [
        (90, 368, "0"),
        (325, 368, "1"),
        (63, 112, "1"),
        (278, 368, "0.8"),
        (61, 205, "0.6"),
    ]:
        c.text(x, y, label, 16)
    for i in range(0, 138, 9):
        c.line(278, 199 + i, 278, 202 + i, FADE, 1)
    for i in range(0, 185, 9):
        c.line(90 + i, 199, 93 + i, 199, FADE, 1)
    for x, y, name, color in [(278, 199, "q = A", TEAL), (231, 152, "B", BLUE)]:
        c.line(90, 340, x, y, color, 4)
        c.box(x - 5, y - 5, 10, 10, color, 5)
        c.text(x + 13, y + 4, name, 19, color, "start", 700)
    for i, (label, value) in enumerate(
        [
            ("Query and A", "(0.8, 0.6)"),
            ("Passage B", "(0.6, 0.8)"),
            ("Dot product", "0.48 + 0.48"),
            ("Cosine", "0.96"),
        ]
    ):
        y = 114 + i * 60
        c.text(435, y + 30, label, 19, INK, "start")
        c.cell(746, y, 208, value, TEAL if i == 3 else GRAY)
    return c.render()


def product() -> str:
    """Show the component products that form a dot product."""
    c = Canvas(
        "One query, three dot products",
        "Follow row B across the matrix. Each coordinate meets the corresponding query coordinate.",
        360,
    )
    for x, t in [(216, "Passages  D"), (494, "Query"), (719, "Scores")]:
        c.text(x, 113, t, 17, FADE)
    for i, row in enumerate([[0.8, 0.6, 0], [0.6, 0.8, 0], [0.0, 0.0, 1.0]]):
        y = 129 + 53 * i
        c.text(51, y + 30, "ABC"[i])
        color = BLUE if i == 1 else GRAY
        for j, v in enumerate(row):
            c.cell(126 + j * 90, y, 83, f"{v:.1f}", color)
        c.cell(494, y, 90, [0.8, 0.6, 0][i], TEAL)
        c.cell(719, y, 150, ["1.00", "0.96", "0.00"][i], color)
    for x, t in [(395, "×"), (590, "=")]:
        c.text(x, 214, t, 26)
    c.text(
        450,
        329,
        "B     0.6 × 0.8   +   0.8 × 0.6   +   0 × 0   =   0.96",
        21,
        BLUE,
        "middle",
        700,
    )
    return c.render()


def weights() -> str:
    """Display lexical term weights for sparse retrieval."""
    c = Canvas(
        "Repeated IDs share a vocabulary coordinate",
        "Each bar shows one positive projection. ID 7 keeps the larger of its two values.",
        305,
    )
    for i, (idx, v) in enumerate([(7, 0.86), (9, 0.30), (7, 0.80)]):
        y = 112 + i * 62
        c.text(35, y + 25, f"Position {i + 1}     ID {idx}", 18, INK, "start")
        c.box(220, y, 455 * v, 36, [TEAL, BLUE, "#c1d9d7"][i])
        c.text(240 + 455 * v, y + 25, f"{v:.2f}", 18, INK, "start")
        c.text(
            714,
            y + 25,
            ["Keep", "Keep", "Discard"][i],
            18,
            RUST if i == 2 else TEAL,
            "start",
            700,
        )
    return c.render()


def matrix(token: bool) -> str:
    """Draw token MaxSim comparisons or vocabulary-aligned sparse products."""
    if token:
        c = Canvas(
            "MaxSim for passage A",
            "Teal cells mark the largest dot product in each query row. Add the three maxima.",
            390,
        )
        cols = ["NX-100", "V2", "battery", "12", "hours"]
        rows = ["NX-100", "V2", "battery"]
        values = [
            [0.95, 0.1, 0.1, 0, 0],
            [0.1, 0.8, 0.1, 0.2, 0.1],
            [0.1, 0.2, 0.9, 0.4, 0.3],
        ]
        output: list[float | None] = list(map(max, values))
    else:
        c = Canvas(
            "Shared coordinates drive sparse scores",
            "The query gives V2 slightly more weight than battery. C beats B on this signal.",
            400,
        )
        cols = ["NX-100", "V2", "V1", "battery", "warranty"]
        rows = ["Query", "A", "B", "C"]
        values = [
            [0.2, 1, 0, 0.9, 0],
            [0.2, 1, 0, 0.9, 0],
            [0.2, 0, 1, 0.9, 0],
            [0.2, 1, 0, 0, 0.8],
        ]
        output = [None] + [
            sum(a * b for a, b in zip(values[0], row, strict=True))
            for row in values[1:]
        ]
    for j, col in enumerate(cols):
        c.text(188 + j * 119, 116, col, 17, FADE)
    c.text(801, 116, "Max" if token else "Dot", 17, FADE)
    for i, row in enumerate(values):
        y = 135 + i * 60
        c.text(33, y + 30, rows[i], 18, INK, "start")
        for j, v in enumerate(row):
            strong = v == max(row) if token else v > 0 and values[0][j] > 0
            c.cell(
                188 + j * 119,
                y,
                111,
                f"{v:.2f}",
                TEAL if strong else BLUE if v else GRAY,
            )
        c.text(
            801,
            y + 30,
            "—" if output[i] is None else f"{output[i]:.2f}",
            20,
            BLUE,
            "middle",
            700,
        )
    if token:
        c.text(
            450, 359, "0.95   +   0.80   +   0.90   =   2.65", 22, TEAL, "middle", 700
        )
    return c.render()
