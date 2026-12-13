"""Step 4: build the 12-slide deck as a local .pptx (charts from charts/, notes from the slide files).

Run from the ecommerce_segmentation folder:  python3 code/04_pptx.py <folder with slide .html files>
"""
import sys, re, html, glob
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

SLIDES_DIR = sys.argv[1]
INK, MUTED, LIGHT, PAPER = RGBColor(0x14, 0x21, 0x3D), RGBColor(0x4A, 0x55, 0x68), RGBColor(0xF7, 0xF5, 0xF0), RGBColor(0xEC, 0xE8, 0xDE)
BLUE, ORANGE, WHITE = RGBColor(0x2F, 0x6F, 0xB0), RGBColor(0xB4, 0x54, 0x1A), RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xC7, 0xD0, 0xE0)
FONT = "Arial"
M = 0.9            # side margin (in)
W = 13.333 - 2 * M  # content width

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def notes(sid):
    a = re.search(r"<aside>(.*?)</aside>", open(f"{SLIDES_DIR}/{sid}.html").read(), re.S).group(1)
    return html.unescape(a).strip()


def bg(s, color):
    f = s.background.fill; f.solid(); f.fore_color.rgb = color


def text(s, x, y, w, h, runs, size=20, color=MUTED, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.15):
    """runs: str, or list of lines; a line may be a list of (text, bold) parts."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    lines = runs if isinstance(runs, list) else [runs]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        parts = line if isinstance(line, list) else [(line, bold)]
        for t, b in parts:
            r = p.add_run(); r.text = t
            r.font.size = Pt(size); r.font.bold = b; r.font.color.rgb = color; r.font.name = FONT
    return tb


def header(s, eyebrow, title, dark=False):
    text(s, M, 0.75, W, 0.35, eyebrow.upper(), size=14, color=RGBColor(0xF0, 0xA4, 0x6B) if dark else ORANGE, bold=True)
    text(s, M, 1.1, W, 0.8, title, size=34, color=LIGHT if dark else INK, bold=True)


def page_no(s, n):
    text(s, 13.333 - M - 1, 7.5 - 0.55, 1, 0.3, str(n), size=12, color=MUTED, align=PP_ALIGN.RIGHT)


def card(s, x, y, w, h, top=BLUE):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.04; r.fill.solid(); r.fill.fore_color.rgb = WHITE; r.line.fill.background(); r.shadow.inherit = False
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.07))
    bar.fill.solid(); bar.fill.fore_color.rgb = top; bar.line.fill.background(); bar.shadow.inherit = False


def table(s, x, y, w, rows, widths, size=18, bold_first_col=False):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.5 * len(rows)))
    tbl = shp.table
    tblPr = shp._element.graphic.graphicData.tbl.tblPr
    tblPr.set("bandRow", "0"); tblPr.set("firstRow", "0")
    for j, fr in enumerate(widths):
        tbl.columns[j].width = Inches(w * fr)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i, j); c.text = ""
            c.fill.solid(); c.fill.fore_color.rgb = PAPER if i == 0 else (WHITE if i % 2 else LIGHT)
            c.margin_left = c.margin_right = Inches(0.12); c.margin_top = c.margin_bottom = Inches(0.06)
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = val
            r.font.size = Pt(size); r.font.name = FONT; r.font.color.rgb = INK
            r.font.bold = (i == 0) or (bold_first_col and j == 0)
    return shp


def image(s, path, x, y, w, h):
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))


def stat(s, x, y, w, big, label, color=BLUE):
    text(s, x, y, w, 0.8, big, size=44, color=color, bold=True)
    text(s, x, y + 0.8, w, 0.7, label, size=16, color=INK)


def new(sid, n, dark=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, INK if dark else LIGHT)
    s.notes_slide.notes_text_frame.text = notes(sid)
    if n > 1:
        page_no(s, n)
    return s


C = "charts/"

# 1 cover
s = new("cover", 1, dark=True)
text(s, M, 1.7, W, 0.4, "PROPOSAL FOR THE CTO", size=16, color=RGBColor(0xF0, 0xA4, 0x6B), bold=True)
text(s, M, 2.2, W, 2.6, ["Seven customer segments", "to replace one-size-fits-all", "promotions"], size=48, color=LIGHT, bold=True, spacing=1.0)
text(s, M, 5.1, W, 0.5, "University of Chicago · ADSP 31016", size=20, color=SOFT)
text(s, M, 5.6, W, 0.5, "E-commerce customer segmentation · Week 9", size=16, color=SOFT)

# 2 problem
s = new("problem", 2)
header(s, "The problem", "Today every customer sees the same best-sellers")
cw = (W - 2 * 0.3) / 3
for k, (h, body, col) in enumerate([
    ("Business problem", "One promotion list for all 5,047 customers. No shared view of who the customers are.", BLUE),
    ("Analytical goal", [[("A segment rule that scores ", False), ("every", True), (" customer — even a brand-new visitor — into exactly one group.", False)]], ORANGE),
    ("Success test", "Segments are MECE, stable over time, and change what we should recommend.", BLUE)]):
    x = M + k * (cw + 0.3)
    card(s, x, 2.3, cw, 4.0, col)
    text(s, x + 0.35, 2.7, cw - 0.7, 0.6, h, size=24, color=INK, bold=True)
    text(s, x + 0.35, 3.45, cw - 0.7, 2.7, body, size=20, color=MUTED, spacing=1.3)

# 3 data
s = new("data", 3)
header(s, "Your data", "Rich data, with a few gaps we handled")
cw = (W - 2 * 0.3) / 3
for k, (big, lbl) in enumerate([("1.86M", "purchase lines"), ("5,047", "customers"), ("$54.5M", "revenue 2018–22")]):
    x = M + k * (cw + 0.3)
    card(s, x, 2.2, cw, 1.3)
    text(s, x + 0.3, 2.38, cw - 0.6, 0.6, big, size=32, color=BLUE, bold=True)
    text(s, x + 0.3, 2.98, cw - 0.6, 0.4, lbl, size=16, color=INK)
table(s, M, 3.8, W, [["Data issue", "Size", "What we did"],
                     ["Missing product category", "4.8% of lines", "Left out of mix only"],
                     ["Inconsistent category labels", "1,871 labels", "Used as-is"],
                     ["Bulk accounts (150 units a line)", "45 customers", "Kept, flagged"],
                     ["Sparse 2023–24 data", "40K lines", "Excluded"]], [0.45, 0.2, 0.35], size=18)

# 4 method
s = new("method", 4)
header(s, "Method", "We chose transparent RFM rules over k-means")
table(s, M, 2.2, W, [["What the CTO needs", "k-means", "RFM rules (ours)"],
                     ["Score a brand-new visitor", "No history, no score", "Yes → “New”"],
                     ["Each segment 2–40% of customers", "Fails at k = 3, 4", "Yes, by design"],
                     ["Clear natural clusters?", "Weak (silhouette 0.36)", "Not needed"],
                     ["Runs at checkout", "Needs a model service", "7 lines of SQL"],
                     ["Easy to explain to CMO", "Hard", "One sentence each"]], [0.4, 0.3, 0.3], size=20)
text(s, M, 6.2, W, 0.4, "Frequency and spend are 0.89 correlated, so one value axis (12-month spend) is enough.", size=15)

# 5 rules
s = new("rules", 5)
header(s, "The segment rules", "First rule that matches wins — one segment each")
table(s, M, 2.1, W, [["#", "Rule (checked in order)", "Segment"],
                     ["1", "No purchase yet, or first purchase < 12 months ago", "New"],
                     ["2", "Last purchase > 180 days ago", "Lapsed"],
                     ["3", "Last purchase 91–180 days ago", "At-Risk"],
                     ["4", "Active, 12-month spend under $750", "Light"],
                     ["5", "Active, $750 – $2,000", "Regular"],
                     ["6", "Active, $2,000 – $5,000", "Loyal"],
                     ["7", "Active, $5,000 or more", "VIP"]], [0.08, 0.62, 0.30], size=19)
text(s, M, 6.45, W, 0.4, "Abandoned cart or incomplete order → no completed purchase → “New”.", size=15)

# 6 sizes
s = new("sizes", 6)
header(s, "Segment sizes · Dec 31, 2020", "9% of customers (VIP) bring 49% of revenue")
image(s, C + "c1_size_vs_revenue.png", M + 0.4, 2.1, W - 0.8, (W - 0.8) * 7.2 / 16)

# 7 transition
s = new("transition", 7)
header(s, "Stability test · transition matrix", "Customers move one step at a time, not at random")
image(s, C + "c3_transition.png", M, 2.05, 7.6, 7.6 * 8.6 / 16)
stat(s, 9.2, 2.3, 3.2, "85%", "stay in the same or the next segment")
stat(s, 9.2, 3.85, 3.2, "0.08", "stability index (under 0.10 = stable)")
stat(s, 9.2, 5.4, 3.2, "91%", "of VIPs are still VIP or Loyal", color=ORANGE)

# 8 value
s = new("value", 8)
header(s, "Meaningful test 1 · expected value", "The 2020 segment predicts 2021–22 spend")
image(s, C + "c2_future_value.png", M + 0.8, 2.0, W - 1.6, (W - 1.6) * 7.2 / 16)
text(s, M, 6.55, W, 0.4, "Median spend per customer over the next two years. A VIP is worth about 11× a Light customer.", size=15)

# 9 mix
s = new("mix", 9)
header(s, "Meaningful test 2 · product mix", "Each segment fills a different basket")
table(s, M, 2.2, W, [["Segment", "Buys more than average (lift)", "What it means"],
                     ["VIP", "Baby formula 2.2×, fruit 1.7×, paper towel 1.7×", "Household refills"],
                     ["Loyal", "Cheese, bread, sugar substitute 1.2×", "Grocery routine"],
                     ["Light", "Music 2.2×, video games 1.8×, jewelry 1.6×", "Fun and gifts"],
                     ["At-Risk", "Dresses 4.9×, gift cards 1.4×", "Occasional buyer"],
                     ["New", "Gift cards 2.6×", "Gift-card start"]], [0.18, 0.52, 0.30], size=19, bold_first_col=True)
text(s, M, 6.1, W, 0.4, "Breadth also differs: a median VIP bought from 206 categories in 2018–20; a Light customer from 25.", size=15)

# 10 reco
s = new("reco", 10)
header(s, "Why segments beat one best-seller list", "Loyal buyers: own history beats best-sellers")
image(s, C + "c5_reco_backtest.png", M + 0.8, 2.0, W - 1.6, (W - 1.6) * 7.2 / 16)
text(s, M, 6.55, W, 0.4, "Share of 2021–22 purchases caught by each list (lists built on 2018–20 data only).", size=15)

# 11 playbook
s = new("playbook", 11)
header(s, "The playbook", "One promotion engine, seven plays")
table(s, M, 2.1, W, [["Segment", "Recommend", "Promotion"],
                     ["New", "Site best-sellers, gift cards", "Coupon on 2nd order"],
                     ["Lapsed", "Best-sellers", "Win-back offer"],
                     ["At-Risk", "Best-sellers", "Time-limited reminder"],
                     ["Light", "Music, games, gifts", "Free-shipping threshold"],
                     ["Regular", "Own history + related items", "“Spend $X, get $Y” to move up"],
                     ["Loyal", "“Buy it again” groceries", "Subscribe & save"],
                     ["VIP", "“Buy it again” household refills", "Early access, not discounts"]], [0.16, 0.44, 0.40], size=19, bold_first_col=True)

# 12 ask
s = new("ask", 12, dark=True)
header(s, "What we need from you", "Three decisions to move forward", dark=True)
cw = (W - 2 * 0.3) / 3
for k, (h, body, col) in enumerate([
    ("Approve a 6-week A/B test", "Segment plays vs today’s best-sellers. Metric: revenue per visitor.", BLUE),
    ("Assign a data engineer", "Nightly SQL job scores every customer with the 7 rules.", BLUE),
    ("Open the door to CMO", "We will bring a non-technical version for the CMO and Webmaster.", ORANGE)]):
    x = M + k * (cw + 0.3)
    card(s, x, 2.3, cw, 4.0, col)
    text(s, x + 0.35, 2.65, 1, 0.8, str(k + 1), size=40, color=BLUE, bold=True)
    text(s, x + 0.35, 3.5, cw - 0.7, 1.0, h, size=24, color=INK, bold=True)
    text(s, x + 0.35, 4.55, cw - 0.7, 1.6, body, size=19, color=MUTED, spacing=1.3)

prs.save("Segmentation_Deck.pptx")
print("saved", len(prs.slides), "slides")
