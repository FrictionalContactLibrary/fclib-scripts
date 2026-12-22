# Chrono collection (global formulation)

240 frictional contact problems in the **global** formulation (FCLIB `globalFrictionContactProblem`),
taken from simulations with [Project Chrono](https://projectchrono.org) of rigid bodies, granular
packings, triangle meshes and finite element solids. Each problem comes with the solution computed
by Siconos.

Chrono runs its NSC (nonsmooth contact) dynamics with linearized implicit Euler time stepping. At
each step, the new solver class `ChSolverSiconos` sends the friction-contact problem to the Siconos
`gfc3d` solvers. Each problem is written to an FCLIB file before it is solved, and the Siconos
solution is stored in the file when the solve converged.

The scenes come from the Chrono demos, run without their Irrlicht window and restricted to what
`ChSolverSiconos` supports for now: frictional contacts only (no joints, no rolling friction, no
contact compliance).

## Gallery

Bodies are colored by their speed and FE meshes by their node speed. The small dots are the contact
points, colored by log10 of the contact force. Each problem `Chrono_<Scene>-...-<step>.hdf5` comes
with the same picture taken at its own time step.

<table>
<tr>
<td width="50%"><a href="Global/Wall/Wall.png"><img src="Global/Wall/Wall.png" alt="Wall"></a></td>
<td width="50%"><a href="Global/Jenga/Jenga.png"><img src="Global/Jenga/Jenga.png" alt="Jenga"></a></td>
</tr>
<tr>
<td><b>Wall</b>: 150 bricks in 10 staggered rows hit by a heavy ball at 16 m/s.<br>906 dofs, 1463-1665 contacts.</td>
<td><b>Jenga</b>: tower of 24 beams in 12 crossed layers pushed by a ball.<br>150 dofs, 172-190 contacts.</td>
</tr>
<tr>
<td><a href="Global/Stack/Stack.png"><img src="Global/Stack/Stack.png" alt="Stack"></a></td>
<td><a href="Global/Emitter/Emitter.png"><img src="Global/Emitter/Emitter.png" alt="Emitter"></a></td>
</tr>
<tr>
<td><b>Stack</b>: 15 cubes, the top one 100 times heavier, and a very dense sphere dropped beside them. Badly conditioned.<br>96 dofs, 60-61 contacts.</td>
<td><b>Emitter</b>: up to 200 random boxes poured onto a floor. The problem grows with the pile.<br>42-444 dofs, 4-422 contacts.</td>
</tr>
<tr>
<td><a href="Global/Cluster/Cluster.png"><img src="Global/Cluster/Cluster.png" alt="Cluster"></a></td>
<td><a href="Global/TrackShoes/TrackShoes.png"><img src="Global/TrackShoes/TrackShoes.png" alt="TrackShoes"></a></td>
</tr>
<tr>
<td><b>Cluster</b>: 200 random convex hulls and a sphere attracting each other by gravitation, with no floor and no fixed body.<br>852-1206 dofs, 1-1181 contacts.</td>
<td><b>TrackShoes</b>: 15 bulldozer track shoes (triangle meshes) and 20 spheres falling onto a floor.<br>210 dofs, 1-578 contacts.</td>
</tr>
<tr>
<td><a href="Global/FEA_Stack/FEA_Stack.png"><img src="Global/FEA_Stack/FEA_Stack.png" alt="FEA_Stack"></a></td>
<td><a href="Global/FEA_Tire/FEA_Tire.png"><img src="Global/FEA_Tire/FEA_Tire.png" alt="FEA_Tire"></a></td>
</tr>
<tr>
<td><b>FEA_Stack</b>: 9 deformable tetrahedral beams and an ANCF cable on a rigid floor.<br>5694 dofs, 115-1524 contacts.</td>
<td><b>FEA_Tire</b>: a tractor tire meshed with corotational tetrahedra, dropped onto a rigid floor.<br>10644 dofs, 32-824 contacts.</td>
</tr>
</table>

## Scenes

| Collection | Chrono demo | ndof | contacts | problems | without solution |
|---|---|---|---|---|---|
| Wall | `demo_MBS_bricks` | 906 | 1463-1665 | 30 | 0 |
| Jenga | `demo_MBS_bricks` | 150 | 172-190 | 30 | 0 |
| Stack | `demo_MBS_convergence` | 96 | 60-61 | 30 | 0 |
| Emitter | `demo_MBS_emitter` | 42-444 | 4-422 | 30 | 0 |
| Cluster | `demo_MBS_emit_cluster` | 852-1206 | 1-1181 | 30 | 0 |
| TrackShoes | `demo_MBS_collision_trimesh` | 210 | 1-578 | 30 | 1 |
| FEA_Stack | `demo_FEA_contacts_NSC` | 5694 | 115-1524 | 30 | 0 |
| FEA_Tire | `demo_FEA_contacts_NSC` | 10644 | 32-824 | 30 | 0 |
| FEA_Stack_Large | `demo_FEA_contacts_NSC`, 30 beams in 6 layers of 5 | 18798 | 2507-4261 | 7 | 0 |
| FEA_Tire_Fine | `demo_FEA_contacts_NSC`, fine tire mesh (`tractor_wheel_fine.INP`) | 27330 | 42-1484 | 8 | 0 |

FEA_Stack_Large (scene `fea_stack_large`, `NFILES=8 ./generate.sh fea_stack_large`) and
FEA_Tire_Fine (scene `fea_tire_fine`, `./generate.sh fea_tire_fine`) are separate sets of a few
large problems ([picture](Global/FEA_Stack_Large/FEA_Stack_Large.png),
[picture](Global/FEA_Tire_Fine/FEA_Tire_Fine.png)), about 16 MB per FEA_Tire_Fine file.
The first FEA_Stack_Large file, with a single contact, was removed.

Each problem's `description` field gives the full scene parameters (sizes, densities, mu, h,
time step number); `generation.log` in each `<Scene>_0/` repeats them.

## Mapping Chrono -> FCLIB global problem

Chrono assembles at each step the descriptor `H v - Cq' l = f`, `c = Cq v + b`, with N, U, V rows
for each contact. The FCLIB global problem is

    M v = q + H_fclib r,   with
    M = H     (mass + h^2 K + h R for FE meshes),   q = f = h F + M v_k,
    H_fclib = Cq'   (columns n, t1, t2 of each contact),   w = b (gap / h stabilization),
    mu = friction coefficient of the contact.

The unknowns are the global velocity `v` and the local impulses `r = l`.

## Files

The C++ sources (the `ChSolverSiconos` module and the demos `demo_SICONOS_fclib_scenes`, which
builds the scenes, and `demo_SICONOS_fclib_check`) are in Chrono, branch
`feature/siconos_numerics`, in `src/chrono_siconos/` and `src/demos/siconos/`
(commit 61d9049b29, on top of Chrono main).

    Chrono/
      README.md
      generate.sh               runs the scenes, checks the files, renders the PNGs, fills Global/
      tools/render_png.py       PNG illustrations from the VTK frames (pyvista, off screen)
      tools/collect_results.py  copies and renames the output of a scene into Global/
      Global/<Scene>/
        <Scene>.png             overview of the scene
        <Scene>_0/
          Chrono_<Scene>-ndof-<n>-nc-<nc>-<step>.hdf5   FCLIB problem (and its solution)
          Chrono_<Scene>-ndof-<n>-nc-<nc>-<step>.png    illustration of that step
          generation.log        log of the run (per-step contacts, iterations, error)
          check.log             re-read and re-solve check (see below)

As in the other collections of this repository, the `.hdf5` files and their `.png` illustrations
are not committed (`.gitignore`).

## How the problems were generated

Siconos NSGS (`SICONOS_GLOBAL_FRICTION_3D_NSGS`, 605) with tolerance 1e-5 and at most 10000
iterations, full error evaluated every 10 sweeps; a solve that does not converge is continued by
NSN_AC (607, 200 iterations at most) from the NSGS iterate. 30 problems per scene, spread evenly
over the steps with contacts.

Build Chrono (branch `feature/siconos_numerics`) with an installed Siconos built with FCLIB:

    cmake -S chrono -B build -DCH_ENABLE_MODULE_SICONOS=ON -DCMAKE_PREFIX_PATH=<siconos prefix> \
          -DEIGEN3_INCLUDE_DIR=<eigen 3.4> -DCH_ENABLE_MODULE_IRRLICHT=OFF
    cmake --build build --target demo_SICONOS_fclib_scenes demo_SICONOS_fclib_check

Then, with a Python that has pyvista:

    CHRONO_BUILD=<build> PYTHON=<python> ./generate.sh            # all scenes
    CHRONO_BUILD=<build> PYTHON=<python> ./generate.sh wall stack  # some of them

Scenes of the demo: wall, jenga, stack, emitter, cluster, trimesh (-> TrackShoes), fea_stack,
fea_tire.

## Check

`check.log` gives for each file: ndof, contacts, the error of the stored solution recomputed with
`gfc3d_compute_error` (-1: no solution), and a solve from zero with NSGS (1e-5, 10000 iterations).

| Collection | stored error > 1e-5 | NSGS from zero does not converge | mean NSGS iterations |
|---|---|---|---|
| Wall | 0 | 0 | 2757 |
| Jenga | 0 | 0 | 2255 |
| Stack | 0 | 7 | 9511 |
| Emitter | 0 | 0 | 4984 |
| Cluster | 8 (max 1.04e-5) | 7 | 7816 |
| TrackShoes | 0 | 2 | 7808 |
| FEA_Stack | 30 (max 5.5e-5) | 0 | 630 |
| FEA_Tire | 14 (max 1.2e-5) | 0 | 8933 |
| FEA_Stack_Large | 7 (max 1.5e-5) | 0 | 6967 |
| FEA_Tire_Fine | 5 (max 1.2e-5) | 0 | 8317 |

Notes:
- The stored errors above 1e-5 (Cluster, FEA_Stack, FEA_Tire, FEA_Stack_Large, FEA_Tire_Fine) come from solves that NSGS reported
  as converged (info = 0) with its own error measure; the global error recomputed from the file
  with `gfc3d_compute_error` is larger (up to 5.5e-5 for FEA_Stack). These solves were not passed
  to the NSN_AC fallback.
- The mean NSGS iterations count the solves that hit the 10000 limit.
- Stack, Cluster and TrackShoes are hard for NSGS from a zero initial guess (badly conditioned mass ratio,
  many redundant contacts). With several contact points per face, the reactions are not unique:
  two accepted solutions may differ.
- Emitter, Cluster and TrackShoes are run without the explicit gyroscopic term, as in the original
  Chrono demos (it makes the angular velocity of elongated bodies blow up).
