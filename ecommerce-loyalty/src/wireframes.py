"""Axure-style wireframes for the e-commerce loyalty case study.

Draws the four reconstructed wireframes as SVG in the look of Axure RP's
default widget library (Arial 13px, #797979 strokes, #F2F2F2 boxes, #169BD5
primary buttons and links, image placeholders with an X, yellow footnote
markers), then renders each one to a 2x PNG in ../img.

    python3 wireframes.py          # needs: pip install cairosvg pillow

Footnote numbers match the numbered notes under each figure in index.html.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
IMG = HERE.parent / "img"
FONT_DIR = Path("/usr/share/fonts/truetype/liberation")

# Axure RP default palette
TEXT = "#333333"
MUTED = "#999999"
STROKE = "#797979"   # default shape border
LINE = "#D7D7D7"     # light dividers / panel borders
BOX2 = "#F2F2F2"     # "Box 2" fill
BOX3 = "#D7D7D7"     # "Box 3" fill
BLUE = "#169BD5"     # primary button / link
NOTE = "#FFDF25"     # footnote marker / sticky note

_fonts = {}


def tw(text, size=13, bold=False):
    """Text width in px, measured with Liberation Sans (Arial metrics)."""
    key = (size, bold)
    if key not in _fonts:
        name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
        _fonts[key] = ImageFont.truetype(str(FONT_DIR / name), size * 10)
    return _fonts[key].getlength(text) / 10


def wrap(text, width, size=13, bold=False):
    lines, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if tw(test, size, bold) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def add(self, s):
        self.out.append(s)

    # --- primitives -------------------------------------------------------
    def rect(self, x, y, w, h, fill="#FFFFFF", stroke=STROKE, sw=1, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        st = f'stroke="{stroke}" stroke-width="{sw}"' if stroke else 'stroke="none"'
        # half-pixel offset keeps 1px strokes crisp
        o = 0.5 if stroke and sw % 2 == 1 else 0
        self.add(f'<rect x="{x+o}" y="{y+o}" width="{w-2*o}" height="{h-2*o}" rx="{rx}" fill="{fill}" {st}{d}/>')

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=1):
        o = 0.5 if sw % 2 == 1 else 0
        if x1 == x2:
            x1 = x2 = x1 + o
        if y1 == y2:
            y1 = y2 = y1 + o
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=13, bold=False, fill=TEXT, anchor="start", underline=False):
        """y is the text's vertical centre."""
        weight = ' font-weight="bold"' if bold else ""
        deco = ' text-decoration="underline"' if underline else ""
        base = y + size * 0.36
        self.add(f'<text x="{x}" y="{base:.1f}" font-size="{size}"{weight} fill="{fill}" text-anchor="{anchor}"{deco} xml:space="preserve">{escape(s)}</text>')
        return tw(s, size, bold)

    def runs(self, x, y, parts, size=13, fill=TEXT):
        """parts: list of (text, bold). Draws one line of mixed runs."""
        cx = x
        for s, b in parts:
            cx += self.text(cx, y, s, size, b, fill)
        return cx - x

    def path(self, d, stroke=TEXT, sw=1.6, fill="none"):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    # --- Axure widgets ----------------------------------------------------
    def placeholder(self, x, y, w, h, label=None):
        self.rect(x, y, w, h, "#FFFFFF", STROKE)
        self.line(x + 1, y + 1, x + w - 1, y + h - 1, STROKE)
        self.add(f'<line x1="{x+w-1}" y1="{y+1}" x2="{x+1}" y2="{y+h-1}" stroke="{STROKE}" stroke-width="1"/>')
        if label:
            pw = tw(label, 11) + 8
            self.rect(x + w / 2 - pw / 2, y + h / 2 - 8, pw, 16, "#FFFFFF", None)
            self.text(x + w / 2, y + h / 2, label, 11, fill=STROKE, anchor="middle")

    def field(self, x, y, w, value="", hint=False, h=28):
        self.rect(x, y, w, h, "#FFFFFF", STROKE)
        if value:
            self.text(x + 8, y + h / 2, value, 13, fill=MUTED if hint else TEXT)

    def droplist(self, x, y, w, value, h=28):
        self.rect(x, y, w, h, "#FFFFFF", STROKE)
        self.text(x + 8, y + h / 2, value)
        self.line(x + w - 22, y + 1, x + w - 22, y + h - 1, STROKE)
        cx, cy = x + w - 11, y + h / 2
        self.add(f'<path d="M{cx-4} {cy-2} L{cx+4} {cy-2} L{cx} {cy+3} Z" fill="{TEXT}"/>')

    def button(self, x, y, label, primary=False, w=None, h=30, size=13):
        w = w or tw(label, size) + 32
        if primary:
            self.rect(x, y, w, h, BLUE, None, rx=5)
            self.text(x + w / 2, y + h / 2, label, size, fill="#FFFFFF", anchor="middle")
        else:
            self.rect(x, y, w, h, "#FFFFFF", STROKE, rx=5)
            self.text(x + w / 2, y + h / 2, label, size, anchor="middle")
        return w

    def tag(self, x, y, label, selected=False, close=False, h=24):
        w = tw(label, 12) + 20 + (14 if close else 0)
        if selected:
            self.rect(x, y, w, h, BLUE, None, rx=3)
            self.text(x + 10, y + h / 2, label, 12, fill="#FFFFFF")
        else:
            self.rect(x, y, w, h, BOX2, STROKE, rx=3)
            self.text(x + 10, y + h / 2, label, 12)
        if close:
            cx, cy = x + w - 12, y + h / 2
            self.path(f"M{cx-3} {cy-3} L{cx+3} {cy+3} M{cx+3} {cy-3} L{cx-3} {cy+3}", STROKE, 1.3)
        return w

    def link(self, x, y, label, size=13):
        return self.text(x, y, label, size, fill=BLUE, underline=True)

    def radio(self, x, y, label, on=False):
        self.add(f'<circle cx="{x+7}" cy="{y}" r="6.5" fill="#FFFFFF" stroke="{STROKE}"/>')
        if on:
            self.add(f'<circle cx="{x+7}" cy="{y}" r="3.5" fill="{TEXT}"/>')
        return 18 + self.text(x + 20, y, label)

    def check(self, cx, cy, s=6, color=TEXT, sw=1.8):
        self.path(f"M{cx-s} {cy} L{cx-s/3} {cy+s*0.66} L{cx+s} {cy-s*0.7}", color, sw)

    def lock(self, cx, cy):
        self.rect(cx - 5, cy - 1, 10, 8, MUTED, None, rx=1)
        self.path(f"M{cx-3} {cy-1} V{cy-4} A3 3 0 0 1 {cx+3} {cy-4} V{cy-1}", MUTED, 1.5)

    def arrow(self, x, y, w=14, color=MUTED):
        self.path(f"M{x} {y} H{x+w} M{x+w-4} {y-4} L{x+w} {y} L{x+w-4} {y+4}", color, 1.4)

    def warn_icon(self, cx, cy):
        self.add(f'<path d="M{cx} {cy-8} L{cx+9} {cy+7} L{cx-9} {cy+7} Z" fill="{TEXT}"/>')
        self.add(f'<rect x="{cx-1}" y="{cy-3}" width="2" height="6" fill="#FFFFFF"/>')
        self.add(f'<rect x="{cx-1}" y="{cy+4}" width="2" height="2" fill="#FFFFFF"/>')

    def note(self, x, y, n):
        """Axure footnote marker, centred on (x, y)."""
        self.rect(x - 10, y - 10, 20, 20, NOTE, "#C9A800", rx=2)
        self.text(x, y, str(n), 12, True, "#333333", "middle")

    def recon(self):
        label = "RECONSTRUCTED WIREFRAME"
        w = tw(label, 10) + 16
        x = self.w - w - 14
        self.rect(x, 12, w, 20, "#FFFFFF", STROKE, dash="3 2")
        self.text(x + w / 2, 22, label, 10, fill=STROKE, anchor="middle")

    def save(self, name):
        body = "\n".join(self.out)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}" font-family="Arial, \'Liberation Sans\', Helvetica, sans-serif">\n'
               f'<rect width="{self.w}" height="{self.h}" fill="#FFFFFF"/>\n{body}\n'
               f'<rect x="0.5" y="0.5" width="{self.w-1}" height="{self.h-1}" fill="none" stroke="{STROKE}"/>\n</svg>\n')
        (HERE / f"{name}.svg").write_text(svg, encoding="utf-8")
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(IMG / f"{name}.png"), scale=2)
        print(name, self.w * 2, "x", self.h * 2)


# ---------------------------------------------------------------------------
# Back-office shell
# ---------------------------------------------------------------------------
W = 1200
TOP = 52
SIDE = 184
NAV = ["Dashboard", "Campaigns", "Coupons", "Promotion settings", "Products & plans",
       "Members", "Reports", "Accounts & roles"]
MAIN_X = SIDE + 24
ASIDE_W = 330
COL_W = W - MAIN_X - 24 - 20 - ASIDE_W
ASIDE_X = MAIN_X + COL_W + 20


def shell(s, crumbs, active):
    # header
    s.rect(0, 0, W, TOP, BOX2, None)
    s.line(0, TOP - 1, W, TOP - 1, LINE)
    s.placeholder(20, 14, 96, 24, "LOGO")
    x = 136
    for i, c in enumerate(crumbs):
        last = i == len(crumbs) - 1
        if last:
            x += s.text(x, TOP / 2, c, 13, True)
        else:
            x += s.link(x, TOP / 2, c)
            x += s.text(x, TOP / 2, "  /  ", 13, fill=MUTED)
    # user menu
    s.add(f'<circle cx="{W-262}" cy="{TOP/2}" r="12" fill="{BOX3}" stroke="{STROKE}"/>')
    s.text(W - 244, TOP / 2, "Admin", 13)
    # side menu (Axure vertical menu)
    # drawn tall on purpose: the canvas height is set later and clips it
    s.rect(0, TOP, SIDE, 3000, BOX2, None)
    s.line(SIDE - 1, TOP, SIDE - 1, 3000, LINE)
    y = TOP + 12
    for item in NAV:
        if item == active:
            s.rect(0, y, SIDE - 1, 38, BLUE, None)
            s.text(20, y + 19, item, 13, True, "#FFFFFF")
        else:
            s.text(20, y + 19, item, 13)
        y += 38


def panel(s, x, y, w, title, body_h, hint=None, note=None, link=None):
    """Axure-style panel: grey title bar + white body. Returns body top y."""
    s.rect(x, y, w, 36 + body_h, "#FFFFFF", LINE)
    s.rect(x, y, w, 36, BOX2, LINE)
    s.text(x + 14, y + 18, title, 14, True)
    if hint:
        s.text(x + w - 14, y + 18, hint, 12, fill=MUTED, anchor="end")
    if link:
        lw = tw(link, 13)
        s.link(x + w - 14 - lw, y + 18, link)
    if note:
        s.note(x, y, note)
    return y + 36


def label(s, x, y, t, size=12):
    return s.text(x, y, t, size, fill="#666666")


# ---------------------------------------------------------------------------
# 1. Rule builder
# ---------------------------------------------------------------------------
def rule_builder():
    s = SVG(W, 760)
    shell(s, ["Campaigns", "New campaign"], "Campaigns")
    x, w = MAIN_X, COL_W
    y = TOP + 26
    LBL = 104

    # page heading
    s.text(x, y, "New campaign", 20, True)
    y += 26

    # campaign name
    b = panel(s, x, y, w, "Campaign name", 56, note=1)
    s.field(x + 14, b + 14, w - 28 - 190 - 10, "Buy A Get B, December")
    s.droplist(x + w - 14 - 190, b + 14, 190, "Type: Campaign")
    y = b + 56 + 14

    # 1. condition
    b = panel(s, x, y, w, "1. Condition", 92, hint="When should it apply?")
    cy = b + 28
    label(s, x + 14, cy, "Cart contains")
    s.droplist(x + 14 + LBL, cy - 14, w - 28 - LBL - 110, "Product A")
    s.text(x + w - 14 - 96, cy, "Qty ≥", 12, fill="#666666")
    s.field(x + w - 14 - 56, cy - 14, 56, "1")
    s.link(x + 14, b + 70, "+ Add condition: cart amount · member tier · first purchase")
    y = b + 92 + 14

    # 2. benefit
    b = panel(s, x, y, w, "2. Benefit", 96, hint="What does the shopper get?")
    cy = b + 28
    label(s, x + 14, cy, "Benefit type")
    s.droplist(x + 14 + LBL, cy - 14, 140, "Free gift")
    gx = x + 14 + LBL + 140 + 16
    gx += label(s, gx, cy, "Gift") + 8
    s.droplist(gx, cy - 14, x + w - 14 - 96 - 12 - gx, "Product B")
    s.text(x + w - 14 - 96, cy, "Qty", 12, fill="#666666")
    s.field(x + w - 14 - 56, cy - 14, 56, "1")
    tx = x + 14 + LBL
    for t in ["Amount off", "% off", "Free gift", "Add-on price", "Free shipping"]:
        tx += s.tag(tx, b + 58, t, selected=(t == "Free gift")) + 8
    y = b + 96 + 14

    # 3. scope
    b = panel(s, x, y, w, "3. Scope", 92, hint="Which products count?")
    cy = b + 26
    label(s, x + 14, cy, "Applies to")
    rx = x + 14 + LBL
    for t, on in [("All products", False), ("Category", False), ("Specific SKUs", True)]:
        rx += s.radio(rx, cy, t, on) + 24
    cy = b + 64
    label(s, x + 14, cy, "Excluded")
    tx = x + 14 + LBL
    tx += s.tag(tx, cy - 12, "Gift cards", close=True) + 8
    tx += s.tag(tx, cy - 12, "Pre-orders", close=True) + 14
    s.link(tx, cy, "+ Exclude")
    y = b + 92 + 14

    # 4. limits
    b = panel(s, x, y, w, "4. Limits", 96, hint="How often, and for how long?")
    cy = b + 28
    label(s, x + 14, cy, "Period")
    s.field(x + 14 + LBL, cy - 14, 140, "Dec 1, 00:00")
    s.arrow(x + 14 + LBL + 150, cy)
    s.field(x + 14 + LBL + 176, cy - 14, 140, "Dec 31, 23:59")
    cy = b + 68
    label(s, x + 14, cy, "Per order")
    s.field(x + 14 + LBL, cy - 14, 56, "1")
    px = x + 14 + LBL + 56 + 28
    px += label(s, px, cy, "Per member") + 10
    s.field(px, cy - 14, 56, "1")
    px += 56 + 28
    px += label(s, px, cy, "Total quota") + 10
    s.field(px, cy - 14, 72, "500")
    y = b + 96

    # aside: rule summary
    ax, aw = ASIDE_X, ASIDE_W
    ay = TOP + 52
    b = panel(s, ax, ay, aw, "Rule summary", 128, note=2)
    lines = [
        [("When the cart contains ", False), ("1 × Product A", True), (",", False)],
        [("add ", False), ("1 × Product B", True), (" for free.", False)],
        [("Specific SKUs only, excluding gift cards", False)],
        [("and pre-orders.", False)],
        [("Once per order, once per member, 500 total.", False)],
        [("Runs Dec 1 to Dec 31.", False)],
    ]
    ly = b + 18
    for ln in lines:
        s.runs(ax + 14, ly, ln)
        ly += 19
    ay = b + 128 + 14

    # stacking
    b = panel(s, ax, ay, aw, "Stacking", 96, note=3)
    s.text(ax + 14, b + 20, "Follows the shared stacking rules.", 13, fill="#666666")
    s.text(ax + 14, b + 40, "Applied automatically after coupons.", 13, fill="#666666")
    s.link(ax + 14, b + 72, "View stacking rules →")
    ay = b + 96 + 18

    # actions
    bw = tw("Schedule") + 32
    s.button(ax + aw - bw, ay, "Schedule", primary=True)
    dw = tw("Save draft") + 32
    s.button(ax + aw - bw - 10 - dw, ay, "Save draft")

    s.h = y + 28
    s.recon()
    s.save("wf-rule-builder")


# ---------------------------------------------------------------------------
# 2. Stacking rules
# ---------------------------------------------------------------------------
def stacking_rules():
    s = SVG(W, 700)
    shell(s, ["Promotion settings", "Stacking rules"], "Promotion settings")
    x, w = MAIN_X, COL_W
    y = TOP + 26
    s.text(x, y, "Stacking rules", 20, True)
    y += 26

    # matrix
    types = ["Cash coupon", "Product coupon", "Campaign", "Reward coupon", "Free shipping voucher"]
    excl = {(0, 1), (1, 0)}
    rh, hh, first = 34, 48, 150
    cw = (w - 28 - first) / 5
    grid_h = hh + rh * 5
    body_h = 14 + grid_h + 40
    b = panel(s, x, y, w, "Which promotions can be used together", body_h, note=1)
    # legend in title bar
    lx = x + w - 14 - tw("stack   — exclusive", 12) - 20
    s.check(lx + 6, y + 18, 5, TEXT, 1.6)
    s.text(lx + 16, y + 18, "stack   — exclusive", 12, fill=MUTED)
    tx, ty = x + 14, b + 14
    # header row
    s.rect(tx, ty, first + cw * 5, hh, BOX2, STROKE)
    for i, t in enumerate(types):
        cx = tx + first + cw * i
        s.line(cx, ty, cx, ty + grid_h, STROKE)
        lines = wrap(t, cw - 10, 12, True)
        for j, ln in enumerate(lines):
            s.text(cx + cw / 2, ty + hh / 2 + (j - (len(lines) - 1) / 2) * 14, ln, 12, True, anchor="middle")
    for r, t in enumerate(types):
        ry = ty + hh + rh * r
        s.rect(tx, ry, first + cw * 5, rh, "#FFFFFF", STROKE)
        s.rect(tx, ry, first, rh, BOX2, STROKE)
        s.text(tx + 10, ry + rh / 2, t, 12, True)
        for c in range(5):
            cx = tx + first + cw * c
            s.line(cx, ry, cx, ry + rh, STROKE)
            mx, my = cx + cw / 2, ry + rh / 2
            if r == c:
                s.rect(cx, ry, cw, rh, BOX3, STROKE)
            elif (r, c) in excl:
                s.text(mx, my, "—", 13, fill=MUTED, anchor="middle")
            else:
                s.check(mx, my)
    s.text(tx, ty + grid_h + 22, "One cash or product coupon per order. Everything else can combine.", 13, fill="#666666")
    y = b + body_h + 14

    # applied
    rows = [("Campaigns, free shipping campaigns", "Automatic"),
            ("Coupons, free shipping vouchers", "Shopper selects"),
            ("Reward coupons", "Shopper selects · automatic on subscriptions")]
    body_h = 8 + 36 * len(rows)
    b = panel(s, x, y, w, "How each promotion is applied", body_h, note=2)
    ry = b + 4
    for i, (k, v) in enumerate(rows):
        s.text(x + 14, ry + 18, k, 13)
        s.text(x + w - 14, ry + 18, v, 13, fill="#666666", anchor="end")
        if i < len(rows) - 1:
            s.line(x + 14, ry + 36, x + w - 14, ry + 36, LINE)
        ry += 36
    y = b + body_h

    # aside: calculation order
    ax, aw = ASIDE_X, ASIDE_W
    ay = TOP + 52
    note_lines = wrap("The order is locked. Every price on the storefront, in the cart and in reports is calculated the same way.", aw - 28 - 20, 12)
    body_h = 14 + 4 * 44 + 8 + len(note_lines) * 17 + 18
    b = panel(s, ax, ay, aw, "Calculation order", body_h, hint="Fixed", note=3)
    oy = b + 14
    for i, t in enumerate(["Coupons", "Campaigns", "Reward coupons", "Shipping"]):
        s.rect(ax + 14, oy, aw - 28, 36, "#FFFFFF", STROKE)
        s.rect(ax + 14, oy, 36, 36, BOX2, STROKE)
        s.text(ax + 32, oy + 18, f"0{i+1}", 12, True, anchor="middle")
        s.text(ax + 62, oy + 18, t, 13)
        s.lock(ax + aw - 34, oy + 18)
        oy += 44
    nh = len(note_lines) * 17 + 14
    s.rect(ax + 14, oy, aw - 28, nh, BOX2, None)
    for j, ln in enumerate(note_lines):
        s.text(ax + 24, oy + 15 + j * 17, ln, 12, fill="#666666")
    ay = b + body_h + 14

    # minimum order amount
    hint_lines = wrap("If discounts would push the total lower, the last discount is reduced.", aw - 28, 12)
    body_h = 58 + len(hint_lines) * 17 + 10
    b = panel(s, ax, ay, aw, "Minimum order amount", body_h, note=4)
    cy = b + 28
    lw = label(s, ax + 14, cy, "Orders can’t go below")
    s.field(ax + 14 + lw + 12, cy - 14, 120, "NT$", hint=True)
    for j, ln in enumerate(hint_lines):
        s.text(ax + 14, b + 62 + j * 17, ln, 12, fill="#666666")
    ay = b + body_h + 18

    bw = tw("Save changes") + 32
    s.button(ax + aw - bw, ay, "Save changes", primary=True)
    s.text(ax + aw - bw - 12, ay + 15, "Only admins can edit", 12, fill=MUTED, anchor="end")

    s.h = max(y, ay + 30) + 28
    s.recon()
    s.save("wf-stacking-rules")


# ---------------------------------------------------------------------------
# 3. Guardrails
# ---------------------------------------------------------------------------
def guardrails():
    s = SVG(W, 700)
    shell(s, ["Campaigns", "Buy A Get B, December", "Review"], "Campaigns")
    x, w = MAIN_X, COL_W
    y = TOP + 26
    s.text(x, y, "Review campaign", 20, True)
    y += 26

    # overlap warning
    body = wrap("Both will apply, because campaigns stack with each other. Check the preview to see the combined price.", w - 64, 13)
    head = wrap("This campaign overlaps with “Year-end sale” on Product A, Dec 20 to Dec 31.", w - 64, 13, True)
    h = 16 + len(head) * 18 + len(body) * 18 + 36
    s.rect(x, y, w, h, "#FFFFFF", STROKE)
    s.rect(x, y, 4, h, TEXT, None)
    s.warn_icon(x + 26, y + 24)
    ty = y + 24
    for ln in head:
        s.text(x + 46, ty, ln, 13, True)
        ty += 18
    for ln in body:
        s.text(x + 46, ty, ln, 13)
        ty += 18
    lx = x + 46
    lx += s.link(lx, ty + 10, "View “Year-end sale”") + 20
    s.link(lx, ty + 10, "Change period")
    s.note(x, y, 1)
    y += h + 14

    for title, text in [("1. Condition", "Cart contains 1 × Product A"),
                        ("2. Benefit", "1 × Product B free"),
                        ("3. Scope", "Specific SKUs · excludes gift cards, pre-orders"),
                        ("4. Limits", "Dec 1 to Dec 31 · 1 per order · 1 per member · 500 total")]:
        b = panel(s, x, y, w, title, 44, link="Edit")
        s.text(x + 14, b + 22, text, 13)
        y = b + 44 + 12
    y -= 12

    # aside: preview
    ax, aw = ASIDE_X, ASIDE_W
    ay = TOP + 52
    rows = [("Product A × 1", "NT$1,200", False), ("Product B × 1 (gift)", "NT$0", True),
            ("01  Coupon", "−NT$100", False), ("02  Campaigns: Year-end sale", "−NT$110", False),
            ("03  Reward coupon", "−NT$50", False), ("04  Shipping", "NT$0", False)]
    body_h = 14 + 3 * 38 + 6 + len(rows) * 30 + 44 + 48
    b = panel(s, ax, ay, aw, "Preview with a sample cart", body_h, note=2)
    cy = b + 28
    for k, v in [("Member tier", "Gold"), ("Coupon", "NT$100 off"), ("Reward coupon", "NT$50")]:
        label(s, ax + 14, cy, k)
        s.droplist(ax + 124, cy - 14, aw - 138, v)
        cy += 38
    ry = cy - 14 + 6
    for k, v, muted in rows:
        col = MUTED if muted else TEXT
        s.text(ax + 14, ry + 15, k, 13, fill=col)
        s.text(ax + aw - 14, ry + 15, v, 13, fill=col, anchor="end")
        s.line(ax + 14, ry + 30, ax + aw - 14, ry + 30, LINE)
        ry += 30
    s.line(ax + 14, ry, ax + aw - 14, ry, TEXT)
    s.text(ax + 14, ry + 22, "Total", 15, True)
    s.text(ax + aw - 14, ry + 22, "NT$940", 15, True, anchor="end")
    ry += 44
    s.rect(ax + 14, ry, aw - 28, 32, BOX2, None)
    s.check(ax + 38, ry + 16)
    s.text(ax + 52, ry + 16, "Above the minimum order amount", 12)
    s.note(ax + 14, ry, 3)
    ay = b + body_h + 18

    bw = tw("Schedule anyway") + 32
    s.button(ax + aw - bw, ay, "Schedule anyway", primary=True)
    dw = tw("Save draft") + 32
    s.button(ax + aw - bw - 10 - dw, ay, "Save draft")

    s.h = max(y, ay + 30) + 28
    s.recon()
    s.save("wf-guardrails")


# ---------------------------------------------------------------------------
# 4. Checkout before the rebuild
# ---------------------------------------------------------------------------
def checkout_before():
    H = 340
    s = SVG(W, H)
    s.text(24, 36, "Before: 10 pages", 20, True)
    s.text(24 + tw("Before: 10 pages", 20, True) + 14, 37, "One form per page. The final price appears only on the last one.", 13, fill="#666666")

    pages = [
        ("Cart", ["img", "img", "total"]),
        ("Delivery method", ["radio:Home delivery", "radio:Store pickup"]),
        ("Address or store", ["field:City", "field:District", "field:Street address"]),
        ("Recipient", ["field:Name", "field:Mobile"]),
        ("Contact details", ["field:Email", "field:Phone"]),
        ("Invoice type", ["radio:E-invoice", "radio:Donate", "radio:Company"]),
        ("Invoice details", ["field:Tax ID", "field:Company name"]),
        ("Discount code", ["field:Enter code", "link:Apply"]),
        ("Payment", ["radio:Credit card", "radio:ATM transfer", "field:Card number"]),
        ("Review & pay", ["bar", "bar", "price"]),
    ]
    gap, x0, y0, ph = 12, 24, 62, 254
    pw = (W - 2 * x0 - gap * 9) / 10
    for i, (title, items) in enumerate(pages):
        px = x0 + i * (pw + gap)
        s.rect(px, y0, pw, ph, "#FFFFFF", STROKE)
        # browser bar
        s.rect(px, y0, pw, 16, BOX2, STROKE)
        for d in range(3):
            s.add(f'<circle cx="{px+9+d*8}" cy="{y0+8}" r="2.4" fill="{BOX3}" stroke="{STROKE}" stroke-width="0.6"/>')
        s.text(px + 8, y0 + 30, f"{i+1:02d}", 11, fill=MUTED)
        tl = wrap(title, pw - 16, 13, True)
        ty = y0 + 48
        for ln in tl:
            s.text(px + 8, ty, ln, 13, True)
            ty += 16
        cy = y0 + 84
        iw = pw - 16
        for it in items:
            kind, _, val = it.partition(":")
            if kind == "img":
                s.placeholder(px + 8, cy, 34, 30)
                s.rect(px + 48, cy + 6, iw - 40, 7, BOX3, None)
                s.rect(px + 48, cy + 18, (iw - 40) * 0.6, 7, BOX3, None)
                cy += 38
            elif kind == "total":
                s.line(px + 8, cy + 6, px + pw - 8, cy + 6, LINE)
                s.text(px + 8, cy + 20, "Total: not shown", 11, fill=MUTED)
                cy += 30
            elif kind == "radio":
                s.add(f'<circle cx="{px+14}" cy="{cy+8}" r="5" fill="#FFFFFF" stroke="{STROKE}"/>')
                s.text(px + 24, cy + 8, val, 11)
                cy += 22
            elif kind == "field":
                s.rect(px + 8, cy, iw, 22, "#FFFFFF", STROKE)
                s.text(px + 13, cy + 11, val, 11, fill=MUTED)
                cy += 28
            elif kind == "link":
                s.link(px + 8, cy + 6, val, 11)
                cy += 20
            elif kind == "bar":
                s.rect(px + 8, cy, iw * 0.85, 7, BOX3, None)
                cy += 14
            elif kind == "price":
                by = y0 + ph - 46 - 62
                s.rect(px + 8, by, iw, 54, BOX2, STROKE, sw=2)
                s.text(px + 14, by + 14, "First time the", 11)
                s.text(px + 14, by + 27, "total appears", 11)
                s.text(px + 14, by + 43, "NT$11,340", 14, True)
        last = i == 9
        s.button(px + 8, y0 + ph - 38, "Pay" if last else "Next", primary=last, w=iw, h=28, size=12)
    # footnotes
    s.note(x0 + 7 * (pw + gap) + pw, y0, 1)
    s.note(x0 + 9 * (pw + gap) + pw, y0, 2)
    s.recon()
    s.save("wf-checkout-before-after")


if __name__ == "__main__":
    rule_builder()
    stacking_rules()
    guardrails()
    checkout_before()
