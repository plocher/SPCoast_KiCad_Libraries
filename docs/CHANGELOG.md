# Changelog

All notable changes to `SPCoast_KiCad_Libraries` are documented in this file.
This project adheres to Semantic Versioning.

## [2.0.0] - 2026-12-29

### Breaking Changes

- Upgraded `symbols/SPCoast.kicad_sym` (`20251024`), `resources/SPCoast.kicad_wks`, and modified footprints (`20260206`) to KiCad 10 format (`kicad_version: "10.0"`). KiCad 8 and KiCad 9 cannot open KiCad 10 library files.
- Renamed root symbols for consistent category prefixes:
  - `MCU-ESP32_DevKit_V1` -> `MCU_ESP32_DevKit_V1`
  - `MCU-WT32_ETH01` -> `MCU_WT32_ETH01`
  - `WEMOS-D1V1` -> `MCU_WEMOS-D1V1`
  - `G2RL-2` -> `Relay_G2RL-2`
  - `TC2030-IDC` -> `Conn_TC2030-IDC`
  - `TC2030-PIC-AVR` -> `Conn_TC2030-PIC-AVR`
  - `TC2050-IDC` -> `Conn_TC2050-IDC`
  - `TestPoint` -> `Conn_TestPoint`
  - `SW-EDG-04` -> `SW_EDG-04`
  - `WS2812B5050` -> `LED_WS2812B`
  - `D_Zener_Filled` -> `D_Zener`
  - `NPN-SOT23` -> `NPN`
- Replaced `footprints/SPCoast.pretty/Connector_I2C-0.100.kicad_mod` with left/right variants `Connector_I2C-0.100_L.kicad_mod` and `Connector_I2C-0.100_R.kicad_mod`.

### Added

- Added symbols for `XIAO-ESP32-C6`, `AMS1117-3.3`, `AMS1117-5.0`, `Conn_01x*_Socket`, `Conn_CMRINET`, `DOC_Label-*`, `MAX3491`, `MOSFET-P`, `MOSFET-P_AO4443`, `PNP`/`NPN` variants, `Relay_CPC1709J`, `SERVO`, `SW_SP3T`, `SW_SPST`, and `Socket`.
- Added 43 footprints in `footprints/SPCoast.pretty/`, including `Board_068x*` and `Board_080x*` DIN-rail/panel outlines, Grove/screw/CMRInet connectors, `PinSocket_1x*`, `RJ12-INVERTED`, `RJ12_TOP`, `Relay_CPC1709J`, `SILK_Label-CA-Prop65`, `SILK_Label-OSHW`, `SILK_Servo-9G`, `SW-SP3T-MST-13D18G2`, `SW_Toggle_*`, `XIAO-ESP32-C6`, and `XS-DIP14`.
- Consolidated 15 new 3D models into `3dmodels/SPCoast.3dshapes/` (XIAO ESP32-C5/C6, RJ12/RJ45, CPC1709J relay, APEM/PCB toggle switches, and WeMos D1 Mini headers/shield).
- Added KiLM-compatible `templates/MRCS/` project template (`kilm template create <Name> --template MRCS`).
- Added `tests/test_library_consistency.py` automated validation suite for symbol-to-footprint links, 3D model paths, KiLM metadata, and template integrity.

### Fixed

- Standardized all SPCoast footprint 3D model paths to `${KICAD_SPCOAST_LIB}/3dmodels/SPCoast.3dshapes/<model>` and all standard KiCad 3D model paths to `${KICAD10_3DMODEL_DIR}/<Library>.3dshapes/<model>.step` (replacing removed `.wrl` paths and machine-local references).
- Repaired 18 broken, wildcard, or machine-private `Footprint` links in `symbols/SPCoast.kicad_sym`.
- Fixed `library_descriptions.yaml` library keys (`SPCoast`) so `kilm setup` populates descriptions in `sym-lib-table` and `fp-lib-table`.
- Updated `resources/SPCoast.kicad_wks` title-block fields (`${COMMENT5}`–`${COMMENT9}`).
