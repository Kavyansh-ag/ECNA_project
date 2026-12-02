#!/usr/bin/env python3
"""
Interactive finger placement for the 5-pad array.

Asks for the finger centre (x, y) and one of the four cases:
    1 = no finger, 2 = bare finger, 3 = thin glove 1 mm, 4 = thick glove 4 mm
For the chosen case it writes ONE set of five capacitances (dC1..dC5, one per
pad) to dC_values.inc, which the LTspice TOP sheet reads.

Keep this file in the same folder as build_touch_array.py and write_lt_include.py.
Run: python3 finger_cases.py
"""
from build_touch_array import PAD_XC, PAD_YC, CASES, c_finger, c_touch
from write_lt_include import write_lt_include

TRACK_MM = 50       # total pad row length
FINGER_MM = 10      # finger width
NO_FINGER = 1e-18   # same tiny floor the netlist uses, so LTspice never sees 0 F

def draw_layout(xf=None):
    """Draw the pad row at 1 character per mm, with the finger marked if given."""
    width = TRACK_MM + 1
    header = [" "] * width
    for v in range(0, TRACK_MM + 1, 10):
        label = str(v)
        start = min(v, width - len(label))
        for k, ch in enumerate(label):
            header[start + k] = ch

    pads = ["-"] * width
    for b in range(0, TRACK_MM + 1, 10):
        pads[b] = "|"
    for i in range(len(PAD_XC)):
        pads[5 + 10 * i] = str(i + 1)

    finger = [" "] * width
    if xf is not None:
        for m in range(round(xf - FINGER_MM / 2), round(xf + FINGER_MM / 2)):
            if 0 <= m < width:
                finger[m] = "#"

    print()
    print("  x (mm) " + "".join(header))
    print("  pads   " + "".join(pads))
    if xf is not None:
        print("  finger " + "".join(finger) + f"   (centre x = {xf:g} mm)")
    print()

def ask(prompt, default=None, lo=None, hi=None):
    """Ask for a number. Returns None if the user types 'q'."""
    while True:
        s = input(prompt).strip()
        if s.lower() == "q":
            return None
        if s == "" and default is not None:
            return default
        try:
            v = float(s)
        except ValueError:
            print("  please enter a number (or q to quit)")
            continue
        if (lo is not None and v < lo) or (hi is not None and v > hi):
            print(f"  please enter a value between {lo} and {hi}")
            continue
        return v

def ask_case():
    """Show the four cases and return the chosen index (1-based), or None to quit."""
    print("Cases:")
    for i, (name, _) in enumerate(CASES, start=1):
        print(f"  {i}. {name}")
    while True:
        s = input(f"Choose case 1-{len(CASES)} (q to quit): ").strip().lower()
        if s == "q":
            return None
        if s.isdigit() and 1 <= int(s) <= len(CASES):
            return int(s)
        print(f"  please enter a number from 1 to {len(CASES)} (or q)")

def finger_dc(xf, yf, tg_mm):
    """Return the five touch capacitances (farads), one per pad, for one case.
    tg_mm is None for no finger, otherwise the glove thickness in mm."""
    if tg_mm is None:
        return [NO_FINGER] * len(PAD_XC)
    return [c_touch(c_finger(xf, yf, xc, tg_mm * 1e-3)) for xc in PAD_XC]

def print_values(dc_values, name):
    print(f"Case: {name}")
    for p, value in enumerate(dc_values, start=1):
        print(f"  dC{p} = {value * 1e12:.4f} pF")
    print()

def main():
    print("5-pad touch array: finger placement")
    draw_layout()
    history = []
    while True:
        xf = ask("Finger centre x in mm (0-50), q to quit: ", lo=0, hi=50)
        if xf is None:
            break
        yf = ask(f"Finger centre y in mm (0-10) [default {PAD_YC:g}]: ",
                 default=PAD_YC, lo=0, hi=10)
        if yf is None:
            break
        idx = ask_case()
        if idx is None:
            break

        name, tg_mm = CASES[idx - 1]
        dc_values = finger_dc(xf, yf, tg_mm)
        path = write_lt_include(dc_values, xf, yf, name)
        print(f"Wrote {path}")
        print_values(dc_values, name)
        history.append((xf, yf, name))
        draw_layout(xf)

    if history:
        print("Runs this session:")
        for n, (xf, yf, name) in enumerate(history, start=1):
            print(f"  {n}. x={xf:g} mm, y={yf:g} mm, {name}")
    print("Done.")

if __name__ == "__main__":
    main()