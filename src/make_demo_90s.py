# -*- coding: utf-8 -*-
"""Build the 5-slide deck used for the 90-second recorded demo.

The 10-page deck in BME6145_Fuzzy_O2_Project.pptx stays the written report;
this one is only what is on screen behind the video.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

OUT = r"D:\bme\11-作业\BME6145\Project-FuzzyO2"
FIG = os.path.join(OUT, "figures")
DST = os.path.join(OUT, "BME6145_Demo_90s.pptx")

NAVY = RGBColor(0x1F, 0x2A, 0x37)
TEAL = RGBColor(0x1F, 0x6F, 0x8B)
GREY = RGBColor(0x5B, 0x66, 0x73)
LIGHT = RGBColor(0xF1, 0xF4, 0xF7)
ACCENT = RGBColor(0xC0, 0x50, 0x4D)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW = prs.slide_width


def txbox(slide, x, y, w, h, text, size=16, bold=False, colour=NAVY,
          align=PP_ALIGN.LEFT, spacing=1.0):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = colour
    r.font.name = "Segoe UI"
    p.line_spacing = spacing
    return tb


def bullets(slide, x, y, w, h, items, size=16, space=10):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space)
        r = p.add_run()
        r.text = "• " + it
        r.font.size = Pt(size)
        r.font.color.rgb = NAVY
        r.font.name = "Segoe UI"
    return tb


def header(slide, title, kicker=None):
    y = Inches(0.45)
    if kicker:
        txbox(slide, Inches(0.6), Inches(0.32), Inches(11), Inches(0.3), kicker,
              size=11, colour=TEAL, bold=True)
        y = Inches(0.62)
    txbox(slide, Inches(0.6), y, Inches(12.1), Inches(0.7), title, size=28, bold=True)
    line = slide.shapes.add_connector(1, Inches(0.6), y + Inches(0.78),
                                      Inches(12.73), y + Inches(0.78))
    line.line.color.rgb = TEAL
    line.line.width = Pt(1.2)


def footer(slide, n):
    txbox(slide, Inches(0.6), Inches(7.02), Inches(6), Inches(0.3),
          "BME6145  ·  Wu Zhengqi 60955557", size=9, colour=GREY)
    txbox(slide, Inches(12.2), Inches(7.02), Inches(0.6), Inches(0.3), str(n),
          size=9, colour=GREY, align=PP_ALIGN.RIGHT)


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def metric(slide, x, y, w, big, small, colour=TEAL):
    """A light card with one large number and a caption under it."""
    box = slide.shapes.add_shape(1, x, y, w, Inches(1.3))
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
    box.shadow.inherit = False
    txbox(slide, x + Inches(0.28), y + Inches(0.10), w - Inches(0.4), Inches(0.7),
          big, size=38, bold=True, colour=colour)
    txbox(slide, x + Inches(0.28), y + Inches(0.80), w - Inches(0.4), Inches(0.4),
          small, size=12, colour=GREY)


# ---------------------------------------------------------------- 1
s = prs.slides.add_slide(BLANK)
band = s.shapes.add_shape(1, 0, 0, SW, Inches(0.22))
band.fill.solid(); band.fill.fore_color.rgb = TEAL; band.line.fill.background()
txbox(s, Inches(0.9), Inches(2.0), Inches(11.5), Inches(0.4),
      "BME6145  ·  90-second demo", size=14, colour=TEAL, bold=True)
txbox(s, Inches(0.9), Inches(2.55), Inches(11.5), Inches(1.9),
      "Closed-loop oxygen titration\nwith a nine-rule fuzzy controller",
      size=40, bold=True, spacing=0.95)
txbox(s, Inches(0.9), Inches(4.9), Inches(11.5), Inches(0.5),
      "Code runs live in the video, not just slides", size=19, colour=GREY)
line = s.shapes.add_connector(1, Inches(0.9), Inches(5.55), Inches(6.2), Inches(5.55))
line.line.color.rgb = TEAL; line.line.width = Pt(1.5)
txbox(s, Inches(0.9), Inches(5.7), Inches(6), Inches(0.6),
      "Wu Zhengqi    ·    60955557", size=14, colour=NAVY)
note(s, "0:00  [8 s]  Hello. I am Wu Zhengqi. This project uses fuzzy logic to control oxygen for ICU patients.")

# ---------------------------------------------------------------- 2
s = prs.slides.add_slide(BLANK)
header(s, "Oxygen is still set by hand", "1 · The problem")
bullets(s, Inches(0.62), Inches(1.85), Inches(7.3), Inches(3.6), [
    "Target band in adults: SpO₂ 94–98 %. Below 94 % is hypoxia, above 98 % adds oxygen with no benefit.",
    "A nurse reads the oximeter and turns the blender, more often when the patient is unstable.",
    "A fixed setting cannot follow that. At FiO₂ 0.35 the severe patient sits at 98.7–99 %, above the band, "
    "for the whole run; the mild and moderate patients cross 99 % after 62 s and 88 s.",
], size=15, space=12)
card = s.shapes.add_shape(1, Inches(8.3), Inches(1.85), Inches(4.3), Inches(2.45))
card.fill.solid(); card.fill.fore_color.rgb = LIGHT; card.line.fill.background()
card.shadow.inherit = False
txbox(s, Inches(8.55), Inches(2.05), Inches(3.8), Inches(0.35), "The loop", size=13,
      bold=True, colour=TEAL)
bullets(s, Inches(8.55), Inches(2.5), Inches(3.8), Inches(1.7), [
    "sensor: pulse oximeter, 1 Hz",
    "decision: change in FiO₂",
    "actuator: blender valve",
    "limit: never overshoot",
], size=12, space=6)
for i, (big, small) in enumerate([("94–98 %", "target band for most adults"),
                                 ("0 %", "time in band, fixed FiO₂ 0.35"),
                                 ("20 s", "oxygen transport delay")]):
    metric(s, Inches(0.62) + i * Inches(4.2), Inches(5.15), Inches(3.85), big, small)
note(s, "0:08  [18 s]  Oxygen must stay between 94 and 98 percent. A fixed setting cannot do that. At 0.35 my "
        "patient stays at 99, above the band, all the time.")

# ---------------------------------------------------------------- 3
s = prs.slides.add_slide(BLANK)
header(s, "Two inputs, nine rules, one delayed plant", "2 · Method")
bullets(s, Inches(0.62), Inches(1.75), Inches(6.3), Inches(4.4), [
    "Inputs: e = 96 − SpO₂ and de/dt. Output: change in FiO₂ per second.",
    "Nine rules on a 3 × 3 grid; min for AND, max across rules, centroid for the crisp value. Same steps as "
    "Tutorial 2.",
    "Plant: alveolar gas equation, Hill curve, τ = 25 s, transport delay 20 s.",
    "Three patients differ only in A–a gradient: 10, 30 and 55 mmHg.",
], size=14, space=11)
rt = [["e \\ de/dt", "rising", "steady", "falling"],
      ["need", "big up", "big up", "small up"],
      ["ok", "small up", "hold", "small down"],
      ["excess", "hold", "small down", "big down"]]
tshape = s.shapes.add_table(len(rt), 4, Inches(7.05), Inches(1.95), Inches(5.6), Inches(1.6))
rtbl = tshape.table
rtbl.first_row = True
rtbl.horz_banding = False
for j, w in enumerate([1.7, 1.3, 1.3, 1.3]):
    rtbl.columns[j].width = Inches(w)
for i, row in enumerate(rt):
    for j, val in enumerate(row):
        cell = rtbl.cell(i, j)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if (i == 0 or j == 0) else RGBColor(0xFF, 0xFF, 0xFF)
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(10.5)
        p.font.name = "Segoe UI"
        p.font.bold = (i == 0 or j == 0)
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if (i == 0 or j == 0) else NAVY
        p.alignment = PP_ALIGN.CENTER
txbox(s, Inches(7.05), Inches(3.85), Inches(5.6), Inches(2.0),
      "The rate term is what makes the controller act before the saturation has fallen. "
      "Safety sits outside the rules: FiO₂ clamped to 0.21–1.00, change capped at 0.0015 per second.",
      size=12, colour=GREY)
s.shapes.add_picture(os.path.join(FIG, "fig1_membership.png"), Inches(0.5), Inches(4.55), width=Inches(7.1))
note(s, "0:26  [20 s]  The controller reads two numbers: the gap to 96 percent, and how fast it changes. It uses "
        "nine rules, the same idea as Tutorial 2. The patient model has a 20 second delay, so the controller must "
        "act early.\n\n"
        "0:46  [4 s]  ALT+TAB TO THE TERMINAL. Say: Let me run it.  Then run:  D:\\python\\python.exe demo_2min.py\n"
        "The code runs for 7 seconds. Say nothing while it runs.\n\n"
        "0:57  [14 s]  The green band is our target. For the hard patient, fuzzy stays inside it all the time. "
        "The PID drops to 92 percent. The fixed setting never gets in.")

# ---------------------------------------------------------------- 4
s = prs.slides.add_slide(BLANK)
header(s, "Same loop, three controllers", "3 · Results")
rows = [("patient", "controller", "in band", "peak SpO₂", "Σ|ΔFiO₂|"),
        ("mild", "fuzzy", "100 %", "96.7 %", "0.53"),
        ("", "PID", "100 %", "96.6 %", "2.15"),
        ("", "fixed 0.35", "0 %", "99.5 %", "0"),
        ("moderate", "fuzzy", "100 %", "97.3 %", "0.66"),
        ("", "PID", "99.9 %", "95.8 %", "3.79"),
        ("", "fixed 0.35", "0 %", "99.4 %", "0"),
        ("severe", "fuzzy", "100 %", "97.7 %", "0.67"),
        ("", "PID", "92.0 %", "95.7 %", "3.79"),
        ("", "fixed 0.35", "0 %", "99.0 %", "0")]
ts = s.shapes.add_table(len(rows), 5, Inches(0.55), Inches(1.7), Inches(7.2), Inches(4.6))
tbl = ts.table
tbl.first_row = True
tbl.horz_banding = False
for j, w in enumerate([1.5, 1.7, 1.4, 1.4, 1.3]):
    tbl.columns[j].width = Inches(w)
for row in tbl.rows:
    row.height = Inches(0.40)
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        cell.text = val
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.02)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if i == 0 else (RGBColor(0xFF, 0xFF, 0xFF) if i % 3 else LIGHT)
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(11.5)
        p.font.name = "Segoe UI"
        p.font.bold = (i == 0) or (j == 0 and val != "")
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else NAVY
        p.alignment = PP_ALIGN.CENTER if j > 1 else PP_ALIGN.LEFT
bullets(s, Inches(8.1), Inches(1.8), Inches(4.6), Inches(3.6), [
    "Fuzzy holds the band on all three patients, at a threefold change in plant gain.",
    "The PID loses 8 points of time in band on the severe case.",
    "Fuzzy moves the valve 4 to 6 times less: ratio 4.1, 5.8, 5.6.",
], size=13, space=12)
txbox(s, Inches(0.6), Inches(6.45), Inches(7.2), Inches(0.4),
      "Time in band counted from t = 120 s.", size=9.5, colour=GREY)
note(s, "1:11  [12 s]  ALT+TAB BACK HERE. Three patients, three levels of sickness. Fuzzy holds the band every "
        "time. The PID loses eight points. The valve moves five times more.")

# ---------------------------------------------------------------- 5
s = prs.slides.add_slide(BLANK)
header(s, "Takeaway and links", "4 · Close")
bullets(s, Inches(0.62), Inches(1.9), Inches(7.4), Inches(3.0), [
    "Nine rules, one file of NumPy: the loop closes on a plant with 20 s of delay.",
    "100 % of the measured window in band on three patients; 92 % for a tuned PID.",
    "Everything in this video is reproducible from the repository in one command.",
], size=15, space=12)
box = s.shapes.add_shape(1, Inches(8.3), Inches(1.9), Inches(4.4), Inches(3.1))
box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
box.shadow.inherit = False
txbox(s, Inches(8.55), Inches(2.1), Inches(3.9), Inches(0.35), "Links", size=13, bold=True, colour=TEAL)
txbox(s, Inches(8.55), Inches(2.55), Inches(3.9), Inches(2.3),
      "Demo video\nYouTube:  [ paste link ]\n\nCode\nGitHub:  [ paste link ]\n\nSlides\n[ paste link ]",
      size=12, colour=NAVY, spacing=1.2)
for i, (big, small, col) in enumerate([("100 %", "fuzzy, in band", TEAL),
                                       ("92 %", "tuned PID, severe", ACCENT),
                                       ("0 %", "fixed 0.35, in band", GREY)]):
    metric(s, Inches(0.62) + i * Inches(2.55), Inches(4.55), Inches(2.35), big, small, col)
note(s, "1:23  [7 s]  Nine rules, one file of code. Thank you.\n"
        "1:30  Stop talking, hold the slide for two seconds, then stop the recording.")

prs.save(DST)
print("saved", DST, round(os.path.getsize(DST) / 1024), "KB,", len(prs.slides), "slides")
