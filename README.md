# Metadynamics with reflective walls: MPI ranks, fixed atoms, kinetic energy

## What was wrong

A wall of `TYPE REFLECTIVE` inverts the velocity of a collective variable (for example a distance) when it is beyond the wall.

1. Every MPI rank holds only the velocities of its own atoms during an MD step, and each rank used its own part of the velocity of the
   collective variable to decide whether to reflect.
2. The reflection gave a velocity to atoms listed in `FIXED_ATOMS`.
3. The masses were missing in the reflection: it changed the kinetic energy when the atoms have different masses (found in the review of the
   pull request). When an atom occurs twice in the collective variable, the velocity was not reversed correctly either.

## Test set

Written by `make_inputs.py`; nothing was removed. Every input is run on 1, 2 and 4 MPI ranks.

- 16 systems with one or two reflective walls, 100 fs: Na-Cl pair, 32 water molecules, 64 ammonia molecules, water dimer with GFN1-xTB;
  distances, an angle, a torsion; NVE and NVT; hills, extended Lagrangian; 5 of them with a fixed atom (all or some coordinates).
- 7 controls without a reflective wall.
- 8 single collisions of atoms without forces (`collision_*`): equal and different masses, a fixed coordinate, a start behind the wall, an
  angle, the difference of two distances with a common atom.
- 9 NVE runs of 500 fs with several hits (`energy_*`).

A system is wrong when the collective variable differs between 1, 2 and 4 ranks by 1.0E-4 (bohr or rad) or more, when a fixed coordinate changes
by 1.0E-6 Å or more, or when the conserved quantity changes by 1 mHa or more in 100 fs (not with hills, which add energy). A collision is wrong
when the velocity of the collective variable is not reversed or the kinetic energy changes (1.0E-7 relative).

## Result

| | current CP2K master | with the pull request |
|---|---|---|
| systems with reflective wall, wrong | 13 of 16 | 0 of 16 |
| controls, wrong | 0 of 7 | 0 of 7 |
| single collisions, wrong | 8 of 8 | 0 of 8 |

All values, also those of the NVE runs: `table_all_cases.md`. The controls are identical in every printed digit with both versions
(`check_unchanged_runs.py`, at the end of the table). Trajectories of atoms with different masses change also on 1 rank.

One run does not finish: `energy_water_hoh_angle` with the current CP2K master aborts after 1425 of 2000 steps ("Geometry check failed due
to close atomic contacts"); with the pull request it finishes.

Not solved by the pull request, visible in the NVE runs of 500 fs:

- `energy_rigid_water_oh_two_walls`: the constraints of rigid molecules act after the reflection and change the kinetic energy.
- `energy_ion_pair_core_shell_cl`, `energy_ion_pair_core_shell_na_cl`: a wall has no effect on the core-shell atoms of these tests, because their
  velocity is computed again from core and shell.
- `energy_water_oh_two_walls`, `energy_water_hoh_angle`: about 1 mHa in 500 fs remain; the correction of the forces in the step of the
  reflection is as before, without masses.

## Rerun

    python3 make_inputs.py
    ./run_all.sh <cp2k.psmp> <output folder> <MPI ranks> <runs at the same time> [pattern]
    python3 make_table.py current_master; python3 make_table.py pull_request
    python3 check_collisions.py current_master; python3 check_collisions.py pull_request; python3 check_energy.py current_master pull_request

Larger outputs are compressed with `xz`. In all outputs the account name and the scratch path are replaced by `user` and `/scratch/...`.
Versions: CP2K commit f4bf64eda0 (22 December 2026), without and with `fix.diff`; release build, GCC 14.3.0, OpenMPI 5.0.8.
