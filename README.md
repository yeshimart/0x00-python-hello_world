# Build a Co2SiO4/Cu2S LAMMPS starting structure

This project converts two crystallographic CIF files into a LAMMPS `atom_style charge` data file for a cobalt-orthosilicate/copper-sulfide composite. It uses these nominal phases:

- cobalt orthosilicate: **Co2SiO4** (Co, Si, O only), and
- copper sulfide: **Cu2S** (Cu, S only).

The output is a **starting configuration**, not a validated interface model. In particular, it does not rotate crystals or minimize lateral lattice mismatch. Before interpreting physics, choose and validate a force field for all five elements and relax the configuration.

## Step-by-step

### 1. Create a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Obtain two CIF files

Download a crystallographic CIF for each selected phase from a crystallographic database or a publication, then save them locally, for example:

```text
structures/Co2SiO4_olivine.cif
structures/Cu2S_chalcocite.cif
```

Check that the first CIF contains only `Co`, `Si`, and `O`, and that the second contains only `Cu` and `S`. The script stops with a clear error if this is not true.

### 3. Generate the LAMMPS data file

```bash
python scripts/build_composite.py \
  --cobalt-silicate structures/Co2SiO4_olivine.cif \
  --copper-sulfide structures/Cu2S_chalcocite.cif \
  --output data.co_silicate_cu_sulfide
```

The defaults repeat each phase `2 × 2 × 1`, put the Cu2S slab 2.5 Å above Co2SiO4, and add 10 Å of z-direction vacuum. The atom-type mapping is fixed as `1=Co`, `2=Si`, `3=O`, `4=Cu`, and `5=S`.

### 4. Make a larger starting model (optional)

```bash
python scripts/build_composite.py \
  --cobalt-silicate structures/Co2SiO4_olivine.cif \
  --copper-sulfide structures/Cu2S_chalcocite.cif \
  --co-repeat 3 3 1 \
  --cu-repeat 3 3 1 \
  --gap 2.5 \
  --vacuum 12 \
  --output data.co_silicate_cu_sulfide
```

### 5. Use the file in LAMMPS

Your LAMMPS input should contain:

```lammps
units      metal
atom_style charge
boundary   p p f
read_data  data.co_silicate_cu_sulfide
```

The generated structure has periodic x/y directions and a non-periodic z direction so that the vacuum is preserved. For reactive ReaxFF simulations, use a parameter file explicitly validated for **Co-Si-O-Cu-S** and add the required charge-equilibration fix. Do not use a made-up mixed-element ReaxFF parameter file.

## What the script does

1. Reads the two CIFs with ASE.
2. Validates their elemental composition.
3. Repeats each crystal.
4. Centers them laterally, stacks Cu2S above Co2SiO4, and inserts a gap.
5. Assigns formal starting charges: Co +2, Si +4, O -2, Cu +1, S -2.
6. Writes a LAMMPS data file compatible with `atom_style charge`.

Formal charges are only an initial guess. A charge-equilibration-capable potential may change them during simulation.
