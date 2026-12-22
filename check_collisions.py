#!/usr/bin/env python3
"""One collision with the wall, atoms without forces.  usage: check_collisions.py <version>
Reads outputs_<version>_np1, _np2 and _np4 (runs with 1, 2 and 4 MPI ranks).

Without forces the velocities change only in the reflection. Before and after it, at the positions of this step, printed are the velocity of
the collective variable (its derivative with respect to the positions times the velocities, m/s or 10^10 rad/s) and the ratio of the
kinetic energies. Right: the velocity changes its sign, the kinetic energy stays, fixed coordinates have no velocity (1.0E-7 relative).
"""
import math
import sys
from pathlib import Path

from make_inputs import COLLISIONS
from make_table import RANKS, frames, read_lines

MASS = {"H": 1.00794, "O": 15.9994, "Na": 22.98977, "Cl": 35.453, "I": 126.90447}
ATOMIC_UNIT_OF_VELOCITY = 2187691.2541521  # m/s, as in the outputs of CP2K
STEP = 1.0E-4  # Angstrom, for the numerical derivative of the collective variable
TOLERANCE = 1.0E-7


def collective_variable(name, r):
    if "angle" in name:
        a, b = ([x - y for x, y in zip(r[k], r[1])] for k in (0, 2))
        return math.acos(sum(x*y for x, y in zip(a, b))/math.hypot(*a)/math.hypot(*b))
    return math.dist(r[0], r[1]) - (math.dist(r[1], r[2]) if "difference" in name else 0.0)


def velocity_of_collective_variable(name, positions, velocities, fixed):
    total = 0.0
    for a, position in enumerate(positions):
        for c in range(3):
            if (a, c) in fixed:
                continue
            values = []
            for shift in (2*STEP, STEP, -STEP, -2*STEP):
                moved = [list(r) for r in positions]
                moved[a][c] += shift
                values.append(collective_variable(name, moved))
            total += velocities[a][c]*(-values[0] + 8*values[1] - 8*values[2] + values[3])/(12*STEP)
    return total


def analyse(name, case, folder):
    positions, velocities = (frames(folder / name / f"run-{kind}-1.xyz") for kind in ("pos", "vel"))
    names = [line.split()[0] for line in read_lines(folder / name / "run-pos-1.xyz")[2:2 + len(positions[0])]]
    start = [[ATOMIC_UNIT_OF_VELOCITY*x for x in v] for v in case["velocities"]]  # atomic units to m/s
    velocities = [start, *velocities]  # the first printed frame may already be reflected
    positions = [positions[0], *positions]
    kinetic = [sum(MASS[n]*sum(x*x for x in v) for n, v in zip(names, frame)) for frame in velocities]
    fixed = [(a - 1, "xyz".index(c)) for a in case["which"] for c in case["components"]]
    hits = [k for k in range(1, len(velocities)) if any(abs(x - y) > 1.0E-6 for v, w in zip(velocities[k - 1], velocities[k]) for x, y in zip(v, w))]
    if len(hits) != 1:
        return True, f"reflections: {len(hits)}"
    k = hits[0]
    before, after = (velocity_of_collective_variable(name, positions[k], velocities[n], fixed) for n in (k - 1, k))
    ratio, moved = kinetic[k]/kinetic[k - 1], max((abs(velocities[k][a][c]) for a, c in fixed), default=0.0)
    wrong = abs(after + before) > TOLERANCE*abs(before) or abs(ratio - 1) > TOLERANCE or moved > 0
    return wrong, f"{before:.4f} -> {after:.4f}, {ratio:.8f}"


def main():
    version = sys.argv[1]
    print(f"## One collision without forces, {version.replace('_', ' ')}\n\nVelocity of the collective variable before -> after, kinetic energy after / before\n")
    print("| system | " + " | ".join(f"{n} rank{'s'*(n > 1)}" for n in RANKS) + " |\n|---|" + "---|"*len(RANKS))
    number_wrong = 0
    for name, case in COLLISIONS.items():
        results = [analyse(name, case, Path(f"outputs_{version}_np{ranks}")) for ranks in RANKS]
        number_wrong += any(wrong for wrong, _ in results)
        print(f"| {name} | " + " | ".join(text + (" **wrong**" if wrong else "") for wrong, text in results) + " |")
    print(f"\n{version}: collisions wrong {number_wrong} of {len(COLLISIONS)}\n")


if __name__ == "__main__":
    main()
