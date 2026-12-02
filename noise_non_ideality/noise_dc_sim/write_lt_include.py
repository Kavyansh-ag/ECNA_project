"""
Writes dC_values.inc for LTspice: five parameters dC1..dC5, one per pad, for
the single case the user selected. The TOP sheet reads these names directly.
"""

def write_lt_include(dc_values, xf, yf, case_name, path="dC_values.inc"):
    lines = [
        f"* finger x = {xf:g} mm, y = {yf:g} mm",
        f"* case: {case_name}",
    ]
    for p, value in enumerate(dc_values, start=1):
        lines.append(f".param dC{p}={value:.6e}")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path