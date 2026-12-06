# fuzzy-o2-control

Closed-loop oxygen titration for a simulated ICU patient, controlled by a Mamdani
fuzzy system. Course project for BME6145 (Applied AI in Biomedical and Healthcare
Applications).

## What it does

A pulse oximeter reads SpO2 once per second. A nine-rule fuzzy controller reads the
error to a 96 % target and its rate of change, and commands a change in the inspired
oxygen fraction (FiO2) for a blender valve. The plant is a first-order oxygen
transport model with a 20 s delay, so the controller has to act before the saturation
moves.

Three virtual patients differ only in their alveolar–arterial (A–a) gradient
(10, 30 and 55 mmHg). At 15 minutes the gradient rises by 15 mmHg in all three,
standing in for secretions or atelectasis.

Two baselines are included: a fixed FiO2 of 0.35 and a PID controller with
conditional-integration anti-windup. Both were tuned on the same three scenarios as
the fuzzy controller.

## Results

| patient | controller | time in 94–98 % | rise to 94 % | peak SpO2 | Σ\|ΔFiO2\| |
|---|---|---|---|---|---|
| mild | fuzzy | 100 % | 0 s | 96.7 % | 0.53 |
| mild | PID | 100 % | 0 s | 96.6 % | 2.15 |
| mild | fixed 0.35 | 0 % | 0 s | 99.5 % | 0 |
| moderate | fuzzy | 100 % | 34 s | 97.3 % | 0.66 |
| moderate | PID | 99.9 % | 29 s | 95.8 % | 3.79 |
| moderate | fixed 0.35 | 0 % | 23 s | 99.4 % | 0 |
| severe | fuzzy | 100 % | 91 s | 97.7 % | 0.67 |
| severe | PID | 92.0 % | 224 s | 95.7 % | 3.79 |
| severe | fixed 0.35 | 0 % | 51 s | 99.0 % | 0 |

Time in band is counted from t = 120 s, which excludes the initial rise; the fixed
setting passes through the band once during its first two minutes and is never inside
it afterwards. Rise time is the first moment SpO2 reaches 94 %.

## Files

- `fuzzy_o2.py` — plant, controller, baselines, metrics. NumPy only, no other dependency.
- `make_figures.py` — regenerates every figure used in the slides (needs matplotlib).
- `render_surface.py` — redraws the control-surface figure with Pillow, no matplotlib.
- `demo_2min.py` — the two-minute terminal demo: rule base, live readout, ASCII plot, table.
- `demo_animation.py` — renders the demo clip (needs ffmpeg on PATH).
- `make_ppt.py` — rebuilds the ten-page report deck (needs python-pptx).
- `make_demo_90s.py` — rebuilds the five-slide deck used in the 90-second video.
- `verify_claims.py` — recomputes every number quoted in the slides.

## Run

```bash
python fuzzy_o2.py            # performance table
python fuzzy_o2.py --plot     # tracking curves (needs matplotlib)
python demo_2min.py           # two-minute demo: rules, live run, plot, table
python make_figures.py        # figures/
python verify_claims.py       # every number quoted in the deck
```

Tested on Python 3.11 with NumPy 2.4 and on NumPy 1.x; `np.trapz` is no longer used,
so the script runs unchanged on NumPy 2. `make_figures.py` and `demo_animation.py`
need matplotlib (3.11 here) and, for the video, ffmpeg on PATH; everything else runs
on NumPy alone.

The controller parameters are the defaults in `fuzzy_o2.py`: `du_max = 0.0015`,
`e_range = 4.0`, `ok_width = 1.5`, target 96 %. The same values are used for the
figures and for every number in the slides, so `python fuzzy_o2.py` reproduces the
table above exactly.

## Caveats

The "patient" is a two-parameter model: no CO2, no perfusion, no ventilator mode.
The 20 s delay is fixed. No clinical data was used and no ethics approval applies.
The numbers above are simulation output, not measurements.
