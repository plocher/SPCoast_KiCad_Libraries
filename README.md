# SPCoast_KiCad_Libraries

SPCoast KiCad 10 symbols, footprints, 3D models, worksheet layouts, and project templates for Model Railroad Control Systems (MRCS / CMRInet) and IoT hardware.

## Requirements

- KiCad 10.0 or newer
- [KiLM (KiCad Library Manager)](https://github.com/barisgit/kilm) 0.6.0 or newer

## Install and Configure

1. Install `kilm` (via `uv` or `pipx`):

```sh
uv tool install kilm
# or: pipx install kilm
```

2. Clone this repository and register it with KiCad:

```sh
git clone https://github.com/plocher/SPCoast_KiCad_Libraries.git
cd SPCoast_KiCad_Libraries
kilm init
kilm add-3d --directory 3dmodels/SPCoast.3dshapes
kilm setup
```

`kilm setup` registers the `SPCoast` symbol and footprint libraries in KiCad, pins them for quick access, and sets `KICAD_SPCOAST_LIB` and `KICAD_SPCOAST_3DMODELS` in `kicad_common.json` so all 3D models resolve automatically.

## Create a Project from a Template

List available templates and instantiate a new MRCS DIN-rail project:

```sh
kilm template list
kilm template create MyNode --template MRCS
```

## Update Local Libraries

Pull upstream changes and refresh KiCad's configuration:

```sh
cd SPCoast_KiCad_Libraries
git pull
kilm setup
```

## Validate Library Consistency

```sh
uv run --with pytest --with pyyaml pytest tests/
```


