"""Generate white-noise PWL files for an LTspice transient noise run.

Writes two files into the folder where you run it:
  noise_v.txt : op-amp voltage noise, 10 nV/rtHz   (series with the + input)
  noise_i.txt : Rf thermal noise current, sqrt(4kT/Rf) (across Rf)

A noise with density d (per rtHz) sampled every DT seconds is white up to
the Nyquist frequency 1/(2*DT). Its rms per sample is d * sqrt(1/(2*DT)).
"""
import math
import random

DT = 100e-9          # time step: 100 ns  -> Nyquist 5 MHz
T_END = 20e-3        # 20 ms of noise
EN = 10e-9           # op-amp voltage noise density, V/rtHz
K = 1.380649e-23     # Boltzmann constant
TEMP = 300.0         # kelvin
RF = 10e6            # feedback resistor, ohm
IN = math.sqrt(4 * K * TEMP / RF)   # A/rtHz  (about 40.7 fA/rtHz)

N = int(T_END / DT)
scale = math.sqrt(1.0 / (2.0 * DT))
sig_v = EN * scale
sig_i = IN * scale

random.seed(7)
with open("noise_v.txt", "w") as fv, open("noise_i.txt", "w") as fi:
    for n in range(N + 1):
        t = n * DT
        fv.write(f"{t:.9e} {random.gauss(0.0, sig_v):.6e}\n")
        fi.write(f"{t:.9e} {random.gauss(0.0, sig_i):.6e}\n")

print(f"points per file : {N + 1}")
print(f"voltage noise   : rms {sig_v * 1e6:.2f} uV per sample (density 10 nV/rtHz)")
print(f"current noise   : rms {sig_i * 1e12:.2f} pA per sample (density {IN * 1e15:.1f} fA/rtHz)")
print("wrote noise_v.txt and noise_i.txt")