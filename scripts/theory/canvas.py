from html import escape

INK = "#162d46"
FADE = "#4a6078"
GRAY = "#e5edf5"
WHITE = "#ffffff"
TEAL, BLUE, RUST = "#00766c", "#325ca7", "#af4816"
COLORS = [TEAL, BLUE, RUST]


class Canvas:
    def __init__(self, title, subtitle, height):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img"><title>{escape(title)}</title><desc>{escape(subtitle)}</desc>'
        ]
        self.box(0, 0, 900, height, "#f7fafc", 14)
        self.text(32, 42, title, 25, INK, "start", 700)
        self.text(32, 72, subtitle, 17, FADE, "start")

    def box(self, x, y, w, h, color=GRAY, r=7):
        self.items.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{color}"/>'
        )

    def text(self, x, y, value, size=18, color=INK, anchor="middle", weight=500):
        self.items.append(
            f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" text-anchor="{anchor}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>'
        )

    def line(self, x, y, u, v, color=FADE, width=2):
        self.items.append(
            f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'
        )

    def cell(self, x, y, w, value, color=GRAY):
        self.box(x - w / 2, y, w, 46, color)
        self.text(x, y + 30, value, 18, INK if color == GRAY else WHITE)

    def render(self):
        return "\n".join([*self.items, "</svg>", ""])
