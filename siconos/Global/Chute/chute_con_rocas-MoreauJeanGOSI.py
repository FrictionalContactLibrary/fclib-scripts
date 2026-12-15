#!/usr/bin/env python
"""Chute filled with polyhedral rocks (Bullet), MoreauJeanGOSI: FCLIB global problems.

Updated for the pybind11 Siconos (siconos.integrators, siconos.numerics.SolverOptions,
FCLIB dump done in C++ by GlobalFrictionContact.setProblemDump), from the siconos-tutorials
version (examples/mechanics/GranularMaterial). params.py is no longer used.

  python chute_con_rocas-MoreauJeanGOSI.py [--test] [--consistent-restitution]
         [--dump-itermax N] [--dump-probability P] [--steps N] [--layers N] [--h H]
"""

import argparse
import os
import random

import chute
import numpy
import rocas
import siconos.integrators as si
import siconos.numerics as sn
from siconos.io.friction_contact_trace import GlobalFrictionContactTraceParams
from siconos.io.mechanics_run import MechanicsHdf5Runner

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("--test", action="store_true", help="small chute, 100 steps of 1e-3")
parser.add_argument(
    "--consistent-restitution",
    action="store_true",
    help="restitution term e C(q_{k+1}) v_k (MoreauJeanGOSI.setConsistentRestitution)",
)
parser.add_argument("--dump-itermax", type=int, default=10)
parser.add_argument("--dump-probability", type=float, default=0.05)
parser.add_argument("--steps", type=int, default=None, help="number of time steps")
parser.add_argument("--layers", type=int, default=None, help="number of layers of rocks")
parser.add_argument("--h", type=float, default=None, help="time step")
parser.add_argument("--output", default="./Chute", help="prefix of the output directory")
args = parser.parse_args()

random.seed(0)
numpy.random.seed(0)  # rocas.py draws with numpy.random too

density = 2500
box_height = 3.683
box_length = 6.900
box_width = 3.430
plane_thickness = 0.2

theta = 1.0
tolerance = 1e-3
itermax = 100
if args.test:
    n_layer, n_row, n_col = 20, 4, 4
    step, hstep = 100, 1e-3
else:
    n_layer, n_row, n_col = 100, 4, 16
    step, hstep = 1000000, 1e-4
if args.steps is not None:
    step = args.steps
if args.layers is not None:
    n_layer = args.layers
if args.h is not None:
    hstep = args.h

solver_id = sn.solver_ids.SICONOS_GLOBAL_FRICTION_3D_ADMM
options = sn.SolverOptions(solver_id)
options.iparam[sn.params.SICONOS_IPARAM_MAX_ITER] = itermax
options.dparam[sn.params.SICONOS_DPARAM_TOL] = tolerance

with MechanicsHdf5Runner(mode="w") as io:
    chute.create_chute(
        io,
        box_height=box_height,
        box_length=box_length,
        box_width=box_width,
        plane_thickness=plane_thickness,
        scale=1,
        trans=[-0.6, -1.8, -1],
    )
    # The time of birth of layer n is n*rate + random.random()*rate*2/5
    rocas.create_rocas(
        io,
        n_layer=n_layer,
        n_row=n_row,
        n_col=n_col,
        x_shift=2.0,
        roca_size=0.1,
        top=3,
        rate=0.25,
        density=density,
    )
    io.add_Newton_impact_friction_nsl("contact", mu=1.0, e=0.01)

# first free directory <output>_<k>
k = 0
while os.path.exists(f"{args.output}_{k}"):
    k += 1
output_dir = f"{args.output}_{k}"
os.mkdir(output_dir)
print("output_dir", output_dir)

restitution = "consistent e C(q_k+1) v_k" if args.consistent_restitution else "e y_k"
description = f"""
Chute with {n_layer * n_row * n_col} polyhedra with Bullet collision detection
Moreau TimeStepping: h={hstep}, theta = {theta}, restitution term {restitution}
One Step non smooth problem: {sn.solver_options_id_to_name(solver_id)}, maxiter={itermax}, tol={tolerance}
"""
friction_contact_trace_params = GlobalFrictionContactTraceParams(
    dump_itermax=args.dump_itermax,
    dump_probability=args.dump_probability,
    fileName=os.path.join(output_dir, "Chute"),
    title="Chute",
    description=description,
    mathInfo="",
)

with MechanicsHdf5Runner(mode="r+", collision_margin=0.01) as io:
    io.run(
        gravity_scale=1.0,
        t0=0,
        T=step * hstep,
        h=hstep,
        multipoints_iterations=True,
        theta=theta,
        Newton_max_iter=1,
        output_frequency=10,
        osi=si.MoreauJeanGOSI,
        consistent_restitution=args.consistent_restitution,
        solver_options=options,
        friction_contact_trace_params=friction_contact_trace_params,
    )
