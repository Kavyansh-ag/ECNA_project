#!/usr/bin/env python3
"""
Interactive finger placement for the 5-pad array.

Shows the pad layout, asks for the finger centre x and y and the glove
thickness, then prints one array of five dC values (picofarads), one per pad:
    [pad 1, pad 2, pad 3, pad 4, pad 5]
Each case is also written to dC_values.inc for LTspice (see write_lt_include.py).
Type 'q' at any prompt to quit.

Keep this file in the same folder as build_touch_array.py and write_lt_include.py.
Run: python3 finger_cases.py
"""
from build_touch_array import PAD_XC, PAD_YC, c_finger, c_touch
from write_lt_include import write_lt_include

TRACK_MM = 50       # total pad row length
FINGER_MM = 10      # finger width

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

def format_list(values):
    """Values are in farads; print them in picofarads."""
    return "[" + ", ".join(f"{v * 1e12:.4f}" for v in values) + "]"

def pad_array(xf, yf, tg_mm):
    """One dC value (farads) per pad for this finger position and glove thickness."""
    return [c_touch(c_finger(xf, yf, xc, tg_mm * 1e-3)) for xc in PAD_XC]

def main():
    print("5-pad touch array: finger placement")
    draw_layout()
    cases = []
    while True:
        xf = ask("Finger centre x in mm (0-50), q to quit: ", lo=0, hi=50)
        if xf is None:
            break
        yf = ask(f"Finger centre y in mm (0-10) [default {PAD_YC:g}]: ",
                 default=PAD_YC, lo=0, hi=10)
        if yf is None:
            break
        tg_mm = ask("Glove thickness in mm (0 = bare) [default 0]: ",
                    default=0.0, lo=0, hi=10)
        if tg_mm is None:
            break


        dcs = pad_array(xf, yf, tg_mm)
        cases.append((xf, yf, tg_mm, dcs))
        write_lt_include(cases)


        print(f"\n  dC for pads 1-5 (pF): {format_list(dcs)}")
        print("  written to dC_values.inc")
        draw_layout(xf)

    if cases:
        print("All cases entered (dC_values.inc holds the last one):")
        for n, (xf, yf, tg_mm, dcs) in enumerate(cases, start=1):
            print(f"  case {n}: x={xf:g} mm, y={yf:g} mm, glove={tg_mm:g} mm -> {format_list(dcs)}")
    print("Done.")

if __name__ == "__main__":
    main()