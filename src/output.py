import os
from models import SatellitePosition
from paths import OUTPUT_DIR

os.makedirs(OUTPUT_DIR, exist_ok=True)


def build_path(position: SatellitePosition, version: int) -> str:
    file_name = f"{position.catalog_number}_v{version}.txt"
    return os.path.join(OUTPUT_DIR, file_name)


def save_position(position: SatellitePosition, output_path: str) -> None:
    with open(output_path, "w") as f:
        for key, value in position.model_dump().items():
            f.write(f"{key}: {value}\n")