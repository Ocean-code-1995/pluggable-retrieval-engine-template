"""Provide shared drawing primitives for the mathematical retrieval figures."""

from html import escape

INK = "#162d46"
FADE = "#4a6078"
GRAY = "#e5edf5"
WHITE = "#ffffff"
TEAL, BLUE, RUST = "#00766c", "#325ca7", "#af4816"
COLORS = [TEAL, BLUE, RUST]


class Canvas:
    """Build deterministic SVG figures for the retrieval handbook."""

    def __init__(self, title: str, subtitle: str, height: int) -> None:
        """Start a labeled canvas at the requested height."""
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img"><title>{escape(title)}</title><desc>{escape(subtitle)}</desc>'
        ]
        self.box(0, 0, 900, height, "#f7fafc", 14)
        self.text(32, 42, title, 25, INK, "start", 700)
        self.text(32, 72, subtitle, 17, FADE, "start")

    def box(
        self, x: float, y: float, w: float, h: float, color: str = GRAY, r: float = 7
    ) -> None:
        """Draw a rounded rectangular panel."""
        self.items.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{color}"/>'
        )

    def text(
        self,
        x: float,
        y: float,
        value: object,
        size: float = 18,
        color: str = INK,
        anchor: str = "middle",
        weight: int = 500,
    ) -> None:
        """Place escaped text with the requested anchor and weight."""
        self.items.append(
            f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>'
        )

    def line(
        self,
        x: float,
        y: float,
        u: float,
        v: float,
        color: str = FADE,
        width: float = 2,
    ) -> None:
        """Draw a connector between two canvas coordinates."""
        self.items.append(
            f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
        )

    def cell(
        self, x: float, y: float, w: float, value: object, color: str = GRAY
    ) -> None:
        """Center a value inside a colored matrix cell."""
        self.box(x - w / 2, y, w, 46, color)
        self.text(x, y + 30, value, 18, INK if color == GRAY else WHITE)

    def render(self) -> str:
        """Close the SVG document and return its complete markup."""
        return "\n".join([*self.items, "</svg>", ""])
