## current master

| system | motion of the fixed atom (Å) | difference between MPI ranks (bohr or rad) | change of the conserved quantity (mHa) |
|---|---|---|---|
| ion_pair | - | 0.000000 | 18.677 **wrong** |
| ion_pair_fixed_cl | 1.606304 **wrong** | 0.087890 **wrong** | 148.005 **wrong** |
| water_oo_wall_above | - | 0.896790 **wrong** | -0.177 |
| water_oo_two_walls | - | 0.356360 **wrong** | -0.178 |
| water_oh_two_walls | - | 0.421650 **wrong** | 1.955 **wrong** |
| water_hoh_angle | - | 0.000000 | 1159.126 **wrong** |
| water_oo_fixed_o | 0.102648 **wrong** | 0.000000 | -0.374 |
| water_oo_fixed_o_z | 0.126408 **wrong** | 0.117640 **wrong** | -0.853 |
| water_oh_fixed_o_x | 0.476144 **wrong** | 0.000000 | 9.390 **wrong** |
| water_oo_nvt | - | 0.351870 **wrong** | -0.196 |
| water_oo_hills | - | 0.272300 **wrong** | 38.975 |
| water_oo_lagrange | - | 0.000000 | 33.685 |
| ammonia_nn_two_walls | - | 0.000000 | -0.038 |
| ammonia_nn_fixed_n | 0.069282 **wrong** | 0.000000 | -0.252 |
| xtb_dimer_oo_two_walls | - | 0.000000 | 0.014 |
| xtb_dimer_torsion | - | 0.000000 | 11.455 **wrong** |
| control_water_quadratic_walls | - | 0.000000 | -0.177 |
| control_water_quadratic_walls_fixed_o | 0.000000 | 0.000000 | -0.126 |
| control_water_quartic_walls | - | 0.000000 | -0.177 |
| control_water_hills | - | 0.000000 | 39.780 |
| control_water_lagrange | - | 0.000000 | 13.441 |
| control_water_wall_not_reached | - | 0.000000 | -0.177 |
| control_xtb_dimer_quadratic_walls | - | 0.000000 | 0.010 |

current_master: systems wrong 13 of 16, controls wrong 0 of 7

## pull request

| system | motion of the fixed atom (Å) | difference between MPI ranks (bohr or rad) | change of the conserved quantity (mHa) |
|---|---|---|---|
| ion_pair | - | 0.000000 | -0.000 |
| ion_pair_fixed_cl | 0.000000 | 0.000000 | -0.001 |
| water_oo_wall_above | - | 0.000000 | -0.177 |
| water_oo_two_walls | - | 0.000000 | -0.178 |
| water_oh_two_walls | - | 0.000000 | -0.051 |
| water_hoh_angle | - | 0.000000 | -0.319 |
| water_oo_fixed_o | 0.000000 | 0.000000 | -0.125 |
| water_oo_fixed_o_z | 0.000000 | 0.000000 | -0.178 |
| water_oh_fixed_o_x | 0.000000 | 0.000000 | -0.254 |
| water_oo_nvt | - | 0.000000 | -0.196 |
| water_oo_hills | - | 0.000000 | 38.975 |
| water_oo_lagrange | - | 0.000000 | 33.685 |
| ammonia_nn_two_walls | - | 0.000000 | -0.038 |
| ammonia_nn_fixed_n | 0.000000 | 0.000000 | -0.030 |
| xtb_dimer_oo_two_walls | - | 0.000000 | 0.014 |
| xtb_dimer_torsion | - | 0.000000 | 0.027 |
| control_water_quadratic_walls | - | 0.000000 | -0.177 |
| control_water_quadratic_walls_fixed_o | 0.000000 | 0.000000 | -0.126 |
| control_water_quartic_walls | - | 0.000000 | -0.177 |
| control_water_hills | - | 0.000000 | 39.780 |
| control_water_lagrange | - | 0.000000 | 13.441 |
| control_water_wall_not_reached | - | 0.000000 | -0.177 |
| control_xtb_dimer_quadratic_walls | - | 0.000000 | 0.010 |

pull_request: systems wrong 0 of 16, controls wrong 0 of 7

## One collision without forces, current master

Velocity of the collective variable before -> after, kinetic energy after / before

| system | 1 rank | 2 ranks | 4 ranks |
|---|---|---|---|
| collision_na_cl_fixed_y | 1091.0487 -> -553.8145, 0.84657177 **wrong** | 1091.0487 -> -1258.7559, 1.01800078 **wrong** | 1091.0487 -> -1258.7559, 1.01800078 **wrong** |
| collision_na_cl | 1091.0487 -> -1091.0487, 0.84657177 **wrong** | 1091.0487 -> -2026.2334, 1.01800078 **wrong** | 1091.0487 -> -2026.2334, 1.01800078 **wrong** |
| collision_na_cl_starts_behind_wall | 1082.8519 -> -1082.8519, 0.84886846 **wrong** | reflections: 7 **wrong** | reflections: 7 **wrong** |
| collision_na_cl_wall_below | -1071.2694 -> 1071.2694, 1.21199357 **wrong** | -1071.2694 -> 1989.5004, 1.63056779 **wrong** | -1071.2694 -> 1989.5004, 1.63056779 **wrong** |
| collision_h_i | 1091.0487 -> -1091.0487, 0.54208164 **wrong** | 1091.0487 -> -2026.2334, 0.49921025 **wrong** | 1091.0487 -> -2026.2334, 0.49921025 **wrong** |
| collision_equal_masses_na_na | 1091.0487 -> -1091.0487, 1.00000000 | 1091.0487 -> -2026.2334, 1.27941191 **wrong** | 1091.0487 -> -2026.2334, 1.27941191 **wrong** |
| collision_angle_h_o_h | 5911.2814 -> -5911.2814, 7.33049371 **wrong** | 5911.2814 -> -5911.2814, 7.33049371 **wrong** | 5911.2814 -> -5911.2814, 7.33049371 **wrong** |
| collision_difference_of_distances_h_o_cl | 1448.7494 -> -1876.1856, 1.06047918 **wrong** | 1448.7494 -> -1876.1856, 1.06047918 **wrong** | 1448.7494 -> -1876.1856, 1.06047918 **wrong** |

current_master: collisions wrong 8 of 8

## One collision without forces, pull request

Velocity of the collective variable before -> after, kinetic energy after / before

| system | 1 rank | 2 ranks | 4 ranks |
|---|---|---|---|
| collision_na_cl_fixed_y | 1091.0487 -> -1091.0487, 1.00000001 | 1091.0487 -> -1091.0487, 1.00000001 | 1091.0487 -> -1091.0487, 1.00000001 |
| collision_na_cl | 1091.0487 -> -1091.0487, 1.00000001 | 1091.0487 -> -1091.0487, 1.00000001 | 1091.0487 -> -1091.0487, 1.00000001 |
| collision_na_cl_starts_behind_wall | 1082.8519 -> -1082.8519, 1.00000001 | 1082.8519 -> -1082.8519, 1.00000001 | 1082.8519 -> -1082.8519, 1.00000001 |
| collision_na_cl_wall_below | -1071.2694 -> 1071.2694, 0.99999999 | -1071.2694 -> 1071.2694, 0.99999999 | -1071.2694 -> 1071.2694, 0.99999999 |
| collision_h_i | 1091.0487 -> -1091.0487, 1.00000000 | 1091.0487 -> -1091.0487, 1.00000000 | 1091.0487 -> -1091.0487, 1.00000000 |
| collision_equal_masses_na_na | 1091.0487 -> -1091.0487, 1.00000000 | 1091.0487 -> -1091.0487, 1.00000000 | 1091.0487 -> -1091.0487, 1.00000000 |
| collision_angle_h_o_h | 5911.2814 -> -5911.2814, 1.00000000 | 5911.2814 -> -5911.2814, 1.00000000 | 5911.2814 -> -5911.2814, 1.00000000 |
| collision_difference_of_distances_h_o_cl | 1448.7494 -> -1448.7494, 1.00000000 | 1448.7494 -> -1448.7494, 1.00000000 | 1448.7494 -> -1448.7494, 1.00000000 |

pull_request: collisions wrong 0 of 8

## NVE runs of 500 fs, current master

| system | hits | change of the conserved quantity (mHa) | largest change (mHa) | largest distance behind a wall (Å or degrees) |
|---|---|---|---|---|
| energy_ion_pair | 55 | 617.419 | 907.763 | 0.026 |
| energy_ion_pair_fixed_cl | 154 | 7765.060 | 7765.061 | 0.076 |
| energy_ion_pair_core_shell_cl | 78 | 9416.135 | 9427.932 | 0.049 |
| energy_ion_pair_core_shell_na_cl | 6 | -0.017 | 0.039 | 0.286 |
| energy_water_oh_two_walls | 25 | 41.277 | 67.902 | 0.010 |
| energy_water_hoh_angle | 33 (stops after 1425 of 2000 steps) | 5665.901 | 5759.435 | 1.668 |
| energy_xtb_dimer_torsion | 4 | 10.733 | 11.457 | 1.340 |
| energy_water_oo_two_walls | 11 | 4.582 | 5.041 | 0.002 |
| energy_rigid_water_oh_two_walls | 22 | 18.402 | 29.760 | 0.008 |

## NVE runs of 500 fs, pull request

| system | hits | change of the conserved quantity (mHa) | largest change (mHa) | largest distance behind a wall (Å or degrees) |
|---|---|---|---|---|
| energy_ion_pair | 10 | -0.000 | 0.131 | 0.001 |
| energy_ion_pair_fixed_cl | 8 | -0.000 | 0.099 | 0.002 |
| energy_ion_pair_core_shell_cl | 85 | 596.821 | 601.535 | 0.019 |
| energy_ion_pair_core_shell_na_cl | 6 | -0.017 | 0.039 | 0.286 |
| energy_water_oh_two_walls | 27 | -1.185 | 1.579 | 0.009 |
| energy_water_hoh_angle | 38 | 1.073 | 1.995 | 0.787 |
| energy_xtb_dimer_torsion | 6 | 0.011 | 0.055 | 1.162 |
| energy_water_oo_two_walls | 12 | -0.112 | 0.428 | 0.003 |
| energy_rigid_water_oh_two_walls | 40 | -3.664 | 3.665 | 0.007 |

outputs_current_master_np1 and outputs_pull_request_np1: 7 of 7 controls identical
- water_oo_wall_above: 0.000000
- water_oo_two_walls: 0.000000
- water_oo_nvt: 0.000000
- water_oo_hills: 0.000000
- water_oo_lagrange: 0.000000
- ammonia_nn_two_walls: 0.000000
- xtb_dimer_oo_two_walls: 0.000000

outputs_current_master_np2 and outputs_pull_request_np2: 7 of 7 controls identical

outputs_current_master_np4 and outputs_pull_request_np4: 7 of 7 controls identical

