#!/usr/bin/env python3
"""NVE runs of 500 fs with several hits of the walls.  usage: check_energy.py <version> [<version> ...]
Reads outputs_<version>_np2.  Printed are the number of hits (minima or maxima of the collective variable behind a wall), and the conserved
quantity: change over the whole run, and largest change within the run, both in mHa; and how far the collective variable gets behind a wall
(Angstrom or degrees).
"""
import sys
from pathlib import Path

from make_inputs import ENERGY, LONG_RUN
from make_table import read_lines


def analyse(name, folder):
    conserved = [1000*float(line.split()[5]) for line in read_lines(folder / name / "run-1.ener")[1:]]
    s = [float(line.split()[1]) for line in read_lines(folder / name / "run-COLVAR.metadynLog")]
    walls = [(direction, position) for direction, position in ENERGY[name]["walls"].items()]
    unit = 0.017453292519943 if ENERGY[name]["unit"] == "deg" else 1.8897261246
    hits = sum(1 for k in range(1, len(s) - 1) for direction, x in walls
               if (direction == "PLUS" and s[k] >= x*unit and s[k - 1] < s[k] >= s[k + 1])
               or (direction == "MINUS" and s[k] <= x*unit and s[k - 1] > s[k] <= s[k + 1]))
    behind = max((s[k] - x*unit)/unit if direction == "PLUS" else (x*unit - s[k])/unit for k in range(len(s)) for direction, x in walls)
    if len(conserved) != LONG_RUN + 1:
        hits = f"{hits} (stops after {len(conserved) - 1} of {LONG_RUN} steps)"
    return f"{hits} | {conserved[-1] - conserved[0]:.3f} | {max(conserved) - min(conserved):.3f} | {behind:.3f}"


for version in sys.argv[1:]:
    print(f"## NVE runs of 500 fs, {version.replace('_', ' ')}\n\n| system | hits | change of the conserved quantity (mHa) | largest change (mHa) | largest distance behind a wall (Å or degrees) |\n|---|---|---|---|---|")
    for system in ENERGY:
        print(f"| {system} | {analyse(system, Path(f'outputs_{version}_np2'))} |")
    print()
