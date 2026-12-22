# Metadynamics with reflective walls: dependence on the number of MPI ranks, motion of fixed atoms

## What was wrong

A wall of `TYPE REFLECTIVE` inverts the velocity of a collective variable (for example a distance) when it is beyond the wall. During an MD step
every MPI rank holds only the velocities of its own atoms, and each rank used its own part of the velocity of the collective variable to decide
whether to reflect. When the atoms are on different ranks, some ranks could reflect while others did not. In addition, the reflection gave a
velocity to atoms listed in `FIXED_ATOMS`.

## Test set

Fixed before the first run and written by `make_inputs.py`; nothing was removed. Ordinary MD, 100 fs, every input on 1, 2 and 4 MPI ranks.

- 16 systems with one or two reflective walls: Na-Cl pair, 32 water molecules, 64 ammonia molecules, water dimer with GFN1-xTB; distances, an
  angle, a torsion; NVE and NVT; hills, extended Lagrangian; 5 of them with a fixed atom (all or some coordinates).
- 7 controls without a reflective wall (quadratic and quartic walls, hills, extended Lagrangian, a wall that is not reached).

A system is wrong when the collective variable differs between 1, 2 and 4 ranks by 1.0E-4 (bohr or rad) or more, or when a fixed coordinate changes
by 1.0E-6 Å or more. Reference without fixed atoms: the run with 1 rank of the current CP2K master, where one rank has all atoms.

## Result

| | current CP2K master | with the pull request |
|---|---|---|
| systems with reflective wall, wrong | 10 of 16 | 0 of 16 |
| controls, wrong | 0 of 7 | 0 of 7 |

All values: `table_all_cases.md`. The 11 systems without fixed atoms on 1 rank and all controls on 1, 2 and 4 ranks are identical in every printed
digit with both versions (`check_unchanged_runs.py`, result at the end of the table). The change of the conserved quantity is listed for
information; it depends on the formula of the reflection, which the pull request does not change.

## Rerun

    python3 make_inputs.py
    ./run_all.sh <cp2k.psmp> <output folder> <MPI ranks> <runs at the same time> [pattern]
    python3 make_table.py current_master; python3 make_table.py pull_request

Larger outputs are compressed with `xz`. In all outputs the account name and the scratch path are replaced by `user` and `/scratch/...`.
Versions: CP2K commit f4bf64eda0 (22 December 2026), without and with `fix.diff`; release build, GCC 14.3.0, OpenMPI 5.0.8.
