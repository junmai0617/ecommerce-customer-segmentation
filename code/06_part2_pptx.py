"""Part 2: 14-slide deck for the CMO and Webmaster.

Run from the ecommerce_segmentation folder:  python3 code/06_part2_pptx.py
"""
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

R = json.load(open("output/part2_numbers.json"))
INK, MUTED, LIGHT, PAPER = RGBColor(0x14, 0x21, 0x3D), RGBColor(0x4A, 0x55, 0x68), RGBColor(0xF7, 0xF5, 0xF0), RGBColor(0xEC, 0xE8, 0xDE)
BLUE, ORANGE, WHITE = RGBColor(0x2F, 0x6F, 0xB0), RGBColor(0xB4, 0x54, 0x1A), RGBColor(0xFF, 0xFF, 0xFF)
SOFT, PEACH = RGBColor(0xC7, 0xD0, 0xE0), RGBColor(0xF0, 0xA4, 0x6B)
FONT = "Arial"
M = 0.9
W = 13.333 - 2 * M
GAP = 0.3

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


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
    text(s, M, 0.75, W, 0.35, eyebrow.upper(), size=14, color=PEACH if dark else ORANGE, bold=True)
    text(s, M, 1.1, W, 0.8, title, size=34, color=LIGHT if dark else INK, bold=True)


def box(s, x, y, w, h, fill=WHITE, top=BLUE):
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.adjustments[0] = 0.04; r.fill.solid(); r.fill.fore_color.rgb = fill; r.line.fill.background(); r.shadow.inherit = False
    if top is not None:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.07))
        bar.fill.solid(); bar.fill.fore_color.rgb = top; bar.line.fill.background(); bar.shadow.inherit = False


def arrow(s, x, y, w=0.5, h=0.45, color=ORANGE):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = color; a.line.fill.background(); a.shadow.inherit = False


def cards(s, items, y, h, n=None, title_size=24, body_size=19, dark=False):
    """items: (title, body, top colour[, big number])."""
    n = n or len(items)
    cw = (W - (n - 1) * GAP) / n
    for k, it in enumerate(items):
        x = M + k * (cw + GAP)
        box(s, x, y, cw, h, top=it[2])
        yy = y + 0.35
        if len(it) > 3:
            text(s, x + 0.35, yy, cw - 0.7, 0.8, it[3], size=40, color=it[2], bold=True)
            yy += 0.9
        text(s, x + 0.35, yy, cw - 0.7, 0.9, it[0], size=title_size, color=INK, bold=True)
        text(s, x + 0.35, yy + 0.85 if len(it[0]) < 26 else yy + 1.25, cw - 0.7, h - 1.4, it[1], size=body_size, color=MUTED, spacing=1.25)


def table(s, x, y, w, rows, widths, size=18, bold_first_col=False, highlight_row=None):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.5 * len(rows)))
    tbl = shp.table
    tblPr = shp._element.graphic.graphicData.tbl.tblPr
    tblPr.set("bandRow", "0"); tblPr.set("firstRow", "0")
    for j, fr in enumerate(widths):
        tbl.columns[j].width = Inches(w * fr)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = tbl.cell(i, j); c.text = ""
            hl = highlight_row == i
            c.fill.solid(); c.fill.fore_color.rgb = PAPER if i == 0 else (RGBColor(0xDC, 0xE7, 0xF3) if hl else (WHITE if i % 2 else LIGHT))
            c.margin_left = c.margin_right = Inches(0.12); c.margin_top = c.margin_bottom = Inches(0.07)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = val
            r.font.size = Pt(size); r.font.name = FONT; r.font.color.rgb = INK
            r.font.bold = (i == 0) or (bold_first_col and j == 0) or hl
    return shp


def image(s, path, x, y, w, h):
    s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))


def stat(s, x, y, w, big, label, color=BLUE, size=44):
    text(s, x, y, w, 0.8, big, size=size, color=color, bold=True)
    text(s, x, y + 0.85, w, 0.8, label, size=17, color=INK, spacing=1.15)


def new(n, dark=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, INK if dark else LIGHT)
    if n > 1:
        text(s, 13.333 - M - 1, 7.5 - 0.55, 1, 0.3, str(n), size=12, color=SOFT if dark else MUTED, align=PP_ALIGN.RIGHT)
    return s


C = "charts/"
top_gain = R["top_gain"] / 1e6
lo, hi = R["rest_gain_lo"] / 1e6, R["rest_gain_hi"] / 1e6
share_up = "~80%"

# 1 cover
s = new(1, dark=True)
text(s, M, 1.6, W, 0.4, "PROPOSAL FOR THE CMO AND WEBMASTER", size=16, color=PEACH, bold=True)
text(s, M, 2.1, W, 2.6, ["+$243M a year from", "our best 150,000 customers"], size=52, color=LIGHT, bold=True, spacing=1.0)
text(s, M, 3.95, W, 0.6, "Personal recommendations for the top 15% — safe to test, easy to switch off", size=24, color=SOFT)
text(s, M, 5.3, W, 0.5, "University of Chicago · ADSP 31016", size=20, color=SOFT)
text(s, M, 5.8, W, 0.5, "E-commerce recommendation proposal · Week 10", size=16, color=SOFT)

# 2 answer up front
s = new(2, dark=True)
header(s, "Our answer up front", "Personal recommendations for the top 15%", dark=True)
for k, (big, lbl) in enumerate([(f"+${top_gain:.0f}M", "extra sales a year\n(1M customers, 150K in the top 15%)"),
                                (f"+{R['top_gain_pct_total']:.0%}", f"of total sales\n(${R['total_base']/1e9:.2f}B → ${(R['total_base']+R['top_gain'])/1e9:.2f}B a year)"),
                                (share_up, f"of all possible gain\n(${top_gain:.0f}M of ${top_gain + lo:.0f}–{top_gain + hi:.0f}M)")]):
    x = M + k * ((W - 2 * GAP) / 3 + GAP)
    text(s, x, 2.5, (W - 2 * GAP) / 3, 1.0, big, size=60, color=PEACH if k == 0 else LIGHT, bold=True)
    text(s, x, 3.6, (W - 2 * GAP) / 3, 1.0, lbl, size=19, color=SOFT)
box(s, M, 5.15, W, 1.2, fill=RGBColor(0x22, 0x31, 0x52), top=None)
text(s, M + 0.4, 5.15, W - 0.8, 1.2, [[("Low risk: ", True), ("a 90-day test with a 10% control group, and one switch to turn it off.", False)]],
     size=22, color=LIGHT, anchor=MSO_ANCHOR.MIDDLE)

# 3 what's in it for you
s = new(3)
header(s, "What this means for each of you", "Two roles, two kinds of wins")
half = (W - GAP) / 2
for k, (who, pts, col) in enumerate([
        ("For the CMO", ["+$243M a year from loyal customers", "Rewards without deep discounts", "A clear playbook for each group", "Proof from a control group"], BLUE),
        ("For the Webmaster", ["One small widget on three pages", "Lists built at night: no extra page load", "One switch to turn it on or off", "Best-sellers as a safe backup"], ORANGE)]):
    x = M + k * (half + GAP)
    box(s, x, 2.2, half, 4.3, top=col)
    text(s, x + 0.45, 2.55, half - 0.9, 0.6, who, size=28, color=col, bold=True)
    text(s, x + 0.45, 3.35, half - 0.9, 3.0, ["•  " + p for p in pts], size=21, color=INK, spacing=1.5)

# 4 problem
s = new(4)
header(s, "The problem today", "Everyone sees the same best-seller list")
for k, (big, lbl, col) in enumerate([("21%", "21 of every 100 next purchases\nare in today’s best-seller list", MUTED),
                                     ("29%", "29 of every 100 are in a best\ncustomer’s own buying history", BLUE),
                                     ("206", "categories a VIP buys from\n(a Light customer: 25)", ORANGE)]):
    x = M + k * ((W - 2 * GAP) / 3 + GAP)
    box(s, x, 2.3, (W - 2 * GAP) / 3, 2.9, top=col)
    text(s, x + 0.4, 2.7, (W - 2 * GAP) / 3 - 0.8, 1.0, big, size=60, color=col, bold=True)
    text(s, x + 0.4, 3.85, (W - 2 * GAP) / 3 - 0.8, 1.2, lbl, size=19, color=INK)
text(s, M, 5.65, W, 0.8, [[("For best customers, their own history is about ", False), ("40% better", True), (" than the best-seller list.", False)]], size=24, color=INK)
text(s, M, 6.4, W, 0.4, "Back-test: lists built on 2018–20 data, checked against 2021–22 purchases.", size=14)

# 5 groups (approach + sizes)
s = new(5)
header(s, "How we grouped customers", "9% of customers (VIP) bring 49% of sales")
text(s, M, 1.9, W, 0.5, [[("Three questions: ", True), ("When did they last buy?  How often?  How much?  →  each customer in exactly one of 7 groups", False)]], size=18, color=INK)
image(s, C + "d3_groups.png", M + 1.2, 2.45, W - 2.4, (W - 2.4) * 7.6 / 16)

# 6 top 15%
s = new(6)
header(s, "The group that matters most", "The top 15% bring 45% of sales")
image(s, C + "d1_top15_share.png", M, 2.0, 7.9, 7.9 * 5.2 / 16)
sx = M + 8.3
stat(s, sx, 2.1, W - 8.3, f"{R['top_days_per_year']:.0f} days", f"a year they shop\n(others: {R['rest_days_per_year']:.0f})")
stat(s, sx, 3.85, W - 8.3, f"${R['top_annual_spend']/1e3:.1f}K", f"spent a year each\n(others: ${R['rest_annual_spend']/1e3:.1f}K)", color=ORANGE)
text(s, M, 5.1, 7.9, 1.4, "Who they are: 708 of 735 (96%) are VIP or Loyal customers. Ranked by how many days they shopped in the last 12 months.", size=18, color=INK, spacing=1.3)

# 7 what customers see
s = new(7)
header(s, "What customers will see", "Phase 1 changes only the top row")
table(s, M, 2.15, W, [["Group", "On-site recommendation", "Reward"],
                      ["Top 15% (VIP + most Loyal)", "“Buy it again” + their favorite categories", "Early access, fast shipping — not discounts"],
                      ["Regular & Light", "Today’s best-sellers", "No change in phase 1"],
                      ["New", "Today’s best-sellers", "No change in phase 1"],
                      ["At-Risk & Lapsed", "Today’s best-sellers", "No change in phase 1"]],
      [0.27, 0.38, 0.35], size=19, bold_first_col=True, highlight_row=1)
text(s, M, 5.75, W, 0.8, "Later, after the test: try group plays for the others (bundles, win-back emails, a 2nd-order coupon).", size=17, color=MUTED)

# 8 value at 1M
s = new(8)
header(s, "Business value at 1 million customers", f"+${top_gain:.0f}M a year from 150K customers")
image(s, C + "d2_value_1m.png", M + 1.0, 1.95, W - 2.0, (W - 2.0) * 6.4 / 16)
pc_top = R["top_annual_spend"] * 0.20
pc_lo, pc_hi = R["rest_annual_spend"] * 0.03, R["rest_annual_spend"] * 0.05
text(s, M, 6.15, W, 0.4, f"Per customer a year: top 15% ≈ +${pc_top:,.0f}; others ≈ +${pc_lo:,.0f} to ${pc_hi:,.0f}.", size=17, color=INK, bold=True)
text(s, M, 6.55, W, 0.4, f"Based on average 2021–22 spend per customer: ${R['top_annual_spend']:,.0f} (top 15%) and ${R['rest_annual_spend']:,.0f} (others) a year.", size=14)

# 9 why top 15% first
s = new(9)
header(s, "Why start with the top 15%", "Most of the gain, least of the risk")
cards(s, [("Most of the gain", f"${top_gain:.0f}M of a possible ${top_gain + lo:.0f}–{top_gain + hi:.0f}M a year.", BLUE, share_up),
          ("Small change", "150K of 1M customers see a change. The other 850K see none.", BLUE, "15%"),
          ("Most predictable", "411 of 451 VIPs were still VIP or Loyal two years later.", ORANGE, "91%")], y=2.2, h=3.6)
text(s, M, 6.15, W, 0.5, f"The other 85% (+${lo:.0f}–{hi:.0f}M) can be tested later, once phase 1 proves the result.", size=18, color=MUTED)

# 10 how it runs on the site
s = new(10)
header(s, "For the Webmaster · how it runs on the site", "Built at night, read in one step")
steps = [("1  Nightly job", "Builds a top-20 list for each top customer"), ("2  List table", "One row per customer, ready to read"),
         ("3  Website widget", "“Buy it again” on home, product and cart pages")]
bw = (W - 2 * 0.7) / 3
for k, (h, d) in enumerate(steps):
    x = M + k * (bw + 0.7)
    box(s, x, 2.2, bw, 1.9, top=BLUE)
    text(s, x + 0.3, 2.5, bw - 0.6, 0.5, h, size=22, color=INK, bold=True)
    text(s, x + 0.3, 3.1, bw - 0.6, 0.9, d, size=17, color=MUTED, spacing=1.2)
    if k < 2:
        arrow(s, x + bw + 0.1, 2.95)
table(s, M, 4.5, W, [["Your concern", "How we handle it"],
                     ["Page speed", "Nothing is calculated during the visit — one cached read"],
                     ["Who sees it", "A switch (feature flag): top 15% only, off in one click"],
                     ["Missing list or error", "Widget falls back to today’s best-sellers"]], [0.3, 0.7], size=18, bold_first_col=True)

# 11 rollout
s = new(11)
header(s, "Rollout plan", "16 weeks from yes to a decision")
phases = [("Weeks 1–4", "Build & shadow test", "Runs in the background. Customers see nothing.", BLUE),
          ("Weeks 5–16", "A/B test", "90% (135K) of top customers get new lists. 10% (15K) keep today’s list.", BLUE),
          ("Week 16", "Decision gate", "We review results together.", ORANGE),
          ("Month 5+", "Scale", "All top 15%. Then test other groups.", BLUE)]
pw = (W - 3 * 0.25) / 4
for k, (when, what, d, col) in enumerate(phases):
    x = M + k * (pw + 0.25)
    sh = s.shapes.add_shape(MSO_SHAPE.CHEVRON if k else MSO_SHAPE.PENTAGON, Inches(x), Inches(2.2), Inches(pw), Inches(0.8))
    sh.fill.solid(); sh.fill.fore_color.rgb = col; sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame; tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run(); r.text = when; r.font.size = Pt(19); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = FONT
    box(s, x, 3.25, pw, 2.9, top=None)
    text(s, x + 0.3, 3.5, pw - 0.6, 0.6, what, size=22, color=INK, bold=True)
    text(s, x + 0.3, 4.2, pw - 0.6, 1.8, d, size=18, color=MUTED, spacing=1.25)

# 12 measure
s = new(12)
header(s, "How we will measure", "Five numbers, each with a stop rule")
table(s, M, 2.1, W, [["Metric", "Owner", "Stop or review if…"],
                     ["Extra sales vs. control group", "CMO", "below +10% at week 16"],
                     ["Click rate on recommendations", "CMO", "lower than today’s list"],
                     ["Unsubscribes and complaints", "CMO", "any clear increase"],
                     ["Page load time", "Webmaster", "slower than today"],
                     ["Widget error rate", "Webmaster", "above 1% of views"]], [0.45, 0.2, 0.35], size=19, bold_first_col=True)
text(s, M, 5.75, W, 0.6, "One shared dashboard, updated every week.", size=18, color=MUTED)

# 13 change management
s = new(13)
header(s, "Making the change stick", "Who does what")
cards(s, [("Marketing", "A playbook for each group. One training session. Rewards, not discounts.", BLUE),
          ("Web team", "One widget, one switch, one dashboard. No change to checkout.", ORANGE),
          ("Data team", "Runs the nightly job. Sends a weekly results report.", BLUE)], y=2.2, h=3.3)
text(s, M, 5.85, W, 0.6, "Every week: a 15-minute check-in with marketing, web and data — no surprises.", size=19, color=INK)

# 14 ask
s = new(14, dark=True)
header(s, "The decision we ask for today", "Three yeses to start phase 1", dark=True)
cw = (W - 2 * GAP) / 3
for k, (h, body, col) in enumerate([
        ("Approve phase 1", "Personal recommendations for the top 15% (150K customers).", BLUE),
        ("Webmaster: one developer", "Four weeks to build the widget and the switch.", ORANGE),
        ("CMO: agree on the test", "90-day A/B test. Success = extra sales vs. control.", BLUE)]):
    x = M + k * (cw + GAP)
    box(s, x, 2.3, cw, 3.6, top=col)
    text(s, x + 0.35, 2.6, 1, 0.8, str(k + 1), size=40, color=col, bold=True)
    text(s, x + 0.35, 3.45, cw - 0.7, 1.0, h, size=23, color=INK, bold=True)
    text(s, x + 0.35, 4.35, cw - 0.7, 1.5, body, size=19, color=MUTED, spacing=1.25)
text(s, M, 6.25, W, 0.5, "Other customers: we decide after we see the results.", size=18, color=SOFT)

prs.save("Recommendation_Proposal.pptx")
print("saved", len(prs.slides), "slides")
