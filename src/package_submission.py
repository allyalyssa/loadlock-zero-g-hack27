"""Create the judge-facing ZIP used by the Devpost file-upload field."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "submission" / "LoadLock_submission.zip"
LIMIT_BYTES = 35 * 1024 * 1024

FILES = [
    "README.md",
    "requirements.txt",
    "src/loadlock.py",
    "src/build_freecad.py",
    "src/render_blender.py",
    "src/package_submission.py",
    "exports/LoadLock.FCStd",
    "exports/LoadLock_printed_assembly.step",
    "exports/rail_saddle.step",
    "exports/rail_saddle.stl",
    "exports/sensor_cradle.step",
    "exports/sensor_cradle.stl",
    "exports/geometry_report.json",
    "slicer/LoadLock_project.3mf",
    "slicer/rail_saddle.3mf",
    "slicer/sensor_cradle.3mf",
    "slicer/generic_pla_0.20.ini",
    "slicer/README.md",
    "renders/assembly.png",
    "renders/assembly_top.png",
    "renders/exploded.png",
    "renders/rail_saddle.png",
    "renders/sensor_cradle.png",
    "submission/slicer_proof.jpg",
    "submission/freecad_feature_tree.jpg",
    "submission/PACKAGE_README.md",
    "video/LoadLock-slides.pdf",
]


def main() -> None:
    files = [ROOT / name for name in FILES]
    files.extend(sorted((ROOT / "exports" / "stages").glob("*.step")))
    missing = [str(path.relative_to(ROOT)) for path in files if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing submission files: {', '.join(missing)}")

    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED, compresslevel=6) as zf:
        for path in files:
            zf.write(path, arcname="LoadLock/" + path.relative_to(ROOT).as_posix())

    size = ARCHIVE.stat().st_size
    with ZipFile(ARCHIVE) as zf:
        bad = zf.testzip()
        if bad:
            raise ValueError(f"Corrupt archive member: {bad}")
        print(f"Packaged {len(zf.namelist())} files: {ARCHIVE.name} ({size / 1048576:.2f} MiB)")
    if size > LIMIT_BYTES:
        raise ValueError(f"Archive exceeds the Devpost 35 MB limit: {size} bytes")


if __name__ == "__main__":
    main()
