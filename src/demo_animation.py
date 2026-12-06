# -*- coding: utf-8 -*-
"""Render the closed-loop demo animation (mp4) used in the recorded presentation."""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.animation as anim

sys.path.insert(0, r"D:\bme\11-作业\BME6145\Project-FuzzyO2\src")
import fuzzy_o2 as F

OUT = r"D:\bme\11-作业\BME6145\Project-FuzzyO2"
MP4 = os.path.join(OUT, "demo_fuzzy_o2.mp4")

matplotlib.rcParams["animation.ffmpeg_path"] = r"C:\Users\lenovo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"

p = F.PATIENTS[2]
sim = F.simulate(p, "fuzzy", ctrl_kwargs={"du_max": 0.0015})
t, spo2, fio2 = sim["t"] / 60.0, sim["spo2"], sim["fio2"]

step = 6                     # one frame every 6 s of simulated time -> 300 frames
frames = list(range(0, len(t), step))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.2), sharex=True,
                               gridspec_kw={"height_ratios": [2.1, 1]},
                               facecolor="white")
ax1.axhspan(*F.BAND, color="#4caf50", alpha=0.10, zorder=0)
ax1.axhline(F.TARGET, color="k", ls=":", lw=1, zorder=1)
ax1.set_ylim(78, 102)
ax1.set_ylabel("SpO$_2$  [%]", fontsize=13)
ax1.grid(alpha=0.25)
line1, = ax1.plot([], [], color="#1f4e79", lw=2.4)
dot1, = ax1.plot([], [], "o", color="#1f4e79", ms=9)

ax2.set_ylim(0.18, 0.55)
ax2.set_ylabel("FiO$_2$  [-]", fontsize=13)
ax2.set_xlabel("time  [min]", fontsize=13)
ax2.grid(alpha=0.25)
line2, = ax2.plot([], [], color="#c0504d", lw=2.0)
dot2, = ax2.plot([], [], "o", color="#c0504d", ms=8)

ax1.set_xlim(0, t[-1])
title = ax1.set_title("", fontsize=15, loc="left")
ax1.axvline(15, color="#e6a817", ls="--", lw=1.2)
ax1.text(15.2, 79.2, "A-a +15 mmHg", fontsize=9.5, color="#a8760f")
plt.tight_layout()


def update(i):
    k = frames[i]
    line1.set_data(t[:k + 1], spo2[:k + 1])
    line2.set_data(t[:k + 1], fio2[:k + 1])
    dot1.set_data([t[k]], [spo2[k]])
    dot2.set_data([t[k]], [fio2[k]])
    title.set_text(f"t = {t[k]:4.1f} min     SpO2 = {spo2[k]:5.1f} %     FiO2 = {fio2[k]:.3f}"
                   + ("     (in band)" if F.BAND[0] <= spo2[k] <= F.BAND[1] else ""))
    return line1, line2, dot1, dot2, title


ani = anim.FuncAnimation(fig, update, frames=len(frames), interval=1000 / 25, blit=False)
writer = anim.FFMpegWriter(fps=25, bitrate=2400, metadata={"title": "fuzzy oxygen control demo"})
ani.save(MP4, writer=writer, dpi=110)
plt.close(fig)
print("saved", MP4, round(os.path.getsize(MP4) / 1024 / 1024, 2), "MB")
