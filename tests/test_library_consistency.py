"""Consistency and portability validation tests for SPCoast_KiCad_Libraries."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SYMBOLS_FILE = REPO_ROOT / "symbols" / "SPCoast.kicad_sym"
FOOTPRINTS_DIR = REPO_ROOT / "footprints" / "SPCoast.pretty"
MODELS_DIR = REPO_ROOT / "3dmodels" / "SPCoast.3dshapes"
TEMPLATES_DIR = REPO_ROOT / "templates"
WORKSHEET_FILE = REPO_ROOT / "resources" / "SPCoast.kicad_wks"

SPCOAST_MODEL_PREFIX = "${KICAD_SPCOAST_LIB}/3dmodels/SPCoast.3dshapes/"
SPCOAST_CLOUD_MODEL_PREFIX = "${KICAD_SPCOAST_3DMODELS}/"
KICAD10_MODEL_PREFIX = "${KICAD10_3DMODEL_DIR}/"
MODEL_EXTENSIONS = {".step", ".stp", ".wrl", ".wings"}

MACOS_KICAD_SHARED = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport")

FORBIDDEN_ARTIFACT_NAMES = {
    ".DS_Store",
    "MATCH",
    "SEARCH",
    "MRCS.zip",
    "FoMoCo-Cambria",
    "kicad-footprints",
    "backups",
    "__pycache__",
}


@dataclass(frozen=True)
class SymbolRecord:
    """Parsed top-level KiCad symbol entry."""

    name: str
    footprint: str
    fp_filters: str


@dataclass(frozen=True)
class FootprintModelRef:
    """Parsed 3D model reference inside a KiCad footprint."""

    footprint_name: str
    model_path: str


def load_top_level_symbols(sym_path: Path) -> list[SymbolRecord]:
    """Parse top-level symbol blocks from a .kicad_sym file."""
    if not sym_path.is_file():
        raise FileNotFoundError(f"Symbol library missing: {sym_path}")
    text = sym_path.read_text(encoding="utf-8")
    if not text.startswith("(kicad_symbol_lib"):
        raise ValueError(f"Invalid KiCad symbol library header in {sym_path}")

    blocks = re.split(r"(?=^\t\(symbol \")", text, flags=re.MULTILINE)[1:]
    records: list[SymbolRecord] = []
    for block in blocks:
        match = re.match(r"^\t\(symbol \"([^\"]+)\"", block)
        if match is None:
            continue
        props = dict(re.findall(r"\(property \"([^\"]+)\" \"([^\"]*)\"", block))
        records.append(
            SymbolRecord(
                name=match.group(1),
                footprint=props.get("Footprint", ""),
                fp_filters=props.get("ki_fp_filters", ""),
            )
        )
    return records


def load_footprint_model_refs(footprints_dir: Path) -> list[FootprintModelRef]:
    """Extract all 3D model path strings from .kicad_mod files in footprints_dir."""
    if not footprints_dir.is_dir():
        raise FileNotFoundError(f"Footprint directory missing: {footprints_dir}")
    refs: list[FootprintModelRef] = []
    for fp_file in sorted(footprints_dir.glob("*.kicad_mod")):
        text = fp_file.read_text(encoding="utf-8")
        for model_path in re.findall(r"\(model \"([^\"]+)\"", text):
            refs.append(
                FootprintModelRef(footprint_name=fp_file.stem, model_path=model_path)
            )
    return refs


def count_3d_models(models_dir: Path) -> int:
    """Count 3D model files matching KiLM's case-sensitive extension rule."""
    if not models_dir.is_dir():
        raise FileNotFoundError(f"3D models directory missing: {models_dir}")
    return sum(
        1
        for item in models_dir.rglob("*")
        if item.is_file() and item.suffix in MODEL_EXTENSIONS
    )


def test_required_library_structure_exists() -> None:
    """Verify core KiLM and KiCad library files exist and excluded folders do not."""
    assert SYMBOLS_FILE.is_file()
    assert FOOTPRINTS_DIR.is_dir()
    assert MODELS_DIR.is_dir()
    assert WORKSHEET_FILE.is_file()
    assert (REPO_ROOT / "kilm.yaml").is_file()
    assert (REPO_ROOT / "library_descriptions.yaml").is_file()
    assert (MODELS_DIR / ".kilm_metadata").is_file()
    assert (REPO_ROOT / "metadata.json").is_file()
    assert (REPO_ROOT / "docs" / "CHANGELOG.md").is_file()
    assert not (REPO_ROOT / "tools").exists()


def test_no_stray_or_backup_artifacts() -> None:
    """Verify backup files, nested upstream clones, and scratch artifacts are absent."""
    offending: list[str] = []
    for path in REPO_ROOT.rglob("*"):
        if ".git" in path.parts or ".pytest_cache" in path.parts:
            continue
        if path.name in FORBIDDEN_ARTIFACT_NAMES and path.parent != REPO_ROOT / "tests":
            offending.append(str(path.relative_to(REPO_ROOT)))
        if path.suffix in {".bak", ".bck", ".tmp"}:
            offending.append(str(path.relative_to(REPO_ROOT)))
        if path.name.endswith("-backups"):
            offending.append(str(path.relative_to(REPO_ROOT)))
        if path.parent == MODELS_DIR and any(
            tag in path.name for tag in ("backup", "compound-", "board-black")
        ):
            offending.append(str(path.relative_to(REPO_ROOT)))
    assert not offending, f"Stray or backup artifacts present: {offending}"


def test_kilm_and_pcm_metadata_consistency() -> None:
    """Verify kilm.yaml, library_descriptions.yaml, .kilm_metadata, and metadata.json."""
    kilm_meta = yaml.safe_load((REPO_ROOT / "kilm.yaml").read_text(encoding="utf-8"))
    assert kilm_meta["name"] == "SPCoast"
    assert kilm_meta["env_var"] == "KICAD_SPCOAST_LIB"
    assert kilm_meta["capabilities"] == {
        "footprints": True,
        "symbols": True,
        "templates": True,
    }

    descriptions = yaml.safe_load(
        (REPO_ROOT / "library_descriptions.yaml").read_text(encoding="utf-8")
    )
    assert "SPCoast" in descriptions.get("symbols", {})
    assert "SPCoast" in descriptions.get("footprints", {})

    cloud_meta = json.loads((MODELS_DIR / ".kilm_metadata").read_text(encoding="utf-8"))
    assert cloud_meta["name"] == "SPCoast.3dshapes"
    assert cloud_meta["env_var"] == "KICAD_SPCOAST_3DMODELS"
    assert cloud_meta["model_count"] == count_3d_models(MODELS_DIR)

    pcm_meta = json.loads((REPO_ROOT / "metadata.json").read_text(encoding="utf-8"))
    assert pcm_meta["versions"][0]["kicad_version"] == "10.0"


def test_symbol_footprint_links_are_valid_and_portable() -> None:
    """Verify every non-empty symbol Footprint property resolves without private libs."""
    symbols = load_top_level_symbols(SYMBOLS_FILE)
    assert len(symbols) >= 70

    available_spcoast = {fp.stem for fp in FOOTPRINTS_DIR.glob("*.kicad_mod")}
    private_libs = {
        "cpNode-ProMini",
        "Core-ESP32",
        "HVAC-Sim",
        "PCM_SPCoast",
        "SPCoast-eagle",
    }

    errors: list[str] = []
    for sym in symbols:
        if not sym.footprint:
            continue
        if "," in sym.footprint or "*" in sym.footprint or "?" in sym.footprint:
            errors.append(
                f"{sym.name}: invalid wildcard/list in Footprint '{sym.footprint}'"
            )
            continue
        if ":" not in sym.footprint:
            errors.append(f"{sym.name}: unqualified Footprint '{sym.footprint}'")
            continue
        lib_name, fp_name = sym.footprint.split(":", 1)
        if lib_name in private_libs:
            errors.append(f"{sym.name}: references private library '{sym.footprint}'")
        elif lib_name == "SPCoast":
            if fp_name not in available_spcoast:
                errors.append(
                    f"{sym.name}: missing SPCoast footprint '{fp_name}' in SPCoast.pretty"
                )
        elif MACOS_KICAD_SHARED.is_dir():
            std_fp = (
                MACOS_KICAD_SHARED
                / "footprints"
                / f"{lib_name}.pretty"
                / f"{fp_name}.kicad_mod"
            )
            if not std_fp.is_file():
                errors.append(
                    f"{sym.name}: missing standard KiCad footprint '{sym.footprint}'"
                )

    assert not errors, "Invalid symbol Footprint links:\n" + "\n".join(errors)


def test_footprint_3d_model_paths_are_standardized_and_exist() -> None:
    """Verify all 3D model paths use standardized variables and resolve to files."""
    refs = load_footprint_model_refs(FOOTPRINTS_DIR)
    assert refs, "Expected 3D model references in SPCoast.pretty"

    errors: list[str] = []
    for ref in refs:
        path = ref.model_path
        if path.startswith(SPCOAST_MODEL_PREFIX):
            rel_name = path[len(SPCOAST_MODEL_PREFIX) :]
            if "/" in rel_name or not (MODELS_DIR / rel_name).is_file():
                errors.append(
                    f"{ref.footprint_name}: missing SPCoast 3D model '{rel_name}'"
                )
        elif path.startswith(SPCOAST_CLOUD_MODEL_PREFIX):
            rel_name = path[len(SPCOAST_CLOUD_MODEL_PREFIX) :]
            if "/" in rel_name or not (MODELS_DIR / rel_name).is_file():
                errors.append(
                    f"{ref.footprint_name}: missing SPCoast 3D model '{rel_name}'"
                )
        elif path.startswith(KICAD10_MODEL_PREFIX):
            rel_path = path[len(KICAD10_MODEL_PREFIX) :]
            if path.lower().endswith(".wrl"):
                errors.append(
                    f"{ref.footprint_name}: legacy .wrl standard model '{path}'"
                )
            elif (
                MACOS_KICAD_SHARED.is_dir()
                and not (MACOS_KICAD_SHARED / "3dmodels" / rel_path).is_file()
            ):
                errors.append(
                    f"{ref.footprint_name}: missing KiCad 10 3D model '{rel_path}'"
                )
        else:
            errors.append(
                f"{ref.footprint_name}: non-standardized 3D model path '{path}'"
            )

    assert not errors, "3D model path errors:\n" + "\n".join(errors)


def test_mrcs_kilm_template_is_valid() -> None:
    """Verify templates/MRCS is structured for KiLM and references existing SPCoast parts."""
    mrcs_dir = TEMPLATES_DIR / "MRCS"
    meta_file = mrcs_dir / "metadata.yaml"
    content_dir = mrcs_dir / "template"
    assert meta_file.is_file(), "Missing templates/MRCS/metadata.yaml for KiLM"
    assert content_dir.is_dir(), "Missing templates/MRCS/template/ directory for KiLM"
    assert not (TEMPLATES_DIR / "FoMoCo-Cambria").exists()
    assert not (TEMPLATES_DIR / "MRCS.zip").exists()
    assert not (TEMPLATES_DIR / "default").exists()

    meta = yaml.safe_load(meta_file.read_text(encoding="utf-8"))
    assert meta.get("name") == "MRCS"

    available_fps = {fp.stem for fp in FOOTPRINTS_DIR.glob("*.kicad_mod")}
    available_syms = {s.name for s in load_top_level_symbols(SYMBOLS_FILE)}

    sch_files = list(content_dir.glob("*.kicad_sch*"))
    pcb_files = list(content_dir.glob("*.kicad_pcb*"))
    assert len(sch_files) == 1
    assert len(pcb_files) == 1

    sch_text = sch_files[0].read_text(encoding="utf-8")
    for lib_id in set(re.findall(r"\(lib_id \"SPCoast:([^\"]+)\"", sch_text)):
        assert lib_id in available_syms, (
            f"Template schematic uses missing symbol SPCoast:{lib_id}"
        )
    for fp_ref in set(
        re.findall(r"\(property \"Footprint\" \"SPCoast:([^\"]+)\"", sch_text)
    ):
        assert fp_ref in available_fps, (
            f"Template schematic uses missing footprint SPCoast:{fp_ref}"
        )

    pcb_text = pcb_files[0].read_text(encoding="utf-8")
    for fp_ref in set(re.findall(r"\(footprint \"SPCoast:([^\"]+)\"", pcb_text)):
        assert fp_ref in available_fps, (
            f"Template PCB uses missing footprint SPCoast:{fp_ref}"
        )
    for model_path in re.findall(r"\(model \"([^\"]+)\"", pcb_text):
        assert model_path.startswith(
            (SPCOAST_MODEL_PREFIX, SPCOAST_CLOUD_MODEL_PREFIX, KICAD10_MODEL_PREFIX)
        ), f"Non-portable 3D model path in MRCS template PCB: {model_path}"
