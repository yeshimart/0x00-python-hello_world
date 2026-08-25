#!/usr/bin/env python3
"""Build a Co2SiO4/Cu2S starting configuration for LAMMPS.

The generated structure is a stacked, charge-neutral starting model.  It is
not an automatically lattice-matched or experimentally validated interface.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from ase import Atoms
from ase.io import read
from ase.io.lammpsdata import write_lammps_data

SPECORDER = ["Co", "Si", "O", "Cu", "S"]
FORMAL_CHARGES = {"Co": 2.0, "Si": 4.0, "O": -2.0, "Cu": 1.0, "S": -2.0}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Stack Co2SiO4 and Cu2S CIF structures and export LAMMPS data."
    )
    parser.add_argument("--cobalt-silicate", type=Path, required=True, help="Co2SiO4 CIF")
    parser.add_argument("--copper-sulfide", type=Path, required=True, help="Cu2S CIF")
    parser.add_argument("--output", type=Path, default=Path("data.co_silicate_cu_sulfide"))
    parser.add_argument("--co-repeat", nargs=3, type=int, metavar=("NX", "NY", "NZ"), default=(2, 2, 1))
    parser.add_argument("--cu-repeat", nargs=3, type=int, metavar=("NX", "NY", "NZ"), default=(2, 2, 1))
    parser.add_argument("--gap", type=float, default=2.5, help="Interface separation in Å")
    parser.add_argument("--vacuum", type=float, default=10.0, help="Vacuum on each z side in Å")
    return parser.parse_args()


def ensure_expected_elements(atoms: Atoms, expected: set[str], label: str) -> None:
    found = set(atoms.get_chemical_symbols())
    unexpected = found - expected
    missing = expected - found
    if unexpected or missing:
        raise ValueError(f"{label} must contain {sorted(expected)}; found {sorted(found)}")


def repeat_structure(path: Path, repeats: tuple[int, int, int], expected: set[str], label: str) -> Atoms:
    if not path.is_file():
        raise FileNotFoundError(f"Cannot find {label} CIF: {path}")
    if any(value < 1 for value in repeats):
        raise ValueError(f"{label} repeat values must all be positive")
    atoms = read(path)
    ensure_expected_elements(atoms, expected, label)
    return atoms.repeat(repeats)


def translate_to_origin(atoms: Atoms) -> Atoms:
    atoms = atoms.copy()
    atoms.positions -= atoms.positions.min(axis=0)
    return atoms


def assign_charges(atoms: Atoms) -> None:
    atoms.set_initial_charges([FORMAL_CHARGES[symbol] for symbol in atoms.get_chemical_symbols()])


def build_stack(co_silicate: Atoms, copper_sulfide: Atoms, gap: float, vacuum: float) -> Atoms:
    if gap < 0 or vacuum < 0:
        raise ValueError("--gap and --vacuum must be non-negative")

    co_silicate = translate_to_origin(co_silicate)
    copper_sulfide = translate_to_origin(copper_sulfide)
    co_extent = co_silicate.positions.max(axis=0)
    cu_extent = copper_sulfide.positions.max(axis=0)
    lateral_extent = np.maximum(co_extent[:2], cu_extent[:2])

    for atoms, extent in ((co_silicate, co_extent), (copper_sulfide, cu_extent)):
        atoms.positions[:, :2] += 0.5 * (lateral_extent - extent[:2])

    copper_sulfide.positions[:, 2] += co_extent[2] + gap
    composite = co_silicate + copper_sulfide
    composite.positions[:, 2] += vacuum

    z_length = composite.positions[:, 2].max() + vacuum
    composite.set_cell([[lateral_extent[0], 0, 0], [0, lateral_extent[1], 0], [0, 0, z_length]])
    composite.set_pbc((True, True, False))
    assign_charges(composite)
    return composite


def main() -> None:
    args = parse_arguments()
    co = repeat_structure(args.cobalt_silicate, tuple(args.co_repeat), {"Co", "Si", "O"}, "cobalt silicate")
    cu = repeat_structure(args.copper_sulfide, tuple(args.cu_repeat), {"Cu", "S"}, "copper sulfide")
    composite = build_stack(co, cu, args.gap, args.vacuum)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_lammps_data(args.output, composite, atom_style="charge", specorder=SPECORDER)
    print(f"Wrote {args.output} with {len(composite)} atoms")
    print("Atom types: 1=Co, 2=Si, 3=O, 4=Cu, 5=S")
    print(f"Initial total charge: {composite.get_initial_charges().sum():.6f} e")


if __name__ == "__main__":
    main()
