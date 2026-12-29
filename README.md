# SPCoast_KiCad_Libraries

SPCoast KiCad 10 symbols, footprints, 3D models, worksheet layouts, and project templates for Model Railroad Control Systems (MRCS / CMRInet) and IoT hardware.

## Requirements

- KiCad 10.0 or newer
- [KiLM (KiCad Library Manager)](https://github.com/barisgit/kilm) 0.6.0 or newer

## Install and Register

1. Close KiCad before you modify its configuration files.
2. Install `kilm` with `uv` or `pipx`:

```sh
uv tool install kilm
# or: pipx install kilm
```

3. Clone this repository and register the libraries with KiLM:

```sh
git clone https://github.com/plocher/SPCoast_KiCad_Libraries.git
cd SPCoast_KiCad_Libraries
kilm init
kilm add-3d --directory 3dmodels/SPCoast.3dshapes
kilm setup
```

4. Start KiCad so it loads the new library tables and environment variables.

`kilm setup` adds the `SPCoast` symbol and footprint libraries to KiCad and pins them. It also writes `KICAD_SPCOAST_LIB` and `KICAD_SPCOAST_3DMODELS` into `kicad_common.json` so all 3D models resolve.

## Pull Library Updates

Run `kilm sync` from any directory to pull GitHub changes and register new libraries or templates:

```sh
kilm sync --auto-setup
```

If an update adds new libraries while KiCad is open, restart KiCad after `kilm sync --auto-setup`.

## Use Templates and Drawing Sheets

### Project Templates

List available templates and create a new MRCS 2.7-inch DIN-rail project:

```sh
kilm template list
kilm template create MyNode --template MRCS
```

### Drawing Sheet (`SPCoast.kicad_wks`)

To use the SPCoast title block in a schematic or PCB:

1. Open **File > Page Settings** in the KiCad Schematic Editor or PCB Editor.
2. Set **Drawing sheet** to `${KICAD_SPCOAST_LIB}/resources/SPCoast.kicad_wks`.

## Repository Layout

- `symbols/SPCoast.kicad_sym` — SPCoast schematic symbol library (`SPCoast:*`)
- `footprints/SPCoast.pretty/` — SPCoast PCB footprints (`SPCoast:*`)
- `3dmodels/SPCoast.3dshapes/` — STEP and VRML 3D models plus `.kilm_metadata`
- `resources/SPCoast.kicad_wks` — SPCoast page layout and title block
- `templates/MRCS/` — KiLM project template (`metadata.yaml`, `template/`, `hooks/`)
- `kilm.yaml` and `library_descriptions.yaml` — KiLM repository metadata
- `metadata.json` — KiCad package metadata
- `docs/CHANGELOG.md` — release history and symbol/footprint rename notes
- `tests/test_library_consistency.py` — automated library consistency checks

## Maintainer Workflow

### Authoring Rules

- Create a feature branch before you make changes. Do not commit directly to `main`.
- Set every symbol `Footprint` property to a single `Library:Footprint` value (or leave it blank and put wildcards in `ki_fp_filters`).
- Do not reference machine-local libraries or absolute filesystem paths.
- Reference SPCoast 3D models as `${KICAD_SPCOAST_LIB}/3dmodels/SPCoast.3dshapes/<file>` (or `${KICAD_SPCOAST_3DMODELS}/<file>`).
- Reference standard KiCad 10 3D models as `${KICAD10_3DMODEL_DIR}/<Library>.3dshapes/<model>.step`. KiCad 10 does not ship `.wrl` files in its standard 3D library.

### Import Vendor Parts

Import SamacSys, Mouser, UltraLibrarian, or SnapMagic archives directly into `SPCoast`:

```sh
cd SPCoast_KiCad_Libraries
kilm import /path/to/vendor-part.zip
```

### Add or Update 3D Models

When you add or remove files in `3dmodels/SPCoast.3dshapes/` manually, refresh `model_count` in `.kilm_metadata`:

```sh
cd SPCoast_KiCad_Libraries
kilm add-3d --directory 3dmodels/SPCoast.3dshapes
```

### Update or Add Project Templates

Build or refresh a KiLM template from a clean KiCad project folder:

```sh
kilm template make <TemplateName> /path/to/source-project \
  --output-directory templates/<TemplateName> \
  --description "Short template description" \
  --force
```

### Validate and Publish Changes

1. Run the consistency tests and linter from `SPCoast_KiCad_Libraries`:

```sh
uv run --with pytest --with pyyaml pytest tests/
uv run --with ruff ruff check .
```

2. Update `docs/CHANGELOG.md` and version fields in `kilm.yaml`, `3dmodels/SPCoast.3dshapes/.kilm_metadata`, and `metadata.json` when you prepare a release.
3. Commit on your feature branch with a conventional commit message, push the branch, and open a pull request on GitHub.


