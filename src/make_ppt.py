# -*- coding: utf-8 -*-
"""Build the BME6145 project PPT (10 slides)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

OUT = r"D:\bme\11-作业\BME6145\Project-FuzzyO2"
FIG = os.path.join(OUT, "figures")
DST = os.path.join(OUT, "BME6145_Fuzzy_O2_Project.pptx")

NAVY = RGBColor(0x1F, 0x2A, 0x37)
TEAL = RGBColor(0x1F, 0x6F, 0x8B)
GREY = RGBColor(0x5B, 0x66, 0x73)
LIGHT = RGBColor(0xF1, 0xF4, 0xF7)
ACCENT = RGBColor(0xC0, 0x50, 0x4D)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

SW, SH = prs.slide_width, prs.slide_height


def txbox(slide, x, y, w, h, text, size=16, bold=False, colour=NAVY, align=PP_ALIGN.LEFT,
          font="Segoe UI", spacing=1.0):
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
    r.font.name = font
    tf.paragraphs[0].line_spacing = spacing
    return tb


def bullets(slide, x, y, w, h, items, size=16, space=10):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        lvl = 0
        txt = it
        if isinstance(it, tuple):
            txt, lvl = it
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = lvl
        p.space_after = Pt(space)
        r = p.add_run()
        r.text = ("• " if lvl == 0 else "– ") + txt
        r.font.size = Pt(size if lvl == 0 else size - 1.5)
        r.font.color.rgb = NAVY if lvl == 0 else GREY
        r.font.name = "Segoe UI"
    return tb


def header(slide, title, kicker=None):
    if kicker:
        txbox(slide, Inches(0.6), Inches(0.32), Inches(11), Inches(0.3), kicker,
              size=11, colour=TEAL, bold=True)
        y = Inches(0.62)
    else:
        y = Inches(0.45)
    txbox(slide, Inches(0.6), y, Inches(12.1), Inches(0.7), title, size=28, bold=True)
    line = slide.shapes.add_connector(1, Inches(0.6), y + Inches(0.78), Inches(12.73), y + Inches(0.78))
    line.line.color.rgb = TEAL
    line.line.width = Pt(1.2)


def footer(slide, n):
    txbox(slide, Inches(0.6), Inches(7.02), Inches(6), Inches(0.3),
          "BME6145 Applied AI  ·  Wu Zhengqi 60955557", size=9, colour=GREY)
    txbox(slide, Inches(12.2), Inches(7.02), Inches(0.6), Inches(0.3), str(n),
          size=9, colour=GREY, align=PP_ALIGN.RIGHT)


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ---------------------------------------------------------------- 1 title
s = prs.slides.add_slide(BLANK)
band = s.shapes.add_shape(1, 0, 0, SW, Inches(0.22))
band.fill.solid(); band.fill.fore_color.rgb = TEAL; band.line.fill.background()
txbox(s, Inches(0.9), Inches(2.05), Inches(11.5), Inches(0.4),
      "BME6145  ·  Applied AI in Biomedical and Healthcare Applications", size=14, colour=TEAL, bold=True)
txbox(s, Inches(0.9), Inches(2.65), Inches(11.5), Inches(1.9),
      "Closed-loop oxygen titration with a Mamdani fuzzy controller", size=40, bold=True, spacing=0.95)
txbox(s, Inches(0.9), Inches(4.55), Inches(11.5), Inches(0.5),
      "Automating the inspired oxygen fraction (FiO₂) in ICU oxygen therapy", size=19, colour=GREY)
line = s.shapes.add_connector(1, Inches(0.9), Inches(5.35), Inches(6.2), Inches(5.35))
line.line.color.rgb = TEAL; line.line.width = Pt(1.5)
txbox(s, Inches(0.9), Inches(5.5), Inches(6), Inches(0.9),
      "Wu Zhengqi    ·    60955557    ·    December 2026", size=14, colour=NAVY)
note(s, "Good morning. This project asks a narrow question: can a fuzzy controller do the job that an ICU nurse does "
        "by hand, keeping oxygen saturation inside its target band while using as little extra oxygen as possible?")

# ---------------------------------------------------------------- 2 background
s = prs.slides.add_slide(BLANK)
header(s, "Background: oxygen is set by hand", "1 · Problem statement")
bullets(s, Inches(0.62), Inches(1.75), Inches(6.6), Inches(4.6), [
    "Target band for most adults is SpO₂ 94–98 %. Below 94 % is hypoxia, above 98 % adds oxygen with no benefit [3].",
    "In practice a nurse reads the oximeter and turns the blender by hand, more often when the patient is unstable.",
    "The safe habit is to over-deliver oxygen. With a fixed FiO₂ of 0.35 our mild and moderate patients cross 99 % "
    "after 62 s and 88 s and stay there; the severe patient climbs to 98.7–99 % and stays just above the band. "
    "From two minutes on, none of the three is ever inside 94–98 %.",
    "Consequence: unnecessary oxygen exposure and no record of why a level was chosen.",
], size=15.5)
card = s.shapes.add_shape(1, Inches(7.55), Inches(1.75), Inches(5.1), Inches(3.15))
card.fill.solid(); card.fill.fore_color.rgb = LIGHT; card.line.fill.background()
txbox(s, Inches(7.85), Inches(1.95), Inches(4.5), Inches(0.4), "The loop to automate", size=14, bold=True, colour=TEAL)
bullets(s, Inches(7.85), Inches(2.45), Inches(4.5), Inches(3.4), [
    "sensor: finger pulse oximeter, 1 Hz",
    "decision: how much to change FiO₂",
    "actuator: air/oxygen blender valve",
    "constraint: never overshoot into hyperoxia",
], size=13, space=8)
note(s, "Two numbers drive this project. The first is the target band, 94 to 98 percent. The second is how often the "
        "knob is actually turned. A fixed setting cannot serve both a resting and a deteriorating patient.")

# ---------------------------------------------------------------- 3 literature
s = prs.slides.add_slide(BLANK)
header(s, "What exists, and what is missing", "2 · Literature survey")
bullets(s, Inches(0.62), Inches(1.75), Inches(12.0), Inches(4.9), [
    "Fuzzy reasoning has been used to predict a suitable FiO₂ from saturation and heart rate [1]. That model is "
    "offline: it advises a number, and a human still closes the loop.",
    "Closed-loop oxygen control has been trialled in preterm infants with dedicated hardware, and reduced time "
    "outside the target range [2]. The controller is proprietary and tied to one ventilator.",
    "Clinical guidance fixes the target band but not the control law [3], so every hospital invents its own rule.",
    "Course basis: Tutorial 2 builds a Mamdani system (temperature → fan speed) with min inference and centroid "
    "defuzzification [4]. The same machinery transfers to a gas-exchange plant.",
    "Gap: no open, reproducible fuzzy controller has been benchmarked across patient severities, with the transport "
    "delay of the oxygen path included in the test.",
], size=15)
reftb = s.shapes.add_textbox(Inches(0.62), Inches(4.95), Inches(12.0), Inches(1.85))
rft = reftb.text_frame
rft.word_wrap = True
for j, line in enumerate([
    "[1] S. Radhakrishnan, S. G. Nair, J. Isaac, Analysis of parameters affecting blood oxygen saturation and "
    "modeling of fuzzy logic system for inspired oxygen prediction, Comput. Methods Programs Biomed., "
    "vol. 176, pp. 43–49, 2019, doi:10.1016/j.cmpb.2019.04.014.",
    "[2] T. M. R. Schouten et al., Prolonged use of closed-loop inspired oxygen support in preterm infants: "
    "a randomised controlled trial, Arch. Dis. Child. Fetal Neonatal Ed., vol. 109, no. 2, pp. 221–226, 2024, "
    "doi:10.1136/archdischild-2023-325831.",
    "[3] B. R. O'Driscoll, L. S. Howard, J. Earis, V. Mak, BTS guideline for oxygen use in adults in healthcare "
    "and emergency settings, Thorax, vol. 72, suppl. 1, pp. ii1–ii90, 2017, doi:10.1136/thoraxjnl-2016-209729.",
    "[4] BME6145 Tutorial 2, scikit-fuzzy (Mamdani, centroid defuzzification).",
]):
    par = rft.paragraphs[0] if j == 0 else rft.add_paragraph()
    par.space_after = Pt(1)
    run = par.add_run()
    run.text = line
    run.font.size = Pt(8.5)
    run.font.name = "Segoe UI"
    run.font.color.rgb = GREY
note(s, "The gap is not that nobody has tried closed loop oxygen. It is that the published controllers are not "
        "comparable: different hardware, different patients, and almost never a delay in the loop.")

# ---------------------------------------------------------------- 4 system design
s = prs.slides.add_slide(BLANK)
header(s, "System design", "3 · Idea and architecture")

boxes = [("Patient", "gas exchange\nA–a 10–55 mmHg", 0.75),
         ("Pulse oximeter", "SpO₂, 1 Hz\nnoise σ 0.4 %", 2.95),
         ("Fuzzy controller", "Mamdani, 2 in / 1 out\n9 rules", 5.15),
         ("Blender valve", "FiO₂ 0.21–1.00\nrate ≤ 0.0015 /s", 7.35),
         ("Alarm", "SpO₂ < 90 % for 20 s\n(not simulated)", 9.55)]
for title, sub, x in boxes:
    b = s.shapes.add_shape(1, Inches(0.45 + x), Inches(2.55), Inches(1.95), Inches(1.15))
    b.fill.solid(); b.fill.fore_color.rgb = LIGHT
    b.line.color.rgb = TEAL; b.line.width = Pt(1)
    tf = b.text_frame; tf.word_wrap = True
    tf.margin_top = Inches(0.08)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = title; r.font.size = Pt(12.5); r.font.bold = True
    r.font.color.rgb = NAVY; r.font.name = "Segoe UI"
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = sub; r2.font.size = Pt(9.5); r2.font.color.rgb = GREY
    r2.font.name = "Segoe UI"

from lxml import etree
from pptx.oxml.ns import qn


def arrow(conn, width=1.5):
    conn.line.color.rgb = TEAL
    conn.line.width = Pt(width)
    ln = conn.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")


# signal path: patient -> oximeter -> controller -> valve
for x0, x1 in ((3.18, 3.38), (5.38, 5.58), (7.58, 7.78), (9.78, 9.98)):
    arrow(s.shapes.add_connector(1, Inches(x0), Inches(3.13), Inches(x1), Inches(3.13)))
# feedback path: valve outlet -> back to the patient
def plain(conn, width=1.5):
    conn.line.color.rgb = TEAL
    conn.line.width = Pt(width)


plain(s.shapes.add_connector(1, Inches(8.78), Inches(3.72), Inches(8.78), Inches(4.32)))
plain(s.shapes.add_connector(1, Inches(2.18), Inches(4.32), Inches(8.78), Inches(4.32)))
arrow(s.shapes.add_connector(1, Inches(2.18), Inches(4.32), Inches(2.18), Inches(3.72)))
txbox(s, Inches(4.3), Inches(4.38), Inches(3.4), Inches(0.3), "feedback: closed loop, 1 Hz",
      size=10, colour=GREY, align=PP_ALIGN.CENTER)

bullets(s, Inches(0.62), Inches(5.15), Inches(12.0), Inches(1.8), [
    "Mamdani rather than a neural network: every decision can be read off nine rules, which matters when the output "
    "changes a patient's oxygen.",
    "Two inputs only: the error to target and its rate. The rate term is what makes the controller act before the "
    "saturation has already fallen.",
    "Safety is enforced outside the controller: FiO₂ clamped to 0.21–1.00 and the commanded change limited to "
    "0.0015 per second, so no rule can slam the valve.",
], size=14, space=6)
note(s, "The controller is deliberately small. Interpretability was the design goal, because a clinician has to sign "
        "off on what it does.")

# ---------------------------------------------------------------- 5 theory I
s = prs.slides.add_slide(BLANK)
header(s, "Fuzzy model: sets, rules, inference", "4 · Theory and methodology")
s.shapes.add_picture(os.path.join(FIG, "fig1_membership.png"), Inches(1.25), Inches(1.55), width=Inches(10.9))
bullets(s, Inches(0.62), Inches(4.52), Inches(12.0), Inches(0.9), [
    "Inputs: e = 96 − SpO₂ (%), de/dt (%/s).   Output: ΔFiO₂ per second, universe ±0.0015.",
    "Nine rules on a 3 × 3 grid; inference is min for AND, max across rules, centroid for the crisp value [4].",
], size=13.5, space=4)

# --- rule matrix ---------------------------------------------------------
rt = [["e  \\  de/dt", "rising", "steady", "falling"],
      ["need", "big up", "big up", "small up"],
      ["ok", "small up", "hold", "small down"],
      ["excess", "hold", "small down", "big down"]]
tshape = s.shapes.add_table(len(rt), 4, Inches(0.62), Inches(5.28), Inches(6.1), Inches(1.45))
rtbl = tshape.table
rtbl.first_row = True
rtbl.horz_banding = False
for j, w in enumerate([1.75, 1.45, 1.45, 1.45]):
    rtbl.columns[j].width = Inches(w)
for i, row in enumerate(rt):
    for j, val in enumerate(row):
        cell = rtbl.cell(i, j)
        cell.text = val
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if (i == 0 or j == 0) else RGBColor(0xFF, 0xFF, 0xFF)
        pp = cell.text_frame.paragraphs[0]
        pp.font.size = Pt(10.5)
        pp.font.name = "Segoe UI"
        pp.font.bold = (i == 0 or j == 0)
        pp.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if (i == 0 or j == 0) else NAVY
        pp.alignment = PP_ALIGN.CENTER
txbox(s, Inches(7.15), Inches(5.28), Inches(5.4), Inches(1.5),
      "The rule base is the whole controller. A row asks how far the saturation is from target, "
      "a column asks which way it is moving. Nothing else is tuned except the width of the sets "
      "and the scale of the output universe.",
      size=12, colour=GREY)

note(s, "Note the asymmetry: the 'ok' set is narrow, plus or minus 1.5 percent, so the controller stops pushing as "
        "soon as the saturation is close to target. A wide dead band was the first version and it sat outside the band.")

# ---------------------------------------------------------------- 6 theory II
s = prs.slides.add_slide(BLANK)
header(s, "Plant model, benchmark setup and the control surface", "5 · Theory and methodology")
bullets(s, Inches(0.62), Inches(1.72), Inches(6.4), Inches(4.9), [
    "Alveolar gas equation: PₐO₂ = FiO₂ × (760 − 47) − 40/0.8, minus the A–a gradient.",
    "Hill curve: SpO₂ = 100 P^2.7/(P^2.7 + 26^2.7), with P the arterial oxygen pressure.",
    "Dynamics: first-order lag, τ = 25 s, plus a transport delay of 20 s. The delay is what makes this a control "
    "problem rather than a lookup.",
    "Three virtual patients (A–a 10, 30, 55 mmHg). At 15 min the gradient rises by 15 mmHg for all three, standing "
    "in for secretions or atelectasis.",
    "Baselines: fixed FiO₂ = 0.35, and a PID with conditional-integration anti-windup. The PID was tuned on the "
    "same three scenarios as the fuzzy controller; 0.35 is a common starting setting for the fixed baseline.",
], size=13.5, space=8)
s.shapes.add_picture(os.path.join(FIG, "fig2_surface.png"), Inches(7.25), Inches(1.62), width=Inches(5.5))
txbox(s, Inches(7.3), Inches(5.92), Inches(5.4), Inches(0.95),
      "The surface crosses zero at e = 0, so there is no offset and no integrator to wind up, and it rises with "
      "the error. Above target with the error still rising, the output is zero: the controller waits instead of "
      "pulling oxygen away.", size=10.5, colour=GREY)
note(s, "The plant is deliberately simple. Every constant is either a textbook value or a stated assumption, and the "
        "whole simulation is 60 lines of NumPy you can rerun.")

# ---------------------------------------------------------------- 7 results I
s = prs.slides.add_slide(BLANK)
header(s, "Results: tracking and disturbance rejection", "6 · Results and performance")
s.shapes.add_picture(os.path.join(FIG, "fig3_tracking.png"), Inches(0.55), Inches(1.65), width=Inches(8.4))
bullets(s, Inches(9.2), Inches(1.75), Inches(3.7), Inches(4.8), [
    "Severe patient, 30 min, one disturbance at 15 min.",
    "Fuzzy reaches 94 % in 91 s and settles at 96 %.",
    "PID needs 224 s and settles at 95.7 %, still inside the band but slow.",
    "Fixed 0.35 crosses the band during its first two minutes and then sits above it: 0 % of the measured window "
    "is inside 94–98 %.",
    "After the disturbance the fuzzy loop dips to 94.1 % and returns inside the band.",
], size=12.5, space=9)
note(s, "This is the slide to spend time on. Point at the dip at fifteen minutes: the fuzzy controller is already "
        "increasing oxygen before the saturation reaches the lower edge, because the rate term is positive.")

# ---------------------------------------------------------------- 8 results II
s = prs.slides.add_slide(BLANK)
header(s, "Results: three patients, three controllers", "7 · Results and performance")

rows = [("patient", "controller", "in band", "rise", "peak SpO₂", "Σ|ΔFiO₂|"),
        ("mild", "fuzzy", "100 %", "0 s", "96.7 %", "0.53"),
        ("", "PID", "100 %", "0 s", "96.6 %", "2.15"),
        ("", "fixed 0.35", "0 %", "0 s", "99.5 %", "0"),
        ("moderate", "fuzzy", "100 %", "34 s", "97.3 %", "0.66"),
        ("", "PID", "99.9 %", "29 s", "95.8 %", "3.79"),
        ("", "fixed 0.35", "0 %", "23 s", "99.4 %", "0"),
        ("severe", "fuzzy", "100 %", "91 s", "97.7 %", "0.67"),
        ("", "PID", "92.0 %", "224 s", "95.7 %", "3.79"),
        ("", "fixed 0.35", "0 %", "51 s", "99.0 %", "0")]
tbl_shape = s.shapes.add_table(len(rows), 6, Inches(0.5), Inches(1.7), Inches(7.5), Inches(4.55))
tbl = tbl_shape.table
tbl.first_row = True
tbl.horz_banding = False
widths = [1.35, 1.5, 1.1, 0.95, 1.35, 1.25]
for j, w in enumerate(widths):
    tbl.columns[j].width = Inches(w)
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        cell = tbl.cell(i, j)
        cell.text = val
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if i == 0 else (RGBColor(0xFF, 0xFF, 0xFF) if i % 3 else LIGHT)
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(12)
        p.font.name = "Segoe UI"
        p.font.bold = (i == 0) or (j == 0 and val != "")
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else NAVY
        p.alignment = PP_ALIGN.CENTER if j > 1 else PP_ALIGN.LEFT
s.shapes.add_picture(os.path.join(FIG, "fig5_metrics.png"), Inches(8.35), Inches(1.72), width=Inches(4.55))
txbox(s, Inches(8.35), Inches(6.55), Inches(4.5), Inches(0.3),
      "navy: fuzzy   ·   red: PID   ·   grey: fixed FiO₂ 0.35\ntop: time in band   ·   bottom: actuator travel", size=9, colour=GREY)
txbox(s, Inches(0.6), Inches(6.25), Inches(7.3), Inches(0.7),
      "Time in band counted from t = 120 s; rise time is the first moment SpO₂ reaches 94 %.", size=9.5, colour=GREY)
note(s, "Read the last column first. The fuzzy controller holds the band in all three patients while moving the valve "
        "four to six times less than the PID. The PID is not badly tuned: it is a fixed-gain controller on a plant "
        "whose gain changes by a factor of three between patients.")

# ---------------------------------------------------------------- 9 impact
s = prs.slides.add_slide(BLANK)
header(s, "What this buys, and what it does not", "8 · Core impact and limitations")
txbox(s, Inches(0.62), Inches(1.72), Inches(5.9), Inches(0.4), "Impact", size=15, bold=True, colour=TEAL)
bullets(s, Inches(0.62), Inches(2.15), Inches(5.9), Inches(3.2), [
    "Removes hyperoxia in the simulation: peak SpO₂ 97.7 % on the severe patient against 99.0 % for the same "
    "patient on a fixed setting, and 96.7 % against 99.5 % on the mild one.",
    "Settles at the smallest FiO₂ that holds the target: 0.22, 0.25 and 0.29 for the three patients, so oxygen "
    "is not wasted.",
    "Four to six times less actuator movement than PID: longer valve life, fewer alarms.",
    "Nine rules can be audited by a clinician, and the same rule set worked for all three patients.",
], size=13.5, space=8)
txbox(s, Inches(6.95), Inches(1.72), Inches(5.9), Inches(0.4), "Limitations", size=15, bold=True, colour=ACCENT)
bullets(s, Inches(6.95), Inches(2.15), Inches(5.9), Inches(3.2), [
    "The patient is a two-parameter model, not a patient: no CO₂ retention, no perfusion, no ventilation mode.",
    "The oximeter delay is fixed at 20 s; real delay changes with site and perfusion.",
    "The PID was tuned on the same three scenarios, so no hold-out validation has been done.",
    "No clinical data and no ethics approval: the next step is retrospective ICU waveforms, not a trial.",
], size=13.5, space=8)
txbox(s, Inches(0.62), Inches(5.55), Inches(12.1), Inches(1.1),
      "The honest claim: a nine-rule fuzzy controller, built from a course tutorial, keeps oxygen saturation in its "
      "target band across a threefold change in plant gain while moving the actuator far less than a tuned PID. "
      "Whether that survives contact with real ICU data is a separate question.",
      size=13, colour=NAVY)
note(s, "Do not oversell it. The value is the benchmark design as much as the controller.")

# ---------------------------------------------------------------- 10 conclusion
s = prs.slides.add_slide(BLANK)
header(s, "Conclusion and links", "9 · Conclusion")
bullets(s, Inches(0.62), Inches(1.75), Inches(7.2), Inches(3.4), [
    "A Mamdani controller with two inputs and nine rules closes the oxygen loop on a delayed plant model.",
    "Time in the 94–98 % band: 100 % for mild, moderate and severe patients; the tuned PID loses 8 % in band on "
    "the severe case.",
    "Control effort falls by 4–6 ×, and the resting FiO₂ settles below 0.29 on every patient.",
    "Next: replay ICU waveforms, then add CO₂ as a second output to be controlled.",
], size=14.5, space=9)

box = s.shapes.add_shape(1, Inches(8.15), Inches(1.75), Inches(4.55), Inches(3.15))
box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.fill.background()
txbox(s, Inches(8.4), Inches(1.95), Inches(4.0), Inches(0.35), "Links", size=13, bold=True, colour=TEAL)
txbox(s, Inches(8.4), Inches(2.4), Inches(4.1), Inches(2.4),
      "Demo video (90 s)\nYouTube:  [ paste link ]\n\nCode and figures\ngithub.com/[ user ]/fuzzy-o2-control\n\n"
      "These slides\n[ paste link ]",
      size=12, colour=NAVY, spacing=1.2)
txbox(s, Inches(0.62), Inches(5.9), Inches(12.1), Inches(0.8),
      "Figures were produced by the submitted scripts (make_figures.py); the numbers on slide 8 come from "
      "fuzzy_o2.py run at its defaults (du_max 0.0015, PID 0.005 / 3e-5 / 0).", size=11, colour=GREY)
note(s, "Close on the number: 100 percent in band against 92 for the PID on the severe case, with less than a fifth "
        "of the actuator movement.")

prs.save(DST)
print("saved", DST, round(os.path.getsize(DST) / 1024), "KB,", len(prs.slides), "slides")








