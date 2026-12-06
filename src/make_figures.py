# -*- coding: utf-8 -*-
"""Figures and demo animation for the BME6145 fuzzy-oxygen project."""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, r"D:\bme\11-作业\BME6145\Project-FuzzyO2\src")
import fuzzy_o2 as F

OUT = r"D:\bme\11-作业\BME6145\Project-FuzzyO2\figures"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 130})

DU = F.DU_MAX          # single source of truth: fuzzy_o2.py
CTRL = {"du_max": DU}
PIDP = F.PID_GAINS

res = {(p.name, c): (F.simulate(p, c, ctrl_kwargs=CTRL if c == "fuzzy" else None,
                               pid_params=PIDP if c == "pid" else None))
       for p in F.PATIENTS for c in ("fuzzy", "pid", "fixed")}

# ---------------------------------------------------------------- 1 membership
c = F.MamdaniController(du_max=DU)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.5))
for name, mf in c.e_mf.items():
    ax[0].plot(c.e_u, mf, lw=1.8, label=name)
ax[0].set_title("error  $e = 96 - \\mathrm{SpO_2}$  [%]", fontsize=10)

for name, mf in c.de_mf.items():
    ax[1].plot(c.de_u, mf, lw=1.8, label=name)
ax[1].set_title("error rate  $de/dt$  [%/s]", fontsize=10)

for name, mf in c.du_mf.items():
    ax[2].plot(c.du_u * 1000, mf, lw=1.8, label=name.replace("_", " "))
ax[2].set_title("output  $\\Delta$FiO$_2$  [10$^{-3}$]", fontsize=10)

for i, a in enumerate(ax):
    a.grid(alpha=.25)
    a.set_ylabel("membership" if i == 0 else "")
    a.set_ylim(0, 1.15)
ax[0].legend(fontsize=7.5, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16))
ax[1].legend(fontsize=7.5, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16))
ax[2].legend(fontsize=7, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.16),
             labels=["big down", "small down", "hold", "small up", "big up"], handles=ax[2].get_lines())
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig1_membership.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------- 2 surface
E, D, Z = c.surface()
# Z[i, j] = f(E[i], D[j]); pcolormesh and contour want C shaped (len(D), len(E))
fig, ax = plt.subplots(figsize=(6.4, 4.6))
cs = ax.pcolormesh(E, D, (Z * 1000).T, shading="gouraud", cmap="RdBu_r",
                   vmin=-1.3, vmax=1.3)
ax.contour(E, D, (Z * 1000).T, levels=[1e-6], colors="k", linewidths=0.9)
ax.set_xlabel("error $e$  [%]")
ax.set_ylabel("$de/dt$  [%/s]")
ax.set_title("control surface  $\\Delta$FiO$_2$  [10$^{-3}$ per second]", fontsize=10)
fig.colorbar(cs, ax=ax, label="$\\Delta$FiO$_2$")
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig2_surface.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------- 3 tracking
p_sev = F.PATIENTS[2]
fig, ax = plt.subplots(2, 1, figsize=(9.2, 6.0), sharex=True,
                       gridspec_kw={"height_ratios": [2, 1]})
styles = {"fuzzy": ("#1f4e79", "fuzzy controller", 2.0),
          "pid": ("#c0504d", "PID baseline", 1.4),
          "fixed": ("#7f7f7f", "fixed FiO$_2$ = 0.35", 1.2)}
for k, (col, lab, lw) in styles.items():
    s = res[(p_sev.name, k)]
    ax[0].plot(s["t"] / 60, s["spo2"], color=col, lw=lw, label=lab)
    ax[1].plot(s["t"] / 60, s["fio2"], color=col, lw=lw)
ax[0].axhspan(*F.BAND, color="#4caf50", alpha=0.10)
ax[0].axhline(F.TARGET, color="k", ls=":", lw=1)
ax[0].axvline(15, color="#e6a817", ls="--", lw=1)
ax[0].text(15.3, 90.5, "secretions:\nA-a +15 mmHg", fontsize=8.5, color="#a8760f", va="bottom")
ax[0].set_ylabel("SpO$_2$  [%]")
ax[0].set_ylim(78, 101)
ax[0].legend(fontsize=9, frameon=False, loc="lower right")
ax[1].set_ylabel("FiO$_2$  [-]")
ax[1].set_xlabel("time  [min]")
ax[1].set_ylim(0.18, 0.62)
ax[1].axvline(15, color="#e6a817", ls="--", lw=1)
for a in ax:
    a.grid(alpha=.25)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig3_tracking.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------- 4 patients
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.0))
cols = ["#1f77b4", "#e6a817", "#c0504d"]
for col, p in zip(cols, F.PATIENTS):
    s = res[(p.name, "fuzzy")]
    ax[0].plot(s["t"] / 60, s["spo2"], color=col, lw=1.8, label=p.name)
    ax[1].plot(s["t"] / 60, s["fio2"], color=col, lw=1.8)
ax[0].axhspan(*F.BAND, color="#4caf50", alpha=0.10)
ax[0].set_xlabel("time  [min]"); ax[0].set_ylabel("SpO$_2$  [%]")
ax[0].set_ylim(78, 101); ax[0].legend(fontsize=8.5, frameon=False, loc="lower right")
ax[1].set_xlabel("time  [min]"); ax[1].set_ylabel("FiO$_2$  [-]")
ax[0].grid(alpha=.25); ax[1].grid(alpha=.25)
ax[0].set_title("one controller, three patients", fontsize=10)
ax[1].set_title("oxygen delivered", fontsize=10)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig4_patients.png"), bbox_inches="tight")
plt.close()

# ---------------------------------------------------------------- 5 metrics
names = ["mild", "moderate", "severe"]
band = {k: [] for k in styles}
effort = {k: [] for k in styles}
for k in styles:
    for p in F.PATIENTS:
        m = F.metrics(res[(p.name, k)])
        band[k].append(m["time_in_band"])
        effort[k].append(m["effort"])

fig, ax = plt.subplots(2, 1, figsize=(5.2, 5.6))
x = np.arange(3); w = 0.26
for i, (k, (col, lab, _)) in enumerate(styles.items()):
    ax[0].bar(x + (i - 1) * w, band[k], w, color=col, label=lab)
    ax[1].bar(x + (i - 1) * w, effort[k], w, color=col, label=lab)
ax[0].set_xticks(x); ax[0].set_xticklabels(names); ax[0].set_ylabel("time in band  [%]")
ax[0].set_ylim(0, 108); ax[0].axhline(100, color="k", lw=.6, ls=":")
ax[1].set_xticks(x); ax[1].set_xticklabels(names); ax[1].set_ylabel("control effort  $\\Sigma|\\Delta$FiO$_2|$")

for i, k in enumerate(styles):
    for j, v in enumerate(band[k]):
        ax[0].text(j + (i - 1) * w, v + 2, f"{v:.0f}", ha="center", fontsize=7.5)
plt.tight_layout()
plt.savefig(os.path.join(OUT, "fig5_metrics.png"), bbox_inches="tight")
plt.close()

print("figures written to", OUT)
for f in sorted(os.listdir(OUT)):
    print("  ", f, round(os.path.getsize(os.path.join(OUT, f)) / 1024), "KB")
