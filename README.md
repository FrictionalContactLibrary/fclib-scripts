# fclib-scripts

Scripts that generate the frictional contact problems of
[FCLIB](https://frictionalcontactlibrary.github.io/index.html), an open collection of 3D frictional
contact problems stored in HDF5. The problems themselves are in
[fclib-library](https://github.com/FrictionalContactLibrary/fclib-library), and the C library that
reads and writes them is [fclib](https://github.com/FrictionalContactLibrary/fclib).

<table>
<tr>
<td width="25%"><a href="Chrono/README.md"><img src="Chrono/Global/Wall/Wall.png" alt="Chrono Wall"></a></td>
<td width="25%"><a href="Chrono/README.md"><img src="Chrono/Global/FEA_Tire/FEA_Tire.png" alt="Chrono FEA_Tire"></a></td>
<td width="25%"><a href="siconos/README.md"><img src="siconos/Global/PrimitiveSoup/PrimitiveSoup.png" alt="Siconos PrimitiveSoup"></a></td>
<td width="25%"><a href="siconos/README.md"><img src="siconos/Local/Chute/Chute.png" alt="Siconos Chute"></a></td>
</tr>
<tr>
<td><a href="LMGC90/README.md"><img src="LMGC90/Local/RIGID_3D/Aqueduc_PR/Aqueduc_PR.png" alt="LMGC90 Aqueduct"></a></td>
<td><a href="LMGC90/README.md"><img src="LMGC90/Local/mecaMAILx_3D/LowWall/LowWall_FEM.png" alt="LMGC90 LowWall"></a></td>
<td><a href="siconos/README.md"><img src="siconos/GlobalRolling/SpheresPile/SpheresPile.png" alt="Siconos SpheresPile"></a></td>
<td><a href="Chrono/README.md"><img src="Chrono/Global/Cluster/Cluster.png" alt="Chrono Cluster"></a></td>
</tr>
</table>

## What is a frictional contact problem?

The algebraic problem solved at each step of a mechanical simulation with contact and Coulomb
friction, after the time and space discretizations. It is a second-order cone complementarity
problem. FCLIB stores three forms of it:

- **global** (`fclib_global`): `M v = f + H r`, `u = Hᵀ v + w`, with `(u, r)` in the Coulomb
  complementarity set, the velocities (or displacements) `v` and the contact reactions `r` as unknowns;
- **global with rolling friction**: the same, with a rolling friction cone (5 unknowns per contact);
- **local** (`fclib_local`): the reduced problem `u = W r + q` on the contact unknowns only.

Each file may store a solution and initial guesses. For the format, see V. Acary, M. Brémond,
T. Koziara, F. Pérignon, *FCLIB: a collection of discrete 3D Frictional Contact problems*,
Technical Report RT-0444, INRIA, 2014 ([hal-00945820](https://hal.inria.fr/hal-00945820v2/document)).

## Collections

| Directory | Software | Problems | Forms | What is simulated |
|---|---|---|---|---|
| [Chrono](Chrono/README.md) | [Project Chrono](https://projectchrono.org) + Siconos solvers | 240 in 8 scenes | global | rigid multibody scenes (walls, towers, granular flows, triangle meshes, convex hulls) and FEM solids in contact (tetrahedral beams, a tire) |
| [siconos](siconos/README.md) | [Siconos](https://github.com/siconos/siconos) + Bullet | about 1100 global, 570 rolling, 900 local | global, rolling, local | granular flows and stacks of rigid bodies: spheres, capsules, Kaplas, polyhedra, primitive soups, chutes |
| [LMGC90](LMGC90/README.md) | [LMGC90](https://git-xen.lmgc.univ-montp2.fr/lmgc90/lmgc90_user) + Siconos solvers | 384 local, 50 global | local, global | masonry (aqueduct, bridge), granular samples, FEM cubes and walls (H8) |

Each directory has its README, with a gallery of the scenes, the size of the problems (dofs,
contacts, friction coefficients) and how to generate them again.

## Layout

    Chrono/    scripts driving the Chrono demos (sources in Chrono, branch feature/siconos_numerics)
    siconos/   Siconos mechanics scripts: Global/, GlobalRolling/, Local/, tools/
    LMGC90/    LMGC90 samples (DATBOX) and command scripts: Global/, Local/, 2cubes/

The generated `.hdf5` files are not committed here: they go to fclib-library.

## Adding a collection

1. Add the scripts in `<software>/<Form>/<Scene>/`, with the parameters needed to run them again.
2. Name the files `<Software>_<Scene>-ndof-<n>-nc-<nc>-<step>.hdf5` (global) and store the solution
   when it is known.
3. Add a picture `<Scene>.png` of the scene and a line in the README of the software directory.
4. Copy the problems into fclib-library, `Global|Local|RollingGlobal/<software>/<Scene>/`.
