"""Check the distributed v2.5 kit against the print files and assembly geometry."""
from pathlib import Path
from zipfile import ZipFile

from prototype_v25 import assembled, base, solid, validate

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "Sonar-v2.5-slim-frame.zip"
FILES = {
    "1_front.stl": "print_v25/1_front.stl",
    "2_temple_left.stl": "print_v21/2_temple_left.stl",
    "3_housing_lid.stl": "print_v21/3_housing_lid.stl",
    "4_temple_right.stl": "print_v21/4_temple_right.stl",
    "PRINT.md": "print_v25/PRINT.md",
    "Sonar-v2.5.html": "viewer_v25/index.html",
}


def main():
    with ZipFile(KIT) as kit:
        if sorted(kit.namelist()) != sorted(FILES):
            raise ValueError("Unexpected, duplicate or missing kit files")
        for name, source in FILES.items():
            if kit.read(name) != (HERE / source).read_bytes():
                raise ValueError(f"Kit differs from {source}")
            if name.endswith(".stl"):
                solid(HERE / source)
    print("PASS: four watertight print meshes, instructions and viewer match the kit")
    base.configure()
    validate(assembled())


if __name__ == "__main__":
    main()
