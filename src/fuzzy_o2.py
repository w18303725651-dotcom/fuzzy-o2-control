"""
fuzzy_o2.py -- Closed-loop oxygen titration (FiO2 control) for a simulated ICU patient.

Plant      : alveolar gas exchange + Hill dissociation curve + first-order lag + transport delay
Controller : Mamdani fuzzy system (min inference, centroid defuzzification) in plain NumPy
Baselines  : fixed FiO2, and a PI(D) controller on the same plant

The fuzzy inference reproduces the steps of Tutorial 2 (temperature -> fan speed)
without the scikit-fuzzy dependency, so the code runs on any machine with NumPy.

Usage
-----
    python fuzzy_o2.py                # print the performance table
    python fuzzy_o2.py --plot         # ... and draw the tracking curves
"""
from __future__ import annotations

import argparse
import numpy as np

# ----------------------------------------------------------------------------
# 1. Plant
# ----------------------------------------------------------------------------
PATM, PH2O, PACO2, RQ = 760.0, 47.0, 40.0, 0.8     # mmHg / -
P50, HILL_N = 26.0, 2.7                            # mmHg / -
TAU, DELAY = 25.0, 20.0                            # s
TARGET, BAND = 96.0, (94.0, 98.0)                  # % SpO2
DU_MAX, PID_GAINS = 0.0015, (0.005, 3e-05, 0.0)    # reported configuration (slides / figures)


def pao2_from_fio2(fio2, aa_gradient):
    """Alveolar gas equation minus the A-a gradient [mmHg]."""
    palv = fio2 * (PATM - PH2O) - PACO2 / RQ
    return np.maximum(palv - aa_gradient, 1.0)


def spo2_from_pao2(pao2):
    """Hill equation for the oxyhaemoglobin dissociation curve [%]."""
    p = np.maximum(pao2, 1.0) ** HILL_N
    return 100.0 * p / (p + P50 ** HILL_N)


class Patient:
    """A virtual patient: baseline A-a gradient plus step disturbances."""

    def __init__(self, name, aa_gradient, disturbance=None):
        self.name = name
        self.aa = aa_gradient
        self.disturbance = disturbance or {}

    def gradient_at(self, t):
        g = self.aa
        for start, extra in self.disturbance.items():
            if t >= start:
                g += extra
        return g

    def steady_spo2(self, fio2, t=0.0):
        return spo2_from_pao2(pao2_from_fio2(fio2, self.gradient_at(t)))


PATIENTS = [
    Patient("mild (A-a 10 mmHg)", 10.0, {900: 15.0}),
    Patient("moderate (A-a 30 mmHg)", 30.0, {900: 15.0}),
    Patient("severe (A-a 55 mmHg)", 55.0, {900: 15.0}),
]


# ----------------------------------------------------------------------------
# 2. Mamdani fuzzy controller
# ----------------------------------------------------------------------------
def trimf(x, a, b, c):
    """Triangular membership function; a == b or b == c produces a shoulder."""
    x = np.asarray(x, dtype=float)
    dl = np.where(b > a, b - a, 1.0)
    dr = np.where(c > b, c - b, 1.0)
    left = np.where(b > a, (x - a) / dl, 1.0)
    right = np.where(c > b, (c - x) / dr, 1.0)
    return np.clip(np.minimum(left, right), 0.0, 1.0)


class MamdaniController:
    """
    Inputs : e = target - SpO2 [%],  de/dt [%/s]
    Output : change in FiO2 per control step.

    e > 0 means the patient is below target. Nine rules cover the 3 x 3 grid;
    inference is min for the AND connective, aggregation is max, and the crisp
    output is the centroid of the aggregated set.
    """

    def __init__(self, target=TARGET, du_max=DU_MAX, e_range=4.0, ok_width=1.5):
        self.target = target
        self.du_max = du_max
        self.e_u = np.linspace(-e_range, e_range, 121)
        self.de_u = np.linspace(-1.5, 1.5, 121)
        self.du_u = np.linspace(-du_max, du_max, 161)

        self.e_mf = {
            "need":   trimf(self.e_u, 0, e_range, e_range),
            "ok":     trimf(self.e_u, -ok_width, 0, ok_width),
            "excess": trimf(self.e_u, -e_range, -e_range, 0),
        }
        self.de_mf = {
            "falling": trimf(self.de_u, -1.5, -1.5, 0),
            "steady":  trimf(self.de_u, -0.5, 0, 0.5),
            "rising":  trimf(self.de_u, 0, 1.5, 1.5),
        }
        m = du_max
        self.du_mf = {
            "big_down":   trimf(self.du_u, -m, -m, -0.4 * m),
            "small_down": trimf(self.du_u, -0.7 * m, -0.3 * m, 0.0),
            "hold":       trimf(self.du_u, -0.25 * m, 0.0, 0.25 * m),
            "small_up":   trimf(self.du_u, 0.0, 0.3 * m, 0.7 * m),
            "big_up":     trimf(self.du_u, 0.4 * m, m, m),
        }
        # de = d(e)/dt: a falling SpO2 makes e rise, hence "rising"
        self.rules = [
            ("need",   "rising",  "big_up"),
            ("need",   "steady",  "big_up"),
            ("need",   "falling", "small_up"),
            ("ok",     "rising",  "small_up"),
            ("ok",     "steady",  "hold"),
            ("ok",     "falling", "small_down"),
            ("excess", "rising",  "hold"),
            ("excess", "steady",  "small_down"),
            ("excess", "falling", "big_down"),
        ]

    def infer(self, e, de):
        agg = np.zeros_like(self.du_u)
        for e_set, de_set, out_set in self.rules:
            w = min(float(np.interp(e, self.e_u, self.e_mf[e_set])),
                    float(np.interp(de, self.de_u, self.de_mf[de_set])))
            if w > 0:
                agg = np.maximum(agg, np.minimum(w, self.du_mf[out_set]))
        if agg.sum() <= 0:
            return 0.0
        return float(np.sum(self.du_u * agg) / np.sum(agg))

    def surface(self):
        """Membership-weighted output over the (e, de) grid, for the report figure."""
        E, D = np.meshgrid(self.e_u, self.de_u, indexing="ij")
        Z = np.zeros_like(E)
        for i in range(E.shape[0]):
            for j in range(E.shape[1]):
                Z[i, j] = self.infer(E[i, j], D[i, j])
        return self.e_u, self.de_u, Z


# ----------------------------------------------------------------------------
# 3. Closed-loop simulation
# ----------------------------------------------------------------------------
def simulate(patient, controller="fuzzy", t_end=1800, dt=1.0, fio2_init=0.21,
             seed=0, target=TARGET, ctrl_kwargs=None, pid_params=None):
    rng = np.random.default_rng(seed)
    n = int(t_end / dt) + 1
    t = np.arange(n) * dt

    fio2 = np.full(n, fio2_init)
    spo2 = np.full(n, patient.steady_spo2(fio2_init, 0.0))
    spo2_meas = np.full(n, spo2[0])

    ctrl = MamdaniController(target=target, **(ctrl_kwargs or {})) if controller == "fuzzy" else None
    kp, ki, kd = pid_params or PID_GAINS
    i_term, e_prev = 0.0, target - spo2[0]
    u = fio2_init

    for k in range(1, n):
        e = target - spo2_meas[k - 1]
        de = (e - e_prev) / dt
        e_prev = e

        if controller == "fuzzy":
            u += ctrl.infer(e, de)
        elif controller == "pid":
            u_raw = 0.21 + kp * e + ki * i_term + kd * de
            if 0.21 < u_raw < 1.0:          # conditional integration = anti-windup
                i_term += e * dt
                u_raw = 0.21 + kp * e + ki * i_term + kd * de
            u = u_raw
        else:
            u = 0.35
        u = float(np.clip(u, 0.21, 1.0))
        fio2[k] = u

        fio2_eff = fio2[max(0, k - int(DELAY / dt))]
        s_ss = patient.steady_spo2(fio2_eff, t[k])
        spo2[k] = spo2[k - 1] + (s_ss - spo2[k - 1]) * dt / TAU
        spo2_meas[k] = spo2[k] + rng.normal(0.0, 0.4)

    return dict(t=t, fio2=fio2, spo2=spo2, spo2_meas=spo2_meas,
                patient=patient, controller=controller)


def metrics(sim, target=TARGET, band=BAND, t_from=120):
    t, spo2, fio2 = sim["t"], sim["spo2"], sim["fio2"]
    m = t >= t_from
    # numpy 2.0 removed np.trapz; the eager default below would fail on import
    trap = getattr(np, "trapezoid", None)
    if trap is None:
        trap = getattr(np, "trapz", None)
    if trap is None:                       # last resort: plain trapezoid rule
        def trap(y, x):
            return float(np.sum((y[1:] + y[:-1]) * 0.5 * np.diff(x)))
    hit = spo2 >= band[0]
    return dict(
        time_in_band=float(np.mean((spo2[m] >= band[0]) & (spo2[m] <= band[1])) * 100),
        rise=float(t[np.argmax(hit)]) if hit.any() else float("nan"),
        iae=float(trap(np.abs(target - spo2[m]), t[m])),
        spo2_max=float(spo2[m].max()),
        spo2_min=float(spo2[m].min()),
        effort=float(np.sum(np.abs(np.diff(fio2[m])))),
        fio2_final=float(fio2[-1]),
    )


def run_suite(seed=0, ctrl_kwargs=None, pid_params=None):
    return {(p.name, c): simulate(p, controller=c, seed=seed,
                                  ctrl_kwargs=ctrl_kwargs, pid_params=pid_params)
            for p in PATIENTS for c in ("fuzzy", "pid", "fixed")}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot", action="store_true")
    ap.add_argument("--du", type=float, default=DU_MAX,
                    help=f"fuzzy output universe, default {DU_MAX} (the value used in the report)")
    args = ap.parse_args()

    res = run_suite(ctrl_kwargs={"du_max": args.du})
    print(f"configuration: du_max={args.du}, PID gains={PID_GAINS}\n")
    print(f"{'patient':24s} {'ctrl':6s} {'in-band%':>9s} {'rise':>6s} {'peak':>7s} "
          f"{'IAE':>7s} {'effort':>7s}")
    for (name, c), sim in res.items():
        m = metrics(sim)
        print(f"{name:24s} {c:6s} {m['time_in_band']:9.1f} {m['rise']:6.0f} {m['spo2_max']:7.1f} "
              f"{m['iae']:7.0f} {m['effort']:7.2f}")

    if args.plot:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
        for p in PATIENTS:
            s = res[(p.name, "fuzzy")]
            ax[0].plot(s["t"], s["spo2"], label=p.name)
            ax[1].plot(s["t"], s["fio2"], label=p.name)
        ax[0].axhspan(*BAND, color="g", alpha=0.08)
        ax[0].axhline(TARGET, color="k", ls=":", lw=1)
        ax[0].set_ylabel("SpO2 (%)")
        ax[1].set_ylabel("FiO2 (-)")
        ax[1].set_xlabel("time (s)")
        ax[0].legend(fontsize=8)
        plt.tight_layout()
        plt.show()

