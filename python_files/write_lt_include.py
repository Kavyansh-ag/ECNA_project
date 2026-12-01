"""
Writes dC_values.inc for LTspice from the list of 5-pad arrays collected in finger_cases.py.
Converts Farads -> picofarads so 1 V on C_in = 1 pF (matching Q=x*max(0,V(C_in))*1p).
"""

def write_lt_include(cases, path="dC_values.inc"):
    if not cases:
        return path

    lines = ["* dC values in picofarads (1 V on C_in = 1 pF)"]
    for idx, (xf, yf, tg_mm, dcs) in enumerate(cases, start=1):
        if len(dcs) != 5:
            raise ValueError("expected 5 dC values, one per pad")
        caps_pf = [v * 1e12 for v in dcs]
        lines.append(f"* Case {idx}: x = {xf:g} mm, y = {yf:g} mm, glove = {tg_mm:g} mm")
        params = " ".join(f"dC{p}_{idx}={val:.6f}" for p, val in enumerate(caps_pf, start=1))
        lines.append(f".param {params}")

    lines.append("")
    n = len(cases)
    for p in range(1, 6):
        expr = f"dC{p}_{n}"
        for idx in range(n - 1, 0, -1):
            expr = f"if(case=={idx},dC{p}_{idx},{expr})"
        lines.append(f".param dC{p}={{{expr}}}")

    if n > 1:
        step_nums = " ".join(str(i) for i in range(1, n + 1))
        lines.append(f".step param case list {step_nums}")

    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path