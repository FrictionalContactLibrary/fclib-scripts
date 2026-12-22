# LMGC90 collections

Frictional contact problems generated with [LMGC90](https://git-xen.lmgc.univ-montp2.fr/lmgc90/lmgc90_user)
(pylmgc90, NSCD time stepping), dumped in FCLIB format. The problem files are in
[fclib-library](https://github.com/FrictionalContactLibrary/fclib-library) under `Local/LMGC90` and
`Global/LMGC90`. Rigid bodies (`RIGID_3D`: polyhedra, spheres, masonry blocks) and deformable bodies
meshed by finite elements (`mecaMAILx_3D`: H8 hexahedra) are both covered.

The pictures come from fclib-library.

## Local

<table>
<tr>
<td width="33%"><a href="Local/RIGID_3D/Aqueduc_PR/Aqueduc_PR.png"><img src="Local/RIGID_3D/Aqueduc_PR/Aqueduc_PR.png" alt="Aqueduct_PR"></a></td>
<td width="33%"><a href="Local/RIGID_3D/Bridge_PR/Bridge_PR.png"><img src="Local/RIGID_3D/Bridge_PR/Bridge_PR.png" alt="Bridge_PR"></a></td>
<td width="33%"><a href="Local/RIGID_3D/100_PR_PerioBox/100_PR_PerioBox.png"><img src="Local/RIGID_3D/100_PR_PerioBox/100_PR_PerioBox.png" alt="100_PR_PerioBox"></a></td>
</tr>
<tr>
<td><b>Aqueduct_PR</b> (<code>Local/RIGID_3D/Aqueduc_PR</code>): static equilibrium of the masonry of a Roman aqueduct.<br>10 problems, 4387-4811 contacts, μ = 0.8, 0.95.</td>
<td><b>Bridge_PR</b> (<code>Local/RIGID_3D/Bridge_PR</code>): static equilibrium of a small unstable masonry bridge.<br>50 problems, 70-108 contacts, μ = 0.9, 1.15.</td>
<td><b>100_PR_PerioBox</b> (<code>Local/RIGID_3D/100_PR_PerioBox</code>): stacking of 100 regular polyhedra with periodic boundary conditions.<br>99 problems, 14-578 contacts, μ = 0.3, 0.5.</td>
</tr>
<tr>
<td><a href="Local/RIGID_3D/945_SP_Box_PL/945_SP_Box_PL.png"><img src="Local/RIGID_3D/945_SP_Box_PL/945_SP_Box_PL.png" alt="945_SP_Box_PL"></a></td>
<td><a href="Local/mecaMAILx_3D/cubes_H8_5/Cubes_H8_5.png"><img src="Local/mecaMAILx_3D/cubes_H8_5/Cubes_H8_5.png" alt="Cubes_H8"></a></td>
<td><a href="Local/mecaMAILx_3D/LowWall/LowWall_FEM.png"><img src="Local/mecaMAILx_3D/LowWall/LowWall_FEM.png" alt="LowWall_FEM"></a></td>
</tr>
<tr>
<td><b>945_SP_Box_PL</b> (<code>Local/RIGID_3D/945_SP_Box_PL</code>): 945 spheres stacked in a box under gravity.<br>60 problems, 2322-5037 contacts, μ = 0, 0.8.</td>
<td><b>Cubes_H8</b> (<code>Local/mecaMAILx_3D/cubes_H8_2</code>, <code>_5</code>, <code>_20</code>): compression of two elastic cubes meshed by 2³, 5³ or 20³ H8 elements.<br>115 problems, 2-388 contacts, μ = 0.3.</td>
<td><b>LowWall_FEM</b> (<code>Local/mecaMAILx_3D/LowWall</code>): shear test on a low wall meshed by H8 elements.<br>50 problems, 624-688 contacts, μ = 0.53, 0.83.</td>
</tr>
</table>

`Local/RIGID_3D/simple_cube` is a small test scene.

## Global

| Directory | Library collection | Scene | problems | ndof | contacts |
|---|---|---|---|---|---|
| `Global/Cube_H8` | `Global/LMGC90/cubes_H8` | the two H8 cubes in compression, as in the Local one ([picture](Local/mecaMAILx_3D/cubes_H8_5/Cubes_H8_5.png)), μ = 0.3 | 50 | 162 | 3-9 |
| `Global/LowWall` | - | the low wall shear test in the global formulation ([picture](Local/mecaMAILx_3D/LowWall/LowWall_FEM.png)) | - | - | - |
| `Global/100_PR_PerioBox` | - | the periodic box of polyhedra in the global formulation ([picture](Local/RIGID_3D/100_PR_PerioBox/100_PR_PerioBox.png)) | - | - | - |

`2cubes/` compares the LMGC90 solver with the Siconos global (`LMGC90+SN_globalac`) and local
(`LMGC90+SN_localac`) alternating Newton solvers on two cubes.

## How to generate

Each directory holds an LMGC90 sample: `DATBOX/` (bodies, materials, models, contact laws and
initial state), optionally a `gen_sample.py` that writes `DATBOX/`, and a `command.py` or
`command_sn.py` that runs the simulation, solving each step with the Siconos numerics solvers
through pylmgc90 (`SiconosNumerics_SetParameters`, `SiconosNumerics_ExSolver`), which dump the
problems. `rename.py` gives the files their FCLIB names.

    cd Global/Cube_H8
    python gen_sample.py      # writes DATBOX/
    python command_sn.py      # simulation; FCLIB files written during the run
    python rename.py

This needs pylmgc90 built with Siconos numerics.
