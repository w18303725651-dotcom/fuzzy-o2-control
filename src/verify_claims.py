# -*- coding: utf-8 -*-
"""Recompute every number quoted in the slides, with the parameters the report used."""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fuzzy_o2 as F

DU = 0.0015
PIDP = (0.005, 3e-05, 0.0)
TARGET, BAND = F.TARGET, F.BAND


def t94(sim):
    s = sim["spo2"]
    idx = np.argmax(s >= 94.0)
    return sim["t"][idx] if s[idx] >= 94.0 else float("nan")


def full(sim):
    m = F.metrics(sim)
    m["t94"] = t94(sim)
    m["fio2_max"] = float(sim["fio2"].max())
    m["fio2_min"] = float(sim["fio2"].min())
    m["above99"] = float(np.mean(sim["spo2"][sim["t"] >= 120] >= 99.0) * 100)
    m["fio2_final"] = float(sim["fio2"][-1])
    return m


res = {(p.name, c): F.simulate(p, c,
                               ctrl_kwargs={"du_max": DU} if c == "fuzzy" else None,
                               pid_params=PIDP if c == "pid" else None)
       for p in F.PATIENTS for c in ("fuzzy", "pid", "fixed")}

print(f"{'patient':26s}{'ctrl':6s}{'in-band':>8s}{'t94':>7s}{'peak':>7s}{'min':>7s}"
      f"{'>=99%':>8s}{'effort':>8s}{'FiO2max':>9s}{'FiO2end':>9s}")
rows = {}
for (name, c), sim in res.items():
    m = full(sim)
    rows[(name, c)] = m
    print(f"{name:26s}{c:6s}{m['time_in_band']:8.1f}{m['t94']:7.0f}{m['spo2_max']:7.1f}"
          f"{m['spo2_min']:7.1f}{m['above99']:8.1f}{m['effort']:8.2f}"
          f"{m['fio2_max']:9.3f}{m['fio2_final']:9.3f}")

print("\n--- effort ratio PID/fuzzy ---")
for p in F.PATIENTS:
    f = rows[(p.name, "fuzzy")]["effort"]
    d = rows[(p.name, "pid")]["effort"]
    print(f"  {p.name:26s} fuzzy {f:.2f}  pid {d:.2f}  ratio {d / f:.2f}")

print("\n--- claim checks ---")
mx = max(m["fio2_max"] for k, m in rows.items() if k[1] == "fuzzy")
print(f"  max FiO2 over all fuzzy runs        = {mx:.4f}   (slide 10 says never above 0.29)")
for p in F.PATIENTS:
    print(f"  {p.name:26s} fuzzy FiO2 end={rows[(p.name,'fuzzy')]['fio2_final']:.4f} "
          f"max={rows[(p.name,'fuzzy')]['fio2_max']:.4f}")
print()
for p in F.PATIENTS:
    m = rows[(p.name, "fixed")]
    print(f"  fixed {p.name:26s} peak={m['spo2_max']:.1f} min={m['spo2_min']:.1f} "
          f">=99%={m['above99']:.1f}% in-band={m['time_in_band']:.1f}% end={m['spo2_final'] if 'spo2_final' in m else float('nan'):.2f}"
          if "spo2_final" in m else
          f"  fixed {p.name:26s} peak={m['spo2_max']:.1f} min={m['spo2_min']:.1f} "
          f">=99%={m['above99']:.1f}% in-band={m['time_in_band']:.1f}%")
print()
for p in F.PATIENTS:
    s = res[(p.name, "fixed")]["spo2"]
    t = res[(p.name, "fixed")]["t"]
    first = np.argmax(s >= 99.0)
    ok = s[first] >= 99.0
    print(f"  fixed {p.name:26s} first >=99% at {t[first] if ok else -1:.0f} s, "
          f"final SpO2 {s[-1]:.2f}%")

print("\n--- severe fuzzy after disturbance ---")
sim = res[(F.PATIENTS[2].name, "fuzzy")]
mask = sim["t"] >= 900
print(f"  min after t=900 s: {sim['spo2'][mask].min():.2f} %")
