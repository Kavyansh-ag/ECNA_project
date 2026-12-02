"""Measure the noise (sigma) of a settled LTspice trace.

Usage:  python flt_sigma.py flt3.txt [t_start_seconds]

flt3.txt is LTspice's "Export data as text" file with two columns:
time and one voltage. LTspice uses uneven time steps, so everything is
resampled onto an even grid first. Only data after t_start (default
2 ms, after the filter has settled) is used.

Two numbers are printed:
  raw sigma     : includes the regular 200 kHz demodulator ripple
  noise sigma   : after averaging over exact 10 us blocks. A 10 us
                  average cancels anything periodic at 100 kHz, 200 kHz,
                  300 kHz ..., so only the random noise is left.
"""
import math
import sys

GRID = 0.5e-6          # resampling grid, 0.5 us
BLOCK = 20             # 20 grid points = 10 us


def load(path):
    t, v = [], []
    with open(path) as f:
        for line in f:
            parts = line.replace(",", " ").split()
            if len(parts) < 2:
                continue
            try:
                t.append(float(parts[0]))
                v.append(float(parts[1]))
            except ValueError:
                continue  # header line
    return t, v


def resample(t, v, t0, t1):
    """Linear interpolation onto an even grid from t0 to t1."""
    out = []
    i = 0
    n = int((t1 - t0) / GRID)
    for k in range(n):
        x = t0 + k * GRID
        while i + 1 < len(t) - 1 and t[i + 1] < x:
            i += 1
        ta, tb = t[i], t[i + 1]
        w = 0.0 if tb == ta else (x - ta) / (tb - ta)
        out.append(v[i] + w * (v[i + 1] - v[i]))
    return out


def mean_sd(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / len(x))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    t_start = float(sys.argv[2]) if len(sys.argv) > 2 else 2e-3
    t, v = load(sys.argv[1])
    sel = [(a, b) for a, b in zip(t, v) if a >= t_start]
    if len(sel) < 100:
        print("not enough points after t_start")
        return
    ts = [a for a, _ in sel]
    vs = [b for _, b in sel]
    grid = resample(ts, vs, ts[0], ts[-1])

    m_raw, sd_raw = mean_sd(grid)
    nb = len(grid) // BLOCK
    blocks = [sum(grid[k * BLOCK:(k + 1) * BLOCK]) / BLOCK for k in range(nb)]
    m_b, sd_b = mean_sd(blocks)

    print(f"time used           : {ts[0]*1e3:.2f} ms to {ts[-1]*1e3:.2f} ms ({nb} blocks of 10 us)")
    print(f"mean level          : {m_raw:.6f} V")
    print(f"raw sigma (rms)     : {sd_raw*1e6:.3f} uV   (includes 200 kHz ripple)")
    print(f"raw peak-to-peak    : {(max(grid)-min(grid))*1e6:.1f} uV")
    print(f"NOISE sigma (rms)   : {sd_b*1e6:.3f} uV   (ripple removed)")


main()