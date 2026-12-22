# Chrono collection (global formulation)

FCLIB problems generated with [Project Chrono](https://projectchrono.org) (NSC, i.e. nonsmooth
contact dynamics, Euler implicit linearized time stepping), whose friction-contact problem at each
step is passed to the Siconos `gfc3d` solvers through a new Chrono solver class `ChSolverSiconos`.
Each problem is written before it is solved, and the Siconos solution is stored in the file when
the solve converged.

The scenes come from the Chrono demos, run without their Irrlicht window and restricted to what
`ChSolverSiconos` supports for now: frictional contacts only (no joints, no rolling friction, no
contact compliance).

## Mapping Chrono -> FCLIB global problem

Chrono assembles at each step the descriptor `H v - Cq' l = f`, `c = Cq v + b`, with N, U, V rows
for each contact. The FCLIB global problem is

    M v = q + H_fclib r,   with
    M = H     (mass + h^2 K + h R for FE meshes),   q = f = h F + M v_k,
    H_fclib = Cq'   (columns n, t1, t2 of each contact),   w = b (gap / h stabilization),
    mu = friction coefficient of the contact.

The unknowns are the global velocity `v` and the local impulses `r = l`.

## Scenes

| Collection | Origin (Chrono demo) | ndof | contacts | problems | without solution |
|---|---|---|---|---|---|
| Wall | `demo_MBS_bricks`: wall of 150 bricks hit by a heavy ball | 906 | 1463-1665 | 30 | 0 |
| Jenga | `demo_MBS_bricks`: tower of 24 beams pushed by a ball | 150 | 172-190 | 30 | 0 |
| Stack | `demo_MBS_convergence`: stack of 15 cubes, top one 100x heavier, heavy sphere aside | 96 | 60-61 | 30 | 0 |
| Emitter | `demo_MBS_emitter`: random boxes poured on a floor | 42-444 | 4-422 | 30 | 0 |
| Cluster | `demo_MBS_emit_cluster`: 200 convex hulls in mutual gravitational attraction, no floor | 852-1206 | 1-1181 | 30 | 0 |
| TrackShoes | `demo_MBS_collision_trimesh`: 15 track shoes (triangle meshes) and 20 spheres on a floor | 210 | 1-578 | 30 | 1 |
| FEA_Stack | `demo_FEA_contacts_NSC`: 9 tetrahedral beams and an ANCF cable on a floor | 5694 | 115-1524 | 30 | 0 |
| FEA_Tire | `demo_FEA_contacts_NSC`: tetrahedral tractor tire dropped on a floor | 10644 | 32-824 | 30 | 0 |

Each problem's `description` field gives the full scene parameters (sizes, densities, mu, h,
time step number); `generation.log` in each `<Scene>_0/` repeats them.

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

Notes:
- The stored errors above 1e-5 (Cluster, FEA_Stack, FEA_Tire) come from solves that NSGS reported
  as converged (info = 0) with its own error measure; the global error recomputed from the file
  with `gfc3d_compute_error` is larger (up to 5.5e-5 for FEA_Stack). These solves were not passed
  to the NSN_AC fallback.
- The mean NSGS iterations count the solves that hit the 10000 limit.
- Stack, Cluster and TrackShoes are hard for NSGS from a zero initial guess (badly conditioned mass ratio,
  many redundant contacts). With several contact points per face, the reactions are not unique:
  two accepted solutions may differ.
- Emitter, Cluster and TrackShoes are run without the explicit gyroscopic term, as in the original
  Chrono demos (it makes the angular velocity of elongated bodies blow up).
