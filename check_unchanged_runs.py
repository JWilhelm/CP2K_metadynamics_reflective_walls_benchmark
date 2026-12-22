#!/usr/bin/env python3
"""What stays as before?  usage: check_unchanged_runs.py <output folder 1> <output folder 2>   (same number of MPI ranks)

Controls (no reflective wall): identical in every printed digit? Compared are energies (without the column of the used time), positions,
velocities, the collective variable and the total energies in the output.
Folders with 1 rank: largest difference of the collective variable (bohr) for walls on a distance between two atoms of the same mass, nothing fixed.
"""
import sys
from pathlib import Path

from make_inputs import CONTROLS, SYSTEMS
from make_table import read_lines

FILES = ("run-1.ener", "run-pos-1.xyz", "run-vel-1.xyz", "run-COLVAR.metadynLog", "run.out")


def numbers(folder, name):
    lines = read_lines(folder / name)
    if name.endswith("ener"):
        return [line.split()[:6] for line in lines]
    return [line for line in lines if "ENERGY| Total" in line] if name == "run.out" else lines


first, second = (Path(argument) for argument in sys.argv[1:3])
different = [run for run in CONTROLS if any(not numbers(first / run, name) or numbers(first / run, name) != numbers(second / run, name)
                                            for name in FILES)]
print(f"{first.name} and {second.name}: {len(CONTROLS) - len(different)} of {len(CONTROLS)} controls identical", *different)
if first.name.endswith("_np1"):
    for run in (name for name, case in SYSTEMS.items() if ("_oo_" in name or "_nn_" in name) and not case["which"]):
        values = [[float(line.split()[1]) for line in read_lines(folder / run / "run-COLVAR.metadynLog")] for folder in (first, second)]
        print(f"- {run}: {max(abs(a - b) for a, b in zip(*values)):.6f}")
