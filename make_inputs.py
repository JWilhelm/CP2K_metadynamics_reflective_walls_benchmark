#!/usr/bin/env python3
"""Write all CP2K inputs of the test set: metadynamics with reflective walls, ordinary MD.

The collective variable is an O-O, N-N, O-H or Na-Cl distance, an angle or a torsion. One or two walls act on it. In some systems an
atom of the collective variable is fixed. In the controls no wall is reflective. Every system is run with 1, 2 and 4 MPI ranks.
collision_*: atoms without any forces that hit a wall once; the velocities are printed in every step (check_collisions.py).
energy_*: NVE runs of 500 fs with atoms of different masses that hit the walls several times (check_energy.py).
"""
from pathlib import Path

HERE = Path(__file__).parent
TIME_STEP = 0.25  # fs
N_STEPS = 400
PRINT_INTERVAL = 10  # MD steps

WATER = (HERE / "start_structures/water32.coord").read_text()
AMMONIA = (HERE / "start_structures/ammonia64.coord").read_text()
WATER_DIMER = """      O  3.000  3.000  3.000   H2O
      H  3.957  3.000  3.000   H2O
      H  2.760  3.927  3.000   H2O
      O  5.850  3.100  3.000   H2O
      H  6.150  2.650  3.790   H2O
      H  6.150  2.650  2.210   H2O
"""


def charges(values):
    return "".join(f"      &CHARGE\n        ATOM {a}\n        CHARGE {q}\n      &END CHARGE\n" for a, q in values)


def lennard_jones(pairs, rcut):
    text = "      &NONBONDED\n"
    for a, b, eps, sigma in pairs:
        text += (f"        &LENNARD-JONES\n          ATOMS {a} {b}\n          EPSILON [kcalmol] {eps}\n"
                 f"          SIGMA [angstrom] {sigma}\n          RCUT [angstrom] {rcut}\n        &END LENNARD-JONES\n")
    return text + "      &END NONBONDED\n"


def bond(a, b, k, r0):
    return (f"      &BOND\n        ATOMS {a} {b}\n        K [kcalmol*angstrom^-2] {k}\n"
            f"        R0 [angstrom] {r0}\n      &END BOND\n")


def bend(a, b, c, k, theta0):
    return (f"      &BEND\n        ATOMS {a} {b} {c}\n        K [kcalmol*rad^-2] {k}\n"
            f"        THETA0 [deg] {theta0}\n      &END BEND\n")


NO_EWALD = "        EWALD_TYPE NONE\n"


def spme(gmax, alpha=0.5):
    return f"        ALPHA {alpha}\n        EWALD_TYPE SPME\n        GMAX {gmax}\n        O_SPLINE 6\n"


def mm(force_field, ewald):
    return (f"  &MM\n    &FORCEFIELD\n{force_field}    &END FORCEFIELD\n"
            f"    &POISSON\n      &EWALD\n{ewald}      &END EWALD\n    &END POISSON\n  &END MM\n")


def subsys(cell, coordinates, extra=""):
    coord = f"    &COORD\n{coordinates}    &END COORD\n" if coordinates else ""
    return f"  &SUBSYS\n    &CELL\n      ABC {cell} {cell} {cell}\n    &END CELL\n{coord}{extra}  &END SUBSYS\n"


def force_eval(method, body):
    return f"&FORCE_EVAL\n  METHOD {method}\n{body}&END FORCE_EVAL\n"


WATER_FF = (charges([("O", -0.82), ("H", 0.41)]) + bend("H", "O", "H", 37.95, 113.24) + bond("O", "H", 529.581, 1.012)
            + lennard_jones([("O", "O", 0.1554253, 3.165492), ("O", "H", 0.0, 3.0), ("H", "H", 0.0, 3.0)], 4.9))


def water(colvar):
    """32 flexible molecules in a periodic box"""
    return force_eval("FIST", mm(WATER_FF, spme(25)) + subsys(9.865, WATER, colvar))


def ammonia(colvar):
    """64 molecules in a periodic box"""
    kinds = "    &KIND NH3\n      ELEMENT N\n    &END KIND\n    &KIND HC\n      ELEMENT H\n    &END KIND\n"
    force_field = (charges([("NH3", -1.14), ("HC", 0.38)]) + bend("HC", "NH3", "HC", 44.0, 109.5) + bond("NH3", "HC", 403.0, 1.04)
                   + lennard_jones([("NH3", "NH3", 0.2, 3.296), ("NH3", "HC", 0.0959, 1.848), ("HC", "HC", 0.046, 0.400)], 6.9))
    return force_eval("FIST", mm(force_field, spme(27)) + subsys(13.858, AMMONIA, kinds + colvar))


def ion_pair(colvar):
    """Na-Cl at 2.8 Angstrom"""
    force_field = (charges([("Na", 1.0), ("Cl", -1.0)])
                   + lennard_jones([("Na", "Na", 0.0, 1.0), ("Na", "Cl", 1.0, 2.6), ("Cl", "Cl", 0.0, 1.0)], 20.0)
                   + "      &SPLINE\n        RCUT_NB [angstrom] 20.0\n      &END SPLINE\n")
    topology = "    &TOPOLOGY\n      CONN_FILE_FORMAT OFF\n    &END TOPOLOGY\n"
    return force_eval("FIST", mm(force_field, NO_EWALD) + subsys(40.0, "      Na 0.0 0.0 0.0\n      Cl 2.8 0.0 0.0\n", topology + colvar))


def xtb_dimer(colvar):
    """Two water molecules with GFN1-xTB"""
    dft = ("  &DFT\n    &QS\n      EPS_DEFAULT 1.0E-12\n      METHOD XTB\n      &XTB\n        DO_EWALD T\n      &END XTB\n    &END QS\n"
           "    &SCF\n      EPS_SCF 1.0E-8\n      MAX_SCF 100\n      SCF_GUESS MOPAC\n    &END SCF\n  &END DFT\n")
    return force_eval("QUICKSTEP", dft + subsys(12.0, WATER_DIMER, colvar))


# --- collective variables, walls, fixed atoms ---
def colvar(kind, atoms):
    return f"    &COLVAR\n      &{kind}\n        ATOMS {atoms}\n      &END {kind}\n    &END COLVAR\n"


def walls(positions, unit="angstrom", kind="REFLECTIVE", options="      DO_HILLS F\n", metavar=""):
    """positions: {direction: position}"""
    text = f"  &FREE_ENERGY\n    &METADYN\n{options}      &METAVAR\n        COLVAR 1\n        SCALE 0.1\n{metavar}"
    for direction, position in positions.items():
        stiffness = "" if kind == "REFLECTIVE" else "            K 0.05\n"
        text += (f"        &WALL\n          POSITION [{unit}] {position}\n          TYPE {kind}\n          &{kind}\n"
                 f"            DIRECTION WALL_{direction}\n{stiffness}          &END {kind}\n        &END WALL\n")
    return text + ("      &END METAVAR\n      &PRINT\n        &COLVAR\n          COMMON_ITERATION_LEVELS 3\n          &EACH\n            MD 1\n"
                   "          &END EACH\n        &END COLVAR\n      &END PRINT\n    &END METADYN\n  &END FREE_ENERGY\n")


def fixed(which, components="XYZ"):
    return f"    &FIXED_ATOMS\n      COMPONENTS_TO_FIX {components}\n      LIST {which}\n    &END FIXED_ATOMS\n"


OO, OH, NN = colvar("DISTANCE", "1 16"), colvar("DISTANCE", "1 17"), colvar("DISTANCE", "1 217")
HOH, HOOH = colvar("ANGLE", "2 1 3"), colvar("TORSION", "2 1 4 5")
NVT = "    &THERMOSTAT\n      TYPE CSVR\n      &CSVR\n        TIMECON 100\n      &END CSVR\n    &END THERMOSTAT\n"
HILLS = "      DO_HILLS T\n      NT_HILLS 10\n      WW 1.0E-3\n"
LAGRANGE = HILLS + "      LAGRANGE T\n"
SPRING = "        LAMBDA 0.5\n        MASS 50.0\n"


def case(evaluation, bias, constraints="", which=(), components="", nvt=False):
    return {"evaluation": evaluation, "bias": bias, "constraints": constraints, "which": list(which), "components": components,
            "nvt": nvt}


# name: force evaluation, metadynamics, constraints, numbers and components of the fixed atoms
BOTH = {"MINUS": 3.5, "PLUS": 3.7}  # the O-O distance at the start is 3.62 Angstrom
SYSTEMS = {
    "ion_pair": case(ion_pair(colvar("DISTANCE", "1 2")), walls({"MINUS": 2.4, "PLUS": 2.9})),
    "ion_pair_fixed_cl": case(ion_pair(colvar("DISTANCE", "1 2")), walls({"MINUS": 2.4, "PLUS": 2.9}), fixed("2"), [2], "xyz"),
    "water_oo_wall_above": case(water(OO), walls({"PLUS": 3.5})),
    "water_oo_two_walls": case(water(OO), walls(BOTH)),
    "water_oh_two_walls": case(water(OH), walls({"MINUS": 3.1, "PLUS": 3.4})),
    "water_hoh_angle": case(water(HOH), walls({"PLUS": 110.0}, "deg")),
    "water_oo_fixed_o": case(water(OO), walls(BOTH), fixed("1"), [1], "xyz"),
    "water_oo_fixed_o_z": case(water(OO), walls(BOTH), fixed("1", "Z"), [1], "z"),
    "water_oh_fixed_o_x": case(water(OH), walls({"MINUS": 3.1, "PLUS": 3.4}), fixed("1", "X"), [1], "x"),
    "water_oo_nvt": case(water(OO), walls(BOTH), nvt=True),
    "water_oo_hills": case(water(OO), walls(BOTH, options=HILLS)),
    "water_oo_lagrange": case(water(OO), walls(BOTH, options=LAGRANGE, metavar=SPRING)),
    "ammonia_nn_two_walls": case(ammonia(NN), walls({"MINUS": 2.95, "PLUS": 3.25})),
    "ammonia_nn_fixed_n": case(ammonia(NN), walls({"MINUS": 2.95, "PLUS": 3.25}), fixed("217"), [217], "xyz"),
    "xtb_dimer_oo_two_walls": case(xtb_dimer(colvar("DISTANCE", "1 4")), walls({"MINUS": 2.8, "PLUS": 2.9})),
    "xtb_dimer_torsion": case(xtb_dimer(HOOH), walls({"MINUS": -120.0, "PLUS": 120.0}, "deg")),
}
# no reflective wall: nothing may change
CONTROLS = {
    "control_water_quadratic_walls": case(water(OO), walls(BOTH, kind="QUADRATIC")),
    "control_water_quadratic_walls_fixed_o": case(water(OO), walls(BOTH, kind="QUADRATIC"), fixed("1"), [1], "xyz"),
    "control_water_quartic_walls": case(water(OO), walls(BOTH, kind="QUARTIC")),
    "control_water_hills": case(water(OO), walls({}, options=HILLS)),
    "control_water_lagrange": case(water(OO), walls({}, options=LAGRANGE, metavar=SPRING)),
    "control_water_wall_not_reached": case(water(OO), walls({"PLUS": 9.0})),
    "control_xtb_dimer_quadratic_walls": case(xtb_dimer(colvar("DISTANCE", "1 4")), walls({"MINUS": 2.8, "PLUS": 2.9}, kind="QUADRATIC")),
}


# --- one collision without forces: velocity of the collective variable and kinetic energy before and after ---
def free_atoms(names, positions, velocities, colvar):
    """Atoms without forces, positions in Angstrom, velocities in atomic units"""
    kinds = sorted(set(names))
    pairs = [(a, b, 0.0, 1.0) for k, a in enumerate(kinds) for b in kinds[k:]]
    coordinates = "".join(f"      {name} {x} {y} {z}\n" for name, (x, y, z) in zip(names, positions))
    extra = "    &TOPOLOGY\n      CONN_FILE_FORMAT OFF\n    &END TOPOLOGY\n    &VELOCITY\n"
    extra += "".join(f"      {x} {y} {z}\n" for x, y, z in velocities) + "    &END VELOCITY\n"
    return force_eval("FIST", mm(charges([(kind, 0.0) for kind in kinds]) + lennard_jones(pairs, 9.0), NO_EWALD)
                      + subsys(20.0, coordinates, extra + colvar))


def difference_of_distances():
    """d(1,2) - d(2,3): atom 2 occurs in both distances"""
    parts = "".join(f"        &COLVAR\n          &DISTANCE\n            ATOMS {a}\n          &END DISTANCE\n        &END COLVAR\n" for a in ("1 2", "2 3"))
    return ("    &COLVAR\n      &COMBINE_COLVAR\n        ERROR_LIMIT 1.0E-9\n        FUNCTION CV1-CV2\n        VARIABLES CV1 CV2\n" + parts
            + "      &END COMBINE_COLVAR\n    &END COLVAR\n")


PAIR = colvar("DISTANCE", "1 2")
V_PAIR = [(0.0003, 0.0, 0.0), (0.0010, 0.0, 0.0)]
DIAGONAL = [(0.0, 0.0, 0.0), (2.0, 2.0, 0.0)]  # distance 2.8284 Angstrom
BENT = [(0.95, 0.0, 0.0), (0.0, 0.0, 0.0), (-0.24, 0.92, 0.0)]
V_BENT = [(0.0004, -0.0009, 0.0002), (0.0002, 0.0003, -0.0001), (-0.0010, -0.0005, 0.0003)]
COLLISIONS = {
    "collision_na_cl_fixed_y": case(free_atoms(["Na", "Cl"], DIAGONAL, V_PAIR, PAIR), walls({"PLUS": 2.85}), fixed("1", "Y"), [1], "y"),
    "collision_na_cl": case(free_atoms(["Na", "Cl"], DIAGONAL, V_PAIR, PAIR), walls({"PLUS": 2.85})),
    "collision_na_cl_starts_behind_wall": case(free_atoms(["Na", "Cl"], DIAGONAL, V_PAIR, PAIR), walls({"PLUS": 2.80})),
    "collision_na_cl_wall_below": case(free_atoms(["Na", "Cl"], DIAGONAL, V_PAIR[::-1], PAIR), walls({"MINUS": 2.80})),
    "collision_h_i": case(free_atoms(["H", "I"], DIAGONAL, V_PAIR, PAIR), walls({"PLUS": 2.85})),
    "collision_equal_masses_na_na": case(free_atoms(["Na", "Na"], DIAGONAL, V_PAIR, PAIR), walls({"PLUS": 2.85})),
    "collision_angle_h_o_h": case(free_atoms(["H", "O", "H"], BENT, V_BENT, colvar("ANGLE", "1 2 3")), walls({"PLUS": 106.0}, "deg")),
    "collision_difference_of_distances_h_o_cl": case(free_atoms(["H", "O", "Cl"], BENT, V_BENT, difference_of_distances()), walls({"PLUS": 0.01})),
}
for name, c in COLLISIONS.items():
    c["velocities"] = V_BENT if "angle" in name or "difference" in name else V_PAIR[::-1] if name.endswith("below") else V_PAIR
# --- NVE runs with different masses, several hits; rigid molecules and the core-shell model are listed as well ---
RIGID = "    &G3X3\n      ATOMS 1 2 3\n      DISTANCES [angstrom] 1.0 1.0 1.633\n      MOLECULE 1\n    &END G3X3\n"
CORE_SHELL = ("      &SHELL Cl\n        CORE_CHARGE 1.0\n        MASS_FRACTION 0.1\n        SHELL_CHARGE -2.0\n        SPRING [eV*angstrom^-2] 70.0\n"
              "      &END SHELL\n")
WALLS = {"energy_water_hoh_angle": ({"PLUS": 110.0}, "deg"), "energy_xtb_dimer_torsion": ({"MINUS": -120.0, "PLUS": 120.0}, "deg"),
         "energy_ion_pair": ({"MINUS": 2.4, "PLUS": 2.9}, "angstrom"), "energy_ion_pair_fixed_cl": ({"MINUS": 2.4, "PLUS": 2.9}, "angstrom"),
         "energy_ion_pair_core_shell_cl": ({"MINUS": 2.4, "PLUS": 2.9}, "angstrom"),
         "energy_ion_pair_core_shell_na_cl": ({"MINUS": 2.4, "PLUS": 2.9}, "angstrom"),
         "energy_water_oh_two_walls": ({"MINUS": 3.1, "PLUS": 3.4}, "angstrom"), "energy_water_oo_two_walls": (BOTH, "angstrom"),
         "energy_rigid_water_oh_two_walls": ({"MINUS": 3.1, "PLUS": 3.4}, "angstrom")}
ENERGY = {
    "energy_ion_pair": case(ion_pair(PAIR), walls(*WALLS["energy_ion_pair"])),
    "energy_ion_pair_fixed_cl": case(ion_pair(PAIR), walls(*WALLS["energy_ion_pair_fixed_cl"]), fixed("2"), [2], "xyz"),
    "energy_ion_pair_core_shell_cl": case(ion_pair(PAIR).replace("      &CHARGE\n        ATOM Cl\n        CHARGE -1.0\n      &END CHARGE\n", "")
                                          .replace("      &SPLINE\n", CORE_SHELL + "      &SPLINE\n"), walls(*WALLS["energy_ion_pair_core_shell_cl"])),
    "energy_ion_pair_core_shell_na_cl": case(ion_pair(PAIR).replace(charges([("Na", 1.0), ("Cl", -1.0)]), "").replace(
        "      &SPLINE\n", CORE_SHELL + CORE_SHELL.replace("SHELL Cl", "SHELL Na").replace("CHARGE -2.0", "CHARGE 2.0").replace("CORE_CHARGE 1.0", "CORE_CHARGE -1.0")
        + "      &SPLINE\n"), walls(*WALLS["energy_ion_pair_core_shell_na_cl"])),
    "energy_water_oh_two_walls": case(water(OH), walls(*WALLS["energy_water_oh_two_walls"])),
    "energy_water_hoh_angle": case(water(HOH), walls(*WALLS["energy_water_hoh_angle"])),
    "energy_xtb_dimer_torsion": case(xtb_dimer(HOOH), walls(*WALLS["energy_xtb_dimer_torsion"])),
    "energy_water_oo_two_walls": case(water(OO), walls(*WALLS["energy_water_oo_two_walls"])),
    "energy_rigid_water_oh_two_walls": case(water(OH), walls(*WALLS["energy_rigid_water_oh_two_walls"]), "    CONSTRAINT_INIT T\n    SHAKE_TOLERANCE 1.0E-10\n" + RIGID),
}
for name, c in ENERGY.items():
    c["walls"], c["unit"] = WALLS[name]
LONG_RUN = 2000  # MD steps


def motion(c, steps=N_STEPS, interval=PRINT_INTERVAL, unit=""):
    text = "&MOTION\n"
    if c["constraints"]:
        text += f"  &CONSTRAINT\n{c['constraints']}  &END CONSTRAINT\n"
    text += c["bias"]
    text += f"  &MD\n    ENSEMBLE {'NVT' if c['nvt'] else 'NVE'}\n    STEPS {steps}\n    TEMPERATURE 300\n    TIMESTEP {TIME_STEP}\n"
    text += (NVT if c["nvt"] else "") + "  &END MD\n"
    text += "  &PRINT\n    &RESTART OFF\n    &END RESTART\n    &RESTART_HISTORY OFF\n    &END RESTART_HISTORY\n"
    for name in ("TRAJECTORY", "VELOCITIES"):
        text += f"    &{name} ON\n      FORMAT XYZ\n{unit if name == 'VELOCITIES' else ''}      &EACH\n        MD {interval}\n      &END EACH\n    &END {name}\n"
    return text + "  &END PRINT\n&END MOTION\n"


def main():
    options = {**{name: {} for name in (*SYSTEMS, *CONTROLS)}, **{name: {"steps": LONG_RUN, "interval": 100} for name in ENERGY},
               **{name: {"steps": 40, "interval": 1, "unit": "      UNIT m*s^-1\n"} for name in COLLISIONS}}
    for name, c in {**SYSTEMS, **CONTROLS, **COLLISIONS, **ENERGY}.items():
        folder = HERE / "inputs" / name
        folder.mkdir(parents=True, exist_ok=True)
        text = "&GLOBAL\n  PRINT_LEVEL LOW\n  PROJECT run\n  RUN_TYPE MD\n&END GLOBAL\n\n"
        (folder / "run.inp").write_text(text + motion(c, **options[name]) + "\n" + c["evaluation"])


if __name__ == "__main__":
    main()
