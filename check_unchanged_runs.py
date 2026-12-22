#!/usr/bin/env python3
"""Are the runs with 1 MPI rank and without fixed atoms, and all controls (no reflective wall), identical in every printed digit with both versions?
usage: check_unchanged_runs.py <output folder 1> <output folder 2>

Compared are energies (without the column of the used time), positions, velocities, the collective variable and the total energies in the output.
"""
import sys
from pathlib import Path

from make_inputs import CONTROLS, SYSTEMS
from make_table import read_lines


def numbers(folder, name):
    lines = read_lines(folder / name)
    if name.endswith("ener"):
        return [line.split()[:6] for line in lines]
    return [line for line in lines if "ENERGY| Total" in line] if name == "run.out" else lines


first, second = (Path(argument) for argument in sys.argv[1:3])
runs = list(CONTROLS)
if first.name.endswith("_np1"):
    runs += [name for name, case in SYSTEMS.items() if not case["which"]]
files = ("run-1.ener", "run-pos-1.xyz", "run-vel-1.xyz", "run-COLVAR.metadynLog", "run.out")
different = [run for run in runs if any(not numbers(first / run, name) or numbers(first / run, name) != numbers(second / run, name)
                                            for name in files)]
print(f"{first.name} and {second.name}: {len(runs) - len(different)} of {len(runs)} runs identical", *different)
