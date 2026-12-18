"""Run from the checkout root with python -m scripts.theory.generate."""

from pathlib import Path

from . import fusion, scoring
from .canvas import BLUE, FADE, INK, TEAL, Canvas


def benchmark() -> str:
    """Render the published benchmark values from the README table."""
    c = Canvas(
        "Northstar Advanced   /   180 answerable questions",
        "Bars use the full 0–1 scale. Recall measures coverage and nDCG rewards early hits.",
        389,
    )
    for j, name in enumerate(["Recall @ 3", "nDCG @ 10"]):
        c.text(356 + j * 340, 117, name, 17, FADE)
    rows = [
        line.split("|")
        for line in Path("README.md").read_text().splitlines()
        if line.startswith("| ")
        and line.split("|")[1].strip() in {"07", "08", "09", "11"}
    ]
    for i, (row, label) in enumerate(
        zip(rows, ["BGE triple", "VAGO", "Dense + VAGO", "Mixed triple"], strict=True)
    ):
        y = 139 + 59 * i
        c.text(33, y + 25, f"{row[1].strip()}   {label}", 17, INK, "start")
        for j, raw in enumerate([row[5].strip(), row[7].strip()]):
            raw = raw.removeprefix("**").removesuffix("**")
            x = 217 + j * 335
            fraction = float(raw.rstrip("%")) / (100 if j == 0 else 1)
            c.box(x, y, 210, 35)
            c.box(x, y, 210 * fraction, 35, [TEAL, BLUE][j])
            c.text(x + 221, y + 24, raw, 17, INK, "start")
    return c.render()


def figures() -> dict[str, str]:
    """Map handbook asset paths to regenerated SVG markup."""
    return {
        "dense/geometry": scoring.geometry(),
        "dense/product": scoring.product(),
        "sparse/weights": scoring.weights(),
        "sparse/vocabulary": scoring.matrix(False),
        "multivector/maxsim": scoring.matrix(True),
        "fusion/flow": fusion.flow(),
        "fusion/decay": fusion.decay(),
        "fusion/weighted": fusion.weighted(),
        "evaluation/cutoff": fusion.cutoff(),
        "evaluation/benchmark": benchmark(),
    }


if __name__ == "__main__":
    for name, svg in figures().items():
        path = Path("docs/theory/assets") / (name + ".svg")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg)
