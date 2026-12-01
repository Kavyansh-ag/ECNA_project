# ECNA_project

> **Note:** This workflow is for initial testing of the ideal 5-pad touch array model prior to injecting non-idealities and circuit/algorithm fixes.

## Running the Simulation (Python + LTspice)

1. **Keep files in one folder:** Place your Python scripts (`build_touch_array.py`, `write_lt_include.py`, `finger_cases.py`), `five_pad_array.asc`, and the generated include file (`dC_values.inc`) in the same directory so LTspice can resolve `.inc dC_values.inc`.
2. **Run the Python scripts to generate capacitance parameters:** Execute `finger_cases.py` (which imports `build_touch_array.py` and calls `write_lt_include.py`) to compute the touch capacitances for your chosen finger position and glove thickness and write them into `dC_values.inc`.
3. **Simulate in LTspice:** Open `five_pad_array.asc` in LTspice and click **Run** to execute the `.tran` sweep using the parameters from `dC_values.inc`.
4. **Inspect the results:** Probe `dc1`–`dc5` or `touch1`–`touch5` in the waveform viewer, and open the **SPICE Error Log** (`Ctrl + L`) to read the `.meas` steady-state DC averages.



























## Run the five-pad touch-array simulation

The Python model calculates the touch capacitance for each of the five pads. LTspice reads those values from `dC_values.inc` when it runs the schematic.

### Files

In this repository, the files are organized as follows:

- Python scripts: `python_files/build_touch_array.py`, `python_files/write_lt_include.py`, and `python_files/finger_cases.py`
- LTspice schematic: `Schematics/Touchpads/five_pad_array.asc`
- Generated include: `dC_values.inc` (created when you run the Python script)

### Steps

1. Install Python 3 and LTspice.
2. Open a terminal in the `python_files` directory and run:

   ```bash
   python3 finger_cases.py
   ```

   The script imports the other two Python files. Enter the finger's x and y positions in millimetres and the glove thickness in millimetres when prompted. Enter additional positions if desired; type `q` at a prompt to finish. The script prints the capacitances and writes the cases to `python_files/dC_values.inc`.
3. Copy the generated `python_files/dC_values.inc` into `Schematics/Touchpads/`, beside `five_pad_array.asc`. The schematic includes the file by the relative name `dC_values.inc`, so it must be in the same directory as the schematic when LTspice runs it. Repeat the Python step and copy the updated include file whenever you change the input cases.
4. Open `Schematics/Touchpads/five_pad_array.asc` in LTspice and click **Run**. The schematic runs a transient simulation using the capacitances in the include file.
5. In the waveform viewer, probe `dc1`–`dc5` or `touch1`–`touch5`. To view the measured steady-state averages, open the **SPICE Error Log** with **Ctrl+L**.

If you prefer, you can keep the three Python files, the schematic, and the generated `dC_values.inc` together in one directory; just make sure the schematic's `.inc dC_values.inc` reference resolves to the generated file.
