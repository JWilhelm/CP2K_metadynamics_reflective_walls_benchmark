#!/usr/bin/env python3
"""Table of all test cases.  usage: make_table.py <name of the version>
Reads outputs_<version>_np1, _np2 and _np4 (runs with 1, 2 and 4 MPI ranks).

For every system:
 - largest change of a fixed x, y or z coordinate in the runs with 1, 2 and 4 ranks,
 - largest difference of the collective variable between the runs with 1 rank and with 2 and 4 ranks, all MD steps.
 - change of the conserved quantity in 100 fs (1 rank).
A system counts as wrong when a run does not finish, when a fixed coordinate changes by 1.0E-6 Angstrom or more, when the collective variable
differs by 1.0E-4 or more, or when the conserved quantity changes by 1 mHa or more (not with hills, which add energy).
"""
import lzma
import sys
from pathlib import Path

from make_inputs import CONTROLS, N_STEPS, SYSTEMS

RANKS = (1, 2, 4)
FIXED_ATOM_MOVES_ABOVE = 1.0E-6  # Angstrom
CONSERVED_QUANTITY_CHANGES_ABOVE = 1.0  # mHa
COLLECTIVE_VARIABLE_DIFFERS_ABOVE = 1.0E-4  # bohr or rad


def read_lines(path):
    """Lines of an output file, which may be compressed (.xz)"""
    zipped = path.with_name(path.name + ".xz")
    if not zipped.exists() and not path.exists():
        return []
    return (lzma.decompress(zipped.read_bytes()).decode() if zipped.exists() else path.read_text()).splitlines()


def frames(path):
    lines = read_lines(path)
    size = int(lines[0]) + 2
    return [[[float(x) for x in line.split()[1:4]] for line in lines[i + 2:i + size]] for i in range(0, len(lines), size)]


def analyse(name, case, folders):
    """(wrong, displacement, difference of the collective variable, change of the conserved quantity)"""
    column = 2 if "lagrange" in name else 1
    variables = [[float(line.split()[column]) for line in read_lines(folder / name / "run-COLVAR.metadynLog")] for folder in folders]
    if any(len(values) != N_STEPS + 1 for values in variables):
        return True, "aborted", "", ""
    components = [(a - 1, "xyz".index(c)) for a in case["which"] for c in case["components"]]
    moved = 0.0
    for folder in folders if components else ():
        positions = frames(folder / name / "run-pos-1.xyz")
        moved = max(moved, *(abs(frame[a][c] - positions[0][a][c]) for frame in positions for a, c in components))
    conserved = [float(line.split()[5]) for line in read_lines(folders[0] / name / "run-1.ener")[1:]]
    change = 1000*(conserved[-1] - conserved[0])
    difference = max(abs(a - b) for values in variables[1:] for a, b in zip(variables[0], values))
    wrong = (moved >= FIXED_ATOM_MOVES_ABOVE, difference >= COLLECTIVE_VARIABLE_DIFFERS_ABOVE,
             "DO_HILLS T" not in case["bias"] and abs(change) >= CONSERVED_QUANTITY_CHANGES_ABOVE)
    texts = (f"{moved:.6f}" if components else "-", f"{difference:.6f}", f"{change:.3f}")
    return any(wrong), *(text + (" **wrong**" if is_wrong else "") for text, is_wrong in zip(texts, wrong))


def main():
    version = sys.argv[1]
    folders = [Path(f"outputs_{version}_np{ranks}") for ranks in RANKS]
    print(f"## {version.replace('_', ' ')}\n")
    print("| system | motion of the fixed atom (Å) | difference between MPI ranks (bohr or rad) | change of the conserved quantity (mHa) |\n|---|---|---|---|")
    number_wrong = []
    for cases in (SYSTEMS, CONTROLS):
        results = {name: analyse(name, case, folders) for name, case in cases.items()}
        for name, (_, *texts) in results.items():
            print(f"| {name} | " + " | ".join(texts) + " |")
        number_wrong.append(sum(result[0] for result in results.values()))
    print(f"\n{version}: systems wrong {number_wrong[0]} of {len(SYSTEMS)}, controls wrong {number_wrong[1]} of {len(CONTROLS)}\n")


if __name__ == "__main__":
    main()
