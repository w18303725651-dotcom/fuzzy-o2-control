# -*- coding: utf-8 -*-
"""Two-minute terminal demo for BME6145.

Runs in about ten seconds: a live readout of the closed loop on the severe
patient, an ASCII plot of the three controllers, then the result table.
No matplotlib, no files written, deterministic.
"""
import sys
import time
import os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fuzzy_o2 as F

PATIENT = F.PATIENTS[2]          # severe, A-a 55 mmHg
LIVE_STEP = 60                   # print a readout every 60 s of simulated time
LIVE_DELAY = 0.20                # seconds between readouts


def rule(width=78, ch="-"):
    print(ch * width)


def rule_base():
    """The nine rules, read from the controller object itself."""
    c = F.MamdaniController()
    print("  rule base, straight from MamdaniController.rules")
    rows = [c.rules[i:i + 3] for i in range(0, len(c.rules), 3)]
    for grp in rows:
        cells = [f"{e:6s}+{d:8s} -> {o:10s}" for e, d, o in grp]
        print("    " + " ".join(cells))
    print()


def live_run():
    """One control step at a time, with an updating readout on one line."""
    sim = F.simulate(PATIENT, "fuzzy")
    t, spo2, fio2 = sim["t"], sim["spo2"], sim["fio2"]
    print(f"  patient : {PATIENT.name}")
    print(f"  target  : {F.TARGET:.0f} %  (band {F.BAND[0]:.0f}-{F.BAND[1]:.0f} %)")
    print()
    for k in range(0, len(t), LIVE_STEP):
        flag = "in band" if F.BAND[0] <= spo2[k] <= F.BAND[1] else "outside"
        bar = "#" * int(np.clip((spo2[k] - 78.0) / 1.0, 0, 12))
        print(f"\r  t = {t[k] / 60:4.1f} min   SpO2 = {spo2[k]:5.1f} %   "
              f"FiO2 = {fio2[k]:.3f}   {bar:<12s} {flag}   ", end="", flush=True)
        time.sleep(LIVE_DELAY)
    print()


def ascii_plot(sims, width=60, height=16, lo=80.0, hi=100.0):
    """SpO2 against time for the three controllers, on a character grid."""
    order = [("fixed", "x"), ("pid", "+"), ("fuzzy", "o")]
    canvas = [[" "] * width for _ in range(height)]

    def y_of(v):
        r = int(round((hi - v) / (hi - lo) * (height - 1)))
        return min(max(r, 0), height - 1)

    def put(r, c, ch, only_empty=True):
        if 0 <= r < height and 0 <= c < width and (not only_empty or canvas[r][c] == " "):
            canvas[r][c] = ch

    # reference lines first, so the curves stay on top of them
    for c in range(0, width, 3):
        put(y_of(F.BAND[0]), c, "=")
        put(y_of(F.BAND[1]), c, "=")
    for c in range(1, width, 3):
        put(y_of(F.TARGET), c, ":")

    for key, ch in order:
        spo2 = sims[key]["spo2"]
        for c in range(width):
            k = int(c / (width - 1) * (len(spo2) - 1))
            put(y_of(float(np.clip(spo2[k], lo, hi))), c, ch, only_empty=False)

    print("  SpO2 [%]                              severe patient, 30 min")
    for r in range(height):
        val = hi - r * (hi - lo) / (height - 1)
        label = f"{val:5.0f} |" if r % 3 == 0 else "      |"
        print(f"{label}{''.join(canvas[r])}|")
    print("      +" + "-" * width + "+")
    ticks = "       "
    for i in range(7):
        ticks += f"{i * 5:<9d}"
    print(ticks.rstrip())
    print("       = band 94 / 98      : target 96      o fuzzy   + PID   x fixed 0.35")


def table():
    print(f"  {'patient':10s}{'controller':11s}{'in band':>9s}{'rise':>7s}"
          f"{'peak':>8s}{'effort':>8s}")
    for p in F.PATIENTS:
        short = p.name.split()[0]
        for c in ("fuzzy", "pid", "fixed"):
            m = F.metrics(F.simulate(p, c))
            print(f"  {short:10s}{c:11s}{m['time_in_band']:8.1f}%{m['rise']:6.0f}s"
                  f"{m['spo2_max']:7.1f}%{m['effort']:8.2f}")
        print()


def main():
    t0 = time.perf_counter()
    rule()
    print("  BME6145  closed-loop oxygen titration  |  Mamdani, 9 rules, pure NumPy")
    rule()
    print()
    rule_base()
    live_run()
    print()

    sims = {"fuzzy": F.simulate(PATIENT, "fuzzy"),
            "pid": F.simulate(PATIENT, "pid"),
            "fixed": F.simulate(PATIENT, "fixed")}
    print("  the same loop, three controllers")
    print()
    ascii_plot(sims)
    print()
    rule()
    table()
    rule()
    print(f"  done in {time.perf_counter() - t0:.1f} s   "
          f"du_max = {F.DU_MAX}   PID gains = {F.PID_GAINS}")


if __name__ == "__main__":
    main()
