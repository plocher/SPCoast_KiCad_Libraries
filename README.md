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

### Workspace Setup

Keep a single git clone registered with KiLM. KiCad reads and writes directly to that clone, so saving in KiCad edits your checked-out branch in place.

If you work across multiple computers, do not share a cloud-synced `.git/` folder concurrently. Clone the repository to a local folder on each computer and sync changes through GitHub.

### Day-to-Day Development Loop

1. Create a feature branch before you edit any library files:

```sh
cd SPCoast_KiCad_Libraries
git switch main && git pull
git switch -c feat/my-library-update
```

Do not run `kilm sync` while you work on a feature branch because `kilm sync` runs `git pull`.

2. Edit symbols or footprints in KiCad's Symbol Editor or Footprint Editor and save. You do not need to run `kilm setup` when you add or edit parts inside `SPCoast`.
3. To import a vendor archive (SamacSys, Mouser, UltraLibrarian, or SnapMagic), close KiCad's Symbol Editor first so it does not overwrite `SPCoast.kicad_sym`. Then run `kilm import` and reopen Symbol Editor:

```sh
kilm import /path/to/vendor-part.zip
```

4. To add or remove a 3D model manually, update the file in `3dmodels/SPCoast.3dshapes/` and reference `${KICAD_SPCOAST_LIB}/3dmodels/SPCoast.3dshapes/<file>` in the footprint. Refresh `model_count` in `.kilm_metadata`:

```sh
kilm add-3d --directory 3dmodels/SPCoast.3dshapes
```

5. If you add a new top-level `.kicad_sym` file or `.pretty` folder, run `kilm setup` and restart KiCad to register the new library table entry.
6. To add or update a project template, build it from a clean project directory and test it in `/tmp`:

```sh
kilm template make <TemplateName> /path/to/source-project \
  --output-directory templates/<TemplateName> \
  --description "Short template description" \
  --force
kilm template create SmokeTest /tmp --template <TemplateName>
```

7. Verify your changes in a KiCad project (**Update Symbol from Library**, **Update Footprint from Library**, and 3D Viewer). Inspect `git diff` and run the consistency checks before you commit.

### Authoring Rules

- Never commit directly to `main`.
- Set every symbol `Footprint` property to one `Library:Footprint` value, or leave it blank and put patterns in `ki_fp_filters`.
- Do not reference machine-local libraries or absolute filesystem paths.
- Reference SPCoast 3D models as `${KICAD_SPCOAST_LIB}/3dmodels/SPCoast.3dshapes/<file>` (or `${KICAD_SPCOAST_3DMODELS}/<file>`).
- Reference standard KiCad 10 3D models as `${KICAD10_3DMODEL_DIR}/<Library>.3dshapes/<model>.step`. KiCad 10 does not include `.wrl` files in its standard 3D library.

### Validate and Publish Changes

1. Run the consistency tests and linter from `SPCoast_KiCad_Libraries`:

```sh
uv run --with pytest --with pyyaml pytest tests/
uv run --with ruff ruff check .
```

2. Update `docs/CHANGELOG.md` and version fields in `kilm.yaml`, `3dmodels/SPCoast.3dshapes/.kilm_metadata`, and `metadata.json` when you prepare a release.
3. Commit on your feature branch with a conventional commit message, push the branch, and open a pull request on GitHub.


